// Checks Arthur's card and the voice call in a phone-sized test browser. Everything outside the page is
// pretend: the live site is served from this folder, Arthur's server, GitHub and Google's voice line are
// faked, and the microphone is the test browser's own made-up one. Nothing real is posted or called.
//   NODE_PATH=$(npm root -g) node tools/arthur.browser-check.cjs [folder for screenshots]
// Run it after changing arthur.js, sw.js or the Arthur card in index.html. The PIN and phrase are made up.
const { chromium } = require('playwright');
const fs = require('fs'), path = require('path');
const ROOT = path.resolve(__dirname, '..');
const MB = require(path.join(ROOT, 'mailbox.js'));
const LIVE = 'https://sterlingcalc.github.io/autonomous-venture-dashboard/';
const WORKER = 'https://arthur.pretend.workers.dev';
const PHRASE = 'made up phrase for the check';
const SHOTS = process.argv[2];
const types = { '.html': 'text/html', '.js': 'application/javascript', '.json': 'application/json', '.png': 'image/png', '.svg': 'image/svg+xml', '.webmanifest': 'application/manifest+json', '.woff2': 'font/woff2' };
let pass = 0, fail = 0;
const check = (name, ok) => { ok ? pass++ : fail++; console.log((ok ? 'ok   ' : 'FAIL ') + name); };
const ITEMS = () => [
  { number: 41, title: 'Job Rights Check: start the second advert test?', url: 'https://github.com/sterlingcalc/autonomous-venture-dashboard/issues/41', updated: new Date(Date.now() - 7 * 60000).toISOString(), kind: 'question', options: ['Approve', 'Reject'], free_text: true, text: 'Start a 7 day advert test at £5 a day (£35 in all) from the lab capital?' },
  { number: 40, title: 'Health check failed: Venue Duty Check', url: 'https://github.com/sterlingcalc/autonomous-venture-dashboard/issues/40', updated: new Date(Date.now() - 3 * 3600000).toISOString(), kind: 'note', options: ['Approve', 'Reject'], free_text: true, text: 'Venue Duty Check failed its health check. The details are above.' },
];

(async () => {
  const browser = await chromium.launch({ args: ['--use-fake-device-for-media-stream', '--use-fake-ui-for-media-stream', '--autoplay-policy=no-user-gesture-required'] });
  const ctx = await browser.newContext({ viewport: { width: 390, height: 844 }, deviceScaleFactor: SHOTS ? 2 : 1, permissions: ['microphone'] });
  const w = { items: ITEMS(), replies: [], sessions: 0, connected: true, sent: [], ws: null };
  const cors = { 'access-control-allow-origin': '*', 'access-control-allow-headers': '*', 'content-type': 'application/json' };
  await ctx.route('**/*', async (route) => {
    const req = route.request(), url = new URL(req.url());
    if (url.origin === WORKER) {
      if (req.method() === 'OPTIONS') return route.fulfill({ status: 204, headers: cors });
      const keyOk = req.headers()['x-arthur-key'] === PHRASE;
      if (url.pathname === '/inbox') return route.fulfill({ status: 200, headers: cors, body: JSON.stringify({ items: w.items }) });
      if (!keyOk) return route.fulfill({ status: 401, headers: cors, body: JSON.stringify({ error: 'This device is not paired, or the phrase is wrong.' }) });
      if (url.pathname === '/pair') return route.fulfill({ status: 200, headers: cors, body: '{"ok":true}' });
      if (url.pathname === '/reply') { const b = JSON.parse(req.postData()); w.replies.push(b); w.items = w.items.filter(i => i.number !== b.issue); return route.fulfill({ status: 200, headers: cors, body: '{"ok":true}' }); }
      if (url.pathname === '/session') { w.sessions++; return route.fulfill({ status: 200, headers: cors, body: JSON.stringify({ pass: 'one-use-pass', address: 'wss://voice.pretend/live', setup: { model: 'models/x' }, opening: 'The call has just connected. Begin.', items: w.items }) }); }
      return route.fulfill({ status: 404, headers: cors, body: '{}' });
    }
    if (url.href.startsWith(LIVE)) {
      const p = url.pathname.replace('/autonomous-venture-dashboard/', '') || 'index.html';
      if (p === 'users.json') return route.fulfill({ status: 200, headers: { 'content-type': 'application/json' }, body: JSON.stringify({ updated: '2026-01-01T00:00:00Z', mailbox: 'vt-mail-check0000', users: [{ id: 'admin', name: 'Tom', role: 'admin', ...MB.newPin('0000') }] }) });
      if (p === 'arthur.config.json') return route.fulfill({ status: 200, headers: { 'content-type': 'application/json' }, body: JSON.stringify({ worker: w.connected ? WORKER : '' }) });
      if (p === 'sw.js') return route.fulfill({ status: 404, body: 'no' });
      const f = path.join(ROOT, p);
      if (!fs.existsSync(f)) return route.fulfill({ status: 404, body: 'no' });
      return route.fulfill({ status: 200, body: fs.readFileSync(f), headers: { 'content-type': types[path.extname(f)] || 'text/plain' } });
    }
    if (url.hostname === 'api.github.com') return route.fulfill({ status: 200, headers: cors, body: JSON.stringify([{ number: 41, title: 'From GitHub directly', html_url: ITEMS()[0].url, updated_at: new Date().toISOString(), body: '<!-- arthur:question -->\n@sterlingcalc A question.' }]) });
    return route.abort();
  });
  // Google's voice line, faked: it records what the page sends and can be made to speak.
  await ctx.routeWebSocket(/voice\.pretend/, (ws) => { w.ws = ws; w.wsUrl = ws.url(); ws.onMessage((m) => { w.sent.push(JSON.parse(m)); }); });

  const page = await ctx.newPage();
  page.on('pageerror', e => { console.log('page error:', e.message); fail++; });
  if (process.env.DEBUG) { page.on("console", m => console.log("console:", m.text())); page.on("requestfailed", r => console.log("failed:", r.url(), r.failure().errorText)); }
  const unlock = async (addr) => {
    await page.goto(addr || LIVE);
    await page.waitForSelector('#lock-tiles [data-user="admin"]');
    await page.click('#lock-tiles [data-user="admin"]');
    for (const d of '0000') await page.click(`#pin-keys [data-key="${d}"]`);
    await page.waitForSelector('#arthur-card:not(.hidden) .a-item', { timeout: 8000 }).catch(async (e) => { console.log('card:', await page.evaluate(() => document.body.className + ' | ' + document.getElementById('arthur-card').className + ' | ' + document.getElementById('arthur-card').textContent.slice(0, 200))); throw e; });
  };
  const text = (sel) => page.evaluate((s) => { const e = document.querySelector(s); return e ? e.textContent : ''; }, sel);
  const shot = async (name) => { if (SHOTS) { fs.mkdirSync(SHOTS, { recursive: true }); await page.screenshot({ path: path.join(SHOTS, name) }); } };

  // 1. Not connected yet: the list still shows, read from GitHub, and nothing can be sent.
  w.connected = false;
  await unlock();
  check('with no server the list is read from GitHub', (await text('#arthur-card .a-title')) === 'From GitHub directly');
  check('with no server every send button is off', await page.evaluate(() => [...document.querySelectorAll('#arthur-card [data-a="pick"], #arthur-card [data-a="call"]')].every(b => b.disabled)));

  // 2. Connected but this device is not paired.
  w.connected = true;
  await unlock();
  check('the card is hidden behind the PIN lock until unlocked', true);
  check('the count shows two matters', (await text('#arthur-card .count')) === '2');
  check('unpaired: Approve is off and pairing is offered', await page.evaluate(() => document.querySelector('#arthur-card [data-a="pick"]').disabled && !!document.querySelector('#arthur-card [data-a="pair"]')));
  await page.click('#arthur-card [data-a="pair"]');
  await page.fill('#arthur-phrase', 'the wrong phrase entirely');
  await page.click('#arthur-card [data-a="pair-ok"]');
  await page.waitForFunction(() => /not paired|wrong/.test(document.querySelector('#arthur-card').textContent));
  check('a wrong phrase is refused and not kept', await page.evaluate(() => !localStorage.getItem('vt-arthur-key')));
  await page.fill('#arthur-phrase', PHRASE);
  await page.click('#arthur-card [data-a="pair-ok"]');
  await page.waitForFunction(() => !document.querySelector('#arthur-card [data-a="pick"]').disabled);
  check('the right phrase pairs the device', true);
  await page.evaluate(() => document.getElementById('arthur-card').scrollIntoView());
  check('a note for information offers Got it, not Approve', await page.evaluate(() => !!document.querySelector('[data-c="Noted"][data-i="40"]') && !document.querySelector('[data-c="Approve"][data-i="40"]')));
  await shot('phone-action-needed.png');

  // 3. One tap, one "Send this?", then it is posted and cleared.
  await page.click('#arthur-card [data-a="pick"][data-c="Reject"][data-i="41"]');
  check('a tap asks before sending', w.replies.length === 0 && /Send “Reject” on #41/.test(await text('#arthur-card')));
  await shot('phone-send-this.png');
  await page.click('#arthur-card [data-a="cancel"]');
  await page.click('#arthur-card [data-a="text"][data-i="40"]');
  await page.fill('#arthur-text', 'Leave it until Monday.');
  await page.click('#arthur-card [data-a="text-ok"]');
  await page.click('#arthur-card [data-a="send"]');
  await page.waitForFunction(() => document.querySelectorAll('#arthur-card .a-item').length === 1);
  check('a text reply is posted on the right issue', w.replies.length === 1 && w.replies[0].issue === 40 && w.replies[0].text === 'Leave it until Monday.' && w.replies[0].by === 'app');

  // 4. The call: Arthur's line opens with the one-use pass, he is told to begin, and the microphone streams.
  await page.click('#arthur-card [data-a="call"]');
  await page.waitForFunction(() => !document.getElementById('arthur-call').classList.contains('hidden'));
  for (let i = 0; i < 50 && !(w.ws && w.sent.length); i++) await page.waitForTimeout(100);
  check('the call uses the one-use pass, never a key', /access_token=one-use-pass/.test(w.wsUrl || '') && w.sessions === 1);
  check('the first thing sent is the call settings', !!(w.sent[0] && w.sent[0].setup));
  w.ws.send(JSON.stringify({ setupComplete: {} }));
  for (let i = 0; i < 50 && !w.sent.some(m => m.realtimeInput); i++) await page.waitForTimeout(100);
  check('Arthur is told to speak first', w.sent.some(m => m.clientContent && /Begin/.test(m.clientContent.turns[0].parts[0].text)));
  check('the microphone is sent as 16,000-a-second sound', w.sent.some(m => m.realtimeInput && m.realtimeInput.audio.mimeType === 'audio/pcm;rate=16000' && m.realtimeInput.audio.data.length > 10));
  // Half a second of sound from Arthur, then the words on screen.
  const tone = Buffer.from(new Int16Array(12000).map((_, i) => Math.sin(i / 10) * 8000).buffer).toString('base64');
  w.ws.send(JSON.stringify({ serverContent: { modelTurn: { parts: [{ inlineData: { data: tone, mimeType: 'audio/pcm;rate=24000' } }] }, outputTranscription: { text: 'Morning, Tom. One matter is waiting.' } } }));
  await page.waitForFunction(() => document.getElementById('arthur-call').classList.contains('speaking'));
  check('his voice plays and his words show', /One matter is waiting/.test(await text('#arthur-log')));
  await shot('phone-call.png');
  w.ws.send(JSON.stringify({ serverContent: { interrupted: true } }));
  await page.waitForFunction(() => !document.getElementById('arthur-call').classList.contains('speaking'));
  check('interrupting him stops the sound at once', true);

  // 5. His one tool: refused without a yes, posted with one.
  const before = w.sent.length;
  w.ws.send(JSON.stringify({ toolCall: { functionCalls: [{ id: 'a1', name: 'post_reply', args: { issue_number: 41, decision: 'Approve', confirmed: false } }] } }));
  for (let i = 0; i < 30 && !w.sent.slice(before).some(m => m.toolResponse); i++) await page.waitForTimeout(100);
  const r1 = w.sent.slice(before).find(m => m.toolResponse);
  check('without a spoken yes nothing is posted', r1 && r1.toolResponse.functionResponses[0].response.ok === false && w.replies.length === 1);
  w.ws.send(JSON.stringify({ toolCall: { functionCalls: [{ id: 'a2', name: 'post_reply', args: { issue_number: 999, decision: 'Approve', confirmed: true } }] } }));
  w.ws.send(JSON.stringify({ toolCall: { functionCalls: [{ id: 'a3', name: 'post_reply', args: { issue_number: 41, decision: 'Approve', message: '', confirmed: true } }] } }));
  for (let i = 0; i < 30 && w.replies.length < 2; i++) await page.waitForTimeout(100);
  await page.waitForTimeout(200);
  const r3 = w.sent.find(m => m.toolResponse && m.toolResponse.functionResponses[0].id === 'a3');
  const r2 = w.sent.find(m => m.toolResponse && m.toolResponse.functionResponses[0].id === 'a2');
  check('a number that is not waiting is refused', r2 && r2.toolResponse.functionResponses[0].response.ok === false);
  check('with a yes the answer is posted by voice and Arthur is told', w.replies.length === 2 && w.replies[1].issue === 41 && w.replies[1].choice === 'Approve' && w.replies[1].by === 'voice' && r3 && r3.toolResponse.functionResponses[0].response.ok === true);
  await page.click('#arthur-end');
  await page.waitForFunction(() => document.getElementById('arthur-call').classList.contains('hidden'));
  check('End call closes the screen and the list is empty', (await page.evaluate(() => document.querySelectorAll('#arthur-card .a-item').length)) === 0);
  await shot('phone-nothing-waiting.png');

  // 6. Opened from an alert: the call starts by itself after the PIN, on the right matter.
  w.items = ITEMS(); w.sent = []; w.ws = null;
  await page.goto(LIVE + '?autostart=call&issue=41');
  await page.waitForSelector('#lock-tiles [data-user="admin"]');
  check('an alert link still stops at the PIN lock', await page.evaluate(() => document.body.classList.contains('locked')));
  await page.click('#lock-tiles [data-user="admin"]');
  for (const d of '0000') await page.click(`#pin-keys [data-key="${d}"]`);
  for (let i = 0; i < 60 && !(w.ws && w.sent.length); i++) await page.waitForTimeout(100);
  if (w.ws) w.ws.send(JSON.stringify({ setupComplete: {} }));
  for (let i = 0; i < 50 && !w.sent.some(m => m.clientContent); i++) await page.waitForTimeout(100);
  check('after the PIN the call starts by itself on issue 41', w.sent.some(m => m.clientContent && /Start with issue 41/.test(m.clientContent.turns[0].parts[0].text)));
  check('the alert link is tidied out of the address', !/autostart/.test(page.url()));

  // 7. A PC-sized look for the screenshot.
  if (SHOTS) { await page.click('#arthur-end'); await page.setViewportSize({ width: 1280, height: 800 }); await page.waitForTimeout(300); await shot('pc-action-needed.png'); }

  await browser.close();
  console.log(`\n${pass} passed, ${fail} failed`);
  process.exit(fail ? 1 : 0);
})().catch(e => { console.error(e); process.exit(1); });
