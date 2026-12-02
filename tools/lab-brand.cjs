// Makes the pictures for the Autonomous Venture Lab name: the square logo (PNG), the picture shown when
// the site's link is shared (1200 by 630) and the LinkedIn banner (1128 by 191).
// The logo itself is sites/autonomous-venture-lab/logo.svg, drawn by hand: change it there.
//
// Run from the top of the repository:   NODE_PATH=$(npm root -g) node tools/lab-brand.cjs
// Needs the Playwright test browser the cloud workspace already has. Nothing is sent anywhere.
// Keep the words plain: the name and the tagline from tools/lab-site.config.json. No claims.
const { chromium } = require('playwright');
const fs = require('fs');
const path = require('path');
const dir = path.join(__dirname, '..', 'sites', 'autonomous-venture-lab');
const C = JSON.parse(fs.readFileSync(path.join(__dirname, 'lab-site.config.json'), 'utf8'));
const svg = fs.readFileSync(path.join(dir, 'logo.svg'), 'utf8');
const mark = svg.replace(/<rect[^>]*\/>/, '');           // the flask with no navy square behind it
const esc = s => String(s).replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
const base = `*{box-sizing:border-box;margin:0;padding:0}body{background:#0f1b33;color:#fff;font-family:Inter,"DejaVu Sans",Arial,sans-serif;overflow:hidden}`;
const address = C.address_of_site.replace(/^https?:\/\//, '').replace(/\/$/, '');

const shots = [
  { file: 'logo-512.png', w: 512, h: 512, html: `<style>${base}svg{width:512px;height:512px;display:block}</style>${svg.replace('rx="104"', 'rx="0"')}` },
  { file: 'share.png', w: 1200, h: 630, html: `<style>${base}
body{width:1200px;height:630px;padding:70px 80px;display:flex;flex-direction:column}
.top{display:flex;align-items:center;gap:22px;font-size:40px;font-weight:800;letter-spacing:-.5px}
.top svg{width:84px;height:84px}
h1{font-size:82px;line-height:1.08;letter-spacing:-2.5px;font-weight:800;margin-top:auto;max-width:1000px}
p{font-size:34px;color:#c5cee0;margin-top:26px}
.g{color:#34d399}</style>
<div class="top">${mark}<span>${esc(C.name)}</span></div>
<h1>${esc(C.tagline)}</h1>
<p>Free websites, each checked against the <span class="g">official source</span></p>` },
  { file: 'linkedin-banner.png', w: 1128, h: 191, html: `<style>${base}
body{width:1128px;height:191px;display:flex;align-items:center;justify-content:flex-end;padding:0 56px 0 300px}
.t{text-align:right}
h1{font-size:40px;line-height:1.15;letter-spacing:-1px;font-weight:800}
p{font-size:21px;color:#c5cee0;margin-top:10px}
.g{color:#34d399}
.dots{position:absolute;left:0;top:0;width:1128px;height:191px;background:radial-gradient(circle at 96% 120%,rgba(52,211,153,.22),transparent 38%)}</style>
<div class="dots"></div><div class="t"><h1>${esc(C.tagline)}</h1>
<p>Fair Notice <span class="g">·</span> Job Rights Check <span class="g">·</span> Host Rules Check <span class="g">·</span> Venue Duty Check</p></div>` },
];

(async () => {
  const browser = await chromium.launch();
  for (const s of shots) {
    const page = await browser.newPage({ viewport: { width: s.w, height: s.h }, deviceScaleFactor: 1 });
    await page.setContent(`<!doctype html><html><head><meta charset="utf-8"></head><body>${s.html}</body></html>`);
    await page.evaluate(() => document.fonts.ready);
    const over = await page.evaluate(() => document.documentElement.scrollHeight > innerHeight || document.documentElement.scrollWidth > innerWidth);
    if (over) { console.error(`${s.file}: the words do not fit`); process.exitCode = 1; }
    await page.screenshot({ path: path.join(dir, s.file), type: 'png' });
    await page.close();
    console.log('Made', s.file);
  }
  await browser.close();
})();
