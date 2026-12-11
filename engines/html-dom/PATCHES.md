# OSA patches to `dom-to-pptx`

This engine vendors a patched fork of `dom-to-pptx` (see
`vendor/dom-to-pptx-osa/UPSTREAM.md` for the exact commit). This file is
the plain-language index of every patch applied; the actual diffs live as
`.patch` files under `vendor/dom-to-pptx-osa/patches/`, applied in order.

## 0001 — textbox safety margin

**File**: `patches/0001-textbox-safety-margin.patch` (touches
`src/index.js` only).

**Problem it fixes**: `dom-to-pptx` sizes every PowerPoint text box to the
*exact* pixel box Chromium measured for that text (`getBoundingClientRect()`
on a text range, or the element's own box for a text-bearing container),
with zero inset in several cases. Chromium's own font shaping is not
byte-identical to PowerPoint's text engine, even for the same embedded font
file — so a line that fit perfectly in the browser can wrap, break into
fragments, or clip once the same `.pptx` is opened in PowerPoint. This was
found and reproduced in the isolated benchmark (`osa-slides-benchmark`,
round 1): a KPI number split across lines, a heading overlapping its
subtitle, and a small pill badge wrapping to two lines.

**What the patch does**: adds a small proportional safety margin (8% of
the measured width/height, minimum 6px) to the box actually handed to
PptxGenJS for text items — and only for text items. Background/border/
image geometry for the same DOM element is left completely untouched
(verified in round 2: the two plain cards in the benchmark slide are
byte-identical in the generated XML before and after the patch). Boxes
whose position was derived from a center point are re-centered on the
grown dimensions, so the visual center doesn't drift right/down.

**Validated result** (benchmark round 2): 2 of the 3 reproduced wrapping
bugs disappeared completely; the third (an 11-character bold label inside
a ~0.5in rotated pill — the tightest case in the benchmark) improved
substantially but did not fully disappear. One minor new side effect was
observed (a small icon+label pair lost a few px of gap in one spot). No
regression in any non-text shape geometry.

**Why patch the vendored copy instead of working around it in OSA's own
HTML**: the safety margin has to be applied *after* Chromium measures the
box and *before* PptxGenJS receives it — there is no HTML/CSS-level lever
that reproduces this (padding would change the measured box itself, not
add a hidden PowerPoint-only margin). This is squarely inside the
converter's own measurement step.

**Constants, if this ever needs re-tuning**: `TEXT_SAFETY_RATIO = 0.08`,
`TEXT_SAFETY_MIN_PX` / `TEXT_SAFETY_MIN_IN` (≈6px equivalent), both defined
twice in `src/index.js` (once for the plain-text-node path, once for the
element-level text-container path) — keep them in sync if tuning either.

## 0002 — mirrored images export as flipH/flipV

**File**: `patches/0002-mirror-flip-images.patch` (touches `src/utils.js`
and `src/index.js`).

**Problem it fixes**: `getRotation()` read only the first column of the
computed CSS transform matrix (`atan2(b, a)`), so a reflection such as
`transform: scaleX(-1)` (matrix `-1, 0, 0, 1`) came out as a 180-degree
rotation: the image landed in the PPTX as `rot="10800000"`, upside down
instead of mirrored. Mirroring a crystal is a valid authoring move in the
OSA package (rule 6 of `18_Cristales.md`).

**What the patch does**:
- New `getTransformParts()` in `src/utils.js` decomposes the 2D part of
  the matrix (`matrix(...)` or `matrix3d(...)`): a negative determinant
  is a reflection. A pure `scaleY(-1)` becomes `flipV`; any other
  reflection becomes `flipH` plus the remaining rotation
  (`atan2(-b, -a)`, since PowerPoint applies the flip before `rot`).
  `getRotation()` now returns that rotation, so a mirrored element is no
  longer reported as rotated 180 degrees anywhere (text included).
- `getTransformFlip()` returns only the flags that are set; `src/index.js`
  spreads it into the PptxGenJS options of `<img>`, inline `<svg>` and
  `<canvas>` picture items, which PptxGenJS already writes as
  `flipH="1"` / `flipV="1"` on the picture's `<a:xfrm>`.
- `svgToSvg()` drops an inline `transform` from the serialized SVG root,
  so the mirror/rotation is not applied twice.
- Not applied to text boxes (PowerPoint does not mirror text), to icon
  elements rasterized through html2canvas, nor to CSS backgrounds: mirror
  only `<img>` / `<svg>` / `<canvas>`. The transform is read per element
  (a mirrored parent does not mirror its children), same as rotation.

**dist/**: this vendored copy ships no build tooling (see `UPSTREAM.md`),
so the same code was applied textually to `dist/dom-to-pptx.bundle.js`
(the bundle injected into the page, the one that actually runs),
`dist/dom-to-pptx.mjs` and `dist/dom-to-pptx.cjs` — the functions are the
patched `src/` ones verbatim, re-indented to each file's scope. The `.map`
files were not regenerated. The next upstream update must rebuild `dist/`
from the patched `src/` as `UPSTREAM.md` describes.

**Validated by**: `tests/osa-slides-html-dom-mirror.tests.ps1` (real export
of five images: plain, `scaleX(-1)`, `scaleY(-1)`, `rotate(180deg)` and
`rotate(30deg) scaleX(-1)`; checks `flipH`/`flipV`/`rot` in the slide XML).

## 0003 — text boxes anchored by alignment

**File**: `patches/0003-text-box-anchor-by-alignment.patch` (touches
`src/index.js` only).

**Problem it fixes**: patch 0001 grows every text-only box by 8% and
re-centers it. For left-aligned text that moves the first glyph left by
half the growth: a full-width H1 authored at x=64 (1792 wide) landed at
x≈-8px, partly outside the slide, and every left-aligned paragraph started a
few px to the left of the shapes it is aligned with (cards, pills, sello).
Found rendering an OSA deck in PowerPoint (`<a:off x="-36576" ...>` on the
headline).

**What the patch does**: new `anchorTextSafeBox()` in `src/index.js`. When
the text item is a *bare* text box (no fill, no line, no shadow, no custom
shape: a headline, a paragraph, a label), the grown box keeps the edge the
text is aligned to: left-aligned grows to the right, right-aligned to the
left, centered (or justified) on both sides; vertically, top-anchored grows
down, bottom up, middle both. Rotated boxes keep the original re-centering.
A text box that is also a visible shape (a pill with contour, a filled
card) keeps patch 0001's centering, so its geometry is the same as before.
The plain-text-node path already kept its left/top edge.

**dist/**: applied textually to the same three files as patch 0002, same
caveats.

## Residual case investigated, no second patch needed

The two smallest/rotated pill badges in the first fixture ("Nuevo", "CASO
REAL") still wrapped after patch 0001. Investigated whether this needed a
second, more aggressive fork patch (e.g. detecting "short text" and forcing
`wrap:false` automatically). **It did not** — `src/index.js` already
honors CSS `white-space:nowrap`/`pre` and sets `wrap:false` for those
elements (see the `wrap: !(style.whiteSpace === 'nowrap' || ...)` lines,
present in the *unpatched* upstream code, not something patch 0001 added).
The real cause was that neither badge declared `white-space:nowrap` in the
authored HTML. Adding it (a one-line CSS change, no fork edit) made both
badges render on a single line, correctly rotated, with no change to any
card/shape geometry and no change to `TEXT_SAFETY_RATIO`.

**Conclusion**: this is not a converter limitation — it is a OSA
authoring rule. See `design-system/slides/SLIDES-GUIDE.md` ("Texto corto en
elementos chicos o rotados"). No patch 0002 was added because none was
needed; a fork change would have been the wrong fix for an authoring gap.

**Confirmed twice more in the second fixture**: month labels ("JULIO",
"AGOSTO", "SEPTIEMBRE") under a bar chart wrapped ("AGOST"/"O") until
`white-space:nowrap` was added — same rule, same fix, no fork change.

**Known minor side effect of patch 0001, observed again**: in a tight
`display:flex; gap:12px` row pairing a small icon with a text paragraph
(second fixture, slide 2's comparison list), the paragraph's box grows
slightly and re-centers per patch 0001, which can visibly eat a couple of
px of the intended gap in tightly-gapped rows. Same class of effect noted
in the first fixture's report, not a new issue. Workaround if it matters
for a specific slide: widen the flex `gap` by a few px, or give the icon
wrapper a fixed `margin-right`.

## Known cosmetic artifact in the vendored bundle (not a bug, not fixed here)

`vendor/dom-to-pptx-osa/dist/dom-to-pptx.bundle.js` — the browser bundle
`node-exporter.js` injects into the page as a fallback when the page
doesn't already have the library loaded (the "dom-to-pptx library not
detected on page. Injecting local bundle." line every export prints) —
has a build-time-baked absolute path from the machine where this vendored
copy was originally built and validated (`var __dirname$2 = ...`), used
only as a prefix for locating `woff2.wasm` for WOFF2 font decompression.
This path is stale (points to a throwaway benchmark clone, not this
repo) but has never been observed to matter in any OSA Slides export in
this session — the code path it feeds appears to never trigger for the
font formats OSA actually ships (`.ttf`, not `.woff2`). Left as-is
deliberately: fixing it would require rebuilding the vendored bundle from
source against a patched upstream, which is an upstream-update task (see
`UPSTREAM.md`), not something to do incidentally while documenting
patches. If a future font ever needs WOFF2 decompression and this path
turns out to matter, that is the trigger to actually re-vendor.
