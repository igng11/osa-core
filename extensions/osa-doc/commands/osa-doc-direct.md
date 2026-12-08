---
description: "Modo directo: generar y construir un DOCX OSA Doc en un solo pedido."
---

# OSA Doc Direct

## User Input

$ARGUMENTS

## Purpose

Este comando es una orquestación de uso simple para terceros. Encadena
automáticamente los dos comandos avanzados existentes, `speckit-osa-doc-generate`
y `speckit-osa-doc-build`, sin duplicar ni reinterpretar sus reglas.

No reimplementa `generate` ni `build`: cada paso debe ejecutarse siguiendo
exactamente lo definido en su propio comando.

## Step 1 — Generate (reutilizado, sin modificaciones)

Ejecutar `speckit-osa-doc-generate` con este mismo `$ARGUMENTS` (el pedido en
lenguaje natural y cualquier archivo referenciado por el usuario), aplicando
exactamente las reglas, el `Required Context`, el `Output` y el `Final Step`
definidos en ese comando (`commands/osa-doc.md`). No omitir ni relajar
ninguna de esas reglas.

Al terminar este paso quedará creado `docs/osa-docs/[slug]/document-spec.md`.
Tomar `[slug]` de la ruta real que ese paso reportó; no pedírselo al usuario
ni adivinarlo.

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
`speckit-osa-doc-build` usando como argumento el `[slug]` obtenido en el
Step 1, aplicando exactamente las reglas definidas en ese comando
(`commands/osa-doc-build.md`): resolución del engine oficial, manejo de
placeholders, validación estructural y `Completion Report`. No omitir ni relajar
ninguna de esas reglas, y no agregar ninguna verificación visual adicional a
las que ese comando ya define.

## Output

`document-spec.md` y `document-plan.yml` se siguen generando como artefactos
internos normales bajo `docs/osa-docs/[slug]/`; el modo directo no elimina
esas capas, solo evita que el usuario deba invocarlas por separado.

El entregable final es el DOCX creado por el Step 3 en
`docs/osa-docs/[slug]/output/[document-name].docx`.

## Final Step

Si el Step 2 bloqueó el flujo, reportar únicamente el bloqueo (marcador,
motivo, y que no se generó DOCX).

Si el flujo se completó, reportar:

- ruta del `document-spec.md` generado;
- ruta del `document-plan.yml` generado;
- ruta del DOCX final;
- el `Completion Report` producido por el Step 3.
