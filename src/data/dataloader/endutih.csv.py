"""
endutih.csv.py: Uso de tecnología por sexo y condición de discapacidad.

Complementa a enigh_tecnologia.csv.py, no lo sustituye. La diferencia es de
fondo y define qué puede decir cada uno:

  ENIGH  mide ACCESO EN EL HOGAR (hay internet, hay computadora), en tres
         ediciones comparables.
  ENDUTIH mide USO PERSONAL (esta persona usa internet, y para qué), en una
         sola edición.

Hasta 2024 la ENDUTIH no servía para este tablero porque no identificaba la
discapacidad de la persona: solo la registraba cuando alguien la señalaba
como LA razón principal para no usar internet, computadora o celular. Ese
proxy capta 0.29 % de la población contra el ~6 % real —deja fuera a quien
tiene discapacidad y no usa internet por falta de dinero— y no sostiene las
cuatro comparaciones del tablero.

En 2025 el INEGI incorporó el módulo 6.A con las preguntas del Grupo de
Washington (P6A_2_1 a P6A_2_8), el MISMO instrumento que usa el Censo. Con
eso la ENDUTIH pasa a admitir el corte por discapacidad, y aporta lo que
ninguna otra fuente del tablero tiene: qué hace la gente con internet, no
solo si lo tiene.

--- Qué se verificó contra los microdatos ---------------------------------

Escala de severidad, idéntica a ENADIS 2022 y al Censo:
    1 = no tiene dificultad
    2 = poca dificultad
    3 = mucha dificultad
    4 = no puede hacerlo
El criterio de positividad es {3, 4}, el estándar del Grupo de Washington y
el mismo que ya usan los otros loaders. Con él la prevalencia en población de
18 años o más queda en 10.80 %, del orden de las demás fuentes.

Universo: la encuesta cubre de 6 años en adelante, pero aquí se recorta a 18+
para que las cifras sean comparables con el resto del tablero. El recorte no
cuesta muestra: el mínimo por grupo y entidad pasa de 37 a 35 casos.

Representatividad: ESTATAL. Los cuatro grupos tienen mediana de 74 casos por
entidad, así que el corte por estado se sostiene. NO hay nivel municipal
aunque exista la columna CVEGEO: el diseño no está hecho para eso.

Dos tablas, una unión: el módulo de discapacidad vive en `ti25usu` y todo lo
de celular en `ti25usu2`. Se unen por UPM + VIV_SEL + HOGAR + NUM_REN, y la
unión es exacta (57 810 registros, 0 sin pareja en ambos sentidos).

--- Por qué estos indicadores y no otros ----------------------------------

Se tantearon 34 candidatos midiendo cuánto separan al grupo de referencia
(hombres sin discapacidad) del más desfavorecido (mujeres con discapacidad).
Se descartaron los que salen planos —redes sociales (razón 1.03), internet en
el hogar (0.99), videollamadas (1.00)—: un indicador donde los cuatro grupos
dan casi lo mismo ocupa espacio sin aportar al argumento.

Los que quedan cuentan una historia con dos caras:

  - En ACCESO manda la discapacidad, no el género: usar internet va de 88 %
    a 66 % según discapacidad, mientras que entre hombres y mujeres la
    diferencia es de 0.3 pp.
  - En APROVECHAMIENTO el género se suma encima: capacitación laboral va de
    24.2 % (hombres sin discapacidad) a 12.7 % (mujeres con discapacidad),
    la mitad. Entre personas sin discapacidad el género ya cuesta 6.3 pp, y
    entre las que sí tienen cuesta otros 5.6 pp.
  - En RIESGO la desventaja se invierte: quienes usan menos internet se
    exponen más. Fraude o phishing pasa de 6.0 % a 8.2 %.

Se deja fuera el bloque de pertenencia indígena (P6A_1, P6A_3, P6A_5) aunque
exista en el módulo: es una tercera dimensión de desigualdad que el tablero
todavía no maneja, y meterla a medias sería peor que no meterla.
"""

import os
import sys

import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import error_muestral as _em  # noqa: E402
from utils_enadis import TIPOS_DISC, escribir  # noqa: E402

# Los microdatos crudos no se versionan: pesan 280 MB y son públicos.
BASE_ENDUTIH = os.environ.get(
    "ENDUTIH_DIR",
    os.path.join(os.path.dirname(os.path.abspath(__file__)),
                 "..", "raw", "endutih"),
)

ANIO = 2025
LLAVES_UNION = ["UPM", "VIV_SEL", "HOGAR", "NUM_REN"]

# --- Módulo 6.A: dominios del Grupo de Washington --------------------------
# El vocabulario tiene que ser EXACTAMENTE el de TIPOS_DISC o el filtro de
# dominio significaría cosas distintas según la encuesta que se esté viendo.
ETIQUETA_DOMINIO = {
    "P6A_2_1": "Ver",
    "P6A_2_2": "Oír",
    "P6A_2_3": "Brazos o manos",
    "P6A_2_4": "Caminar",
    "P6A_2_5": "Recordar o concentrarse",
    "P6A_2_6": "Bañarse o vestirse",
    "P6A_2_7": "Hablar o comunicarse",
    "P6A_2_8": "Mental",
}
assert set(ETIQUETA_DOMINIO.values()) == set(TIPOS_DISC), (
    "ETIQUETA_DOMINIO debe usar el mismo vocabulario que TIPOS_DISC para que "
    "el filtro de dominio signifique lo mismo en ENDUTIH, ENIGH y ENADIS."
)

# Mucha dificultad o no puede hacerlo. Mismo umbral que el Censo y ENADIS 2022.
POSITIVO = {"3", "4"}

RANGOS_EDAD = ((18, 29, "18-29"), (30, 44, "30-44"),
               (45, 59, "45-59"), (60, 200, "60+"))

ENTIDADES = {
    "01": "Aguascalientes", "02": "Baja California",
    "03": "Baja California Sur", "04": "Campeche",
    "05": "Coahuila", "06": "Colima", "07": "Chiapas", "08": "Chihuahua",
    "09": "Ciudad de México", "10": "Durango", "11": "Guanajuato",
    "12": "Guerrero", "13": "Hidalgo", "14": "Jalisco", "15": "México",
    "16": "Michoacán", "17": "Morelos", "18": "Nayarit", "19": "Nuevo León",
    "20": "Oaxaca", "21": "Puebla", "22": "Querétaro", "23": "Quintana Roo",
    "24": "San Luis Potosí", "25": "Sinaloa", "26": "Sonora",
    "27": "Tabasco", "28": "Tamaulipas", "29": "Tlaxcala", "30": "Veracruz",
    "31": "Yucatán", "32": "Zacatecas",
}


# --- Indicadores -----------------------------------------------------------
# (nombre, columna, valor positivo, columna de universo, valor de universo)
# El universo en None significa "toda la población de 18 años o más"; si se
# indica, el indicador se calcula SOLO entre quienes cumplen esa condición y
# el `universo` del CSV lo dice, para que el denominador nunca sea ambiguo.

USA_NET = ("P7_1", "1")
USA_CEL = ("P8_3", "1")

U_TODOS = "Personas de 18 años o más"
U_NET = "Personas de 18 años o más que usan internet"
U_CEL = "Personas de 18 años o más que usan celular"

INDICADORES = [
    # --- 01 Acceso ---------------------------------------------------------
    ("uso-digital", "Usa internet", "P7_1", "1", None, U_TODOS),
    ("uso-digital", "Usa computadora, laptop o tablet", "P6_1", "1", None, U_TODOS),
    ("uso-digital", "Dispone de celular", "P8_1", "1", None, U_TODOS),
    ("uso-digital", "Usa celular inteligente", "P8_4_2", "1", USA_CEL, U_CEL),
    ("uso-digital", "Se conecta solo desde el celular", "P8_12_2", "1", USA_CEL, U_CEL),

    # --- 02 Trabajo y capacitación ----------------------------------------
    ("trabajo-digital", "Usa internet para capacitarse para el trabajo",
     "P7_11_1", "1", USA_NET, U_NET),
    ("trabajo-digital", "Usa internet para actividades laborales",
     "P7_9_1", "1", USA_NET, U_NET),
    ("trabajo-digital", "Usa internet en el trabajo", "P7_8_2", "1", USA_NET, U_NET),
    ("trabajo-digital", "Buscó empleo por internet", "P7_10_2", "1", USA_NET, U_NET),
    ("trabajo-digital", "Buscó cursos en línea", "P7_10_6", "1", USA_NET, U_NET),

    # --- 03 Autonomía económica -------------------------------------------
    ("autonomia-digital", "Usó banca electrónica", "P7_33", "1", USA_NET, U_NET),
    ("autonomia-digital", "Usó banca móvil desde una app", "P8_13_7", "1", USA_CEL, U_CEL),
    ("autonomia-digital", "Realizó pagos por internet", "P7_28", "1", USA_NET, U_NET),
    ("autonomia-digital", "Compró por internet", "P7_21", "1", USA_NET, U_NET),
    ("autonomia-digital", "Vendió por internet", "P7_19", "1", USA_NET, U_NET),

    # --- 04 Habilidades ----------------------------------------------------
    ("autonomia-digital", "Usa servicios en la nube", "P7_17_2", "1", USA_NET, U_NET),
    ("autonomia-digital", "Instaló aplicaciones en su celular",
     "P8_14", "1", USA_CEL, U_CEL),
    ("autonomia-digital", "Descargó software o aplicaciones",
     "P7_17_1", "1", USA_NET, U_NET),
    ("autonomia-digital", "Creó sitios de internet o blogs", "P7_14", "1", USA_NET, U_NET),

    # --- 05 Gobierno y salud ----------------------------------------------
    ("autonomia-digital", "Se comunicó con el gobierno por internet",
     "P7_35_1", "1", USA_NET, U_NET),
    ("autonomia-digital", "Buscó información de salud", "P7_10_1", "1", USA_NET, U_NET),

    # --- 06 Riesgos y calidad ---------------------------------------------
    ("autonomia-digital", "Sufrió fraude o suplantación", "P7_18_5", "1", USA_NET, U_NET),
    ("autonomia-digital", "Sufrió violación a su privacidad",
     "P7_18_6", "1", USA_NET, U_NET),
    ("autonomia-digital", "Recibió mensajes de desconocidos",
     "P7_18_7", "1", USA_NET, U_NET),
    ("autonomia-digital", "Está insatisfecha o insatisfecho con el servicio de datos",
     "P8_18", "2", USA_CEL, U_CEL),
]

# Indicadores de monto: `num` son pesos y `den` personas, así que num/den ya
# es el promedio y NO se multiplica por cien. Se calculan solo entre quienes
# reportan gasto, igual que el gasto en transporte de la ENIGH.
INDICADORES_MONTO = [
    ("uso-digital", "Gasto mensual en servicio de celular", "P8_8", USA_CEL,
     "Personas de 18 años o más con gasto en celular"),
]


def _texto(serie):
    return serie.astype(str).str.strip()


def cargar():
    """Une las dos tablas de usuario y arma las llaves del tablero."""
    from dbfread import DBF

    carpeta = os.path.join(BASE_ENDUTIH, str(ANIO), "conjuntos_de_datos")
    if not os.path.isdir(carpeta):
        raise SystemExit(
            "No se encontraron los microdatos de ENDUTIH %d en %s. "
            "Descárgalos del INEGI (endutih%d_bd_dbf.zip) y descomprime ahí."
            % (ANIO, carpeta, ANIO)
        )

    usu = pd.DataFrame(iter(DBF(os.path.join(carpeta, "ti25usu.dbf"),
                                encoding="latin-1")))
    usu2 = pd.DataFrame(iter(DBF(os.path.join(carpeta, "ti25usu2.dbf"),
                                 encoding="latin-1")))

    for c in LLAVES_UNION:
        usu[c] = _texto(usu[c])
        usu2[c] = _texto(usu2[c])

    # Las columnas de celular solo existen en usu2; se traen las que se usan
    # más el resto de su bloque P8, sin duplicar las llaves ni el factor.
    cols_usu2 = [c for c in usu2.columns
                 if c.startswith("P8") or c in LLAVES_UNION]
    m = usu.merge(usu2[cols_usu2], on=LLAVES_UNION, how="left",
                  validate="one_to_one")

    if len(m) != len(usu):
        raise SystemExit(
            "La unión de ti25usu con ti25usu2 cambió el número de filas "
            "(%d -> %d): las llaves no son únicas." % (len(usu), len(m))
        )

    # --- Llaves de identidad del tablero -----------------------------------
    m["factor"] = pd.to_numeric(m["FAC_PER"], errors="coerce").fillna(0.0)
    edad = pd.to_numeric(m["EDAD"], errors="coerce")
    m = m[edad >= 18].copy()
    edad = edad[edad >= 18]

    sexo = _texto(m["SEXO"])
    m["sexo"] = sexo.map({"1": "Hombres", "2": "Mujeres"})

    # Discapacidad: mucha dificultad o no puede, en al menos un dominio.
    positivo = pd.DataFrame(
        {col: _texto(m[col]).isin(POSITIVO) for col in ETIQUETA_DOMINIO}
    )
    m["disc"] = positivo.any(axis=1).map(
        {True: "Con discapacidad", False: "Sin discapacidad"})

    # Una columna por dominio, para el filtro de tipo de dificultad. Solo
    # cuenta para quien tiene discapacidad, igual que en los otros loaders.
    for col, etiqueta in ETIQUETA_DOMINIO.items():
        m["disc_tipo_" + etiqueta] = positivo[col]

    m["entidad"] = _texto(m["CVE_ENT"]).str.zfill(2).map(ENTIDADES)
    m["rango_edad"] = pd.cut(
        edad,
        bins=[r[0] - 1 for r in RANGOS_EDAD] + [RANGOS_EDAD[-1][1]],
        labels=[r[2] for r in RANGOS_EDAD],
    ).astype(str)
    m["anio"] = ANIO

    # El diseño muestral: sin estas dos columnas no hay error estándar.
    m["upm"] = _texto(m["UPM_DIS"])
    m["est_dis"] = _texto(m["EST_DIS"])

    m = m[m["sexo"].notna() & m["entidad"].notna()].copy()
    return m


def explotar_dominios(df):
    """
    Convierte las columnas `disc_tipo_*` en la dimensión `tipo_discapacidad`.

    Cada persona con discapacidad aporta una fila por cada dominio en el que
    tiene dificultad —pueden ser varios— más una fila "Todos" que reproduce
    el indicador sin desagregar. Quien no tiene discapacidad solo aparece en
    "Todos": desglosarla por dominio no significaría nada.
    """
    base = df.copy()
    base["tipo_discapacidad"] = "Todos"
    partes = [base]

    for etiqueta in ETIQUETA_DOMINIO.values():
        col = "disc_tipo_" + etiqueta
        sub = df[df[col]].copy()
        if not len(sub):
            continue
        sub["tipo_discapacidad"] = etiqueta
        partes.append(sub)

    return pd.concat(partes, ignore_index=True)


def agregar(base, llaves, tema, nombre, universo):
    """Numerador y denominador ponderados, más los casos sin expandir."""
    g = base.groupby(llaves, dropna=True, observed=True).apply(
        lambda x: pd.Series({
            "num": float(x.loc[x["_num"], "factor"].sum()),
            "den": float(x["factor"].sum()),
            "casos": int(len(x)),
        }), include_groups=False).reset_index()
    g = _em.agrega_error(g, base, llaves, "_num")
    g["tema"] = tema
    g["indicador"] = nombre
    g["fuente"] = "ENDUTIH (INEGI)"
    g["universo"] = universo
    return g


def main():
    m = cargar()
    print("[ok] ENDUTIH %d: %d personas de 18 años o más"
          % (ANIO, len(m)), file=sys.stderr)

    largo = explotar_dominios(m)
    llaves = ["anio", "sexo", "disc", "entidad", "rango_edad",
              "tipo_discapacidad"]
    filas = []

    for tema, nombre, col, valor, universo_cond, universo in INDICADORES:
        if col not in largo.columns:
            print("[aviso] falta la columna %s (%s)" % (col, nombre),
                  file=sys.stderr)
            continue

        base = largo
        if universo_cond:
            col_u, val_u = universo_cond
            base = largo[_texto(largo[col_u]) == val_u]
        base = base.copy()
        base["_num"] = _texto(base[col]) == valor
        if not len(base):
            continue
        filas.append(agregar(base, llaves, tema, nombre, universo))

    # Los montos van aparte: num son pesos, den personas.
    for tema, nombre, col, universo_cond, universo in INDICADORES_MONTO:
        col_u, val_u = universo_cond
        base = largo[_texto(largo[col_u]) == val_u].copy()
        gasto = pd.to_numeric(base[col], errors="coerce")
        base = base[gasto.notna() & (gasto > 0)].copy()
        base["_gasto"] = gasto[gasto.notna() & (gasto > 0)]
        if not len(base):
            continue
        g = base.groupby(llaves, dropna=True, observed=True).apply(
            lambda x: pd.Series({
                "num": float((x["_gasto"] * x["factor"]).sum()),
                "den": float(x["factor"].sum()),
                "casos": int(len(x)),
            }), include_groups=False).reset_index()
        g["ee"] = float("nan")
        g["tema"] = tema
        g["indicador"] = nombre
        g["fuente"] = "ENDUTIH (INEGI)"
        g["universo"] = universo
        filas.append(g)

    if not filas:
        raise SystemExit("No se generó ningún indicador de la ENDUTIH.")

    print("[ok] ENDUTIH %d: %d indicadores" % (ANIO, len(filas)),
          file=sys.stderr)
    escribir(filas)


if __name__ == "__main__":
    main()
