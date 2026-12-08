# OSA Email Specification: [EMAIL NAME]

**Status**: Draft

**Input**: [USER REQUEST]

## Objective

**Purpose**: [purpose]

**Audience**: [audience]

**Expected outcome**: [outcome]

## Variante

**Variante elegida**: [Newsletter | Invitación o anuncio | Seguimiento comercial | estructura base — ver `design-system/osa-revops/15_Mailing.md`, sección "Variantes"]

**Por qué**: [one-line reason]

## Main Message

- [the one core message this email must communicate, in one or two sentences]

## Semantic Sections

Orden de la estructura de `15_Mailing.md`. Solo contenido y módulo: sin
HTML ni valores visuales.

### Preheader

**Content**: [una frase que no repita el titular, o `[NEEDS CONTENT: preheader]`]

### Header

**Pill de edición**: [texto, o "sin pill" si el mail usa pills sobre conector]

### Hero

**Titular, línea 1 (primer tono)**: [text]

**Titular, línea 2 (segundo tono)**: [text]

**Bajada**: [text]

**Cristal**: [sí / no — según `15_Mailing.md` y `18_Cristales.md`]

### Block N — [name]

**Módulo**: [módulo del paquete admitido en mail, ver `15_Mailing.md` y `08_Modulos.md` / `07_Datos.md`]

**Purpose**: [purpose]

**Content**:
- [item: título + cuerpo, dato etiqueta→valor, cifra, etc.]

**Chips**: [ícono por ítem (clave de `osa-config.yml#assets.icons`) y fondo claro/navy, o "sin chips"]

---

[Repetir según haga falta. Como máximo un bloque plano navy por mail.]

### Cierre

**Frase de cierre**: [text, o "no aplica"]

**Párrafo de CTA**: [text, incluida la frase de refuerzo si existe]

### Pie

**Datos institucionales**: desde `components/Newsletter/preview.html` (no se redactan acá)

**Baja**: `{{unsubscribe_link}}`

## CTA

**CTA efectivo**: [label] → [url] — **Origen**: [explícito del brief | `osa-config.yml#email.defaults.cta` | ninguno (sin botón)]

**Frase de refuerzo** (si hay una razón concreta): [text, o "ninguna"]

**Acción secundaria** (solo con label + URL explícitos del brief): [label → url, o "ninguna"]

## Imágenes del sistema

- Sello: sí
- Chips: [lista `chip-{blanco|celeste}-{icono}`]
- Cristal: [hero / cierre / ninguno]

### Required but missing

- `[NEEDS ASSET: ...]`

## Pending Content

- [NEEDS CONTENT: ...]

## Placeholders

List every placeholder marker used in this spec, so build can verify none
were silently resolved:

- [NEEDS CONTENT: ...]
- [NEEDS ASSET: ...]
- [NEEDS DESIGN DECISION: ...]
- [DESIGN CONFLICT: ...]

## Restrictions

- [any explicit constraint from the brief: tone, length, forbidden claims, legal/compliance notes, etc.]

## Acceptance Criteria

- [ ] Every visual value is traceable to the OSA RevOps package (`design-system/osa-revops/`, via `osa-config.yml`).
- [ ] Only system images are used (sello, chips, cristal), with names listed in `17_Publicacion_email.md`.
- [ ] No missing data was silently invented; no concrete data is duplicated.
- [ ] At most one button (one primary CTA), one sello, web only once.
- [ ] Structure follows `15_Mailing.md` and the chosen variant (or its absence) is explicit.
- [ ] Output is two HTML files (preview and envío); no `email-plan.yml` was created.
