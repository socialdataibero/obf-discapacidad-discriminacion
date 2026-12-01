"""Descarga del INEGI las bases que falten en Datos-INEGI y las convierte.

Para cada tabla pedida (o todas las del manifiesto):
  1. baja el zip oficial (url del manifiesto) a una caché;
  2. extrae el archivo (miembro_zip; también si viene dentro de otro zip);
  3. comprueba que su SHA-256 sea EXACTAMENTE el del archivo con que se hizo
     el análisis (sha256_origen). Si el INEGI cambió el archivo, se detiene y
     lo dice: no se mezclan versiones sin aviso;
  4. lo convierte a parquet con convertir.py (misma verificación celda a celda).

Uso:
  python obtener_datos.py                      # todo lo que falte
  python obtener_datos.py enigh/2024 eic/2025  # solo lo que empiece así
  DATOS_INEGI=/otra/ruta python obtener_datos.py

Las tablas sin URL pública (p. ej. el padrón JCF) no se pueden regenerar: se
listan al final con su nombre original para pedirlas al equipo.
"""
import hashlib
import io
import os
import sys
import urllib.request
import zipfile

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)
import convertir  # noqa: E402
import datos_inegi as di  # noqa: E402

UA = {"User-Agent": "Mozilla/5.0 (obtener_datos SocialDataIbero)"}


def bajar(url, cache):
    os.makedirs(cache, exist_ok=True)
    destino = os.path.join(cache, url.rsplit("/", 1)[-1])
    if not os.path.isfile(destino):
        print("  bajando", url, flush=True)
        with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=600) as r, \
                open(destino + ".part", "wb") as f:
            while b := r.read(1 << 22):
                f.write(b)
        os.replace(destino + ".part", destino)
    return destino


DOCS = {"catalogos", "diccionario_de_datos", "diccionario_datos", "metadatos", "modelo_entidad_relacion"}


def extraer(zip_ruta, miembro, sha_esperado, salida, documentacion=None):
    """Busca el miembro por nombre (sin importar carpeta/mayúsculas); entra a zips anidados.

    Si se da `documentacion` (carpeta), copia ahí también la documentación del
    paquete del INEGI al que pertenece el miembro (catalogos/, diccionario_de_datos/,
    metadatos/...), en documentacion/<paquete>/, como la usan los scripts.
    """
    base = os.path.basename(miembro).lower()

    def buscar(z, nombre_zip):
        for i in z.infolist():
            if os.path.basename(i.filename).lower() == base:
                partes = i.filename.replace("\\", "/").split("/")
                k = next((n for n, p in enumerate(partes) if p.lower() == "conjunto_de_datos"), None)
                raiz_pkg = "/".join(partes[:k]) if k else ""
                paquete = partes[k - 1] if k else os.path.splitext(nombre_zip)[0].removesuffix("_csv")
                docs = []
                for j in z.infolist():
                    rel = j.filename[len(raiz_pkg) + 1:] if raiz_pkg else j.filename
                    if (not raiz_pkg or j.filename.startswith(raiz_pkg + "/")) and not j.is_dir() \
                            and rel.split("/")[0].lower() in DOCS:
                        docs.append((rel, j))
                return z.read(i), paquete, [(rel, z.read(j)) for rel, j in docs]
        for i in z.infolist():
            if i.filename.lower().endswith(".zip"):
                r = buscar(zipfile.ZipFile(io.BytesIO(z.read(i))), os.path.basename(i.filename))
                if r is not None:
                    return r
        return None

    r = buscar(zipfile.ZipFile(zip_ruta), os.path.basename(zip_ruta))
    if r is None:
        raise FileNotFoundError(f"{miembro} no está en {zip_ruta}")
    datos, paquete, docs = r
    sha = hashlib.sha256(datos).hexdigest()
    if sha != sha_esperado:
        raise ValueError(f"{miembro}: el INEGI sirve otra versión (SHA-256 {sha[:12]}… "
                         f"≠ {sha_esperado[:12]}…). Revisar antes de usarla.")
    with open(salida, "wb") as f:
        f.write(datos)
    if documentacion and docs:
        base = os.path.realpath(documentacion)
        for rel, contenido in docs:
            # Zip Slip: ninguna entrada puede escribir fuera de documentacion/.
            p = os.path.realpath(os.path.join(base, paquete, rel))
            if not p.startswith(base + os.sep) or os.path.isabs(rel) or ".." in rel.replace("\\", "/").split("/"):
                raise ValueError(f"entrada de zip insegura, no se extrae: {paquete}/{rel}")
            if not os.path.isfile(p):
                os.makedirs(os.path.dirname(p), exist_ok=True)
                with open(p, "wb") as f:
                    f.write(contenido)


def main():
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    filtros = sys.argv[1:]
    raiz = di.raiz(crear=True)
    os.makedirs(raiz, exist_ok=True)
    print("Datos-INEGI:", raiz)
    cache = os.path.join(raiz, "_descargas")
    faltan, sin_url, hechas = [], [], 0
    for rel, m in di.manifiesto().items():
        if filtros and not any(rel.startswith(f) for f in filtros):
            continue
        if os.path.isfile(os.path.join(raiz, rel)):
            continue
        if not m["url"]:
            sin_url.append((rel, m["origen_nombre"]))
            continue
        faltan.append((rel, m))
    for rel, m in faltan:
        print(rel, flush=True)
        z = bajar(m["url"], cache)
        crudo = os.path.join(cache, "crudos", m["origen_nombre"])
        os.makedirs(os.path.dirname(crudo), exist_ok=True)
        doc = os.path.join(raiz, os.path.dirname(rel), "documentacion")
        extraer(z, m["miembro_zip"] or m["origen_nombre"], m["sha256_origen"], crudo, doc)
        r = convertir.convertir(crudo, os.path.join(raiz, rel))
        if not r["verificado"]:
            raise SystemExit(f"  la conversión de {rel} no pasó la verificación: {r['errores']}")
        os.remove(crudo)
        hechas += 1
    print(f"listas {hechas} tablas.")
    if sin_url:
        print("Sin descarga pública (pedir al equipo):")
        for rel, n in sin_url:
            print("  ", rel, "<-", n)


if __name__ == "__main__":
    main()
