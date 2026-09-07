# Dinero, trámites y riesgos en línea

<p class="seccion-intro">
Como en la página anterior, todos los indicadores se calculan entre quienes ya
usan internet o celular, según el caso: lo que se mide es el aprovechamiento,
no el acceso. El último bloque reúne los incidentes que reporta quien está en
línea — fraude, privacidad y calidad del servicio.
</p>

```js
import {dashboardTema} from "../../components/tablero.js";
const indicadores = await FileAttachment("../../data/principal/endutih.csv").csv({typed: true});
const indicadoresTipoDisc = await FileAttachment("../../data/tipo_disc/autonomia-digital.csv").csv({typed: true});
const geoEntidades = await FileAttachment("../../data/mx_entidades.json").json();
```

```js
display(dashboardTema("autonomia-digital", indicadores, {geoEntidades, datosTipoDisc: indicadoresTipoDisc}));
```
