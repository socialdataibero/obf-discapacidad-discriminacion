---
title: Discriminación vivida
---

<p class="capitulo-antetitulo">ENADIS</p>

# Discriminación vivida

<p class="hero-entrada">El resto del tablero mide desigualdades de resultado: quién trabaja, quién gana cuánto, quién sabe leer. Esta sección mide algo distinto y más directo: a quién le negaron un derecho.</p>

```js
import {seccionesTema} from "../../components/tablero.js";
import {catalogo} from "../../components/fuentes.js";
import {verTambien} from "../../components/navegacion.js";
const indicadores = await FileAttachment("../../data/principal/enadis.csv").csv({typed: true});
const fuentes = catalogo(await FileAttachment("../../data/fuentes.csv").csv());
```

```js
const secciones = seccionesTema("discriminacion", indicadores, {fuentes});
```

<h2 id="le-negaron-injustificadamente-algun-derecho" class="toc-anchor">Le negaron injustificadamente algún derecho</h2>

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
    "ruta": "/encuestas/enadis/educacion",
    "titulo": "Educación",
    "nota": "El analfabetismo es un rezago acumulado: habla de la escuela a la que estas mujeres pudieron o no entrar hace décadas, no de la de hoy."
  },
  {
    "ruta": "/encuestas/enadis/trabajo-enadis",
    "titulo": "Trabajo según la ENADIS",
    "nota": "La ENADIS también mide condición de actividad, lo que permite contrastar sus cifras con las de la ENIGH y el Censo.."
  }
]));
```
