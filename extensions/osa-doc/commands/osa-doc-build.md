---
description: "Construir un DOCX final a partir de una especificación OSA Doc."
---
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

Lo que el engine DOCX no puede reproducir 1:1 se **omite** (no se aproxima) y
se informa como `[OUTPUT LIMITATION: ...]` en el reporte final. Entre otros:
cristales, línea del eje con degradé, header fijo (pill de sección y sello
alineado al margen derecho), numeración "n de N", grilla de columnas,
gráficos G y diagramas D, chips de ícono, pesos Light y Medium (el engine usa
una sola familia por rol, sin selección de peso). No inventar features del engine.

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

### Contrato de `document-plan.yml`

```yaml
document:
  size: A4                 # opcional; solo formats.document.allowed_sizes
  orientation: portrait    # opcional; solo formats.document.allowed_orientations
  # margins_mm: {top, right, bottom, left}  # opcional; default formats.document.default_margins_mm
pages:
  - background:            # opcional; default formats.document.rules.default_background
      type: color
      value: page          # único valor admitido (allowed_backgrounds)
    blocks:
      - type: logo
        asset: logo.sello_navy_png   # default; siempre category.key de osa-config.yml
        width_mm: 12.7               # default (sello de portada A4)
      - type: heading
        text: "..."
        color: title                 # default; segundo tono: title_second_tone
        size: 28                     # pt; default del engine
        line_height: 1.05            # default del engine
      - type: body
        text: "..."
        color: body                  # default; texto secundario: secondary
        size: 11                     # pt; default del engine
        line_height: 1.65            # default del engine
      - type: card
        title: "..."
        body: "..."
        fill: card                   # default
        title_color: title           # default
        body_color: body             # default
        width_pt: 420                # default
        height_pt: 120               # alto mínimo; crece con el contenido
        radius_percent: 12           # default; >= 50 produce una pill
```

Reglas del contrato:

- `color`, `fill`, `title_color` y `body_color` aceptan un rol de
  `identity.color_roles` (`title`, `title_second_tone`, `body`, `secondary`,
  `page`, `base`, `card`, `line`, `block`, `on_block`) o un nombre de token de
  `tokens.json` (`navy`, `texto-secundario`, `eje-2`, `celeste`, `superficie`,
  `blanco`, `base`, `linea`...). Nunca HEX ni nombres fuera de esas listas: el
  engine los rechaza.
- El borde de las tarjetas es siempre el rol `line`; no se configura.
- Fondo de página: solo `{type: color, value: page}`. No existen fondos con imagen.
- Bloques admitidos: `heading`, `body`, `logo`, `card`. Cualquier otro tipo es un error.
- Titular en dos tonos (`14_Documentos_A4.md`): dos `heading` consecutivos,
  el primero con `title` y el segundo con `title_second_tone`, cada tono en su línea.
- Tarjetas: aplicar las reglas de tarjetas de `14_Documentos_A4.md` (listas
  paralelas, secuencias, como máximo un bloque `block` por página con texto
  `on_block`) usando roles o tokens, nunca valores.
- Sello: una vez por página, como primer bloque, con el asset y el tamaño que
  indique `14_Documentos_A4.md` (convertido a mm). El engine lo inserta en el
  flujo, alineado a la izquierda.
- Tamaños de la escala de `14_Documentos_A4.md` en `size` (pt = px × 0,75).
  Los defaults del engine se usan solo si la spec no define el estilo.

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
- `[NEEDS CONTENT: ...]` nunca bloquea el build. Conservar cada marcador visible, literal y editable en el DOCX; no completar ni reemplazar su contenido con datos inventados.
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
