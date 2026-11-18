---
title: Tipos de violencia
---

<p class="capitulo-antetitulo">ENDIREH</p>

# Tipos de violencia

<p class="hero-entrada">ENDIREH entrevista únicamente a mujeres de 15 años o más, así que esta sección compara mujeres con y sin discapacidad; no hay hombres como término de comparación. El desglose por edad no es opcional aquí: sin él, las cifras se invierten.</p>

```js
import {seccionesTema} from "../../components/tablero.js";
import {catalogo} from "../../components/fuentes.js";
import {verTambien} from "../../components/navegacion.js";
const indicadores = await FileAttachment("../../data/principal/endireh.csv").csv({typed: true});
const geoEntidades = await FileAttachment("../../data/mx_entidades.json").json();
const fuentes = catalogo(await FileAttachment("../../data/fuentes.csv").csv());
```

```js
const secciones = seccionesTema("autonomia", indicadores, {geoEntidades, fuentes});
```

<h2 id="violencia-total-en-los-ultimos-12-meses" class="toc-anchor">Violencia total en los últimos 12 meses</h2>

```js
display(secciones[0]);
```

---

<h2 id="indicadores-relacionados" class="toc-anchor">Indicadores relacionados</h2>

```js
display(secciones[1]);
```


---

```js
display(verTambien([
  {
    "ruta": "/encuestas/endireh/agresor",
    "titulo": "Quién ejerce la violencia",
    "nota": "La misma violencia se lee distinto según quién la ejerce."
  }
]));
```
