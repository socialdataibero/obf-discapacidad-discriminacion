---
title: Trabajo según el Censo
---

<p class="capitulo-antetitulo">Censo 2020</p>

# Trabajo según el Censo

<p class="hero-entrada">El Censo mide lo mismo que la ENIGH con un instrumento distinto y una muestra mil veces más grande, así que sirve de verificación. Además es la única fuente con desagregación municipal.</p>

```js
import {seccionesTema} from "../../components/tablero.js";
import {catalogo} from "../../components/fuentes.js";
import {verTambien} from "../../components/navegacion.js";
const indicadores = await FileAttachment("../../data/principal/censo.csv").csv({typed: true});
const geoEntidades = await FileAttachment("../../data/mx_entidades.json").json();
const fuentes = catalogo(await FileAttachment("../../data/fuentes.csv").csv());
```

```js
const secciones = seccionesTema("trabajo-censo", indicadores, {geoEntidades, fuentes});
```

<h2 id="poblacion-ocupada" class="toc-anchor">Población ocupada</h2>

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
    "ruta": "/encuestas/censo/numeralia-censo",
    "titulo": "Numeralia",
    "nota": "La misma cifra de la portada, pero con filtros: cuántas personas hay en cada grupo, y cómo cambia la prevalencia de discapacidad por edad, entidad y dominio de dificultad.."
  },
  {
    "ruta": "/encuestas/censo/educacion-censo",
    "titulo": "Educación según el Censo",
    "nota": "El Censo mide escolaridad con una muestra mil veces más grande que cualquier encuesta y con desagregación municipal, así que sirve de verificación cruzada de los indicadores de ENIGH y ENADIS.."
  }
]));
```
