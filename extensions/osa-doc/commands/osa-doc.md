---
description: "Crear una especificación de documento gobernada por OSA Core."
---

# OSA Doc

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

## Required Context

Antes de definir el documento, leer obligatoriamente y en cada corrida (el
paquete de identidad está en construcción: nunca asumir valores de una corrida
anterior):

- `design-system/osa-revops/01_Sistema.md` — fuente de verdad de la identidad OSA RevOps;
- `design-system/osa-revops/14_Documentos_A4.md` — norma de documentos A4
  (ruta declarada en `formats.document.guide` de `osa-config.yml`);
- `design-system/osa-config.yml` — conexión con la identidad: roles de color
  (`identity.color_roles`), tokens (`identity.tokens`), tipografía, formato
  `formats.document` y assets `category.key`;
- los docs del paquete que la pieza necesite según lo que remita `14_Documentos_A4.md`
  (por ejemplo `03_Color.md`, `04_Tipografia.md`, `06_Primitivos.md`, `07_Datos.md`,
  `08_Modulos.md`, `09_Iconos_y_diagramas.md`, `18_Cristales.md`);
- las muestras de referencia `design-system/osa-revops/components/PortadaA4`,
  `ContenidoA4` y `OnePagerA4`, solo como referencia de composición.

Estas fuentes son autoritativas para marca, composición, tokens y assets.
`osa-config.yml` no define la marca: solo dice dónde está. Los valores viven
en `design-system/osa-revops/tokens.json` y las reglas en los docs del paquete.

## Rules

- No inventar colores, tipografías, logos, íconos, ilustraciones, fondos ni otros assets.
- No copiar valores literales de marca (HEX, tamaños, pesos, radios) en la spec:
  referenciarlos por rol (`title`, `card`...), por nombre de token
  (`navy`, `superficie`...) o por la regla del doc del paquete que los define.
- No aproximar valores definidos por OSA.
- Si falta un asset necesario, marcar `[NEEDS ASSET: ...]`.
- Si falta una decisión visual necesaria que el paquete no resuelve, marcar `[NEEDS DESIGN DECISION: ...]`.
- Si el pedido contradice OSA, marcar `[DESIGN CONFLICT: ...]`.
- Usar únicamente assets declarados en `assets` de `osa-config.yml`, referenciados como `category.key`
  (por ejemplo `logo.sello_navy_png`).
- No implementar todavía el documento final.
- No generar DOCX/PDF en esta fase.
- El objetivo es producir una especificación suficientemente precisa para que otra IA o herramienta pueda generar el documento final sin reinterpretar la marca.

## Document Format Rules

- This command generates DOCUMENT specifications, not slide or presentation specifications.
- Usar `formats.document.default_size` y `formats.document.default_orientation` de `osa-config.yml`
  (A4 vertical). `allowed_sizes` y `allowed_orientations` son los únicos valores admitidos.
- NEVER inherit `formats.deck` dimensions for a document.
- A request for "3 páginas" means three normal document pages, not three slides.
- Márgenes: `formats.document.default_margins_mm`.
- Fondo de página: solo los declarados en `formats.document.rules.allowed_backgrounds`
  (hoy, únicamente el rol `page`). No hay fondos con imagen.

## Norma de contenido: 14_Documentos_A4.md

`14_Documentos_A4.md` es la norma de contenido, jerarquía y color del documento:
tipos de página (portada, índice, contenido, divisor, cierre), formatos (guía,
informe, one-pager, propuesta, caso de éxito), escala tipográfica, uso de
tarjetas, titulares en dos tonos, límite de bloques planos por página, header
y pie. Aplicarla tal como está escrita y citar la regla en la spec en lugar de
repetir sus valores.

El documento A4 se entrega **siempre en DOCX** editable, generado con el
engine oficial (ver `osa-doc-build.md`); nunca PDF ni HTML como entregable. El
engine resuelve portada (sello, cristal, "Preparado para" al pie, línea del
eje), header y "n de N" de las páginas internas (contenido, índice, divisor y
cierre), titular en dos tonos, tarjetas P4 (regla del 60%), proceso P8 (modos
secuencia y etapa actual), cifras P6, índice, divisor, tabla, pasos, botón CTA,
contactos con chips (por defecto, `osa-config.yml#contact`), gráficos G1–G5 y
G7 (G6 es la tabla; G8, la leyenda que ponen G1 y G4), diagramas D1–D6, texto
en 8 columnas y la marca de `[dato]` (contrato en `osa-doc-build.md`). Lo que
el DOCX no puede reproducir con calidad (ver la lista de limitaciones del
contrato) se **omite** y se registra como `[OUTPUT LIMITATION: ...]`; nunca se
aproxima con una versión degradada. La spec debe dejar claro qué elementos de
la norma se omiten por esa razón.

**Formato Propuesta** (provisorio en el paquete): portada → contenido
(diagnóstico, propuesta con P8 y próximos pasos, inversión) → cierre. Índice
solo si pasa de 6 páginas; divisor solo desde 12. Una cifra sin confirmar no
lleva bloque P6 (ni M6): el dato va en el texto como `[dato]`.

## Fidelity Rules

- NEVER introduce colors outside `identity.color_roles` and the tokens of `tokens.json`.
- Titulares siempre en Regular, nunca bold (ver `04_Tipografia.md`).
- Assets aprobados sin filtros, tintes, overlays, recoloreo ni cambios de opacidad.
- Logos (sello) fully visible, preserving their original bounding box and proportions (ver `02_Logo.md`).
- Defined border radii are mandatory, not optional styling suggestions.
- Typography fidelity includes family, weight, size, tracking AND line-height.
- If the output technology cannot reproduce a mandatory OSA property faithfully, mark `[OUTPUT LIMITATION: ...]` instead of silently degrading it.

## Output

Crear un archivo Markdown bajo:

`docs/osa-docs/[slug]/document-spec.md`

La especificación debe incluir:

### 1. Objetivo
- propósito del documento
- audiencia
- resultado esperado

### 2. Formato
- tipo de documento (formato de `14_Documentos_A4.md`: guía, informe, one-pager, caso de éxito u otro)
- cantidad estimada de páginas
- tamaño/orientación si aplica
- output final esperado (DOCX editable)

### 3. Estructura
Definir página por página o sección por sección:
- tipo de página según `14_Documentos_A4.md`
- función
- contenido
- jerarquía (estilo de la escala de `14_Documentos_A4.md` por elemento)
- elementos visuales (por rol/token y `category.key`, sin valores literales)

### 4. Aplicación OSA
Listar únicamente:
- reglas OSA aplicables (doc del paquete y sección)
- roles de color y tokens aplicables (por nombre)
- componentes aplicables
- reglas de voz aplicables

### 5. Assets
Listar por `category.key` (y ruta resuelta desde `osa-config.yml`) únicamente los assets necesarios.

### 6. Contenido pendiente
Marcar cualquier copy o dato todavía no proporcionado. Nunca inventar cifras
ni datos (ver la regla de dato pendiente en `14_Documentos_A4.md`).

### 7. Decisiones pendientes
Usar exclusivamente:
- `[NEEDS ASSET: ...]`
- `[NEEDS DESIGN DECISION: ...]`
- `[DESIGN CONFLICT: ...]`
- `[NEEDS CONTENT: ...]`
- `[OUTPUT LIMITATION: ...]`

### 8. Criterios de aceptación
Definir condiciones verificables para considerar correcto el documento.

## Final Step

Al terminar:
- indicar la ruta creada;
- resumir assets seleccionados;
- enumerar bloqueos pendientes y elementos omitidos por `[OUTPUT LIMITATION: ...]`;
- NO continuar automáticamente con generación o implementación.
