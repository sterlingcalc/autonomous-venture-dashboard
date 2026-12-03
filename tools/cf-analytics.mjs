#!/usr/bin/env node
// Reads the last 7 days of traffic for each business with its own address from Cloudflare's
// GraphQL Analytics API and writes it into "traffic_7d" in VENTURES.json.
//
// It needs the repository secret CF_ANALYTICS_TOKEN: a READ-ONLY Cloudflare key (Account Analytics:
// Read, Zone Analytics: Read, Zone: Read, limited to the lab's own domains). Without it, it says so
// and changes nothing. It never prints the key, a zone number or an account number, and writes
// only totals into the file. Cloudflare's figures include search engine robots.
//
//   CF_ANALYTICS_TOKEN=... node tools/cf-analytics.mjs
import { readFile, writeFile } from "node:fs/promises";
import path from "node:path";
import { fileURLToPath } from "node:url";

const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "..");
const API = "https://api.cloudflare.com/client/v4";
const QUERY = `query($zone: String!, $from: Date!, $to: Date!) {
  viewer { zones(filter: { zoneTag: $zone }) {
    httpRequests1dGroups(limit: 10, filter: { date_geq: $from, date_leq: $to }, orderBy: [date_ASC]) {
      dimensions { date } sum { requests pageViews } uniq { uniques }
    } } } }`;

export function dates(nowIso) {
  // The 7 whole days before today (UTC): today is still filling up.
  const end = Date.parse(nowIso.slice(0, 10) + "T00:00:00Z") - 86400000;
  const day = (ms) => new Date(ms).toISOString().slice(0, 10);
  return { from: day(end - 6 * 86400000), to: day(end) };
}

export function total(groups, range, nowIso) {
  const g = Array.isArray(groups) ? groups : [];
  const add = (f) => g.reduce((n, x) => n + (Number(f(x)) || 0), 0);
  return {
    from: range.from, to: range.to, days_with_figures: g.length,
    requests: add((x) => x.sum && x.sum.requests),
    page_views: add((x) => x.sum && x.sum.pageViews),
    // Each day's visitors added up: someone who came on two days is counted twice.
    daily_visitors_added_up: add((x) => x.uniq && x.uniq.uniques),
    read_at: nowIso,
  };
}

async function call(http, token, url, init) {
  const r = await http(url, { ...init, headers: { Authorization: "Bearer " + token, "Content-Type": "application/json" } });
  const j = await r.json().catch(() => ({}));
  if (!r.ok || j.success === false || (j.errors && j.errors.length)) {
    const why = ((j.errors || [])[0] || {}).message || "reply " + r.status;
    throw new Error(String(why).replace(/[0-9a-f]{32}/gi, "(number hidden)"));
  }
  return j;
}

export async function readAll(registry, token, http, nowIso) {
  const range = dates(nowIso), notes = [];
  for (const v of registry.ventures || []) {
    if (!v.own_address || !v.domain) continue;
    try {
      const z = await call(http, token, API + "/zones?name=" + encodeURIComponent(v.domain), { method: "GET" });
      const zone = z.result && z.result[0] && z.result[0].id;
      if (!zone) { notes.push(v.id + ": the key cannot see this domain"); continue; }
      const q = await call(http, token, API + "/graphql", { method: "POST", body: JSON.stringify({ query: QUERY, variables: { zone, ...range } }) });
      const zones = (q.data && q.data.viewer && q.data.viewer.zones) || [];
      v.traffic_7d = total(zones[0] && zones[0].httpRequests1dGroups, range, nowIso);
      notes.push(v.id + ": " + v.traffic_7d.page_views + " page views, " + v.traffic_7d.requests + " requests");
    } catch (err) { notes.push(v.id + ": not read (" + err.message + ")"); }
  }
  return notes;
}

async function main() {
  const token = process.env.CF_ANALYTICS_TOKEN || "";
  if (!token) { console.log("CF_ANALYTICS_TOKEN is not saved, so Cloudflare traffic was not read. Nothing changed."); return; }
  const file = path.join(ROOT, "VENTURES.json");
  const registry = JSON.parse(await readFile(file, "utf8"));
  const before = JSON.stringify(registry.ventures.map((v) => ({ ...(v.traffic_7d || {}), read_at: "" })));
  const now = new Date().toISOString().replace(/\.\d+Z$/, "Z");
  const notes = await readAll(registry, token, fetch, now);
  notes.forEach((n) => console.log(n));
  if (JSON.stringify(registry.ventures.map((v) => ({ ...(v.traffic_7d || {}), read_at: "" }))) === before) { console.log("No figure changed."); return; }
  registry.updated = now;
  await writeFile(file, JSON.stringify(registry, null, 2) + "\n");
  console.log("VENTURES.json updated with Cloudflare traffic.");
}

if (process.argv[1] && path.resolve(process.argv[1]) === fileURLToPath(import.meta.url)) {
  main().catch((err) => { console.error("Cloudflare traffic was not read: " + err.message); process.exit(1); });
}
