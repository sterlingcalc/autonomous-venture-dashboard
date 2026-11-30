// Checks the PIN lock and "Admin & Users" in a phone-sized test browser, with the live site and
// the mailbox faked, so nothing real is changed and no note is posted. It needs Playwright, which
// the cloud workspace has:   NODE_PATH=$(npm root -g) node tools/profiles.browser-check.cjs
// Run it after changing profiles.js, mailbox.js or the Admin & Users part of index.html.
// Every PIN below is made up for the check.
const { chromium } = require('playwright');
const fs = require('fs'), path = require('path');
const ROOT = path.resolve(__dirname, '..');
const MB = require(path.join(ROOT, 'mailbox.js'));
const LIVE = 'https://sterlingcalc.github.io/autonomous-venture-dashboard/';
const types = { '.html': 'text/html', '.js': 'application/javascript', '.json': 'application/json', '.png': 'image/png', '.svg': 'image/svg+xml', '.webmanifest': 'application/manifest+json' };
let pass = 0, fail = 0;
const check = (name, ok) => { ok ? pass++ : fail++; console.log((ok ? 'ok   ' : 'FAIL ') + name); };

async function world(browser, { ntfy = 'up', storage } = {}) {
  const w = { mailbox: [], ntfy, users: fs.readFileSync(path.join(ROOT, 'users.json'), 'utf8'), posts: 0 };
  const ctx = await browser.newContext({ viewport: { width: 390, height: 844 }, storageState: storage });
  await ctx.route('**/*', async (route) => {
    const url = new URL(route.request().url());
    if (url.hostname === 'ntfy.sh') {
      if (w.ntfy === 'down') return route.abort();
      if (route.request().method() === 'POST') { w.posts++; w.mailbox.push(route.request().postData()); return route.fulfill({ status: 200, body: '{}', headers: { 'access-control-allow-origin': '*' } }); }
      return route.fulfill({ status: 200, headers: { 'access-control-allow-origin': '*' }, body: w.mailbox.map(m => JSON.stringify({ event: 'message', message: m })).join('\n') + '\n' });
    }
    if (url.href.startsWith(LIVE)) {
      const p = url.pathname.replace('/autonomous-venture-dashboard/', '') || 'index.html';
      if (p === 'users.json') return route.fulfill({ status: 200, body: w.users, headers: { 'content-type': 'application/json' } });
      if (p === 'sw.js') return route.fulfill({ status: 404, body: 'no' });
      const f = path.join(ROOT, p);
      if (!fs.existsSync(f)) return route.fulfill({ status: 404, body: 'no' });
      return route.fulfill({ status: 200, body: fs.readFileSync(f), headers: { 'content-type': types[path.extname(f)] || 'text/plain' } });
    }
    return route.abort();
  });
  const page = await ctx.newPage();
  page.on('pageerror', e => { console.log('page error:', e.message); fail++; });
  w.ctx = ctx; w.page = page;
  w.locked = () => page.evaluate(() => document.body.classList.contains('locked'));
  w.enter = async (pin) => { for (const d of pin) await page.click(`#pin-keys [data-key="${d}"]`); await page.waitForTimeout(350); };
  w.open = async () => { await page.goto(LIVE); await page.waitForSelector('#lock-tiles [data-user="admin"]'); };
  w.tryPin = async (pin) => {
    if (!(await w.locked())) await page.evaluate(() => document.getElementById('lock-now').click());
    await page.waitForSelector('#lock-tiles [data-user="admin"]');
    if (await page.isVisible('#lock-tiles [data-user="admin"]')) await page.click('#lock-tiles [data-user="admin"]');
    await w.enter(pin);
    return !(await w.locked());
  };
  w.admin = () => page.evaluate(() => document.getElementById('open-admin').click());
  w.press = (id) => page.evaluate((id) => document.getElementById(id).click(), id);
  w.sync = async () => { await page.evaluate(() => window.VentureProfiles.sync()); await page.waitForTimeout(300); };
  // What the workflow does: apply the mailbox to users.json.
  w.workflow = () => {
    const r = MB.applyCommands({ users: JSON.parse(w.users) }, w.mailbox, Date.now());
    w.users = JSON.stringify({ ...r.state.users });
    return r.applied.length;
  };
  return w;
}

(async () => {
  const browser = await chromium.launch();

  // 1. The reported problem: type a new PIN, press Done without pressing Save.
  let w = await world(browser);
  await w.open();
  check('starting PIN unlocks', await w.tryPin('0000'));
  await w.admin();
  await w.page.fill('#u-admin-pin', '4821');
  await w.press('close-admin');
  await w.page.waitForTimeout(400);
  check('Done closes the panel', !(await w.page.evaluate(() => document.getElementById('admin').hasAttribute('open'))));
  check('a "Saved" message shows: ' + await w.page.textContent('#toast'), /Saved\. Your new PIN is in use/.test(await w.page.textContent('#toast')) && await w.page.isVisible('#toast'));
  check('the change was posted to the mailbox', w.mailbox.length === 1);
  check('new PIN unlocks straight away', await w.tryPin('4821'));
  check('old PIN no longer unlocks', !(await w.tryPin('0000')));
  await w.enter('4821');
  check('workflow saves it into users.json', w.workflow() === 1 && !MB.checkPin(JSON.parse(w.users).users[0], '0000') && MB.checkPin(JSON.parse(w.users).users[0], '4821'));
  await w.sync();
  check('this phone forgets its own copy once the site has it', await w.page.evaluate(() => localStorage.getItem('vt-pending-users')) === 'null');
  check('new PIN still unlocks after the site caught up', await w.tryPin('4821'));
  // A second device with nothing saved on it picks the change up from the site.
  let w2 = await world(browser); w2.users = w.users; await w2.open();
  check('another phone: new PIN unlocks', await w2.tryPin('4821'));
  check('another phone: old PIN does not', !(await w2.tryPin('0000')));
  await w.ctx.close(); await w2.ctx.close();

  // 2. Another phone, before the workflow has saved anything: it reads the mailbox.
  w = await world(browser); await w.open(); await w.tryPin('0000'); await w.admin();
  await w.page.fill('#u-admin-pin', '7315'); await w.press('users-save'); await w.page.waitForTimeout(400);
  check('Save button message: ' + await w.page.textContent('#users-msg'), /Saved\. Your new PIN is in use on this phone now\. Other phones/.test(await w.page.textContent('#users-msg')));
  w2 = await world(browser); w2.mailbox = w.mailbox; await w2.open();
  check('another phone gets it from the mailbox within its next check', await w2.tryPin('7315'));
  await w2.ctx.close();

  // 3. The mailbox loses the note before the workflow saved it (it only keeps notes for 12 hours).
  w.mailbox.length = 0;
  await w.page.evaluate(() => localStorage.setItem('vt-outbox', '[]'));     // as if 13 hours had passed
  await w.page.evaluate(() => { const p = JSON.parse(localStorage.getItem('vt-pending-users')); p.tried = 0; localStorage.setItem('vt-pending-users', JSON.stringify(p)); });
  await w.page.reload(); await w.page.waitForTimeout(1200);
  check('after a reload with the note gone, the new PIN still unlocks', await w.tryPin('7315'));
  check('and the old one does not', !(await w.tryPin('0000')));
  await w.enter('7315');
  await w.sync(); await w.sync();
  check('the phone posted the change again, once', w.mailbox.length === 1);
  check('the workflow accepts the re-sent note', w.workflow() === 1 && MB.checkPin(JSON.parse(w.users).users[0], '7315'));
  await w.sync();
  check('own copy dropped once saved', await w.page.evaluate(() => localStorage.getItem('vt-pending-users')) === 'null');
  check('still unlocks with the new PIN', await w.tryPin('7315'));
  await w.ctx.close();

  // 4. No signal when saving: works on this phone, sent later.
  w = await world(browser, { ntfy: 'down' }); await w.open(); await w.tryPin('0000'); await w.admin();
  await w.page.fill('#u-admin-pin', '2468'); await w.press('users-save'); await w.page.waitForTimeout(500);
  check('no-signal message: ' + await w.page.textContent('#users-msg'), /no signal/.test(await w.page.textContent('#users-msg')));
  await w.page.reload(); await w.page.waitForTimeout(800);
  check('new PIN unlocks with no signal, after a reload', await w.tryPin('2468'));
  w.ntfy = 'up'; await w.sync(); await w.sync();
  check('sent once the signal is back, only once', w.mailbox.length === 1 && w.workflow() === 1);
  await w.ctx.close();

  // 5. Someone else changes the profiles later: their change wins and this phone lets go of its copy.
  w = await world(browser); await w.open(); await w.tryPin('0000'); await w.admin();
  await w.page.fill('#u-admin-pin', '1111'); await w.press('users-save'); await w.page.waitForTimeout(300);
  const doc = JSON.parse(w.users); const fresh = MB.newPin('9999');
  doc.users[0] = { ...doc.users[0], ...fresh }; doc.updated = new Date(Date.now() + 5000).toISOString();
  w.users = JSON.stringify(doc); w.mailbox.length = 0;
  await w.sync();
  check('a later reset on the site wins over the copy kept on the phone', await w.tryPin('9999'));
  await w.ctx.close();

  // 6. Things that must not save by accident.
  w = await world(browser); await w.open(); await w.tryPin('0000'); await w.admin();
  await w.press('close-admin'); await w.page.waitForTimeout(200);
  check('Done with nothing typed just closes and posts nothing', w.mailbox.length === 0 && !(await w.page.evaluate(() => document.getElementById('admin').hasAttribute('open'))));
  await w.admin(); await w.page.fill('#u-admin-pin', '12'); await w.press('close-admin'); await w.page.waitForTimeout(200);
  check('a 2-digit PIN keeps the panel open: ' + await w.page.textContent('#users-msg'), w.mailbox.length === 0 && await w.page.evaluate(() => document.getElementById('admin').hasAttribute('open')));
  await w.page.fill('#u-admin-pin', ''); await w.page.fill('#new-name', 'Sam'); await w.press('close-admin'); await w.page.waitForTimeout(200);
  check('a half-added user keeps the panel open: ' + await w.page.textContent('#add-msg'), w.mailbox.length === 0 && await w.page.evaluate(() => document.getElementById('admin').hasAttribute('open')));
  await w.page.fill('#new-pin', '5555'); await w.press('user-add'); await w.page.waitForTimeout(300);
  check('adding a user still works: ' + await w.page.textContent('#add-msg'), w.mailbox.length === 1 && /Sam has been added/.test(await w.page.textContent('#add-msg')));
  await w.page.fill('#u-admin-pin', '3141'); await w.page.press('#u-admin-pin', 'Enter'); await w.page.waitForTimeout(300);
  check('Enter on the keyboard saves', w.mailbox.length === 2 && /Saved/.test(await w.page.textContent('#users-msg')));
  await w.press('close-admin');
  check('PIN set with Enter unlocks', await w.tryPin('3141'));
  check('workflow applies both notes in order', w.workflow() === 2 && JSON.parse(w.users).users.length === 3);
  await w.ctx.close();

  await browser.close();
  console.log(`\n${pass} passed, ${fail} failed`);
  process.exit(fail ? 1 : 0);
})();
