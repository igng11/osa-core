---
description: "Construir un PPTX final a partir de una especificación OSA Slides."
---

# OSA Slides Build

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

## Pipeline

`presentation-spec.md` → HTML de autoría 1920×1080 (`html/`) → Visual
Quality Gate → `engines/html-dom` (Node + Chromium + `dom-to-pptx`
vendorizado) → PPTX editable (`output/`) → Structural Validation Gate →
Completion Report.

`html-dom` (default) es el único engine de OSA Slides. No existe un engine
alternativo ni un fallback: si `html-dom` falla, el build queda bloqueado
(ver "Blocking Rules").

## Deck Geometry

This command builds PRESENTATIONS (decks).

- Read geometry exclusively from `formats.deck` de `osa-config.yml`
  (canvas 1920×1080, 16:9, landscape) y de su guía
  (`formats.deck.guide`, `osa-revops/10_Estructura_presentacion.md`).
  Grilla, márgenes y zonas útiles: `05_Layout_y_material.md`; escala
  tipográfica: `04_Tipografia.md`. No copiar esos valores a este comando ni
  inventarlos.
- El HTML se autora siempre a 1920×1080px. `html-dom` lo mapea a PPTX con
  su propio default validado (`bin/export.js` sin `--width`/`--height`):
  **10in x 5.625in** (`9144000x5143500` EMU), viewport 1920×1080px. Build
  nunca calcula esa conversión ni pasa `--width`/`--height` salvo que el
  usuario pida explícitamente otro tamaño físico de diapositiva.
- NEVER use `formats.document` (tamaño/orientación/márgenes de página) unless the user explicitly requests a document instead of a presentation.
- Slide count refers to normal presentation slides, never document pages.

## Required Input

Tomar como fuente principal un `presentation-spec.md` existente bajo:

`docs/osa-slides/*/presentation-spec.md`

Si el usuario proporciona una ruta explícita, usar esa.
Si existe más de una especificación y el usuario no indica cuál, NO elegir arbitrariamente: solicitar la ruta.

## Required Context

Leer obligatoriamente, en cada corrida (el paquete está en construcción:
nunca asumir valores de una corrida anterior):

- el `presentation-spec.md` seleccionado;
- `design-system/osa-config.yml`;
- `design-system/osa-revops/01_Sistema.md` (fuente de verdad);
- `design-system/osa-revops/tokens.css` (valores, como variables CSS);
- los docs del paquete para slides: `10_Estructura_presentacion.md`,
  `05_Layout_y_material.md`, `06_Primitivos.md`, `07_Datos.md`,
  `08_Modulos.md`, `09_Iconos_y_diagramas.md`, `13_Reserva.md`,
  `18_Cristales.md`, y `02_Logo.md`, `03_Color.md`, `04_Tipografia.md`;
- las piezas de referencia `design-system/osa-revops/components/Slide*/`;
- `design-system/slides/SLIDES-GUIDE.md` (mecanismo de autoría para
  `html-dom` y limitaciones del conversor);
- el catálogo de patrones `design-system/slides/patrones/`
  (`patrones.css` y `patrones.html`): tipos de slide del paquete ya
  resueltos y probados contra el conversor (ver "Catálogo de patrones" en
  `SLIDES-GUIDE.md`).

La especificación de la presentación define QUÉ construir.
El paquete OSA RevOps define CÓMO debe verse y qué assets pueden utilizarse.

## Prohibición de reutilizar decks previos como referencia

La autoría HTML se hace exclusivamente a partir de lo listado en "Required
Context" arriba. Fuera de eso:

- `build` **NO debe buscar, listar, leer ni reutilizar** ningún deck
  anterior bajo `docs/osa-slides/` (otro slug, u otra ejecución previa del
  mismo slug) como referencia visual o estructural — ni su
  `presentation-spec.md`, ni su HTML en `html/`, ni su PPTX en `output/`.
- Tampoco debe consultar outputs de acceptance, fixtures de regresión ni
  smoke tests (`docs/osa-slides/*-fixture/`, `tests/fixtures/`, o
  cualquier HTML/PPTX generado por una corrida de test) como fuente de
  composición para una presentación nueva.
- El catálogo `design-system/slides/patrones/` no es un deck previo: es
  parte del Required Context y se consulta siempre (estructura, no
  contenido).
- La única otra excepción es que el usuario pida explícitamente reutilizar o
  partir de una presentación anterior concreta — en ese caso sí, y solo
  con esa fuente nombrada, nunca eligiéndola por su cuenta.

El HTML de `html/` se reconstruye siempre desde la versión vigente de
`presentation-spec.md`: si ya existe un HTML previo para el mismo slug, se
sobrescribe — nunca se reutiliza sin volver a autorarlo, ni siquiera cuando
su contenido parece igual.

Ver contenido idéntico entre un deck nuevo y uno preexistente no es, por sí
mismo, evidencia de una violación de esta regla — pero sí lo es haber
leído o listado el HTML/spec de otro deck durante la autoría.

## Compatibilidad con specs V1

`presentation-spec.md` es el documento Markdown que produce `osa-slides.md`
(generate). Una spec anterior que nombra un `layout`/`composition` cerrado
(p. ej. `card_grid`, `numbered_list`) o una spec nueva que nombra un
primitivo, módulo o composición de referencia del paquete, se interpretan
igual: **esas menciones son pistas semánticas, nunca una
limitación del renderer.** Si la spec dice "4 beneficios equivalentes → tarjetas", build
entiende el contenido y lo autora como HTML/CSS real siguiendo las reglas
de tarjetas del paquete. Una spec V1 simple (con `layout`/`composition` ya
resueltos) sigue siendo perfectamente consumible: build la lee, interpreta
la jerarquía/contenido que describe y decide la composición HTML/CSS a
partir de eso y del paquete — nunca fuerza el contenido a encajar en la
forma exacta mencionada si el contenido real pide algo distinto.

## Autoría HTML

Para cada slide de `presentation-spec.md`, crear una sección
`<section class="slide">` de 1920×1080px con HTML/CSS real (mecanismo en
`SLIDES-GUIDE.md`):

- **Interpretar la spec, no traducirla mecánicamente.** Leer el propósito,
  la jerarquía y el contenido de cada slide y componerla según el paquete:
  estructura del deck y composiciones de referencia en
  `10_Estructura_presentacion.md`, grilla en `05_Layout_y_material.md`,
  primitivos en `06_Primitivos.md`, datos en `07_Datos.md`, módulos en
  `08_Modulos.md`, íconos/diagramas en `09_Iconos_y_diagramas.md`,
  cristales en `18_Cristales.md`. Las piezas `components/Slide*/` son
  referencia de cómo el paquete resuelve cada tipo de slide; se leen, no se
  copian a ciegas.
- **Consultar el catálogo al elegir la composición.** Si la slide es de un
  tipo que `design-system/slides/patrones/patrones.html` ya resuelve (divisor
  con posición, R1, M4, M5, M6, M7, M8, M10, G2, entre otros), enlazar
  `patrones.css` después de `tokens.css` y partir de esa estructura,
  adaptándola al contenido de la spec. Lo marcado `PROVISORIO` en el
  catálogo se usa solo si la slide lo necesita, y se informa en el
  Completion Report como decisión pendiente del paquete.
- **Valores solo desde `osa-revops/tokens.css`**: color, tipografía, radios
  y espaciados por variable CSS del paquete — nunca un hex o tamaño literal
  que ya tenga token. Si un valor necesario no está en los tokens ni en los
  docs, marcar `[NEEDS DESIGN DECISION: ...]` en vez de inventarlo.
- **Mantener variedad real entre slides** según el contenido de cada una;
  no repetir mecánicamente la misma estructura slide tras slide.
- **Preservar la jerarquía del contenido** de la spec: qué es el título,
  qué es soporte, qué es el dato destacado.
- No inventar contenido ni assets que la spec no traiga; los mismos
  marcadores (`[NEEDS CONTENT: ...]`, `[NEEDS ASSET: ...]`, etc.) de
  siempre siguen aplicando (ver "Blocking Rules").

### Assets: referencias semánticas únicamente

Referenciar assets con el esquema semántico que `engines/html-dom`
resuelve contra `osa-config.yml#assets` — nunca una ruta hardcodeada:

- `osa-asset://categoría.clave` (p. ej. `osa-asset://cristales.par_claro`,
  `osa-asset://logo.sello_navy_png`) en cualquier `src=` o
  `background-image:url(...)`.
- `<!--osa-inline-svg:categoría.clave;attr=valor-->` (p. ej.
  `<!--osa-inline-svg:logo.sello_navy_svg;width=N;height=M-->` o
  `<!--osa-inline-svg:icons.crm;...-->`) para inlinear un SVG real del
  paquete como vector editable (nunca rasterizado).

**El HTML de salida nunca debe contener** un `file:///...` absoluto, una
ruta absoluta del repo/proyecto, ni un data-URI armado a mano — eso lo
resuelve `engines/html-dom` automáticamente (ver `engines/html-dom/lib/
osa-assets.js`). Si una referencia semántica no existe en
`osa-config.yml`, el engine falla con un error explícito — nunca inventar
una ruta para evitarlo; eso es un asset faltante real (`[NEEDS ASSET:
...]`), no un bug a parchear con una ruta manual.

### Tipografía

`engines/html-dom` inyecta automáticamente los `@font-face` reales de
`osa-config.yml#typography` (no declararlos en el HTML). Cada peso es una
familia distinta, elegida por `font-family` con su `menu_name` exacto
(p. ej. "Inter Light", "Inter", "Inter Medium"), nunca por `font-weight`
sobre una familia compartida — ver `SLIDES-GUIDE.md`. Qué peso corresponde
a cada uso, y la prohibición de bold, se leen de `04_Tipografia.md` y de
"Formatos de entrega" en `10_Estructura_presentacion.md`.

### Texto: `white-space:nowrap` solo donde corresponde

Aplicar `white-space:nowrap` explícitamente a **pills, etiquetas cortas,
labels pequeños, y cualquier texto corto dentro de un elemento chico o
rotado** — evita que PowerPoint envuelva una etiqueta de una sola línea a
dos (ver `engines/html-dom/PATCHES.md` y `SLIDES-GUIDE.md`).

**No aplicarlo indiscriminadamente a títulos, párrafos ni texto corrido**
— ahí el wrap normal es el comportamiento correcto.

## Strict Visual Fidelity

The builder MUST:

- use only colors from the package tokens (`osa-revops/tokens.css`);
- use approved assets (`osa-config.yml#assets`) without filters, tints or
  deformation beyond what the package allows;
- preserve full logo bounds and proportions (contain-fit, never cropped or
  stretched), with the clear space and minimum size of `02_Logo.md`;
- follow the package rules for color, typography, layout, primitives,
  modules, data, icons, crystals and reserved elements (docs 02–10, 13, 18)
  — read them, never assume them;
- use the exact `menu_name` declared per weight in
  `osa-config.yml#typography.*.files` (resolved automatically by
  `html-dom`) and never silently substitute a required weight for another.

Nunca generar un efecto que el conversor no soporte (p. ej. un degradado
radial o un ruido SVG) ni intentar reproducirlo a mano en OOXML
(`a:gradFill` u otro XML escrito a mano): si una propiedad obligatoria del
paquete no es reproducible por `html-dom`, reportar `[OUTPUT LIMITATION: ...]`
(limitaciones en `SLIDES-GUIDE.md`).

The builder MUST NOT rasterize text or shapes to images to achieve a visual effect, and MUST NOT convert a DOCX into a PPTX.

## Visual Quality Gate (previo a exportar)

Antes de invocar `engines/html-dom` para producir el PPTX final, correr una
inspección barata y heurística sobre el HTML ya autorado — no visión por
computadora, no un render→revisión→corrección iterativo del PPTX. La gate
mira el render del browser con el mismo motor (Chromium) que `html-dom` usa
para medir el DOM.

Ejecutar:

```
node design-system/slides/tools/visual-quality-check.mjs \
  --engine-root .osa/engines/html-dom \
  --html <ruta del HTML ya resuelto por html-dom, .resolved.html> \
  --json
```

(`--engine-root` es la ruta del engine resuelta en "Official Engine
Resolution"; el script reutiliza el Puppeteer ya instalado junto a
`html-dom`.) `bin/export.js` escribe el `.resolved.html` (assets y fuentes
ya resueltos) junto al PPTX de salida; si todavía no existe en este paso,
generarlo con una primera corrida del export y pasar la gate sobre ese
archivo antes de dar el PPTX por válido.

El resultado por slide es uno de:

- **PASS**: sin señales de desequilibrio evidente.
- **VISUAL WARNING**: al menos una señal heurística (criterio en
  `SLIDES-GUIDE.md#visual-quality`): contenido concentrado en el tercio
  superior con el resto vacío sin razón aparente, o una grilla de cajas
  similares con el interior mayormente vacío (indicio de altura fija que no
  responde al contenido).
- **BLOCK**: solo ante evidencia dura — overflow real (contenido que excede
  el canvas de 1920×1080) o elemento posicionado fuera de esos límites.

Una `VISUAL WARNING` permite **una única iteración automática** de ajuste
del HTML (p. ej. cambiar una altura fija por `flex:1`/`minmax()`,
redistribuir verticalmente, ajustar escala dentro de lo que permite
`04_Tipografia.md`) y volver a correr la gate una vez. Si sigue en
`VISUAL WARNING`, continuar con la exportación igual e informarlo en el
Completion Report. **No repetir la corrección en loop**.

Un `BLOCK` detiene el build antes de dar el PPTX por bueno — corregir el
HTML (nunca recortar contenido silenciosamente) y volver a correr la gate.

La gate es deliberadamente laxa: no exige ocupación mínima del canvas, no
impone un layout ni fuerza relleno artificial. Una slide con mucho espacio
negativo intencional (portada, divisor, afirmación, cierre) puede ser PASS.

## Official Engine Resolution

**No asumir que el build corre desde `osa-core`.** Resolver el engine
relativo a la raíz del proyecto consumidor, nunca a un clon de benchmark
externo (`osa-slides-benchmark` u otro clon fuera de la instalación
oficial) — ese clon fue solo el entorno de prueba aislado, nunca una
fuente válida en producción.

Buscar, en este orden:

1. `.osa/engines/html-dom/bin/export.js` relativo a la raíz del proyecto
   (convención de instalación oficial, igual a `.osa/engines/docx/`).
2. Si el proyecto actual **es** el propio `osa-core` (el repo fuente,
   detectable porque `engines/html-dom/bin/export.js` existe junto a
   `design-system/` en la raíz sin pasar por `.osa/`), usar esa ruta
   directamente.

Si ninguna de las dos existe, `html-dom` no está instalado en este
proyecto: no es un error de build, es una instalación incompleta. Informar
que falta el runtime e indicar que debe ejecutarse
`osa-core/install-osa.ps1 -TargetProject <proyecto>`; no sustituirlo por un
builder ad hoc ni generar el PPTX por otra vía.

Invocar el engine con Node (`node <ruta>/bin/export.js <html> --output
<pptx> --title ... --author ...`), nunca reimplementando su lógica ni
llamando directamente a `vendor/dom-to-pptx-osa/` — la única superficie
soportada es `bin/export.js`.


**Nombres de archivo del paquete:** el paquete está en construcción y sus
docs pueden citar un nombre de archivo de una versión anterior o posterior a
la que está en `assets/`. Si el nombre citado no existe pero hay un archivo
equivalente (mismo asset, otra versión o variante de nombre), usar ese
archivo y mencionarlo en el reporte final, sin bloquear. `[NEEDS ASSET: ...]`
queda solo para cuando no existe ningún equivalente. Lo mismo con conteos o
listas que no coinciden entre docs: seguir lo que realmente hay en el paquete.

## Blocking Rules

Antes de generar:

- El modo template es el comportamiento por defecto cuando la spec contiene placeholders. El usuario no necesita solicitarlo explícitamente.
- `[NEEDS CONTENT: ...]` nunca bloquea el build. En el PPTX, cada dato faltante va como `[dato]`, visible y editable; no completarlo con datos inventados.
- `[NEEDS ASSET: ...]` no bloquea cuando el paquete o la spec permiten una representación neutra. Usar el fallback permitido (un placeholder visible con el texto `[NEEDS ASSET: ...]` en el área reservada, nunca un asset inventado ni omitido).
- `[NEEDS DESIGN DECISION: ...]` no bloquea cuando el paquete o la spec ya definen un default seguro. Aplicar ese default e informar la decisión en el reporte final.
- `[DESIGN CONFLICT: ...]` no resuelto siempre bloquea el build.
- Un pedido que viola una regla dura del paquete (p. ej. usar algo que `13_Reserva.md` excluye, o un uso del logo o de los cristales que `02_Logo.md`/`18_Cristales.md` prohíben) bloquea: es una violación, no una decisión pendiente.
- Un error real de `html-dom` (falla de Chromium, excepción del conversor, asset semántico no resuelto) bloquea el build tal cual — nunca se reintenta silenciosamente por otra vía ni se genera el PPTX con otra herramienta.
- La presencia de placeholders, por sí sola, nunca es motivo para detenerse ni pedir confirmación.
- No inventar logos, fotografías, claims, datos comerciales, nombres, contactos ni información del partner/cliente.

Si el build se bloquea, informar el marcador, regla o recurso exacto, explicar por qué no existe un fallback seguro y no generar un PPTX parcial. En cualquier otro caso, continuar automáticamente con la generación y la validación estructural.

## Output

Crear siempre:

- `docs/osa-slides/[slug]/html/[presentation-name].html` — el HTML fuente
  real usado para generar la presentación (todas las slides, cada una en su
  propia `<section class="slide">`, en un solo archivo). Es el artefacto
  auditable: legible y editable, sin ningún `file:///` ni data-URI
  hardcodeado (esos solo existen en el `.resolved.html` que genera
  `engines/html-dom`).
- `docs/osa-slides/[slug]/output/[presentation-name].pptx` — PPTX editable:
  texto y formas nativas (PptxGenJS vía `dom-to-pptx`), nunca texto
  rasterizado a imagen, con Inter embebida en las tres familias declaradas.

Nota de entrega: según `10_Estructura_presentacion.md` ("Formatos de
entrega"), a clientes se envía PDF y el PPTX es para edición interna. El
core produce el PPTX; el PDF se exporta desde PowerPoint (fuera de este
comando). No generar PDF ni imágenes como entregable salvo que el usuario
lo solicite explícitamente.

## Implementation Requirements

- Mantener exactamente la cantidad de slides definida en `presentation-spec.md` (salvo división por desborde, ver abajo).
- Preservar la jerarquía especificada en la spec, compuesta según el paquete.
- Utilizar exclusivamente valores y assets aprobados, siempre por referencia semántica (`osa-asset://...`, `osa-inline-svg`, variables de `tokens.css`).
- Insertar imágenes desde sus archivos reales; no reconstruir el logo, íconos ni cristales.
- Preservar proporciones de todos los assets.
- Las fuentes las resuelve `engines/html-dom` (inyecta los `@font-face` reales y el `fonts:[]` explícito a partir de `osa-config.yml`, nunca `autoEmbedFonts`).
- Si un peso tipográfico requerido no tiene archivo declarado en `osa-config.yml`, detenerse antes de sustituirlo silenciosamente.
- Si el contenido de una slide no entra razonablemente, preferir ajustar la composición (menos columnas, texto más breve donde la spec lo permita) antes que forzar overflow; si genuinamente no entra, dividir en una slide adicional en vez de encoger el texto por debajo de la escala de `04_Tipografia.md`.
- El PPTX debe seguir siendo editable en PowerPoint.
- Todo placeholder conservado debe seguir visible y editable; no rasterizarlo ni eliminarlo durante la maquetación.

## Structural Validation Gate (default)

La generación NO termina al guardar el `.pptx`: antes de reportarlo como
completo, validarlo estructuralmente reabriendo el archivo ya generado
(nunca como quien lo escribe). Un `.pptx` es un paquete ZIP (OOXML), así
que la validación se hace con PowerShell + `System.IO.Compression`, sin
ningún runtime Python ni librería adicional:

```powershell
Add-Type -AssemblyName System.IO.Compression.FileSystem
$zip = [System.IO.Compression.ZipFile]::OpenRead($pptx)
try {
  $slides = @($zip.Entries | Where-Object { $_.FullName -match '^ppt/slides/slide\d+\.xml$' })
  $read = { param($e) $r = New-Object System.IO.StreamReader($e.Open()); try { $r.ReadToEnd() } finally { $r.Dispose() } }
  $pres = & $read ($zip.GetEntry('ppt/presentation.xml'))
  # $slides.Count, <p:sldSz cx=... cy=...>, <a:t>, <p:sp>/<p:pic>, ppt/media/*
} finally { $zip.Dispose() }
```

El build default:

- valida que el `.pptx` sea un ZIP OOXML válido y abrible, con `ppt/presentation.xml`;
- valida que la cantidad de entradas `ppt/slides/slide*.xml` sea la definida en `presentation-spec.md` (considerando divisiones por desborde);
- valida que el canvas sea 16:9 en el tamaño nativo de `html-dom`: `<p:sldSz cx="9144000" cy="5143500">` (10in x 5.625in);
- valida que cada slide tenga al menos un texto no vacío (`<a:t>`) y al menos una forma nativa (`<p:sp>`) — es decir, que ninguna slide sea una única imagen de pantalla completa;
- valida que todo dato faltante siga presente como `[dato]` editable en el XML de su slide y que no quede ningún `[NEEDS CONTENT: ...]`;
- valida que los assets referenciados en el HTML fuente hayan sido insertados (imágenes en `ppt/media/` o SVG inline convertidos a vector);
- valida que las tres familias declaradas (`menu_name` de `osa-config.yml#typography`) estén embebidas: un `<p:font typeface="...">` por familia dentro de `<p:embeddedFontLst>` de `ppt/presentation.xml` y sus `ppt/fonts/*.fntdata`;
- valida que el HTML fuente guardado en `html/` no contenga ningún `file:///` ni data-URI hardcodeado.

Esta validación es estructural, no visual. El build default NO renderiza el
PPTX a imágenes ni PDF, no abre PowerPoint (COM) ni LibreOffice/soffice para
inspeccionarlo, y no entra en ciclos de render del PPTX → inspección →
corrección. Esto es distinto del "Visual Quality Gate", que inspecciona el
HTML/DOM con una única iteración de corrección permitida.

Si la validación estructural falla, informarlo y no reportar el PPTX como
completo; el build default no reintenta automáticamente para corregirlo.

Una revisión visual iterativa (render a imagen, inspección slide por slide,
corrección y nuevo render) es un paso opcional y explícito que el usuario
puede solicitar aparte; no es parte del build default.

## Completion Report

Al finalizar informar:

- engine usado (`html-dom`) y ruta resuelta;
- ruta del HTML fuente en `html/` y ruta del PPTX;
- cantidad de slides;
- assets utilizados (claves `category.key`);
- resultado del Visual Quality Gate por slide (PASS/VISUAL WARNING/BLOCK)
  y, si quedó una `VISUAL WARNING` tras la única corrección permitida, cuál;
- validaciones estructurales realizadas y su resultado;
- cualquier diferencia inevitable respecto a `presentation-spec.md` y
  cualquier `[OUTPUT LIMITATION: ...]`;
- placeholders conservados y defaults seguros aplicados;
- recordatorio de entrega: el PDF para clientes se exporta desde PowerPoint.
