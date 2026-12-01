// Makes the picture that shows when a link to a lab website is shared (Facebook, LinkedIn, WhatsApp and so on).
// One 1200 by 630 picture for each site, saved as sites/<site>/share.png. Each build script points og:image at it.
//
// Run from the top of the repository:   NODE_PATH=$(npm root -g) node tools/share-pictures.cjs
// Needs the Playwright test browser that the cloud workspace already has. Nothing is sent anywhere.
//
// Keep the words plain: the site's name, what it is, and its address. No claims, prices or promises.
// If a site's name, colour or address changes, change it here and run this again.
const { chromium } = require('playwright');
const path = require('path');

const SITES = [
  { id: 'fair-notice', first: 'Fair', second: 'Notice', brand: '#0f6b4f',
    big: 'Check a renting notice in England, free',
    small: 'Plain-English checkers and guides for landlords and tenants',
    address: 'fairnoticecheck.co.uk' },
  { id: 'job-rights-check', first: 'Job Rights', second: 'Check', brand: '#1d4ed8',
    big: 'Check your job rights, free',
    small: 'Plain-English checkers and guides for workers and small employers in England, Scotland and Wales',
    address: 'jobrightscheck.co.uk' },
  { id: 'host-rules-check', first: 'Host Rules', second: 'Check', brand: '#0f766e',
    big: 'Does my place charge a visitor levy?',
    small: 'Free plain-English guides for people who let holiday accommodation in the UK',
    address: '' },
];
const esc = s => String(s).replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));

function html(s) {
  return `<!doctype html><html><head><meta charset="utf-8"><style>
*{box-sizing:border-box;margin:0;padding:0}
body{width:1200px;height:630px;background:#f6f7f4;font-family:Inter,"DejaVu Sans",Arial,sans-serif;color:#17211c;display:flex}
.bar{width:28px;background:${s.brand}}
.in{flex:1;padding:64px 76px 60px 64px;display:flex;flex-direction:column}
.logo{font-size:46px;font-weight:800;letter-spacing:-.5px}
.logo span{color:${s.brand}}
.big{font-size:84px;line-height:1.08;font-weight:800;letter-spacing:-2px;margin-top:auto}
.small{font-size:36px;line-height:1.3;color:#55635b;margin-top:26px}
.addr{font-size:34px;font-weight:700;color:${s.brand};margin-top:auto}
</style></head><body><div class="bar"></div><div class="in">
<div class="logo">${esc(s.first)} <span>${esc(s.second)}</span></div>
<div class="big">${esc(s.big)}</div>
<div class="small">${esc(s.small)}</div>
<div class="addr">${esc(s.address)}</div>
</div></body></html>`;
}

(async () => {
  const browser = await chromium.launch();
  const page = await browser.newPage({ viewport: { width: 1200, height: 630 }, deviceScaleFactor: 1 });
  for (const s of SITES) {
    await page.setContent(html(s));
    await page.evaluate(() => document.fonts.ready);
    const out = path.join(__dirname, '..', 'sites', s.id, 'share.png');
    await page.screenshot({ path: out, type: 'png' });
    const over = await page.evaluate(() => document.body.scrollHeight > 630 || document.body.scrollWidth > 1200);
    console.log(s.id + ': saved share.png' + (over ? '  (WARNING: the words do not fit)' : ''));
  }
  await browser.close();
})();
