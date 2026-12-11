---
description: "Construir un DOCX final a partir de una especificación OSA Doc."
---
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

## Document Geometry

This command builds DOCUMENTS.

- Read geometry exclusively from `formats.document` in `design-system/osa-config.yml`.
- Default: A4 portrait, márgenes `formats.document.default_margins_mm`.
- NEVER use `formats.deck.canvas`, 16:9, 1920×1080 or slide geometry. El engine rechaza geometría de deck.
- Page count refers to normal document pages.

## Strict Visual Fidelity

The builder MUST:

- use only colors resolved from `identity.color_roles` or token names of `design-system/osa-revops/tokens.json`;
- use only the page background allowed by `formats.document.rules.allowed_backgrounds`;
- preserve full logo bounds and proportions;
- implement every defined border radius;
- preserve typography family, weight, tracking and line-height;
- keep headings in Regular, never bold (ver `04_Tipografia.md`);
- never silently replace a required font;
- never silently flatten a rounded component into a square one.

If DOCX primitives cannot reproduce a required component faithfully, report `[OUTPUT LIMITATION: ...]` and omit that element.

The builder MUST NOT invent a visual workaround merely because it is easier to implement in Word.
# OSA Doc Build

## User Input

$ARGUMENTS

## Required Input

Tomar como fuente principal un `document-spec.md` existente bajo:

`docs/osa-docs/*/document-spec.md`

Si el usuario proporciona una ruta explícita, usar esa.
Si existe más de una especificación y el usuario no indica cuál, NO elegir arbitrariamente: solicitar la ruta.

## Required Context

Leer obligatoriamente, en cada corrida (el paquete está en construcción; nunca
asumir valores de corridas anteriores):

- el `document-spec.md` seleccionado;
- `design-system/osa-revops/01_Sistema.md` — fuente de verdad de la identidad;
- `design-system/osa-revops/14_Documentos_A4.md` — norma de documentos (`formats.document.guide`);
- `design-system/osa-config.yml` — roles de color, tokens, tipografía, formato y assets;
- `design-system/osa-revops/tokens.json` — valores (los lee el engine; no copiarlos al plan).

La especificación del documento define QUÉ construir.
OSA Core define CÓMO debe verse y qué assets pueden utilizarse.

## Norma y límites del DOCX

Los documentos A4 de OSA se entregan **siempre en DOCX** editable; nunca
PDF ni HTML como entregable. `14_Documentos_A4.md` es la norma de contenido,
jerarquía y color. Sus medidas están en px a 96 dpi; el engine trabaja en
puntos, así que los tamaños de la escala se convierten con pt = px × 0,75,
sin redondear hacia otro valor de marca.

Qué resuelve el engine DOCX (contrato A4 v3) y qué no:

- **Tipografía:** Inter embebida en el DOCX (Light, Regular y Medium, cada
  peso como su propia familia: `Inter Light` / `Inter` / `Inter Medium`, los
  nombres reales de la tabla `name` de cada TTF). Word la usa aunque Inter no
  esté instalada. Escala, interlineado y tracking por estilo salen de
  `tokens.json#type` (grupo "Documento A4") más `typography.style_overrides`
  de `osa-config.yml` (hoy vacío). Nunca negrita: el peso es la familia.
- **Medidas desde tokens:** titular desde `a4-titular-desde`, aire titular →
  contenido `a4-titular-a-contenido`, pill `a4-pill-alto`/`a4-pill-padding`,
  chip `a4-chip`, padding P8 `a4-p8-padding`, texto corrido
  `a4-texto-corrido`, línea del eje `linea-eje-alto-a4` (reparto 40/30/30
  leído de la nota del token), cifra en serie `a4-cifra-serie`, sellos,
  radios, márgenes y gutter.
- **Lo resuelve el engine:** titular en dos tonos (juntos si entran en una
  línea; si no, cada tono en su línea, y avisa si un tono corta), header de
  páginas internas (pill + sello Ø40) y pie "n de N" en contenido, índice,
  divisor y **cierre** (solo la portada va sin número), sello Ø48 de portada,
  cristales de portada (hasta ≈2/3 del ancho contando lo que sale), divisor
  (espejado, saliendo por la derecha, 64 de aire) y cierre (1/3–1/2 del alto,
  saliendo por la derecha, 64 de aire), nunca más grandes que su archivo;
  "Preparado para" al pie, línea del eje, tarjetas P4 con la regla del 60%
  en toda tarjeta, proceso P8 (modos secuencia y etapa actual), cifras P6
  (una cifra sin confirmar omite el bloque entero), pasos, índice, divisor,
  tabla, botón CTA, contactos con chips, gráficos G1–G5 y G7, diagramas
  D1–D6, texto corrido de 450 y marca de `[dato]` al tamaño del texto.
- **Avisos del build** (`builder.warnings`, van al reporte): más de un navy
  por página, contenido que pasa el margen inferior, tono de titular que
  corta línea, cifra P6 omitida, divisor en documentos de menos de 12
  páginas, propuesta con índice en 6 páginas o menos, portada sin cristal.
- **Aproximaciones sobrias (informar en el reporte):** la marca de `[dato]`
  es un sombreado de texto sin radio 4; las cifras van sin cifras tabulares;
  las alturas de tarjetas y piezas se calculan midiendo el texto con las
  mismas TTF, así que un texto editado después en Word puede desbordar su
  caja; los gráficos y diagramas son formas editables, no gráficos de datos
  vinculados (cambiar una cifra no redibuja la barra).
- **Se omite** y se informa como `[OUTPUT LIMITATION: ...]`: la banda de
  rango de G1 y de D4 (si no hay rango, va "[rango]" en la nota), íconos
  dentro de tarjetas (M2/M4; el paquete trae los íconos en SVG y el engine
  no los rasteriza), M5–M9 como módulos propios y cualquier composición que
  no esté en el contrato. No inventar features del engine.

**Nombres de archivo del paquete:** el paquete está en construcción y sus
docs pueden citar un nombre de archivo de una versión anterior o posterior a
la que está en `assets/`. Si el nombre citado no existe pero hay un archivo
equivalente (mismo asset, otra versión o variante de nombre), usar ese
archivo y mencionarlo en el reporte final, sin bloquear. `[NEEDS ASSET: ...]`
queda solo para cuando no existe ningún equivalente. Lo mismo con conteos o
listas que no coinciden entre docs: seguir lo que realmente hay en el paquete.

## Required Intermediate Plan

Antes de invocar el engine, traducir la especificación seleccionada a:

`docs/osa-docs/[slug]/document-plan.yml`

El plan debe ser YAML declarativo, trazable a `document-spec.md` y compatible con `OsaPlanBuilder`: debe declarar el documento, sus páginas, el background y los blocks de cada página. No incluir rutas absolutas ni valores de color: los colores se nombran y el engine los resuelve desde `tokens.json`.

### Contrato de `document-plan.yml` (A4 v3)

```yaml
document:
  size: A4                 # opcional; solo formats.document.allowed_sizes
  orientation: portrait    # opcional; solo formats.document.allowed_orientations
  format: propuesta        # opcional: guia | informe | propuesta | ... (activa los avisos del formato)
pages:
  - kind: cover            # cover | content | divider | closing | free (default free = contrato anterior)
    section: "Diagnóstico" # label de la pill del header (content, divider y closing)
    background: {type: color, value: page}   # opcional; único valor admitido
    crystal:               # solo portada, divisor y cierre (18_Cristales.md)
      asset: cristales.diagonal_claro   # category.key de osa-config.yml#assets.cristales
      bleed: left          # left | right | none (default: left en portada, right en divisor y cierre)
      flip: false          # espejado (default true en el divisor); se elige para que el corte
                           # caiga del lado de la placa transparente (regla 9)
      # width_px / x_px / y_px / bleed_share: opcionales; nunca más grande que el archivo
    eje_line: true         # default en portada y cierre
    blocks: [...]

  - kind: divider          # número en Display 72 y, a 32, el nombre en H1; grupo centrado
    section: "Diagnóstico"
    number: "02"
    title: "Diagnóstico"
    crystal: {asset: cristales.dispersos_claro}   # sin blocks
```

Bloques:

```yaml
- type: title        # dos tonos; style display | h1 | h2 | h3 (default display en portada, h1 en el resto)
  text: "Primer tono"
  second_tone: "segundo tono"
- type: heading      # subtítulo de un tono (default h3)
  text: "..."
- type: body         # admite [dato] y **énfasis en Medium**
  text: "..."
  style: cuerpo      # cuerpo | lead (18, párrafo del cierre) | dato
  color: body        # o secondary
  width: text        # text (a4-texto-corrido, default) | full | 1-12 columnas
- type: cards        # P4: 1-4 columnas, mismo alto, regla del 60% en todas
  variant: parallel  # parallel (superficie; máx. una highlight en navy) | sequence
  columns: 2
  numbered: false
  items: [{title: "...", body: "...", highlight: false}]
- type: process      # P8: 2-4 etapas; en 4 columnas si cada título entra (si no: columns: 2)
  mode: sequence     # sequence (progresión; borde línea solo en la blanca) |
                     # current (todas blancas con borde navy; la actual rellena)
  current: 2         # solo con mode current: índice 0-based de la etapa actual
  deliverable_label: "Entregable"
  items: [{title: "...", body: "...", deliverable: "...", stage: "pill (default title)"}]
- type: figures      # P6: 1-4 cifras; una cifra con [dato] se omite (y si no queda ninguna, el bloque)
  items: [{value: "23%", label: "...", highlight: false}]
- type: steps        # lista en filas con número en bloque de 32 (próximos pasos)
  width: text
  items: [{title: "...", text: "Responsable: [dato] · Fecha: [dato]"}]
- type: index        # filas de 56, número en bloque de 32, página a la derecha en dato 12
  items: [{title: "Diagnóstico", page: 4}]   # sin page: la primera página con section igual
- type: table        # variante A4 de G6: columnas en límites de grilla
  columns: [3, 5, 4] # spans; suman 12 (o width)
  header: ["Etapa", "Hallazgo", "Evidencia"]
  rows: [["...", "...", "[dato]"]]           # hasta 6 columnas y 8 filas
- type: button       # CTA navy, alto 44, pill; cuenta como el navy de la página
  text: "Agendar una reunión"
  url: "https://..." # opcional; default osa-config.yml#email.defaults.cta.url
- type: chart        # 07_Datos.md; título en label suelto con la unidad una vez
  kind: G2           # G1 líneas | G2 barras verticales | G3 barras horizontales |
                     # G4 apiladas | G5 donut | G7 línea de tiempo
  title: "Conversión por etapa, en %"
  note: "Datos ilustrativos"   # marca de ejemplo, a la derecha del título
  width: 7           # columnas; default 7 con explanation (5/7), 12 sin ella
  explanation: {title: "...", text: "...", side: left}
  variant: highlight # G2/G3: progression (la final navy) | highlight (serie celeste + highlight navy)
  highlight: 4
  items: [{label: "Lead a MQL", value: 62, display: "62"}]   # cifras numéricas; nunca [dato]
  # G1: categories: [...], mode: progression | highlight,
  #     series: [{name, role: main | secondary | reference, values: [...], projection_from: i}]
  # G4: segments: [hasta 3], items: [{label, values: [...]}]
  # G5: items con value y label; highlight: índice del segmento navy
  # G7: items: [{period: "T1", value: 120, label: "..."}]
- type: diagram      # 09: panel de superficie sin borde, kit escalado ×0,57, texto escala A4
  kind: D2           # D1 hub | D2 proceso | D3 ciclo | D4 embudo | D5 matriz | D6 cronograma
  note: "Estado ilustrativo"
  center: true       # default: centrado en el alto libre si es el último bloque
  # D1: core: {title, fields}, items: [{side: left|right, title, fields: [{name, value}]}]
  # D2: items: [{title, state: done|current|pending|result, fields: [...]}]
  # D3: stages: [...], items: [{name, status, states: [...]}]
  # D4: title, items: [{label, value, display}], highlight, annotation: {index, text}
  # D5: axes: {x: [bajo, alto], y: [bajo, alto]}, quadrants: [4], items: [{text, x, y, selected}]
  # D6: weeks, today, items: [{name, start, end, deliverable}]
  # fields: [{name: "Entregable", value: "...", failed: false}]  # failed: chip punteado
- type: contacts     # hasta 2 contactos con chips; web una sola vez
  # sin items: sale de osa-config.yml#contact.default y contact.web; lo que falte, [dato]
- type: prepared_for # portada, anclado al margen inferior
  text: "Preparado para ..."
  date: "..."
# Contrato anterior (solo páginas free): logo, card.
```

Reglas del contrato:

- `kind` decide el mobiliario de la página, que pone el engine (no el plan):
  - `cover`: sello Ø48 en (56, 56), título a 32 del sello, cristal, línea del
    eje, sin header ni número.
  - `content`, `divider` y `closing`: header (pill `section` + sello Ø40
    tocando el margen derecho), titular desde `a4-titular-desde` y "n de N".
    El cierre suma cristal y línea del eje; el divisor, su grupo centrado y
    su cristal.
  - `free`: contrato anterior, sin mobiliario (compatibilidad).
- El sello va una vez por página y lo pone el engine.
- `color` acepta un rol de `identity.color_roles` o un nombre de token de
  `tokens.json`. Nunca HEX. Los colores de tarjetas, proceso, cifras,
  gráficos y diagramas salen de la variante o del estado, no del plan.
- Tamaños, interlineados, tracking, padding, radios y diámetros no van en el
  plan: los resuelve el engine desde `tokens.json`.
- `[dato]` solo en texto, al tamaño del texto que lo rodea, con fondo
  `pending`. Nunca en lugar de una cifra P6, de una barra ni de un punto de
  gráfico (el build lo rechaza o lo omite).
- Navy: como máximo un elemento por página (avisa si hay más). La secuencia
  o el proceso van una sola vez por documento. Diagrama y cristal nunca en
  la misma página (el build lo rechaza).
- Datos de ejemplo en gráficos y diagramas: siempre con su `note`
  ("Datos ilustrativos", "Estado ilustrativo"...).
- Bloques admitidos: los de arriba. Cualquier otro tipo es un error.

Construir el DOCX importando `OsaPlanBuilder` desde el engine oficial y pasándole la raíz del proyecto, la ruta del plan y `design-system/osa-config.yml`.

## Official Engine Resolution

Resolver primero el runtime oficial desde la raíz del proyecto:

- engine: `.osa/engines/docx/`;
- Python obligatorio: `.osa/engines/docx/.venv/Scripts/python.exe`;
- módulos reutilizables: `engine.py`, `components.py`, `plan_builder.py`, `a4_pieces.py` y `builder.py`.

Si ese engine y su Python existen, usarlos obligatoriamente y ejecutar toda lógica DOCX con ese intérprete. Importar y reutilizar las APIs del engine instalado; no buscar, seleccionar, crear ni ejecutar builders específicos bajo `docs/osa-docs/` u otra carpeta del documento.

Solo informar que falta el runtime si el engine oficial o su intérprete no existen. En ese caso, indicar que debe ejecutarse `osa-core/install-osa.ps1 -TargetProject <proyecto>`; no sustituir el runtime oficial por un builder ad hoc.

## Blocking Rules

Antes de generar:

- El modo template es el comportamiento por defecto cuando la spec contiene placeholders. El usuario no necesita solicitarlo explícitamente.
- `[NEEDS CONTENT: ...]` nunca bloquea el build. En el DOCX, cada dato faltante va como `[dato]`, visible y editable; no completarlo con datos inventados.
- `[NEEDS ASSET: ...]` no bloquea cuando OSA o la spec permiten una representación neutra. Usar el fallback permitido y mantenerlo visible y editable; por ejemplo, un logo de partner faltante se representa como `[LOGO PARTNER]`, sin reconstruir ni inventar la marca.
- `[NEEDS DESIGN DECISION: ...]` no bloquea cuando OSA o la spec ya definen un default seguro. Aplicar ese default, conservar visible el marcador cuando siga siendo útil para personalizar el template e informar la decisión en el reporte final.
- `[OUTPUT LIMITATION: ...]` no bloquea: el elemento se omite y se informa.
- `[DESIGN CONFLICT: ...]` no resuelto siempre bloquea el build.
- Un asset imprescindible bloquea únicamente cuando no existe un fallback permitido y su ausencia impide construir una salida válida o fiel a OSA. Una tipografía obligatoria no disponible cuenta como asset imprescindible sin fallback permitido.
- Una decisión pendiente bloquea únicamente cuando es estructural y ni OSA ni la spec proporcionan un default seguro; es estructural si sin ella no se pueden determinar propiedades como tipo de pieza, geometría, cantidad u orden de páginas, o composición necesaria.
- La presencia de placeholders, por sí sola, nunca es motivo para detenerse ni pedir confirmación.
- No inventar logos, fotografías, claims, datos comerciales, nombres, contactos ni información del partner/cliente.

Si el build se bloquea, informar el marcador o recurso exacto, explicar por qué no existe un fallback seguro y no generar un DOCX parcial. En cualquier otro caso, continuar automáticamente con la generación y la validación estructural.

## Output

Crear:

`docs/osa-docs/[slug]/output/[document-name].docx`

El DOCX debe ser editable.

## Implementation Requirements

- Mantener exactamente la cantidad de páginas definida en `document-spec.md`.
- Respetar tamaño, orientación, márgenes, jerarquía y composición especificados.
- Utilizar exclusivamente roles, tokens y assets aprobados por OSA.
- Insertar imágenes desde sus archivos reales; no reconstruir el sello.
- Preservar proporciones de todos los assets.
- Aplicar la familia tipográfica declarada en `typography` de `osa-config.yml` (Inter).
- Si una fuente no está disponible, detenerse antes de sustituirla silenciosamente.
- El documento debe seguir siendo editable en Word.
- Todo placeholder conservado debe seguir visible y editable en Word; no rasterizarlo ni eliminarlo durante la maquetación.

## Structural Validation Gate (default)

La generación NO termina al guardar el `.docx`: antes de reportarlo como
completo, validarlo estructuralmente.

El build default:

- valida que el `.docx` generado sea un archivo válido y abrible;
- valida que la cantidad de páginas/secciones sea la definida en
  `document-spec.md`, en la medida en que sea verificable a nivel de
  estructura del documento (por ejemplo, saltos de página);
- valida que todo placeholder conservado siga presente como texto editable;
- valida que los assets referenciados existan y hayan sido insertados.

Esta validación es estructural, no visual. El build default NO renderiza el
DOCX a imágenes ni PDF, no abre Word (COM) ni LibreOffice/soffice para
inspeccionarlo, y no entra en ciclos de render → inspección → corrección.

Si la validación estructural falla, informarlo y no reportar el DOCX como
completo; el build default no reintenta automáticamente para corregirlo.

Una revisión visual iterativa (render a imagen/PDF, inspección página por
página, corrección y nuevo render) es un paso opcional y explícito que el
usuario puede solicitar aparte; no es parte del build default.

## Completion Report

Al finalizar informar:

- ruta del DOCX;
- cantidad de páginas;
- assets utilizados;
- validaciones realizadas;
- cualquier diferencia inevitable respecto a `document-spec.md`;
- elementos de `14_Documentos_A4.md` omitidos por `[OUTPUT LIMITATION: ...]`;
- placeholders conservados y defaults seguros aplicados.

No generar PDF como entregable: el entregable es siempre el DOCX.
