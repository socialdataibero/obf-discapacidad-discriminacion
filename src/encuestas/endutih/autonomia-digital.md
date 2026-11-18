---
title: Dinero, trámites y riesgos en línea
---

<p class="capitulo-antetitulo">ENDUTIH</p>

# Dinero, trámites y riesgos en línea

<p class="hero-entrada">Manejar dinero, hacer trámites y buscar información por internet son formas de autonomía que dependen de la conexión. El último bloque reúne los riesgos de estar en línea: fraude, privacidad y calidad del servicio.</p>

```js
import {seccionesTema} from "../../components/tablero.js";
import {catalogo} from "../../components/fuentes.js";
import {verTambien} from "../../components/navegacion.js";
const indicadores = await FileAttachment("../../data/principal/endutih.csv").csv({typed: true});
const geoEntidades = await FileAttachment("../../data/mx_entidades.json").json();
const indicadoresTipoDisc = await FileAttachment("../../data/tipo_disc/autonomia-digital.csv").csv({typed: true});
const fuentes = catalogo(await FileAttachment("../../data/fuentes.csv").csv());
```

```js
const secciones = seccionesTema("autonomia-digital", indicadores, {geoEntidades, datosTipoDisc: indicadoresTipoDisc, fuentes});
```

<h2 id="uso-banca-electronica" class="toc-anchor">Usó banca electrónica</h2>

```js
display(secciones[0]);
```

---

<h2 id="manejar-dinero-por-internet" class="toc-anchor">Manejar dinero por internet</h2>

```js
display(secciones[1]);
```

---

<h2 id="que-tanto-se-domina-la-herramienta" class="toc-anchor">Qué tanto se domina la herramienta</h2>

```js
display(secciones[2]);
```

---

<h2 id="gobierno-y-salud" class="toc-anchor">Gobierno y salud</h2>

```js
display(secciones[3]);
```

---

<h2 id="riesgos-de-estar-en-linea" class="toc-anchor">Riesgos de estar en línea</h2>

```js
display(secciones[4]);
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
    "ruta": "/encuestas/endutih/trabajo-digital",
    "titulo": "Internet para trabajar y capacitarse",
    "nota": "Qué tanto se usa internet como herramienta de trabajo y de formación."
  }
]));
```
