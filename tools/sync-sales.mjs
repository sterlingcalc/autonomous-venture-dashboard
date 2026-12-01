#!/usr/bin/env node
// Sales sync for the phone dashboard.
//
// Reads sales from Stripe, Shopify and WooCommerce and writes the totals into the
// "sales" block of data.json at the top of this repository. It is run every 15 minutes
// by .github/workflows/sync-sales.yml, and can be run by hand:  node tools/sync-sales.mjs
//
// Rules this script keeps:
//  - Only shops that belong to a business built in this lab are read. A shop is read only when
//    tools/sales-sync.config.json links it to a business listed under "ventures" in data.json.
//    Any other shop is ignored, even if its keys have been saved. Older, outside shops stay out.
//  - A shop whose keys are not set is skipped quietly. Nothing fails.
//  - The lab can have more than one Stripe account (one for each business). Each is listed under
//    "stripe_accounts" in the settings file with the NAME of the repository secret that holds its
//    key (never the key itself) and the business it belongs to. Each is read with its own key and
//    shown under its own business.
//  - This repository is public, so only amounts, times and the shop name are written.
//    No customer names, emails, order numbers, shop addresses or keys ever reach a file or the log.
//  - Only the "sales" block is touched. Every other line of data.json is left exactly as it was.
//  - The file is only rewritten when a figure has really changed.
//  - Money is only counted once it is paid. Refunds are taken off. Test payments are ignored.

import { readFile, writeFile } from "node:fs/promises";
import path from "node:path";
import { fileURLToPath } from "node:url";

const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "..");
const DATA_FILE = path.join(ROOT, "data.json");
const CONFIG_FILE = path.join(ROOT, "tools", "sales-sync.config.json");

const TIME_ZONE = "Europe/London";
const DAYS = 30;
const MAX_PAGES = 50;
const SHOPIFY_API_VERSION = "2026-01";

const PLATFORMS = [
  { id: "stripe", name: "Stripe" },
  { id: "shopify", name: "Shopify" },
  { id: "woocommerce", name: "WooCommerce" },
];

// ---------- time ----------

function zoneParts(ms) {
  const fmt = new Intl.DateTimeFormat("en-GB", {
    timeZone: TIME_ZONE, hourCycle: "h23",
    year: "numeric", month: "2-digit", day: "2-digit",
    hour: "2-digit", minute: "2-digit", second: "2-digit",
  });
  const out = {};
  for (const p of fmt.formatToParts(new Date(ms))) if (p.type !== "literal") out[p.type] = Number(p.value);
  return out;
}

function zoneOffsetMs(ms) {
  const p = zoneParts(ms);
  return Date.UTC(p.year, p.month - 1, p.day, p.hour, p.minute, p.second) - Math.floor(ms / 1000) * 1000;
}

// The moment (in UTC) that the UK day began, `daysBack` days before the day containing `ms`.
export function dayStart(ms, daysBack = 0) {
  const p = zoneParts(ms);
  const guess = Date.UTC(p.year, p.month - 1, p.day - daysBack);
  return guess - zoneOffsetMs(guess - zoneOffsetMs(guess));
}

const isoSeconds = (ms) => new Date(Math.floor(ms / 1000) * 1000).toISOString().replace(".000Z", "Z");
const isoMinute = (ms) => isoSeconds(Math.floor(ms / 60000) * 60000);

// ---------- fetching ----------

class SyncProblem extends Error {
  constructor(note) { super(note); this.note = note; }
}

const sleep = (ms) => new Promise((r) => setTimeout(r, ms));

// Makes one web request with two retries. Error messages never include the address or any key.
async function request(http, url, options, label) {
  let lastStatus = 0;
  for (let attempt = 0; attempt < 3; attempt++) {
    if (attempt) await sleep(http.retryDelayMs ?? 1500 * attempt);
    let res;
    try {
      res = await http.fetch(url, { ...options, signal: AbortSignal.timeout(20000) });
    } catch {
      lastStatus = 0;
      continue;
    }
    if (res.ok) return res;
    lastStatus = res.status;
    if (res.status === 429 || res.status >= 500) continue;
    break;
  }
  if (lastStatus === 401 || lastStatus === 403) {
    throw new SyncProblem(`${label} did not accept the key. Check the key is right and can read orders.`);
  }
  if (lastStatus === 404) throw new SyncProblem(`${label} could not be found at the address given. Check the address.`);
  if (lastStatus === 0) throw new SyncProblem(`${label} could not be reached. It will be tried again at the next check.`);
  throw new SyncProblem(`${label} gave an error (code ${lastStatus}). It will be tried again at the next check.`);
}

async function json(res, label) {
  try { return await res.json(); }
  catch { throw new SyncProblem(`${label} sent back something that could not be read.`); }
}

// Whole "hundredths" of the main unit, so pounds and pence add up exactly.
const toHundredths = (amount) => Math.round(Number(amount) * 100);

const STRIPE_NO_DECIMALS = new Set(["BIF", "CLP", "DJF", "GNF", "JPY", "KMF", "KRW", "MGA", "PYG", "RWF", "UGX", "VND", "VUV", "XAF", "XOF", "XPF"]);
const STRIPE_THREE_DECIMALS = new Set(["BHD", "JOD", "KWD", "OMR", "TND"]);

// Each fetcher returns a list of paid sales: { time (ms), hundredths, currency }.

async function fetchStripe(env, since, http, shop) {
  const key = env[shop?.secret || "STRIPE_SECRET_KEY"].trim();
  if (/^(sk|rk)_test_/.test(key)) {
    throw new SyncProblem("That is a Stripe test key, so there are no real sales to count. Add the live key instead.");
  }
  const sales = [];
  let after = "";
  for (let page = 0; page < MAX_PAGES; page++) {
    const url = `https://api.stripe.com/v1/charges?limit=100&created[gte]=${Math.floor(since / 1000)}` +
      (after ? `&starting_after=${encodeURIComponent(after)}` : "");
    const body = await json(await request(http, url, { headers: { Authorization: `Bearer ${key}` } }, "Stripe"), "Stripe");
    const rows = Array.isArray(body.data) ? body.data : [];
    for (const c of rows) {
      if (!c.paid || c.status !== "succeeded" || c.captured === false || c.livemode === false) continue;
      const currency = String(c.currency || "").toUpperCase();
      const net = Number(c.amount || 0) - Number(c.amount_refunded || 0);
      if (!(net > 0) || !currency) continue;
      const hundredths = STRIPE_NO_DECIMALS.has(currency) ? net * 100
        : STRIPE_THREE_DECIMALS.has(currency) ? Math.round(net / 10) : net;
      sales.push({ time: Number(c.created) * 1000, hundredths, currency });
    }
    if (!body.has_more || !rows.length) break;
    after = rows[rows.length - 1].id;
  }
  return sales;
}

function shopifyHost(raw) {
  let host = String(raw).trim().toLowerCase().replace(/^https?:\/\//, "").replace(/\/.*$/, "");
  if (/^[a-z0-9][a-z0-9-]*$/.test(host)) host += ".myshopify.com";
  if (!/^[a-z0-9][a-z0-9-]*\.myshopify\.com$/.test(host)) {
    throw new SyncProblem("The Shopify shop address should look like your-shop.myshopify.com.");
  }
  return host;
}

async function shopifyToken(env, host, http) {
  if (env.SHOPIFY_ACCESS_TOKEN) return env.SHOPIFY_ACCESS_TOKEN.trim();
  // Newer Shopify apps have no fixed token. They swap a client ID and secret for a one-day token.
  const res = await request(http, `https://${host}/admin/oauth/access_token`, {
    method: "POST",
    headers: { "Content-Type": "application/x-www-form-urlencoded" },
    body: new URLSearchParams({
      grant_type: "client_credentials",
      client_id: env.SHOPIFY_CLIENT_ID.trim(),
      client_secret: env.SHOPIFY_CLIENT_SECRET.trim(),
    }).toString(),
  }, "Shopify");
  const body = await json(res, "Shopify");
  if (!body.access_token) throw new SyncProblem("Shopify did not accept the key. Check the key is right and can read orders.");
  return body.access_token;
}

async function fetchShopify(env, since, http) {
  const host = shopifyHost(env.SHOPIFY_STORE_DOMAIN);
  const token = await shopifyToken(env, host, http);
  const query = `query Orders($q: String!, $after: String) {
    orders(first: 250, after: $after, query: $q, sortKey: CREATED_AT, reverse: true) {
      pageInfo { hasNextPage endCursor }
      nodes { createdAt cancelledAt test displayFinancialStatus currentTotalPriceSet { shopMoney { amount currencyCode } } }
    }
  }`;
  const sales = [];
  let after = null;
  for (let page = 0; page < MAX_PAGES; page++) {
    const res = await request(http, `https://${host}/admin/api/${SHOPIFY_API_VERSION}/graphql.json`, {
      method: "POST",
      headers: { "Content-Type": "application/json", "X-Shopify-Access-Token": token },
      body: JSON.stringify({ query, variables: { q: `created_at:>='${isoSeconds(since)}'`, after } }),
    }, "Shopify");
    const body = await json(res, "Shopify");
    const orders = body?.data?.orders;
    if (!orders) {
      const denied = JSON.stringify(body?.errors || "").toLowerCase().includes("access denied");
      throw new SyncProblem(denied
        ? "Shopify did not accept the key. Check the key is right and can read orders."
        : "Shopify gave an error. It will be tried again at the next check.");
    }
    for (const o of orders.nodes || []) {
      if (o.test || o.cancelledAt) continue;
      if (o.displayFinancialStatus !== "PAID" && o.displayFinancialStatus !== "PARTIALLY_REFUNDED") continue;
      const money = o.currentTotalPriceSet?.shopMoney;
      const hundredths = toHundredths(money?.amount);
      if (!(hundredths > 0) || !money?.currencyCode) continue;
      sales.push({ time: Date.parse(o.createdAt), hundredths, currency: String(money.currencyCode).toUpperCase() });
    }
    if (!orders.pageInfo?.hasNextPage) break;
    after = orders.pageInfo.endCursor;
  }
  return sales;
}

async function fetchWoo(env, since, http) {
  const base = String(env.WOO_URL).trim().replace(/\/+$/, "");
  if (!/^https:\/\/[^\s/]+/i.test(base)) {
    throw new SyncProblem("The WooCommerce shop address must start with https://");
  }
  const key = env.WOO_CONSUMER_KEY.trim();
  const secret = env.WOO_CONSUMER_SECRET.trim();
  const basic = "Basic " + Buffer.from(`${key}:${secret}`).toString("base64");
  const sales = [];
  let keysInAddress = false; // some web hosts throw away the sign-in header, so fall back to the other allowed way
  for (let page = 1; page <= MAX_PAGES; page++) {
    const params = new URLSearchParams({
      after: isoSeconds(since).replace("Z", ""), dates_are_gmt: "true",
      per_page: "100", page: String(page), orderby: "date", order: "desc",
      _fields: "id,status,currency,total,date_created_gmt,refunds",
    });
    const call = () => {
      const p = new URLSearchParams(params);
      if (keysInAddress) { p.set("consumer_key", key); p.set("consumer_secret", secret); }
      return request(http, `${base}/wp-json/wc/v3/orders?${p}`,
        keysInAddress ? {} : { headers: { Authorization: basic } }, "WooCommerce");
    };
    let res;
    try { res = await call(); }
    catch (err) {
      if (keysInAddress || !/did not accept the key/.test(err.message)) throw err;
      keysInAddress = true;
      res = await call();
    }
    const rows = await json(res, "WooCommerce");
    if (!Array.isArray(rows)) throw new SyncProblem("WooCommerce sent back something that could not be read.");
    for (const o of rows) {
      if (o.status !== "processing" && o.status !== "completed") continue;
      let hundredths = toHundredths(o.total);
      for (const r of o.refunds || []) hundredths += toHundredths(r.total); // refund totals are negative
      const time = Date.parse(String(o.date_created_gmt || "") + "Z");
      if (!(hundredths > 0) || !o.currency || Number.isNaN(time)) continue;
      sales.push({ time, hundredths, currency: String(o.currency).toUpperCase() });
    }
    if (rows.length < 100) break;
  }
  return sales;
}

// Says whether each shop has its keys. "partly" means some keys are there but not all.
function setupState(shop, env) {
  const has = (k) => Boolean(env[k] && String(env[k]).trim());
  const id = shop.kind;
  if (id === "stripe") return has(shop.secret || "STRIPE_SECRET_KEY") ? "ready" : "none";
  if (id === "shopify") {
    const token = has("SHOPIFY_ACCESS_TOKEN") || (has("SHOPIFY_CLIENT_ID") && has("SHOPIFY_CLIENT_SECRET"));
    if (has("SHOPIFY_STORE_DOMAIN") && token) return "ready";
    return has("SHOPIFY_STORE_DOMAIN") || has("SHOPIFY_ACCESS_TOKEN") || has("SHOPIFY_CLIENT_ID") || has("SHOPIFY_CLIENT_SECRET") ? "partly" : "none";
  }
  const keys = ["WOO_URL", "WOO_CONSUMER_KEY", "WOO_CONSUMER_SECRET"];
  if (keys.every(has)) return "ready";
  return keys.some(has) ? "partly" : "none";
}

const FETCHERS = { stripe: fetchStripe, shopify: fetchShopify, woocommerce: fetchWoo };

// The name of a repository secret that may hold a Stripe key for one lab business.
// Only names of this shape are ever read, so the settings file cannot point at any other secret.
const STRIPE_SECRET_NAME = /^STRIPE_KEY_[A-Z0-9_]{1,60}$/;

const slug = (name) => String(name).toLowerCase().replace(/[^a-z0-9]+/g, "-").replace(/^-+|-+$/g, "");

// The list of shops to look at. Usually one line for each kind of shop. When the settings file
// lists "stripe_accounts", there is one Stripe line for each account instead of the single one.
export function shopList(config = {}) {
  const accounts = (Array.isArray(config.stripe_accounts) ? config.stripe_accounts : [])
    .map((a) => ({ secret: String(a?.secret || "").trim(), venture: String(a?.venture || "").trim() }))
    .filter((a) => STRIPE_SECRET_NAME.test(a.secret) && a.venture);
  const seen = new Set();
  const list = [];
  for (const { id, name } of PLATFORMS) {
    if (id === "stripe" && accounts.length) {
      for (const a of accounts) {
        const shopId = `stripe-${slug(a.venture)}`;
        if (seen.has(shopId) || seen.has(a.secret)) continue; // one line for each business and for each key
        seen.add(shopId); seen.add(a.secret);
        list.push({ id: shopId, kind: "stripe", name, wanted: a.venture, secret: a.secret });
      }
      continue;
    }
    list.push({ id, kind: id, name, wanted: String(config.ventures?.[id] || "").trim() });
  }
  return list;
}

// ---------- adding up ----------

const emptyPeriod = () => ({ total: 0, orders: 0 });
const pounds = (hundredths) => Math.round(hundredths) / 100;

function summarise(sales, now, currency) {
  const starts = { today: dayStart(now, 0), last_7_days: dayStart(now, 6), last_30_days: dayStart(now, DAYS - 1) };
  const sums = { today: [0, 0], last_7_days: [0, 0], last_30_days: [0, 0] };
  const others = new Map();
  for (const s of sales) {
    if (s.time < starts.last_30_days || s.time > now + 60000) continue;
    if (s.currency !== currency) {
      const o = others.get(s.currency) || [0, 0];
      o[0] += s.hundredths; o[1] += 1;
      others.set(s.currency, o);
      continue;
    }
    for (const period of Object.keys(sums)) {
      if (s.time >= starts[period]) { sums[period][0] += s.hundredths; sums[period][1] += 1; }
    }
  }
  const out = {};
  for (const period of Object.keys(sums)) out[period] = { total: pounds(sums[period][0]), orders: sums[period][1] };
  out.other_currencies = [...others.entries()].sort(([a], [b]) => a.localeCompare(b))
    .map(([code, [h, n]]) => ({ currency: code, total: pounds(h), orders: n }));
  return out;
}

function addUp(platforms) {
  const out = {};
  for (const period of ["today", "last_7_days", "last_30_days"]) {
    let h = 0, n = 0;
    for (const p of platforms) { h += toHundredths(p[period]?.total || 0); n += Number(p[period]?.orders || 0); }
    out[period] = { total: pounds(h), orders: n };
  }
  const others = new Map();
  for (const p of platforms) for (const o of p.other_currencies || []) {
    const cur = others.get(o.currency) || [0, 0];
    cur[0] += toHundredths(o.total); cur[1] += Number(o.orders || 0);
    others.set(o.currency, cur);
  }
  out.other_currencies = [...others.entries()].sort(([a], [b]) => a.localeCompare(b))
    .map(([code, [h, n]]) => ({ currency: code, total: pounds(h), orders: n }));
  return out;
}

// ---------- changing only the "sales" block of the file ----------

// Finds where the value of a top-level key starts and ends in the text of a JSON file.
export function findTopLevelValue(text, key) {
  let i = 0;
  const ws = () => { while (i < text.length && /\s/.test(text[i])) i++; };
  const readString = () => {
    const start = i; i++;
    while (i < text.length && text[i] !== '"') i += text[i] === "\\" ? 2 : 1;
    i++;
    return JSON.parse(text.slice(start, i));
  };
  const skipValue = () => {
    if (text[i] === '"') { readString(); return; }
    if (text[i] === "{" || text[i] === "[") {
      let depth = 0;
      while (i < text.length) {
        const ch = text[i];
        if (ch === '"') { readString(); continue; }
        if (ch === "{" || ch === "[") depth++;
        if (ch === "}" || ch === "]") { depth--; if (depth === 0) { i++; return; } }
        i++;
      }
      return;
    }
    while (i < text.length && !/[\s,}\]]/.test(text[i])) i++;
  };
  ws();
  if (text[i] !== "{") return null;
  i++;
  let lastValueEnd = -1;
  for (;;) {
    ws();
    if (text[i] === "}" || i >= text.length) return { found: false, lastValueEnd, closeAt: i };
    const name = readString();
    ws(); i++; ws(); // step over the colon
    const start = i;
    skipValue();
    if (name === key) return { found: true, start, end: i };
    lastValueEnd = i;
    ws();
    if (text[i] === ",") i++;
  }
}

export function putSalesBlock(text, sales) {
  const value = JSON.stringify(sales, null, 2).replace(/\n/g, "\n  ");
  const spot = findTopLevelValue(text, "sales");
  let out = null;
  if (spot?.found) out = text.slice(0, spot.start) + value + text.slice(spot.end);
  else if (spot && spot.lastValueEnd >= 0) {
    out = text.slice(0, spot.lastValueEnd) + ',\n  "sales": ' + value + "\n" + text.slice(spot.closeAt);
  }
  // Safety net: if the careful edit did not produce the right file, rewrite the whole file instead.
  const wanted = { ...JSON.parse(text), sales };
  try {
    if (out !== null && JSON.stringify(JSON.parse(out)) === JSON.stringify(wanted)) return out;
  } catch { /* fall through */ }
  return JSON.stringify(wanted, null, 2) + (text.endsWith("\n") ? "\n" : "");
}

// ---------- the sync itself ----------

export async function runSync({ env, dataText, config = {}, now = Date.now(), http = { fetch }, log = () => {} }) {
  const data = JSON.parse(dataText);
  const old = data.sales && typeof data.sales === "object" ? data.sales : null;
  const currency = String(config.currency || "GBP").toUpperCase();
  const recentLimit = Number.isInteger(config.recent_sales_to_show) ? config.recent_sales_to_show : 10;
  const since = dayStart(now, DAYS - 1);
  const labVentures = new Set((Array.isArray(data.ventures) ? data.ventures : []).map((v) => String(v?.name || "").trim()).filter(Boolean));
  const warnings = [];
  const platforms = [];
  let recent = [];

  for (const shop of shopList(config)) {
    const { id, name, wanted } = shop;
    // Only a shop linked to a business that exists in this lab may be read.
    const venture = labVentures.has(wanted) ? wanted : "";
    const before = old?.platforms?.find((p) => p.id === id);
    const state = venture ? setupState(shop, env) : "unlinked";
    const label = shop.secret && venture ? `${name} for ${venture}` : name; // for the log only
    const entry = {
      id, name, venture, status: "not_set_up", note: "",
      today: emptyPeriod(), last_7_days: emptyPeriod(), last_30_days: emptyPeriod(), other_currencies: [],
    };

    if (state === "unlinked") {
      log(`${label}: not linked to a lab business, so it is not read.`);
    } else if (state === "none") {
      log(`${label}: no keys set, skipped.`);
    } else if (state === "partly") {
      entry.note = `Some of the ${name} details are missing, so it was skipped.`;
      log(`${label}: some details are missing, skipped.`);
    } else {
      try {
        const sales = await FETCHERS[shop.kind](env, since, http, shop);
        Object.assign(entry, summarise(sales, now, currency), { status: "connected" });
        for (const s of sales) {
          if (s.time >= since) recent.push({ time: isoMinute(s.time), platform: name, venture, amount: pounds(s.hundredths), currency: s.currency, _t: s.time });
        }
        log(`${label}: ${entry.last_30_days.orders} paid orders in the last ${DAYS} days.`);
      } catch (err) {
        const note = err instanceof SyncProblem ? err.note : `${name} could not be read. It will be tried again at the next check.`;
        // Keep the last good figures on screen rather than showing zero.
        if (before) for (const k of ["today", "last_7_days", "last_30_days", "other_currencies"]) if (before[k]) entry[k] = before[k];
        for (const r of old?.recent || []) if (r.platform === name && (r.venture || "") === venture) recent.push({ ...r, _t: Date.parse(r.time) });
        Object.assign(entry, { status: "problem", note });
        warnings.push(note);
        log(`${label}: ${note}`);
      }
    }
    platforms.push(entry);
  }

  recent.sort((a, b) => b._t - a._t);
  recent = recent.slice(0, Math.max(0, recentLimit)).map(({ _t, ...rest }) => rest);

  const figures = { currency, ...addUp(platforms), platforms, recent };
  const { last_updated: oldStamp, ...oldFigures } = old || {};
  const changed = !old || JSON.stringify(oldFigures) !== JSON.stringify(figures);
  if (!changed) return { changed: false, text: dataText, warnings, sales: old };

  const sales = { last_updated: isoSeconds(now), ...figures };
  return { changed: true, text: putSalesBlock(dataText, sales), warnings, sales };
}

async function main() {
  const dataText = await readFile(DATA_FILE, "utf8");
  let config = {};
  try { config = JSON.parse(await readFile(CONFIG_FILE, "utf8")); }
  catch { console.log("No settings file found, using the usual settings."); }

  const result = await runSync({ env: process.env, dataText, config, log: (line) => console.log(line) });
  for (const w of result.warnings) console.log(`::warning::${w}`);
  if (!result.changed) { console.log("Nothing has changed, so nothing was saved."); return; }
  await writeFile(DATA_FILE, result.text);
  console.log("Sales figures changed. Saved the new figures to data.json.");
}

if (process.argv[1] && path.resolve(process.argv[1]) === fileURLToPath(import.meta.url)) {
  main().catch((err) => {
    // Never print the full error: it could contain a shop address.
    console.error("::error::The sales check stopped: " + (err instanceof SyncProblem ? err.note : err.name || "unexpected error"));
    process.exit(1);
  });
}
