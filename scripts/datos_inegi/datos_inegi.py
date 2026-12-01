"""Acceso a las bases de Datos-INEGI (parquet) con el MISMO resultado que leer
el archivo original del INEGI.

Cada función reproduce un estilo de lectura de los scripts del equipo:

    leer_csv(tabla, **kw)   == pd.read_csv(<csv original>, **kw)
    duck(tabla)             == read_csv('<csv original>', all_varchar=true, header=true)  (DuckDB, texto SQL)
    leer_dbf(tabla)         == DBF(<dbf original>, encoding="latin-1", load=False)          (registros dict)
    csv_original(tabla)     -> ruta a una copia regenerada del CSV (para R, sniffers, read_csv_auto)

`tabla` es la ruta relativa dentro de Datos-INEGI, p. ej.
"enigh/2024/enigh_2024_poblacion.parquet". Se aceptan listas en duck().

Dónde busca Datos-INEGI: variable de entorno DATOS_INEGI; si no está, sube
por las carpetas desde este archivo hasta encontrar una carpeta "Datos-INEGI".
Si falta un archivo, el error dice cómo obtenerlo (obtener_datos.py).
"""
from __future__ import annotations

import csv
import io
import json
import os
import tempfile

_AQUI = os.path.dirname(os.path.abspath(__file__))


def raiz(crear: bool = False) -> str:
    """Carpeta Datos-INEGI: variable DATOS_INEGI, o la primera carpeta
    "Datos-INEGI" que aparezca subiendo desde este archivo."""
    env = os.environ.get("DATOS_INEGI")
    if env:
        return env
    d = _AQUI
    while True:
        if os.path.basename(d) == "Datos-INEGI":
            return d
        cand = os.path.join(d, "Datos-INEGI")
        if os.path.isdir(cand):
            return cand
        padre = os.path.dirname(d)
        if padre == d:
            break
        d = padre
    if crear:
        # Sin carpeta: se crea junto a la carpeta que contiene al repositorio.
        repo = os.path.dirname(os.path.dirname(_AQUI))
        return os.path.join(os.path.dirname(repo), "Datos-INEGI")
    raise FileNotFoundError(
        "No encontré la carpeta Datos-INEGI. Corre `python scripts/datos_inegi/obtener_datos.py` "
        "para descargar las bases, o define la variable DATOS_INEGI con su ruta.")


_MANIFIESTO = None


def manifiesto() -> dict:
    """Manifiesto junto a este archivo (el del repo); si no hay, el de Datos-INEGI."""
    global _MANIFIESTO
    if _MANIFIESTO is None:
        propio = os.path.join(_AQUI, "manifiesto.csv")
        p = propio if os.path.isfile(propio) else os.path.join(raiz(), "manifiesto.csv")
        with open(p, encoding="utf-8") as f:
            _MANIFIESTO = {r["ruta"]: r for r in csv.DictReader(f)}
    return _MANIFIESTO


def ruta(tabla: str) -> str:
    p = os.path.join(raiz(), tabla)
    if not os.path.isfile(p):
        raise FileNotFoundError(f"Falta {tabla} en {raiz()}. Corre obtener_datos.py para descargarla.")
    return p


def _dialecto(tabla: str) -> dict:
    m = manifiesto().get(tabla)
    if not m or not m.get("dialecto"):
        raise KeyError(f"{tabla} no tiene dialecto CSV en el manifiesto (¿es un DBF?)")
    return json.loads(m["dialecto"])


def _bytes_csv(tabla: str, columnas=None) -> bytes:
    """CSV original regenerado en memoria (opcionalmente solo algunas columnas)."""
    import pyarrow.parquet as pq
    import reconstruir  # noqa: E402  (vive junto a este archivo)
    p = ruta(tabla)
    m = manifiesto().get(tabla, {})
    if m.get("modo") == "lineas":                     # archivo no rectangular: líneas exactas
        texto = "".join(pq.read_table(p).column(0).to_pylist())
        cod = "utf-8" if m["codificacion"].startswith("utf") else "latin-1"
        return (b"\xef\xbb\xbf" if m.get("bom") == "True" else b"") + texto.encode(cod)
    dial = _dialecto(tabla)
    if columnas is None:
        return b"".join(reconstruir.bloques(p, dial))
    # Subconjunto de columnas: se escribe un parquet temporal en memoria.
    import pyarrow as pa
    nombres = pq.ParquetFile(p).schema_arrow.names
    idx = [i for i, n in enumerate(nombres) if n in set(columnas)]
    t = pq.read_table(p, columns=[nombres[i] for i in idx])
    sub = {k: ([v[i] for i in idx] if isinstance(v, list) and len(v) == len(nombres) else v)
           for k, v in dial.items()}
    buf = pa.BufferOutputStream()
    pq.write_table(t, buf)
    tmp = io.BytesIO(buf.getvalue().to_pybytes())
    return b"".join(reconstruir.bloques(tmp, sub))


def leer_csv(tabla: str, **kw):
    """Equivalente exacto de pd.read_csv(<csv original>, **kw)."""
    import pandas as pd
    import pyarrow.parquet as pq
    cols = None
    uc = kw.get("usecols")
    # Reconstruir solo las columnas pedidas ahorra memoria, pero únicamente es
    # seguro con separador coma fijo y motor C: con sep=None o el motor python,
    # pandas detecta el separador leyendo el contenido y un subconjunto de
    # columnas puede cambiar lo que detecta.
    coma_fija = (kw.get("sep", kw.get("delimiter", ",")) == "," and kw.get("engine") in (None, "c")
                 and not kw.get("quoting") and not kw.get("skipinitialspace"))
    if (uc is not None and coma_fija and kw.get("header", "infer") in ("infer", 0)
            and "names" not in kw and not kw.get("index_col")):
        nombres = pq.ParquetFile(ruta(tabla)).schema_arrow.names
        if callable(uc):
            cols = [n for n in nombres if uc(n)]
        elif all(isinstance(c, str) for c in uc):
            cols = [n for n in nombres if n in set(uc)]
    return pd.read_csv(io.BytesIO(_bytes_csv(tabla, cols)), **kw)


def duck(tablas, union_by_name: bool = False) -> str:
    """Subconsulta SQL que DuckDB lee igual que read_csv(..., all_varchar=true).

    Todas las columnas como VARCHAR con el texto original; celda vacía = NULL.
    """
    import pyarrow.parquet as pq
    if isinstance(tablas, str):
        tablas = [tablas]
    rutas = [ruta(t).replace("\\", "/") for t in tablas]
    nombres = []
    for r in rutas:
        for n in pq.ParquetFile(r).schema_arrow.names:
            if n not in nombres:
                nombres.append(n)
        if not union_by_name:
            break
    lista = "[" + ", ".join("'" + r.replace("'", "''") + "'" for r in rutas) + "]"
    q = lambda s: '"' + s.replace('"', '""') + '"'
    ancho = len(str(max(len(nombres) - 1, 0)))
    # Un encabezado vacío (índice que deja R) se llama columnNNN en read_csv de DuckDB.
    alias = [n if n != "" else f"column{k:0{ancho}d}" for k, n in enumerate(nombres)]
    # Tipo de cada columna (del primer archivo que la tenga).
    tipos = {}
    for r in rutas:
        for f in pq.ParquetFile(r).schema_arrow:
            tipos.setdefault(f.name, str(f.type))

    def texto(ref, nombre):
        # Un decimal guardado como double se escribe como el original: el
        # convertidor solo aceptó double si Arrow lo vuelve a escribir igual,
        # y Arrow escribe 0 y 1234 (sin ".0"), mientras que DuckDB pondría 0.0.
        if tipos.get(nombre) == "double":
            return (f"CASE WHEN {ref} = trunc({ref}) AND abs({ref}) < 1e15 "
                    f"THEN CAST(CAST({ref} AS BIGINT) AS VARCHAR) ELSE CAST({ref} AS VARCHAR) END")
        return f"CAST({ref} AS VARCHAR)"
    if union_by_name:
        sel = ", ".join(f"NULLIF({texto(q(n), n)}, '') AS {q(a)}" for n, a in zip(nombres, alias))
    else:   # por posición: sirve también para nombres vacíos o raros
        sel = ", ".join(f"NULLIF({texto(f'#{k + 1}', n)}, '') AS {q(a)}" for k, (n, a) in enumerate(zip(nombres, alias)))
    ubn = ", union_by_name=true" if union_by_name else ""
    return f"(SELECT {sel} FROM read_parquet({lista}{ubn}))"


class _Registro(dict):
    pass


def leer_dbf(tabla: str):
    """Itera registros como los da DBF(<original>, encoding='latin-1', load=False)."""
    import pyarrow.parquet as pq
    with pq.ParquetFile(ruta(tabla)) as pf:
        nombres = pf.schema_arrow.names
        for lote in pf.iter_batches(batch_size=100_000):
            cols = [lote.column(i).to_pylist() for i in range(lote.num_columns)]
            for fila in zip(*cols):
                yield _Registro(zip(nombres, fila))


def _carpeta_cache() -> str:
    """Caché propia del usuario (no la carpeta temporal compartida)."""
    base = (os.environ.get("DATOS_INEGI_CACHE")
            or os.path.join(os.environ.get("LOCALAPPDATA") or os.environ.get("XDG_CACHE_HOME")
                            or os.path.join(os.path.expanduser("~"), ".cache"), "datos_inegi"))
    os.makedirs(base, mode=0o700, exist_ok=True)
    if hasattr(os, "getuid") and os.stat(base).st_uid != os.getuid():
        raise PermissionError(f"La caché {base} no pertenece al usuario actual.")
    return base


def csv_original(tabla: str) -> str:
    """Escribe (una vez) el CSV regenerado en la caché del usuario y devuelve su ruta.

    Si el manifiesto dice que el parquet regenera el archivo byte a byte, se
    comprueba su SHA-256 contra el del original antes de entregarlo.
    """
    import hashlib
    import reconstruir
    m = manifiesto().get(tabla, {})
    nombre = os.path.basename(m.get("origen_nombre") or os.path.basename(tabla).replace(".parquet", ".csv"))
    destino = os.path.join(_carpeta_cache(), os.path.normpath(os.path.dirname(tabla)), nombre)
    if not os.path.isfile(destino):
        os.makedirs(os.path.dirname(destino), mode=0o700, exist_ok=True)
        fd, tmp = tempfile.mkstemp(dir=os.path.dirname(destino), suffix=".tmp")
        os.close(fd)
        try:
            if m.get("modo") == "lineas":
                with open(tmp, "wb") as f:
                    f.write(_bytes_csv(tabla))
            else:
                reconstruir.escribir_csv(ruta(tabla), _dialecto(tabla), tmp)
            exacto = m.get("modo") == "lineas" or str(m.get("reconstruible_bytes")) == "True"
            if exacto and m.get("sha256_origen"):
                h = hashlib.sha256()
                with open(tmp, "rb") as f:
                    for b in iter(lambda: f.read(1 << 24), b""):
                        h.update(b)
                if h.hexdigest() != m["sha256_origen"]:
                    raise ValueError(f"La copia regenerada de {tabla} no coincide con el original (SHA-256).")
            os.replace(tmp, destino)
        finally:
            if os.path.exists(tmp):
                os.remove(tmp)
    return destino
