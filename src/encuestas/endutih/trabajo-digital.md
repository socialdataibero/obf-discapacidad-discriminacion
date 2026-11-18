---
title: Internet para trabajar y capacitarse
---

<p class="capitulo-antetitulo">ENDUTIH</p>

# Internet para trabajar y capacitarse

<p class="hero-entrada">Qué tanto se usa internet como herramienta de trabajo y de formación. Todos los indicadores de esta página se calculan entre quienes ya usan internet, así que miden aprovechamiento y no acceso.</p>

```js
import {seccionesTema} from "../../components/tablero.js";
import {catalogo} from "../../components/fuentes.js";
import {verTambien} from "../../components/navegacion.js";
const indicadores = await FileAttachment("../../data/principal/endutih.csv").csv({typed: true});
const geoEntidades = await FileAttachment("../../data/mx_entidades.json").json();
const indicadoresTipoDisc = await FileAttachment("../../data/tipo_disc/trabajo-digital.csv").csv({typed: true});
const fuentes = catalogo(await FileAttachment("../../data/fuentes.csv").csv());
```

```js
const secciones = seccionesTema("trabajo-digital", indicadores, {geoEntidades, datosTipoDisc: indicadoresTipoDisc, fuentes});
```

<h2 id="usa-internet-para-capacitarse-para-el-trabajo" class="toc-anchor">Usa internet para capacitarse para el trabajo</h2>

```js
display(secciones[0]);
```

---

<h2 id="internet-como-herramienta-de-trabajo" class="toc-anchor">Internet como herramienta de trabajo</h2>

```js
display(secciones[1]);
```

---

<h2 id="buscar-empleo-y-aprender" class="toc-anchor">Buscar empleo y aprender</h2>

```js
display(secciones[2]);
```


---

```js
display(verTambien([
  {
    "ruta": "/encuestas/endutih/uso-digital",
    "titulo": "Quién usa internet y con qué",
    "nota": "La ENIGH mide si el hogar tiene conexión; la ENDUTIH, si la persona la usa."
  },
  {
    "ruta": "/encuestas/endutih/autonomia-digital",
    "titulo": "Dinero, trámites y riesgos en línea",
    "nota": "Manejar dinero, hacer trámites y buscar información por internet son formas de autonomía que dependen de la conexión."
  }
]));
```
