#!/usr/bin/env node
// Phone alerts and the app "mailbox".
//
// Run by .github/workflows/notify.yml. It does three jobs:
//
//  1. Alerts. When data.json changes it works out what happened (a new venture, a sale, a new
//     "needs you" item, a venture in trouble) and sends a push alert to the owner's phone through
//     ntfy.sh, a free service that needs no sign-in. Each kind of alert can be switched off in the
//     app's "Admin & Users" screen (saved in alerts.json).
//  2. Mailbox. The app has no key for GitHub, so it posts changes (profiles and PINs, alert
//     settings, change requests, approvals) as signed notes to a public ntfy.sh topic. This script
//     reads those notes, checks them with the shared rules in mailbox.js, and saves the result into
//     users.json, alerts.json and requests.json.
//  3. Website check. It opens each venture's website and records in health.json whether it is
//     online, so the dashboard can show it and an alert can go out when one goes offline.
//
// Rules this script keeps:
//  - It only ever writes users.json, alerts.json, requests.json and health.json.
//  - The alert topic is never printed in the log. If a repository secret called NTFY_TOPIC exists
//    it is used; otherwise the topic saved from the app in alerts.json is used.
//  - If no topic is saved, nothing is sent and nothing fails.
//
// By hand:
//   node tools/notify.mjs diff before.json after.json    work out and send alerts for a change to data.json
//   node tools/notify.mjs inbox --out alerts.json        read the mailbox, check the websites, list alerts to send
//   node tools/notify.mjs send alerts.json               send a list made by "inbox"
//   node tools/notify.mjs selftest                       check that ntfy.sh behaves the way this script expects

import { readFile, writeFile } from "node:fs/promises";
import path from "node:path";
import { fileURLToPath } from "node:url";
import { createRequire } from "node:module";

const MB = createRequire(import.meta.url)("../mailbox.js");

const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "..");
const NTFY = "https://ntfy.sh";
const DASHBOARD = "https://sterlingcalc.github.io/autonomous-venture-dashboard/";
const MAX_NOTES = 300;

const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
const num = (n) => (Number.isFinite(Number(n)) ? Number(n) : 0);
const money = (n) => "£" + num(n).toLocaleString("en-GB", { minimumFractionDigits: 2, maximumFractionDigits: 2 });
const cash = (n, currency) => (!currency || currency === "GBP" ? money(n) : `${num(n).toFixed(2)} ${currency}`);
const slug = (name) => String(name || "").toLowerCase().replace(/[^a-z0-9]+/g, "-").replace(/^-+|-+$/g, "");
const ventureId = (v) => (v && (v.id || slug(v.name))) || "";
const cut = (s, max) => { s = String(s == null ? "" : s).replace(/\s+/g, " ").trim(); return s.length > max ? s.slice(0, max - 1) + "…" : s; };
const isProblem = (status) => /offline|error|broken|\bdown\b|stuck|fail|problem/i.test(String(status || ""));
const urgentTypes = new Set(MB.ALERT_TYPES.filter((t) => t.urgent).map((t) => t.id));

// ---------- 1. what changed in data.json ----------

// Compares two copies of data.json and returns the alerts worth sending.
export function diffAlerts(before, after, now = Date.now()) {
  const b = before && typeof before === "object" ? before : {};
  const a = after && typeof after === "object" ? after : {};
  const out = [];

  const oldVentures = new Map((b.ventures || []).map((v) => [ventureId(v), v]));
  for (const v of a.ventures || []) {
    const old = oldVentures.get(ventureId(v));
    if (!old) {
      out.push({ type: "venture_launched", title: `New venture launched: ${v.name}`, message: cut(v.what, 300) || "Open the dashboard to see it.", tags: ["rocket"] });
      continue;
    }
    if (isProblem(v.status) && !isProblem(old.status)) {
      out.push({ type: "venture_problem", title: `${v.name} needs attention`, message: `Its status changed to "${cut(v.status, 80)}".`, tags: ["rotating_light"] });
    }
    if (num(v.revenue_gbp) > num(old.revenue_gbp)) {
      out.push({ type: "sales_up", title: `${v.name}: money in is up`, message: `Confirmed money in went from ${money(old.revenue_gbp)} to ${money(v.revenue_gbp)}.`, tags: ["moneybag"] });
    }
  }

  if (num(a.total_profit_gbp) > num(b.total_profit_gbp)) {
    out.push({ type: "sales_up", title: "Total profit is up", message: `Total profit went from ${money(b.total_profit_gbp)} to ${money(a.total_profit_gbp)}.`, tags: ["chart_with_upwards_trend"] });
  }

  // Shop sales. Skipped the first time a shop is read, so old sales are not announced as new.
  const bs = b.sales && typeof b.sales === "object" ? b.sales : null;
  const as = a.sales && typeof a.sales === "object" ? a.sales : null;
  const wasConnected = !!bs && (bs.platforms || []).some((p) => p.status === "connected");
  if (as && wasConnected) {
    const newestBefore = Math.max(0, ...(bs.recent || []).map((r) => Date.parse(r.time) || 0));
    const floor = newestBefore || Date.parse(bs.last_updated) || now - 2 * 60 * 60 * 1000;
    const fresh = (as.recent || []).filter((r) => (Date.parse(r.time) || 0) > floor);
    if (fresh.length === 1) {
      const r = fresh[0];
      out.push({ type: "sales_up", title: `New sale: ${cash(r.amount, r.currency)}`, message: `On ${r.platform || "a shop"}${r.venture ? ` for ${r.venture}` : ""}. Today so far: ${cash(as.today && as.today.total, as.currency)}.`, tags: ["moneybag"] });
    } else if (fresh.length > 1) {
      const sameCurrency = fresh.every((r) => (r.currency || "GBP") === (fresh[0].currency || "GBP"));
      const total = fresh.reduce((sum, r) => sum + num(r.amount), 0);
      out.push({ type: "sales_up", title: `${fresh.length} new sales${sameCurrency ? ` worth ${cash(total, fresh[0].currency)}` : ""}`, message: `Today so far: ${cash(as.today && as.today.total, as.currency)}.`, tags: ["moneybag"] });
    } else {
      const was = num(bs.last_30_days && bs.last_30_days.orders), is = num(as.last_30_days && as.last_30_days.orders);
      if (is > was) {
        out.push({ type: "sales_up", title: is - was === 1 ? "New sale" : `${is - was} new sales`, message: `Last 30 days: ${cash(as.last_30_days.total, as.currency)} from ${is} orders.`, tags: ["moneybag"] });
      }
    }
  }

  const oldNeeds = new Set((b.needs_input || []).map((n) => n && n.title));
  for (const n of a.needs_input || []) {
    if (!n || !n.title || oldNeeds.has(n.title)) continue;
    out.push({ type: "needs_you", title: `Needs you: ${n.title}`, message: cut(n.detail, 300) || "Open the dashboard to see what is needed.", tags: ["warning"] });
  }
  return out;
}

// ---------- 2. the mailbox ----------

// Reads every note the mailbox still holds (it keeps them for 12 hours).
export async function readMailbox(topic, http = { fetch }) {
  const res = await http.fetch(`${NTFY}/${encodeURIComponent(topic)}/json?poll=1&since=12h`, { signal: AbortSignal.timeout(20000) });
  if (!res.ok) throw new Error(`reply code ${res.status}`);
  const text = await res.text();
  const notes = [];
  for (const line of text.split("\n")) {
    if (!line.trim()) continue;
    try {
      const m = JSON.parse(line);
      if (m && m.event === "message" && typeof m.message === "string") notes.push(m.message);
    } catch { /* not a note */ }
  }
  return notes.slice(-MAX_NOTES);
}

const asFile = (doc) => JSON.stringify(doc, null, 2) + "\n";

// Applies the mailbox notes to the three saved files. Returns the new file texts (only for files
// that really changed) and the alerts to send.
export function applyMailbox({ usersText, alertsText, requestsText, notes, now = Date.now() }) {
  const parse = (t) => { try { return JSON.parse(t); } catch { return {}; } };
  const raw = { users: parse(usersText), alerts: parse(alertsText), requests: parse(requestsText) };
  const before = MB.normalise(raw);
  const { state, applied } = MB.applyCommands(before, notes, now);
  const files = {};
  const same = (x, y) => JSON.stringify(x) === JSON.stringify(y);
  const note = (doc) => (doc && typeof doc._note === "string" ? { _note: doc._note } : {});
  if (!same(before.users, state.users)) files["users.json"] = asFile({ ...note(raw.users), ...state.users });
  if (!same(before.alerts, state.alerts)) files["alerts.json"] = asFile({ ...note(raw.alerts), ...state.alerts });
  if (!same(before.requests, state.requests)) files["requests.json"] = asFile({ ...note(raw.requests), ...state.requests });
  const alerts = applied
    .filter((x) => x.kind === "request" && !x.alerted)
    .map((x) => ({
      type: "change_request",
      title: `Change request from ${x.request.name}`,
      message: cut(x.request.text, 300) + (x.request.venture ? ` (about ${x.request.venture})` : ""),
      tags: ["speech_balloon"],
    }));
  return { files, alerts, applied, state };
}

// ---------- 3. are the websites online? ----------

async function siteIsUp(url, http) {
  for (let attempt = 0; attempt < 3; attempt++) {
    if (attempt) await sleep(http.retryDelayMs ?? 15000);
    try {
      const res = await http.fetch(url, { redirect: "follow", headers: { "Cache-Control": "no-cache" }, signal: AbortSignal.timeout(20000) });
      if (res.ok) return true;
    } catch { /* try again */ }
  }
  return false;
}

export async function checkSites(data, http = { fetch }) {
  const results = [];
  for (const v of (data && data.ventures) || []) {
    const site = v && v.playbook && typeof v.playbook.site === "string" ? v.playbook.site : "";
    if (!/^https:\/\//i.test(site)) continue;
    results.push({ id: ventureId(v), name: String(v.name || ventureId(v)), ok: await siteIsUp(site, http) });
  }
  return results;
}

// Works out the new health.json and which alerts to send. Nothing is rewritten unless a site
// changed between online and offline, or a venture was added or removed.
export function healthAlerts(prev, results, nowIso) {
  const old = prev && typeof prev === "object" && prev.sites && typeof prev.sites === "object" ? prev.sites : {};
  const sites = {};
  const alerts = [];
  let changed = Object.keys(old).length !== results.length;
  for (const r of results) {
    const status = r.ok ? "online" : "offline";
    const was = old[r.id];
    if (was && was.status === status) { sites[r.id] = { name: r.name, status, since: was.since }; if (was.name !== r.name) changed = true; continue; }
    changed = true;
    sites[r.id] = { name: r.name, status, since: nowIso };
    if (status === "offline") {
      alerts.push({ type: "venture_problem", title: `${r.name} is offline`, message: "Its website did not open after three tries. Open the dashboard to see more.", tags: ["rotating_light"] });
    } else if (was) {
      alerts.push({ type: "venture_problem", title: `${r.name} is back online`, message: "Its website is opening again.", tags: ["white_check_mark"], priority: 3 });
    }
  }
  return { changed, alerts, health: { last_changed: changed ? nowIso : (prev && prev.last_changed) || "", sites } };
}

// ---------- sending ----------

// Sends alerts to the owner's phone. Returns how many were sent. The topic is never logged.
export async function sendAlerts(alerts, { env = process.env, settings, http = { fetch }, log = console.log } = {}) {
  const doc = MB.normaliseAlerts(settings);
  const topic = MB.cleanTopic(env.NTFY_TOPIC) || doc.topic;
  let sent = 0;
  for (const alert of alerts || []) {
    if (doc.types[alert.type] === false) { log(`Not sent (this kind of alert is switched off): ${alert.title}`); continue; }
    if (!topic) { log(`Not sent (no phone alert topic has been saved yet): ${alert.title}`); continue; }
    const body = JSON.stringify({
      topic,
      title: cut(alert.title, 120),
      message: cut(alert.message, 500) || cut(alert.title, 120),
      priority: alert.priority || (urgentTypes.has(alert.type) ? 5 : alert.type === "sales_up" ? 4 : 3),
      tags: alert.tags || [],
      click: DASHBOARD,
    });
    let ok = false, code = 0;
    for (let attempt = 0; attempt < 3 && !ok; attempt++) {
      if (attempt) await sleep(http.retryDelayMs ?? 4000 * attempt);
      try {
        const res = await http.fetch(NTFY + "/", { method: "POST", body, signal: AbortSignal.timeout(20000) });
        ok = res.ok; code = res.status;
        if (!ok && code !== 429 && code < 500) break;
      } catch { code = 0; }
    }
    if (ok) { sent++; log(`Sent: ${alert.title}`); }
    else log(`Could not send (ntfy.sh ${code ? "replied with code " + code : "could not be reached"}): ${alert.title}`);
  }
  return sent;
}

// ---------- running it ----------

const read = (name) => readFile(path.join(ROOT, name), "utf8");
const readJson = async (file) => { try { return JSON.parse(await readFile(file, "utf8")); } catch { return {}; } };

async function main(argv) {
  const [command, ...rest] = argv;

  if (command === "diff") {
    const alerts = diffAlerts(await readJson(rest[0]), await readJson(rest[1]));
    if (!alerts.length) console.log("Nothing in this change needs an alert.");
    await sendAlerts(alerts, { settings: await readJson(path.join(ROOT, "alerts.json")) });
    return;
  }

  if (command === "inbox") {
    const outFile = rest[0] === "--out" ? rest[1] : "";
    const alerts = [];
    const [usersText, alertsText, requestsText] = await Promise.all([read("users.json"), read("alerts.json"), read("requests.json")]);
    const mailbox = MB.normaliseUsers(JSON.parse(usersText)).mailbox;
    if (!mailbox) console.log("No mailbox name in users.json, so there is nothing to read.");
    else {
      try {
        const notes = await readMailbox(mailbox);
        const r = applyMailbox({ usersText, alertsText, requestsText, notes });
        for (const [name, text] of Object.entries(r.files)) await writeFile(path.join(ROOT, name), text);
        alerts.push(...r.alerts);
        console.log(`Mailbox: ${notes.length} notes waiting, ${r.applied.length} new changes applied` +
          (Object.keys(r.files).length ? ` to ${Object.keys(r.files).join(", ")}.` : "."));
      } catch (e) {
        console.log(`The mailbox could not be read just now (${e.message}). It will be tried again at the next run.`);
      }
    }
    const data = await readJson(path.join(ROOT, "data.json"));
    const prev = await readJson(path.join(ROOT, "health.json"));
    const results = await checkSites(data);
    const h = healthAlerts(prev, results, new Date().toISOString().replace(/\.\d+Z$/, "Z"));
    if (h.changed) {
      const note = typeof prev._note === "string" ? { _note: prev._note } : {};
      await writeFile(path.join(ROOT, "health.json"), asFile({ ...note, ...h.health }));
    }
    alerts.push(...h.alerts);
    console.log(`Websites: ${results.map((r) => `${r.name} is ${r.ok ? "online" : "OFFLINE"}`).join(", ") || "none to check"}.`);
    if (outFile) await writeFile(outFile, JSON.stringify(alerts));
    return;
  }

  if (command === "send") {
    const alerts = await readJson(rest[0]);
    await sendAlerts(Array.isArray(alerts) ? alerts : [], { settings: await readJson(path.join(ROOT, "alerts.json")) });
    return;
  }

  if (command === "selftest") {
    // Uses a throwaway topic, so nothing reaches anyone's phone.
    const topic = "vt-selftest-" + MB.randomHex(10);
    const user = { id: "admin", role: "admin", enabled: true, name: "Test", ...MB.newPin("4821") };
    const note = MB.makeCommand("admin", MB.signKey(user.salt, "4821"), "set_alerts", { topic: "", types: { sales_up: false } });
    // The app posts and reads from a web page, which only works if ntfy.sh says other sites may call it.
    const fromPage = { Origin: DASHBOARD.replace(/\/[^/]*\/$/, "") };
    const posted = await fetch(`${NTFY}/${topic}`, { method: "POST", body: note, headers: fromPage });
    console.log(`Posting a signed note: reply code ${posted.status}`);
    const sent = await sendAlerts([{ type: "needs_you", title: "Test alert: £1.50 “quoted”", message: "Sent by the self-test.", tags: ["warning"] }], { env: { NTFY_TOPIC: topic }, settings: {} });
    await sleep(2000);
    const res = await fetch(`${NTFY}/${topic}/json?poll=1&since=10m`, { headers: fromPage });
    const open = (r) => r.headers.get("access-control-allow-origin") === "*";
    console.log(`Web pages are allowed to post: ${open(posted) ? "yes" : "NO"}; and to read: ${open(res) ? "yes" : "NO"}`);
    const lines = (await res.text()).split("\n").filter(Boolean).map((l) => JSON.parse(l)).filter((m) => m.event === "message");
    const gotNote = lines.some((m) => m.message === note);
    const alert = lines.find((m) => m.title && m.title.startsWith("Test alert"));
    const applied = MB.applyCommands({ users: { users: [user] } }, lines.map((m) => m.message)).applied.length;
    console.log(`Reading them back: reply code ${res.status}, ${lines.length} messages`);
    console.log(`Signed note came back unchanged: ${gotNote ? "yes" : "NO"}; passes the signature check: ${applied === 1 ? "yes" : "NO"}`);
    console.log(`Alert came back: ${alert ? "yes" : "NO"}; title "${alert && alert.title}", priority ${alert && alert.priority}, opens ${alert && alert.click}`);
    if (!posted.ok || sent !== 1 || !gotNote || applied !== 1 || !alert || alert.priority !== 5 || !open(posted) || !open(res)) {
      console.log("::error::ntfy.sh did not behave as expected.");
      process.exitCode = 1;
    }
    return;
  }

  console.log("Usage: node tools/notify.mjs diff <before.json> <after.json> | inbox [--out file] | send <file> | selftest");
  process.exitCode = 1;
}

if (process.argv[1] && path.resolve(process.argv[1]) === fileURLToPath(import.meta.url)) {
  main(process.argv.slice(2)).catch((e) => { console.log(`::error::${e.message}`); process.exitCode = 1; });
}
