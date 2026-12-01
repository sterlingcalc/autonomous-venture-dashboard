#!/usr/bin/env node
// Money ledger and tax pot for the phone dashboard.
//
// Reads ledger.json (every pound in and out) and tools/money.config.json (the tax assumptions),
// and writes the "money" block of data.json, which the app shows on its "Tax & Profit" screen:
// money in and out, profit, the tax pot, the investment pot, the growth budget and the safe-to-spend profit.
// Run it by hand after changing the ledger:   node tools/money.mjs
// GitHub also runs it when the ledger changes (.github/workflows/update-money.yml).
// To check the ledger without saving anything:  node tools/money.mjs --check
//
// Rules this script keeps:
//  - ledger.json is the one record of money. This script never changes it.
//  - Total profit, each business's "money in" and today's point on the profit chart are worked out
//    from the ledger, so they can never disagree with it.
//  - The tax pot is an estimate for budgeting. It is deliberately on the high side. It is not a tax return.
//  - The investment pot is a share of profit worked out before tax. The owner had it taken off the app on
//    1 Dec 2026, so "investment_percent" is 0 and nothing is held back for it. When a share is set, it never shrinks the
//    tax pot, because money put into investments is not a business cost. It is a budgeting figure, not advice.
//  - The growth budget is a share of all money received (10p in the £1), worked out before tax and before
//    the investment pot. It is the most the lab may spend on growing the businesses. A cost paid from it is
//    an ordinary "out" line marked "growth": true with a "why". A ledger that spends past the budget is refused.
//  - Profit put back (owner's rule, 30 Nov 2026): 10p of every £1 of total profit is added to the lab capital
//    the lab may spend ("capital_reinvest_percent" in money.config.json). There is nothing to add on a loss.
//  - Lab capital is money the owner puts into the lab to spend on the businesses (a "capital_in" line).
//    It is not a sale, not profit and not taxed, so it never touches money in, the tax pot, the investment
//    pot, the growth budget or the safe-to-spend profit. A cost paid from it is an ordinary "out" line marked
//    "capital": true with a "why" and the "pot" of the plan it comes from (tools/capital-plan.json).
//    A ledger that spends more capital than was put in, or more than a pot of the plan holds, is refused.
//  - This repository is public, so a ledger line must never hold a customer's name, an email address,
//    an order number or payout details. A line that looks like it holds an email address is refused.
//  - The "sales" block and every other part of data.json are left as they were.
//  - data.json is only rewritten when a figure has really changed.
//  - All sums are done in whole pence, so pennies never drift.

import { readFile, writeFile } from "node:fs/promises";
import path from "node:path";
import { fileURLToPath } from "node:url";

const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "..");
const DATA_FILE = path.join(ROOT, "data.json");
const LEDGER_FILE = path.join(ROOT, "ledger.json");
const CONFIG_FILE = path.join(ROOT, "tools", "money.config.json");
const PLAN_FILE = path.join(ROOT, "tools", "capital-plan.json");

const TIME_ZONE = "Europe/London";
const TYPES = ["in", "out", "tax_paid", "invested", "capital_in"];
const SHARED = "lab";            // a cost or payment that belongs to no single business
const RECENT_LINES = 50;         // how many ledger lines the app lists
const GROWTH_LINES = 100;        // how many growth budget lines the app lists
const CAPITAL_LINES = 100;       // how many lab capital lines the app lists
const HISTORY_DAYS = 60;         // how many days the profit chart keeps
const TRADING_ALLOWANCE_PENCE = 100000; // £1,000, checked on GOV.UK (see money.config.json)

// ---------- small helpers ----------

const pence = (pounds) => Math.round(Number(pounds) * 100);
const pounds = (p) => Math.round(p) / 100;
const isDay = (s) => typeof s === "string" && /^\d{4}-\d{2}-\d{2}$/.test(s) && !isNaN(Date.parse(s + "T00:00:00Z")) &&
  new Date(s + "T00:00:00Z").toISOString().slice(0, 10) === s;

// Today's date in the UK, as "2026-11-30".
export function ukDay(now = new Date()) {
  const parts = {};
  for (const p of new Intl.DateTimeFormat("en-GB", { timeZone: TIME_ZONE, year: "numeric", month: "2-digit", day: "2-digit" }).formatToParts(now)) {
    parts[p.type] = p.value;
  }
  return `${parts.year}-${parts.month}-${parts.day}`;
}

// The UK tax year a day falls in. It runs from 6 April to 5 April.
export function taxYearOf(day) {
  const y = Number(day.slice(0, 4));
  const start = day >= `${y}-04-06` ? y : y - 1;
  return {
    id: `${start}-${String((start + 1) % 100).padStart(2, "0")}`,
    label: `${start} to ${start + 1}`,
    starts: `${start}-04-06`,
    ends: `${start + 1}-04-05`,
    // Dates from GOV.UK: tell HMRC by 5 October after the tax year ends, and send the online
    // return and pay by 31 January after that.
    tell_hmrc_by: `${start + 1}-10-05`,
    pay_by: `${start + 2}-01-31`,
  };
}

const longDay = (day) => new Date(day + "T12:00:00Z").toLocaleDateString("en-GB", { day: "numeric", month: "long", year: "numeric", timeZone: "UTC" });

// ---------- checking the ledger ----------

// Returns a list of plain-English problems. An empty list means the ledger is fine.
// "growthPct" is the growth budget's share of money received. When it is given, a growth spend that
// would take the budget below zero on the day it was made is refused.
// "plan" is tools/capital-plan.json. When it is given, each capital spend must name one of its pots and fit inside it.
// "reinvestPct" is the share of total profit that is added to the lab capital (0 when left out).
export function checkLedger(ledger, ventureIds, today, growthPct, plan, reinvestPct = 0) {
  const problems = [];
  if (!ledger || !Array.isArray(ledger.entries)) return ["ledger.json must have a list called \"entries\"."];
  ledger.entries.forEach((e, i) => {
    const where = `Line ${i + 1}` + (e && e.what ? ` ("${String(e.what).slice(0, 40)}")` : "");
    if (!e || typeof e !== "object") { problems.push(`${where}: is not a ledger line.`); return; }
    if (!isDay(e.date)) problems.push(`${where}: "date" must be a real day written like 2026-11-30.`);
    else if (e.date > today) problems.push(`${where}: the date is in the future. Only record money once it has really moved.`);
    if (!TYPES.includes(e.type)) problems.push(`${where}: "type" must be "in", "out", "tax_paid", "invested" or "capital_in".`);
    const amount = Number(e.amount_gbp);
    if (typeof e.amount_gbp !== "number" || !isFinite(amount) || amount <= 0) problems.push(`${where}: "amount_gbp" must be a number above 0. Use "type" to say whether it came in or went out.`);
    else if (Math.abs(amount * 100 - Math.round(amount * 100)) > 1e-6) problems.push(`${where}: "amount_gbp" has more than 2 decimal places.`);
    if (e.venture !== SHARED && !ventureIds.includes(e.venture)) problems.push(`${where}: "venture" must be the id of a business in data.json (${ventureIds.join(", ") || "none yet"}) or "${SHARED}".`);
    if (typeof e.what !== "string" || e.what.trim().length < 3) problems.push(`${where}: "what" must say in plain English what the money was for.`);
    else if (e.what.length > 160) problems.push(`${where}: "what" is longer than 160 characters.`);
    else if (/[^\s@]+@[^\s@]+\.[^\s@]+/.test(e.what)) problems.push(`${where}: "what" looks like it holds an email address. This file is public, so leave private details out.`);
    if (e.type === "tax_paid" && e.tax_year !== undefined && !/^\d{4}-\d{2}$/.test(String(e.tax_year))) problems.push(`${where}: "tax_year" must look like 2026-27.`);
    if (e.growth !== undefined && e.growth !== true && e.growth !== false) problems.push(`${where}: "growth" must be true or left out.`);
    if (e.growth === true) {
      if (e.type !== "out" && e.type !== "in") problems.push(`${where}: only a cost ("out"), or money back from one ("in"), can be marked "growth".`);
      if (typeof e.why !== "string" || e.why.trim().length < 10) problems.push(`${where}: a growth budget line needs a "why" that says in plain English how it helps the lab.`);
      else if (e.why.length > 240) problems.push(`${where}: "why" is longer than 240 characters.`);
      else if (/[^\s@]+@[^\s@]+\.[^\s@]+/.test(e.why)) problems.push(`${where}: "why" looks like it holds an email address. This file is public, so leave private details out.`);
    } else if (e.capital === true) {
      if (e.type !== "out" && e.type !== "in") problems.push(`${where}: only a cost ("out"), or money back from one ("in"), can be marked "capital".`);
      if (typeof e.why !== "string" || e.why.trim().length < 10) problems.push(`${where}: a lab capital line needs a "why" that says in plain English how it helps the lab.`);
      else if (e.why.length > 240) problems.push(`${where}: "why" is longer than 240 characters.`);
      else if (/[^\s@]+@[^\s@]+\.[^\s@]+/.test(e.why)) problems.push(`${where}: "why" looks like it holds an email address. This file is public, so leave private details out.`);
      if (typeof e.pot !== "string" || !/^[a-z0-9-]{2,40}$/.test(e.pot)) problems.push(`${where}: a lab capital line needs a "pot": the id of the part of the plan in tools/capital-plan.json it comes from.`);
    } else if (e.why !== undefined && (e.growth === undefined || e.growth === false) && (e.capital === undefined || e.capital === false)) problems.push(`${where}: "why" is only for a line marked "growth": true or "capital": true.`);
    if (e.capital !== undefined && e.capital !== true && e.capital !== false) problems.push(`${where}: "capital" must be true or left out.`);
    if (e.capital === true && e.growth === true) problems.push(`${where}: a line is paid from the growth budget or from lab capital, never both.`);
    if (e.pot !== undefined && e.capital !== true) problems.push(`${where}: "pot" is only for a line marked "capital": true.`);
    if (e.type === "capital_in" && e.venture !== SHARED) problems.push(`${where}: capital put in by the owner belongs to the whole lab, so "venture" must be "${SHARED}".`);
    if (e.type === "capital_in" && (e.growth !== undefined || e.capital !== undefined)) problems.push(`${where}: a "capital_in" line takes no "growth" or "capital" mark.`);
  });
  if (!problems.length && growthPct !== undefined) problems.push(...checkGrowthLimit(ledger.entries, growthPct));
  const extra = problems.length ? 0 : reinvestShare(profitOf(ledger.entries), reinvestPct);
  if (!problems.length) problems.push(...checkCapitalLimit(ledger.entries, extra));
  if (!problems.length && plan !== undefined) problems.push(...checkPlan(plan, ledger.entries, extra));
  return problems;
}

const isGrowthSpend = (e) => e.growth === true && e.type === "out";
const isGrowthRefund = (e) => e.growth === true && e.type === "in";
const isCapitalIn = (e) => e.type === "capital_in";
const isCapitalSpend = (e) => e.capital === true && e.type === "out";
const isCapitalRefund = (e) => e.capital === true && e.type === "in";
// Money received from the businesses. Money back from a spend, and capital the owner put in, are not sales.
const isRevenue = (e) => e.type === "in" && e.growth !== true && e.capital !== true;
// The budget is rounded down to the penny, so it can never be a penny over.
const growthShare = (revenuePence, pct) => Math.floor(revenuePence * pct / 100 + 1e-9);
// Total profit in pence: every "in" line less every "out" line. Capital put in, tax paid and money invested are left out.
const profitOf = (list) => list.reduce((sum, e) => sum + (e.type === "in" ? pence(e.amount_gbp) : e.type === "out" ? -pence(e.amount_gbp) : 0), 0);
// The share of total profit that is added to the lab capital. Rounded down to the penny, and nothing on a loss.
const reinvestShare = (profitPence, pct) => (profitPence > 0 && pct > 0 ? Math.floor(profitPence * pct / 100 + 1e-9) : 0);

// Walks through the growth spends in date order. Each one must fit inside the budget as it stood that day:
// the share of all money received up to and including that day, less what was already spent.
function checkGrowthLimit(list, pct) {
  const problems = [];
  const gbp = (p) => "£" + (p / 100).toFixed(2);
  const spends = list.map((e, i) => ({ e, i })).filter((x) => isGrowthSpend(x.e)).sort((a, b) => (a.e.date < b.e.date ? -1 : a.e.date > b.e.date ? 1 : a.i - b.i));
  let spent = 0;
  for (const { e, i } of spends) {
    const revenue = list.filter((o) => isRevenue(o) && o.date <= e.date).reduce((sum, o) => sum + pence(o.amount_gbp), 0);
    const back = list.filter((o) => isGrowthRefund(o) && o.date <= e.date).reduce((sum, o) => sum + pence(o.amount_gbp), 0);
    const left = growthShare(revenue, pct) - (spent - back);
    const p = pence(e.amount_gbp);
    if (p > left) {
      problems.push(`Line ${i + 1} ("${String(e.what).slice(0, 40)}"): this growth spend of ${gbp(p)} is more than the growth budget had left on that day (${gbp(Math.max(0, left))}). The budget is ${pct}p of every £1 received.`);
    }
    spent += p;
  }
  return problems;
}

// Walks through the lab capital spends in date order. Each one must fit inside the capital that had been
// put in by that day, less what was already spent (money back from a spend counts as unspent again).
// "extra" is profit put back into the capital (see reinvestShare). It is worked out on the whole ledger, not day by day.
function checkCapitalLimit(list, extra = 0) {
  const problems = [];
  const gbp = (p) => "£" + (p / 100).toFixed(2);
  const spends = list.map((e, i) => ({ e, i })).filter((x) => isCapitalSpend(x.e)).sort((a, b) => (a.e.date < b.e.date ? -1 : a.e.date > b.e.date ? 1 : a.i - b.i));
  let spent = 0;
  for (const { e, i } of spends) {
    const putIn = list.filter((o) => isCapitalIn(o) && o.date <= e.date).reduce((sum, o) => sum + pence(o.amount_gbp), 0);
    const back = list.filter((o) => isCapitalRefund(o) && o.date <= e.date).reduce((sum, o) => sum + pence(o.amount_gbp), 0);
    const left = putIn + extra - (spent - back);
    const p = pence(e.amount_gbp);
    if (p > left) {
      problems.push(`Line ${i + 1} ("${String(e.what).slice(0, 40)}"): this lab capital spend of ${gbp(p)} is more than the lab capital had left on that day (${gbp(Math.max(0, left))}).`);
    }
    spent += p;
  }
  return problems;
}

// Checks the plan for the lab capital (tools/capital-plan.json) against the ledger: the pots must not add
// up to more than was put in, and no pot may have more spent from it than it holds.
// "extra" is profit put back into the capital, which the pots may share out as well.
export function checkPlan(plan, list, extra = 0) {
  const problems = [];
  const gbp = (p) => "£" + (p / 100).toFixed(2);
  if (!plan || !Array.isArray(plan.pots)) return ["tools/capital-plan.json must have a list called \"pots\"."];
  const seen = new Set();
  let planned = 0;
  for (const pot of plan.pots) {
    const where = `Capital plan pot "${pot && pot.id}"`;
    if (!pot || typeof pot.id !== "string" || !/^[a-z0-9-]{2,40}$/.test(pot.id)) { problems.push("tools/capital-plan.json: every pot needs a short \"id\" in small letters, like \"reserve\"."); continue; }
    if (seen.has(pot.id)) problems.push(`${where}: this id is used twice.`);
    seen.add(pot.id);
    if (typeof pot.name !== "string" || pot.name.trim().length < 3 || pot.name.length > 80) problems.push(`${where}: needs a short plain-English "name".`);
    if (typeof pot.planned_gbp !== "number" || !isFinite(pot.planned_gbp) || pot.planned_gbp < 0 || Math.abs(pot.planned_gbp * 100 - Math.round(pot.planned_gbp * 100)) > 1e-6) problems.push(`${where}: "planned_gbp" must be a number of pounds, 0 or more.`);
    else planned += pence(pot.planned_gbp);
    if (typeof pot.why !== "string" || pot.why.trim().length < 10 || pot.why.length > 400) problems.push(`${where}: needs a "why" in plain English (400 characters at most).`);
    for (const key of ["status", "measure"]) if (pot[key] !== undefined && (typeof pot[key] !== "string" || pot[key].length > 400)) problems.push(`${where}: "${key}" must be plain text of 400 characters at most.`);
    for (const key of ["name", "why", "status", "measure"]) if (typeof pot[key] === "string" && /[^\s@]+@[^\s@]+\.[^\s@]+/.test(pot[key])) problems.push(`${where}: "${key}" looks like it holds an email address. This file is public, so leave private details out.`);
  }
  if (problems.length) return problems;
  const putIn = list.filter(isCapitalIn).reduce((sum, e) => sum + pence(e.amount_gbp), 0) + extra;
  if (planned > putIn) problems.push(`tools/capital-plan.json: the pots add up to ${gbp(planned)}, which is more than the ${gbp(putIn)} of lab capital put in.`);
  const spentBy = new Map();
  list.forEach((e, i) => {
    if (e.capital !== true) return;
    if (!seen.has(e.pot)) { problems.push(`Line ${i + 1} ("${String(e.what).slice(0, 40)}"): "pot" must be one of the pots in tools/capital-plan.json (${[...seen].join(", ") || "none yet"}).`); return; }
    spentBy.set(e.pot, (spentBy.get(e.pot) || 0) + (e.type === "out" ? 1 : -1) * pence(e.amount_gbp));
  });
  for (const pot of plan.pots) {
    const spent = spentBy.get(pot.id) || 0;
    if (spent > pence(pot.planned_gbp)) problems.push(`Capital plan pot "${pot.id}": ${gbp(spent)} has been spent from it but it only holds ${gbp(pence(pot.planned_gbp))}. Move money between the pots in tools/capital-plan.json first, and say why in the changelog.`);
  }
  return problems;
}

// ---------- the sums ----------

function potPercent(config) {
  const band = config && config.bands && config.bands[config.band];
  const pct = Number(band && band.pot_percent);
  if (!isFinite(pct) || pct < 0 || pct > 100) throw new Error("tools/money.config.json: the chosen band must have a \"pot_percent\" between 0 and 100.");
  return pct;
}

function investPercent(config) {
  const pct = Number(config && config.investment_percent);
  if (!isFinite(pct) || pct < 0 || pct > 100) throw new Error("tools/money.config.json: \"investment_percent\" must be a number between 0 and 100.");
  return pct;
}

function growthPercent(config) {
  const pct = Number(config && config.growth_percent);
  if (!isFinite(pct) || pct < 0 || pct > 100) throw new Error("tools/money.config.json: \"growth_percent\" must be a number between 0 and 100.");
  return pct;
}

function reinvestPercent(config) {
  if (!config || config.capital_reinvest_percent === undefined) return 0;
  const pct = Number(config.capital_reinvest_percent);
  if (!isFinite(pct) || pct < 0 || pct > 100) throw new Error("tools/money.config.json: \"capital_reinvest_percent\" must be a number between 0 and 100.");
  return pct;
}

// The investing app the owner asked for a button to (see "investment_app" in money.config.json).
// Only a name and plain https links are passed on to the app. Anything else is refused.
function investmentApp(config) {
  const a = config && config.investment_app;
  if (!a) return null;
  const out = { name: String(a.name || "").trim() };
  if (!out.name || out.name.length > 40) throw new Error("tools/money.config.json: \"investment_app\" needs a short \"name\".");
  for (const key of ["website", "ios", "android"]) {
    if (a[key] === undefined) continue;
    let url;
    try { url = new URL(a[key]); } catch { url = null; }
    if (!url || url.protocol !== "https:" || url.username || url.password) throw new Error(`tools/money.config.json: "investment_app.${key}" must be a plain https link.`);
    out[key] = url.href;
  }
  if (!out.website) throw new Error("tools/money.config.json: \"investment_app\" needs a \"website\" link.");
  return out;
}

// Works out everything the "Tax & Profit" screen shows. Changes nothing on disk.
// "plan" is tools/capital-plan.json (how the lab capital is shared out). It may be left out.
export function buildMoney(ledger, config, ventures, now = new Date(), plan = null) {
  const today = ukDay(now);
  const pct = potPercent(config);
  const investPct = investPercent(config);
  const growthPct = growthPercent(config);
  const reinvestPct = reinvestPercent(config);
  const investApp = investmentApp(config);
  const band = config.bands[config.band];
  const names = { [SHARED]: "Shared costs" };
  for (const v of ventures) names[v.id] = v.name;

  const entries = ledger.entries.map((e, i) => ({ ...e, p: pence(e.amount_gbp), order: i }));
  const years = new Map();
  const yearFor = (id) => {
    if (!years.has(id)) years.set(id, { in: 0, out: 0, paid: 0 });
    return years.get(id);
  };
  const perBusiness = new Map(ventures.map((v) => [v.id, { in: 0, out: 0 }]));
  const totals = { in: 0, out: 0, paid: 0, invested: 0, growthSpent: 0, capitalIn: 0, capitalSpent: 0 };
  const capitalByPot = new Map();

  for (const e of entries) {
    if (e.type === "tax_paid") {
      // A tax payment is not a business cost. It comes off the pot for the tax year it was paid for.
      yearFor(e.tax_year || taxYearOf(e.date).id).paid += e.p;
      totals.paid += e.p;
      continue;
    }
    if (e.type === "invested") {
      // Money moved into investments is not a business cost either. It comes off the investment pot.
      totals.invested += e.p;
      continue;
    }
    if (isCapitalIn(e)) {
      // Capital the owner puts in is his own money, not a sale. It is not profit and it is not taxed.
      totals.capitalIn += e.p;
      continue;
    }
    const y = yearFor(taxYearOf(e.date).id);
    if (!perBusiness.has(e.venture)) perBusiness.set(e.venture, { in: 0, out: 0 });
    if (isCapitalRefund(e)) {
      // Money back from a capital spend is not a sale. It makes the costs smaller and goes back into the capital.
      y.out -= e.p; totals.out -= e.p; perBusiness.get(e.venture).out -= e.p;
      totals.capitalSpent -= e.p;
      capitalByPot.set(e.pot, (capitalByPot.get(e.pot) || 0) - e.p);
      continue;
    }
    if (isGrowthRefund(e)) {
      // Money back from a growth spend is not a sale. It makes the costs smaller and goes back into the budget.
      y.out -= e.p; totals.out -= e.p; perBusiness.get(e.venture).out -= e.p;
      totals.growthSpent -= e.p;
      continue;
    }
    y[e.type] += e.p;
    totals[e.type] += e.p;
    perBusiness.get(e.venture)[e.type] += e.p;
    // A growth spend is an ordinary business cost that is also counted against the growth budget.
    if (isGrowthSpend(e)) totals.growthSpent += e.p;
    // A lab capital spend is an ordinary business cost too, counted against the capital and its pot of the plan.
    if (isCapitalSpend(e)) {
      totals.capitalSpent += e.p;
      capitalByPot.set(e.pot, (capitalByPot.get(e.pot) || 0) + e.p);
    }
  }

  const thisYear = taxYearOf(today);
  yearFor(thisYear.id);
  const yearBlock = (id) => {
    const y = years.get(id);
    const start = Number(id.slice(0, 4));
    const info = taxYearOf(`${start}-04-06`);
    const profit = y.in - y.out;
    // Rounded up to the next penny, so the pot is never a penny short.
    const estimate = profit > 0 ? Math.ceil(profit * pct / 100 - 1e-9) : 0;
    return {
      ...info,
      money_in_gbp: pounds(y.in), money_out_gbp: pounds(y.out), profit_gbp: pounds(profit),
      tax_estimate_gbp: pounds(estimate), tax_paid_gbp: pounds(y.paid),
      tax_pot_gbp: pounds(Math.max(0, estimate - y.paid)),
      over_trading_allowance: y.in > TRADING_ALLOWANCE_PENCE,
    };
  };
  const allYears = [...years.keys()].sort().reverse().map(yearBlock);
  const current = allYears.find((y) => y.id === thisYear.id);
  const earlier = allYears.filter((y) => y.id !== thisYear.id);

  const profit = totals.in - totals.out;
  const pot = allYears.reduce((sum, y) => sum + pence(y.tax_pot_gbp), 0);
  // The investment pot is a share of the profit before any tax is taken off. Nothing is set for a loss.
  const investTarget = profit > 0 ? Math.round(profit * investPct / 100) : 0;
  const investPot = Math.max(0, investTarget - totals.invested);
  // The growth budget is a share of all money received, before costs, tax and investing.
  const growthUnlocked = growthShare(totals.in, growthPct);
  const growthSpent = Math.max(0, totals.growthSpent);
  const growthLeft = Math.max(0, growthUnlocked - growthSpent);

  // Lab capital: what the owner put in, plus the share of profit put back, less what has been spent from it.
  const capitalSpent = Math.max(0, totals.capitalSpent);
  const reinvested = reinvestShare(profit, reinvestPct);
  const capitalPool = totals.capitalIn + reinvested;
  const capitalLeft = Math.max(0, capitalPool - capitalSpent);
  // The owner's own capital is counted as spent first, so profit put back is the last part of the capital to go.
  const reinvestLeft = Math.min(reinvested, capitalLeft);
  // What is left of the growth budget, and of the profit put back into the capital, is kept back from
  // "safe to spend", so it is still there when the lab comes to spend it.
  const safe = Math.max(0, profit - totals.paid - pot - totals.invested - investPot - growthLeft - reinvestLeft);
  const planPots = plan && Array.isArray(plan.pots) ? plan.pots : [];
  const pots = planPots.map((pot) => {
    const planned = pence(pot.planned_gbp), spent = Math.max(0, capitalByPot.get(pot.id) || 0);
    return {
      id: pot.id, name: pot.name, planned_gbp: pounds(planned), spent_gbp: pounds(spent), left_gbp: pounds(Math.max(0, planned - spent)),
      ...(pot.reserve === true ? { reserve: true } : {}),
      why: pot.why, ...(pot.status ? { status: pot.status } : {}), ...(pot.measure ? { measure: pot.measure } : {}),
    };
  });
  const plannedTotal = planPots.reduce((sum, pot) => sum + pence(pot.planned_gbp), 0);
  const reserveLeft = pots.filter((p) => p.reserve).reduce((sum, p) => sum + pence(p.left_gbp), 0);

  const newestFirst = [...entries].sort((a, b) => (a.date < b.date ? 1 : a.date > b.date ? -1 : b.order - a.order));
  const lastDay = newestFirst.length ? newestFirst[0].date : "";

  // The owner had the investment pot taken off the app on 1 Dec 2026 ("investment_percent" is 0). The notes only
  // speak of investing if a share is set again or money has been recorded as invested.
  const investOn = investPct > 0 || totals.invested > 0;
  const assumptions = [
    `The tax pot is ${pct}p of every £1 of profit. ${band.made_of}`,
    band.fits,
    "It assumes you are a sole trader, not a limited company, and that your tax-free Personal Allowance is already used up by your other income. So every pound of profit here is treated as taxed.",
    "It ignores the £1,000 tax-free trading allowance, to stay on the safe side, because your other self-employed income may already use it up.",
    "A tax year runs from 6 April to 5 April. A year that ends in a loss has no tax pot, and the loss is not carried into another year.",
    "Money is counted on the day it is confirmed as received or paid. Sales that have not been paid out yet are not counted.",
    "It uses the rates for England, Wales and Northern Ireland. VAT, student loan repayments and payments on account are not included.",
    ...(investOn ? [
      `The investment pot is ${investPct}p of every £1 of profit, worked out before tax. Money put into investments is not a business cost, so the tax pot is still worked out on the whole profit.`,
      "The investment pot is a figure for budgeting, not advice on what to invest in. No money is ever moved for you.",
    ] : []),
    `The growth budget is ${growthPct}p of every £1 received, worked out before costs${investOn ? ", before tax and before the investment pot" : " and before tax"}. It is the most that can be spent on growing the businesses. Until money comes in it is £0.00 and nothing is spent.`,
    `A cost paid from the growth budget is a normal business cost, so it lowers the profit, and the tax pot${investOn ? " and investment pot" : ""} with it. Each one is listed with the reason for it.`,
    ...(totals.capitalIn > 0 ? [
      `Lab capital is the owner's own money put in for the lab to spend on the businesses. It is not a sale, so it is never counted as money in or profit, it is not taxed, and it unlocks no growth budget${investOn ? " or investment pot" : ""}.`,
      "A cost paid from lab capital is a normal business cost. It is listed with the reason for it, and it lowers the profit and the tax pot like any other cost. Nothing is bought until the owner has paid for it himself.",
    ] : []),
    ...(reinvestPct > 0 ? [
      `Profit put back: ${reinvestPct}p of every £1 of total profit is added to the lab capital the lab may spend. Total profit is all money received less all costs, before tax. While the lab has spent more than it has earned there is no profit, so nothing is added. Putting profit back does not make the tax pot${investOn ? " or the investment pot" : ""} smaller.`,
    ] : []),
    `Safe-to-spend profit is what is left after the tax pot, any tax already paid, ${investOn ? "the investment pot, anything already invested, " : ""}the part of the growth budget not yet spent and any profit put back into the lab capital that is not yet spent.`,
    `Rates were last checked on GOV.UK on ${longDay(config.checked)}, for the tax year ${config.checked_for_tax_year.replace("-", " to 20")}.`,
  ];

  return {
    money: {
      updated: now.toISOString().replace(/\.\d+Z$/, "Z"),
      last_entry: lastDay,
      entries: entries.length,
      money_in_gbp: pounds(totals.in),
      money_out_gbp: pounds(totals.out),
      profit_gbp: pounds(profit),
      tax_paid_gbp: pounds(totals.paid),
      tax_pot_gbp: pounds(pot),
      investment_percent: investPct,
      investment_target_gbp: pounds(investTarget),
      invested_gbp: pounds(totals.invested),
      investment_pot_gbp: pounds(investPot),
      ...(investApp ? { investment_app: investApp } : {}),
      growth: {
        percent: growthPct,
        gross_revenue_gbp: pounds(totals.in),
        unlocked_gbp: pounds(growthUnlocked),
        spent_gbp: pounds(growthSpent),
        left_gbp: pounds(growthLeft),
        items: entries.filter((e) => e.growth === true).length,
        // Every growth budget line, newest first, with the reason for it.
        log: newestFirst.filter((e) => e.growth === true).slice(0, GROWTH_LINES).map((e) => ({
          date: e.date, venture: e.venture, name: names[e.venture] || e.venture, amount_gbp: pounds(e.p), what: e.what, why: e.why,
          ...(isGrowthRefund(e) ? { refund: true } : {}),
        })),
      },
      capital: {
        put_in_gbp: pounds(totals.capitalIn),
        reinvest_percent: reinvestPct,
        reinvested_gbp: pounds(reinvested),
        pool_gbp: pounds(capitalPool),
        spent_gbp: pounds(capitalSpent),
        left_gbp: pounds(capitalLeft),
        reserve_gbp: pounds(Math.min(reserveLeft, capitalLeft)),
        to_use_gbp: pounds(Math.max(0, capitalLeft - reserveLeft)),
        not_planned_gbp: pounds(Math.max(0, capitalPool - plannedTotal)),
        ...(plan && plan.updated ? { plan_updated: plan.updated } : {}),
        pots,
        items: entries.filter((e) => e.capital === true).length,
        // Capital put in, newest first, then every lab capital spend, newest first, with the reason for it.
        put_in: newestFirst.filter(isCapitalIn).map((e) => ({ date: e.date, amount_gbp: pounds(e.p), what: e.what })),
        log: newestFirst.filter((e) => e.capital === true).slice(0, CAPITAL_LINES).map((e) => ({
          date: e.date, venture: e.venture, name: names[e.venture] || e.venture, amount_gbp: pounds(e.p), what: e.what, why: e.why, pot: e.pot,
          ...(isCapitalRefund(e) ? { refund: true } : {}),
        })),
      },
      safe_to_spend_gbp: pounds(safe),
      pot_percent: pct,
      band: config.band,
      rates_checked: config.checked,
      rates_need_checking: config.checked_for_tax_year !== thisYear.id,
      note: "These tax figures are estimates for budgeting only. Check them, or ask an accountant, before filing with HMRC.",
      tax_year: current,
      earlier_years: earlier,
      by_business: [...perBusiness.entries()].map(([id, b]) => ({
        id, name: names[id] || id, money_in_gbp: pounds(b.in), money_out_gbp: pounds(b.out), profit_gbp: pounds(b.in - b.out),
      })),
      recent: newestFirst.slice(0, RECENT_LINES).map((e) => ({
        date: e.date, venture: e.venture, name: names[e.venture] || e.venture, type: e.type, amount_gbp: pounds(e.p), what: e.what,
        ...(e.growth === true ? { growth: true } : {}),
        ...(e.capital === true ? { capital: true } : {}),
      })),
      assumptions,
    },
    profit_gbp: pounds(profit),
    revenue: Object.fromEntries(ventures.map((v) => [v.id, pounds((perBusiness.get(v.id) || { in: 0 }).in)])),
    today,
  };
}

// Puts the results into the dashboard data. Returns a new object; the one passed in is left alone.
export function applyToData(data, result) {
  const out = { ...data };
  out.total_profit_gbp = result.profit_gbp;
  out.ventures = (data.ventures || []).map((v) => (v.id in result.revenue ? { ...v, revenue_gbp: result.revenue[v.id] } : v));
  const history = (Array.isArray(data.profit_history) ? data.profit_history : []).filter((h) => h && h.date !== result.today);
  history.push({ date: result.today, profit_gbp: result.profit_gbp });
  history.sort((a, b) => (a.date < b.date ? -1 : a.date > b.date ? 1 : 0));
  out.profit_history = history.slice(-HISTORY_DAYS);
  out.money = result.money;
  return out;
}

// True when nothing but the "worked out at" time differs, so the file need not be saved again.
export function sameFigures(a, b) {
  const strip = (d) => JSON.stringify({ ...d, money: d.money ? { ...d.money, updated: "" } : null });
  return strip(a) === strip(b);
}

// ---------- running it ----------

async function main() {
  const checkOnly = process.argv.includes("--check");
  const text = await readFile(DATA_FILE, "utf8");
  const data = JSON.parse(text);
  const ledger = JSON.parse(await readFile(LEDGER_FILE, "utf8"));
  const config = JSON.parse(await readFile(CONFIG_FILE, "utf8"));
  const ventures = (data.ventures || []).filter((v) => v && v.id).map((v) => ({ id: v.id, name: v.name || v.id }));
  const now = new Date();
  // The plan for the lab capital. With no file there is no plan, and then no capital may be spent.
  let plan;
  try { plan = JSON.parse(await readFile(PLAN_FILE, "utf8")); } catch (e) { if (e.code !== "ENOENT") throw new Error("tools/capital-plan.json could not be read: " + e.message); plan = { pots: [] }; }

  const problems = checkLedger(ledger, ventures.map((v) => v.id), ukDay(now), growthPercent(config), plan, reinvestPercent(config));
  if (problems.length) {
    console.error("The ledger has a problem, so nothing was saved:");
    for (const p of problems) console.error(" - " + p);
    process.exit(1);
  }

  const result = buildMoney(ledger, config, ventures, now, plan);
  const m = result.money;
  const gbp = (n) => "£" + Number(n).toLocaleString("en-GB", { minimumFractionDigits: 2, maximumFractionDigits: 2 });
  console.log(`Ledger lines: ${m.entries}. Money in ${gbp(m.money_in_gbp)}, money out ${gbp(m.money_out_gbp)}, profit ${gbp(m.profit_gbp)}.`);
  console.log(`Tax pot to set aside ${gbp(m.tax_pot_gbp)} (${m.pot_percent}% of profit).` + (m.investment_percent > 0 || m.invested_gbp > 0 ? ` Investment pot to put in ${gbp(m.investment_pot_gbp)} (${m.investment_percent}% of profit before tax).` : " No investment pot (taken off the app on 1 Dec 2026)."));
  console.log(`Growth budget: ${m.growth.percent}% of ${gbp(m.growth.gross_revenue_gbp)} received is ${gbp(m.growth.unlocked_gbp)} unlocked, ${gbp(m.growth.spent_gbp)} spent, ${gbp(m.growth.left_gbp)} left to spend.`);
  console.log(`Lab capital: ${gbp(m.capital.put_in_gbp)} put in by the owner, ${gbp(m.capital.reinvested_gbp)} added from profit (${m.capital.reinvest_percent}p of every £1 of profit), ${gbp(m.capital.spent_gbp)} spent, ${gbp(m.capital.left_gbp)} left (${gbp(m.capital.to_use_gbp)} to use, ${gbp(m.capital.reserve_gbp)} in reserve). Not counted as profit and not taxed.`);
  for (const p of m.capital.pots) console.log(`   ${p.id}: ${gbp(p.left_gbp)} left of ${gbp(p.planned_gbp)} (${p.name})`);
  console.log(`Safe-to-spend profit ${gbp(m.safe_to_spend_gbp)}.`);
  if (m.rates_need_checking) console.log("A new tax year has started. Check the rates on GOV.UK and update tools/money.config.json.");
  if (checkOnly) { console.log("Check only: nothing was saved."); return; }

  const next = applyToData(data, result);
  if (sameFigures(data, next)) { console.log("No figure has changed, so data.json was left as it is."); return; }
  await writeFile(DATA_FILE, JSON.stringify(next, null, 2) + (text.endsWith("\n") ? "\n" : ""));
  console.log("Saved the new figures into data.json.");
}

if (process.argv[1] && path.resolve(process.argv[1]) === fileURLToPath(import.meta.url)) {
  main().catch((e) => { console.error(e.message || e); process.exit(1); });
}
