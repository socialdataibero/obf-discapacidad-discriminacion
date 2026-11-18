---
title: Ingreso y apoyos
---

<p class="capitulo-antetitulo">ENIGH</p>

# Ingreso y apoyos

<p class="hero-entrada">De dónde viene el dinero del hogar y cuánto aporta cada persona. Un mismo ingreso total no significa lo mismo según su origen: el que viene de programas sociales depende de que esos programas sigan existiendo, y el del trabajo no. Lo que SALE del bolsillo del hogar —aparatos, cuidados, transporte— vive en la sección de Gastos.</p>

```js
import {seccionesTema} from "../../components/tablero.js";
import {catalogo} from "../../components/fuentes.js";
import {verTambien} from "../../components/navegacion.js";
const indicadores = await FileAttachment("../../data/principal/enigh.csv").csv({typed: true});
const geoEntidades = await FileAttachment("../../data/mx_entidades.json").json();
const indicadoresTipoDisc = await FileAttachment("../../data/tipo_disc/ingreso.csv").csv({typed: true});
const indicadoresDecil = await FileAttachment("../../data/decil/ingreso.csv").csv({typed: true});
const fuentes = catalogo(await FileAttachment("../../data/fuentes.csv").csv());
```

```js
const secciones = seccionesTema("ingreso", indicadores, {geoEntidades, datosTipoDisc: indicadoresTipoDisc, datosDecil: indicadoresDecil, fuentes});
```

<h2 id="ingreso-mensual-propio" class="toc-anchor">Ingreso mensual propio</h2>

```js
display(secciones[0]);
```

---

<h2 id="de-donde-viene-el-ingreso-del-hogar" class="toc-anchor">De dónde viene el ingreso del hogar</h2>

```js
display(secciones[1]);
```

---

<h2 id="cuanto-aporta-cada-fuente" class="toc-anchor">Cuánto aporta cada fuente</h2>

```js
display(secciones[2]);
```

---

<h2 id="apoyos-y-becas" class="toc-anchor">Apoyos y becas</h2>

```js
display(secciones[3]);
```

---

<h2 id="quien-sostiene-el-hogar" class="toc-anchor">Quién sostiene el hogar</h2>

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
