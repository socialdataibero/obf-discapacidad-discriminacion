# -*- coding: utf-8 -*-
"""Genera los tres reportes en PDF sobre gasto en taxi y aplicaciones de viaje.

    python scripts/reporte_transporte.py [carpeta_destino]

Sin argumento escribe en la carpeta de descargas del usuario.

Produce:
  1. transporte-apps-nacional.pdf   cifras nacionales por año
  2. transporte-apps-decil.pdf      por decil de ingreso del hogar
  3. transporte-apps-entidad.pdf    por entidad federativa

Los tres salen de los CSV ya publicados en el tablero, así que no hace falta
tener los microdatos de la ENIGH para regenerarlos.

--- Dos reglas que hay que respetar al tocar este archivo -------------------

1. NUNCA se promedian tasas. Las celdas publicadas vienen partidas por sexo,
   discapacidad, edad y entidad; para llegar al nacional se suman numerador y
   denominador y se divide al final. Promediar celdas de distinto tamaño da un
   número que no corresponde a ninguna población real.

2. El ×100 depende del FORMATO del indicador, no se aplica siempre:
     "Su hogar gasta en…"    num = personas que cumplen, den = universo → pct
     "Gasto trimestral en…"  num = pesos,                den = personas → media
   Multiplicar la media por cien publicaría "363,219 pesos al trimestre" sin
   que nada fallara.

--- Qué años hay y por qué -------------------------------------------------

Solo 2022 y 2024. La clave de Uber/DiDi (073222) existe SOLO desde 2024: el
INEGI la separó ese año, y antes un viaje de aplicación se capturaba dentro de
"taxi". Por eso el indicador de apps no tiene serie histórica y no se rellena
con ceros hacia atrás: un cero inventado diría "nadie usaba apps en 2022", que
es falso — lo que pasa es que la encuesta no lo preguntaba por separado.
"""
import os
import sys

import matplotlib
matplotlib.use("Agg")

import matplotlib.pyplot as plt
import pandas as pd
from reportlab.lib import colors
from reportlab.lib.enums import TA_LEFT
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import cm
from reportlab.platypus import (Image, PageBreak, Paragraph, SimpleDocTemplate,
                                Spacer, Table, TableStyle)

sys.stdout.reconfigure(encoding="utf-8", errors="replace")

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATOS = os.path.join(RAIZ, "src", "data")

ROJO = "#E30A18"
ROJO_OSC = "#B8000F"
TINTA = "#1D1D1B"
GRIS = "#A7A3A2"
GRIS_CLARO = "#F6F6F6"

PCT_TAXI = "Su hogar gasta en taxi o aplicación de viaje"
PCT_APP = "Su hogar gasta en aplicación de viaje (Uber, DiDi)"
PCT_PUB = "Su hogar gasta en transporte público"
MONTO_TAXI = "Gasto trimestral en taxi o aplicación de viaje"
MONTO_PUB = "Gasto trimestral en transporte público"

# Menos de 30 casos de muestra no sostiene una estimación publicable: la cifra
# se marca en la tabla en vez de borrarla, para que se vea que existe pero con
# poca base.
UMBRAL_MUESTRA = 30

FUENTE = ("Fuente: cálculos propios sobre la Encuesta Nacional de Ingresos y "
          "Gastos de los Hogares (ENIGH) 2022 y 2024, INEGI. "
          "Social Data Ibero, Universidad Iberoamericana.")


# --------------------------------------------------------------------------
# Datos
# --------------------------------------------------------------------------
def cargar():
    nac = pd.read_csv(os.path.join(DATOS, "indicadores.csv"))
    dec = pd.read_csv(os.path.join(DATOS, "decil", "gastos.csv"))
    return nac, dec


def agregar(d, indicador, llaves, es_pct):
    """Suma num y den por las llaves y divide al final. Ver regla 1 arriba."""
    s = d[d["indicador"] == indicador]
    if not len(s):
        return pd.DataFrame(columns=list(llaves) + ["valor", "casos"])

    g = s.groupby(list(llaves), observed=True).agg(
        num=("num", "sum"), den=("den", "sum"), casos=("casos", "sum")
    ).reset_index()
    g["valor"] = g.apply(
        lambda r: (r["num"] / r["den"] * (100 if es_pct else 1))
        if r["den"] > 0 else None, axis=1)
    g["casos"] = g["casos"].astype(int)
    return g


# --------------------------------------------------------------------------
# Formato
# --------------------------------------------------------------------------
def pesos(v):
    """Pesos con espacio fino como separador de miles: $3 663."""
    return ("$%s" % format(int(round(v)), ",d")).replace(",", " ")


# --------------------------------------------------------------------------
# Gráficas
# --------------------------------------------------------------------------
def _estilo(ax):
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.spines["left"].set_color(GRIS)
    ax.spines["bottom"].set_color(GRIS)
    ax.tick_params(colors=TINTA, labelsize=8)
    ax.grid(axis="y", color=GRIS_CLARO, linewidth=0.8)
    ax.set_axisbelow(True)


def grafica_barras(etiquetas, valores, titulo, unidad, ruta, ancho=16,
                   alto=7, resaltar=None, rotar=0):
    fig, ax = plt.subplots(figsize=(ancho / 2.54, alto / 2.54), dpi=200)
    color = [ROJO if (resaltar is None or i in resaltar) else GRIS
             for i in range(len(valores))]
    barras = ax.bar(etiquetas, valores, color=color, width=0.65)

    for b, v in zip(barras, valores):
        if v is None:
            continue
        texto = ("%.1f%%" % v) if unidad == "pct" else pesos(v)
        ax.annotate(texto, (b.get_x() + b.get_width() / 2, v),
                    ha="center", va="bottom", fontsize=7.5, color=TINTA,
                    xytext=(0, 2), textcoords="offset points")

    ax.set_title(titulo, fontsize=10, color=TINTA, loc="left", pad=10)
    _estilo(ax)
    if rotar:
        plt.setp(ax.get_xticklabels(), rotation=rotar, ha="right")
    ax.margins(y=0.16)
    fig.tight_layout()
    fig.savefig(ruta, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    return ruta


def grafica_pares(etiquetas, serie_a, serie_b, nombre_a, nombre_b, titulo,
                  unidad, ruta, ancho=16, alto=7.5, rotar=0):
    """Dos series lado a lado: sirve para comparar años o taxi contra público."""
    fig, ax = plt.subplots(figsize=(ancho / 2.54, alto / 2.54), dpi=200)
    x = range(len(etiquetas))
    w = 0.38
    ax.bar([i - w / 2 for i in x], serie_a, width=w, color=GRIS, label=nombre_a)
    ax.bar([i + w / 2 for i in x], serie_b, width=w, color=ROJO, label=nombre_b)
    ax.set_xticks(list(x))
    ax.set_xticklabels(etiquetas)
    ax.set_title(titulo, fontsize=10, color=TINTA, loc="left", pad=10)
    ax.legend(frameon=False, fontsize=8, loc="upper left")
    _estilo(ax)
    if rotar:
        plt.setp(ax.get_xticklabels(), rotation=rotar, ha="right")
    ax.margins(y=0.18)
    fig.tight_layout()
    fig.savefig(ruta, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    return ruta


# --------------------------------------------------------------------------
# Documento
# --------------------------------------------------------------------------
def estilos():
    s = getSampleStyleSheet()
    return {
        "eyebrow": ParagraphStyle(
            "eyebrow", parent=s["Normal"], fontName="Helvetica-Bold",
            fontSize=8, textColor=colors.HexColor(ROJO), spaceAfter=4,
            leading=11),
        "titulo": ParagraphStyle(
            "titulo", parent=s["Title"], fontName="Helvetica-Bold",
            fontSize=19, textColor=colors.HexColor(TINTA), alignment=TA_LEFT,
            spaceAfter=6, leading=23),
        "subtitulo": ParagraphStyle(
            "subtitulo", parent=s["Normal"], fontSize=10.5,
            textColor=colors.HexColor("#4A4A48"), spaceAfter=14, leading=15),
        "h2": ParagraphStyle(
            "h2", parent=s["Heading2"], fontName="Helvetica-Bold", fontSize=12,
            textColor=colors.HexColor(TINTA), spaceBefore=14, spaceAfter=7,
            leading=15),
        "cuerpo": ParagraphStyle(
            "cuerpo", parent=s["Normal"], fontSize=9.5,
            textColor=colors.HexColor(TINTA), spaceAfter=9, leading=14),
        "nota": ParagraphStyle(
            "nota", parent=s["Normal"], fontSize=8,
            textColor=colors.HexColor("#6B6866"), spaceAfter=6, leading=11),
        "pie": ParagraphStyle(
            "pie", parent=s["Normal"], fontSize=7.5,
            textColor=colors.HexColor("#6B6866"), spaceBefore=10, leading=10),
    }


def tabla(encabezados, filas, anchos, marcadas=()):
    """Tabla con la fila 0 de encabezado. `marcadas` son índices de fila de
    datos (base 0) que se pintan en gris por tener poca muestra."""
    datos = [encabezados] + filas
    t = Table(datos, colWidths=anchos, repeatRows=1)
    estilo = [
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor(TINTA)),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
        ("FONTSIZE", (0, 0), (-1, -1), 8),
        ("BOTTOMPADDING", (0, 0), (-1, 0), 6),
        ("TOPPADDING", (0, 0), (-1, 0), 6),
        ("ALIGN", (1, 0), (-1, -1), "RIGHT"),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#E4E1E0")),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1),
         [colors.white, colors.HexColor("#FAFAFA")]),
        ("TOPPADDING", (0, 1), (-1, -1), 3.5),
        ("BOTTOMPADDING", (0, 1), (-1, -1), 3.5),
    ]
    for i in marcadas:
        estilo.append(("TEXTCOLOR", (0, i + 1), (-1, i + 1),
                       colors.HexColor("#A7A3A2")))
    t.setStyle(TableStyle(estilo))
    return t


def encabezado(st, eyebrow, titulo, subtitulo):
    return [
        Paragraph(eyebrow.upper(), st["eyebrow"]),
        Paragraph(titulo, st["titulo"]),
        Paragraph(subtitulo, st["subtitulo"]),
    ]


# --------------------------------------------------------------------------
# Reporte 1 — nacional
# --------------------------------------------------------------------------
def reporte_nacional(nac, destino, tmp):
    st = estilos()
    doc = SimpleDocTemplate(
        destino, pagesize=letter,
        leftMargin=2.2 * cm, rightMargin=2.2 * cm,
        topMargin=2 * cm, bottomMargin=2 * cm,
        title="Gasto en taxi y aplicaciones de viaje · Nacional",
        author="Social Data Ibero")

    taxi = agregar(nac, PCT_TAXI, ["anio"], True)
    app = agregar(nac, PCT_APP, ["anio"], True)
    pub = agregar(nac, PCT_PUB, ["anio"], True)
    monto_taxi = agregar(nac, MONTO_TAXI, ["anio"], False)
    monto_pub = agregar(nac, MONTO_PUB, ["anio"], False)

    anios = sorted(taxi["anio"].astype(int).tolist())
    v_taxi = [float(taxi[taxi["anio"] == a]["valor"].iloc[0]) for a in anios]
    v_pub = [float(pub[pub["anio"] == a]["valor"].iloc[0]) for a in anios]
    m_taxi = [float(monto_taxi[monto_taxi["anio"] == a]["valor"].iloc[0]) for a in anios]
    m_pub = [float(monto_pub[monto_pub["anio"] == a]["valor"].iloc[0]) for a in anios]
    v_app = float(app["valor"].iloc[0]) if len(app) else None
    a_app = int(app["anio"].iloc[0]) if len(app) else None

    g1 = grafica_pares([str(a) for a in anios], v_pub, v_taxi,
                       "Transporte público", "Taxi o aplicación",
                       "Hogares que registran gasto, por año (%)", "pct",
                       os.path.join(tmp, "nac1.png"))
    g2 = grafica_pares([str(a) for a in anios], m_pub, m_taxi,
                       "Transporte público", "Taxi o aplicación",
                       "Cuánto gasta al trimestre quien sí gasta (pesos)",
                       "pesos", os.path.join(tmp, "nac2.png"))

    hist = []
    hist += encabezado(
        st, "Social Data Ibero · Reporte de datos",
        "Gasto en taxi y aplicaciones de viaje",
        "Cifras nacionales por año, a partir de la ENIGH del INEGI")

    hist.append(Paragraph(
        "De cada 100 personas adultas, <b>%.1f</b> viven en un hogar que "
        "registró gasto en taxi de sitio o en aplicaciones de viaje durante "
        "el trimestre de referencia de %d. Entre quienes sí gastan, el monto "
        "promedio fue de <b>%s al trimestre</b> — cerca de %s al mes."
        % (v_taxi[-1], anios[-1], pesos(m_taxi[-1]), pesos(m_taxi[-1] / 3)),
        st["cuerpo"]))

    if v_app is not None:
        hist.append(Paragraph(
            "Las aplicaciones (Uber, DiDi y similares) se pueden distinguir "
            "del taxi de sitio solo desde %d, cuando el INEGI les asignó una "
            "clave propia. Ese año, <b>%.1f de cada 100</b> personas vivían "
            "en un hogar con ese gasto: alrededor de una de cada tres que "
            "gastan en taxi." % (a_app, v_app), st["cuerpo"]))

    hist.append(Paragraph("Quiénes gastan", st["h2"]))
    hist.append(Image(g1, width=16 * cm, height=7 * cm))
    hist.append(Paragraph(
        "El transporte público y el taxi se muestran juntos porque la "
        "comparación es la que da sentido a la cifra: no es lo mismo gastar "
        "en taxi además del camión que gastar en taxi en lugar del camión.",
        st["nota"]))

    filas = []
    for i, a in enumerate(anios):
        c = int(taxi[taxi["anio"] == a]["casos"].iloc[0])
        filas.append([str(a), "%.2f %%" % v_taxi[i], "%.2f %%" % v_pub[i],
                      format(c, ",d").replace(",", " ")])
    hist.append(Spacer(1, 6))
    hist.append(tabla(
        ["Año", "Taxi o aplicación", "Transporte público", "Casos en muestra"],
        filas, [3 * cm, 4.5 * cm, 4.5 * cm, 4 * cm]))

    hist.append(Paragraph("Cuánto gastan", st["h2"]))
    hist.append(Image(g2, width=16 * cm, height=7 * cm))
    hist.append(Paragraph(
        "El promedio se calcula solo entre quienes registraron algún gasto: "
        "es «cuánto gasta el que gasta», no una media diluida con los hogares "
        "en cero. Las cifras están en pesos constantes de cada edición, así "
        "que los años son comparables entre sí.", st["nota"]))

    filas = []
    for i, a in enumerate(anios):
        c = int(monto_taxi[monto_taxi["anio"] == a]["casos"].iloc[0])
        filas.append([str(a), pesos(m_taxi[i]), pesos(m_pub[i]),
                      "%.1f×" % (m_taxi[i] / m_pub[i]),
                      format(c, ",d").replace(",", " ")])
    hist.append(Spacer(1, 6))
    hist.append(tabla(
        ["Año", "Taxi o aplicación", "Transporte público", "Razón",
         "Casos en muestra"],
        filas, [2.6 * cm, 3.9 * cm, 3.9 * cm, 2.2 * cm, 3.4 * cm]))

    hist.append(Paragraph("Cómo leer estas cifras", st["h2"]))
    hist.append(Paragraph(
        "El gasto se registra a nivel <b>hogar</b>: la ENIGH no pregunta quién "
        "pagó cada viaje, sino cuánto gastó el hogar. La cifra se lee entonces "
        "como «personas que viven en un hogar que gasta en esto», no como "
        "«personas que pagaron su propio viaje».", st["cuerpo"]))
    hist.append(Paragraph(
        "Buena parte de este gasto se capta como <b>no monetario</b>: viajes "
        "que pagó otra persona, el trabajo o un programa. Se cuentan igual, "
        "porque son parte del costo real de moverse.", st["cuerpo"]))
    hist.append(Paragraph(
        "No hay datos de 2020 porque la comparación no sería válida: la clave "
        "de aplicaciones no existía y el gasto en taxi se capturaba de otra "
        "forma. Rellenar esos años con ceros diría que nadie usaba estos "
        "servicios, lo cual es falso.", st["cuerpo"]))

    hist.append(Paragraph(FUENTE, st["pie"]))
    doc.build(hist)
    return destino


# --------------------------------------------------------------------------
# Reporte 2 — por decil
# --------------------------------------------------------------------------
def reporte_decil(dec, destino, tmp):
    st = estilos()
    doc = SimpleDocTemplate(
        destino, pagesize=letter,
        leftMargin=2.2 * cm, rightMargin=2.2 * cm,
        topMargin=2 * cm, bottomMargin=2 * cm,
        title="Gasto en taxi y aplicaciones de viaje · Por decil",
        author="Social Data Ibero")

    taxi = agregar(dec, PCT_TAXI, ["anio", "decil"], True)
    app = agregar(dec, PCT_APP, ["anio", "decil"], True)
    monto = agregar(dec, MONTO_TAXI, ["anio", "decil"], False)

    anios = sorted(taxi["anio"].astype(int).unique().tolist())
    ult = anios[-1]
    orden = [str(i) for i in range(1, 11)]

    def serie(d, anio, columna="valor"):
        s = d[d["anio"] == anio].copy()
        s["decil"] = s["decil"].astype(str)
        s = s.set_index("decil").reindex(orden)
        return s[columna].tolist()

    v_ult = serie(taxi, ult)
    m_ult = serie(monto, ult)

    g1 = grafica_barras(orden, v_ult,
                        "Hogares que gastan en taxi o aplicación, por decil "
                        "de ingreso · %d (%%)" % ult, "pct",
                        os.path.join(tmp, "dec1.png"))
    g2 = grafica_barras(orden, m_ult,
                        "Cuánto gasta al trimestre quien sí gasta, por decil "
                        "· %d (pesos)" % ult, "pesos",
                        os.path.join(tmp, "dec2.png"))

    hist = []
    hist += encabezado(
        st, "Social Data Ibero · Reporte de datos",
        "Gasto en taxi y aplicaciones por decil de ingreso",
        "Quién usa estos servicios según el nivel de ingreso del hogar")

    razon = (v_ult[-1] / v_ult[0]) if v_ult[0] else None
    hist.append(Paragraph(
        "El uso de taxi y aplicaciones crece con el ingreso del hogar. En %d, "
        "<b>%.1f de cada 100</b> personas del decil más bajo vivían en un "
        "hogar con ese gasto, frente a <b>%.1f de cada 100</b> en el decil más "
        "alto: %s veces más."
        % (ult, v_ult[0], v_ult[-1],
           ("%.1f" % razon) if razon else "—"), st["cuerpo"]))
    hist.append(Paragraph(
        "El decil 1 agrupa al 10 % de hogares con menor ingreso y el decil 10 "
        "al 10 % con mayor ingreso. Cada decil contiene aproximadamente la "
        "misma cantidad de hogares, así que las barras son comparables entre "
        "sí.", st["nota"]))

    hist.append(Paragraph("Quiénes gastan, por decil", st["h2"]))
    hist.append(Image(g1, width=16 * cm, height=7 * cm))

    hist.append(Paragraph("Cuánto gastan, por decil", st["h2"]))
    hist.append(Image(g2, width=16 * cm, height=7 * cm))
    hist.append(Paragraph(
        "Este segundo dato matiza el primero: en los deciles bajos son menos "
        "los hogares que usan taxi, pero el monto que gastan quienes lo usan "
        "no es proporcionalmente menor. Para un hogar de ingreso bajo, ese "
        "gasto pesa mucho más sobre su presupuesto.", st["nota"]))

    hist.append(PageBreak())
    hist.append(Paragraph("Tabla completa", st["h2"]))

    for anio in anios:
        v = serie(taxi, anio)
        m = serie(monto, anio)
        c = serie(taxi, anio, "casos")
        a = serie(app, anio) if len(app[app["anio"] == anio]) else [None] * 10

        filas, marcadas = [], []
        for i, d in enumerate(orden):
            fila = [
                "Decil %s" % d,
                "%.2f %%" % v[i] if v[i] is not None else "—",
                "%.2f %%" % a[i] if a[i] is not None else "n/d",
                pesos(m[i]) if m[i] is not None else "—",
                format(int(c[i]), ",d").replace(",", " ") if c[i] else "—",
            ]
            filas.append(fila)
            if c[i] and int(c[i]) < UMBRAL_MUESTRA:
                marcadas.append(i)

        hist.append(Paragraph("<b>%d</b>" % anio, st["cuerpo"]))
        hist.append(tabla(
            ["Decil", "Taxi o aplicación", "Solo aplicación", "Gasto trimestral",
             "Casos"],
            filas, [2.6 * cm, 3.6 * cm, 3.2 * cm, 3.6 * cm, 2.4 * cm],
            marcadas))
        hist.append(Spacer(1, 12))

    hist.append(Paragraph(
        "«Solo aplicación» aparece como <i>n/d</i> en 2022 porque el INEGI "
        "empezó a distinguir Uber y DiDi del taxi de sitio hasta 2024. Las "
        "filas en gris, si las hay, tienen menos de %d casos en la muestra: "
        "la cifra se publica pero conviene tomarla con reserva."
        % UMBRAL_MUESTRA, st["nota"]))
    hist.append(Paragraph(FUENTE, st["pie"]))
    doc.build(hist)
    return destino


# --------------------------------------------------------------------------
# Reporte 3 — por entidad
# --------------------------------------------------------------------------
def reporte_entidad(nac, destino, tmp):
    st = estilos()
    doc = SimpleDocTemplate(
        destino, pagesize=letter,
        leftMargin=2.2 * cm, rightMargin=2.2 * cm,
        topMargin=2 * cm, bottomMargin=2 * cm,
        title="Gasto en taxi y aplicaciones de viaje · Por entidad",
        author="Social Data Ibero")

    taxi = agregar(nac, PCT_TAXI, ["anio", "entidad"], True)
    app = agregar(nac, PCT_APP, ["anio", "entidad"], True)
    monto = agregar(nac, MONTO_TAXI, ["anio", "entidad"], False)

    anios = sorted(taxi["anio"].astype(int).unique().tolist())
    ult = anios[-1]

    s = taxi[taxi["anio"] == ult].sort_values("valor", ascending=False)
    nombres = s["entidad"].tolist()
    valores = [float(x) for x in s["valor"].tolist()]

    g1 = grafica_barras(nombres, valores,
                        "Hogares que gastan en taxi o aplicación, por entidad "
                        "· %d (%%)" % ult, "pct",
                        os.path.join(tmp, "ent1.png"),
                        ancho=17, alto=9.5, rotar=60)

    hist = []
    hist += encabezado(
        st, "Social Data Ibero · Reporte de datos",
        "Gasto en taxi y aplicaciones por entidad",
        "Dónde se usan más estos servicios, por entidad federativa")

    hist.append(Paragraph(
        "En %d, la entidad con mayor uso fue <b>%s</b> (%.1f de cada 100 "
        "personas en un hogar con ese gasto) y la de menor uso <b>%s</b> "
        "(%.1f). La diferencia entre ambas es de %.1f veces."
        % (ult, nombres[0], valores[0], nombres[-1], valores[-1],
           valores[0] / valores[-1] if valores[-1] else 0), st["cuerpo"]))
    hist.append(Paragraph(
        "La cifra refleja sobre todo qué tan urbana es cada entidad: donde hay "
        "más ciudades grandes hay más oferta de taxi y de aplicaciones, y "
        "también más distancias que recorrer.", st["nota"]))

    hist.append(Image(g1, width=17 * cm, height=9.5 * cm))

    hist.append(PageBreak())
    hist.append(Paragraph("Tabla completa · %d" % ult, st["h2"]))

    m_ult = monto[monto["anio"] == ult].set_index("entidad")
    a_ult = app[app["anio"] == ult].set_index("entidad") if len(app) else None

    filas, marcadas = [], []
    for i, (_, r) in enumerate(s.iterrows()):
        ent = r["entidad"]
        mv = m_ult.loc[ent, "valor"] if ent in m_ult.index else None
        mc = int(m_ult.loc[ent, "casos"]) if ent in m_ult.index else 0
        av = (a_ult.loc[ent, "valor"]
              if a_ult is not None and ent in a_ult.index else None)
        filas.append([
            ent,
            "%.2f %%" % r["valor"],
            "%.2f %%" % av if av is not None else "n/d",
            pesos(mv) if mv is not None else "—",
            format(int(r["casos"]), ",d").replace(",", " "),
        ])
        if mc and mc < UMBRAL_MUESTRA:
            marcadas.append(i)

    hist.append(tabla(
        ["Entidad", "Taxi o aplicación", "Solo aplicación",
         "Gasto trimestral", "Casos"],
        filas, [4.6 * cm, 3.3 * cm, 3 * cm, 3.2 * cm, 2.3 * cm],
        marcadas))

    hist.append(Paragraph(
        "Las filas en gris tienen menos de %d casos de muestra en el promedio "
        "de gasto: la cifra de porcentaje es sólida, pero el monto conviene "
        "tomarlo con reserva. La ENIGH está diseñada para dar estimaciones "
        "nacionales y estatales, no municipales." % UMBRAL_MUESTRA,
        st["nota"]))
    hist.append(Paragraph(FUENTE, st["pie"]))
    doc.build(hist)
    return destino


# --------------------------------------------------------------------------
def main():
    destino = (sys.argv[1] if len(sys.argv) > 1
               else os.path.join(os.path.expanduser("~"), "Downloads"))
    os.makedirs(destino, exist_ok=True)

    tmp = os.path.join(destino, "_tmp_transporte")
    os.makedirs(tmp, exist_ok=True)

    nac, dec = cargar()

    hechos = [
        reporte_nacional(nac, os.path.join(destino, "transporte-apps-nacional.pdf"), tmp),
        reporte_decil(dec, os.path.join(destino, "transporte-apps-decil.pdf"), tmp),
        reporte_entidad(nac, os.path.join(destino, "transporte-apps-entidad.pdf"), tmp),
    ]

    for f in os.listdir(tmp):
        os.remove(os.path.join(tmp, f))
    os.rmdir(tmp)

    for f in hechos:
        print("%s  (%.0f KB)" % (f, os.path.getsize(f) / 1024))


if __name__ == "__main__":
    main()
