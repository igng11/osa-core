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

Qué resuelve el engine DOCX (contrato A4 v2) y qué no:

- **Tipografía:** Inter embebida en el DOCX (Light, Regular y Medium, cada
  peso como su propia familia: `Inter Light` / `Inter` / `Inter Medium`, los
  nombres reales de la tabla `name` de cada TTF). Word la usa aunque Inter no
  esté instalada. Escala, interlineado y tracking por estilo salen de
  `tokens.json#type` (grupo "Documento A4") más `typography.style_overrides`
  de `osa-config.yml`. Nunca negrita: el peso es la familia.
- **Lo resuelve el engine:** titular en dos tonos, header de páginas internas
  (pill de sección + sello Ø40 al margen derecho), pie "n de N", sello Ø48 de
  portada, cristal posicionado, "Preparado para" anclado al margen inferior,
  línea del eje, tarjetas P4 en fila, proceso P8, cifras P6, contactos con
  chips, texto corrido en 8 columnas y marca de `[dato]`.
- **Aproximaciones sobrias (informar en el reporte):** la marca de `[dato]`
  es un sombreado de texto sin radio 4; las cifras van sin cifras tabulares;
  las alturas de tarjeta se calculan midiendo el texto con las mismas TTF,
  así que un texto editado después en Word puede desbordar su caja.
- **Se omite** y se informa como `[OUTPUT LIMITATION: ...]`: gráficos G,
  diagramas D, tablas con la grilla 3/5/4, índice con números en bloques,
  divisor, botón CTA y cualquier composición que no esté en el contrato.
  No inventar features del engine.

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

### Contrato de `document-plan.yml` (A4 v2)

```yaml
document:
  size: A4                 # opcional; solo formats.document.allowed_sizes
  orientation: portrait    # opcional; solo formats.document.allowed_orientations
  # margins_mm: {top, right, bottom, left}  # opcional; default formats.document.default_margins_mm
pages:
  - kind: cover            # cover | content | closing | free (default free = contrato anterior)
    section: "Diagnóstico" # label de la pill del header (content y closing)
    background:            # opcional; default formats.document.rules.default_background
      type: color
      value: page          # único valor admitido (allowed_backgrounds)
    crystal:               # opcional; solo portada y cierre (18_Cristales.md)
      asset: cristales.diagonal_claro   # category.key de osa-config.yml#assets.cristales
      bleed: left          # left | right | none (default: left en portada, right en cierre)
      flip: false          # espejado horizontal (regla 6)
      # width_px / x_px / y_px: opcionales; nunca más grande que el archivo (regla 11)
    eje_line: true         # default en portada y cierre
    blocks:
      - type: title        # titular en dos tonos; cada tono en su párrafo, sin hueco
        style: display     # display | h1 | h2 | h3 (default: display en portada/cierre, h1 en contenido)
        text: "Primer tono"            # rol title
        second_tone: "segundo tono"    # rol title_second_tone (opcional)
      - type: heading      # subtítulo de un tono
        style: h3          # display | h1 | h2 | h3 (default h3; h2 en páginas free)
        text: "..."
        color: title
      - type: body         # texto corrido; admite [dato] y **énfasis en Medium**
        text: "..."
        style: cuerpo      # cuerpo | lead (18, párrafo del cierre) | dato
        color: body        # o secondary
        width: text        # text (8 columnas, default) | full | 1-12 columnas
      - type: cards        # P4: fila de 2-4 columnas, mismo alto, radio de bloque
        variant: parallel  # parallel (superficie; máx. una highlight en navy) | sequence
        columns: 2         # default min(4, ítems); más ítems = más filas
        numbered: false    # número en label arriba a la izquierda (o item.number)
        items:
          - {title: "...", body: "...", highlight: false}
      - type: process      # P8: 2-4 etapas, pills de 24 sobre línea de 2 px con degradé
        # columns: 2        # 2×2 cuando un título no entra entero en su columna (el build lo rechaza)
        deliverable_label: "Entregable"
        current: null      # índice de la etapa actual (pill rellena)
        items:
          - {title: "...", body: "...", deliverable: "...", stage: "label de la pill (default title)"}
      - type: figures      # P6: 1-4 cifras Light + descriptor en cuerpo
        items:
          - {value: "[dato]", label: "...", highlight: false}   # highlight: bloque navy, cifra celeste
      - type: contacts     # cierre: hasta 2 contactos en fila con chips; web una sola vez
        items:
          - {name: "[dato]", role: "[dato]", email: "[dato]", phone: "[dato]"}
        web: "osarevops.com"
      - type: prepared_for # portada: anclado al margen inferior
        text: "Preparado para ..."     # 18
        date: "..."                    # 14, secundario
      # Bloques del contrato anterior (siguen funcionando):
      - type: logo         # solo en páginas free; en páginas con kind se ignora
      - type: card         # tarjeta suelta VML (width_pt, height_pt, radius_percent...)
```

Reglas del contrato:

- `kind` decide el mobiliario de la página, que pone el engine (no el plan):
  - `cover`: sello Ø48 en (56, 56), título a 32 del sello, cristal, línea del
    eje, sin header ni número.
  - `content`: header (pill `section` + sello Ø40 tocando el margen derecho),
    titular desde y=120 y pie "n de N".
  - `closing`: header sin número, cristal y línea del eje.
  - `free`: contrato anterior, sin mobiliario (compatibilidad).
- El sello va una vez por página y lo pone el engine; no declarar `logo` en
  páginas con `kind`.
- `color` acepta un rol de `identity.color_roles` (`title`,
  `title_second_tone`, `body`, `secondary`, `page`, `base`, `card`, `line`,
  `block`, `on_block`, `data`, `pending`) o un nombre de token de
  `tokens.json`. Nunca HEX: el engine los rechaza. Los colores de tarjetas,
  proceso y cifras salen de la variante (lista paralela, secuencia,
  destacada), no del plan.
- Tamaños, interlineados, tracking, padding, radios y diámetros no van en el
  plan: los resuelve el engine desde `tokens.json`. `size`/`line_height` (pt)
  quedan solo por compatibilidad con planes `free`.
- Todo `[dato]` en cualquier texto se marca solo con fondo `pending`.
- Navy: como máximo un bloque `block` por página (una `highlight` o la última
  etapa de una secuencia o proceso). La secuencia/proceso va una sola vez por
  documento.
- Bloques admitidos: los de arriba. Cualquier otro tipo es un error.

Construir el DOCX importando `OsaPlanBuilder` desde el engine oficial y pasándole la raíz del proyecto, la ruta del plan y `design-system/osa-config.yml`.

## Official Engine Resolution

Resolver primero el runtime oficial desde la raíz del proyecto:

- engine: `.osa/engines/docx/`;
- Python obligatorio: `.osa/engines/docx/.venv/Scripts/python.exe`;
- módulos reutilizables: `engine.py`, `components.py`, `plan_builder.py` y `builder.py`.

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
