#!/usr/bin/env node
/**
 * osa-html-dom-export — OSA Slides V2 CLI
 *
 * Thin wrapper around the vendored, OSA-patched `dom-to-pptx`
 * (../vendor/dom-to-pptx-osa/, see UPSTREAM.md and ../PATCHES.md). This is
 * NOT dom-to-pptx's own CLI (bin/cli-exporter.js inside the vendor folder) —
 * it exists specifically to apply OSA defaults that must never depend on
 * the caller remembering to pass them:
 *
 *   - 16:9 widescreen slide (10in x 5.625in), 1920x1080 browser viewport.
 *   - svgAsVector: true (real SVGs stay editable vectors in PowerPoint).
 *   - autoEmbedFonts: false — never rely on it (confirmed unreliable even
 *     with data-URI @font-face in the isolated benchmark). Fonts are always
 *     built explicitly from design-system/osa-config.yml#typography (see
 *     ../lib/osa-assets.js), using each file's declared `menu_name` as the
 *     font family to embed — this is what keeps Inter Light, Inter and Inter Medium
 *     from colliding into the same PowerPoint "bold" slot.
 *   - Canonical OSA asset references (`osa-asset://cristales.par_claro`,
 *     `<!--osa-inline-svg:logo.sello_navy_svg-->`) resolved automatically
 *     against osa-config.yml#assets, and the real @font-face rules
 *     injected automatically — the input HTML never needs to hardcode an
 *     absolute `file:///...` path (see ../lib/osa-assets.js).
 *
 * Usage:
 *   node bin/export.js <input.html> --output <output.pptx> [options]
 *
 * Options:
 *   --output, -o <path>       Output .pptx path (required)
 *   --selector, -s <css>      Slide container selector (default: ".slide")
 *   --config <path>           Path to osa-config.yml
 *                              (default: auto-detected from this engine's own location,
 *                               works both from the osa-core source repo and from a
 *                               project where OSA was installed under .osa/)
 *   --assets-base <path>      Base dir that asset/font paths in osa-config.yml
 *                              are relative to (default: design-system/, next to osa-config.yml)
 *   --image-mode <mode>       "data-uri" (default) or "file-url" for resolved
 *                              osa-asset:// references
 *   --keep-resolved-html      Keep the intermediate resolved HTML next to the output
 *                              (written there by default for inspection; pass this
 *                              flag to silence the "temporary" framing, it's kept either way)
 *   --title <text>            Presentation title metadata
 *   --author <text>           Presentation author metadata
 *   --width / --height <num>  Slide size in inches (default: 10 / 5.625)
 *   --browser-width/--browser-height <px>  Viewport (default: 1920 / 1080)
 */

import fs from 'fs';
import path from 'path';
import { fileURLToPath, pathToFileURL } from 'url';
import { findProjectRoot, loadOsaConfig, buildFontsArray, resolveHtml } from '../lib/osa-assets.js';

const __dirname = path.dirname(fileURLToPath(import.meta.url));
const ENGINE_ROOT = path.resolve(__dirname, '..');

function parseArgs(argv) {
  const args = { _: [] };
  let i = 0;
  while (i < argv.length) {
    const a = argv[i];
    const next = () => argv[++i];
    if (a === '--output' || a === '-o') args.output = next();
    else if (a === '--selector' || a === '-s') args.selector = next();
    else if (a === '--config') args.config = next();
    else if (a === '--assets-base') args.assetsBase = next();
    else if (a === '--image-mode') args.imageMode = next();
    else if (a === '--title') args.title = next();
    else if (a === '--author') args.author = next();
    else if (a === '--width') args.width = parseFloat(next());
    else if (a === '--height') args.height = parseFloat(next());
    else if (a === '--browser-width' || a === '--bw') args.browserWidth = parseInt(next(), 10);
    else if (a === '--browser-height' || a === '--bh') args.browserHeight = parseInt(next(), 10);
    else if (a === '--help' || a === '-h') args.help = true;
    else if (!a.startsWith('-')) args._.push(a);
    i++;
  }
  return args;
}

function printHelp() {
  console.log(`osa-html-dom-export <input.html> --output <output.pptx> [options]

Options:
  --output, -o <path>          Output .pptx path (required)
  --selector, -s <css>         Slide container selector (default: ".slide")
  --config <path>              Path to osa-config.yml (default: auto-detected)
  --assets-base <path>         Base dir for asset/font paths in osa-config.yml (default: design-system/)
  --image-mode <mode>          "data-uri" (default) or "file-url" for resolved osa-asset:// refs
  --title <text>                Presentation title metadata
  --author <text>               Presentation author metadata
  --width / --height <num>      Slide size in inches (default: 10 / 5.625, 16:9)
  --browser-width/--browser-height <px>  Viewport (default: 1920 / 1080)

Asset resolution:
  Reference OSA canonical assets directly in the HTML instead of a
  hardcoded path -- resolved automatically against osa-config.yml#assets:

    <img src="osa-asset://icons.crm">
    <div style="background-image:url('osa-asset://cristales.par_claro')">
    <!--osa-inline-svg:logo.sello_navy_svg-->   (inlines the real <svg> markup, kept vector)

  Real OSA @font-face rules are injected automatically (before </head>, or
  at <!--OSA_TOKENS_FONTS--> if present) -- no font path needs to be
  hardcoded either.
`);
}

async function main() {
  const args = parseArgs(process.argv.slice(2));
  if (args.help || args._.length === 0) {
    printHelp();
    process.exit(args.help ? 0 : 1);
  }

  const inputHtml = path.resolve(args._[0]);
  if (!fs.existsSync(inputHtml)) {
    console.error(`Input HTML not found: ${inputHtml}`);
    process.exit(1);
  }
  if (!args.output) {
    console.error('Missing required --output <path.pptx>');
    process.exit(1);
  }
  const outputPath = path.resolve(args.output);

  const configPath = args.config ? path.resolve(args.config) : path.join(findProjectRoot(ENGINE_ROOT), 'design-system', 'osa-config.yml');
  const assetsBase = args.assetsBase ? path.resolve(args.assetsBase) : path.dirname(configPath);
  const imageMode = args.imageMode || 'data-uri';
  if (!['data-uri', 'file-url'].includes(imageMode)) {
    console.error(`Invalid --image-mode: ${imageMode} (expected "data-uri" or "file-url")`);
    process.exit(1);
  }

  const config = loadOsaConfig(configPath);
  const fonts = buildFontsArray(config, assetsBase);

  const rawHtml = fs.readFileSync(inputHtml, 'utf8');
  const resolvedHtml = resolveHtml(rawHtml, config, assetsBase, imageMode);
  const resolvedHtmlPath = outputPath.replace(/\.pptx$/i, '') + '.resolved.html';
  fs.mkdirSync(path.dirname(resolvedHtmlPath), { recursive: true });
  fs.writeFileSync(resolvedHtmlPath, resolvedHtml, 'utf8');

  const width = args.width || 10;
  const height = args.height || 5.625;
  const browserWidth = args.browserWidth || 1920;
  const browserHeight = args.browserHeight || 1080;

  const nodeExporterPath = path.join(ENGINE_ROOT, 'vendor', 'dom-to-pptx-osa', 'dist', 'dom-to-pptx-node.mjs');
  if (!fs.existsSync(nodeExporterPath)) {
    console.error(`Vendored dom-to-pptx-osa build not found: ${nodeExporterPath}`);
    console.error('The vendored copy ships a prebuilt dist/ -- if missing, see vendor/dom-to-pptx-osa/UPSTREAM.md.');
    process.exit(1);
  }
  const { exportHtmlToPptx } = await import(pathToFileURL(nodeExporterPath).href);

  console.log(`OSA html-dom export`);
  console.log(`  input:    ${inputHtml}`);
  console.log(`  resolved: ${resolvedHtmlPath} (osa-asset:// refs + fonts injected, image-mode=${imageMode})`);
  console.log(`  output:   ${outputPath}`);
  console.log(`  slide:    ${width}in x ${height}in (viewport ${browserWidth}x${browserHeight}px)`);
  console.log(`  fonts:    ${fonts.map((f) => `${f.name}(${f.weight})`).join(', ')}`);

  const buffer = await exportHtmlToPptx(resolvedHtmlPath, {
    selector: args.selector || '.slide',
    browserWidth,
    browserHeight,
    pptxOptions: {
      ...(args.title && { title: args.title }),
      ...(args.author && { author: args.author }),
      width,
      height,
      autoEmbedFonts: false,
      fonts,
      svgAsVector: true,
    },
  });

  fs.mkdirSync(path.dirname(outputPath), { recursive: true });
  fs.writeFileSync(outputPath, buffer);
  console.log(`Saved: ${outputPath} (${buffer.length} bytes)`);
}

main().catch((err) => {
  console.error('OSA html-dom export failed:', err.message);
  process.exit(1);
});
