# Upstream provenance

This directory is a vendored, OSA-patched copy of
[`dom-to-pptx`](https://github.com/atharva9167j/dom-to-pptx) — the "High
Fidelity HTML to PowerPoint Converter" evaluated and adopted as the base of
OSA Slides V2. It was validated in an isolated, throwaway benchmark clone
(two rounds of testing, entirely outside `osa-core`) before being
vendored here — that benchmark clone is not part of this repository, is
never a valid production source, and its local path is deliberately not
recorded here (see `osa-slides-build.md`'s "Official Engine Resolution"
for the explicit rule against ever resolving to that clone).

- **Repository**: `https://github.com/atharva9167j/dom-to-pptx.git`
- **Branch**: `master`
- **Commit**: `14d811dc175a61d08892a95e77ffd35fbbc15c31`
- **`package.json` version at that commit**: `2.1.1`
- **License**: MIT (see `LICENSE` in this folder, copied verbatim from
  upstream)

This is the exact commit that was cloned, built (`pnpm install && pnpm run
build`), patched, and validated end-to-end in the two benchmark rounds
before this engine existed. No newer upstream commit was pulled in for this
vendoring — the goal was to bring the *already-validated* version into
`osa-core`, not to pick up upstream changes that were never benchmarked.

## What was copied

- `src/` — full source, **excluding** `src/__tests__/` (upstream's own
  vitest suite; not needed at runtime and not part of what any npm consumer
  of the package would receive either — `package.json#files` upstream
  never ships `__tests__`).
- `dist/` — the prebuilt output of `pnpm run build` against the patched
  `src/`, committed as-is. `engines/html-dom` never runs Rollup; it only
  imports `dist/dom-to-pptx-node.mjs` (see `bin/export.js`).
- `bin/` — upstream's own CLI entry points, copied for reference/parity.
  **Not** what `engines/html-dom` invokes — OSA's own
  `engines/html-dom/bin/export.js` is a separate, thin wrapper that imports
  `dist/dom-to-pptx-node.mjs` directly and applies OSA defaults (see that
  file's header comment).
- `LICENSE`, `Readme.md` — kept for attribution.
- `package.json` — trimmed to just `name`/`version`/`exports`/`dependencies`
  (removed `devDependencies`, `scripts`, `bin`, `keywords`, `contributors`
  block) since this vendored copy is never published or `npm install`ed on
  its own; it exists purely as source that `engines/html-dom`'s own
  `node_modules` (installed one level up) resolves dependencies for.

## What was deliberately NOT copied

- `packages/dom-to-pptx-exporter`, `packages/dom-to-pptx-skills` (the pnpm
  workspace's sibling packages) — OSA has its own CLI (`bin/export.js`
  one level up) and does not need the agent-skills installer.
  `devDependencies`, `rollup.config.js`, `eslint.config.js`,
  `vitest.config.js`, `pnpm-lock.yaml`, `pnpm-workspace.yaml` — build/lint/
  test tooling for *developing* dom-to-pptx itself, irrelevant once `dist/`
  is already built and vendored.

## OSA patches

See `patches/` for the diff(s) applied on top of this exact commit, in order:

- `0001-textbox-safety-margin.patch` — text boxes get a small safety margin.
- `0002-mirror-flip-images.patch` — a CSS mirror (`scaleX(-1)` / `scaleY(-1)`)
  on an `<img>`, `<svg>` or `<canvas>` exports as `flipH`/`flipV`, not as a
  180-degree rotation. Its `dist/` counterpart was applied textually (this
  copy has no build tooling); see `../../PATCHES.md`.
- `0003-text-box-anchor-by-alignment.patch` — the text box grown by 0001 keeps
  the edge its text is aligned to instead of re-centering (a left-aligned
  headline no longer starts left of its authored x). Same `dist/` note.

See also
`../../PATCHES.md` (one level up, in `engines/html-dom/`) for the plain-
language explanation of what each patch does and why.

## Updating this vendor copy in the future

1. Clone `atharva9167j/dom-to-pptx` fresh, check out a newer tag/commit.
2. `pnpm install && pnpm run build` there.
3. Diff the new `src/` against this commit's `src/` to see what upstream
   changed.
4. Re-apply each file under `patches/` (`git apply patches/000N-*.patch`,
   resolving conflicts by hand if upstream touched the same lines).
5. Re-run `pnpm run build`, copy the new `src/`+`dist/` here, update the
   commit hash and version above.
6. Re-run the OSA Slides fixture end-to-end before trusting the update.

Never hand-edit `dist/` directly — always regenerate it from a patched
`src/` via the upstream build, exactly like this vendoring did.
