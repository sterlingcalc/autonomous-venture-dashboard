#!/usr/bin/env node
// Page view counts for the phone dashboard.
//
// Every page of a lab website adds one to its own counter each time it is opened (see count_js in the
// site's build script). This script reads those counters and writes the totals onto the business in
// data.json: the "visitors" line (for example "42 page views") and a "page_views" block with the
// most-read pages. GitHub runs it three times a day (.github/workflows/count-page-views.yml).
//
// Rules this script keeps:
//  - Real figures only. If the counting service cannot be read, nothing is saved and the old figures stay.
//  - These are page views, not people. One person reading 3 pages counts as 3, and some search engine
//    robots are counted too. Never call the figure "visitors" or "people" in a report.
//  - Only the "visitors" and "page_views" lines of a business are changed. Everything else in data.json,
//    including the "sales" and "money" blocks, is left as it was.
//  - data.json is only rewritten when a figure has really changed, or on the first count of a new day.
//  - A line for each day is kept under "by_day" (see dayLine below), so an advert test can be read day by
//    day. The figures in it are running totals as they stood at the last count of that day (UTC), never
//    a guess: a day on which the count did not run has no line.
//  - No keys or sign-in are used. The counting service is free and is read slowly, well inside its limit.
//
// Run by hand:           node tools/page-views.mjs
// Check without saving:  node tools/page-views.mjs --check

import { readFile, writeFile } from "node:fs/promises";
import path from "node:path";
import { fileURLToPath } from "node:url";

const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "..");
const DATA_FILE = path.join(ROOT, "data.json");
const CONFIG_FILE = path.join(ROOT, "tools", "page-views.config.json");
const SHOP_FILE = path.join(ROOT, "tools", "shop.config.json");
const TOP_PAGES = 5;      // how many of the most-read pages to list
const DAYS_KEPT = 60;     // how many day lines are kept for each business
const PAUSE_MS = 700;     // the service allows 30 requests every 10 seconds; this keeps to about 14
const TRIES = 5;          // how many times one counter is asked for when the service says "too many requests"
const WAIT_MS = 12000;    // how long to wait before asking again (the service's window is 10 seconds)
const MAX_WAIT_MS = 30000; // never wait longer than this, whatever the service asks for

const sleep = (ms) => new Promise((r) => setTimeout(r, ms));

// The counter name for each page in a site's page list. The front page is "home"; every other page
// is its folder name. This must match count_key in the site's build script.
// A site is listed either under its own address (pass it as `address`, for example
// "https://fairnoticecheck.co.uk/") or under /sites/<id>/ on the shared free address.
export function keysFromSitemap(xml, id, address = "") {
  const marker = `/sites/${id}/`;
  const own = address ? String(address).replace(/\/+$/, "") + "/" : "";
  const keys = [];
  for (const m of xml.matchAll(/<loc>([^<]+)<\/loc>/g)) {
    let rest;
    if (own && m[1].startsWith(own)) rest = m[1].slice(own.length);
    else {
      const at = m[1].indexOf(marker);
      if (at < 0) continue;
      rest = m[1].slice(at + marker.length);
    }
    rest = rest.replace(/^\/+|\/+$/g, "");
    // A page inside a folder (study/history/) is counted under the same name with "_" for each "/".
    const key = (rest || "home").replace(/\//g, "_");
    if (/^[A-Za-z0-9_.-]{3,64}$/.test(key) && !keys.includes(key)) keys.push(key);
  }
  return keys;
}

// Reads one counter. A counter that has never been added to does not exist yet, which means 0.
export async function readCounter(service, space, key, fetcher = fetch) {
  const res = await fetcher(`${service}/get/${space}/${key}`, { headers: { accept: "application/json" } });
  if (res.status === 404) return 0;
  if (!res.ok) {
    const err = new Error(`The counting service replied ${res.status} for "${key}".`);
    err.status = res.status;
    const after = Number(res.headers && res.headers.get && res.headers.get("retry-after"));
    if (Number.isFinite(after) && after > 0) err.retryAfterMs = Math.min(after * 1000, MAX_WAIT_MS);
    throw err;
  }
  const body = await res.json();
  const n = Number(body && body.value);
  if (!Number.isFinite(n) || n < 0) throw new Error(`The counting service gave no number for "${key}".`);
  return Math.floor(n);
}

// Reads one counter, and waits and tries again when the service says "too many requests" (a 429 reply).
// The service counts requests for each internet address, and GitHub's machines share theirs, so a 429 can
// come even when this script is reading slowly. On 1 December 2026 the count failed on its 31st counter.
// Any other error, and a 429 on the last try, is still an error: nothing is guessed.
export async function readCounterPatiently(service, space, key, { fetcher = fetch, wait = sleep, tries = TRIES } = {}) {
  for (let attempt = 1; ; attempt++) {
    try {
      return await readCounter(service, space, key, fetcher);
    } catch (err) {
      if (err.status !== 429 || attempt >= tries) throw err;
      await wait(err.retryAfterMs || WAIT_MS);
    }
  }
}

// Turns the counts for one site into the lines the dashboard shows. `presses` are counters that are not
// pages (the buy button and the free sample on a sales page): they are listed apart, as
// { what, count }, and never added to the page views. `salesPage` is the counter name of the page that
// sells something (for example "landlord-pack"), when the site has one.
export function summarise(counts, now = new Date(), presses = null, salesPage = "") {
  const pages = Object.entries(counts).map(([page, views]) => ({ page, views }));
  const total = pages.reduce((sum, p) => sum + p.views, 0);
  const top = pages.filter((p) => p.views > 0).sort((a, b) => b.views - a.views || a.page.localeCompare(b.page)).slice(0, TOP_PAGES);
  return {
    visitors: `${total.toLocaleString("en-GB")} page view${total === 1 ? "" : "s"}`,
    page_views: {
      updated: now.toISOString().replace(/\.\d+Z$/, "Z"),
      total,
      top,
      note: "Page views since counting began on 30 November 2026. These are pages opened, not people, and some search engine robots are counted too.",
      ...(presses && presses.length ? {
        presses: presses.map((p) => ({ what: p.what, count: p.count })),
        presses_note: "Button presses on the sales page since counting began on 1 December 2026. One press is counted for each page visit. A press of the buy button is not a sale: only Stripe shows sales."
      } : {})
    },
    today: dayLine(counts, now, presses, salesPage)
  };
}

// One line for one day: the running totals as they stand at this count. `total` is every page view of
// the site. A site with something to buy also has `sales_page` (views of the sales page), `sample`
// (free sample presses) and `buy` (buy button presses). A press counter is told apart by its name in
// tools/page-views.config.json: it holds "buy" or "sample".
export function dayLine(counts, now = new Date(), presses = null, salesPage = "") {
  const line = { date: now.toISOString().slice(0, 10), total: Object.values(counts).reduce((sum, n) => sum + n, 0) };
  if (salesPage && Object.prototype.hasOwnProperty.call(counts, salesPage)) line.sales_page = counts[salesPage];
  for (const p of presses || []) {
    if (/buy/i.test(p.key || "")) line.buy = p.count;
    else if (/sample/i.test(p.key || "")) line.sample = p.count;
  }
  return line;
}

// Puts today's line into the list of day lines: it takes the place of an earlier line for the same day,
// the list stays in date order, and only the newest DAYS_KEPT lines are kept. Lines that are not a
// date and a number are dropped.
export function withDay(byDay, line) {
  const good = (Array.isArray(byDay) ? byDay : []).filter((d) => d && /^\d{4}-\d{2}-\d{2}$/.test(d.date) && Number.isFinite(d.total) && d.date !== line.date);
  return [...good, line].sort((a, b) => a.date.localeCompare(b.date)).slice(-DAYS_KEPT);
}

const BY_DAY_NOTE = "One line for each day the count ran: the running totals at the last count of that day (UTC), so the rise from one line to the next is roughly what that day brought. 'total' is all page views; 'sales_page', 'sample' and 'buy' are the sales page, the free sample and the buy button. Pages opened and buttons pressed, not people and not sales.";

const figures = (pv) => JSON.stringify(pv ? { total: pv.total, top: pv.top, presses: pv.presses || [] } : null);

// Puts the summaries onto the matching businesses. Returns true when a figure really changed, or when
// today has no day line yet (the first count of a new day is saved even if nothing moved).
export function applyToData(data, summaries) {
  let changed = false;
  for (const venture of data.ventures || []) {
    const s = summaries[venture.id];
    if (!s) continue;
    const before = venture.page_views && Array.isArray(venture.page_views.by_day) ? venture.page_views.by_day : [];
    const after = s.today ? withDay(before, s.today) : before;
    const sameDays = JSON.stringify(before) === JSON.stringify(after);
    if (venture.visitors === s.visitors && figures(venture.page_views) === figures(s.page_views) && sameDays) continue;
    venture.visitors = s.visitors;
    venture.page_views = after.length ? { ...s.page_views, by_day: after, by_day_note: BY_DAY_NOTE } : s.page_views;
    changed = true;
  }
  return changed;
}

async function main() {
  const check = process.argv.includes("--check");
  const config = JSON.parse(await readFile(CONFIG_FILE, "utf8"));
  const service = String(config.service || "").replace(/\/+$/, "");
  const text = await readFile(DATA_FILE, "utf8");
  const data = JSON.parse(text);
  // The sales page of each business that sells something, by its folder name in tools/shop.config.json.
  let shop = {};
  try { shop = JSON.parse(await readFile(SHOP_FILE, "utf8")); } catch { shop = {}; }
  // "--keep <file>" also writes what was counted into that file, and "--from <file>" puts an earlier count
  // onto data.json without asking the counting service again. The workflow counts once (about two minutes)
  // and, if another run saved to the repository meanwhile, puts the same count onto the fresh data.json in
  // a second or two. Before 1 Dec 2026 it counted again for each try and lost the race three times running.
  const arg = (name) => { const i = process.argv.indexOf(name); return i > -1 ? process.argv[i + 1] || "" : ""; };
  const keep = arg("--keep");
  const from = arg("--from");
  let summaries = {};
  if (from) {
    summaries = JSON.parse(await readFile(from, "utf8"));
    console.log("Using the count already made in this run.");
  }
  for (const [id, site] of from ? [] : Object.entries(config.sites || {})) {
    if (!(data.ventures || []).some((v) => v.id === id)) { console.log(`${id}: not a business on the dashboard, skipped.`); continue; }
    const xml = await readFile(path.join(ROOT, "sites", id, "sitemap.xml"), "utf8");
    const counts = {};
    for (const key of keysFromSitemap(xml, id, site.address)) {
      counts[key] = await readCounterPatiently(service, site.space, key);
      await sleep(PAUSE_MS);
    }
    const presses = [];
    for (const [key, what] of Object.entries(site.presses || {})) {
      presses.push({ key, what: String(what), count: await readCounterPatiently(service, site.space, key) });
      await sleep(PAUSE_MS);
    }
    let salesPage = shop[id] && typeof shop[id].folder === "string" && shop[id].pay_link ? shop[id].folder : "";
    // A business whose pack is not in tools/shop.config.json names its sales page and its own settings file
    // in tools/page-views.config.json ("sales_page", "pack_settings"). It counts once that file has a pay link.
    if (!salesPage && typeof site.sales_page === "string" && site.sales_page) {
      let pack = {};
      try { pack = JSON.parse(await readFile(path.join(ROOT, "tools", path.basename(String(site.pack_settings || ""))), "utf8")); } catch { pack = {}; }
      if (pack.pay_link) salesPage = site.sales_page;
    }
    summaries[id] = summarise(counts, new Date(), presses, salesPage);
    console.log(`${id}: ${summaries[id].visitors} across ${Object.keys(counts).length} pages.`);
    for (const p of summaries[id].page_views.top) console.log(`  ${p.page}: ${p.views}`);
    for (const p of presses) console.log(`  ${p.what}: ${p.count}`);
  }
  if (keep) await writeFile(keep, JSON.stringify(summaries));
  if (check) { console.log("Check only: nothing saved."); return; }
  if (!applyToData(data, summaries)) { console.log("No figure changed, so data.json was left alone."); return; }
  await writeFile(DATA_FILE, JSON.stringify(data, null, 2) + (text.endsWith("\n") ? "\n" : ""));
  console.log("Saved the new page view figures to data.json.");
}

if (process.argv[1] && path.resolve(process.argv[1]) === fileURLToPath(import.meta.url)) {
  main().catch((err) => { console.error("Page views were not updated: " + err.message); process.exit(1); });
}
