// Tablero de discriminación hacia las mujeres, con corte transversal de
// discapacidad. Cinco fuentes del INEGI (Censo 2020, ENIGH, ENDIREH, ENDUTIH,
// ENADIS) y cuatro comparaciones fijas: mujeres vs hombres, mujeres con vs sin
// discapacidad, mujeres vs hombres con discapacidad, y mujer con discapacidad
// vs hombre sin discapacidad.
//
// Chrome y sistema visual de la Plantilla de Social Data IBERO (tipografía,
// panel pegajoso compacto, tema claro/oscuro, menú), sobre la base del
// Observatorio PISA: cabecera de página, tema claro/oscuro,
// metadatos por página y arreglos de accesibilidad sobre lo que Framework
// genera.
import fs from "node:fs";
import path from "node:path";
import {fileURLToPath} from "node:url";

const __dirname = path.dirname(fileURLToPath(import.meta.url));

// Ruta base del sitio. En GitHub Pages el tablero vive en /<repo>/. Solo se
// usa en `base`: Framework reescribe por su cuenta las rutas de head/footer y
// las del Markdown, y anteponerlo a mano las duplicaba.
const BASE = process.env.GITHUB_ACTIONS
  ? "/" + process.env.GITHUB_REPOSITORY.split("/")[1] + "/"
  : "/";
// El logo del sidebar se inlina como texto SVG: Framework no reescribe rutas
// dentro de `home`, así que una ruta relativa se rompe al publicar bajo un
// subdirectorio.
const logoSidebar = fs.readFileSync(
  path.join(__dirname, "src/images/social_data_original.svg")
).toString("utf8");

// Metadatos del sitio, usados por `head` para componer <title>, la
// descripción y las etiquetas Open Graph/Twitter de cada página.
const SITE_URL = process.env.GITHUB_ACTIONS
  ? `https://${process.env.GITHUB_REPOSITORY.split("/")[0]}.github.io${BASE}`
  : "http://localhost:3000/";
const TITULO_SITIO = "Mujeres con discapacidad en México";
const DESCRIPCION_SITIO = "Trabajo, ingreso, educación, violencia, gasto y conectividad de las mujeres con discapacidad en México, medidos sobre los microdatos del INEGI y comparando siempre cuatro grupos. Social Data Ibero, Universidad Iberoamericana.";

// Descripción propia de cada página para buscadores y vistas previas al
// compartir. Va aquí y no en el front matter porque Framework descarta las
// claves que no conoce antes de pasar `data` a `head`. Los textos resumen la
// `entrada` de cada tema en el catálogo.
const DESCRIPCIONES = {
  "/encuestas/censo/numeralia-censo": "Cuántas personas hay en cada grupo y cómo cambia la prevalencia de discapacidad por edad, entidad y dominio de dificultad, con el Censo 2020.",
  "/encuestas/censo/trabajo-censo": "Participación en el trabajo según el Censo 2020: el mismo indicador que la ENIGH con una muestra mil veces más grande y desagregación municipal.",
  "/encuestas/censo/educacion-censo": "Escolaridad según el Censo 2020, con desagregación municipal, como verificación cruzada de la ENIGH y la ENADIS.",
  "/encuestas/enigh/trabajo": "Participación en el trabajo remunerado, jornada y condiciones de empleo en tres ediciones de la ENIGH, con desagregación estatal.",
  "/encuestas/enigh/educacion-enigh": "Rezago escolar en tres ediciones de la ENIGH, con representatividad estatal y lectura por rango de edad.",
  "/encuestas/enigh/hogar": "Quién encabeza el hogar según la ENIGH: una posición declarada, no una carencia.",
  "/encuestas/enigh/ingreso": "De dónde viene el dinero del hogar y cuánto aporta cada persona, con montos deflactados a pesos de 2024.",
  "/encuestas/enigh/gastos": "El sobrecosto de vivir con discapacidad: aparatos, cuidados, educación especial y transporte que otros hogares no pagan.",
  "/encuestas/enigh/tecnologia": "Conexión, aparatos y servicios de comunicación del hogar en tres ediciones de la ENIGH.",
  "/encuestas/endireh/autonomia": "Tipos de violencia contra las mujeres de 15 años o más, con y sin discapacidad, según la ENDIREH.",
  "/encuestas/endireh/agresor": "Quién ejerce la violencia contra las mujeres con y sin discapacidad, y qué tipo de violencia ejerce cada quien.",
  "/encuestas/endutih/uso-digital": "Quién usa internet, computadora y celular, y con qué equipo, según la ENDUTIH 2025.",
  "/encuestas/endutih/trabajo-digital": "Internet como herramienta de trabajo y de formación, entre quienes ya lo usan, según la ENDUTIH 2025.",
  "/encuestas/endutih/autonomia-digital": "Dinero, trámites e información por internet, y los riesgos de estar en línea, según la ENDUTIH 2025.",
  "/encuestas/enadis/discriminacion": "A quién le negaron un derecho: discriminación vivida según la ENADIS 2017 y 2022.",
  "/encuestas/enadis/educacion": "Analfabetismo y escolaridad según la ENADIS, leídos junto al rango de edad.",
  "/encuestas/enadis/trabajo-enadis": "Condición de actividad según la ENADIS, para contrastar con la ENIGH y el Censo.",
  "/metodologia/fuentes": "Qué aporta cada encuesta del INEGI, hasta dónde llega su representatividad y qué se puede comparar con qué.",
  "/metodologia/definiciones": "Cómo se define la discapacidad, cada indicador y cada grupo de comparación del tablero.",
};

export default {
  title: TITULO_SITIO,
  root: "src",
  style: "custom-style.css",
  // Tipografía de la Plantilla de Social Data IBERO: Newsreader para la
  // lectura, los títulos y la tapa; Schibsted Grotesk para la interfaz, los
  // rótulos y las cifras. Como hoja global, no con @import, y sustituye la
  // Source Serif 4 que Framework precarga por omisión.
  globalStylesheets: [
    "https://fonts.googleapis.com/css2?family=Newsreader:opsz,wght@6..72,400..700&family=Schibsted+Grotesk:wght@400..800&display=swap",
  ],
  toc: {label: "En esta página"},
  search: true,

  // Los data loaders de src/data/dataloader/ no corren en el build: emiten
  // CSV que se versionan. Se deja el intérprete por si algún loader .csv.py
  // vuelve a usarse en local.
  interpreters: {
    ".py": ["uv", "run", "python", "-u"],
  },

  base: BASE,

  // Navegación por ENCUESTA, no por tema: una cifra solo es comparable con
  // otra de la misma fuente. «Inicio» abre la lista: la marca del sidebar ya
  // enlaza a "/", pero un logo no se lee como un elemento de menú.
  pages: [
    {name: "Inicio", path: "/"},
    {
      name: "Censo 2020",
      open: true,
      pages: [
        {name: "Numeralia", path: "/encuestas/censo/numeralia-censo"},
        {name: "Trabajo", path: "/encuestas/censo/trabajo-censo"},
        {name: "Educación", path: "/encuestas/censo/educacion-censo"},
      ],
    },
    {
      name: "ENIGH",
      open: true,
      pages: [
        {name: "Trabajo e ingreso", path: "/encuestas/enigh/trabajo"},
        {name: "Educación", path: "/encuestas/enigh/educacion-enigh"},
        {name: "Jefatura del hogar", path: "/encuestas/enigh/hogar"},
        {name: "Ingreso y apoyos", path: "/encuestas/enigh/ingreso"},
        {name: "Gastos por discapacidad", path: "/encuestas/enigh/gastos"},
        {name: "Tecnología y conectividad", path: "/encuestas/enigh/tecnologia"},
      ],
    },
    {
      name: "ENDIREH",
      open: true,
      pages: [
        {name: "Tipos de violencia", path: "/encuestas/endireh/autonomia"},
        {name: "Quién ejerce la violencia", path: "/encuestas/endireh/agresor"},
      ],
    },
    {
      name: "ENDUTIH",
      open: true,
      pages: [
        {name: "Quién usa internet y con qué", path: "/encuestas/endutih/uso-digital"},
        {name: "Trabajo y capacitación", path: "/encuestas/endutih/trabajo-digital"},
        {name: "Dinero, trámites y riesgos", path: "/encuestas/endutih/autonomia-digital"},
      ],
    },
    {
      name: "ENADIS",
      open: true,
      pages: [
        {name: "Discriminación vivida", path: "/encuestas/enadis/discriminacion"},
        {name: "Educación", path: "/encuestas/enadis/educacion"},
        {name: "Trabajo", path: "/encuestas/enadis/trabajo-enadis"},
      ],
    },
    // Metodología va como bloque propio al final del menú, sin encabezado de
    // grupo, como Metodología y Referencias en la Plantilla: inicio arriba,
    // los grupos por encuesta en medio y el método abajo.
    {name: "Fuentes y cobertura", path: "/metodologia/fuentes"},
    {name: "Definiciones", path: "/metodologia/definiciones"},
  ],

  // Marca del menú como en la Plantilla: logo y el nombre del producto.
  home: `<span class="sidebar-brand">
  <span class="sidebar-brand-logo" aria-hidden="true">${logoSidebar}</span>
  <span class="sidebar-brand-text"><span class="sidebar-brand-title">${TITULO_SITIO}</span></span>
</span>`,

  // `head` es función para recibir el título y la ruta de cada página. Todo
  // lo compartido (favicon, metadatos, tema, accesibilidad) vive aquí y lo
  // propio de cada página sale de DESCRIPCIONES por su ruta.
  head: ({title, path}) => {
    const ruta = path.replace(/\/index$/, "/");
    const descripcion = DESCRIPCIONES[ruta] ?? DESCRIPCION_SITIO;
    const tituloCompleto = title && title !== TITULO_SITIO ? `${title} | ${TITULO_SITIO}` : TITULO_SITIO;
    const url = SITE_URL.replace(/\/$/, "") + ruta;
    const imagen = `${SITE_URL}images/og-mujeres-discapacidad.png`;
    return `<link rel="icon" href="/images/favicon.svg" type="image/svg+xml">
<meta name="theme-color" content="#c4101b">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<meta name="author" content="Social Data Ibero">
<meta name="description" content="${descripcion}">
<meta property="og:type" content="website">
<meta property="og:site_name" content="${TITULO_SITIO}">
<meta property="og:title" content="${tituloCompleto}">
<meta property="og:description" content="${descripcion}">
<meta property="og:url" content="${url}">
<meta property="og:image" content="${imagen}">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:locale" content="es_MX">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="${tituloCompleto}">
<meta name="twitter:description" content="${descripcion}">
<meta name="twitter:image" content="${imagen}">
<script>
// Aplica el tema guardado ANTES de que el navegador pinte nada: si se
// ejecutara al cargar el documento, quien tiene el tema oscuro guardado vería
// un destello blanco en cada navegación. El tablero es CLARO por omisión,
// también para quien tenga el sistema en oscuro: el modo oscuro es una
// elección explícita del lector, no del sistema operativo.
(() => {
  // Idioma del documento. Framework no lo declara y un lector de pantalla sin
  // atributo lang lee el español con las reglas del inglés.
  document.documentElement.lang = "es";
  try {
    const guardado = localStorage.getItem("sdi-tema");
    if (guardado === "oscuro" || guardado === "claro") {
      document.documentElement.setAttribute("data-tema", guardado);
      return;
    }
  } catch (e) {
    // localStorage puede lanzar en modo privado o con las cookies bloqueadas.
  }
  document.documentElement.setAttribute("data-tema", "claro");
})();
</script>
<meta name="viewport" content="width=device-width, initial-scale=1">
<script>
// Mide la cabecera del sidebar y la publica como --alto-cabecera (la lista de
// resultados de búsqueda se ancla con un top fijo pensado para la cabecera de
// una línea de Framework), inyecta el enlace de salto al contenido, el botón
// de tema y tres arreglos de accesibilidad sobre el chrome que Framework
// genera y esta config no puede tocar en su HTML.
(() => {
  const medir = () => {
    const sidebar = document.querySelector("#observablehq-sidebar");
    if (sidebar && !sidebar.getAttribute("aria-label")) sidebar.setAttribute("aria-label", "Navegación principal");
    const toc = document.querySelector("#observablehq-toc nav") ?? document.querySelector("#observablehq-toc");
    if (toc && !toc.getAttribute("aria-label")) toc.setAttribute("aria-label", "En esta página");
    const buscador = document.querySelector("#observablehq-search");
    if (!sidebar || !buscador) return;
    const alto = buscador.offsetTop + buscador.offsetHeight;
    sidebar.style.setProperty("--alto-cabecera", alto + "px");
  };
  // Enlace de salto al contenido: primer tabulador de la página. Tiene que ser
  // el PRIMER nodo del body, antes del sidebar que Framework monta solo.
  const salto = () => {
    const main = document.querySelector("#observablehq-main");
    if (!main || document.querySelector(".saltar-contenido")) return;
    if (!main.id) main.id = "observablehq-main";
    const a = document.createElement("a");
    a.className = "saltar-contenido";
    a.href = "#observablehq-main";
    a.textContent = "Saltar al contenido";
    main.setAttribute("tabindex", "-1");
    document.body.insertBefore(a, document.body.firstChild);
  };

  // Botón de tema en el sidebar, debajo de la marca: es una preferencia de
  // lectura y no un filtro del contenido. Es un <button> real con
  // aria-pressed; el texto nombra el estado ACTUAL y el title dice a qué se
  // cambia.
  const botonTema = () => {
    const sidebar = document.querySelector("#observablehq-sidebar");
    if (!sidebar || document.querySelector(".boton-tema")) return;
    const marca = sidebar.querySelector("li:has(.sidebar-brand)") ??
      sidebar.querySelector(".sidebar-brand")?.closest("li") ??
      sidebar.firstElementChild;
    if (!marca) return;
    const b = document.createElement("button");
    b.type = "button";
    b.className = "boton-tema";
    const pintar = () => {
      const oscuro = document.documentElement.getAttribute("data-tema") === "oscuro";
      b.setAttribute("aria-pressed", String(oscuro));
      b.title = oscuro ? "Cambiar a fondo claro" : "Cambiar a fondo oscuro";
      b.innerHTML =
        '<span class="boton-tema-icono" aria-hidden="true">' +
        (oscuro
          ? '<svg viewBox="0 0 20 20" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"><path d="M17 11.5A7.5 7.5 0 0 1 8.5 3a7.5 7.5 0 1 0 8.5 8.5z"/></svg>'
          : '<svg viewBox="0 0 20 20" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"><circle cx="10" cy="10" r="3.6"/><path d="M10 1.6v2M10 16.4v2M18.4 10h-2M3.6 10h-2M15.9 4.1l-1.4 1.4M5.5 14.5l-1.4 1.4M15.9 15.9l-1.4-1.4M5.5 5.5 4.1 4.1"/></svg>') +
        "</span>" +
        '<span class="boton-tema-texto">Fondo oscuro</span>';
    };
    b.addEventListener("click", () => {
      const oscuro = document.documentElement.getAttribute("data-tema") === "oscuro";
      const nuevo = oscuro ? "claro" : "oscuro";
      document.documentElement.setAttribute("data-tema", nuevo);
      try {
        localStorage.setItem("sdi-tema", nuevo);
      } catch (e) {
        // Sin almacenamiento el cambio vale solo para esta pestaña.
      }
      pintar();
      // Las gráficas son SVG ya pintado y Plot escribe los colores dentro:
      // se avisa para que se redibujen.
      dispatchEvent(new CustomEvent("sdi:tema", {detail: {oscuro: !oscuro}}));
    });
    pintar();
    // <li> y no <div>: el bloque de marca vive dentro de un <ol>.
    const caja = document.createElement("li");
    caja.className = "boton-tema-caja";
    caja.appendChild(b);
    marca.insertAdjacentElement("afterend", caja);
  };

  // Paneles de filtros pegajosos, compactos al fijarse (copiado de la
  // Plantilla de Social Data IBERO). Un centinela de alto cero antes del panel
  // dice cuando esta fijo. Al compactarse el panel NO cambia el largo de la
  // pagina: una reserva justo despues toma el alto que el panel suelta. Sin
  // eso, cerca del final de la seccion la pagina tiembla sola
  // (npm run verificar:quieto).
  let vigiaPanel = null;
  let yEstable = scrollY;
  addEventListener("scroll", () => { yEstable = scrollY; }, {passive: true});
  const panelesCompactos = () => {
    const posSiguiente = (panel) => {
      const sig = panel.reserva.nextElementSibling;
      const sec = panel.parentElement.getBoundingClientRect();
      return sig ? sig.getBoundingClientRect().top - sec.top : sec.height;
    };
    const fijar = (panel, pegar) => {
      if (panel.classList.contains("pegado") === pegar) return;
      const reserva = panel.reserva;
      if (!pegar) { panel.classList.remove("pegado", "abierto"); reserva.style.height = "0px"; reserva.style.marginTop = "0px"; return; }
      // El anclaje de scroll se apaga solo durante la operacion: Chrome elige
      // su ancla en el estado intermedio y bajaba la pagina el alto que solto
      // el panel. El cambio neto es cero por construccion.
      const raiz = document.documentElement;
      const anclaPrevia = raiz.style.overflowAnchor;
      raiz.style.overflowAnchor = "none";
      const antes = posSiguiente(panel);
      panel.classList.add("pegado");
      reserva.style.height = "1px";
      let margen = 0;
      for (let i = 0; i < 3; i++) {
        margen += antes - posSiguiente(panel);
        reserva.style.marginTop = margen + "px";
      }
      void raiz.offsetHeight;
      raiz.style.overflowAnchor = anclaPrevia;
    };
    // Se compacta solo cuando el contenido que sigue al panel ya llego a la
    // barra compacta. Antes de eso el panel completo queda fijo y tapa la
    // franja que soltaria al compactarse; si se compactara apenas se fija, la
    // reserva quedaria a la vista como un hueco vacio bajo la barra.
    const evaluar = (seccion, visible) => {
      for (const [panel, centinela] of seccion.panelesDentro ?? []) {
        if (!panel.classList.contains("pegado")) panel.alturaLlena = panel.offsetHeight;
        const umbral = Math.max(0, (panel.alturaLlena || 0) - (panel.alturaCompacta || 56));
        fijar(panel, visible && centinela.getBoundingClientRect().top < -umbral);
        if (panel.classList.contains("pegado")) panel.alturaCompacta = panel.offsetHeight;
      }
    };
    const seccionesVisibles = new Set();
    let pendiente = false;
    if (!vigiaPanel && "IntersectionObserver" in window) addEventListener("scroll", () => {
      if (pendiente) return;
      pendiente = true;
      requestAnimationFrame(() => { pendiente = false; for (const s of seccionesVisibles) evaluar(s, true); });
    }, {passive: true});
    vigiaPanel ??= ("IntersectionObserver" in window) ? new IntersectionObserver((entradas) => {
      for (const e of entradas) {
        if (e.isIntersecting) seccionesVisibles.add(e.target); else seccionesVisibles.delete(e.target);
        evaluar(e.target, e.isIntersecting);
      }
    }, {threshold: [0, 1]}) : null;
    let n = 0;
    for (const panel of document.querySelectorAll("#observablehq-main .panel-filtros:not([data-compacto]):not([data-sin-pegar])")) {
      panel.setAttribute("data-compacto", "");
      if (!panel.id) panel.id = "panel-filtros-" + (++n) + "-" + Math.random().toString(36).slice(2, 7);
      const boton = document.createElement("button");
      boton.type = "button";
      boton.className = "panel-boton";
      boton.setAttribute("aria-expanded", "false");
      boton.setAttribute("aria-controls", panel.id);
      boton.textContent = "Filtros";
      boton.addEventListener("click", () => {
        const abierto = panel.classList.toggle("abierto");
        boton.setAttribute("aria-expanded", String(abierto));
        boton.textContent = abierto ? "Cerrar filtros" : "Filtros";
      });
      panel.prepend(boton);
      // Al recibir el foco un control del panel fijo, el navegador lo trae a
      // la vista con la posicion que tenia antes de fijarse. Se devuelve.
      panel.addEventListener("focusin", () => {
        if (!panel.classList.contains("pegado")) return;
        const y = yEstable;
        requestAnimationFrame(() => { if (Math.abs(scrollY - y) > 40) scrollTo({top: y, behavior: "instant"}); });
      });
      const centinela = document.createElement("div");
      centinela.className = "panel-centinela";
      centinela.setAttribute("aria-hidden", "true");
      panel.before(centinela);
      const reserva = document.createElement("div");
      reserva.className = "panel-reserva";
      reserva.setAttribute("aria-hidden", "true");
      reserva.style.height = "0px";
      panel.after(reserva);
      panel.reserva = reserva;
      const seccion = panel.parentElement;
      seccion.panelesDentro ??= [];
      seccion.panelesDentro.push([panel, centinela]);
      vigiaPanel?.observe(seccion);
    }
  };

  // Framework no expone una opción para traducir el buscador.
  const buscadorEnEspanol = () => {
    const input = document.querySelector("#observablehq-search input[type=search]");
    if (!input || input.placeholder === "Buscar") return;
    input.placeholder = "Buscar";
    input.setAttribute("aria-label", "Buscar en el sitio");
  };

  // 1. El interruptor del sidebar es un <label> cuyo único nombre es su title.
  // 2. Ese <label> cuelga directamente de un <ol>, que solo admite <li>.
  // 3. Los <g aria-label> de Plot llevan aria-label sin rol; y cada SVG de una
  //    figura recibe role="img" con el título de la figura como nombre.
  const accesibilidadChrome = () => {
    const sidebar = document.querySelector("#observablehq-sidebar");
    if (sidebar) {
      for (const t of sidebar.querySelectorAll("label[for='observablehq-sidebar-toggle']")) {
        if (t.textContent.trim()) continue;
        const s = document.createElement("span");
        s.className = "aviso-lector";
        s.textContent = "Ocultar el menú";
        t.appendChild(s);
      }
      const toggle = document.querySelector("#observablehq-sidebar-toggle");
      if (toggle && !toggle.getAttribute("aria-label")) toggle.setAttribute("aria-label", "Mostrar u ocultar el menú");
      for (const ol of sidebar.querySelectorAll("ol")) {
        for (const hijo of [...ol.children]) {
          if (!/^(LI|SCRIPT|TEMPLATE)$/.test(hijo.tagName)) {
            const li = document.createElement("li");
            li.className = "li-envoltorio";
            ol.insertBefore(li, hijo);
            li.appendChild(hijo);
          }
        }
      }
    }
  };
  const accesibilidadFiguras = () => {
    for (const g of document.querySelectorAll('#observablehq-main svg g[aria-label]:not([role])')) {
      g.setAttribute("role", "group");
    }
    for (const r of document.querySelectorAll('#observablehq-main svg rect[aria-label="frame"]')) {
      r.removeAttribute("aria-label");
    }
    for (const fig of document.querySelectorAll("#observablehq-main figure")) {
      const titulo = fig.querySelector("h3, h2")?.textContent?.trim();
      for (const svg of fig.querySelectorAll(":scope > div > svg, :scope > svg, :scope div.grafica-anim > svg, :scope div.grafica-anim > figure > svg")) {
        if (svg.getAttribute("role")) continue;
        svg.setAttribute("role", "img");
        if (titulo) svg.setAttribute("aria-label", "Gráfica: " + titulo);
      }
    }
  };

  const arrancar = () => {
    medir();
    salto();
    botonTema();
    panelesCompactos();
    buscadorEnEspanol();
    accesibilidadChrome();
    accesibilidadFiguras();
    const main = document.querySelector("#observablehq-main");
    if (main && window.MutationObserver) {
      let pendiente = null;
      new MutationObserver(() => {
        if (pendiente) return;
        pendiente = setTimeout(() => { pendiente = null; accesibilidadFiguras(); panelesCompactos(); }, 120);
      }).observe(main, {childList: true, subtree: true});
    }
    const cabecera = document.querySelector("#observablehq-sidebar > ol:first-child");
    if (cabecera && window.ResizeObserver) new ResizeObserver(medir).observe(cabecera);
    addEventListener("resize", medir);
  };
  if (document.readyState === "loading") {
    addEventListener("DOMContentLoaded", arrancar);
  } else {
    arrancar();
  }
})();
</script>`;
  },

  // Sin header: su único enlace ya vive en el pie y en la marca del sidebar.

  footer: `<div class="book-footer">
  <div class="instituciones-fila">
    <span class="instituciones-eyebrow">Un proyecto de</span>
    <a class="instituciones-chip instituciones-chip--ibero" href="https://ibero.mx" target="_blank" rel="noopener"><img src="/images/ibero/ibero-logo-color.webp" alt="Universidad Iberoamericana Ciudad de México"></a>
    <a class="instituciones-chip instituciones-chip--sdie" href="https://socialdata.ibero.mx" target="_blank" rel="noopener"><img src="/images/social_data_original.svg" alt="Social Data Ibero"></a>
  </div>
  <div class="book-footer-grid">
    <div class="book-footer-col">
      <p class="book-footer-col-title">Explorar</p>
      <p class="book-footer-col-line"><a href="/">Inicio</a></p>
      <p class="book-footer-col-line"><a href="/encuestas/censo/numeralia-censo">Censo 2020</a></p>
      <p class="book-footer-col-line"><a href="/encuestas/enigh/trabajo">ENIGH</a></p>
      <p class="book-footer-col-line"><a href="/encuestas/endireh/autonomia">ENDIREH</a></p>
      <p class="book-footer-col-line"><a href="/encuestas/endutih/uso-digital">ENDUTIH</a></p>
      <p class="book-footer-col-line"><a href="/encuestas/enadis/discriminacion">ENADIS</a></p>
    </div>
    <div class="book-footer-col">
      <p class="book-footer-col-title">Datos y método</p>
      <p class="book-footer-col-line">Fuente: <a href="https://www.inegi.org.mx/programas/" target="_blank" rel="noopener">INEGI, programas de información</a></p>
      <p class="book-footer-col-line">Censo 2020 · ENIGH 2020 a 2024 · ENDIREH 2016 y 2021 · ENDUTIH 2025 · ENADIS 2017 y 2022</p>
      <p class="book-footer-col-line"><a href="/metodologia/fuentes">Fuentes y cobertura</a> · <a href="/#citar">Cómo citar</a></p>
    </div>
    <div class="book-footer-col">
      <p class="book-footer-col-title">Contacto</p>
      <p class="book-footer-col-line">Correspondencia: <a href="mailto:wilfrido.gomez@ibero.mx">wilfrido.gomez@ibero.mx</a></p>
      <p class="book-footer-col-line"><a href="https://github.com/socialdataibero/obf-discapacidad-discriminacion" target="_blank" rel="noopener">Código y datos en GitHub</a></p>
    </div>
  </div>
  <div class="book-footer-bottom">
    <span>&copy; 2026 Social Data Ibero, Universidad Iberoamericana</span>
    <span class="book-footer-tech">Construido con <a href="https://observablehq.com/framework/" target="_blank" rel="noopener">Observable Framework</a></span>
  </div>
</div>`,
};
