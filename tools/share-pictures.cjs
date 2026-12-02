// Makes the picture that shows when a link to a lab website is shared (Facebook, LinkedIn, WhatsApp and so on).
// One 1200 by 630 picture for each site, saved as sites/<site>/share.png. Each build script points og:image at it.
// It also makes a square logo for each site, sites/<site>/logo-square.png, for the profile picture of a social media page.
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
  { id: 'venue-duty-check', first: 'Venue Duty', second: 'Check', brand: '#7c2d12',
    big: "Does Martyn's Law cover my venue?",
    small: 'A free plain-English checker for halls, churches, clubs, pubs and other venues in the UK',
    address: '' },
  { id: 'life-uk-coach', first: 'Life UK', second: 'Coach', brand: '#1d3a8a',
    big: 'Life in the UK test practice, free',
    small: 'Full practice tests with a plain-English explanation for every answer. Independent, not official',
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
  // A square logo for each site (400 by 400), for the profile picture of a social media page: sites/<site>/logo-square.png.
  const sq = await browser.newPage({ viewport: { width: 400, height: 400 }, deviceScaleFactor: 1 });
  for (const s of SITES) {
    await sq.setContent(`<!doctype html><html><head><meta charset="utf-8"><style>
*{box-sizing:border-box;margin:0;padding:0}
body{width:400px;height:400px;background:${s.brand};color:#fff;font-family:Inter,"DejaVu Sans",Arial,sans-serif;display:flex;flex-direction:column;justify-content:center;padding:0 44px}
div{font-size:${s.first.length > 6 ? 62 : 84}px;line-height:1.08;font-weight:800;letter-spacing:-1.5px}
.b{opacity:.82}
</style></head><body>${s.first.split(' ').map(w => '<div>' + esc(w) + '</div>').join('')}<div class="b">${esc(s.second)}</div></body></html>`);
    await sq.evaluate(() => document.fonts.ready);
    await sq.screenshot({ path: path.join(__dirname, '..', 'sites', s.id, 'logo-square.png'), type: 'png' });
    console.log(s.id + ': saved logo-square.png');
  }
  await browser.close();
})();
