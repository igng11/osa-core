# OSA Presentation Specification: [PRESENTATION NAME]

**Status**: Draft

**Input**: [USER REQUEST]

## Objective

**Purpose**: [purpose]

**Audience**: [audience]

**Expected outcome**: [outcome]

## Output Format

- **Type**: deck
- **Final format**: PPTX (internal editing; client delivery is PDF exported from PowerPoint — see `osa-revops/10_Estructura_presentacion.md`, "Formatos de entrega")
- **Slides**: [estimated count]
- **Canvas**: `formats.deck` (1920x1080, 16:9, landscape)

## Presentation Structure

### Slide 1 — [Title]

**Role**: [portada | agenda | divisor | contenido | proceso | cierre — a semantic purpose label from `10_Estructura_presentacion.md`, not a layout]

**Headline / main idea**: [the one-sentence core message of this slide]

**Content**: [the real text/data/narrative — not a structural placeholder]

**Hierarchy**: [what matters most, what is secondary/supporting]

**Structured data** (when applicable): [numbers, comparisons, series, steps]

**Emphasis / visual relationship**: [the content relationship that matters —
e.g. comparison between two alternatives, N equivalent ideas, a dominant KPI
with secondary context, sequential process, a primary datum with supporting
evidence, before/after contrast, a featured statement, a conceptual closing.
Optionally name the package reference that fits (primitive P*, module M*,
chart G*, diagram D*, reference composition R*) — never mandatory.]

**Semantic notes for build**: [any intent that helps composition without
prescribing the composition itself]

**Assets**:
- [`category.key` from `osa-config.yml#assets`]

---

[Repeat as necessary]

## OSA Compliance

### Applicable Package Docs and Rules

- [doc / rule name — no values]

### Applicable Tokens

- [token name from `osa-revops/tokens.json`]

### Applicable Package References

- [primitive / module / chart / diagram / reference composition]

### Voice

- [voice rule from the package]

## Approved Assets

- `[category.key]` — [usage]

## Pending Content

- [NEEDS CONTENT: ...]

## Pending Decisions

- [NEEDS ASSET: ...]
- [NEEDS DESIGN DECISION: ...]
- [DESIGN CONFLICT: ...]

## Acceptance Criteria

- [ ] Every visual value is traceable to the OSA RevOps package (tokens and docs).
- [ ] Only approved assets (`osa-config.yml#assets`) are used.
- [ ] No missing brand decisions were silently invented.
- [ ] Content hierarchy is explicit for every slide.
- [ ] Final output requirements are unambiguous.
- [ ] Deck structure, logo, crystals and reserved elements follow docs 02, 10, 13 and 18.
- [ ] No file paths, internal URLs, data-URIs, or renderer-specific (HTML/CSS/Chromium) details appear anywhere in this spec.
