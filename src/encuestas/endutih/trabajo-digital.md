# Internet para trabajar y capacitarse

<p class="seccion-intro">
Todos los indicadores de esta página se calculan SOLO entre quienes ya usan
internet. Eso es deliberado: si el denominador fuera toda la población, lo que
se vería sería la brecha de acceso, que ya está en la página anterior. Al
restringir el universo a quienes están conectados, lo que queda es la
diferencia en qué se hace con esa conexión.
</p>

```js
import {dashboardTema} from "../../components/tablero.js";
const indicadores = await FileAttachment("../../data/principal/endutih.csv").csv({typed: true});
const indicadoresTipoDisc = await FileAttachment("../../data/tipo_disc/trabajo-digital.csv").csv({typed: true});
const geoEntidades = await FileAttachment("../../data/mx_entidades.json").json();
```

```js
display(dashboardTema("trabajo-digital", indicadores, {geoEntidades, datosTipoDisc: indicadoresTipoDisc}));
```
