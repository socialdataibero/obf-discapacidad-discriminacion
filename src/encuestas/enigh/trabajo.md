---
title: Trabajo e ingreso
---

<p class="capitulo-antetitulo">ENIGH</p>

# Trabajo e ingreso

<p class="hero-entrada">Participación en el trabajo remunerado, jornada y condiciones de empleo, en tres ediciones de la ENIGH y con desagregación estatal.</p>

```js
import {seccionesTema} from "../../components/tablero.js";
import {catalogo} from "../../components/fuentes.js";
import {verTambien} from "../../components/navegacion.js";
const indicadores = await FileAttachment("../../data/principal/enigh.csv").csv({typed: true});
const geoEntidades = await FileAttachment("../../data/mx_entidades.json").json();
const indicadoresTipoDisc = await FileAttachment("../../data/tipo_disc/trabajo.csv").csv({typed: true});
const indicadoresDecil = await FileAttachment("../../data/decil/trabajo.csv").csv({typed: true});
const fuentes = catalogo(await FileAttachment("../../data/fuentes.csv").csv());
```

```js
const secciones = seccionesTema("trabajo", indicadores, {geoEntidades, datosTipoDisc: indicadoresTipoDisc, datosDecil: indicadoresDecil, fuentes});
```

<h2 id="participacion-en-el-trabajo-remunerado" class="toc-anchor">Participación en el trabajo remunerado</h2>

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
    "ruta": "/encuestas/enigh/educacion-enigh",
    "titulo": "Educación",
    "nota": "La ENIGH mide escolaridad en tres ediciones y con representatividad estatal, así que permite seguir el rezago en el tiempo."
  },
  {
    "ruta": "/encuestas/enigh/hogar",
    "titulo": "Jefatura del hogar",
    "nota": "Quién encabeza el hogar es una posición declarada en la encuesta, no una carencia: una jefatura femenina alta no es en sí misma buena ni mala señal."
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
