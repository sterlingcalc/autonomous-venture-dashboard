// Walks the path a buyer takes on each lab website, from outside, in a phone-sized test browser, and says in
// plain English whether every step works: the sales page, the buy buttons, the free sample, the locked files,
// the download page, and the Stripe payment page behind the pay link.
//
// It never types anything, never presses a pay button and buys nothing. It adds nothing to the page view or
// button press counters, because those skip test browsers.
//
// Run by .github/workflows/check-buying-path.yml (see CLAUDE.md, "Checking the buying path").
// By hand on a machine with Playwright:  NODE_PATH=$(npm root -g) node tools/buying-path.check.cjs
// To try it against a copy of the sites served from this folder (python3 -m http.server 8765 in sites/):
//   LOCAL_SITES=http://localhost:8765 NODE_PATH=$(npm root -g) node tools/buying-path.check.cjs
// With LOCAL_SITES set the payment page is not opened.
const fs = require('fs');
const path = require('path');
const { chromium, devices } = require('playwright');

const here = (f) => JSON.parse(fs.readFileSync(path.join(__dirname, f), 'utf8'));
const shop = here('shop.config.json');
const views = here('page-views.config.json');
const LOCAL = (process.env.LOCAL_SITES || '').replace(/\/+$/, '');

const price = (p) => '£' + (Number.isInteger(p) ? String(p) : p.toFixed(2));
const lines = [];
let failed = 0;
function say(ok, text) {
  if (!ok) failed += 1;
  const line = (ok ? 'OK    ' : 'WRONG ') + text;
  lines.push(line);
  console.log(line);
}
function note(text) { lines.push('      ' + text); console.log('      ' + text); }

// Words a payment page shows when it cannot take a payment.
const BROKEN = /no longer active|not active|isn't available|is not available|unavailable|something went wrong|page not found|does not exist|expired|cannot accept|can't accept|deactivated/i;

async function fetchSize(ctx, url) {
  try {
    const r = await ctx.request.get(url, { timeout: 30000 });
    return { status: r.status(), bytes: (await r.body()).length };
  } catch (err) {
    return { status: 0, bytes: 0, error: String(err.message || err).split('\n')[0] };
  }
}

// A business whose pack is not in tools/shop.config.json (Life UK Coach) is listed in
// tools/page-views.config.json with "sales_page" and "pack_settings". Its buyer opens the pack on a page
// (open/) instead of downloading files, so it has no free sample and no page pictures to check.
const SHARED = 'https://sterlingcalc.github.io/autonomous-venture-dashboard/sites/';
function otherPacks() {
  const out = {};
  for (const [site, v] of Object.entries(views.sites || {})) {
    if (shop[site] || !v.sales_page || !v.pack_settings) continue;
    const c = here(path.basename(v.pack_settings));
    const files = Object.values((c.pack || {}).files || {}).map((f) => f.file).filter(Boolean);
    out[site] = { name: c.name, price_gbp: c.price_gbp, pay_link: c.pay_link, folder: v.sales_page, opens_on_page: true, locked: files };
  }
  return out;
}

async function checkSite(browser, site, c) {
  const address = LOCAL ? `${LOCAL}/${site}/` : ((views.sites[site] || {}).address || (c.opens_on_page ? SHARED + site + '/' : ''));
  console.log(`\n== ${c.name} (${site})`);
  lines.push('', `${c.name}`);
  if (!c.pay_link) { note('Not on sale yet (no pay link in tools/shop.config.json), so there is nothing to check.'); return; }
  if (!address) { say(false, 'No address for this site in tools/page-views.config.json.'); return; }
  const sales = address + c.folder + '/';
  const ctx = await browser.newContext({ ...devices['iPhone 13'] });
  const page = await ctx.newPage();
  try {
    // 1. The sales page.
    let status = 0;
    try { const r = await page.goto(sales, { timeout: 45000, waitUntil: 'load' }); status = r ? r.status() : 0; } catch (err) { status = 0; }
    say(status === 200, `Sales page opens: ${sales}` + (status === 200 ? '' : ` (reply ${status || 'none'})`));
    if (status !== 200) return;

    // 2. The buy buttons.
    const buys = await page.$$eval('a.buy[data-count="buy"]', (as) => as.map((a) => ({ href: a.href, text: a.textContent.trim(), seen: !!(a.offsetWidth && a.offsetHeight) })));
    say(buys.length >= 1 && buys.every((b) => b.seen), `Buy buttons on the page: ${buys.length}`);
    say(buys.length >= 1 && buys.every((b) => b.href === c.pay_link), 'Every buy button goes to the pay link in the settings');
    say(buys.length >= 1 && buys.every((b) => b.text.includes(price(c.price_gbp))), `Every buy button shows the price ${price(c.price_gbp)}`);
    const wide = await page.evaluate(() => document.documentElement.scrollWidth > window.innerWidth + 1);
    say(!wide, 'The page fits a phone screen with no sideways scrolling');

    // 3. The free sample.
    if (c.sample) {
      for (const kind of ['docx', 'pdf']) {
        const f = c.sample[kind];
        const got = await fetchSize(ctx, sales + f.file);
        say(got.status === 200 && got.bytes === f.bytes, `Free sample (${kind === 'docx' ? 'Word' : 'PDF'}) downloads, ${got.bytes} bytes` + (got.status === 200 && got.bytes === f.bytes ? '' : ` (reply ${got.status}, expected ${f.bytes} bytes)`));
      }
      const links = await page.$$eval('a.try[data-count="sample"]', (as) => as.length);
      say(links === 2, `Free sample buttons on the page: ${links}`);
    }

    if (c.opens_on_page) {
      // 4 to 6 for a pack that opens on a page: the locked files are on the site, and the page that opens
      // them stays shut with no key and with a wrong key.
      const open = sales + 'open/';
      for (const f of c.locked) {
        const got = await fetchSize(ctx, new URL(f, open).href);
        say(got.status === 200 && got.bytes > 1000, `Locked file is on the site: ${f.split('/').pop()}` + (got.status === 200 && got.bytes > 1000 ? '' : ` (reply ${got.status}, ${got.bytes} bytes)`));
      }
      say(c.locked.length >= 1, `Locked files listed in the settings: ${c.locked.length}`);
      await page.goto(open, { timeout: 45000, waitUntil: 'load' });
      await page.waitForTimeout(1500);
      let shown = await page.innerText('body');
      say(/This page opens after you pay/.test(shown) && !/Your Pass Pack is open/.test(shown), 'The page that opens the pack stays shut with no key and says it opens after paying');
      await page.goto(open + '?k=' + '0'.repeat(64), { timeout: 45000, waitUntil: 'load' });
      try { await page.waitForFunction(() => /did not open|Pass Pack is open|did not load/.test(document.body.innerText), null, { timeout: 30000 }); } catch (err) { /* said below */ }
      shown = await page.innerText('body');
      say(/This link did not open the pack/.test(shown) && !/Your Pass Pack is open/.test(shown), 'The page that opens the pack stays shut with a wrong key');
    } else {
    // 4. The three page pictures.
    const pics = await page.$$eval('.previews img', (is) => is.map((i) => i.getAttribute('src')));
    let picsOk = pics.length >= 3;
    for (const src of pics) { const got = await fetchSize(ctx, sales + src); if (got.status !== 200 || got.bytes < 1000) picsOk = false; }
    say(picsOk, `Pictures of the pages load: ${pics.length}`);

    // 5. The locked files a buyer downloads. Locked copies are a little bigger than the real file.
    for (const d of c.downloads || []) {
      const got = await fetchSize(ctx, sales + d.file);
      say(got.status === 200 && got.bytes >= d.bytes, `Locked file is on the site for "${d.label}"` + (got.status === 200 && got.bytes >= d.bytes ? '' : ` (reply ${got.status}, ${got.bytes} bytes, expected at least ${d.bytes})`));
    }

    // 6. The download page, with no key and with a wrong key. Neither may open the files.
    const dl = sales + 'download/';
    await page.goto(dl, { timeout: 45000, waitUntil: 'load' });
    await page.waitForTimeout(1500);
    let text = await page.innerText('body');
    say(/This page opens after you pay/.test(text) && !/Your files are ready/.test(text), 'Download page with no key stays shut and says it opens after paying');
    await page.goto(dl + '?k=' + '0'.repeat(64), { timeout: 45000, waitUntil: 'load' });
    try { await page.waitForFunction(() => /did not unlock|files are ready|did not load/.test(document.body.innerText), null, { timeout: 30000 }); } catch (err) { /* said below */ }
    text = await page.innerText('body');
    say(/This link did not unlock the files/.test(text) && !/Your files are ready/.test(text), 'Download page with a wrong key stays shut');

    }

    // 7. The payment page behind the pay link. Read only: nothing is typed and nothing is pressed.
    if (LOCAL) { note('Payment page not opened (local try-out).'); return; }
    // Opened as an ordinary desktop browser set to the UK, because Stripe's page draws itself with scripts.
    const payCtx = await browser.newContext({ ...devices['Desktop Chrome'], locale: 'en-GB', timezoneId: 'Europe/London' });
    const pay = await payCtx.newPage();
    const trouble = [];
    pay.on('console', (m) => { if (m.type() === 'error' && trouble.length < 6) trouble.push('page error: ' + m.text().replace(/\S+@\S+/g, '[email left out]').slice(0, 160)); });
    pay.on('pageerror', (err) => { if (trouble.length < 6) trouble.push('script error: ' + String(err.message || err).slice(0, 160)); });
    pay.on('requestfailed', (r) => { if (trouble.length < 6) { let h = ''; try { h = new URL(r.url()).hostname; } catch (err) { /* no address */ } trouble.push('did not load: ' + h + ' (' + ((r.failure() || {}).errorText || '') + ')'); } });
    pay.on('response', (r) => { if (r.status() >= 400 && trouble.length < 6) { let h = ''; try { h = new URL(r.url()).hostname; } catch (err) { /* no address */ } trouble.push('reply ' + r.status() + ' from ' + h); } });
    let payStatus = 0;
    try { const r = await pay.goto(c.pay_link, { timeout: 60000, waitUntil: 'domcontentloaded' }); payStatus = r ? r.status() : 0; } catch (err) { payStatus = 0; }
    const want = price(c.price_gbp) + (Number.isInteger(c.price_gbp) ? '.00' : '');
    // Stripe's page does not let a waiting script run inside it, so the text is asked for from outside, once a
    // second for up to 40 seconds, until the price shows or the page says it cannot take a payment.
    let payText = '';
    for (let i = 0; i < 40; i += 1) {
      payText = (await pay.innerText('body').catch(() => '')) || '';
      if (payText.includes(want) || BROKEN.test(payText)) break;
      await pay.waitForTimeout(1000);
    }
    const host = (() => { try { return new URL(pay.url()).hostname; } catch (err) { return ''; } })();
    say(payStatus === 200 && /(^|\.)stripe\.com$/.test(host), 'Pay link opens a Stripe payment page' + (payStatus === 200 ? '' : ` (reply ${payStatus || 'none'})`));
    say(payText.includes(want), `Payment page shows the price ${want}`);
    say(payText.toLowerCase().includes(c.name.toLowerCase()), `Payment page names the product "${c.name}"`);
    const broken = BROKEN.exec(payText);
    say(!broken, 'Payment page shows no "not available" message' + (broken ? ` (it says "${broken[0]}")` : ''));
    const button = await pay.$$eval('button[type="submit"], [data-testid="hosted-payment-submit-button"]', (bs) => bs.length).catch(() => 0);
    say(button >= 1, 'Payment page has a pay button');
    if (!payText.includes(want) || button < 1) {
      // Say what the page did show, so the fault can be found from the log. Anything that looks like an email
      // address is left out, because this log is public.
      const shown = payText.replace(/\S+@\S+/g, '[email left out]').replace(/\s+/g, ' ').trim().slice(0, 500);
      note(`The payment page's title was "${(await pay.title().catch(() => '')).slice(0, 80)}" and it showed ${payText.length} characters of text` + (shown ? `, starting: ${shown}` : '.'));
      note(`Buttons on it: ${await pay.$$eval('button', (bs) => bs.map((b) => (b.innerText || b.getAttribute('aria-label') || '').trim().slice(0, 30)).filter(Boolean).slice(0, 12).join(' | ')).catch(() => '')}`);
      note(`Frames on it: ${pay.frames().map((f) => { try { return new URL(f.url()).hostname; } catch (err) { return ''; } }).filter(Boolean).join(', ')}`);
      for (const t of trouble) note(t);
      const dom = await pay.evaluate(() => {
        const b = document.body; const cs = b ? getComputedStyle(b) : null;
        const tc = b ? (b.textContent || '').replace(/<[^>]*>/g, ' ') : '';
        return { els: b ? b.querySelectorAll('*').length : 0, vis: cs ? cs.visibility + '/' + cs.display + '/' + cs.opacity : '', tc: tc.length,
          ids: b ? Array.from(b.children).map((x) => x.tagName.toLowerCase() + (x.id ? '#' + x.id : '') + '(' + x.querySelectorAll('*').length + ')').slice(0, 10).join(' ') : '',
          wd: navigator.webdriver, ua: navigator.userAgent.replace(/[0-9.]+/g, 'N') };
      }).catch(() => null);
      if (dom) note(`Inside the page: ${dom.els} parts, body shown as ${dom.vis}, ${dom.tc} characters of hidden or shown text, top parts: ${dom.ids}; test browser flag ${dom.wd}; browser ${dom.ua}`);
    }
    await payCtx.close();
  } finally {
    await ctx.close();
  }
}

(async () => {
  const packs = { ...otherPacks() };
  for (const k of Object.keys(shop)) if (!k.startsWith('_')) packs[k] = shop[k];
  const sites = Object.keys(shop).filter((k) => !k.startsWith('_')).concat(Object.keys(otherPacks()));
  const links = sites.map((s) => packs[s].pay_link).filter(Boolean);
  const browser = await chromium.launch();
  try {
    for (const site of sites) await checkSite(browser, site, packs[site]);
  } finally {
    await browser.close();
  }
  console.log('');
  lines.push('');
  say(new Set(links).size === links.length, 'Each business has its own pay link');
  const end = failed === 0
    ? 'Every step of the buying path works.'
    : `${failed} step${failed === 1 ? '' : 's'} of the buying path did not work. If adverts are running, pause them until this is put right.`;
  console.log('\n' + end);
  if (process.env.GITHUB_STEP_SUMMARY) {
    fs.appendFileSync(process.env.GITHUB_STEP_SUMMARY, `### ${end}\n\n\`\`\`\n${lines.join('\n')}\n\`\`\`\n`);
  }
  process.exit(failed === 0 ? 0 : 1);
})().catch((err) => {
  console.error('The check itself stopped: ' + String(err && err.message ? err.message : err).split('\n')[0]);
  process.exit(2);
});
