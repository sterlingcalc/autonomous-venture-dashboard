// Checks the PIN lock, "Admin & Users", "Mark as done" and the two top-bar buttons in a phone-sized test browser, with the
// live site and the mailbox faked, so nothing real is changed and no note is posted. The profiles
// and the "needs you" items are made up here too, so the check does not depend on the real ones. It needs Playwright, which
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

// Every pretend phone starts from the same saved profiles, as real phones do.
const ADMIN_0000 = { id: 'admin', name: 'Tom', role: 'admin', ...MB.newPin('0000') };

async function world(browser, { ntfy = 'up', storage } = {}) {
  // A made-up admin whose PIN is 0000, and two made-up "needs you" items.
  const data = JSON.parse(fs.readFileSync(path.join(ROOT, 'data.json'), 'utf8'));
  data.needs_input = [
    { id: 'buy-test-address', title: 'Buy the test address', detail: 'Made up for the check.', link: 'https://example.com/', done_asks: 'What did you pay?' },
    { title: 'An older item with no id', detail: 'Also made up.' },
  ];
  const w = {
    mailbox: [], ntfy, posts: 0,
    users: JSON.stringify({ updated: '2026-01-01T00:00:00Z', mailbox: 'vt-mail-check0000', users: [ADMIN_0000] }),
    data: JSON.stringify(data), tasks: JSON.stringify({ updated: '', done: [] }), hq: JSON.stringify({ needs_input: data.needs_input, owner_replies: [] }),
  };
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
      if (p === 'data.json') return route.fulfill({ status: 200, body: w.data, headers: { 'content-type': 'application/json' } });
      if (p === 'tasks.json') return route.fulfill({ status: 200, body: w.tasks, headers: { 'content-type': 'application/json' } });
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
  // What the workflow does: apply the mailbox to users.json and tasks.json, then pass "done" marks on.
  w.workflow = async () => {
    const r = MB.applyCommands({ users: JSON.parse(w.users), tasks: JSON.parse(w.tasks) }, w.mailbox, Date.now());
    w.users = JSON.stringify({ ...r.state.users });
    w.tasks = JSON.stringify({ ...r.state.tasks });
    const { recordDone } = await import(path.join(ROOT, 'tools', 'notify.mjs'));
    const d = recordDone({ tasksText: w.tasks, hqText: w.hq, dataText: w.data, nowIso: new Date().toISOString() });
    if (d.files['tasks.json']) w.tasks = d.files['tasks.json'];
    if (d.files['hq-state.json']) w.hq = d.files['hq-state.json'];
    if (d.files['data.json']) w.data = d.files['data.json'];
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
  // Pasting a topic name into a box that already holds it must not give the name twice over
  // (30 Nov 2026: that sent every automatic alert to a topic the owner's phone did not follow).
  const pasted = await w.page.evaluate(() => {
    const box = document.getElementById('ntfy-topic');
    document.getElementById('topic-suggest').click();
    const name = box.value;
    const data = new DataTransfer(); data.setData('text', ' ' + name + '\n');
    const e = new ClipboardEvent('paste', { clipboardData: data, bubbles: true, cancelable: true });
    const untouched = box.dispatchEvent(e);
    const result = { name, after: box.value, stopped: !untouched };
    box.value = '';
    return result;
  });
  check('a random topic name is made', /^venture-[0-9a-f]{20}$/.test(pasted.name));
  check('pasting the topic name again replaces it, it is not doubled', pasted.stopped && pasted.after === pasted.name);
  await w.page.fill('#u-admin-pin', '4821');
  await w.press('close-admin');
  await w.page.waitForTimeout(400);
  check('Done closes the panel', !(await w.page.evaluate(() => document.getElementById('admin').hasAttribute('open'))));
  check('a "Saved" message shows: ' + await w.page.textContent('#toast'), /Saved\. Your new PIN is in use/.test(await w.page.textContent('#toast')) && await w.page.isVisible('#toast'));
  check('the change was posted to the mailbox', w.mailbox.length === 1);
  check('new PIN unlocks straight away', await w.tryPin('4821'));
  check('old PIN no longer unlocks', !(await w.tryPin('0000')));
  await w.enter('4821');
  check('workflow saves it into users.json', (await w.workflow()) === 1 && !MB.checkPin(JSON.parse(w.users).users[0], '0000') && MB.checkPin(JSON.parse(w.users).users[0], '4821'));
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
  check('the workflow accepts the re-sent note', (await w.workflow()) === 1 && MB.checkPin(JSON.parse(w.users).users[0], '7315'));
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
  check('sent once the signal is back, only once', w.mailbox.length === 1 && (await w.workflow()) === 1);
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
  check('workflow applies both notes in order', (await w.workflow()) === 2 && JSON.parse(w.users).users.length === 2);
  await w.ctx.close();

  // 7. "Mark as done" on a "needs you" item.
  const waiting = (x) => x.page.locator('#needs-list [data-done]').count();
  const boxOpen = (x) => x.page.evaluate(() => document.getElementById('done-box').hasAttribute('open'));
  w = await world(browser); await w.open(); await w.tryPin('0000'); await w.page.waitForSelector('#needs-list [data-done]');
  check('each waiting item has a "Mark as done" button', await waiting(w) === 2 && await w.page.isVisible('#needs-list [data-done="0"]'));
  await w.page.click('#needs-list [data-done="0"]');
  check('the pop-up names the item and asks what the lab wanted to know', await boxOpen(w) && await w.page.textContent('#done-what') === 'Buy the test address' && await w.page.textContent('#done-note-label') === 'What did you pay?');
  await w.press('done-no'); await w.page.waitForTimeout(200);
  check('"Not yet" closes the pop-up and changes nothing', !(await boxOpen(w)) && await waiting(w) === 2 && w.mailbox.length === 0);
  await w.page.click('#needs-list [data-done="0"]');
  await w.page.fill('#done-note', 'Paid £4.20 with card 4242 4242 4242 4242');
  await w.press('done-yes'); await w.page.waitForTimeout(400);
  check('"Yes, it\'s done" closes the pop-up with a message: ' + await w.page.textContent('#toast'), !(await boxOpen(w)) && /Marked as done/.test(await w.page.textContent('#toast')) && await w.page.isVisible('#toast'));
  check('the item leaves the waiting list at once', await waiting(w) === 1);
  let marks = await w.page.textContent('#done-marks');
  check('it shows under "Marked as done" with the note, and the card number is taken out: ' + marks, /Buy the test address/.test(marks) && /Paid £4\.20 with card \[removed\]/.test(marks) && !/4242/.test(marks) && /next run/.test(marks));
  check('one note was posted to the mailbox', w.mailbox.length === 1);
  await w.press('open-alerts'); await w.page.waitForTimeout(200);
  check('the bell only lists what is still waiting, with its own button', await w.page.locator('#alerts-list [data-done]').count() === 1);
  await w.page.click('#alerts-list [data-done]'); await w.page.waitForTimeout(200);
  check('the button in the bell opens the same pop-up, for an older item with no id', await boxOpen(w) && await w.page.textContent('#done-what') === 'An older item with no id' && /leave this empty/.test(await w.page.textContent('#done-note-label')));
  await w.press('done-no');
  await w.page.reload(); await w.page.waitForSelector('#needs-list [data-done]');
  check('still marked as done after the screen reloads', await waiting(w) === 1);
  w2 = await world(browser); w2.mailbox = w.mailbox; await w2.open(); await w2.tryPin('0000'); await w2.page.waitForSelector('#needs-list [data-done]');
  check('another phone sees it as done from the mailbox', await waiting(w2) === 1);
  await w2.ctx.close();
  // The mailbox loses the note before the workflow has saved it: the phone posts the same note again.
  const firstNote = w.mailbox[0];
  w.mailbox.length = 0;
  await w.page.evaluate(() => { const o = JSON.parse(localStorage.getItem('vt-outbox')); o.forEach(x => { x.t -= 10 * 60 * 1000; }); localStorage.setItem('vt-outbox', JSON.stringify(o)); });
  await w.page.reload(); await w.page.waitForSelector('#needs-list [data-done]'); await w.sync(); await w.sync();
  check('a lost "done" note is posted again, once, unchanged', w.mailbox.length === 1 && w.mailbox[0] === firstNote);
  check('the workflow saves the mark', (await w.workflow()) === 1 && JSON.parse(w.tasks).done.length === 1 && !!JSON.parse(w.tasks).done[0].recorded);
  const hq = JSON.parse(w.hq), reply = hq.owner_replies[0] || {};
  check('the workflow takes the item off both lists', hq.needs_input.length === 1 && JSON.parse(w.data).needs_input.length === 1 && JSON.parse(w.data).needs_input[0].title === 'An older item with no id');
  check('and tells the lab under owner_replies: ' + reply.answer, hq.owner_replies.length === 1 && reply.about === 'buy-test-address' && reply.from === 'app' && reply.acted_on === false && /Paid £4\.20 with card \[removed\]/.test(reply.answer));
  check('a second workflow run changes nothing', (await w.workflow()) === 0 && JSON.parse(w.hq).owner_replies.length === 1);
  await w.page.reload(); await w.page.waitForSelector('#needs-list [data-done]'); await w.sync();
  marks = await w.page.textContent('#done-marks');
  check('afterwards the phone shows one item waiting and the mark as passed on: ' + marks, await waiting(w) === 1 && /Passed on to the lab/.test(marks));
  await w.ctx.close();

  // 8. Marking as done with no signal: done on this phone, sent later.
  w = await world(browser, { ntfy: 'down' }); await w.open(); await w.tryPin('0000'); await w.page.waitForSelector('#needs-list [data-done]');
  await w.page.click('#needs-list [data-done="1"]'); await w.page.fill('#done-note', ''); await w.page.press('#done-note', 'Enter'); await w.page.waitForTimeout(500);
  check('no-signal message: ' + await w.page.textContent('#toast'), /on this phone/.test(await w.page.textContent('#toast')) && await waiting(w) === 1);
  await w.page.reload(); await w.page.waitForSelector('#needs-list [data-done]');
  check('still done after a reload with no signal', await waiting(w) === 1);
  w.ntfy = 'up'; await w.sync(); await w.sync();
  check('sent once the signal is back, only once', w.mailbox.length === 1 && (await w.workflow()) === 1 && JSON.parse(w.data).needs_input.length === 1);
  await w.ctx.close();

  // 9. "Open in Claude" and "Copy Status Summary" in the top bar (admin only).
  w = await world(browser); await w.ctx.grantPermissions(['clipboard-read', 'clipboard-write']);
  await w.open(); await w.tryPin('0000'); await w.page.waitForSelector('#needs-list [data-done]');
  const claude = await w.page.evaluate(() => { const a = document.getElementById('open-claude'); return { href: a.href, target: a.target, rel: a.rel }; });
  check('"Open in Claude" opens the project chat in a new tab', await w.page.isVisible('#open-claude') && /^https:\/\/claude\.ai\/code\/project\/chan_[A-Za-z0-9]+$/.test(claude.href) && claude.target === '_blank' && claude.rel === 'noopener noreferrer');
  const row = await w.page.evaluate(() => { const r = (id) => document.getElementById(id).getBoundingClientRect(); return { a: r('open-claude'), b: r('copy-summary'), wide: document.documentElement.scrollWidth, screen: window.innerWidth }; });
  check('both buttons fit side by side on a phone', Math.abs(row.a.top - row.b.top) < 2 && row.b.right <= row.screen && row.wide <= row.screen);
  await w.page.click('#copy-summary'); await w.page.waitForTimeout(300);
  const summary = await w.page.evaluate(() => navigator.clipboard.readText());
  check('"Copy Status Summary" copies the money, sites, page views and waiting items',
    /^VENTURE LAB STATUS SUMMARY/.test(summary) && /Total profit: /.test(summary) && /LAB CAPITAL/.test(summary) && /LIVE SITES \(/.test(summary) &&
    /PAGE VIEWS \(pages opened, not people\)/.test(summary) && /WAITING ON ME \(2\)\n- Buy the test address: Made up for the check\./.test(summary) && /estimates for budgeting only/.test(summary));
  check('the summary holds no email address', !/@/.test(summary));
  check('the button says it worked: ' + await w.page.textContent('#toast'), /Copied/.test(await w.page.textContent('#copy-summary')) && /Status summary copied/.test(await w.page.textContent('#toast')));
  await w.page.evaluate(() => { navigator.clipboard.writeText = () => Promise.reject(new Error('refused')); document.execCommand = () => false; });
  await w.page.click('#copy-summary'); await w.page.waitForTimeout(300);
  check('if the phone refuses to copy, the text is shown to copy by hand', await w.page.evaluate(() => document.getElementById('summary-box').hasAttribute('open') && /^VENTURE LAB STATUS SUMMARY/.test(document.getElementById('summary-text').value)));
  await w.ctx.close();
  w = await world(browser);
  w.users = JSON.stringify({ updated: '2026-01-01T00:00:00Z', mailbox: 'vt-mail-check0000', users: [ADMIN_0000, { id: 'user1', name: 'Sam', role: 'standard', ...MB.newPin('1111') }] });
  await w.open(); await w.page.click('#lock-tiles [data-user="user1"]'); await w.enter('1111');
  check('a standard user does not see either button', !(await w.locked()) && !(await w.page.isVisible('#open-claude')) && !(await w.page.isVisible('#copy-summary')));
  await w.ctx.close();

  await browser.close();
  console.log(`\n${pass} passed, ${fail} failed`);
  process.exit(fail ? 1 : 0);
})();
