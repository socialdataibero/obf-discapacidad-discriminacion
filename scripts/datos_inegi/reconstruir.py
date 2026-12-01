"""Reconstruye, byte a byte, el CSV original a partir de su parquet.

Durante la verificación se detecta el "dialecto" del CSV original (fin de
línea, BOM, si el encabezado va entre comillas y, por columna, si los valores
van entre comillas) y se comprueba que el parquet + dialecto regeneran un
archivo con el MISMO SHA-256 que el original. Si coincide, el parquet contiene
todo el archivo, sin pérdida de formato.

También sirve para que un script que necesita el CSV tal cual (R, sniffers,
read_csv_auto...) lo tenga: escribir_csv(parquet, dialecto, destino).
"""
from __future__ import annotations

import hashlib
import io
import json

import pyarrow as pa
import pyarrow.compute as pc
import pyarrow.parquet as pq

ESPECIALES = r'[,"\r\n]'


def _campos_crudos(linea: str):
    """Separa una línea CSV y dice, por campo, si venía entre comillas."""
    out, i, n = [], 0, len(linea)
    while i <= n:
        if i < n and linea[i] == '"':
            j, buf = i + 1, []
            while j < n:
                if linea[j] == '"':
                    if j + 1 < n and linea[j + 1] == '"':
                        buf.append('"'); j += 2; continue
                    break
                buf.append(linea[j]); j += 1
            out.append(("".join(buf), True))
            i = j + 2
        else:
            j = linea.find(",", i)
            if j < 0:
                j = n
            out.append((linea[i:j], False))
            i = j + 1
    return out


def detectar(origen: str, codificacion: str, bom: bool, muestra=5000) -> dict:
    cod = "utf-8-sig" if bom else ("utf-8" if codificacion.startswith("utf") else "latin-1")
    with open(origen, "rb") as f:
        crudo = f.read(1 << 22)
    fin = "\r\n" if b"\r\n" in crudo[:200000] else "\n"
    with open(origen, "r", encoding=cod, newline="") as f:
        cab = f.readline().rstrip("\r\n")
        lineas = []
        for _ in range(muestra):
            l = f.readline()
            if not l:
                break
            if l.count('"') % 2:          # salto de línea dentro de comillas: no muestrear
                continue
            lineas.append(l.rstrip("\r\n"))
    campos_cab = _campos_crudos(cab)
    ncol = len(campos_cab)
    q_lleno = [[0, 0] for _ in range(ncol)]
    q_vacio = [[0, 0] for _ in range(ncol)]
    for l in lineas:
        cs = _campos_crudos(l)
        if len(cs) != ncol:
            continue
        for k, (v, q) in enumerate(cs):
            d = q_vacio if v == "" else q_lleno
            d[k][0 if q else 1] += 1
    with open(origen, "rb") as f:
        f.seek(0, 2)
        tam = f.tell()
        f.seek(max(0, tam - 2))
        cola = f.read()
    return {
        "fin_linea": fin,
        "bom": bom,
        "codificacion": "utf-8" if codificacion.startswith("utf") else "latin-1",
        "encabezado_entre_comillas": [q for _, q in campos_cab],
        "comillas_llenos": [a > b for a, b in q_lleno],
        "comillas_vacios": [a > b for a, b in q_vacio],
        "termina_con_fin_linea": cola.endswith(b"\n"),
    }


def _texto(a):
    if pa.types.is_string(a.type) or pa.types.is_large_string(a.type):
        return pc.fill_null(a, "")
    return pc.fill_null(pc.cast(a, pa.string()), "")


def _citar(t, siempre_llenos, siempre_vacios):
    esc = pc.replace_substring(t, '"', '""')
    citado = pc.binary_join_element_wise('"', esc, '"', "")
    vacio = pc.equal(t, "")
    necesita = pc.match_substring_regex(t, ESPECIALES)
    usar = pc.if_else(vacio, pa.scalar(siempre_vacios),
                      pc.or_(pa.scalar(siempre_llenos), necesita))
    return pc.if_else(usar, citado, t)


def bloques(parquet: str, dial: dict, columnas=None):
    """Genera los bytes del CSV reconstruido, por lotes."""
    pf = pq.ParquetFile(parquet)
    nombres = pf.schema_arrow.names
    cod = dial["codificacion"]
    fin = dial["fin_linea"]
    cab = []
    for k, n in enumerate(nombres):
        q = dial["encabezado_entre_comillas"][k] or bool(__import__("re").search(ESPECIALES, n))
        cab.append('"' + n.replace('"', '""') + '"' if q else n)
    inicio = ("﻿" if dial["bom"] else "") + ",".join(cab)
    primero = True
    for lote in pf.iter_batches(batch_size=200_000):
        cols = [_citar(_texto(lote.column(k)), dial["comillas_llenos"][k], dial["comillas_vacios"][k])
                for k in range(lote.num_columns)]
        filas = pc.binary_join_element_wise(*cols, ",") if len(cols) > 1 else cols[0]
        texto = fin.join(filas.to_pylist())
        if primero:
            texto = inicio + fin + texto
            primero = False
        else:
            texto = fin + texto
        yield texto.encode("utf-8" if cod == "utf-8" else "latin-1")
    if primero:
        yield inicio.encode("utf-8" if cod == "utf-8" else "latin-1")
    if dial["termina_con_fin_linea"]:
        yield fin.encode()
    pf.close()


def sha_reconstruido(parquet: str, dial: dict) -> str:
    h = hashlib.sha256()
    for b in bloques(parquet, dial):
        h.update(b)
    return h.hexdigest()


def escribir_csv(parquet: str, dial: dict, destino: str):
    with open(destino, "wb") as f:
        for b in bloques(parquet, dial):
            f.write(b)


if __name__ == "__main__":
    import sys
    origen, parquet, cod = sys.argv[1], sys.argv[2], sys.argv[3]
    bom = sys.argv[4] == "1"
    d = detectar(origen, cod, bom)
    h = hashlib.sha256(open(origen, "rb").read()).hexdigest()
    r = sha_reconstruido(parquet, d)
    print(json.dumps({"identico": h == r, "dialecto": {k: v for k, v in d.items() if not isinstance(v, list)}}))
