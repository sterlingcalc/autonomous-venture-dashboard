// Opens built pages from the repository folder in a test browser 390 pixels wide and says which
// do not fit a phone. Reads only. Use: node phone-check.cjs [site folder name] [--all]
// Needs Playwright (already on the cloud machines; on GitHub's machines: npx playwright install chromium).
const fs = require('fs'), path = require('path'), http = require('http');
const root = path.resolve(__dirname, '../../..');
const args = process.argv.slice(2), all = args.includes('--all'), only = args.find(a => !a.startsWith('--'));
const TYPES = { '.html': 'text/html', '.css': 'text/css', '.js': 'text/javascript', '.json': 'application/json', '.png': 'image/png', '.svg': 'image/svg+xml', '.woff2': 'font/woff2', '.xml': 'application/xml' };

function pagesOf(site) {
  const out = [], base = path.join(root, 'sites', site);
  (function walk(d) {
    for (const f of fs.readdirSync(d, { withFileTypes: true })) {
      if (f.isDirectory()) walk(path.join(d, f.name));
      else if (f.name === 'index.html') out.push('/' + path.relative(root, d).split(path.sep).join('/') + '/');
    }
  })(base);
  out.sort((a, b) => a.length - b.length);
  if (all) return out;
  const sell = out.filter(p => /pack|kit/.test(p) && !/download|open|files|sample|preview/.test(p));
  const step = Math.max(1, Math.floor(out.length / 6)), sample = out.filter((_, i) => i % step === 0);
  return [...new Set([out[0], ...sell, ...sample])].slice(0, 10);
}

(async () => {
  let chromium;
  try { ({ chromium } = require('playwright')); } catch (e) { console.log('  SKIPPED  Playwright is not installed here, so phone width was not checked.'); process.exit(0); }
  const sites = only ? [only] : fs.readdirSync(path.join(root, 'sites')).filter(s => fs.existsSync(path.join(root, 'sites', s, 'index.html')));
  const server = http.createServer((req, res) => {
    let p = decodeURIComponent(req.url.split('?')[0]); if (p.endsWith('/')) p += 'index.html';
    const file = path.join(root, p);
    if (!file.startsWith(root) || !fs.existsSync(file) || fs.statSync(file).isDirectory()) { res.writeHead(404); return res.end(); }
    res.writeHead(200, { 'content-type': TYPES[path.extname(file)] || 'application/octet-stream' }); fs.createReadStream(file).pipe(res);
  });
  await new Promise(r => server.listen(0, '127.0.0.1', r));
  const port = server.address().port;
  const browser = await chromium.launch();
  const ctx = await browser.newContext({ viewport: { width: 390, height: 844 }, deviceScaleFactor: 1, isMobile: true, hasTouch: true });
  // Nothing leaves this machine: the pages' counters and anything else outside is blocked.
  // A site with its own address names its styles by that full address, so those are answered from the folder.
  const homes = [];
  for (const s of fs.readdirSync(path.join(root, 'sites'))) {
    const map = path.join(root, 'sites', s, 'sitemap.xml');
    const m = fs.existsSync(map) && fs.readFileSync(map, 'utf8').match(/<loc>(https:\/\/[^<]+?\/)(?:[^<]*)<\/loc>/);
    if (m) homes.push([new URL(m[1]).origin + (m[1].includes('/sites/') ? '/autonomous-venture-dashboard/sites/' + s : ''), s]);
  }
  await ctx.route(u => !u.href.startsWith('http://127.0.0.1:' + port), r => {
    const u = r.request().url().split('?')[0];
    const h = homes.find(([home]) => u.startsWith(home + '/'));
    if (!h) return r.abort();
    const file = path.join(root, 'sites', h[1], decodeURIComponent(u.slice(h[0].length + 1)) || 'index.html');
    if (!file.startsWith(root) || !fs.existsSync(file) || fs.statSync(file).isDirectory()) return r.abort();
    r.fulfill({ status: 200, contentType: TYPES[path.extname(file)] || 'application/octet-stream', body: fs.readFileSync(file) });
  });
  let bad = 0, n = 0;
  for (const site of sites) {
    for (const p of pagesOf(site)) {
      const page = await ctx.newPage(); n++;
      try {
        await page.goto('http://127.0.0.1:' + port + p, { waitUntil: 'load', timeout: 20000 });
        const r = await page.evaluate(() => {
          const d = document.documentElement, w = window.innerWidth;
          const small = [...document.querySelectorAll('main a.btn, main button, a.btn, button')].filter(e => { const b = e.getBoundingClientRect(); return b.width > 0 && b.height > 0 && b.height < 24; }).length;
          // Contrast of text against the nearest solid background behind it (WCAG: 4.5 to 1, or 3 to 1 for large text).
          const rgb = (c) => { const m = c.match(/[\d.]+/g) || []; return m.length >= 3 ? { r: +m[0], g: +m[1], b: +m[2], a: m.length > 3 ? +m[3] : 1 } : null; };
          const lum = (c) => { const f = (v) => { v /= 255; return v <= 0.03928 ? v / 12.92 : Math.pow((v + 0.055) / 1.055, 2.4); }; return 0.2126 * f(c.r) + 0.7152 * f(c.g) + 0.0722 * f(c.b); };
          const back = (e) => { for (; e; e = e.parentElement) { const cs = getComputedStyle(e); if (cs.backgroundImage !== 'none') return null; const c = rgb(cs.backgroundColor); if (c && c.a === 1) return c; if (c && c.a > 0) return null; } return { r: 255, g: 255, b: 255, a: 1 }; };
          const faint = new Map();
          for (const e of document.querySelectorAll('p, li, a, h1, h2, h3, td, th, label, button, summary, span')) {
            if (![...e.childNodes].some(n => n.nodeType === 3 && n.textContent.trim().length > 2)) continue;
            const b = e.getBoundingClientRect(), cs = getComputedStyle(e); if (!b.width || !b.height || cs.visibility === 'hidden' || +cs.opacity < 1) continue;
            const fg = rgb(cs.color), bg = back(e); if (!fg || !bg || fg.a < 1) continue;   // a picture or see-through layer behind: not judged
            const l1 = lum(fg), l2 = lum(bg), ratio = (Math.max(l1, l2) + 0.05) / (Math.min(l1, l2) + 0.05);
            const size = parseFloat(cs.fontSize), large = size >= 24 || (size >= 18.66 && +cs.fontWeight >= 700);
            if (ratio < (large ? 3 : 4.5) - 0.05) { const k = cs.color + ' on ' + cs.backgroundColor; if (!faint.has(k)) faint.set(k, ratio.toFixed(1) + ' to 1, for example "' + e.textContent.trim().slice(0, 30) + '"'); }
          }
          return { over: Math.max(d.scrollWidth, document.body ? document.body.scrollWidth : 0) - w, viewport: !!document.querySelector('meta[name=viewport]'), small, faint: [...faint.values()].slice(0, 3) };
        });
        const why = [];
        if (r.over > 1) why.push('scrolls sideways by ' + r.over + ' pixels');
        if (!r.viewport) why.push('no viewport line');
        if (r.small) why.push(r.small + ' button(s) under 24 pixels tall');
        if (r.faint.length) why.push('text too faint to read easily: ' + r.faint.join('; '));
        if (why.length) { bad++; console.log('  FAIL  ' + p + ': ' + why.join(', ')); }
      } catch (e) { bad++; console.log('  FAIL  ' + p + ': would not open (' + String(e.message).split('\n')[0] + ')'); }
      await page.close();
    }
  }
  await browser.close(); server.close();
  console.log(bad ? '  ' + bad + ' of ' + n + ' pages do not fit a phone.' : '  ok    ' + n + ' pages tried at 390 pixels wide, all fit.');
  process.exit(bad ? 1 : 0);
})();
