/**
 * OSA asset/font resolution for engines/html-dom.
 *
 * Single source of truth stays design-system/osa-config.yml -- everything
 * here reads that file and resolves canonical references to something
 * Chromium can actually load (a file:// URL or a data-URI). Nothing here
 * invents an asset: an unresolvable reference is always a thrown error,
 * never a silent fallback or a guessed path.
 *
 * Works both from the source repo (osa-core/engines/html-dom/...) and
 * from a project where OSA was installed (<project>/.osa/engines/
 * html-dom/... with design-system/ at <project>/design-system/) -- see
 * findProjectRoot().
 */

import fs from 'fs';
import path from 'path';
import { pathToFileURL } from 'url';
import yaml from 'js-yaml';

/**
 * Locate the OSA project root (the directory that contains
 * `design-system/osa-config.yml`) starting from this engine's own
 * location, without assuming a fixed number of directory levels -- the
 * source repo (`osa-core/engines/html-dom/`) and an installed project
 * (`<project>/.osa/engines/html-dom/`) sit at different depths relative
 * to `design-system/`.
 */
export function findProjectRoot(engineRoot) {
  const candidates = [
    path.resolve(engineRoot, '..', '..'), // osa-core/engines/html-dom -> osa-core
    path.resolve(engineRoot, '..', '..', '..'), // <project>/.osa/engines/html-dom -> <project>
  ];
  for (const candidate of candidates) {
    if (fs.existsSync(path.join(candidate, 'design-system', 'osa-config.yml'))) {
      return candidate;
    }
  }
  throw new Error(
    `Could not locate design-system/osa-config.yml from engine root ${engineRoot}. ` +
      `Checked: ${candidates.join(', ')}. Pass --config explicitly if OSA is installed at a non-standard depth.`
  );
}

export function loadOsaConfig(configPath) {
  if (!fs.existsSync(configPath)) {
    throw new Error(`osa-config.yml not found: ${configPath}`);
  }
  return yaml.load(fs.readFileSync(configPath, 'utf8'));
}

function mimeTypeFor(filePath) {
  const ext = path.extname(filePath).toLowerCase();
  const map = {
    '.png': 'image/png',
    '.jpg': 'image/jpeg',
    '.jpeg': 'image/jpeg',
    '.svg': 'image/svg+xml',
    '.webp': 'image/webp',
  };
  if (!map[ext]) {
    throw new Error(`Unsupported asset file extension for data-URI embedding: ${filePath}`);
  }
  return map[ext];
}

/**
 * Resolve a canonical OSA asset reference ("category.key", e.g.
 * "logo.sello_navy_svg", "icons.crm", "cristales.par_claro")
 * against osa-config.yml#assets, relative to assetsBase (the
 * design-system/ directory). Throws if the category/key doesn't exist or
 * the file isn't actually on disk -- never invents a path.
 */
export function resolveAssetRef(ref, config, assetsBase) {
  const parts = String(ref).split('.');
  if (parts.length !== 2) {
    throw new Error(`Asset reference must be "category.key" (e.g. "logo.sello_navy_svg"), got: ${ref}`);
  }
  const [category, key] = parts;
  const categoryMap = config.assets && config.assets[category];
  if (!categoryMap) {
    throw new Error(`Unknown asset category "${category}" (osa-config.yml#assets has no such category). Reference: ${ref}`);
  }
  const relPath = categoryMap[key];
  if (!relPath) {
    throw new Error(`Unknown asset "${key}" under category "${category}" (osa-config.yml#assets.${category}). Reference: ${ref}`);
  }
  const absPath = path.resolve(assetsBase, relPath);
  if (!fs.existsSync(absPath)) {
    throw new Error(`Asset "${ref}" is declared in osa-config.yml but the file does not exist on disk: ${absPath}`);
  }
  return absPath;
}

export function assetToDataUri(absPath) {
  const mime = mimeTypeFor(absPath);
  const data = fs.readFileSync(absPath);
  return `data:${mime};base64,${data.toString('base64')}`;
}

export function assetToFileUrl(absPath) {
  return pathToFileURL(absPath).href;
}

/**
 * Build the explicit fonts:[] array dom-to-pptx needs from
 * osa-config.yml#typography.*.files. Each file's `menu_name` becomes the
 * embedded family name -- this is what keeps distinct weights that are
 * really distinct font files (Inter Light vs Inter Medium) from colliding
 * into the same PowerPoint embedded-font slot (see PATCHES.md and
 * docs/osa-slides-architecture.md risk #1).
 */
export function buildFontsArray(config, assetsBase) {
  const fonts = [];
  for (const groupName of Object.keys(config.typography || {})) {
    const group = config.typography[groupName];
    if (!group || !Array.isArray(group.files)) continue;
    for (const file of group.files) {
      const absPath = path.resolve(assetsBase, file.path);
      if (!fs.existsSync(absPath)) {
        throw new Error(
          `osa-config.yml#typography.${groupName} declares a font file that does not exist on disk: ${file.path} (resolved: ${absPath})`
        );
      }
      if (!file.menu_name) {
        throw new Error(
          `osa-config.yml#typography.${groupName} file ${file.path} has no menu_name -- required to resolve the real embedded family name.`
        );
      }
      fonts.push({ name: file.menu_name, weight: file.bold ? 700 : 400, url: assetToFileUrl(absPath) });
    }
  }
  return fonts;
}

/**
 * Build a <style> block with real @font-face rules for every font declared
 * in osa-config.yml#typography, using absolute file:// URLs. This is what
 * Chromium actually loads before dom-to-pptx measures the DOM -- it must
 * stay in sync with buildFontsArray() (same files, same family names) so
 * what gets *measured* in the browser matches what gets *embedded* in the
 * PPTX. Slide HTML does not need to declare its own @font-face rules or
 * hardcode any font path; this is injected automatically by resolveHtml().
 */
export function buildFontFaceCss(config, assetsBase) {
  const rules = [];
  for (const groupName of Object.keys(config.typography || {})) {
    const group = config.typography[groupName];
    if (!group || !Array.isArray(group.files)) continue;
    for (const file of group.files) {
      const absPath = path.resolve(assetsBase, file.path);
      const url = assetToFileUrl(absPath);
      rules.push(
        `@font-face { font-family:'${file.menu_name}'; src:url('${url}') format('truetype'); font-weight:400; font-style:normal; }`
      );
    }
  }
  return `<style>\n${rules.join('\n')}\n</style>`;
}

// Matches `osa-asset://category.key` wherever it appears inside an
// attribute value or CSS url(...) -- e.g. src="osa-asset://logo.sello_navy_svg"
// or background-image:url('osa-asset://cristales.par_claro').
const ASSET_REF_PATTERN = /osa-asset:\/\/([a-zA-Z0-9_]+\.[a-zA-Z0-9_]+)/g;

// Matches a standalone HTML comment placeholder used to inline a real
// <svg>...</svg> markup (for genuine vector embedding via svgAsVector,
// which only preserves real <svg> DOM elements -- an <img> pointed at an
// svg data-URI would just be rasterized like any other image). Optional
// `;attr=value` pairs (fill, width, height, ...) are set/overridden on the
// SVG root -- e.g. `;fill=var(--x);width=100;height=79` -- so the same
// approved OSA mark can be recolored/resized per use (black vs. white
// over navy, logo-sized vs. icon-sized) without a separate file per
// variant. OSA's approved marks ship fill-less paths that inherit fill
// from an ancestor, same as normal SVG/CSS inheritance.
const INLINE_SVG_PATTERN = /<!--\s*osa-inline-svg:\s*([a-zA-Z0-9_]+\.[a-zA-Z0-9_]+)((?:;.*?)?)\s*-->/g;

/** Parse `;attr=value;attr2=value2` into {attr: value, attr2: value2}. */
function parseSvgAttrOverrides(rawAttrs) {
  const overrides = {};
  if (!rawAttrs) return overrides;
  for (const pair of rawAttrs.split(';')) {
    if (!pair.trim()) continue;
    const eq = pair.indexOf('=');
    if (eq === -1) continue;
    overrides[pair.slice(0, eq).trim()] = pair.slice(eq + 1).trim();
  }
  return overrides;
}

function setSvgRootAttr(svg, attr, value) {
  const re = new RegExp(`(<svg[^>]*\\s)${attr}="[^"]*"`);
  return re.test(svg) ? svg.replace(re, `$1${attr}="${value}"`) : svg.replace(/<svg/, `<svg ${attr}="${value}"`);
}

/**
 * Resolve every `osa-asset://category.key` reference and every
 * `<!--osa-inline-svg:category.key-->` placeholder in an HTML string,
 * and inject the real OSA @font-face rules -- so the HTML authored under
 * docs/osa-slides/<slug>/ never needs to hardcode an absolute path.
 *
 * @param {string} html
 * @param {object} config parsed osa-config.yml
 * @param {string} assetsBase design-system/ directory
 * @param {'data-uri'|'file-url'} [imageMode='data-uri']
 */
export function resolveHtml(html, config, assetsBase, imageMode = 'data-uri') {
  let out = html.replace(ASSET_REF_PATTERN, (_match, ref) => {
    const absPath = resolveAssetRef(ref, config, assetsBase);
    return imageMode === 'file-url' ? assetToFileUrl(absPath) : assetToDataUri(absPath);
  });

  out = out.replace(INLINE_SVG_PATTERN, (_match, ref, rawAttrs) => {
    const absPath = resolveAssetRef(ref, config, assetsBase);
    if (path.extname(absPath).toLowerCase() !== '.svg') {
      throw new Error(`osa-inline-svg:${ref} does not point at an .svg file (resolved: ${absPath})`);
    }
    const raw = fs.readFileSync(absPath, 'utf8');
    // Drop the XML prolog/doctype if present; keep the <svg>...</svg> element.
    const svgMatch = raw.match(/<svg[\s\S]*<\/svg>/);
    if (!svgMatch) {
      throw new Error(`osa-inline-svg:${ref} file does not contain a recognizable <svg>...</svg> element: ${absPath}`);
    }
    let svg = svgMatch[0];
    const overrides = parseSvgAttrOverrides(rawAttrs);
    for (const [attr, value] of Object.entries(overrides)) {
      svg = setSvgRootAttr(svg, attr, value);
    }
    return svg;
  });

  const fontFaceCss = buildFontFaceCss(config, assetsBase);
  if (out.includes('<!--OSA_TOKENS_FONTS-->')) {
    out = out.replace('<!--OSA_TOKENS_FONTS-->', fontFaceCss);
  } else if (out.includes('</head>')) {
    out = out.replace('</head>', `${fontFaceCss}\n</head>`);
  } else {
    out = `${fontFaceCss}\n${out}`;
  }

  return out;
}
