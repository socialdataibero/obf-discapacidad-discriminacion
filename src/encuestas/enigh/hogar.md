---
title: Jefatura del hogar
---

<p class="capitulo-antetitulo">ENIGH</p>

# Jefatura del hogar

<p class="hero-entrada">Quién encabeza el hogar es una posición declarada en la encuesta, no una carencia: una jefatura femenina alta no es en sí misma buena ni mala señal. En México suele corresponder a hogares sin cónyuge varón.</p>

```js
import {seccionesTema} from "../../components/tablero.js";
import {catalogo} from "../../components/fuentes.js";
import {verTambien} from "../../components/navegacion.js";
const indicadores = await FileAttachment("../../data/principal/enigh.csv").csv({typed: true});
const geoEntidades = await FileAttachment("../../data/mx_entidades.json").json();
const indicadoresTipoDisc = await FileAttachment("../../data/tipo_disc/hogar.csv").csv({typed: true});
const fuentes = catalogo(await FileAttachment("../../data/fuentes.csv").csv());
```

```js
const secciones = seccionesTema("hogar", indicadores, {geoEntidades, datosTipoDisc: indicadoresTipoDisc, fuentes});
```

<h2 id="es-jefa-o-jefe-del-hogar" class="toc-anchor">Es jefa o jefe del hogar</h2>

```js
display(secciones[0]);
```

---

<h2 id="quien-sostiene-economicamente-el-hogar" class="toc-anchor">Quién sostiene económicamente el hogar</h2>

```js
display(secciones[1]);
```

---

<h2 id="edad-de-quien-encabeza" class="toc-anchor">Edad de quien encabeza</h2>

```js
display(secciones[2]);
```

---

<h2 id="escolaridad-de-quien-encabeza" class="toc-anchor">Escolaridad de quien encabeza</h2>

```js
display(secciones[3]);
```


---

```js
display(verTambien([
  {
    "ruta": "/encuestas/enigh/trabajo",
    "titulo": "Trabajo e ingreso",
    "nota": "Participación en el trabajo remunerado, jornada y condiciones de empleo, en tres ediciones de la ENIGH y con desagregación estatal.."
  },
  {
    "ruta": "/encuestas/enigh/educacion-enigh",
    "titulo": "Educación",
    "nota": "La ENIGH mide escolaridad en tres ediciones y con representatividad estatal, así que permite seguir el rezago en el tiempo."
  },
  {
    "ruta": "/encuestas/enigh/ingreso",
    "titulo": "Ingreso y apoyos",
    "nota": "De dónde viene el dinero del hogar y cuánto aporta cada persona."
  },
  {
    "ruta": "/encuestas/enigh/gastos",
    "titulo": "Gastos por discapacidad",
    "nota": "El sobrecosto de vivir con discapacidad: aparatos, cuidados, educación especial y transporte que otros hogares simplemente no pagan."
  },
  {
    "ruta": "/encuestas/enigh/tecnologia",
    "titulo": "Tecnología y conectividad",
    "nota": "Conexión, aparatos y servicios de comunicación del HOGAR, no de la persona: la ENIGH pregunta si la vivienda cuenta con ellos."
  }
]));
```
