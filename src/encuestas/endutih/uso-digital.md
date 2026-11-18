---
title: Quién usa internet y con qué
---

<p class="capitulo-antetitulo">ENDUTIH</p>

# Quién usa internet y con qué

<p class="hero-entrada">La ENIGH mide si el hogar tiene conexión; la ENDUTIH, si la persona la usa. Esta página reúne los indicadores de acceso personal: internet, computadora y celular, y con qué tipo de equipo.</p>

```js
import {seccionesTema} from "../../components/tablero.js";
import {catalogo} from "../../components/fuentes.js";
import {verTambien} from "../../components/navegacion.js";
const indicadores = await FileAttachment("../../data/principal/endutih.csv").csv({typed: true});
const geoEntidades = await FileAttachment("../../data/mx_entidades.json").json();
const indicadoresTipoDisc = await FileAttachment("../../data/tipo_disc/uso-digital.csv").csv({typed: true});
const fuentes = catalogo(await FileAttachment("../../data/fuentes.csv").csv());
```

```js
const secciones = seccionesTema("uso-digital", indicadores, {geoEntidades, datosTipoDisc: indicadoresTipoDisc, fuentes});
```

<h2 id="usa-internet" class="toc-anchor">Usa internet</h2>

```js
display(secciones[0]);
```

---

<h2 id="con-que-dispositivo" class="toc-anchor">Con qué dispositivo</h2>

```js
display(secciones[1]);
```

---

<h2 id="cuanto-cuesta-estar-conectado" class="toc-anchor">Cuánto cuesta estar conectado</h2>

```js
display(secciones[2]);
```


---

```js
display(verTambien([
  {
    "ruta": "/encuestas/endutih/trabajo-digital",
    "titulo": "Internet para trabajar y capacitarse",
    "nota": "Qué tanto se usa internet como herramienta de trabajo y de formación."
  },
  {
    "ruta": "/encuestas/endutih/autonomia-digital",
    "titulo": "Dinero, trámites y riesgos en línea",
    "nota": "Manejar dinero, hacer trámites y buscar información por internet son formas de autonomía que dependen de la conexión."
  }
]));
```
