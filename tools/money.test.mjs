// Checks for tools/money.mjs. Run with:  node --test tools/money.test.mjs
import test from "node:test";
import assert from "node:assert/strict";
import { readFile } from "node:fs/promises";
import { buildMoney, checkLedger, applyToData, sameFigures, taxYearOf, ukDay } from "./money.mjs";

const config = JSON.parse(await readFile(new URL("./money.config.json", import.meta.url), "utf8"));
const ventures = [{ id: "fair-notice", name: "Fair Notice" }, { id: "second", name: "Second Shop" }];
const NOW = new Date("2026-11-30T06:00:00Z");
const line = (date, venture, type, amount_gbp, what = "Test line", extra = {}) => ({ date, venture, type, amount_gbp, what, ...extra });
const run = (entries, cfg = config, now = NOW) => buildMoney({ entries }, cfg, ventures, now);

test("the tax year runs from 6 April to 5 April", () => {
  assert.equal(taxYearOf("2026-04-05").id, "2025-26");
  assert.equal(taxYearOf("2026-04-06").id, "2026-27");
  assert.equal(taxYearOf("2027-01-15").id, "2026-27");
  const y = taxYearOf("2026-11-30");
  assert.deepEqual([y.label, y.starts, y.ends, y.tell_hmrc_by, y.pay_by], ["2026 to 2027", "2026-04-06", "2027-04-05", "2027-10-05", "2028-01-31"]);
  assert.equal(taxYearOf("1999-12-01").id, "1999-00");
});

test("the UK day is used, not the world clock", () => {
  assert.equal(ukDay(new Date("2026-06-30T23:30:00Z")), "2026-07-01"); // summer time: already tomorrow in the UK
  assert.equal(ukDay(new Date("2026-11-30T23:30:00Z")), "2026-11-30");
});

test("an empty ledger gives zero everywhere", () => {
  const { money, profit_gbp, revenue } = run([]);
  assert.equal(profit_gbp, 0);
  assert.deepEqual([money.money_in_gbp, money.money_out_gbp, money.tax_pot_gbp, money.investment_pot_gbp, money.safe_to_spend_gbp], [0, 0, 0, 0, 0]);
  assert.equal(money.investment_percent, 10);
  assert.equal(money.tax_year.id, "2026-27");
  assert.equal(money.earlier_years.length, 0);
  assert.deepEqual(revenue, { "fair-notice": 0, second: 0 });
  assert.match(money.note, /estimates for budgeting/);
  assert.match(money.note, /HMRC/);
  assert.equal(money.rates_need_checking, false);
});

test("the tax pot is 30% of profit, the investment pot is 10% before tax, and the rest is safe to spend", () => {
  const { money, profit_gbp, revenue } = run([
    line("2026-11-01", "fair-notice", "in", 100),
    line("2026-11-02", "fair-notice", "out", 20),
    line("2026-11-03", "second", "in", 50.5),
    line("2026-11-04", "lab", "out", 10),
  ]);
  assert.equal(profit_gbp, 120.5);
  assert.equal(money.tax_pot_gbp, 36.15);       // 30% of the whole £120.50, not of what is left after investing
  assert.equal(money.investment_pot_gbp, 12.05); // 10% of the whole £120.50, before tax
  assert.equal(money.safe_to_spend_gbp, 72.3);
  assert.equal(Math.round((money.tax_pot_gbp + money.investment_pot_gbp + money.safe_to_spend_gbp) * 100), Math.round(money.profit_gbp * 100));
  assert.deepEqual(revenue, { "fair-notice": 100, second: 50.5 });
  const shared = money.by_business.find((b) => b.id === "lab");
  assert.deepEqual([shared.name, shared.money_out_gbp, shared.profit_gbp], ["Shared costs", 10, -10]);
  assert.equal(money.recent[0].date, "2026-11-04"); // newest first
});

test("the pot is rounded up to the next penny, never down", () => {
  const { money } = run([line("2026-11-01", "fair-notice", "in", 0.01)]);
  assert.equal(money.tax_pot_gbp, 0.01);
  assert.equal(money.safe_to_spend_gbp, 0);
  const b = run([line("2026-11-01", "fair-notice", "in", 33.33)]).money;
  assert.equal(b.tax_pot_gbp, 10); // 30% of £33.33 is £9.999
  assert.equal(b.investment_pot_gbp, 3.33);
  assert.equal(b.safe_to_spend_gbp, 20);
});

test("pennies do not drift over many small lines", () => {
  const entries = [];
  for (let i = 0; i < 1000; i++) entries.push(line("2026-11-01", "fair-notice", "in", 0.1));
  const { money } = run(entries);
  assert.equal(money.money_in_gbp, 100);
  assert.equal(money.tax_pot_gbp, 30);
});

test("a loss has no tax pot and nothing safe to spend", () => {
  const { money } = run([line("2026-11-01", "fair-notice", "out", 40)]);
  assert.deepEqual([money.profit_gbp, money.tax_pot_gbp, money.investment_pot_gbp, money.safe_to_spend_gbp], [-40, 0, 0, 0]);
});

test("each tax year has its own pot, and a loss in one does not shrink another's", () => {
  const { money } = run([
    line("2026-03-01", "fair-notice", "in", 200),   // tax year 2025-26
    line("2026-11-01", "fair-notice", "out", 50),   // tax year 2026-27, a loss
  ]);
  assert.equal(money.tax_year.id, "2026-27");
  assert.equal(money.tax_year.tax_pot_gbp, 0);
  assert.equal(money.earlier_years[0].id, "2025-26");
  assert.equal(money.earlier_years[0].tax_pot_gbp, 60);
  assert.equal(money.profit_gbp, 150);
  assert.equal(money.tax_pot_gbp, 60);
  assert.equal(money.investment_pot_gbp, 15); // 10% of the £150 left after the loss
  assert.equal(money.safe_to_spend_gbp, 75);
});

test("a tax payment comes off the pot and is not counted as a business cost", () => {
  const { money } = run([
    line("2026-03-01", "fair-notice", "in", 200),
    line("2026-11-20", "lab", "tax_paid", 45, "Tax paid to HMRC", { tax_year: "2025-26" }),
  ]);
  assert.equal(money.money_out_gbp, 0);
  assert.equal(money.profit_gbp, 200);
  assert.equal(money.tax_paid_gbp, 45);
  assert.equal(money.earlier_years[0].tax_pot_gbp, 15);
  assert.equal(money.tax_pot_gbp, 15);
  assert.equal(money.safe_to_spend_gbp, 120); // 200 profit, less 45 paid, less 15 still to keep, less 20 to invest
  const over = run([line("2026-03-01", "fair-notice", "in", 200), line("2026-11-20", "lab", "tax_paid", 80, "Tax paid to HMRC", { tax_year: "2025-26" })]).money;
  assert.equal(over.tax_pot_gbp, 0);
  assert.equal(over.safe_to_spend_gbp, 100);
});

test("the higher band uses 45%", () => {
  const { money } = run([line("2026-11-01", "fair-notice", "in", 100)], { ...config, band: "higher" });
  assert.deepEqual([money.pot_percent, money.tax_pot_gbp, money.investment_pot_gbp, money.safe_to_spend_gbp], [45, 45, 10, 45]);
});

test("money already invested comes off the investment pot and is not a business cost", () => {
  const { money } = run([
    line("2026-11-01", "fair-notice", "in", 500),
    line("2026-11-10", "lab", "invested", 30, "Moved into investments"),
  ]);
  assert.equal(money.money_out_gbp, 0);
  assert.equal(money.profit_gbp, 500);
  assert.equal(money.tax_pot_gbp, 150);            // still 30% of the whole profit
  assert.equal(money.investment_target_gbp, 50);
  assert.equal(money.invested_gbp, 30);
  assert.equal(money.investment_pot_gbp, 20);      // still to put in
  assert.equal(money.safe_to_spend_gbp, 300);      // 500, less 150 tax, less 50 for investing
  const more = run([line("2026-11-01", "fair-notice", "in", 500), line("2026-11-10", "lab", "invested", 80, "Moved into investments")]).money;
  assert.equal(more.investment_pot_gbp, 0);        // never below zero
  assert.equal(more.safe_to_spend_gbp, 270);       // the extra £30 invested is no longer there to spend
});

test("the investment share comes from the settings file", () => {
  const { money } = run([line("2026-11-01", "fair-notice", "in", 100)], { ...config, investment_percent: 0 });
  assert.deepEqual([money.investment_pot_gbp, money.safe_to_spend_gbp], [0, 70]);
  assert.throws(() => run([], { ...config, investment_percent: "lots" }));
});

test("the investing app button gets a name and plain https links only", () => {
  const app = run([]).money.investment_app;
  assert.deepEqual(Object.keys(app).sort(), ["android", "ios", "name", "website"]);
  assert.equal(app.name, "Lightyear");
  for (const key of ["website", "ios", "android"]) assert.match(app[key], /^https:\/\//);
  assert.doesNotMatch(JSON.stringify(app), /ref=|referral|utm_|invite/i); // a plain link, no referral or tracking code
  const none = { ...config }; delete none.investment_app;
  assert.equal("investment_app" in run([], none).money, false);
  assert.throws(() => run([], { ...config, investment_app: { name: "X", website: "http://example.com" } }));
  assert.throws(() => run([], { ...config, investment_app: { name: "X", website: "javascript:alert(1)" } }));
  assert.throws(() => run([], { ...config, investment_app: { name: "X" } }));
});

test("it says when the lab's money in passes the £1,000 trading allowance", () => {
  assert.equal(run([line("2026-11-01", "fair-notice", "in", 1000)]).money.tax_year.over_trading_allowance, false);
  assert.equal(run([line("2026-11-01", "fair-notice", "in", 1000.01)]).money.tax_year.over_trading_allowance, true);
});

test("it asks for the rates to be checked when a new tax year starts", () => {
  assert.equal(run([], config, new Date("2027-04-05T12:00:00Z")).money.rates_need_checking, false);
  assert.equal(run([], config, new Date("2027-04-06T12:00:00Z")).money.rates_need_checking, true);
});

test("bad ledger lines are refused in plain English", () => {
  const ids = ventures.map((v) => v.id);
  const bad = (e) => checkLedger({ entries: [e] }, ids, "2026-11-30");
  assert.deepEqual(checkLedger({ entries: [line("2026-11-30", "fair-notice", "in", 5)] }, ids, "2026-11-30"), []);
  assert.equal(bad(line("2026-12-01", "fair-notice", "in", 5)).length, 1);       // in the future
  assert.equal(bad(line("2026-02-30", "fair-notice", "in", 5)).length, 1);       // not a real day
  assert.equal(bad(line("2026-11-30", "fair-notice", "refund", 5)).length, 1);   // unknown type
  assert.equal(bad(line("2026-11-30", "fair-notice", "in", -5)).length, 1);      // amounts are always above 0
  assert.equal(bad(line("2026-11-30", "fair-notice", "in", "5")).length, 1);     // must be a number
  assert.equal(bad(line("2026-11-30", "fair-notice", "in", 5.001)).length, 1);   // too many decimal places
  assert.equal(bad(line("2026-11-30", "an-older-store", "in", 5)).length, 1);    // not a business built here
  assert.equal(bad(line("2026-11-30", "fair-notice", "in", 5, "")).length, 1);   // must say what it was
  assert.match(bad(line("2026-11-30", "fair-notice", "in", 5, "Sale to someone@example.com"))[0], /email/);
  assert.equal(checkLedger({}, ids, "2026-11-30").length, 1);
});

test("the dashboard data is updated without touching anything else", () => {
  const data = {
    ui_version: 9, total_profit_gbp: 999, ventures: [{ id: "fair-notice", name: "Fair Notice", revenue_gbp: 999, playbook: { site: "x" } }, { name: "No id" }],
    profit_history: [{ date: "2026-11-29", profit_gbp: 0 }, { date: "2026-11-30", profit_gbp: 999 }],
    sales: { last_updated: "2026-11-30T02:45:04Z", today: { total: 0 } }, schedule: [1], appUpgrades: [2],
  };
  const before = JSON.stringify(data);
  const result = run([line("2026-11-30", "fair-notice", "in", 10)]);
  const next = applyToData(data, result);
  assert.equal(JSON.stringify(data), before); // the original is not changed
  assert.equal(next.total_profit_gbp, 10);
  assert.equal(next.ventures[0].revenue_gbp, 10);
  assert.deepEqual(next.ventures[0].playbook, { site: "x" });
  assert.deepEqual(next.ventures[1], { name: "No id" });
  assert.deepEqual(next.profit_history, [{ date: "2026-11-29", profit_gbp: 0 }, { date: "2026-11-30", profit_gbp: 10 }]);
  assert.deepEqual([next.sales, next.schedule, next.appUpgrades, next.ui_version], [data.sales, [1], [2], 9]);
  assert.equal(next.money.tax_pot_gbp, 3);
  assert.equal(next.money.investment_pot_gbp, 1);

  // Running it again a minute later changes no figure, so the file is not saved again.
  const later = applyToData(next, buildMoney({ entries: [line("2026-11-30", "fair-notice", "in", 10)] }, config, ventures, new Date("2026-11-30T06:01:00Z")));
  assert.equal(sameFigures(next, later), true);
  assert.equal(sameFigures(data, next), false);
});

test("the profit chart keeps the last 60 days", () => {
  const history = [];
  for (let i = 0; i < 80; i++) history.push({ date: new Date(Date.UTC(2026, 7, 1 + i)).toISOString().slice(0, 10), profit_gbp: 0 });
  const next = applyToData({ ventures: [], profit_history: history }, run([]));
  assert.equal(next.profit_history.length, 60);
  assert.equal(next.profit_history[59].date, "2026-11-30");
});

test("nothing private can reach the app: only the agreed fields are copied from a ledger line", () => {
  const { money } = run([line("2026-11-01", "fair-notice", "in", 5, "Template sale", { customer: "A. Person", order: "12345" })]);
  assert.deepEqual(Object.keys(money.recent[0]).sort(), ["amount_gbp", "date", "name", "type", "venture", "what"]);
});
