#!/usr/bin/env node
// Opens every business marked "live" in VENTURES.json and checks that it is really there and whole.
// Reads only: it presses nothing, buys nothing and adds nothing to the page counters (it does not
// run the pages' scripts). It writes its findings to the file named with --out, for the workflow.
//
// For each live business: the home page opens and has a title and real content; its page list
// (sitemap.xml) answers and lists pages; and, where it has its own address, robots.txt answers and
// a made-up address says "not found". A business that sells also has its sales page checked for
// the buy link.
//
//   node tools/venture-health.mjs --out /tmp/health.json
import { readFile, writeFile } from "node:fs/promises";
import path from "node:path";
import { fileURLToPath } from "node:url";

const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "..");

async function get(http, url) {
  // Three tries, in the foreground, a few seconds apart: one slow answer is not a site that is down.
  let last = { status: 0, text: "", error: "" };
  for (let i = 0; i < 3; i++) {
    try {
      const r = await http(url, { redirect: "follow", headers: { "User-Agent": "venture-lab-health-check" }, signal: AbortSignal.timeout(25000) });
      last = { status: r.status, text: await r.text(), error: "" };
      if (r.status < 500) return last;
    } catch (err) { last = { status: 0, text: "", error: String(err.message || err) }; }
    await new Promise((res) => setTimeout(res, 4000 * (i + 1)));
  }
  return last;
}

export async function checkOne(v, http, stamp) {
  const faults = [];
  const say = (what) => faults.push(what);
  const answer = (r) => (r.status ? "answered " + r.status : "did not answer (" + r.error + ")");

  const home = await get(http, v.url);
  if (home.status !== 200) say("The home page " + answer(home) + ".");
  else {
    if (!/<title>[^<]{3,}<\/title>/i.test(home.text)) say("The home page has no title.");
    if (home.text.length < 1500) say("The home page is nearly empty (" + home.text.length + " letters).");
    if (!/<\/html>\s*$/i.test(home.text)) say("The home page is cut short (no closing line).");
  }
  const map = await get(http, v.url + "sitemap.xml");
  if (map.status !== 200) say("The page list (sitemap.xml) " + answer(map) + ".");
  else if (!map.text.includes("<loc>" + v.url)) say("The page list does not list pages at " + v.url + ".");

  if (v.own_address) {
    const robots = await get(http, v.url + "robots.txt");
    if (robots.status !== 200 || !/sitemap:/i.test(robots.text)) say("robots.txt " + (robots.status === 200 ? "does not name the page list" : answer(robots)) + ".");
    const wrong = await get(http, v.url + "no-such-page-" + stamp + "/");
    if (wrong.status !== 404) say("A made-up address " + answer(wrong) + " where it should say 404 (not found).");
  }
  if (v.sales_page) {
    const sell = await get(http, v.url + v.sales_page);
    if (sell.status !== 200) say("The sales page " + answer(sell) + ".");
    else if (v.pay_link_starts && !sell.text.includes(v.pay_link_starts)) say("The sales page has no buy link.");
  }
  return { id: v.id, name: v.name, url: v.url, ok: faults.length === 0, faults };
}

export async function checkAll(registry, http, stamp) {
  const live = (registry.ventures || []).filter((v) => v.status === "live" && /^https:\/\//.test(v.url || ""));
  const results = [];
  for (const v of live) results.push(await checkOne(v, http, stamp));
  return results;
}

async function main() {
  const i = process.argv.indexOf("--out");
  const out = i > -1 ? process.argv[i + 1] : "";
  const registry = JSON.parse(await readFile(path.join(ROOT, "VENTURES.json"), "utf8"));
  const results = await checkAll(registry, fetch, Date.now());
  for (const r of results) console.log((r.ok ? "ok    " : "FAULT ") + r.name + (r.ok ? "" : "\n        " + r.faults.join("\n        ")));
  if (out) await writeFile(out, JSON.stringify({ checked_at: new Date().toISOString().replace(/\.\d+Z$/, "Z"), results }, null, 2));
  if (!results.length) { console.error("No live business with an address was found in VENTURES.json."); process.exit(1); }
}

if (process.argv[1] && path.resolve(process.argv[1]) === fileURLToPath(import.meta.url)) {
  main().catch((err) => { console.error("The health check could not run: " + err.message); process.exit(1); });
}
