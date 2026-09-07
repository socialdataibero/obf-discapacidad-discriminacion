# Quién usa internet y con qué

<p class="seccion-intro">
Esta página mide el uso PERSONAL, a diferencia de la de Tecnología de la
ENIGH, que mide el acceso en la vivienda. Son preguntas distintas: alguien
con conexión en casa puede no usarla, y alguien sin conexión puede usar
internet en el trabajo o en un sitio público. La ENDUTIH pregunta
directamente a la persona.
</p>

```js
import {dashboardTema} from "../../components/tablero.js";
const indicadores = await FileAttachment("../../data/principal/endutih.csv").csv({typed: true});
const indicadoresTipoDisc = await FileAttachment("../../data/tipo_disc/uso-digital.csv").csv({typed: true});
const geoEntidades = await FileAttachment("../../data/mx_entidades.json").json();
```

```js
display(dashboardTema("uso-digital", indicadores, {geoEntidades, datosTipoDisc: indicadoresTipoDisc}));
```
