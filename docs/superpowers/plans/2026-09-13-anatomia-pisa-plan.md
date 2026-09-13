# Plan: llevar la anatomía del Observatorio PISA a discriminacion-mujeres

Fecha: 2026-09-13. Referencia: `Z:\SocialDataIbero\Framework\PISA` en
`387a95d` (33 commits de diseño de la otra persona) más los dos commits locales
de verificación (`170bb09`, `c3e43bb`). Las lecciones 53 a 95 de
`lecciones-tablero.md` describen cada pieza.

## Qué se conserva de mujeres

- El modelo de datos (tabla larga `num/den/casos/ee` por sexo × discapacidad ×
  entidad × edad) y los data loaders, que no corren en el build.
- El renderer único `tablero.js` con `CATALOGO`: 17 páginas cascarón. Se
  adapta por dentro; no se reescribe página por página.
- Las cuatro comparaciones fijas y su paleta (2 tonos × 2 intensidades,
  validada), la textura de frágiles y los intervalos de confianza.
- La ilustración de portada (`book-cover-brecha`) y las tres gráficas de la
  portada.
- Las dos páginas de metodología (aquí son contenido, no borrador).

## Fase 1: chrome y sistema visual

1. `custom-style.css` = hoja de PISA + bloques que solo existen en mujeres
   (ilustración de portada, `.tablero-tema`, `.mapas-*`, `.aviso-muestra`,
   `.filtro-tipo-disc`, `.panel-nota`, `.nota-portada`, `.subtitulo-portada`).
   Regla: los selectores que están en las dos hojas se toman de PISA.
2. `observablehq.config.js` con la estructura de PISA: `BASE`, `SITE_URL`,
   `DESCRIPCIONES` por ruta (sacadas de `CATALOGO[x].entrada`),
   `globalStylesheets`, `toc: {label}`, «Inicio» en `pages`, `head` como
   función con favicon SVG, Open Graph, tema guardado y los arreglos de
   accesibilidad; pie con la fila institucional (IBERO y Social Data Ibero;
   INIDE es de PISA) y tres columnas.
3. `src/index.md` con la portada de PISA (hero, cubierta con la ilustración
   propia, fila institucional, ficha editorial, cita) y las tres gráficas de
   siempre en tarjetas con la anatomía de sección.
4. Imágenes: `favicon.svg` (símbolo de Social Data), logo IBERO, imagen Open
   Graph 1200×630 generada.
5. `deploy.yml` de PISA sin Python (los CSV están versionados), con `sed`
   para `lang="es"` y `maximum-scale`, copia de la imagen OG y `.nojekyll`.
6. `CITATION.cff` alineado con la portada.

## Fase 2: componentes y anatomía de sección

1. Copiar `fuentes.js`, `descargar.js`, `navegacion.js`; portar de `base.js`
   el modo claro/oscuro (`MODO`, `aplicarModo`, `alCambiarModo`) con paletas
   oscuras para los cuatro grupos, y `animar`.
2. `tablero.js`: cada bloque de gráfica sale como figura con la anatomía
   (`<figure class="grafica-tablero">`, título en rojo, subtítulo con la
   selección vigente, pie de una frase, botón de descarga) y debajo, en este
   orden, «¿Qué quiere decir este análisis?», «Fuentes y verificación» y «Ver
   los datos». Plot deja de escribir `title`/`caption`.
3. Panel: controles dentro de `.panel-campos` para heredar la rejilla y las
   etiquetas de PISA. Sin cambio de lógica.
4. Secciones con título igual al del índice: `seccionesTema()` devuelve una
   lista y `scripts/generar_paginas.mjs` escribe los cascarones con
   `<h2 class="toc-anchor">` por sección, generados desde `CATALOGO`.
5. `verTambien()` al pie de cada página con las otras del mismo grupo.

## Fase 3: fuentes de consulta y verificación

1. `src/data/fuentes.csv` con las fuentes de datos (INEGI, por programa y
   edición, con URL comprobada), las de verificación (tabulados y comunicados
   oficiales) y lecturas (CONAPRED, CNDH, artículos).
2. `src/data/verificaciones.csv` con cifras oficiales transcritas de los
   tabulados del INEGI para cada encuesta, y `src/data/verificar_fuentes.py`
   que las compara con los CSV del tablero. Solo entran cifras cuyo corte
   coincide con el del tablero (mismo universo de edad y definición de
   discapacidad); lo demás va como «referencia más cercana».
3. Cada bloque de fuentes del tablero cita la fuente de datos de la encuesta,
   la cifra verificada con su resultado, y lecturas.

## Fase 4: baterías y publicación

1. `scripts/verificar_render.mjs`, `verificar_filtros.mjs`,
   `verificar_a11y.mjs`, `verificar_paleta.mjs` adaptados a estas páginas;
   `npm run verificar:todo`.
2. `npm run clean && npm run build` antes de cada corrida.
3. Commit por fase y push a `origin/main` (autorizado por el usuario para
   este repositorio), que dispara GitHub Pages en
   https://socialdataibero.github.io/obf-discapacidad-discriminacion/.
