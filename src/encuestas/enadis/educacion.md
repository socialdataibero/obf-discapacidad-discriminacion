---
title: Educación
---

<p class="capitulo-antetitulo">ENADIS</p>

# Educación

<p class="hero-entrada">El analfabetismo es un rezago acumulado: habla de la escuela a la que estas mujeres pudieron o no entrar hace décadas, no de la de hoy. Por eso conviene leerlo junto al rango de edad.</p>

```js
import {seccionesTema} from "../../components/tablero.js";
import {catalogo} from "../../components/fuentes.js";
import {verTambien} from "../../components/navegacion.js";
const indicadores = await FileAttachment("../../data/principal/enadis.csv").csv({typed: true});
const indicadoresTipoDisc = await FileAttachment("../../data/tipo_disc/educacion.csv").csv({typed: true});
const fuentes = catalogo(await FileAttachment("../../data/fuentes.csv").csv());
```

```js
const secciones = seccionesTema("educacion", indicadores, {datosTipoDisc: indicadoresTipoDisc, fuentes});
```

<h2 id="no-sabe-leer-ni-escribir" class="toc-anchor">No sabe leer ni escribir</h2>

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
    "ruta": "/encuestas/enadis/trabajo-enadis",
    "titulo": "Trabajo según la ENADIS",
    "nota": "La ENADIS también mide condición de actividad, lo que permite contrastar sus cifras con las de la ENIGH y el Censo.."
  }
]));
```
