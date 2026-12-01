"""Convierte un CSV o DBF del INEGI a parquet SIN PERDER NADA y lo verifica.

Regla de tipos (sin pérdida):
  - Cada celda se lee como texto exacto. La codificación se detecta: UTF-8 si
    todo el archivo es UTF-8 válido; si no, latin-1 (que no pierde bytes).
  - Una columna se guarda como entero o decimal SOLO si cada valor no vacío,
    convertido al número y de vuelta a texto, da exactamente el mismo texto.
    Así "01", "100.10", " " o "NA" obligan a dejar la columna como texto.
  - En columnas numéricas la celda vacía se guarda como nulo; en columnas de
    texto se conserva la cadena vacía "".
  - En DBF se quita solo el relleno de ancho fijo (espacios a la derecha y
    \\x00), que es formato, no dato.

Verificación (siempre, después de escribir):
  - mismas columnas, en el mismo orden y con el mismo nombre;
  - mismo número de filas;
  - por columna, una huella SHA-256 de todas las celdas como texto (nulo = "")
    calculada sobre el CSV/DBF original y sobre el parquet: tienen que ser
    idénticas. También se cuentan vacíos del original y nulos+vacíos del
    parquet por columna.

Uso:
  python convertir.py ORIGEN DESTINO.parquet [--json RESULTADO.json]
"""
from __future__ import annotations

import argparse
import codecs
import csv
import hashlib
import io
import json
import os
import sys
import time

import pyarrow as pa
import pyarrow.compute as pc
import pyarrow.csv as pacsv
import pyarrow.parquet as pq

BLOQUE = 64 << 20
RE_ENTERO = r"^(0|-?[1-9][0-9]{0,17})$"
SEP = "\x00"


# ---------------------------------------------------------------- lectura CSV
def detectar_codificacion(ruta: str) -> tuple[str, bool]:
    """UTF-8 si todo el archivo decodifica; si no, latin-1. Devuelve (cod, bom)."""
    dec = codecs.getincrementaldecoder("utf-8")()
    with open(ruta, "rb") as f:
        inicio = f.read(3)
        bom = inicio == codecs.BOM_UTF8
        f.seek(0)
        try:
            while True:
                b = f.read(BLOQUE)
                if not b:
                    dec.decode(b"", final=True)
                    break
                dec.decode(b)
        except UnicodeDecodeError:
            return "latin-1", False
    return "utf-8", bom


def encabezado(ruta: str, cod: str, bom: bool) -> list[str]:
    with open(ruta, "r", encoding=("utf-8-sig" if bom else cod), newline="") as f:
        return next(csv.reader(f))


def lector_csv(ruta: str, cod: str, bom: bool, columnas: list[str]):
    # Nombres neutros para que pyarrow no tropiece con nombres vacíos o repetidos.
    neutros = [f"c{i}" for i in range(len(columnas))]
    ro = pacsv.ReadOptions(encoding=("utf8" if cod == "utf-8" else "latin1"),
                           block_size=BLOQUE, skip_rows=1,
                           column_names=neutros, use_threads=True)
    po = pacsv.ParseOptions(newlines_in_values=True)
    co = pacsv.ConvertOptions(column_types={n: pa.string() for n in neutros},
                              strings_can_be_null=False,
                              quoted_strings_can_be_null=False,
                              null_values=[])
    return pacsv.open_csv(ruta, read_options=ro, parse_options=po, convert_options=co)


def lotes_csv(ruta, cod, bom, columnas):
    r = lector_csv(ruta, cod, bom, columnas)
    for lote in r:
        yield [lote.column(i) for i in range(lote.num_columns)]


# ---------------------------------------------------------------- lectura DBF
def lotes_dbf(ruta: str, columnas_out: list, tam=200_000):
    from dbfread import DBF
    t = DBF(ruta, raw=True, encoding="latin-1", char_decode_errors="strict")
    nombres = t.field_names
    columnas_out.extend(nombres)
    buf = [[] for _ in nombres]
    def limpiar(v: bytes) -> str:
        return v.decode("latin-1").rstrip(" \x00")
    for reg in t:
        for i, n in enumerate(nombres):
            buf[i].append(limpiar(reg[n]))
        if len(buf[0]) >= tam:
            yield [pa.array(c, pa.string()) for c in buf]
            buf = [[] for _ in nombres]
    if buf[0]:
        yield [pa.array(c, pa.string()) for c in buf]


# ---------------------------------------------------------------- tipos
def _no_vacios(a):
    return pc.filter(a, pc.not_equal(a, ""))


def _a_texto(a):
    """Texto de un arreglo (para comparar): nulo -> ''."""
    if pa.types.is_string(a.type) or pa.types.is_large_string(a.type):
        return pc.fill_null(a, "")
    return pc.fill_null(pc.cast(a, pa.string()), "")


def candidato(a) -> set:
    """Tipos posibles para este lote de la columna (subconjunto de {int, float})."""
    nv = _no_vacios(a)
    if len(nv) == 0:
        return {"int", "float", "vacio"}
    ok = set()
    if pc.all(pc.match_substring_regex(nv, RE_ENTERO)).as_py():
        ok.add("int")
    try:
        f = pc.cast(nv, pa.float64())
        if pc.all(pc.equal(pc.cast(f, pa.string()), nv)).as_py():
            ok.add("float")
    except (pa.ArrowInvalid, pa.ArrowNotImplementedError):
        pass
    return ok


def convertir_col(a, tipo):
    if tipo == "string":
        return a
    t = pa.int64() if tipo == "int" else pa.float64()
    sin_vacio = pc.if_else(pc.equal(a, ""), pa.scalar(None, pa.string()), a)
    return pc.cast(sin_vacio, t)


# ---------------------------------------------------------------- huellas
class Huella:
    def __init__(self, n):
        self.h = [hashlib.sha256() for _ in range(n)]
        self.vacios = [0] * n
        self.filas = 0

    def agregar(self, cols):
        self.filas += len(cols[0]) if cols else 0
        for i, a in enumerate(cols):
            if isinstance(a, pa.ChunkedArray):
                a = a.combine_chunks()
            t = _a_texto(a)
            self.vacios[i] += pc.sum(pc.equal(t, "")).as_py() or 0
            j = pc.binary_join_element_wise(t, pa.scalar(""), SEP)
            if len(j):
                j = pc.cast(j, pa.large_string())
                _, boff, bdat = j.buffers()
                off = memoryview(boff).cast("q")
                ini, fin = off[j.offset], off[j.offset + len(j)]
                self.h[i].update(memoryview(bdat)[ini:fin])

    def resumen(self):
        return [x.hexdigest() for x in self.h]


# ---------------------------------------------------------------- DBF
def _igual(a, b):
    if isinstance(a, float) and isinstance(b, float) and a != a and b != b:
        return True
    return a == b and type(a) is type(b)


def convertir_dbf(origen: str, destino: str) -> dict:
    """DBF -> parquet con los MISMOS valores que entrega dbfread.

    Todos los scripts leen los DBF con `DBF(ruta, encoding="latin-1")`; el
    parquet guarda exactamente esos valores (int, float, str, date, None) y la
    verificación compara registro por registro contra una segunda lectura.
    Los descriptores de campo del DBF van en los metadatos del parquet.
    """
    from dbfread import DBF
    t0 = time.time()
    info = {"origen": origen, "destino": destino, "bytes_origen": os.path.getsize(origen),
            "codificacion": "latin-1 (DBF, valores de dbfread)", "bom": False}
    h = hashlib.sha256()
    with open(origen, "rb") as f:
        for b in iter(lambda: f.read(BLOQUE), b""):
            h.update(b)
    info["sha256_origen"] = h.hexdigest()
    t = DBF(origen, encoding="latin-1", load=False)
    nombres = list(t.field_names)
    cols = {n: [] for n in nombres}
    for reg in t:
        for n in nombres:
            cols[n].append(reg[n])
    arrs = []
    for n in nombres:
        vals = cols[n]
        tipos_py = {type(v) for v in vals if v is not None}
        if tipos_py <= {int, float} and len(tipos_py) == 2:
            raise ValueError(f"columna {n} mezcla int y float; no se puede guardar sin pérdida")
        arrs.append(pa.array(vals))
    desc = [{"nombre": f.name, "tipo": f.type, "largo": f.length, "decimales": f.decimal_count}
            for f in t.fields]
    meta = {b"dbf_campos": json.dumps(desc).encode(), b"dbf_codificacion": b"latin-1"}
    tabla = pa.Table.from_arrays(arrs, names=nombres).replace_schema_metadata(meta)
    os.makedirs(os.path.dirname(destino), exist_ok=True)
    tmp = destino + ".tmp"
    pq.write_table(tabla, tmp, compression="zstd", compression_level=9)
    del cols, arrs, tabla
    # verificación: segunda lectura del DBF contra el parquet escrito
    errores, filas = [], 0
    with pq.ParquetFile(tmp) as pf:
        if pf.schema_arrow.names != nombres:
            errores.append("nombres de columna distintos")
        it = iter(DBF(origen, encoding="latin-1", load=False))
        for lote in pf.iter_batches(batch_size=200_000):
            for fila in lote.to_pylist():
                reg = next(it, None)
                filas += 1
                if reg is None:
                    errores.append("el parquet tiene más filas")
                    break
                for n in nombres:
                    if not _igual(reg[n], fila[n]):
                        errores.append(f"fila {filas} columna {n}: {reg[n]!r} != {fila[n]!r}")
                        break
                if len(errores) > 5:
                    break
            if len(errores) > 5:
                break
        if next(it, None) is not None:
            errores.append("el DBF tiene más filas")
        tipos = [str(x) for x in pf.schema_arrow.types]
    info.update({"filas": filas, "columnas": len(nombres),
                 "tipos": {x: tipos.count(x) for x in set(tipos)},
                 "bytes_parquet": os.path.getsize(tmp), "verificado": not errores,
                 "errores": errores, "segundos": round(time.time() - t0, 1)})
    os.replace(tmp, destino if not errores else destino + ".FALLO")
    return info


# ---------------------------------------------------------------- modo líneas
def convertir_lineas(origen: str, destino: str, motivo: str) -> dict:
    """Para archivos no rectangulares (notas al pie, filas cortas): una fila por
    línea, con su fin de línea incluido. Concatenar la columna regenera el
    archivo exacto; la verificación exige el mismo SHA-256."""
    t0 = time.time()
    cod, bom = detectar_codificacion(origen)
    pycod = "utf-8-sig" if bom else ("utf-8" if cod == "utf-8" else "latin-1")
    with open(origen, "r", encoding=pycod, newline="") as f:
        lineas = f.readlines()
    tabla = pa.table({"__linea__": pa.array(lineas, pa.string())}).replace_schema_metadata(
        {b"modo": b"lineas", b"codificacion": cod.encode(), b"bom": str(bom).encode()})
    tmp = destino + ".tmp"
    os.makedirs(os.path.dirname(destino), exist_ok=True)
    pq.write_table(tabla, tmp, compression="zstd", compression_level=12)
    h0, h1 = hashlib.sha256(), hashlib.sha256()
    with open(origen, "rb") as f:
        for b in iter(lambda: f.read(BLOQUE), b""):
            h0.update(b)
    t = pq.read_table(tmp)
    texto = "".join(t.column(0).to_pylist())
    h1.update(((codecs.BOM_UTF8 if bom else b"") + texto.encode("utf-8" if cod == "utf-8" else "latin-1")))
    ok = h0.hexdigest() == h1.hexdigest()
    info = {"origen": origen, "destino": destino, "bytes_origen": os.path.getsize(origen),
            "sha256_origen": h0.hexdigest(), "codificacion": cod, "bom": bom, "modo": "lineas",
            "motivo_modo_lineas": motivo[:200], "filas": len(lineas) - 1, "columnas": 1,
            "bytes_parquet": os.path.getsize(tmp), "verificado": ok,
            "errores": [] if ok else ["el archivo regenerado no tiene el mismo SHA-256"],
            "segundos": round(time.time() - t0, 1)}
    os.replace(tmp, destino if ok else destino + ".FALLO")
    return info


# ---------------------------------------------------------------- principal
def convertir(origen: str, destino: str) -> dict:
    if origen.lower().endswith(".dbf"):
        return convertir_dbf(origen, destino)
    try:
        return _convertir_csv(origen, destino)
    except (pa.ArrowInvalid, SystemExit) as e:
        if "parse error" in str(e) or "Columnas del encabezado" in str(e):
            return convertir_lineas(origen, destino, str(e))
        raise


def _convertir_csv(origen: str, destino: str) -> dict:
    t0 = time.time()
    es_dbf = False
    info = {"origen": origen, "destino": destino, "bytes_origen": os.path.getsize(origen)}
    sha = hashlib.sha256()
    with open(origen, "rb") as f:
        for b in iter(lambda: f.read(BLOQUE), b""):
            sha.update(b)
    info["sha256_origen"] = sha.hexdigest()

    if es_dbf:
        columnas: list = []
        info["codificacion"], info["bom"] = "latin-1 (DBF)", False
        def lotes():
            return lotes_dbf(origen, columnas if not columnas else [])
        # primera pasada llena columnas
    else:
        cod, bom = detectar_codificacion(origen)
        info["codificacion"], info["bom"] = cod, bom
        columnas = encabezado(origen, cod, bom)
        def lotes():
            return lotes_csv(origen, cod, bom, columnas)

    # Pasada 1: tipos + huella del original
    tipos_ok = None
    h_orig = None
    for cols in lotes():
        if h_orig is None:
            h_orig = Huella(len(cols))
            tipos_ok = [{"int", "float", "vacio"} for _ in cols]
        h_orig.agregar(cols)
        for i, a in enumerate(cols):
            if tipos_ok[i] - {"vacio"}:
                tipos_ok[i] &= candidato(a)
    if h_orig is None:
        raise SystemExit(f"Sin filas: {origen}")
    if len(columnas) != len(tipos_ok):
        raise SystemExit(f"Columnas del encabezado ({len(columnas)}) != datos ({len(tipos_ok)}): {origen}")

    tipos = []
    for ok in tipos_ok:
        if "vacio" in ok:            # columna enteramente vacía: texto
            tipos.append("string")
        elif "int" in ok:
            tipos.append("int")
        elif "float" in ok:
            tipos.append("float")
        else:
            tipos.append("string")

    # Pasada 2: escribir
    os.makedirs(os.path.dirname(destino), exist_ok=True)
    tmp = destino + ".tmp"
    esquema = pa.schema([pa.field(c, {"string": pa.string(), "int": pa.int64(),
                                       "float": pa.float64()}[t]) for c, t in zip(columnas, tipos)])
    w = pq.ParquetWriter(tmp, esquema, compression="zstd", compression_level=9)
    for cols in lotes():
        arrs = [convertir_col(a, t) for a, t in zip(cols, tipos)]
        w.write_table(pa.Table.from_arrays(arrs, schema=esquema), row_group_size=1_000_000)
    w.close()

    # Pasada 3: verificar contra el parquet escrito
    with pq.ParquetFile(tmp) as pf:
        nombres_pq = pf.schema_arrow.names
        h_pq = Huella(len(nombres_pq))
        nulos_en_texto = 0
        for lote in pf.iter_batches(batch_size=500_000):
            h_pq.agregar([lote.column(i) for i in range(lote.num_columns)])
            nulos_en_texto += sum(lote.column(i).null_count for i, t in enumerate(tipos) if t == "string")

    errores = []
    if nombres_pq != columnas:
        errores.append("nombres de columna distintos")
    if h_pq.filas != h_orig.filas:
        errores.append(f"filas {h_orig.filas} != {h_pq.filas}")
    for c, a, b in zip(columnas, h_orig.resumen(), h_pq.resumen()):
        if a != b:
            errores.append(f"columna {c!r} distinta")
    if h_orig.vacios != h_pq.vacios:
        errores.append("conteo de vacíos/nulos distinto")
    if nulos_en_texto:
        errores.append(f"{nulos_en_texto} nulos en columnas de texto")

    info.update({
        "filas": h_orig.filas,
        "columnas": len(columnas),
        "tipos": {"int": tipos.count("int"), "float": tipos.count("float"), "texto": tipos.count("string")},
        "celdas_vacias": sum(h_orig.vacios),
        "bytes_parquet": os.path.getsize(tmp),
        "verificado": not errores,
        "errores": errores,
        "segundos": round(time.time() - t0, 1),
    })
    if errores:
        os.replace(tmp, destino + ".FALLO")
    else:
        os.replace(tmp, destino)
    return info


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("origen")
    ap.add_argument("destino")
    ap.add_argument("--json")
    a = ap.parse_args()
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    r = convertir(a.origen, a.destino)
    s = json.dumps(r, ensure_ascii=False, indent=1)
    if a.json:
        with open(a.json, "w", encoding="utf-8") as f:
            f.write(s)
    print(s)
    sys.exit(0 if r["verificado"] else 1)
