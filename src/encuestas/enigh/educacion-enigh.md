---
title: Educación
---

<p class="capitulo-antetitulo">ENIGH</p>

# Educación

<p class="hero-entrada">La ENIGH mide escolaridad en tres ediciones y con representatividad estatal, así que permite seguir el rezago en el tiempo. Conviene leerla junto al rango de edad: el nivel alcanzado habla de la escuela a la que se pudo entrar hace décadas, no de la de hoy.</p>

```js
import {seccionesTema} from "../../components/tablero.js";
import {catalogo} from "../../components/fuentes.js";
import {verTambien} from "../../components/navegacion.js";
const indicadores = await FileAttachment("../../data/principal/enigh.csv").csv({typed: true});
const geoEntidades = await FileAttachment("../../data/mx_entidades.json").json();
const indicadoresTipoDisc = await FileAttachment("../../data/tipo_disc/educacion.csv").csv({typed: true});
const indicadoresDecil = await FileAttachment("../../data/decil/educacion.csv").csv({typed: true});
const fuentes = catalogo(await FileAttachment("../../data/fuentes.csv").csv());
```

```js
const secciones = seccionesTema("educacion-enigh", indicadores, {geoEntidades, datosTipoDisc: indicadoresTipoDisc, datosDecil: indicadoresDecil, fuentes});
```

<h2 id="educacion-media-superior-o-mas" class="toc-anchor">Educación media superior o más</h2>

```js
display(secciones[0]);
```

---

<h2 id="hasta-donde-llego-la-escolaridad" class="toc-anchor">Hasta dónde llegó la escolaridad</h2>

```js
display(secciones[1]);
```

---

<h2 id="rezago-educativo" class="toc-anchor">Rezago educativo</h2>

```js
display(secciones[2]);
```

---

<h2 id="escolaridad-en-curso" class="toc-anchor">Escolaridad en curso</h2>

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
