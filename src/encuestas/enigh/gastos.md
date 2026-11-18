---
title: Gastos por discapacidad
---

<p class="capitulo-antetitulo">ENIGH</p>

# Gastos por discapacidad

<p class="hero-entrada">El sobrecosto de vivir con discapacidad: aparatos, cuidados, educación especial y transporte que otros hogares simplemente no pagan. Ningún indicador de ingreso captura este gasto, y por eso dos hogares con el mismo ingreso no tienen el mismo margen real.</p>

```js
import {seccionesTema} from "../../components/tablero.js";
import {catalogo} from "../../components/fuentes.js";
import {verTambien} from "../../components/navegacion.js";
const indicadores = await FileAttachment("../../data/principal/enigh.csv").csv({typed: true});
const geoEntidades = await FileAttachment("../../data/mx_entidades.json").json();
const indicadoresTipoDisc = await FileAttachment("../../data/tipo_disc/gastos.csv").csv({typed: true});
const fuentes = catalogo(await FileAttachment("../../data/fuentes.csv").csv());
```

```js
const secciones = seccionesTema("gastos", indicadores, {geoEntidades, datosTipoDisc: indicadoresTipoDisc, fuentes});
```

<h2 id="su-hogar-gasta-en-aparatos-o-cuidados-por-discapacidad" class="toc-anchor">Su hogar gasta en aparatos o cuidados por discapacidad</h2>

```js
display(secciones[0]);
```

---

<h2 id="cuanto-se-gasta-en-aparatos-y-cuidados" class="toc-anchor">Cuánto se gasta en aparatos y cuidados</h2>

```js
display(secciones[1]);
```

---

<h2 id="en-que-se-gasta-por-concepto" class="toc-anchor">En qué se gasta, por concepto</h2>

```js
display(secciones[2]);
```

---

<h2 id="transporte-quienes-gastan" class="toc-anchor">Transporte: quiénes gastan</h2>

```js
display(secciones[3]);
```

---

<h2 id="transporte-cuanto-gastan" class="toc-anchor">Transporte: cuánto gastan</h2>

```js
display(secciones[4]);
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
    "ruta": "/encuestas/enigh/tecnologia",
    "titulo": "Tecnología y conectividad",
    "nota": "Conexión, aparatos y servicios de comunicación del HOGAR, no de la persona: la ENIGH pregunta si la vivienda cuenta con ellos."
  }
]));
```
