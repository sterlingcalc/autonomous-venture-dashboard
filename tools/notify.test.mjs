// Checks for the phone alerts and the app mailbox, using made-up data. Run with:  node --test tools/notify.test.mjs
import test from "node:test";
import assert from "node:assert/strict";
import { createRequire } from "node:module";
import { diffAlerts, applyMailbox, recordDone, healthAlerts, checkSites, sendAlerts } from "./notify.mjs";

const MB = createRequire(import.meta.url)("../mailbox.js");
const NOW = Date.parse("2026-11-30T12:00:00Z");
const at = (mins) => new Date(NOW + mins * 60000).toISOString();

function startingState() {
  return {
    users: {
      _note: "kept", updated: at(-600), mailbox: "vt-mail-test1234",
      users: [
        { id: "admin", name: "Tom", role: "admin", ...MB.newPin("0000") },
        { id: "user1", name: "User 1", role: "standard", ...MB.newPin("1111") },
      ],
    },
    alerts: { _note: "kept", updated: at(-600), topic: "", types: {} },
    requests: { _note: "kept", updated: at(-600), requests: [] },
    tasks: { _note: "kept", updated: "", done: [] },
  };
}
const keyOf = (state, id, pin) => MB.signKey(state.users.users.find((u) => u.id === id).salt, pin);
const run = (state, notes) => applyMailbox({
  usersText: JSON.stringify(state.users), alertsText: JSON.stringify(state.alerts), requestsText: JSON.stringify(state.requests), tasksText: JSON.stringify(state.tasks), notes, now: NOW,
});

test("a standard user's request is added and raises an alert", () => {
  const s = startingState();
  const note = MB.makeCommand("user1", keyOf(s, "user1", "1111"), "request", { rid: "r_0011223344", venture: "fair-notice", text: "Please add a guide\nfor lodgers." }, at(-5));
  const r = run(s, [note, note]); // the same note twice must only count once
  assert.deepEqual(Object.keys(r.files), ["requests.json"]);
  const saved = JSON.parse(r.files["requests.json"]);
  assert.equal(saved._note, "kept");
  assert.equal(saved.requests.length, 1);
  assert.deepEqual({ ...saved.requests[0] }, { id: "r_0011223344", at: at(-5), user: "user1", name: "User 1", venture: "fair-notice", text: "Please add a guide\nfor lodgers.", status: "waiting", decided_at: "", note: "" });
  assert.equal(r.alerts.length, 1);
  assert.equal(r.alerts[0].type, "change_request");
  assert.match(r.alerts[0].title, /User 1/);
});

test("no second alert when the phone already sent one", () => {
  const s = startingState();
  const note = MB.makeCommand("user1", keyOf(s, "user1", "1111"), "request", { rid: "r_0011223344", text: "Hello", alerted: true }, at(-5));
  assert.equal(run(s, [note]).alerts.length, 0);
});

test("notes that are unsigned, wrongly signed, too old or from an unknown profile are ignored", () => {
  const s = startingState();
  const good = { rid: "r_aabbccddee", text: "Hi" };
  const notes = [
    "hello", "{}", JSON.stringify({ b: JSON.stringify({ v: 1, id: "c_1", at: at(-1), by: "user1", do: "request", data: good }), s: "00" }),
    MB.makeCommand("user1", keyOf(s, "user1", "1111").replace(/^./, "0").replace(/.$/, "1"), "request", good, at(-1)), // wrong key
    MB.makeCommand("user1", MB.signKey(s.users.users[1].salt, "2222"), "request", good, at(-1)),          // wrong PIN
    MB.makeCommand("user1", keyOf(s, "user1", "1111"), "request", good, at(-14 * 60)),                     // too old
    MB.makeCommand("user1", keyOf(s, "user1", "1111"), "request", good, at(60)),                           // from the future
    MB.makeCommand("u_0badc0de", MB.signKey("aabbccddeeff0011", "1111"), "request", good, at(-1)),          // nobody with that profile
    MB.makeCommand("user1", keyOf(s, "user1", "1111"), "set_alerts", { topic: "stolen" }, at(-1)),         // standard user, admin job
    MB.makeCommand("user1", keyOf(s, "user1", "1111"), "decide", { rid: "r_x", status: "approved" }, at(-1)),
    MB.makeCommand("user1", keyOf(s, "user1", "1111"), "constructor", {}, at(-1)),
  ];
  const r = run(s, notes);
  assert.deepEqual(r.files, {});
  assert.equal(r.applied.length, 0);
});

const asList = (state) => state.users.users.map((u) => ({ id: u.id, name: u.name, salt: u.salt, pin_hash: u.pin_hash }));

test("admin can rename profiles, change PINs and then sign with the new PIN", () => {
  const s = startingState();
  const users = asList(s);
  const fresh = MB.newPin("4821");
  users[0] = { ...users[0], ...fresh };
  users[1].name = "  Sam \u0007 ";
  const first = MB.makeCommand("admin", keyOf(s, "admin", "0000"), "set_users", { users }, at(-10));
  const second = MB.makeCommand("admin", MB.signKey(fresh.salt, "4821"), "set_alerts", { topic: "https://ntfy.sh/my-topic_1", types: { sales_up: false } }, at(-9));
  const stale = MB.makeCommand("admin", keyOf(s, "admin", "0000"), "set_alerts", { topic: "old-pin" }, at(-8)); // signed with the old PIN
  const r = run(s, [second, stale, first]); // order in the mailbox does not matter
  const saved = JSON.parse(r.files["users.json"]);
  assert.equal(saved.users[1].name, "Sam");
  assert.equal(saved.users[0].role, "admin");
  assert.equal(saved.users[1].role, "standard");
  assert.equal(saved.mailbox, "vt-mail-test1234");
  assert.ok(MB.checkPin(saved.users[0], "4821"));
  assert.ok(!MB.checkPin(saved.users[0], "0000"));
  const alerts = JSON.parse(r.files["alerts.json"]);
  assert.equal(alerts.topic, "my-topic_1");
  assert.equal(alerts.types.sales_up, false);
  assert.equal(alerts.types.needs_you, true);
  // Running again over the saved files changes nothing (the workflow reads the same notes for 12 hours).
  const again = applyMailbox({ usersText: r.files["users.json"], alertsText: r.files["alerts.json"], requestsText: JSON.stringify(s.requests), notes: [second, stale, first], now: NOW });
  assert.deepEqual(again.files, {});
});

test("a profile change can be signed again from the saved file alone, after the first note was lost", () => {
  // The phone that changed a PIN keeps the new list. If the mailbox loses the note before it is
  // saved, the phone signs the list again with the admin's key as it stands in users.json.
  const s = startingState();
  const users = asList(s);
  const fresh = MB.newPin("4821");
  users[0] = { ...users[0], ...fresh };
  const again = MB.usersNote(s.users, users, at(-1));
  const r = run(s, [again]);
  const saved = JSON.parse(r.files["users.json"]);
  assert.ok(MB.checkPin(saved.users[0], "4821"));
  assert.ok(!MB.checkPin(saved.users[0], "0000"));
  assert.equal(saved.updated, at(-1));
  // Signed against a file that has since moved on, it no longer fits and is ignored.
  const moved = { ...s, users: { ...s.users, users: [{ ...s.users.users[0], ...MB.newPin("7777") }, s.users.users[1]] } };
  assert.deepEqual(run(moved, [again]).files, {});
  // A file with no usable admin PIN gives no note at all.
  assert.equal(MB.usersNote({ users: [{ id: "admin", name: "Tom" }] }, users, at(-1)), null);
});

test("admin can add a user, who can then send a request, and remove them again", () => {
  const s = startingState();
  const key = keyOf(s, "admin", "0000");
  const pin = MB.newPin("2580");
  const added = [...asList(s), { id: "u_1a2b3c4d", name: "Priya", ...pin }];
  const add = MB.makeCommand("admin", key, "set_users", { users: added }, at(-10));
  const ask = MB.makeCommand("u_1a2b3c4d", MB.signKey(pin.salt, "2580"), "request", { rid: "r_0011223344", text: "Hello" }, at(-9));
  let r = run(s, [ask, add]);
  let saved = JSON.parse(r.files["users.json"]);
  assert.deepEqual(saved.users.map((u) => [u.id, u.name, u.role]), [["admin", "Tom", "admin"], ["user1", "User 1", "standard"], ["u_1a2b3c4d", "Priya", "standard"]]);
  assert.equal(JSON.parse(r.files["requests.json"]).requests[0].name, "Priya");

  // Remove everyone but the admin. A note from a removed user no longer counts.
  const remove = MB.makeCommand("admin", key, "set_users", { users: asList(s).slice(0, 1) }, at(-8));
  const late = MB.makeCommand("u_1a2b3c4d", MB.signKey(pin.salt, "2580"), "request", { rid: "r_5566778899", text: "Still here?" }, at(-7));
  r = run(s, [ask, add, remove, late]);
  saved = JSON.parse(r.files["users.json"]);
  assert.deepEqual(saved.users.map((u) => u.id), ["admin"]);
  assert.equal(JSON.parse(r.files["requests.json"]).requests.length, 1);
});

test("a hidden slot from the first version is dropped, and its PIN change is kept", () => {
  const s = startingState();
  const fresh = MB.newPin("4821");
  const old = [{ ...asList(s)[0], ...fresh, enabled: true }, { ...asList(s)[1], enabled: false }, { id: "user2", name: "User 2", enabled: false, ...MB.newPin("1111") }];
  const r = run(s, [MB.makeCommand("admin", keyOf(s, "admin", "0000"), "set_users", { users: old }, at(-5))]);
  const saved = JSON.parse(r.files["users.json"]);
  assert.deepEqual(saved.users.map((u) => u.id), ["admin"]);
  assert.ok(MB.checkPin(saved.users[0], "4821"));
  assert.ok(!("enabled" in saved.users[0]));
});

test("a bad profile list or topic from the admin is refused", () => {
  const s = startingState();
  const key = keyOf(s, "admin", "0000");
  const users = asList(s);
  const many = Array.from({ length: 9 }, (_, i) => ({ id: "u_00000" + (10 + i), name: "N" + i, ...MB.newPin("1234") }));
  const r = run(s, [
    MB.makeCommand("admin", key, "set_users", { users: [] }, at(-9)),
    MB.makeCommand("admin", key, "set_users", { users: users.slice(1) }, at(-8)),                                   // no admin
    MB.makeCommand("admin", key, "set_users", { users: [users[0], { ...users[1], id: "admin" }] }, at(-7)),         // a second admin
    MB.makeCommand("admin", key, "set_users", { users: [users[0], { ...users[1], id: "__proto__" }] }, at(-6)),     // a made-up id
    MB.makeCommand("admin", key, "set_users", { users: [users[0], users[1], users[1]] }, at(-5)),                   // the same user twice
    MB.makeCommand("admin", key, "set_users", { users: [{ ...users[0], pin_hash: "1234" }, users[1]] }, at(-4)),
    MB.makeCommand("admin", key, "set_users", { users: [{ ...users[0], name: "   " }, users[1]] }, at(-3)),
    MB.makeCommand("admin", key, "set_users", { users: [users[0], ...many] }, at(-2.5)),                            // too many users
    MB.makeCommand("admin", key, "set_alerts", { topic: "has spaces/and?bits" }, at(-2)),
  ]);
  assert.deepEqual(r.files, {});
});

test("admin approves and rejects requests; the later decision wins", () => {
  const s = startingState();
  s.requests.requests.push({ id: "r_0011223344", at: at(-100), user: "user1", name: "User 1", venture: "", text: "One", status: "waiting", decided_at: "", note: "" });
  const key = keyOf(s, "admin", "0000");
  const r = run(s, [
    MB.makeCommand("admin", key, "decide", { rid: "r_0011223344", status: "rejected", note: "Not now" }, at(-3)),
    MB.makeCommand("admin", key, "decide", { rid: "r_0011223344", status: "approved" }, at(-2)),
    MB.makeCommand("admin", key, "decide", { rid: "r_missing000", status: "approved" }, at(-1)),
  ]);
  const saved = JSON.parse(r.files["requests.json"]).requests[0];
  assert.equal(saved.status, "approved");
  assert.equal(saved.decided_at, at(-2));
  assert.equal(saved.note, "");
});

const BASE = {
  total_profit_gbp: 0,
  needs_input: [],
  ventures: [{ id: "fair-notice", name: "Fair Notice", status: "Live", what: "Free checkers.", revenue_gbp: 0, playbook: { site: "https://example.org/fair/" } }],
  sales: {
    last_updated: "2026-11-30T11:00:00Z", currency: "GBP", today: { total: 0, orders: 0 }, last_30_days: { total: 0, orders: 0 },
    platforms: [{ id: "stripe", name: "Stripe", venture: "Fair Notice", status: "connected" }], recent: [],
  },
};
const copy = (x) => JSON.parse(JSON.stringify(x));

test("no change means no alerts", () => {
  assert.deepEqual(diffAlerts(BASE, copy(BASE), NOW), []);
});

test("each kind of change raises its own alert", () => {
  const after = copy(BASE);
  after.ventures.push({ id: "second", name: "Second Shop", status: "Live", what: "A new thing." });
  after.ventures[0].status = "Offline since noon";
  after.ventures[0].revenue_gbp = 12.5;
  after.total_profit_gbp = 10;
  after.needs_input.push({ title: "Sign in to the advert account", detail: "It takes a minute." });
  after.sales.recent = [{ time: "2026-11-30T11:30:00Z", amount: 12.5, currency: "GBP", platform: "Stripe", venture: "Fair Notice" }];
  after.sales.today = { total: 12.5, orders: 1 };
  const alerts = diffAlerts(BASE, after, NOW);
  assert.deepEqual(alerts.map((x) => x.type).sort(), ["needs_you", "sales_up", "sales_up", "sales_up", "venture_launched", "venture_problem"]);
  assert.ok(alerts.some((x) => x.title === "New venture launched: Second Shop"));
  assert.ok(alerts.some((x) => x.title === "New sale: £12.50" && /Stripe for Fair Notice/.test(x.message)));
  assert.ok(alerts.some((x) => x.title === "Needs you: Sign in to the advert account"));
  assert.ok(alerts.some((x) => x.title === "Fair Notice needs attention"));
});

test("old sales are not announced when a shop is read for the first time", () => {
  const before = copy(BASE);
  before.sales.platforms[0].status = "not_set_up";
  const after = copy(BASE);
  after.sales.recent = [{ time: "2026-11-20T10:00:00Z", amount: 30, currency: "GBP", platform: "Stripe" }];
  after.sales.last_30_days = { total: 30, orders: 1 };
  assert.deepEqual(diffAlerts(before, after, NOW), []);
});

test("several sales at once are grouped, and falling figures stay quiet", () => {
  const after = copy(BASE);
  after.sales.recent = [
    { time: "2026-11-30T11:40:00Z", amount: 5, currency: "GBP", platform: "Stripe" },
    { time: "2026-11-30T11:30:00Z", amount: 7.5, currency: "GBP", platform: "Stripe" },
  ];
  const alerts = diffAlerts(BASE, after, NOW);
  assert.equal(alerts.length, 1);
  assert.equal(alerts[0].title, "2 new sales worth £12.50");
  const down = copy(after);
  down.sales.recent = [];
  down.total_profit_gbp = -1;
  assert.deepEqual(diffAlerts(after, down, NOW), []);
});

test("website check: only a real change is saved or announced", async () => {
  const http = { retryDelayMs: 0, calls: 0, fetch: async () => { http.calls++; return { ok: http.up }; } };
  http.up = true;
  let results = await checkSites(BASE, http);
  assert.deepEqual(results, [{ id: "fair-notice", name: "Fair Notice", ok: true }]);
  let h = healthAlerts({ last_changed: "", sites: {} }, results, "T1");
  assert.equal(h.changed, true);
  assert.deepEqual(h.alerts, []); // first look, and it is online: nothing to say
  assert.deepEqual(h.health, { last_changed: "T1", sites: { "fair-notice": { name: "Fair Notice", status: "online", since: "T1" } } });

  const same = healthAlerts(h.health, results, "T2");
  assert.equal(same.changed, false);
  assert.deepEqual(same.health, h.health);

  http.up = false; http.calls = 0;
  results = await checkSites(BASE, http);
  assert.equal(http.calls, 3); // three tries before calling it offline
  const off = healthAlerts(h.health, results, "T3");
  assert.equal(off.alerts[0].title, "Fair Notice is offline");
  assert.equal(off.health.sites["fair-notice"].since, "T3");

  const back = healthAlerts(off.health, [{ id: "fair-notice", name: "Fair Notice", ok: true }], "T4");
  assert.equal(back.alerts[0].title, "Fair Notice is back online");
  assert.equal(back.alerts[0].priority, 3);
});

test("sending: respects the switches, needs a topic, and never logs the topic", async () => {
  const posts = [];
  const lines = [];
  const http = { retryDelayMs: 0, fetch: async (url, o) => { posts.push({ url, body: JSON.parse(o.body) }); return { ok: true, status: 200 }; } };
  const alerts = [
    { type: "needs_you", title: "Needs you: £5 “thing”", message: "Do it", tags: ["warning"] },
    { type: "sales_up", title: "New sale", message: "x" },
    { type: "venture_launched", title: "Launched", message: "" },
  ];
  const log = (l) => lines.push(l);
  assert.equal(await sendAlerts(alerts, { env: {}, settings: { topic: "", types: {} }, http, log }), 0);
  assert.equal(posts.length, 0);

  const settings = { topic: "file-topic", types: { sales_up: false } };
  assert.equal(await sendAlerts(alerts, { env: {}, settings, http, log }), 2);
  assert.deepEqual(posts.map((p) => [p.url, p.body.topic, p.body.priority]), [["https://ntfy.sh/", "file-topic", 5], ["https://ntfy.sh/", "file-topic", 3]]);
  assert.equal(posts[0].body.title, "Needs you: £5 “thing”");
  assert.equal(posts[1].body.message, "Launched");

  posts.length = 0;
  await sendAlerts(alerts.slice(0, 1), { env: { NTFY_TOPIC: "secret-topic" }, settings, http, log });
  assert.equal(posts[0].body.topic, "secret-topic"); // the repository secret wins
  assert.ok(!lines.join("\n").includes("secret-topic") && !lines.join("\n").includes("file-topic"));
});

test("sending: a failed alert is retried and then reported, without stopping the rest", async () => {
  let n = 0;
  const lines = [];
  const http = { retryDelayMs: 0, fetch: async () => { n++; return n <= 3 ? { ok: false, status: 429 } : { ok: true, status: 200 }; } };
  const sent = await sendAlerts([{ type: "needs_you", title: "A", message: "a" }, { type: "needs_you", title: "B", message: "b" }], { env: {}, settings: { topic: "t" }, http, log: (l) => lines.push(l) });
  assert.equal(sent, 1);
  assert.match(lines[0], /Could not send .*429.*: A/);
});

test("admin marks a 'needs you' item as done; only the admin can, and only once", () => {
  const s = startingState();
  const admin = keyOf(s, "admin", "0000");
  const done = MB.makeCommand("admin", admin, "task_done", { tid: "buy-address-fair-notice", title: "Buy the  address", note: "Paid £4.20, card 4242 4242 4242 4242, me@example.com" }, at(-5));
  const notes = [
    done, done,
    MB.makeCommand("admin", admin, "task_done", { tid: "buy-address-fair-notice", title: "Buy the address", note: "again" }, at(-4)),   // same item again
    MB.makeCommand("user1", keyOf(s, "user1", "1111"), "task_done", { tid: "other", title: "Not theirs to tick" }, at(-3)),              // standard user
    MB.makeCommand("admin", admin, "task_done", { tid: "Bad Id!", title: "x" }, at(-3)),
    MB.makeCommand("admin", admin, "task_done", { tid: "no-title", title: "  " }, at(-3)),
  ];
  const r = run(s, notes);
  assert.deepEqual(Object.keys(r.files), ["tasks.json"]);
  const saved = JSON.parse(r.files["tasks.json"]);
  assert.equal(saved._note, "kept");
  assert.equal(saved.updated, at(-5));
  assert.deepEqual(saved.done, [{ id: "buy-address-fair-notice", title: "Buy the address", at: at(-5), note: "Paid £4.20, card [removed], [removed]", recorded: "", matched: false }]);
  assert.equal(r.alerts.length, 0);
  // Reading the same mailbox again later changes nothing.
  assert.deepEqual(run({ ...s, tasks: saved }, notes).files, {});
  // The same id asked again in different words is a new item, so it can be ticked again.
  const again = MB.makeCommand("admin", admin, "task_done", { tid: "buy-address-fair-notice", title: "Buy the address (second try)" }, at(-1));
  assert.equal(JSON.parse(run({ ...s, tasks: saved }, [again]).files["tasks.json"]).done.length, 2);
});

test("an item with no id is known by its title", () => {
  assert.equal(MB.taskKey({ id: "connect-own-addresses", title: "x" }), "connect-own-addresses");
  assert.match(MB.taskKey({ title: "Verify the site" }), /^t-[0-9a-f]{16}$/);
  assert.equal(MB.taskKey({ title: "Verify  the site " }), MB.taskKey({ title: "Verify the site" }));
  assert.notEqual(MB.taskKey({ id: "Not Valid", title: "A" }), MB.taskKey({ id: "Not Valid", title: "B" }));
});

test("a done mark takes the item off both lists and tells the lab, touching nothing else", () => {
  const buy = { id: "buy-address", title: "Buy the address", detail: "Do not pay more than £8.", link: "https://example.com/buy" };
  const other = { id: "connect", title: "Connect it", detail: "", link: "" };
  const old = { title: "An older item with no id", detail: "x" };
  const hq = { updated: "x", needs_input: [{ ...buy, asked: at(-60) }, other, old], owner_replies: [{ time: at(-600), about: "earlier", answer: "kept", done: "kept" }], log: ["kept"] };
  const data = { ui_version: 16, total_profit_gbp: 0, needs_input: [buy, other, old], sales: { kept: true }, money: { kept: 1.5 } };
  const tasks = { _note: "kept", updated: at(-5), done: [
    { id: "buy-address", title: "Buy the address", at: at(-5), note: "Paid £4.20" },
    { id: MB.taskKey(old), title: old.title, at: at(-4), note: "" },
    { id: "connect", title: "Connect it (older wording)", at: at(-3), note: "" },     // the title has changed since: not the same item
    { id: "gone", title: "Already removed by the lab", at: at(-2), note: "" },
  ] };
  const hqText = JSON.stringify(hq, null, 2) + "\n", dataText = JSON.stringify(data, null, 2);
  const r = recordDone({ tasksText: JSON.stringify(tasks), hqText, dataText, nowIso: at(0) });
  assert.deepEqual(Object.keys(r.files).sort(), ["data.json", "hq-state.json", "tasks.json"]);
  assert.ok(r.files["hq-state.json"].endsWith("}\n") && !r.files["data.json"].endsWith("\n"));

  const newData = JSON.parse(r.files["data.json"]);
  assert.deepEqual(newData, { ...data, needs_input: [other] });
  const newHq = JSON.parse(r.files["hq-state.json"]);
  assert.deepEqual(newHq.needs_input, [other]);
  assert.deepEqual(newHq.log, ["kept"]);
  assert.equal(newHq.owner_replies.length, 3);
  assert.deepEqual(newHq.owner_replies[0], hq.owner_replies[0]);
  const reply = newHq.owner_replies[1];
  assert.equal(reply.time, at(-5));
  assert.equal(reply.about, "buy-address");
  assert.equal(reply.from, "app");
  assert.equal(reply.acted_on, false);
  assert.equal(reply.answer, 'Marked as done in the app: "Buy the address". Note typed in the app: "Paid £4.20".');
  assert.deepEqual(reply.item, { id: "buy-address", title: "Buy the address", detail: "Do not pay more than £8.", link: "https://example.com/buy" });
  assert.match(reply.done, /Not acted on yet/);
  assert.match(newHq.owner_replies[2].answer, /An older item with no id.*No note was typed/);

  const newTasks = JSON.parse(r.files["tasks.json"]);
  assert.equal(newTasks._note, "kept");
  assert.deepEqual(newTasks.done.map((t) => [t.recorded, t.matched]), [[at(0), true], [at(0), true], [at(0), false], [at(0), false]]);
  assert.deepEqual(r.recorded.map((t) => t.matched), [true, true, false, false]);

  // Run again with what was saved: nothing more to do.
  assert.deepEqual(recordDone({ tasksText: r.files["tasks.json"], hqText: r.files["hq-state.json"], dataText: r.files["data.json"], nowIso: at(1) }).files, {});
});

test("a done mark is left for next time when a file cannot be read", () => {
  const tasks = JSON.stringify({ done: [{ id: "a", title: "A", at: at(-1), note: "" }] });
  const r = recordDone({ tasksText: tasks, hqText: "{ not json", dataText: "{}", nowIso: at(0) });
  assert.deepEqual(r.files, {});
  assert.ok(r.problem);
});

test("a topic name pasted twice over is put right, and ordinary names are left alone", () => {
  const one = "venture-0123456789abcdef0123";
  assert.equal(MB.cleanTopic(one + one), one);
  assert.equal(MB.cleanTopic("https://ntfy.sh/" + one + one), one);
  assert.equal(MB.cleanTopic(one), one);
  assert.equal(MB.cleanTopic("testtest"), "testtest"); // short names may repeat on purpose
  assert.equal(MB.cleanTopic("abcdefghijklabcdefghijkm"), "abcdefghijklabcdefghijkm");
  assert.equal(MB.normaliseAlerts({ topic: one + one }).topic, one);
});

test("a business that moves to its own website address does not count as new pages", () => {
  const oldSite = "https://sterlingcalc.github.io/autonomous-venture-dashboard/sites/x/";
  const newSite = "https://x-example.co.uk/";
  const pages = (site, extra = []) => [{ text: "Front page", link: site }, { text: "Page 1", link: site + "p1/" }, ...extra];
  const venture = (site, extra) => ({ id: "x", name: "X", status: "Live", revenue_gbp: 0, playbook: { site, what_was_built: ["Plain line", ...pages(site, extra)] } });
  assert.deepEqual(diffAlerts({ ventures: [venture(oldSite)] }, { ventures: [venture(newSite)] }, NOW), []);
  // A page added in the same change is still announced.
  const moved = diffAlerts({ ventures: [venture(oldSite)] }, { ventures: [venture(newSite, [{ text: "Page 2", link: newSite + "p2/" }])] }, NOW);
  assert.equal(moved.length, 1);
  assert.equal(moved[0].title, "X: new page published");
  assert.equal(moved[0].message, "Page 2");
});

test("a newly published page gets its own alert, which can be switched off", async () => {
  const page = (n) => ({ text: `Page ${n}`, link: `https://sterlingcalc.github.io/autonomous-venture-dashboard/sites/x/p${n}/` });
  const venture = (pages) => ({ id: "x", name: "X", status: "Live", revenue_gbp: 0, playbook: { what_was_built: ["Plain line", ...pages] } });
  const before = { ventures: [venture([page(1)])] };
  assert.deepEqual(diffAlerts(before, { ventures: [venture([page(1)])] }, NOW), []);
  const one = diffAlerts(before, { ventures: [venture([page(1), page(2)])] }, NOW);
  assert.equal(one.length, 1);
  assert.equal(one[0].type, "venture_updated");
  assert.equal(one[0].title, "X: new page published");
  assert.equal(one[0].message, "Page 2");
  const two = diffAlerts(before, { ventures: [venture([page(1), page(2), page(3)])] }, NOW);
  assert.equal(two[0].title, "X: 2 new pages published");
  // A brand-new venture is announced once, not once more for each of its pages.
  assert.deepEqual(diffAlerts({ ventures: [] }, { ventures: [venture([page(1)])] }, NOW).map((a) => a.type), ["venture_launched"]);

  const posts = [];
  const http = { retryDelayMs: 0, fetch: async (url, o) => { posts.push(JSON.parse(o.body)); return { ok: true, status: 200 }; } };
  await sendAlerts([...one, { type: "needs_you", title: "N", message: "n", click: "https://example.com/" }], { env: {}, settings: { topic: "t" }, http, log: () => {} });
  assert.equal(posts[0].priority, 3);
  assert.equal(posts[0].click, page(2).link); // opens the new page
  assert.equal(posts[1].click, "https://sterlingcalc.github.io/autonomous-venture-dashboard/"); // never an outside address
  assert.equal(await sendAlerts(one, { env: {}, settings: { topic: "t", types: { venture_updated: false } }, http, log: () => {} }), 0);
});
