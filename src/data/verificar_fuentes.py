#!/usr/bin/env python3
"""Coteja las cifras del tablero contra las que publica el INEGI.

Lee `verificaciones.csv` (cifras oficiales transcritas a mano, con la lámina o
tabla exacta de donde salen) y las compara con lo que producen los CSV de
`src/data/principal/`. Solo entran cifras cuyo universo y definición COINCIDEN
con los del tablero: las que la fuente publica con otro corte (población total
en vez de 18 años o más, ingreso trimestral en vez de mensual) quedan como
`referencia` en el pie de cada gráfica, nunca como verificación.

Tolerancia: 1 punto porcentual. Las presentaciones del INEGI redondean a un
decimal y algunas agrupan categorías de forma ligeramente distinta (la
violencia económica oficial suma discriminación), así que una diferencia de
unas décimas es esperable y una mayor merece revisión.

Uso:  python src/data/verificar_fuentes.py
"""
import csv
import io
import os
import sys

AQUI = os.path.dirname(os.path.abspath(__file__))
TOLERANCIA = 1.0


def leer(ruta):
    with io.open(ruta, encoding="utf-8") as h:
        return list(csv.DictReader(h))


def num(v):
    try:
        return float(v)
    except (TypeError, ValueError):
        return None


def tasa(filas):
    """Porcentaje agregado: suma de numeradores sobre suma de denominadores.

    Nunca el promedio de las tasas: cada fila pesa lo que pesa su denominador.
    """
    n = sum(num(f["num"]) or 0 for f in filas)
    d = sum(num(f["den"]) or 0 for f in filas)
    return (n / d * 100) if d else None


def main():
    verificaciones = leer(os.path.join(AQUI, "verificaciones.csv"))
    datos = {}
    for enc in ("censo", "enigh", "endireh", "endutih", "enadis"):
        ruta = os.path.join(AQUI, "principal", enc + ".csv")
        if os.path.exists(ruta):
            datos[enc] = leer(ruta)

    pares, fallos, sin_par = 0, [], []
    for v in verificaciones:
        enc, anio, ind = v["encuesta"], v["anio"], v["indicador"]
        oficial = num(v["valor_oficial"])
        filas = datos.get(enc, [])
        if not filas or oficial is None:
            sin_par.append(v["clave"])
            continue

        if ind == "__prevalencia_discapacidad__":
            # Prevalencia en el universo de la encuesta: qué parte del
            # denominador total corresponde a personas con discapacidad. Se
            # toma de un indicador cualquiera del año, porque el denominador
            # es el mismo universo en todos.
            base = [f for f in filas if f["anio"] == anio]
            if not base:
                sin_par.append(v["clave"])
                continue
            primero = base[0]["indicador"]
            base = [f for f in base if f["indicador"] == primero]
            total = sum(num(f["den"]) or 0 for f in base)
            cd = sum(num(f["den"]) or 0 for f in base if f["disc"] == "Con discapacidad")
            calculado = (cd / total * 100) if total else None
        else:
            sel = [f for f in filas if f["indicador"] == ind and f["anio"] == anio]
            if v["grupo"] and v["grupo"] != "Total":
                sel = [f for f in sel if v["grupo"] in (f["sexo"], f["disc"])]
            if not sel:
                sin_par.append(v["clave"])
                continue
            calculado = tasa(sel)

        if calculado is None:
            sin_par.append(v["clave"])
            continue
        pares += 1
        dif = calculado - oficial
        marca = "ok " if abs(dif) <= TOLERANCIA else "FUERA"
        print(f"  {marca} {v['clave']:44} tablero {calculado:6.2f} {v['unidad']}  oficial {oficial:6.2f}  dif {dif:+.2f}")
        if abs(dif) > TOLERANCIA:
            fallos.append(f"{v['clave']}: tablero {calculado:.2f} vs oficial {oficial} [{v['fuente_id']}] · {v['nota']}")

    print(f"\n{pares} cifras comparadas, {len(fallos)} fuera de {TOLERANCIA} pp")
    if sin_par:
        print("Sin pareja en los datos del tablero:", ", ".join(sin_par))
    if fallos:
        print("\nFUERA DE TOLERANCIA:")
        for f in fallos:
            print("  -", f)
        return 1
    print("Todas las cifras coinciden con las publicadas por el INEGI dentro de la tolerancia.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
