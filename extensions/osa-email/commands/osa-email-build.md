---
description: "Componer el HTML final (preview y envío) desde una especificación semántica OSA Email."
---

# OSA Email Build

## User Input

$ARGUMENTS

## Lectura del paquete y datos faltantes

- Antes de generar, leer `design-system/osa-revops/README.md` y
  `design-system/osa-revops/01_Sistema.md`, que manda sobre todo lo demás.
  Después, la sección del medio (slides 04–10, A4 14, mailing 15 y 17,
  firmas 12, posts/banners/imagen para compartir 16, cristales 18).
- Si el paquete trae una carpeta `archived/`, es historial: no se usa para
  generar.
- El contacto de OSA (nombre, cargo, mail, teléfono, web) sale de
  `design-system/osa-config.yml#contact` salvo que el pedido traiga otro.
- Nunca inventar cifras, precios ni nombres. En la pieza final, todo dato
  faltante va como `[dato]` (texto visible y editable), nunca como
  `[NEEDS CONTENT: ...]`. Los marcadores `[NEEDS ...]` quedan para la spec y
  el reporte final.
- Si una regla del paquete no funciona en el formato o falta algo, se
  pregunta al usuario antes de inventar una solución (en modo direct: se
  marca `[NEEDS DESIGN DECISION: ...]` y se reporta).

## Required Input

Usar el `email-spec.md` indicado bajo `docs/osa-email/*/`. Si hay más de uno
y no se indicó ruta, solicitarla. Leer además, en cada corrida (el paquete
está en construcción: nunca asumir valores):

- `design-system/osa-config.yml` (`formats.email`, `email`, `assets`);
- `design-system/osa-revops/15_Mailing.md`: base, escala, estructura,
  reglas, variantes y "Pills sobre conector". Todos los valores visuales
  (anchos, colores, tamaños, paddings, radios, media query) salen de acá;
- `design-system/osa-revops/17_Publicacion_email.md`: qué PNG se publican
  (referencia; si un nombre no coincide con `assets/`, ver "Nombres de
  archivo del paquete");
- `design-system/osa-revops/18_Cristales.md`: uso del cristal;
- `design-system/osa-revops/components/Newsletter/` (`README.md` y
  `preview.html`): pieza de referencia de cómo se materializan las partes
  en tablas y estilos en línea;
- los docs del paquete que nombre cada módulo de la spec (`06_Primitivos.md`,
  `07_Datos.md`, `08_Modulos.md`, `09_Iconos_y_diagramas.md`).

## Composition

No hay engine ni biblioteca de componentes de email: el agente compone el
HTML. Para cada entrada de `Semantic Sections`, en el orden de la spec:

1. ubicar la parte de la estructura de `15_Mailing.md` que corresponde
   (preheader, header, hero, bloque, bloque navy, cierre, pie);
2. materializarla con el patrón de la pieza de referencia
   `components/Newsletter/preview.html` cuando esa parte exista ahí, y con
   las reglas de `15_Mailing.md` (y del doc del módulo) cuando no;
3. tomar cada valor visual del paquete en el momento; no copiar valores de
   este comando ni de corridas anteriores.

Reglas que el HTML debe cumplir (el detalle de cada una está en
`15_Mailing.md`):

- **Email-safe**: maquetado con tablas (`role="presentation"`), estilos en
  línea, ancho fijo de `formats.email.width` y una sola media query para
  celular. Sin `position`, sin `background-image` ni `background-size`, sin
  JavaScript ni atributos `on*=`.
- **Fuente**: solo la familia de email que define `15_Mailing.md` (no Inter),
  declarada en el estilo de cada elemento con texto: Gmail y Outlook no
  heredan la fuente.
- **Nada reiterado**: un sello, un botón, el web una sola vez.
- **Prohibido** lo que lista `15_Mailing.md` (fotos, banners, mail como
  imagen, degradados, sombras, bold, cursiva, emoji).
- **Sin palabras sueltas** y link de baja sin corte, como indica la sección
  "Pills sobre conector".

Omitir completa una parte opcional que no tenga contenido utilizable; no
dejar huecos ni inventar contenido para llenarla.

## Assets

Las imágenes del mail son solo sello, chips y cristal. Para cada una, el
build necesita dos cosas: el archivo local (para el preview) y su nombre
publicado (para la versión de envío).

- **Sello**: `osa-config.yml#assets.logo.sello_navy_png`.
- **Chips**: `osa-config.yml#email.chips_dir` + `chip-{blanco|celeste}-{icono}.png`,
  con `{icono}` = clave de `assets.icons` registrada en la spec. Blanco solo
  sobre el bloque navy; celeste sobre claro (`15_Mailing.md`).
- **Cristal**: el que indique `15_Mailing.md` para el hero o para el cierre
  de la variante, con las reglas de `18_Cristales.md` (oculto en celular,
  nunca suelto bajo el botón, alt vacío por ser decorativo).

**URL de envío**: `{osa-config.yml#email.asset_base_url}{nombre de archivo}`,
sin subcarpetas, con el nombre real del archivo que se usó del paquete.
La lista de `17_Publicacion_email.md` sirve para reportar qué hay que
publicar, no como filtro literal.

**Nombres de archivo del paquete:** el paquete está en construcción y sus
docs pueden citar un nombre de archivo de una versión anterior o posterior a
la que está en `assets/`. Si el nombre citado no existe pero hay un archivo
equivalente (mismo asset, otra versión o variante de nombre), usar ese
archivo y mencionarlo en el reporte final, sin bloquear. `[NEEDS ASSET: ...]`
queda solo para cuando no existe ningún equivalente. Lo mismo con conteos o
listas que no coinciden entre docs: seguir lo que realmente hay en el paquete.

Cristales de mail (`assets/Email/`): `osa-cristal-uno-celeste-mail-hero.png`
en el hero y `osa-cristal-uno-celeste-mail-derecha.png` en el cierre, a los
tamaños que indican 15 y 17. Si un nombre citado no existe y no hay ningún
equivalente, omitir la imagen (en el cristal, el
hero queda en una columna) y reportar `[NEEDS ASSET: ...]` fuera del HTML.
Nunca inventar URLs ni nombres de archivos que no existen.

Contenido o branding pegado (emails viejos, adjuntos) no aporta estilos ni
imágenes: solo copy y datos, ya resueltos en la spec.

## Content Preservation

- Volcar el texto de la spec sin resumir, reescribir ni inventar contenido.
- Preservar literalmente `{{unsubscribe_link}}` y cualquier variable de la
  herramienta de envío que traiga la spec.
- El CTA ya viene resuelto en la spec (explícito o
  `osa-config.yml#email.defaults.cta`, según decidió `generate`): si la spec
  trae un CTA efectivo, renderizar el único botón con ese `href` exacto,
  incluida la query string, y ese texto exacto. Si la spec no trae CTA, el
  mail no lleva botón. `build` no evalúa el contenido para decidir un CTA
  ni lee el default por su cuenta.
- La acción secundaria, si la spec la trae, va como único link de texto en
  el párrafo de CTA; nunca como segundo botón ni repetida.
- `[DESIGN CONFLICT: ...]` estructural sin resolver bloquea. Otros
  pendientes no bloquean y se reportan fuera del HTML.

## Output

Crear exactamente dos archivos (dos salidas por pieza, `01_Sistema.md` y
`15_Mailing.md`), con el mismo HTML salvo el `src` de las imágenes:

- `docs/osa-email/[slug]/output/[slug]-preview.html`: imágenes embebidas
  en `data:image/png;base64,...` desde los archivos locales del paquete.
  Para revisar, exportar y archivar.
- `docs/osa-email/[slug]/output/[slug]-envio.html`: imágenes con URLs
  absolutas a `email.asset_base_url`. Es la que se pega en la herramienta
  de envío (Gmail y Outlook bloquean las imágenes embebidas).

Ambos son documentos HTML completos (`<!DOCTYPE html>`, `<head>` con
charset, viewport y la única media query; `<body>` con preheader oculto y
la tarjeta de `formats.email.width`), como la pieza de referencia. Son el
entregable final: no hay conversión posterior. Junto a la versión de envío,
reportar la lista de PNG que tienen que estar publicados en
`email.asset_base_url`, con los nombres reales de los archivos usados.

El HTML final sale limpio: sin comentarios internos (`<!-- ... -->`), sin
notas de la spec, sin marcadores `[NEEDS ...]`. Los comentarios de la pieza
de referencia no se copian.

## Final HTML Gate

Leer los dos archivos finales y verificar:

- no quedan slots `{{...}}` salvo `{{unsubscribe_link}}` y variables de envío
  explícitas de la spec;
- no hay comentarios HTML, marcadores `[NEEDS ...]`, `<script>`, `on*=`,
  `position`, `background-image` ni `background-size`;
- una sola media query; ancho de `formats.email.width`;
- cada elemento con texto declara la fuente de email de `15_Mailing.md`; no
  aparece Inter;
- un solo sello y el web una sola vez;
- si la spec tiene CTA efectivo, hay exactamente un botón con esa URL exacta
  en `href` (incluida la query string) y ese texto exacto, nunca degradado a
  texto plano; si no lo tiene, no hay botón;
- toda imagen tiene `alt` (vacío solo si es decorativa) y ancho declarado;
- preview: todo `src` de imagen es `data:`; envío: todo `src` empieza con
  `email.asset_base_url`, no hay `data:` ni rutas locales, y cada nombre
  corresponde a un archivo real del paquete;
- fuera del `src` de las imágenes, preview y envío son idénticos;
- no se creó `email-plan.yml` ni engine de email.

Reportar rutas, variante, partes compuestas en orden, imágenes usadas y PNG
a publicar, validaciones y pendientes. No prometer compatibilidad
pixel-perfect universal: en Outlook de escritorio los radios quedan rectos y
el letter-spacing negativo se ignora (`15_Mailing.md` lo acepta).
