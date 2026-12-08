import puppeteer from 'puppeteer';
import path from 'path';

const htmlPath = process.argv[2];
const outDir = process.argv[3];

const browser = await puppeteer.launch({ headless: 'new' });
const page = await browser.newPage();
await page.setViewport({ width: 1920, height: 1080, deviceScaleFactor: 1 });
await page.goto('file:///' + htmlPath.replace(/\\/g, '/'), { waitUntil: 'networkidle0' });
await page.evaluateHandle('document.fonts.ready');
const slides = await page.$$('.slide');
console.log('slides found:', slides.length);
for (let i = 0; i < slides.length; i++) {
  await slides[i].screenshot({ path: path.join(outDir, `preview-slide-${i + 1}.png`) });
}
await browser.close();
