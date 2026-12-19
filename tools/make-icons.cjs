// Regenerates logo PNGs from the SVGs in public/. Needs Playwright + Chromium (dev tool only, not a site dependency).
const { chromium } = require('playwright');
const fs = require('fs'), path = require('path');
const pub = path.join(__dirname, '..', 'public');
const jobs = [
  ['logo.svg', 'icon-512.png', 512, 512], ['logo.svg', 'icon-192.png', 192, 192],
  ['logo-maskable.svg', 'icon-maskable-512.png', 512, 512], ['logo-maskable.svg', 'apple-touch-icon.png', 180, 180],
  ['og-image.svg', 'og-image.png', 1200, 630],
];
(async () => {
  const b = await chromium.launch(); 
  for (const [src, out, w, h] of jobs) {
    const p = await b.newPage({ viewport: { width: w, height: h } });
    const svg = fs.readFileSync(path.join(pub, src), 'utf8').replace('<svg ', `<svg width="${w}" height="${h}" `);
    await p.setContent(`<style>html,body{margin:0;background:transparent}</style>${svg}`);
    await p.screenshot({ path: path.join(pub, out), omitBackground: true });
    await p.close();
  }
  await b.close();
})();
