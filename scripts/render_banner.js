// Render semua banner HTML ke PNG/JPG. Guna: node scripts/render_banner.js
const { chromium } = require('playwright');
const path = require('path'), fs = require('fs');
const dir = path.resolve(__dirname, '..', 'banner');
const out = path.join(dir, 'output'); fs.mkdirSync(out, { recursive: true });
const jobs = [
  ['post-1080x1080', 1080, 1080, 1],
  ['story-1080x1920', 1080, 1920, 1],
  ['fb-1200x628', 1200, 628, 1],
  ['bunting-3x1', 2400, 800, 3], // 7200x2400 px untuk cetakan banting 6x2 kaki
];
(async () => {
  const b = await chromium.launch();
  for (const [n, w, h, s] of jobs) {
    const p = await b.newPage({ viewport: { width: w, height: h }, deviceScaleFactor: s });
    await p.goto('file://' + path.join(dir, n + '.html'));
    await p.evaluate(() => document.fonts.ready);
    await p.waitForTimeout(300);
    await p.screenshot({ path: path.join(out, n + '.png'), clip: { x: 0, y: 0, width: w, height: h } });
    await p.screenshot({ path: path.join(out, n + '.jpg'), type: 'jpeg', quality: 92, clip: { x: 0, y: 0, width: w, height: h } });
    console.log('siap', n, w * s + 'x' + h * s);
  }
  await b.close();
})();
