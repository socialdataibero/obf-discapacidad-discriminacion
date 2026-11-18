---
title: Trabajo según la ENADIS
---

<p class="capitulo-antetitulo">ENADIS</p>

# Trabajo según la ENADIS

<p class="hero-entrada">La ENADIS también mide condición de actividad, lo que permite contrastar sus cifras con las de la ENIGH y el Censo.</p>

```js
import {seccionesTema} from "../../components/tablero.js";
import {catalogo} from "../../components/fuentes.js";
import {verTambien} from "../../components/navegacion.js";
const indicadores = await FileAttachment("../../data/principal/enadis.csv").csv({typed: true});
const fuentes = catalogo(await FileAttachment("../../data/fuentes.csv").csv());
```

```js
const secciones = seccionesTema("trabajo-enadis", indicadores, {fuentes});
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
    "ruta": "/encuestas/enadis/discriminacion",
    "titulo": "Discriminación vivida",
    "nota": "El resto del tablero mide desigualdades de resultado: quién trabaja, quién gana cuánto, quién sabe leer."
  },
  {
    "ruta": "/encuestas/enadis/educacion",
    "titulo": "Educación",
    "nota": "El analfabetismo es un rezago acumulado: habla de la escuela a la que estas mujeres pudieron o no entrar hace décadas, no de la de hoy."
  }
]));
```
