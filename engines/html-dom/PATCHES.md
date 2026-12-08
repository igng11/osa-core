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
