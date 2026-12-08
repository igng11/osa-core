#!/usr/bin/env node
/**
 * OSA Slides V2.1 — Visual Quality Gate.
 *
 * Lightweight, heuristic, cheap-to-run pre-export check. NOT computer
 * vision: it loads the already-resolved slide HTML (fonts/assets already
 * inlined, exactly what engines/html-dom is about to measure) in a headless
 * browser and reads real computed geometry via getBoundingClientRect() --
 * the same DOM measurement html-dom itself relies on, just read one step
 * earlier and summarized into a few cheap signals per slide:
 *
 *   - occupiedHeightPct / occupiedWidthPct: how much of the 1920x1080
 *     canvas the actual visible content (text/img/svg leaves) spans.
 *   - topConcentrationPct: how much of that content sits in the top third.
 *   - repeated-group emptiness: for any run of >=3 similarly-sized sibling
 *     boxes (a card/KPI grid), how full each box is on average.
 *   - overflow: any element whose box extends past the slide's own 1920x1080
 *     frame (a real crop/clipping problem, not a style opinion).
 *
 * This does NOT and must NOT encode: a required occupancy percentage, a
 * mandatory layout, a fixed card count, forced symmetry, or artificial
 * canvas-filling. A minimalist, mostly-empty slide is a valid verdict of
 * PASS -- see SLIDES-GUIDE.md's "Visual Quality" section for the intent
 * behind each threshold below; thresholds are intentionally loose (they
 * exist to catch evident imbalance, not to enforce a house style).
 *
 * Usage:
 *   node visual-quality-check.mjs --engine-root <path to installed
 *     html-dom engine, e.g. .osa/engines/html-dom> --html <path to the
 *     *resolved* slide HTML> [--json]
 *
 * Exits 0 always (this is advisory tooling, not a process gate by itself --
 * the calling build step decides what BLOCK means). Prints one summary per
 * slide plus an overall verdict; add --json for machine-readable output.
 */

import fs from 'fs';
import path from 'path';
import { pathToFileURL } from 'url';
import { createRequire } from 'module';

function parseArgs(argv) {
  const args = { json: false };
  for (let i = 0; i < argv.length; i++) {
    const a = argv[i];
    if (a === '--engine-root') args.engineRoot = argv[++i];
    else if (a === '--html') args.html = argv[++i];
    else if (a === '--json') args.json = true;
  }
  if (!args.engineRoot || !args.html) {
    console.error('Usage: node visual-quality-check.mjs --engine-root <path> --html <resolved.html> [--json]');
    process.exit(2);
  }
  return args;
}

async function loadPuppeteer(engineRoot) {
  const require = createRequire(pathToFileURL(path.join(engineRoot, 'package.json')).href);
  const resolved = require.resolve('puppeteer');
  const mod = await import(pathToFileURL(resolved).href);
  return mod.default ?? mod;
}

// Thresholds are deliberately loose heuristics, not house-style mandates --
// see SLIDES-GUIDE.md#visual-quality for the reasoning behind each one.
const THRESHOLDS = {
  minOccupiedHeightPct: 22, // below this AND top-heavy => imbalance warning
  topHeavyMaxContentBottomPct: 55, // nothing below this Y => "top-heavy"
  topHeavyMinTopConcentrationPct: 70,
  cardGroupMinFillRatio: 0.30, // avg content-area/box-area below this => "hollow cards"
  overflowTolerancePx: 2,
};

async function measureSlide(page, index) {
  return page.evaluate((slideIndex, thresholds) => {
    const slideEl = document.querySelectorAll('.slide')[slideIndex];
    const slideRect = slideEl.getBoundingClientRect();

    const isVisible = (el) => {
      const r = el.getBoundingClientRect();
      if (r.width <= 0 || r.height <= 0) return false;
      const style = window.getComputedStyle(el);
      return style.visibility !== 'hidden' && style.display !== 'none' && style.opacity !== '0';
    };

    const hasOwnContent = (el) => {
      if (el.tagName === 'IMG' || el.tagName === 'svg' || el.tagName === 'IMG'.toLowerCase()) return true;
      const directText = Array.from(el.childNodes)
        .filter((n) => n.nodeType === 3)
        .map((n) => n.textContent.trim())
        .join('');
      return directText.length > 0;
    };

    const leaves = Array.from(slideEl.querySelectorAll('*')).filter(
      (el) => isVisible(el) && hasOwnContent(el)
    );

    let minX = Infinity, minY = Infinity, maxX = -Infinity, maxY = -Infinity;
    for (const el of leaves) {
      const r = el.getBoundingClientRect();
      const x0 = r.left - slideRect.left, y0 = r.top - slideRect.top;
      const x1 = r.right - slideRect.left, y1 = r.bottom - slideRect.top;
      minX = Math.min(minX, x0); minY = Math.min(minY, y0);
      maxX = Math.max(maxX, x1); maxY = Math.max(maxY, y1);
    }
    const hasContent = leaves.length > 0 && isFinite(minX);
    const contentBox = hasContent
      ? { x: minX, y: minY, width: maxX - minX, height: maxY - minY }
      : { x: 0, y: 0, width: 0, height: 0 };

    let topThirdArea = 0, totalArea = 0;
    for (const el of leaves) {
      const r = el.getBoundingClientRect();
      const y0 = r.top - slideRect.top, y1 = r.bottom - slideRect.top;
      const area = Math.max(0, r.width) * Math.max(0, y1 - y0);
      totalArea += area;
      const overlapTop = Math.max(0, Math.min(y1, 360) - Math.max(y0, 0));
      topThirdArea += Math.max(0, r.width) * overlapTop;
    }
    const topConcentrationPct = totalArea > 0 ? (topThirdArea / totalArea) * 100 : 0;

    // Overflow: any leaf whose box extends past the slide's own frame.
    const overflowing = [];
    for (const el of leaves) {
      const r = el.getBoundingClientRect();
      const x0 = r.left - slideRect.left, y0 = r.top - slideRect.top;
      const x1 = r.right - slideRect.left, y1 = r.bottom - slideRect.top;
      if (
        x0 < -thresholds.overflowTolerancePx ||
        y0 < -thresholds.overflowTolerancePx ||
        x1 > slideRect.width + thresholds.overflowTolerancePx ||
        y1 > slideRect.height + thresholds.overflowTolerancePx
      ) {
        overflowing.push(el.tagName.toLowerCase() + (el.className ? '.' + String(el.className).split(' ')[0] : ''));
      }
    }

    // Repeated-sibling "card group" hollowness: group direct children of any
    // container by (parent, tagName, rounded width/height) and, for groups
    // of >=3, compute avg (own content area / box area).
    const groups = new Map();
    const containers = Array.from(slideEl.querySelectorAll('*'));
    for (const container of containers) {
      const kids = Array.from(container.children).filter(isVisible);
      if (kids.length < 3) continue;
      const buckets = new Map();
      for (const kid of kids) {
        const r = kid.getBoundingClientRect();
        const key = `${Math.round(r.width / 20)}x${Math.round(r.height / 20)}`;
        if (!buckets.has(key)) buckets.set(key, []);
        buckets.get(key).push(kid);
      }
      for (const [key, members] of buckets) {
        if (members.length >= 3) groups.set(`${container.tagName}#${groups.size}-${key}`, members);
      }
    }
    const groupResults = [];
    for (const members of groups.values()) {
      let fillSum = 0, boxAreaSum = 0;
      for (const box of members) {
        const boxRect = box.getBoundingClientRect();
        const boxArea = boxRect.width * boxRect.height;
        if (boxArea <= 0) continue;
        const innerLeaves = Array.from(box.querySelectorAll('*')).filter(
          (el) => isVisible(el) && hasOwnContent(el)
        );
        let iMinX = Infinity, iMinY = Infinity, iMaxX = -Infinity, iMaxY = -Infinity;
        for (const el of innerLeaves) {
          const r = el.getBoundingClientRect();
          iMinX = Math.min(iMinX, r.left); iMinY = Math.min(iMinY, r.top);
          iMaxX = Math.max(iMaxX, r.right); iMaxY = Math.max(iMaxY, r.bottom);
        }
        const innerArea = isFinite(iMinX) ? Math.max(0, iMaxX - iMinX) * Math.max(0, iMaxY - iMinY) : 0;
        fillSum += innerArea;
        boxAreaSum += boxArea;
      }
      if (boxAreaSum > 0 && members.length >= 3) {
        groupResults.push({ size: members.length, avgFillRatio: fillSum / boxAreaSum, boxHeight: members[0].getBoundingClientRect().height });
      }
    }

    return {
      slideRect: { width: slideRect.width, height: slideRect.height },
      contentBox,
      topConcentrationPct,
      overflowing,
      groupResults,
    };
  }, index, THRESHOLDS);
}

function classify(measurement) {
  const reasons = [];
  let verdict = 'PASS';

  const { slideRect, contentBox, topConcentrationPct, overflowing, groupResults } = measurement;

  if (overflowing.length > 0) {
    verdict = 'BLOCK';
    reasons.push(`overflow/crop: ${overflowing.length} elemento(s) exceden el canvas (${overflowing.slice(0, 5).join(', ')})`);
  }

  const occupiedHeightPct = (contentBox.height / slideRect.height) * 100;
  const occupiedWidthPct = (contentBox.width / slideRect.width) * 100;
  const contentBottomPct = ((contentBox.y + contentBox.height) / slideRect.height) * 100;

  const topHeavy =
    contentBottomPct <= THRESHOLDS.topHeavyMaxContentBottomPct &&
    topConcentrationPct >= THRESHOLDS.topHeavyMinTopConcentrationPct &&
    occupiedHeightPct <= THRESHOLDS.minOccupiedHeightPct + 15;

  if (topHeavy && verdict !== 'BLOCK') {
    verdict = 'WARNING';
    reasons.push(
      `contenido concentrado en el tercio superior (${topConcentrationPct.toFixed(0)}% del area arriba de y=360px) ` +
        `con nada visible debajo de ${contentBottomPct.toFixed(0)}% del canvas -- posible espacio vertical residual, no necesariamente intencional`
    );
  }

  const hollowGroups = groupResults.filter(
    (g) => g.avgFillRatio < THRESHOLDS.cardGroupMinFillRatio && g.boxHeight > 200
  );
  if (hollowGroups.length > 0 && verdict !== 'BLOCK') {
    verdict = verdict === 'PASS' ? 'WARNING' : verdict;
    for (const g of hollowGroups) {
      reasons.push(
        `grupo de ${g.size} cajas similares con contenido ocupando solo ~${Math.round(g.avgFillRatio * 100)}% del area de cada caja -- revisar si el alto es rigido (min-height) en vez de ajustarse al contenido/canvas`
      );
    }
  }

  return { verdict, reasons, metrics: { occupiedHeightPct, occupiedWidthPct, topConcentrationPct, contentBottomPct } };
}

async function main() {
  const args = parseArgs(process.argv.slice(2));
  const engineRoot = path.resolve(args.engineRoot);
  const htmlPath = path.resolve(args.html);

  if (!fs.existsSync(htmlPath)) {
    console.error(`No existe el HTML a inspeccionar: ${htmlPath}`);
    process.exit(2);
  }

  const puppeteer = await loadPuppeteer(engineRoot);
  const browser = await puppeteer.launch({ headless: true });
  try {
    const page = await browser.newPage();
    await page.setViewport({ width: 1920, height: 1080, deviceScaleFactor: 1 });
    await page.goto(pathToFileURL(htmlPath).href, { waitUntil: 'networkidle0' });
    await page.evaluateHandle('document.fonts && document.fonts.ready');

    const slideCount = await page.$$eval('.slide', (els) => els.length);
    const results = [];
    for (let i = 0; i < slideCount; i++) {
      const measurement = await measureSlide(page, i);
      const { verdict, reasons, metrics } = classify(measurement);
      results.push({ slide: i + 1, verdict, reasons, metrics });
    }

    const overall = results.some((r) => r.verdict === 'BLOCK')
      ? 'BLOCK'
      : results.some((r) => r.verdict === 'WARNING')
      ? 'VISUAL WARNING'
      : 'PASS';

    if (args.json) {
      console.log(JSON.stringify({ overall, slides: results }, null, 2));
    } else {
      console.log(`Visual Quality Gate — ${htmlPath}`);
      for (const r of results) {
        console.log(`  slide ${r.slide}: ${r.verdict}` + (r.reasons.length ? ` — ${r.reasons.join('; ')}` : ''));
      }
      console.log(`Overall: ${overall}`);
    }

    process.exitCode = 0;
  } finally {
    await browser.close();
  }
}

main().catch((err) => {
  console.error('visual-quality-check failed:', err);
  process.exit(1);
});
