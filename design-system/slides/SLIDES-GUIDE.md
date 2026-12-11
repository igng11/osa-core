# OSA Slides — mecanismo de autoría HTML para `html-dom`

Esta guía explica **cómo** escribir el HTML que `engines/html-dom` convierte
a PPTX. No define marca: todo lo visual (grilla, márgenes, escala
tipográfica, color, primitivos, módulos, datos, íconos, cristales,
estructura del deck, elementos reservados) vive en el paquete
`design-system/osa-revops/`, que está en construcción y se lee en cada
corrida:

| Tema | Fuente |
|---|---|
| Fuente de verdad | `osa-revops/01_Sistema.md` |
| Valores (variables CSS) | `osa-revops/tokens.css` (`tokens.json`) |
| Grilla 1920×1080, espaciado, radios, líneas | `05_Layout_y_material.md` |
| Escala tipográfica de slides y pesos | `04_Tipografia.md` |
| Primitivos (P*) | `06_Primitivos.md` |
| Datos (G*) | `07_Datos.md` |
| Módulos (M*) | `08_Modulos.md` |
| Íconos y diagramas (D*) | `09_Iconos_y_diagramas.md` |
| Estructura del deck, peso visual, composiciones R*, formatos de entrega | `10_Estructura_presentacion.md` |
| Fuera del estándar | `13_Reserva.md` |
| Cristales | `18_Cristales.md` |
| Piezas de referencia | `osa-revops/components/Slide*/` |

La conexión core ↔ paquete (rutas, roles de color, fuentes, claves de
assets, `formats.deck`) está en `design-system/osa-config.yml`. Si algo de
esta guía contradice al paquete, manda el paquete.

## Estructura del documento

- Un solo archivo HTML por deck; cada slide es un
  `<section class="slide">` de **1920×1080px** (`formats.deck.canvas`),
  con `position:relative` y su propio contenido. `bin/export.js` toma
  `.slide` como selector por defecto y exporta una diapositiva por sección,
  en orden.
- Composición libre con Flexbox/Grid y valores tomados por variable de
  `osa-revops/tokens.css`. Nunca un hex, tamaño o radio literal que ya
  tenga token. Para usar las variables, enlazar el archivo con una ruta
  **relativa**: el HTML fuente vive en `docs/osa-slides/<slug>/html/` y
  `bin/export.js` escribe el `.resolved.html` en `.../<slug>/output/`, a la
  misma profundidad, así que
  `<link rel="stylesheet" href="../../../../design-system/osa-revops/tokens.css">`
  resuelve igual desde ambos. Nunca una ruta absoluta.
- `tokens.css` también trae `@font-face` web (woff2) y clases de texto que
  eligen el peso con `font-weight`. Para PPTX, tomar de ahí tamaños,
  interlineados y tracking, pero fijar siempre `font-family` con el
  `menu_name` correspondiente (ver "Fuentes") y dejar `font-weight` en
  normal.
- `html-dom` mapea el canvas a un PPTX 16:9 de 10in×5.625in
  (`9144000x5143500` EMU); no calcular la conversión ni pasar
  `--width`/`--height`.

## Assets: `osa-asset://` y `osa-inline-svg`

Nunca rutas en el HTML fuente. `html-dom` resuelve dos esquemas contra
`osa-config.yml#assets` (`lib/osa-assets.js`) y falla con un error explícito
si la clave no existe o el archivo no está en disco:

- `osa-asset://category.key` dentro de `src="..."` o
  `background-image:url('...')` — se reemplaza por un data-URI (default) o
  `file://`. Ej.: `<img src="osa-asset://cristales.par_claro">`,
  `osa-asset://logo.sello_navy_png`.
- `<!--osa-inline-svg:category.key;attr=val;attr2=val2-->` — se reemplaza
  por el `<svg>` real del archivo, para que llegue a PowerPoint como vector
  editable (un `<img>` apuntando a un SVG se rasteriza). Los pares
  `;attr=val` fijan o reemplazan atributos de la raíz `<svg>` (`width`,
  `height`, `fill`, ...). Ej.:
  `<!--osa-inline-svg:logo.sello_navy_svg;width=120;height=120-->`,
  `<!--osa-inline-svg:icons.crm;width=48;height=48-->`.

Las claves disponibles (`logo.*`, `icons.*`, `cristales.*`) son las de
`osa-config.yml#assets`; cuándo y cómo usar cada una lo dice el paquete.

## Fuentes

`html-dom` inyecta automáticamente los `@font-face` de
`osa-config.yml#typography` (en el marcador `<!--OSA_TOKENS_FONTS-->` si
existe, si no antes de `</head>`) y arma el `fonts:[]` que embebe en el
PPTX. No declarar `@font-face` ni rutas de fuentes en el HTML.

Cada archivo se registra como **una familia distinta** con su `menu_name`:
`"Inter Light"`, `"Inter"`, `"Inter Medium"`. PowerPoint solo maneja
regular/negrita/cursiva por familia, así que **el peso se elige por
`font-family`, nunca por `font-weight`**:

```css
font-family: 'Inter Light';   /* no: font-family:'Inter'; font-weight:300 */
font-family: 'Inter';
font-family: 'Inter Medium';  /* no: font-weight:500 */
```

Qué peso corresponde a cada uso (titulares, cifras, labels) y la regla de
no usar negrita: `04_Tipografia.md` y "Formatos de entrega" en
`10_Estructura_presentacion.md`.

## Catálogo de patrones

`design-system/slides/patrones/` guarda la referencia de los tipos de slide
del paquete ya resueltos y probados contra el conversor:

- `patrones.css`: clases de composición (grilla, header P7, línea de posición
  P5, tarjetas P4a/P4b, listas M1, filas R1, matriz M8, gráfico G2, contacto
  M10, `[dato]`). Solo usa variables de `tokens.css` del paquete y cita en
  comentario la regla de cada valor; lo que el paquete no define está marcado
  `PROVISORIO`.
- `patrones.html`: una sección por patrón (divisor con posición rotulada, R1,
  M8, M7 en dos slides, M4 introducción y continuación, G2, M5, M6, M10 con
  tres y cuatro personas), con el comentario de las reglas que aplica. Textos
  de ejemplo; cifras, precios y personas como `[dato]`; assets por clave.

Uso en un deck: enlazar `tokens.css` del paquete y luego
`design-system/slides/patrones/patrones.css` (rutas relativas, como cualquier
hoja local), y tomar la estructura de la sección que corresponda. No se copia
contenido ni se trata lo `PROVISORIO` como regla: si una slide depende de
algo provisorio, se dice en la spec. Consultar el catálogo es la excepción
explícita a la prohibición de reutilizar decks previos.

## Limitaciones del conversor (`dom-to-pptx`)

- Soporta: colores sólidos, `linear-gradient`, `box-shadow`, `border` y
  `border-radius`, `background-size` (cover/contain) en imágenes de fondo,
  SVG inline como vector, texto nativo editable.
- **No soporta**: `radial-gradient`, ruido/texturas SVG (filtros
  `feTurbulence` y similares). Si el paquete pide un efecto así y no hay un
  asset equivalente en `osa-config.yml#assets`, marcar
  `[OUTPUT LIMITATION: ...]`; nunca aproximarlo a mano ni rasterizar texto.
- Texto corto en elementos chicos o rotados (pills, labels, tags): declarar
  `white-space:nowrap`; sin eso PowerPoint puede envolverlo a dos líneas
  (ver `engines/html-dom/PATCHES.md`). No aplicarlo a títulos ni párrafos.
- Imágenes espejadas: `transform: scaleX(-1)` / `scaleY(-1)` se exportan como
  `flipH` / `flipV` de PowerPoint (patch 0002), no como rotación.
- Listas: `<ul>`/`<li>` se exportan como viñetas de texto y pierden el
  marcador de nodo; los pseudo-elementos `::before`/`::after` no se exportan.
  Usar elementos reales (ver `.lista` en `patrones/patrones.css`).
- Una pill (fondo o borde + texto) tiene que ser un bloque o ítem flex; si
  queda `inline` dentro de un contenedor de texto se exporta como texto
  suelto, sin su forma.
- La combinación `border-radius` + `opacity` sobre una misma imagen no se
  preserva de forma confiable al exportar; si una slide depende de eso,
  marcar `[OUTPUT LIMITATION: ...]` o usar un asset ya compuesto.

## Visual Quality

`design-system/slides/tools/visual-quality-check.mjs` es una gate barata y
heurística que el build corre sobre el `.resolved.html` antes de dar el
PPTX por bueno:

```
node design-system/slides/tools/visual-quality-check.mjs --engine-root .osa/engines/html-dom --html <resolved.html> [--json]
```

Carga el HTML en el Chromium de `html-dom`, mide la geometría real
(`getBoundingClientRect`) y clasifica cada slide. Los chequeos son
genéricos, no de marca:

- **Overflow → BLOCK.** Un elemento cuya caja excede el frame de 1920×1080
  de su slide (tolerancia de 2px). Es un recorte real: se corrige el HTML,
  nunca se recorta contenido en silencio.
- **Top-heavy → WARNING.** Todo el contenido visible concentrado en el
  tercio superior, sin nada debajo de ~55% del canvas y con poca altura
  ocupada. Señal de espacio vertical residual, no necesariamente un error.
- **Cajas huecas → WARNING.** Un grupo de 3 o más cajas hermanas de tamaño
  similar (tarjetas, KPIs) cuyo contenido ocupa menos del ~30% de cada
  caja. Suele indicar una altura fija que no responde al contenido; la
  corrección combina redistribución (`flex:1`, `minmax()`) y ajuste de
  contenido/escala dentro de lo que permite el paquete.

El script siempre sale con código 0: el build decide qué hacer (BLOCK
detiene; WARNING permite una única corrección automática y luego se
informa). La gate no exige ocupación mínima ni un layout: una slide con
espacio negativo intencional (portada, divisor, afirmación, cierre) es un
PASS válido. Peso visual y ritmo del deck se juzgan con
`10_Estructura_presentacion.md`.
