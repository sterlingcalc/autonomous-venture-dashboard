#!/usr/bin/env node
// Writes VENTURES.json: one short line of facts for each business, for the lab's own runs, the
// health check and the phone app. It is made from data.json (name, status, address, page views)
// and tools/ventures.config.json (launch day, main figure). Never edit VENTURES.json by hand.
//
//   node tools/ventures.mjs            write VENTURES.json (only if something changed)
//   node tools/ventures.mjs --check    fail if a business, its status or its address is out of step
//
// "traffic_7d" on each business belongs to tools/cf-analytics.mjs and is kept as it is here.
import { readFile, writeFile } from "node:fs/promises";
import path from "node:path";
import { fileURLToPath } from "node:url";

const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "..");
const SHARED = "https://sterlingcalc.github.io/autonomous-venture-dashboard/";

// "Live" -> live, anything paused, stuck or offline -> paused, everything else -> building.
export function statusOf(text) {
  const s = String(text || "").toLowerCase();
  if (/pause|stuck|offline|error|closed/.test(s)) return "paused";
  if (/live|earning/.test(s)) return "live";
  return "building";
}

// Page views in the last 7 days, from the running totals kept one line a day.
export function views7(byDay, today) {
  const lines = (Array.isArray(byDay) ? byDay : []).filter((l) => l && l.date && Number.isFinite(Number(l.total)))
    .sort((a, b) => (a.date < b.date ? -1 : 1));
  if (!lines.length) return null;
  const last = lines[lines.length - 1];
  const from = new Date(Date.parse((today || last.date) + "T00:00:00Z") - 7 * 86400000).toISOString().slice(0, 10);
  const before = lines.filter((l) => l.date <= from).pop();
  // With less than a week of lines, everything counted so far is inside the week.
  return { page_views: Number(last.total) - (before ? Number(before.total) : 0), up_to: last.date, days_counted: before ? 7 : lines.length };
}

export function build(data, config, previous, nowIso) {
  const extra = (config && config.ventures) || {};
  const old = new Map(((previous && previous.ventures) || []).map((v) => [v.id, v]));
  const ventures = (data.ventures || []).map((v) => {
    const site = v.playbook && typeof v.playbook.site === "string" ? v.playbook.site : "";
    const e = extra[v.id] || {};
    let domain = "";
    try { domain = new URL(site).hostname; } catch { /* no address yet */ }
    const out = {
      id: v.id,
      name: v.name,
      status: statusOf(v.status),
      url: site,
      domain,
      own_address: !!site && !site.startsWith(SHARED),
      path: "sites/" + v.id + "/",
      launched: e.launched || null,
      primary_kpi: e.primary_kpi || null,
      page_views_7d: views7(v.page_views && v.page_views.by_day, nowIso.slice(0, 10)),
    };
    if (e.sales_page) { out.sales_page = e.sales_page; out.pay_link_starts = e.pay_link_starts || ""; }
    out.traffic_7d = (old.get(v.id) && old.get(v.id).traffic_7d) || null;
    return out;
  });
  return {
    _note: "One line of facts for each business. Written by tools/ventures.mjs from data.json and tools/ventures.config.json: never edit by hand. status is live, building or paused. page_views_7d comes from the sites' own page counters (pages opened, not people). traffic_7d comes from Cloudflare (tools/cf-analytics.mjs) and counts search engine robots too; it is empty until the CF_ANALYTICS_TOKEN secret is saved, and always empty for a site on the shared free address.",
    updated: nowIso,
    ventures,
  };
}

const core = (f) => JSON.stringify(((f && f.ventures) || []).map((v) => [v.id, v.name, v.status, v.url, v.launched, v.primary_kpi, v.sales_page || ""]));
const body = (f) => JSON.stringify((f && f.ventures) || []);

async function readJson(file, fallback) {
  try { return JSON.parse(await readFile(path.join(ROOT, file), "utf8")); } catch (err) { if (fallback !== undefined) return fallback; throw err; }
}

async function main() {
  const check = process.argv.includes("--check");
  const data = await readJson("data.json");
  const config = await readJson("tools/ventures.config.json");
  const previous = await readJson("VENTURES.json", null);
  const next = build(data, config, previous, new Date().toISOString().replace(/\.\d+Z$/, "Z"));
  const missing = next.ventures.filter((v) => !v.launched || !v.primary_kpi).map((v) => v.id);
  if (missing.length) { console.error("Add a line to tools/ventures.config.json for: " + missing.join(", ")); process.exit(1); }
  if (check) {
    if (core(previous) !== core(next)) { console.error("VENTURES.json is out of step with data.json. Run: node tools/ventures.mjs"); process.exit(1); }
    console.log("VENTURES.json is in step (" + next.ventures.length + " businesses)."); return;
  }
  if (previous && body(previous) === body(next)) { console.log("VENTURES.json: nothing changed."); return; }
  await writeFile(path.join(ROOT, "VENTURES.json"), JSON.stringify(next, null, 2) + "\n");
  console.log("VENTURES.json written: " + next.ventures.map((v) => v.id + " (" + v.status + ")").join(", "));
}

if (process.argv[1] && path.resolve(process.argv[1]) === fileURLToPath(import.meta.url)) {
  main().catch((err) => { console.error("VENTURES.json was not written: " + err.message); process.exit(1); });
}
