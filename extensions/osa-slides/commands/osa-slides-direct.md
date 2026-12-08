---
description: "Modo directo: generar y construir un PPTX OSA Slides en un solo pedido."
---

# OSA Slides Direct

## User Input

$ARGUMENTS

## Purpose

Este comando es una orquestación de uso simple para terceros. Encadena
automáticamente los dos comandos avanzados existentes, `speckit-osa-slides-generate`
y `speckit-osa-slides-build`, sin duplicar ni reinterpretar sus reglas.

No reimplementa `generate` ni `build`: cada paso debe ejecutarse siguiendo
exactamente lo definido en su propio comando — incluida la lectura del
paquete OSA RevOps en cada corrida, la especificación semántica de
`generate` y el pipeline de `build` (HTML 1920×1080 → Visual Quality Gate →
`engines/html-dom` → PPTX → validación estructural). El usuario de `direct`
no necesita conocer HTML, CSS, `html-dom` ni los docs del paquete — todo
eso lo resuelven `generate` y `build` internamente.

## Flujo sin preguntas intermedias

`direct` significa: brief → generate → build → PPTX final, en un solo
pedido. Si el brief es suficientemente completo:

- generar y construir sin preguntar "¿querés que genere y construya?" ni
  ningún otro paso de confirmación intermedio;
- no pedir al usuario decisiones que `build` puede resolver por sí mismo
  (composición HTML/CSS, geometría, elección de primitivos o módulos del
  paquete);
- detenerse únicamente ante bloqueos reales ya definidos por `generate` o
  `build` (un `[DESIGN CONFLICT: ...]` sin resolver, o un error real de
  build reportado como build bloqueado según sus propias reglas).

## Step 1 — Generate (reutilizado, sin modificaciones)

Ejecutar `speckit-osa-slides-generate` con este mismo `$ARGUMENTS` (el pedido en
lenguaje natural y cualquier archivo referenciado por el usuario), aplicando
exactamente las reglas, el `Required Context`, el `Output` y el `Final Step`
definidos en ese comando (`commands/osa-slides.md`). No omitir ni relajar
ninguna de esas reglas.

Al terminar este paso quedará creado `docs/osa-slides/[slug]/presentation-spec.md`.
Tomar `[slug]` de la ruta real que ese paso reportó; no pedírselo al usuario
ni adivinarlo.

Este paso genera una `presentation-spec.md` nueva a partir del `$ARGUMENTS`
actual, incluso si ya existe una especificación previa para un slug igual o
similar. El modo directo nunca reutiliza silenciosamente una spec vieja: cada
invocación reinterpreta el pedido desde cero.

## Step 2 — Bloqueo estructural

Si el Step 1 marcó un `[DESIGN CONFLICT: ...]` sin resolver, o reportó
cualquier otro bloqueo estructural real, detenerse aquí y reportar el motivo
exacto al usuario. No continuar automáticamente al Step 3 y no intentar
saltear el bloqueo.

`[NEEDS CONTENT: ...]`, `[NEEDS ASSET: ...]` y `[NEEDS DESIGN DECISION: ...]`
no son bloqueos: continuar al Step 3 con esos marcadores presentes en la
especificación.

## Step 3 — Build (reutilizado, sin modificaciones)

Sin pedir confirmación ni un segundo comando al usuario, ejecutar
`speckit-osa-slides-build` usando como argumento el `[slug]` obtenido en el
Step 1, aplicando exactamente las reglas definidas en ese comando
(`commands/osa-slides-build.md`): resolución del engine oficial
`html-dom`, autoría HTML/manejo de placeholders, el HTML auditable
intermedio, el `Visual Quality Gate` y el `Structural Validation Gate`. No
omitir ni relajar ninguna de esas reglas,
y no agregar ninguna verificación visual adicional a las que ese comando ya define.

Este paso reconstruye siempre el HTML auditable a partir de la
`presentation-spec.md` recién generada en el Step 1 — nunca reutiliza
silenciosamente un artefacto previo del mismo slug, siguiendo la misma
regla ya definida en `osa-slides-build.md`.

Si `build` reporta un error real del engine `html-dom` (bloqueado según sus
propias reglas), `direct` no reintenta por otra vía: reporta el bloqueo
exacto que `build` produjo, igual que ante un `[DESIGN CONFLICT: ...]` sin
resolver.

## Output

`presentation-spec.md` se sigue generando como artefacto interno normal bajo
`docs/osa-slides/[slug]/`; el modo directo no elimina esa capa, solo evita
que el usuario deba invocarla por separado.

El Step 3 agrega el HTML fuente auditable en
`docs/osa-slides/[slug]/html/[presentation-name].html` y el entregable
final, el PPTX en `docs/osa-slides/[slug]/output/[presentation-name].pptx`
(para edición interna; el PDF para clientes se exporta desde PowerPoint,
ver `osa-slides-build.md`).

## Final Step

Si el Step 2 bloqueó el flujo, reportar únicamente el bloqueo (marcador,
motivo, y que no se generó PPTX).

Si el flujo se completó, reportar:

- ruta del `presentation-spec.md` generado;
- ruta del HTML fuente auditable;
- ruta del PPTX final;
- el `Completion Report` producido por el Step 3.
