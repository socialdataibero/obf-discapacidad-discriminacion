---
title: Quién ejerce la violencia
---

<p class="capitulo-antetitulo">ENDIREH</p>

# Quién ejerce la violencia

<p class="hero-entrada">La misma violencia se lee distinto según quién la ejerce. Para una mujer con discapacidad que depende de alguien para bañarse, comer o salir, que ese alguien sea el agresor cambia por completo lo que significa denunciar o irse. Cada barra tiene su propio denominador: solo entran las mujeres expuestas a ese ámbito.</p>

```js
import {seccionesTema} from "../../components/tablero.js";
import {catalogo} from "../../components/fuentes.js";
import {verTambien} from "../../components/navegacion.js";
const indicadores = await FileAttachment("../../data/principal/endireh.csv").csv({typed: true});
const geoEntidades = await FileAttachment("../../data/mx_entidades.json").json();
const fuentes = catalogo(await FileAttachment("../../data/fuentes.csv").csv());
```

```js
const secciones = seccionesTema("agresor", indicadores, {geoEntidades, fuentes});
```

<h2 id="violencia-de-la-pareja-en-los-ultimos-12-meses" class="toc-anchor">Violencia de la pareja en los últimos 12 meses</h2>

```js
display(secciones[0]);
```

---

<h2 id="los-otros-ambitos-donde-ocurre" class="toc-anchor">Los otros ámbitos donde ocurre</h2>

```js
display(secciones[1]);
```


---

```js
display(verTambien([
  {
    "ruta": "/encuestas/endireh/autonomia",
    "titulo": "Tipos de violencia",
    "nota": "ENDIREH entrevista únicamente a mujeres de 15 años o más, así que esta sección compara mujeres con y sin discapacidad; no hay hombres como término de comparación."
  }
]));
```
