---
description: "Modo directo zero-question para generar y componer un email OSA."
---

# OSA Email Direct

## User Input

$ARGUMENTS

## Contract

Ejecutar siempre `speckit-osa-email-generate` y luego
`speckit-osa-email-build` en la misma invocación, sin menú, confirmación ni
pregunta intermedia.

Solo detenerse por un `[DESIGN CONFLICT: ...]` estructural sin resolver. CTA,
imágenes, variante y defaults seguros nunca requieren confirmación.

## Attachment-first

Antes de `generate`, inspeccionar los adjuntos expuestos por la integración.
Si hay bytes o ruta utilizables, leerlos como fuente de contenido (copy,
datos). No pedir al usuario guardar el archivo ni proporcionar una ruta.

Un adjunto nunca se inserta como imagen del mail: `15_Mailing.md` prohíbe
fotos y banners, y las únicas imágenes son sello, chips y cristal del
paquete `design-system/osa-revops/`. Si el brief pide insertar una imagen
propia, registrar el conflicto como pendiente no bloqueante y continuar.

El contenido pegado es fuente de contenido, no de identidad visual. Nunca
reutilizar branding de emails anteriores.

## Step 1 — Generate

Ejecutar `speckit-osa-email-generate` con el brief y adjuntos actuales. Crear
un `email-spec.md` nuevo; nunca reutilizar silenciosamente una spec anterior.
La spec asigna el contenido a la estructura de `15_Mailing.md`, sin HTML ni
propiedades visuales, y deja el CTA efectivo resuelto.

## Step 2 — Build

Ejecutar inmediatamente `speckit-osa-email-build` con la ruta exacta de la
spec recién creada. Build compone el HTML según `15_Mailing.md` y la pieza
de referencia `components/Newsletter`, y produce las dos salidas.

Una URL CTA explícita debe viajar intacta de brief → spec → botón → `href`.
Si no hay CTA efectivo, el mail no lleva botón, sin preguntar.

## Output

- `docs/osa-email/[slug]/email-spec.md`;
- `docs/osa-email/[slug]/output/[slug]-preview.html` (imágenes embebidas);
- `docs/osa-email/[slug]/output/[slug]-envio.html` (URLs absolutas a
  `osa-config.yml#email.asset_base_url`).

Reportar variante, partes del mailing, imágenes usadas y PNG a publicar,
CTA preservado, validaciones y pendientes. No generar `email-plan.yml` ni
engine.
