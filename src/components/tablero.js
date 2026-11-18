// src/components/tablero.js
// El renderer de las páginas temáticas. Las páginas son cascarones de unas
// pocas líneas que piden `seccionesTema(clave, datos)` y muestran cada sección
// después de su ancla de índice; toda la lógica de armado vive aquí, para que
// N páginas compartan un solo renderer y el texto viva en un catálogo en vez
// de repartido por los archivos .md.
//
// Anatomía de cada sección (la de la Plantilla de Social Data IBERO): número
// en rojo y título serif igual al del índice, panel de filtros propio en
// grupos rotulados, figura sin tarjeta con título en tinta, subtítulo que dice
// qué selección se ve, pie de una frase y
// botón de descarga; y debajo, en este orden, «¿Qué quiere decir este
// análisis?», «Fuentes y verificación» y «Ver los datos».

import {html} from "npm:htl";
import {resize} from "observablehq:stdlib";
import {
  panelFiltros, filtrar, prepararSeries, brechaDe, geometria,
  TODAS, POR_SEPARADO, AGREGADO, TODOS_TIPO_DISC, TODOS_DECIL, VER_MAPA,
} from "./filtros.js";
import {
  barrasComparadas, avisoMuestra, kpis, seccion, figura,
  tablaDatos, formatear, heatmapEdadAnio,
  mapasMultiples, barrasPorEntidad, explicacion,
  rankingComparado, heatmapBrecha,
} from "./graficas.js";
import {
  COMPARACION_POR_CLAVE, FUENTES, ORDEN_EDAD,
} from "./comparacion.js";
import {CATALOGO, ENCUESTAS, ENCUESTA_POR_CLAVE} from "./catalogo.js";
import {verificado} from "./fuentes.js";
import {conDescarga} from "./descargar.js";

export {CATALOGO, ENCUESTAS, ENCUESTA_POR_CLAVE};

// Etiqueta legible de la dimensión del eje.
const ETIQUETA_DIM = {
  rango_edad: "Rango de edad",
  anio: "Edición",
  entidad: "Entidad",
  decil: "Decil de ingreso",
};

// Referencias del pie de fuentes por encuesta (ids de src/data/fuentes.csv).
// `datos` es de dónde salen las cifras; `referencia` es la tabla oficial
// más cercana cuando no hay una con el mismo corte; `lectura` amplía. Un
// tema puede sobreescribirlas con `tema.fuentes`, y una cifra verificada de
// verdad lleva `verificadoCon` con el resultado de la comprobación.
const FUENTES_POR_ENCUESTA = {
  enigh: {datos: ["D-ENIGH-2020", "D-ENIGH-2022", "D-ENIGH-2024"], referencia: ["R-ENIGH-2024-TAB"], lectura: ["R-INEGI-DISC"]},
  censo: {datos: ["D-CENSO-2020"], referencia: ["R-CENSO-2020-TAB"], lectura: ["R-INEGI-DISC"]},
  endireh: {datos: ["D-ENDIREH-2016", "D-ENDIREH-2021"], referencia: ["R-ENDIREH-2021-TAB"], lectura: ["R-INEGI-DISC"]},
  endutih: {datos: ["D-ENDUTIH-2025"], referencia: ["R-ENDUTIH-2025-TAB"], lectura: ["R-INEGI-DISC"]},
  enadis: {datos: ["D-ENADIS-2017", "D-ENADIS-2022"], referencia: ["R-ENADIS-2022-TAB"], lectura: ["R-INEGI-DISC"]},
};

// Frase del subtítulo con la selección vigente, para que la figura diga qué
// se está viendo sin volver al panel.
function notaSeleccion(v, anios) {
  const partes = [];
  const comp = COMPARACION_POR_CLAVE[v.comparacion];
  if (comp) partes.push(comp.etiqueta + ".");
  if (v.anio === POR_SEPARADO && anios.length > 1) partes.push(`Ediciones ${anios[0]} a ${anios.at(-1)}.`);
  else if (v.anio && v.anio !== POR_SEPARADO) partes.push(`Edición ${v.anio}.`);
  if (v.entidad && v.entidad !== TODAS && v.entidad !== VER_MAPA) partes.push(`${v.entidad}.`);
  if (v.rangoEdad === POR_SEPARADO) partes.push("Por rango de edad.");
  else if (v.rangoEdad && v.rangoEdad !== AGREGADO) partes.push(`Personas de ${v.rangoEdad} años.`);
  if (v.tipoDiscapacidad && v.tipoDiscapacidad !== TODOS_TIPO_DISC) partes.push(`Dificultad para ${String(v.tipoDiscapacidad).toLowerCase()}.`);
  if (v.decil && v.decil !== TODOS_DECIL) partes.push("Por decil de ingreso del hogar.");
  return partes.join(" ");
}

// Pie de una frase: fuente y qué es cada marca.
function pieDe(fuente, {formato, mapa = false}) {
  const que = mapa
    ? "cada entidad toma el color de su valor y las barras la ordenan"
    : formato === "pesos" ? "cada barra es el ingreso promedio del grupo y el bigote su intervalo de confianza al 95 %"
    : formato === "horas" ? "cada barra son las horas promedio a la semana del grupo y el bigote su intervalo de confianza al 95 %"
    : formato === "conteo" ? "cada barra es el total de personas del grupo, ya expandido con el factor de la encuesta"
    : "cada barra es la proporción dentro de su propio grupo y el bigote su intervalo de confianza al 95 %";
  return `${fuente || "INEGI"}: ${que}.`;
}

// Bloque de fuentes de una sección: lo que declare el tema (o el indicador
// secundario) sobre lo que tiene la encuesta por omisión.
function bloqueFuentes(fuentes, encuesta, propio = null) {
  if (!fuentes) return document.createDocumentFragment();
  const base = FUENTES_POR_ENCUESTA[encuesta] ?? {};
  const f = {...base, ...(propio ?? {})};
  return verificado(fuentes, {
    datos: f.datos ?? [],
    verificadoCon: f.verificadoCon ?? [],
    resultado: f.resultado ?? "",
    referencia: f.referencia ?? [],
    lectura: f.lectura ?? [],
  });
}

// Arma una gráfica completa con su anatomía. `geo` trae la geometría de
// facetas del panel. Con `geo.mapa` la misma figura dibuja mapas en vez de
// barras: es la opción "Ver mapa" del selector de entidad. La sustitución
// ocurre aquí y no en cada llamada porque TODAS las gráficas del tablero pasan
// por esta función, así que cualquier indicador queda disponible en mapa sin
// tocar su sección.
function bloqueGrafica(filas, {comparacion, geo, formato, titulo, subtitulo,
    fuente, explica = null, geoEntidades = null, fuentesBloque = null}) {
  const dims = [geo.facetaCol, geo.facetaFila, geo.dimX].filter(Boolean);

  if (geo.mapa) {
    return bloqueMapa(filas, {comparacion, formato, titulo, subtitulo, fuente, explica,
                              geoEntidades, fuentesBloque});
  }

  const series = prepararSeries(filas, {comparacion, dim: dims, formato});
  if (!series.length) {
    return html`<p class="aviso-vacio">Sin datos para esta combinación de
      filtros. Prueba con otro año o quita el filtro de entidad.</p>`;
  }

  // Facetar por una dimensión con un solo valor no despliega nada y sí parte
  // la gráfica en una columna angosta (los indicadores del Censo solo tienen
  // 2020). Si la dimensión no varía en ESTOS datos, se deja plana.
  const nCol = geo.facetaCol
    ? new Set(series.map((d) => d[geo.facetaCol])).size : 0;
  const nFila = geo.facetaFila
    ? new Set(series.map((d) => d[geo.facetaFila])).size : 0;
  const facetaCol = nCol > 1 ? geo.facetaCol : null;
  const facetaFila = nFila > 1 ? geo.facetaFila : null;

  // Cuando se cruzan las dos dimensiones (año y rango de edad), la rejilla de
  // barras produce doce paneles que no caben en una pantalla; la misma
  // información entra en un heatmap de año por edad.
  const cruzaAnioYEdad = Boolean(facetaCol && facetaFila);

  // Sin faceta de columna pero con desglose por edad, la edad se lee mejor en
  // el eje x que como filas apiladas.
  const dimX = (!facetaCol && facetaFila === "rango_edad")
    ? "rango_edad" : geo.dimX;
  const facetaFilaFinal = dimX === "rango_edad" ? null : facetaFila;

  // Plot ya no escribe título ni pie: los pone la figura, que es lo que la
  // descarga y el índice conocen.
  const grafica = resize((width) => cruzaAnioYEdad
    ? heatmapEdadAnio(series, {comparacion, formato, titulo: "", fuente: "", width})
    : barrasComparadas(series, {
        dim: dimX, dimLabel: ETIQUETA_DIM[dimX] ?? "",
        facetaCol, facetaFila: facetaFilaFinal,
        comparacion, formato, titulo: "", fuente: "", width,
      }));

  return [
    conDescarga(figura({titulo, subtitulo, pie: pieDe(fuente, {formato})}, [grafica, avisoMuestra(series)])),
    explicacion(explica),
    fuentesBloque,
    tablaDatos(series, {
      dim: dims[0] ?? "serie",
      dimLabel: ETIQUETA_DIM[dims[0]] ?? "Grupo", formato,
    }),
  ];
}

// Dibuja el indicador en el territorio: un mapa por serie de la comparación,
// con escala compartida, y las barras por entidad que resuelven lo que un
// mapa no: comparar dos series estado por estado.
function bloqueMapa(filas, {comparacion, formato, titulo, subtitulo, fuente,
    explica = null, geoEntidades = null, fuentesBloque = null}) {
  if (!geoEntidades) {
    return html`<p class="aviso-vacio">El mapa no está disponible en esta página.</p>`;
  }

  const comp = COMPARACION_POR_CLAVE[comparacion];
  const series = prepararSeries(filas, {comparacion, dim: "entidad", formato});
  if (!series.length) {
    return html`<p class="aviso-vacio">Sin datos para esta combinación de filtros.</p>`;
  }

  const etiquetaValor = formato === "pesos" ? "Ingreso"
    : formato === "conteo" ? "Personas" : "Porcentaje";

  // prepararSeries devuelve el valor en `pct` sea cual sea el formato.
  const grupos = (comp?.series ?? []).map((s) => {
    const foco = series.filter((d) => d.serie === s);
    return {
      etiqueta: s,
      valores: new Map(foco.map((d) => [d.entidad, d.pct])),
      // `num`, no `den`: quienes cumplen la condición, ya expandido.
      poblacion: formato === "pct"
        ? new Map(foco.map((d) => [d.entidad, d.num])) : null,
      foco,
    };
  }).filter((g) => g.foco.length >= 2);

  if (!grupos.length) {
    return html`<p class="aviso-vacio">No hay suficientes entidades con dato para dibujar el mapa.</p>`;
  }

  return [
    conDescarga(figura({titulo, subtitulo, pie: pieDe(fuente, {formato, mapa: true})}, [
      resize((width) => mapasMultiples(geoEntidades, grupos, {
        titulo: "", fuente: "", formato, etiquetaValor, width,
      })),
      resize((width) => barrasPorEntidad(series, {
        comparacion, formato, width, titulo: "", fuente: "",
      })),
      avisoMuestra(series),
    ])),
    explicacion(explica),
    fuentesBloque,
    tablaDatos(series, {dim: "entidad", dimLabel: "Entidad", formato}),
  ];
}

// --- Secciones con filtros propios ------------------------------------------
// Cada sección tiene su propio panel y se repinta sola: las fuentes no
// comparten ediciones (ENIGH 2020-2024, Censo solo 2020, ENDIREH 2021) y un
// estado válido para una sección producía geometrías imposibles en otra.
function seccionConPanel({numero, titulo, datos, fuente, construir, edadInicial = AGREGADO,
    conEntidad = null, conDecil = true, conMapa = false, extras = []}) {
  if (!datos.length) return null;

  const panel = panelFiltros(datos, {fuente, edadInicial,
                                     mostrarEntidad: conEntidad,
                                     mostrarDecil: conDecil,
                                     mostrarMapa: conMapa});
  for (const ex of extras) {
    ex.addEventListener("input", () => pintar());
  }
  const cuerpo = html`<div class="seccion-cuerpo"></div>`;
  const anios = [...new Set(datos.map((d) => String(d.anio)))].sort();

  function pintar() {
    const v = panel.value;
    const geo = geometria(v, {aniosDisponibles: anios});
    const nodos = construir({v, geo, anios});
    cuerpo.replaceChildren(...nodos.flat(Infinity).filter(Boolean));
  }
  panel.addEventListener("input", pintar);
  pintar();

  return html`<section class="seccion-tablero">
    ${seccion({numero, titulo})}
    ${panel}
    ${extras.length ? html`<div class="panel-filtros">${extras}</div>` : ""}
    ${cuerpo}
  </section>`;
}

const numero = (i) => String(i + 1).padStart(2, "0");

// Títulos de las secciones de un tema, en el orden en que se dibujan. Los
// usa el generador de cascarones para escribir las anclas del índice con el
// MISMO texto que la cabecera de cada sección.
export function titulosDeSecciones(clave) {
  const tema = CATALOGO[clave];
  if (!tema) return [];
  const t = [tema.indicadorPrincipal];
  if (tema.bloques) t.push(...tema.bloques.map((b) => b.titulo));
  else if (tema.secundarios?.length) t.push("Indicadores relacionados");
  if (tema.ranking) t.push(tema.ranking.titulo ?? "Ranking");
  if (tema.cruce) t.push(tema.cruce.titulo ?? "Cruce");
  return t;
}

// Secciones de un tema, cada una un nodo listo para `display`. `datos` son
// TODAS las filas del archivo de indicadores; aquí se recortan por encuesta e
// indicador. `datosTipoDisc`/`datosDecil` vienen de archivos aparte porque
// multiplican el tamaño de los datos y la mayoría de las páginas no los usa.
// `fuentes` es el catálogo de src/data/fuentes.csv para el pie de fuentes.
export function seccionesTema(clave, datos, {geoEntidades = null,
    datosTipoDisc = null, datosDecil = null, fuentes = null} = {}) {
  const tema = CATALOGO[clave];
  if (!tema) return [html`<p>Tema desconocido: ${clave}</p>`];

  const fuente = tema.fuentePrincipal;
  const todo = datos.concat(datosTipoDisc ?? [], datosDecil ?? []);
  const datosFuente = todo.filter((d) => d.encuesta === fuente);
  const principales = datosFuente.filter((d) => d.indicador === tema.indicadorPrincipal);
  const titulos = titulosDeSecciones(clave);
  let n = 0;

  // --- Sección 1: el indicador principal, con sus KPIs -------------------
  const seccionPrincipal = seccionConPanel({
    numero: numero(n++),
    titulo: titulos[0],
    datos: principales,
    fuente,
    conMapa: Boolean(geoEntidades),
    edadInicial: tema.abrePorEdad ? POR_SEPARADO : AGREGADO,
    construir: ({v, geo, anios}) => {
      const filas = filtrar(datosFuente, {
        indicador: tema.indicadorPrincipal,
        anio: v.anio, entidad: v.entidad, rangoEdad: v.rangoEdad,
        tipoDiscapacidad: v.tipoDiscapacidad,
        decil: v.decil,
      });

      // Las tarjetas resumen SIEMPRE una sola edición: al comparar ediciones
      // se toma la más reciente y la tarjeta lo dice.
      const anioKpi = v.anio === POR_SEPARADO ? anios.at(-1) : v.anio;
      const filasKpi = filas.filter((d) => String(d.anio) === String(anioKpi));
      const total = prepararSeries(filasKpi, {
        comparacion: v.comparacion, dim: null, formato: tema.formato,
      });
      const brecha = brechaDe(total, v.comparacion, {formato: tema.formato});

      const tarjetas = [];
      if (brecha) {
        tarjetas.push({etiqueta: `Brecha ${anioKpi}`, cifra: brecha.texto,
                       nota: brecha.detalle});
      }
      for (const s of total) {
        tarjetas.push({
          etiqueta: s.serie,
          cifra: formatear(s.pct, tema.formato),
          nota: `${s.casos.toLocaleString("es-MX")} casos en muestra, ${anioKpi}`,
        });
      }

      return [
        kpis(tarjetas),
        bloqueGrafica(filas, {
          comparacion: v.comparacion, geo, formato: tema.formato,
          titulo: tema.indicadorPrincipal,
          subtitulo: notaSeleccion(v, anios),
          fuente: filas[0]?.fuente ?? "",
          explica: tema.explica,
          geoEntidades,
          fuentesBloque: bloqueFuentes(fuentes, fuente, tema.fuentes),
        }),
      ];
    },
  });

  // --- Secciones de indicadores relacionados, una por bloque -------------
  const construirSeccion = (titulo, lista) => {
    const datosB = lista.flatMap((sec) =>
      todo.filter((d) => d.encuesta === sec.encuesta &&
                         d.indicador === sec.indicador));
    if (!datosB.length) return null;

    return seccionConPanel({
      numero: numero(n++),
      titulo,
      datos: datosB,
      // El panel se rige por la fuente menos permisiva de las involucradas.
      fuente: lista[0]?.encuesta ?? fuente,
      conMapa: Boolean(geoEntidades),
      construir: ({v}) => {
        const tarjetas = [];
        const aniosB = [...new Set(datosB.map((d) => String(d.anio)))].sort();
        for (const sec of lista) {
          const fsec = todo.filter(
            (d) => d.encuesta === sec.encuesta && d.indicador === sec.indicador
          );
          const compsOk = FUENTES[sec.encuesta]?.comparaciones ?? [];
          // Si la comparación activa no aplica a la fuente del secundario, se
          // omite en vez de dibujar una gráfica vacía.
          if (!compsOk.includes(v.comparacion)) continue;

          // Cada indicador resuelve su propia geometría con SUS años.
          const aniosSec = [...new Set(fsec.map((d) => String(d.anio)))].sort();
          const geoSec = geometria(v, {aniosDisponibles: aniosSec});

          const ffil = filtrar(fsec, {
            anio: v.anio, entidad: v.entidad, rangoEdad: v.rangoEdad,
            tipoDiscapacidad: v.tipoDiscapacidad,
            decil: v.decil,
          });
          if (!ffil.length) continue;

          tarjetas.push(html`<div class="bloque-indicador">${bloqueGrafica(ffil, {
            comparacion: v.comparacion, geo: geoSec,
            formato: sec.formato ?? "pct",
            titulo: sec.indicador,
            subtitulo: [sec.nota ? String(sec.nota).replace(/\s+/g, " ").trim() : "", notaSeleccion(v, aniosSec)].filter(Boolean).join(" "),
            fuente: ffil[0]?.fuente ?? "",
            explica: sec.explica,
            geoEntidades,
            fuentesBloque: bloqueFuentes(fuentes, sec.encuesta, sec.fuentes ?? tema.fuentes),
          })}</div>`);
        }
        if (!tarjetas.length) {
          return [html`<p class="aviso-vacio">Ningún indicador de esta
            sección admite esta combinación de filtros.</p>`];
        }
        // Rejilla de dos columnas, con la primera gráfica a ancho completo
        // cuando el total es impar: 1 → 1; 3 → 1 + 2; 5 → 1 + 2 + 2.
        if (tarjetas.length === 1) {
          return [html`<div class="grid">${tarjetas}</div>`];
        }
        if (tarjetas.length % 2 === 1) {
          const [primera, ...resto] = tarjetas;
          return [
            html`<div class="grid">${primera}</div>`,
            html`<div class="grid grid-cols-2">${resto}</div>`,
          ];
        }
        return [html`<div class="grid grid-cols-2">${tarjetas}</div>`];
      },
    });
  };

  const seccionesSecundarias = tema.bloques
    ? tema.bloques.map((b) => construirSeccion(b.titulo, b.indicadores))
    : tema.secundarios?.length
      ? [construirSeccion("Indicadores relacionados", tema.secundarios)]
      : [];

  // --- Ranking: muchas categorías de pocos datos cada una -----------------
  const seccionRanking = tema.ranking ? (() => {
    const grupos = tema.ranking.grupos ?? [];
    const indicadoresRanking = grupos.flatMap((g) => g.indicadores);
    const datosRank = todo.filter(
      (d) => d.encuesta === (tema.ranking.encuesta ?? fuente) &&
             indicadoresRanking.includes(d.indicador));
    if (!datosRank.length) return null;

    return seccionConPanel({
      numero: numero(n++),
      titulo: tema.ranking.titulo ?? "Ranking",
      datos: datosRank,
      fuente: tema.ranking.encuesta ?? fuente,
      // El ranking ya usa el eje vertical para las categorías.
      conDecil: false,
      construir: ({v, anios}) => {
        const tarjetas = [];
        for (const grupo of grupos) {
          const fdat = filtrar(
            datosRank.filter((d) => grupo.indicadores.includes(d.indicador)), {
              anio: v.anio, entidad: v.entidad, rangoEdad: v.rangoEdad,
              tipoDiscapacidad: v.tipoDiscapacidad,
            });
          if (!fdat.length) continue;

          const series = prepararSeries(fdat, {
            comparacion: v.comparacion, dim: "indicador",
            formato: tema.formato ?? "pct",
          }).map((d) => ({...d, indicador: grupo.recorta
            ? d.indicador.replace(grupo.recorta, "").replace(/ en los últimos 12 meses$/, "")
            : d.indicador}));

          tarjetas.push(html`<div class="bloque-indicador">
            ${conDescarga(figura({titulo: grupo.nombre, subtitulo: notaSeleccion(v, anios),
                pie: `${fdat[0]?.fuente ?? "INEGI"}: cada barra es la proporción dentro de su grupo, ordenada por la brecha entre las dos series.`}, [
              resize((width) => rankingComparado(series, {
                dim: "indicador", dimLabel: grupo.dimLabel ?? "Agresor",
                comparacion: v.comparacion, formato: tema.formato ?? "pct",
                titulo: "", fuente: "",
                limite: tema.ranking.limite ?? 20, width,
              })),
              avisoMuestra(series),
            ]))}
            ${explicacion(grupo.explica ?? tema.ranking.explica)}
            ${bloqueFuentes(fuentes, tema.ranking.encuesta ?? fuente, tema.fuentes)}
            ${tablaDatos(series, {dim: "indicador",
                                  dimLabel: grupo.dimLabel ?? "Agresor",
                                  formato: tema.formato ?? "pct"})}
          </div>`);
        }
        if (!tarjetas.length) {
          return [html`<p class="aviso-vacio">Sin datos para esta combinación de filtros.</p>`];
        }
        // Uno debajo de otro a ancho completo: los grupos tienen distinto
        // número de filas y en dos columnas quedaría un hueco.
        return tarjetas.map((t) => html`<div class="grid">${t}</div>`);
      },
    });
  })() : null;

  // --- Cruce: matriz de dos dimensiones donde el color es la brecha -------
  const seccionCruce = tema.cruce ? (() => {
    const grupos = tema.cruce.grupos ?? [];
    const todosInd = grupos.flatMap((g) => g.indicadores ?? []);
    const datosCruce = todo.filter(
      (d) => d.encuesta === (tema.cruce.encuesta ?? fuente) &&
             todosInd.includes(d.indicador));
    if (!datosCruce.length) return null;

    return seccionConPanel({
      numero: numero(n++),
      titulo: tema.cruce.titulo ?? "Cruce",
      datos: datosCruce,
      fuente: tema.cruce.encuesta ?? fuente,
      conDecil: false,
      construir: ({v, anios}) => {
        const comp = COMPARACION_POR_CLAVE[v.comparacion];
        const series = comp?.series ?? [];
        const tarjetas = [];

        for (const grupo of grupos) {
          const fdat = filtrar(
            datosCruce.filter((d) => grupo.indicadores.includes(d.indicador)), {
              anio: v.anio, entidad: v.entidad, rangoEdad: v.rangoEdad,
              tipoDiscapacidad: v.tipoDiscapacidad,
            });
          if (!fdat.length) continue;

          const preparadas = prepararSeries(fdat, {
            comparacion: v.comparacion, dim: "indicador", formato: "pct",
          });

          const celdas = new Map();
          for (const d of preparadas) {
            const fila = grupo.fila(d.indicador);
            const col = grupo.col(d.indicador);
            if (!fila || !col) continue;
            const k = `${fila}||${col}`;
            if (!celdas.has(k)) {
              celdas.set(k, {fila, col, a: null, b: null, fragil: false});
            }
            const c = celdas.get(k);
            if (d.serie === series[0]) c.a = d.pct;
            if (d.serie === series[1]) c.b = d.pct;
            if (d.fragil) c.fragil = true;
          }
          const lista = [...celdas.values()].map((c) => ({
            ...c,
            // Sin las dos series no hay brecha que calcular.
            razon: (c.a > 0 && c.b > 0) ? c.a / c.b : NaN,
          }));
          if (!lista.length) continue;

          tarjetas.push(html`<div class="bloque-indicador">
            ${conDescarga(figura({titulo: grupo.nombre,
                subtitulo: [grupo.subtitulo ?? "", notaSeleccion(v, anios)].filter(Boolean).join(" "),
                pie: `${fdat[0]?.fuente ?? "INEGI"}: cada celda es la razón entre las dos series; más de 1 es más frecuente en la primera.`}, [
              resize((width) => heatmapBrecha(lista, {
                titulo: "", subtitulo: "", fuente: "",
                filaLabel: grupo.filaLabel ?? "Agresor",
                colLabel: grupo.colLabel ?? "Tipo de violencia",
                width,
              })),
            ]))}
            ${explicacion(grupo.explica ?? tema.cruce.explica)}
            ${bloqueFuentes(fuentes, tema.cruce.encuesta ?? fuente, tema.fuentes)}
          </div>`);
        }

        if (!tarjetas.length) {
          return [html`<p class="aviso-vacio">Sin datos para esta combinación de filtros.</p>`];
        }
        return tarjetas.map((t) => html`<div class="grid">${t}</div>`);
      },
    });
  })() : null;

  return [seccionPrincipal, ...seccionesSecundarias, seccionRanking, seccionCruce]
    .map((s) => s ?? document.createDocumentFragment());
}

// Compatibilidad: la página entera en un solo nodo, para quien no use las
// anclas de índice.
export function dashboardTema(clave, datos, opciones = {}) {
  const tema = CATALOGO[clave];
  if (!tema) return html`<p>Tema desconocido: ${clave}</p>`;
  return html`<div class="tablero-tema">${seccionesTema(clave, datos, opciones)}</div>`;
}
