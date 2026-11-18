// Reescribe los cascarones .md de las páginas temáticas desde el catálogo.
//
// Cada página es un archivo de unas veinte líneas: carga sus datos, pide las
// secciones a `seccionesTema()` y muestra cada una debajo de su ancla de
// índice. Las anclas se escriben aquí, en el Markdown, porque el TOC de
// Framework se arma en el build estático —antes de que el JS del navegador
// pinte nada— y no ve los títulos que genera un componente.
//
// Uso: node scripts/generar_paginas.mjs
import {writeFileSync, readFileSync} from "node:fs";
import {pathToFileURL} from "node:url";
import path from "node:path";

const RAIZ = path.join(import.meta.dirname, "..");
const importar = (rel) => import(pathToFileURL(path.join(RAIZ, rel)).href);
// Solo el catálogo se importa: `tablero.js` depende de npm:htl, que resuelve
// Framework en el navegador y Node no. Los títulos de las secciones se
// derivan aquí con la misma regla que usa `titulosDeSecciones()`.
const {CATALOGO} = await importar("src/components/catalogo.js");
const titulosDeSecciones = (clave) => {
  const tema = CATALOGO[clave];
  if (!tema) return [];
  const t = [tema.indicadorPrincipal];
  if (tema.bloques) t.push(...tema.bloques.map((b) => b.titulo));
  else if (tema.secundarios?.length) t.push("Indicadores relacionados");
  if (tema.ranking) t.push(tema.ranking.titulo ?? "Ranking");
  if (tema.cruce) t.push(tema.cruce.titulo ?? "Cruce");
  return t;
};

// Ruta del .md de cada tema y los archivos de datos que carga.
const PAGINAS = {
  trabajo: {ruta: "encuestas/enigh/trabajo", datos: "principal/enigh.csv", tipoDisc: "tipo_disc/trabajo.csv", decil: "decil/trabajo.csv", geo: true},
  "educacion-enigh": {ruta: "encuestas/enigh/educacion-enigh", datos: "principal/enigh.csv", tipoDisc: "tipo_disc/educacion.csv", decil: "decil/educacion.csv", geo: true},
  hogar: {ruta: "encuestas/enigh/hogar", datos: "principal/enigh.csv", tipoDisc: "tipo_disc/hogar.csv", geo: true},
  ingreso: {ruta: "encuestas/enigh/ingreso", datos: "principal/enigh.csv", tipoDisc: "tipo_disc/ingreso.csv", decil: "decil/ingreso.csv", geo: true},
  gastos: {ruta: "encuestas/enigh/gastos", datos: "principal/enigh.csv", tipoDisc: "tipo_disc/gastos.csv", geo: true},
  tecnologia: {ruta: "encuestas/enigh/tecnologia", datos: "principal/enigh.csv", tipoDisc: "tipo_disc/tecnologia.csv", geo: true},
  autonomia: {ruta: "encuestas/endireh/autonomia", datos: "principal/endireh.csv", tipoDisc: "tipo_disc/autonomia.csv", geo: true},
  agresor: {ruta: "encuestas/endireh/agresor", datos: "principal/endireh.csv", tipoDisc: "tipo_disc/agresor.csv", geo: true},
  "numeralia-censo": {ruta: "encuestas/censo/numeralia-censo", datos: "principal/censo.csv", tipoDisc: "tipo_disc/distribucion.csv", geo: true},
  "trabajo-censo": {ruta: "encuestas/censo/trabajo-censo", datos: "principal/censo.csv", tipoDisc: "tipo_disc/trabajo-censo.csv", geo: true},
  "educacion-censo": {ruta: "encuestas/censo/educacion-censo", datos: "principal/censo.csv", tipoDisc: "tipo_disc/educacion-censo.csv", geo: true},
  discriminacion: {ruta: "encuestas/enadis/discriminacion", datos: "principal/enadis.csv", tipoDisc: "tipo_disc/discriminacion.csv"},
  educacion: {ruta: "encuestas/enadis/educacion", datos: "principal/enadis.csv", tipoDisc: "tipo_disc/educacion.csv"},
  "trabajo-enadis": {ruta: "encuestas/enadis/trabajo-enadis", datos: "principal/enadis.csv", tipoDisc: "tipo_disc/trabajo-enadis.csv"},
  "uso-digital": {ruta: "encuestas/endutih/uso-digital", datos: "principal/endutih.csv", tipoDisc: "tipo_disc/uso-digital.csv", geo: true},
  "trabajo-digital": {ruta: "encuestas/endutih/trabajo-digital", datos: "principal/endutih.csv", tipoDisc: "tipo_disc/trabajo-digital.csv", geo: true},
  "autonomia-digital": {ruta: "encuestas/endutih/autonomia-digital", datos: "principal/endutih.csv", tipoDisc: "tipo_disc/autonomia-digital.csv", geo: true},
};

// Páginas del mismo grupo del sidebar, para los enlaces cruzados del pie.
const GRUPOS = {
  enigh: ["trabajo", "educacion-enigh", "hogar", "ingreso", "gastos", "tecnologia"],
  censo: ["numeralia-censo", "trabajo-censo", "educacion-censo"],
  endireh: ["autonomia", "agresor"],
  endutih: ["uso-digital", "trabajo-digital", "autonomia-digital"],
  enadis: ["discriminacion", "educacion", "trabajo-enadis"],
};

// Antetítulo rojo del encabezado de cada página (Plantilla, R17): el nombre
// de la encuesta, el mismo del grupo del menú lateral.
const ANTETITULO = {censo: "Censo 2020", enigh: "ENIGH", endireh: "ENDIREH", endutih: "ENDUTIH", enadis: "ENADIS"};

const existe = (rel) => {
  try {
    readFileSync(path.join(RAIZ, "src/data", rel));
    return true;
  } catch {
    return false;
  }
};
const slug = (t) => t.toLowerCase().normalize("NFD").replace(/[̀-ͯ]/g, "")
  .replace(/[^a-z0-9]+/g, "-").replace(/^-|-$/g, "").slice(0, 60);
const limpiar = (t) => String(t ?? "").replace(/\s+/g, " ").trim();

let n = 0;
for (const [clave, cfg] of Object.entries(PAGINAS)) {
  const tema = CATALOGO[clave];
  if (!tema) {
    console.log("sin tema:", clave);
    continue;
  }
  const titulos = titulosDeSecciones(clave);
  const arriba = "../".repeat(cfg.ruta.split("/").length - 1);
  const entrada = limpiar(tema.entrada);

  const cargas = [`const indicadores = await FileAttachment("${arriba}data/${cfg.datos}").csv({typed: true});`];
  const opciones = [];
  if (cfg.geo) {
    cargas.push(`const geoEntidades = await FileAttachment("${arriba}data/mx_entidades.json").json();`);
    opciones.push("geoEntidades");
  }
  if (cfg.tipoDisc && existe(cfg.tipoDisc)) {
    cargas.push(`const indicadoresTipoDisc = await FileAttachment("${arriba}data/${cfg.tipoDisc}").csv({typed: true});`);
    opciones.push("datosTipoDisc: indicadoresTipoDisc");
  }
  if (cfg.decil && existe(cfg.decil)) {
    cargas.push(`const indicadoresDecil = await FileAttachment("${arriba}data/${cfg.decil}").csv({typed: true});`);
    opciones.push("datosDecil: indicadoresDecil");
  }
  cargas.push(`const fuentes = catalogo(await FileAttachment("${arriba}data/fuentes.csv").csv());`);
  opciones.push("fuentes");

  const otras = (GRUPOS[tema.encuesta] ?? []).filter((k) => k !== clave).map((k) => ({
    ruta: "/" + PAGINAS[k].ruta,
    titulo: CATALOGO[k].titulo,
    nota: limpiar(CATALOGO[k].entrada).split(". ")[0] + ".",
  }));

  const secciones = titulos.map((t, i) => [
    "",
    `<h2 id="${slug(t)}" class="toc-anchor">${t}</h2>`,
    "",
    "```js",
    `display(secciones[${i}]);`,
    "```",
    "",
  ].join("\n")).join("\n---\n");

  const verTambien = otras.length ? [
    "",
    "---",
    "",
    "```js",
    `display(verTambien(${JSON.stringify(otras, null, 2)}));`,
    "```",
    "",
  ].join("\n") : "";

  const md = [
    "---",
    `title: ${tema.titulo}`,
    "---",
    "",
    `<p class="capitulo-antetitulo">${ANTETITULO[tema.encuesta] ?? ""}</p>`,
    "",
    `# ${tema.titulo}`,
    "",
    `<p class="hero-entrada">${entrada}</p>`,
    "",
    "```js",
    `import {seccionesTema} from "${arriba}components/tablero.js";`,
    `import {catalogo} from "${arriba}components/fuentes.js";`,
    `import {verTambien} from "${arriba}components/navegacion.js";`,
    cargas.join("\n"),
    "```",
    "",
    "```js",
    `const secciones = seccionesTema("${clave}", indicadores, {${opciones.join(", ")}});`,
    "```",
    secciones,
    verTambien,
  ].join("\n");

  writeFileSync(path.join(RAIZ, "src", cfg.ruta + ".md"), md, "utf8");
  n++;
  console.log(cfg.ruta + ".md ·", titulos.length, "secciones");
}
console.log(n, "páginas escritas");
