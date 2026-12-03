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
const base = () => `*{box-sizing:border-box;margin:0;padding:0}body{background:#09090B;color:#FAFAFA;font-family:"Space Grotesk",Inter,"DejaVu Sans",Arial,sans-serif;overflow:hidden}${fonts}`;
const b64 = f => fs.readFileSync(path.join(dir, 'fonts', f)).toString('base64');
const fonts = `@font-face{font-family:"Space Grotesk";src:url(data:font/woff2;base64,${b64('space-grotesk.woff2')}) format("woff2");font-weight:300 700}@font-face{font-family:"JetBrains Mono";src:url(data:font/woff2;base64,${b64('jetbrains-mono.woff2')}) format("woff2");font-weight:100 800}`;
const address = C.address_of_site.replace(/^https?:\/\//, '').replace(/\/$/, '');

// The app's own icons, at the top of the repository: the flask alone on a full square of the lock screen's slate,
// with no see-through corners and no border, so a phone never puts a white box behind it. The flask stays inside
// the middle of the square (the part a phone keeps when it cuts the icon into a circle). Same colour as
// background_color and theme_color in manifest.webmanifest: change them together.
const APP_BG = '#0a0f14';
const shots = [
  { file: 'logo-512.png', w: 512, h: 512, html: `<style>${base()}svg{width:512px;height:512px;display:block}</style>${svg.replace('rx="104"', 'rx="0"')}` },
  // The app's own icons, at the top of the repository (the phone and PC app uses the same logo).
  ...[['icon-192.png', 192, 0.62], ['icon-512.png', 512, 0.62], ['icon-maskable-512.png', 512, 0.62], ['apple-touch-icon.png', 180, 0.7]].map(([file, w, part]) => ({
    out: path.join(__dirname, '..'), file, w, h: w,
    html: `<style>${base()}body{background:${APP_BG};width:${w}px;height:${w}px;display:flex;align-items:center;justify-content:center}svg{width:${Math.round(w * part)}px;height:${Math.round(w * part)}px;display:block}</style>${mark}`,
  })),
  { file: 'share.png', w: 1200, h: 630, html: `<style>${base()}
body{width:1200px;height:630px;padding:70px 80px;display:flex;flex-direction:column}
.top{display:flex;align-items:center;gap:22px;font-size:38px;font-weight:600;letter-spacing:-1px}
.top svg{width:84px;height:84px}
body{background:radial-gradient(600px 380px at 20% 30%,rgba(52,211,153,.22),transparent 70%),radial-gradient(640px 420px at 85% 10%,rgba(34,211,238,.16),transparent 70%),radial-gradient(rgba(255,255,255,.08) 1px,transparent 1px) 0 0/28px 28px,#09090B}
h1{font-size:88px;line-height:1.04;letter-spacing:-3px;font-weight:600;margin-top:auto;max-width:1000px}
p{font:500 24px "JetBrains Mono",monospace;letter-spacing:2px;color:#A1A1AA;margin-top:30px}
.g{color:#34d399}</style>
<div class="top">${mark}<span>${esc(C.name)}</span></div>
<h1>${esc(C.tagline)}</h1>
<p><span class="g">●</span> UK VENTURE STUDIO &nbsp;·&nbsp; ${esc(address.toUpperCase())}</p>` },
  { file: 'linkedin-banner.png', w: 1128, h: 191, html: `<style>${base()}
body{width:1128px;height:191px;display:flex;align-items:center;justify-content:flex-end;padding:0 56px 0 300px}
.t{text-align:right}
h1{font-size:40px;line-height:1.12;letter-spacing:-1.4px;font-weight:600}
p{font:500 15px "JetBrains Mono",monospace;letter-spacing:1.5px;color:#A1A1AA;margin-top:12px}
.g{color:#34d399}
.dots{position:absolute;left:0;top:0;width:1128px;height:191px;background:radial-gradient(circle at 96% 120%,rgba(52,211,153,.26),transparent 40%),radial-gradient(circle at 60% -40%,rgba(34,211,238,.16),transparent 45%),radial-gradient(rgba(255,255,255,.07) 1px,transparent 1px) 0 0/24px 24px}</style>
<div class="dots"></div><div class="t"><h1>${esc(C.tagline)}</h1>
<p><span class="g">●</span> UK VENTURE STUDIO</p></div>` },
];

(async () => {
  const browser = await chromium.launch();
  for (const s of shots) {
    const page = await browser.newPage({ viewport: { width: s.w, height: s.h }, deviceScaleFactor: 1 });
    await page.setContent(`<!doctype html><html><head><meta charset="utf-8"></head><body>${s.html}</body></html>`);
    await page.evaluate(() => document.fonts.ready);
    const over = await page.evaluate(() => document.documentElement.scrollHeight > innerHeight || document.documentElement.scrollWidth > innerWidth);
    if (over) { console.error(`${s.file}: the words do not fit`); process.exitCode = 1; }
    if (s.clear) await page.addStyleTag({ content: 'html,body{background:transparent!important}' });
    await page.screenshot({ path: path.join(s.out || dir, s.file), type: 'png', omitBackground: !!s.clear });
    await page.close();
    console.log('Made', s.file);
  }
  await browser.close();
})();
