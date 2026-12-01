// Checks for tools/money.mjs. Run with:  node --test tools/money.test.mjs
import test from "node:test";
import assert from "node:assert/strict";
import { readFile } from "node:fs/promises";
import { buildMoney, checkLedger, checkPlan, applyToData, sameFigures, taxYearOf, ukDay } from "./money.mjs";

const fileConfig = JSON.parse(await readFile(new URL("./money.config.json", import.meta.url), "utf8"));
// The older checks below are about the tax pot, the investment pot and the growth budget on their own, so they run
// with "profit put back" switched off. That rule has its own checks further down, which use withBack.
// The owner had the investment pot taken off the app on 1 Dec 2026, so the settings file now has it at 0 with no
// investing app. The older checks still prove that a pot can be worked out, so they switch it back on here.
const withPot = { ...fileConfig, investment_percent: 10, investment_app: { name: "Lightyear", website: "https://lightyear.com/en-gb",
  ios: "https://apps.apple.com/gb/app/lightyear-investing/id1562105616", android: "https://play.google.com/store/apps/details?id=com.golightyear.mobile" } };
const config = { ...withPot, capital_reinvest_percent: 0 };
const withBack = { ...withPot, capital_reinvest_percent: 10 };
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
  assert.equal(money.growth.left_gbp, 15.05);    // 10% of the £150.50 received, before costs and tax
  assert.equal(money.safe_to_spend_gbp, 57.25);
  assert.equal(Math.round((money.tax_pot_gbp + money.investment_pot_gbp + money.growth.left_gbp + money.safe_to_spend_gbp) * 100), Math.round(money.profit_gbp * 100));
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
  assert.equal(b.growth.left_gbp, 3.33);  // the growth budget is rounded down, so it is never a penny over
  assert.equal(b.safe_to_spend_gbp, 16.67);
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
  assert.equal(money.safe_to_spend_gbp, 55); // 150, less 60 tax, less 15 for investing, less 20 growth budget (10% of the 200 received)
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
  assert.equal(money.safe_to_spend_gbp, 100); // 200 profit, less 45 paid, less 15 still to keep, less 20 to invest, less 20 growth budget
  const over = run([line("2026-03-01", "fair-notice", "in", 200), line("2026-11-20", "lab", "tax_paid", 80, "Tax paid to HMRC", { tax_year: "2025-26" })]).money;
  assert.equal(over.tax_pot_gbp, 0);
  assert.equal(over.safe_to_spend_gbp, 80);
});

test("the higher band uses 45%", () => {
  const { money } = run([line("2026-11-01", "fair-notice", "in", 100)], { ...config, band: "higher" });
  assert.deepEqual([money.pot_percent, money.tax_pot_gbp, money.investment_pot_gbp, money.safe_to_spend_gbp], [45, 45, 10, 35]);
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
  assert.equal(money.safe_to_spend_gbp, 250);      // 500, less 150 tax, less 50 for investing, less 50 growth budget
  const more = run([line("2026-11-01", "fair-notice", "in", 500), line("2026-11-10", "lab", "invested", 80, "Moved into investments")]).money;
  assert.equal(more.investment_pot_gbp, 0);        // never below zero
  assert.equal(more.safe_to_spend_gbp, 220);       // the extra £30 invested is no longer there to spend
});

test("the investment share comes from the settings file", () => {
  const { money } = run([line("2026-11-01", "fair-notice", "in", 100)], { ...config, investment_percent: 0 });
  assert.deepEqual([money.investment_pot_gbp, money.safe_to_spend_gbp], [0, 60]);
  assert.throws(() => run([], { ...config, investment_percent: "lots" }));
});

const grow = (date, venture, amount_gbp, what = "Website address", why = "A short address is easier to share.") =>
  line(date, venture, "out", amount_gbp, what, { growth: true, why });

test("the growth budget is 10% of all money received, before costs, tax and investing", () => {
  const empty = run([]).money.growth;
  assert.deepEqual(empty, { percent: 10, gross_revenue_gbp: 0, unlocked_gbp: 0, spent_gbp: 0, left_gbp: 0, items: 0, log: [] });

  const { money } = run([
    line("2026-11-01", "fair-notice", "in", 300),
    line("2026-11-02", "fair-notice", "out", 100),  // an ordinary cost does not touch the growth budget
    line("2026-11-03", "lab", "tax_paid", 10, "Tax paid to HMRC"),
    line("2026-11-04", "lab", "invested", 5, "Moved into investments"),
  ]);
  assert.deepEqual([money.growth.gross_revenue_gbp, money.growth.unlocked_gbp, money.growth.spent_gbp, money.growth.left_gbp], [300, 30, 0, 30]);
  assert.equal(money.profit_gbp, 200);
  assert.equal(money.tax_year.tax_estimate_gbp, 60);   // the tax pot is not made smaller by the unspent growth budget
  assert.equal(money.investment_target_gbp, 20);       // nor is the investment pot
  assert.equal(money.safe_to_spend_gbp, 90);           // 200, less 60 tax, less 20 for investing, less 30 growth budget
});

test("a growth spend is a business cost, comes off the budget and is listed with its reason", () => {
  const { money, revenue } = run([
    line("2026-11-01", "fair-notice", "in", 200),
    grow("2026-11-05", "fair-notice", 8.99, "Website address for one year", "A short address of its own is easier to remember and share."),
    grow("2026-11-06", "lab", 5),
  ]);
  assert.deepEqual([money.growth.unlocked_gbp, money.growth.spent_gbp, money.growth.left_gbp, money.growth.items], [20, 13.99, 6.01, 2]);
  assert.equal(money.money_out_gbp, 13.99);
  assert.equal(money.profit_gbp, 186.01);
  assert.equal(money.tax_pot_gbp, 55.81);              // 30% of the smaller profit, rounded up
  assert.equal(money.growth.gross_revenue_gbp, 200);   // spending does not shrink the money received
  assert.deepEqual(revenue, { "fair-notice": 200, second: 0 });
  assert.deepEqual(money.growth.log.map((g) => g.date), ["2026-11-06", "2026-11-05"]); // newest first
  assert.deepEqual(money.growth.log[1], {
    date: "2026-11-05", venture: "fair-notice", name: "Fair Notice", amount_gbp: 8.99,
    what: "Website address for one year", why: "A short address of its own is easier to remember and share.",
  });
  assert.equal(money.growth.log[0].name, "Shared costs");
  assert.equal(money.recent.find((r) => r.date === "2026-11-05").growth, true);
  assert.equal(money.recent.find((r) => r.date === "2026-11-01").growth, undefined);
});

test("money back from a growth spend goes back into the budget and is not a sale", () => {
  const { money, revenue } = run([
    line("2026-11-01", "fair-notice", "in", 100),
    grow("2026-11-05", "fair-notice", 10),
    line("2026-11-08", "fair-notice", "in", 10, "Website address refunded", { growth: true, why: "The address was cancelled inside the refund window." }),
  ]);
  assert.deepEqual([money.money_in_gbp, money.money_out_gbp, money.profit_gbp], [100, 0, 100]);
  assert.deepEqual([money.growth.gross_revenue_gbp, money.growth.unlocked_gbp, money.growth.spent_gbp, money.growth.left_gbp], [100, 10, 0, 10]);
  assert.deepEqual(revenue, { "fair-notice": 100, second: 0 });
  assert.equal(money.growth.log[0].refund, true);
  assert.equal(money.tax_year.over_trading_allowance, false);
});

test("a growth spend bigger than the budget on that day is refused", () => {
  const ids = ventures.map((v) => v.id);
  const check = (entries) => checkLedger({ entries }, ids, "2026-11-30", 10);
  assert.match(check([grow("2026-11-05", "lab", 0.01)])[0], /more than the growth budget had left on that day \(£0\.00\)/); // no money in yet, so nothing can be spent
  assert.deepEqual(check([line("2026-11-01", "fair-notice", "in", 100), grow("2026-11-05", "lab", 10)]), []);
  assert.equal(check([line("2026-11-01", "fair-notice", "in", 100), grow("2026-11-05", "lab", 10.01)]).length, 1);
  // Money that came in later does not excuse an earlier spend, whatever order the lines were written in.
  assert.equal(check([line("2026-11-20", "fair-notice", "in", 100), grow("2026-11-05", "lab", 5)]).length, 1);
  // Two spends that each fit alone but not together: the second is the one refused.
  const two = check([line("2026-11-01", "fair-notice", "in", 100), grow("2026-11-05", "lab", 6), grow("2026-11-06", "lab", 6, "Second thing")]);
  assert.equal(two.length, 1);
  assert.match(two[0], /Second thing/);
  assert.match(two[0], /£4\.00/);
  // Money in on the same day counts, and so does money back from an earlier spend.
  assert.deepEqual(check([grow("2026-11-05", "lab", 10), line("2026-11-05", "fair-notice", "in", 100)]), []);
  assert.deepEqual(check([
    line("2026-11-01", "fair-notice", "in", 100), grow("2026-11-02", "lab", 10),
    line("2026-11-03", "lab", "in", 10, "Refund of that cost", { growth: true, why: "It was cancelled and paid back." }),
    grow("2026-11-04", "lab", 10, "Something better"),
  ]), []);
});

test("a growth line must say why, and only a cost or money back from one can be a growth line", () => {
  const ids = ventures.map((v) => v.id);
  const bad = (e) => checkLedger({ entries: [line("2026-11-01", "fair-notice", "in", 500), e] }, ids, "2026-11-30", 10);
  assert.deepEqual(bad(grow("2026-11-05", "lab", 5)), []);
  assert.match(bad(line("2026-11-05", "lab", "out", 5, "Advert", { growth: true }))[0], /needs a "why"/);
  assert.match(bad(line("2026-11-05", "lab", "out", 5, "Advert", { growth: true, why: "Good" }))[0], /needs a "why"/);
  assert.match(bad(line("2026-11-05", "lab", "out", 5, "Advert", { growth: true, why: "Ask someone@example.com about it" }))[0], /email/);
  assert.equal(bad(line("2026-11-05", "lab", "out", 5, "Advert", { growth: "yes", why: "It brings in readers." })).length, 1);
  assert.equal(bad(line("2026-11-05", "lab", "invested", 5, "Moved", { growth: true, why: "It brings in readers." })).length, 1);
  assert.equal(bad(line("2026-11-05", "lab", "out", 5, "Advert", { why: "It brings in readers." })).length, 1); // a "why" with no growth mark
});

test("the growth share comes from the settings file", () => {
  const { money } = run([line("2026-11-01", "fair-notice", "in", 100)], { ...config, growth_percent: 0 });
  assert.deepEqual([money.growth.unlocked_gbp, money.growth.left_gbp, money.safe_to_spend_gbp], [0, 0, 60]);
  assert.throws(() => run([], { ...config, growth_percent: "lots" }));
  const { growth_percent, ...old } = config;
  assert.throws(() => run([], old)); // a settings file with no growth share is a mistake, not a silent 0%
});

test("the settings file has no investment pot, and the notes on the screen say nothing about investing", () => {
  assert.equal(fileConfig.investment_percent, 0);
  assert.equal("investment_app" in fileConfig, false);
  const cfg = { ...fileConfig };
  const { money } = run([line("2026-11-01", "fair-notice", "in", 100)], cfg);
  assert.deepEqual([money.investment_percent, money.investment_target_gbp, money.investment_pot_gbp], [0, 0, 0]);
  assert.equal("investment_app" in money, false);
  assert.doesNotMatch(JSON.stringify(money.assumptions), /invest/i);
  // Every pound of profit is in one of the pots that are left: tax 30, growth 10, put back 10, safe 50.
  assert.deepEqual([money.tax_pot_gbp, money.growth.left_gbp, money.safe_to_spend_gbp], [30, 10, 50]);
  // If money is ever recorded as invested, the notes say so again.
  const later = run([line("2026-11-01", "fair-notice", "in", 100), line("2026-11-02", "lab", "invested", 5, "Moved into investments")], cfg).money;
  assert.match(JSON.stringify(later.assumptions), /invest/i);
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
  const g = run([
    line("2026-11-01", "fair-notice", "in", 500),
    line("2026-11-02", "fair-notice", "out", 5, "Advert", { growth: true, why: "It brings in readers.", card: "1234", paid_by: "A. Person" }),
  ]).money;
  assert.deepEqual(Object.keys(g.recent[0]).sort(), ["amount_gbp", "date", "growth", "name", "type", "venture", "what"]);
  assert.deepEqual(Object.keys(g.growth.log[0]).sort(), ["amount_gbp", "date", "name", "venture", "what", "why"]);
});

// ---------- lab capital (owner's cash injection, 30 Nov 2026) ----------

const PLAN = { updated: "2026-11-30", pots: [
  { id: "addresses", name: "Website addresses", planned_gbp: 40, why: "An address of its own for each site." },
  { id: "tests", name: "Small tests", planned_gbp: 160, why: "Small paid tests with a fixed end date.", status: "Waiting.", measure: "Money back for each pound." },
  { id: "reserve", name: "Reserve", planned_gbp: 300, reserve: true, why: "Kept back until a test shows a result." },
] };
const capIn = (date, amount = 500) => line(date, "lab", "capital_in", amount, "Capital put in by the owner");
const capOut = (date, venture, amount, pot = "addresses", what = "Website address") => line(date, venture, "out", amount, what, { capital: true, pot, why: "Lets the site apply for adverts later." });
const runPlan = (entries) => buildMoney({ entries }, config, ventures, NOW, PLAN);
const ids = ventures.map((v) => v.id);

test("capital put in by the owner is not money in, not profit and not taxed", () => {
  const { money, profit_gbp, revenue } = runPlan([capIn("2026-11-30")]);
  assert.equal(profit_gbp, 0);
  assert.deepEqual([money.money_in_gbp, money.money_out_gbp, money.profit_gbp, money.tax_pot_gbp, money.investment_pot_gbp, money.safe_to_spend_gbp], [0, 0, 0, 0, 0, 0]);
  assert.deepEqual([money.growth.gross_revenue_gbp, money.growth.unlocked_gbp, money.growth.left_gbp], [0, 0, 0]);
  assert.equal(money.tax_year.money_in_gbp, 0);
  assert.equal(money.tax_year.over_trading_allowance, false);
  assert.deepEqual(revenue, { "fair-notice": 0, second: 0 });
  assert.deepEqual([money.capital.put_in_gbp, money.capital.spent_gbp, money.capital.left_gbp, money.capital.reserve_gbp, money.capital.to_use_gbp, money.capital.not_planned_gbp], [500, 0, 500, 300, 200, 0]);
  assert.equal(money.capital.put_in[0].amount_gbp, 500);
  assert.equal(money.by_business.find((b) => b.id === "lab"), undefined); // it is not a cost or a sale of any business
  assert.equal(money.recent[0].type, "capital_in");
});

test("a cost paid from lab capital is a normal cost, counted against the capital and its pot", () => {
  const { money, profit_gbp } = runPlan([capIn("2026-11-30"), capOut("2026-11-30", "fair-notice", 5.1), capOut("2026-11-30", "second", 4.9)]);
  assert.equal(profit_gbp, -10);                 // the lab is £10 down: real costs, no sales yet
  assert.equal(money.money_in_gbp, 0);
  assert.equal(money.money_out_gbp, 10);
  assert.deepEqual([money.tax_pot_gbp, money.investment_pot_gbp, money.safe_to_spend_gbp], [0, 0, 0]);
  assert.deepEqual([money.capital.spent_gbp, money.capital.left_gbp, money.capital.to_use_gbp, money.capital.reserve_gbp], [10, 490, 190, 300]);
  const pot = money.capital.pots.find((p) => p.id === "addresses");
  assert.deepEqual([pot.planned_gbp, pot.spent_gbp, pot.left_gbp], [40, 10, 30]);
  assert.equal(money.capital.items, 2);
  assert.equal(money.capital.log.length, 2);
  assert.match(money.capital.log[0].why, /adverts/);
  assert.equal(money.growth.spent_gbp, 0);       // it is not a growth budget spend
  assert.equal(money.recent.filter((r) => r.capital).length, 2);
});

test("capital and earned money stay apart: sales still unlock the growth budget, capital never does", () => {
  const { money } = runPlan([capIn("2026-11-01"), line("2026-11-10", "fair-notice", "in", 100), capOut("2026-11-12", "fair-notice", 20)]);
  assert.equal(money.money_in_gbp, 100);
  assert.equal(money.profit_gbp, 80);
  assert.equal(money.tax_pot_gbp, 24);           // 30% of the £80 profit
  assert.equal(money.growth.unlocked_gbp, 10);   // 10% of the £100 of sales only
  assert.equal(money.capital.left_gbp, 480);
});

test("money back from a capital spend goes back into the capital and its pot, and is not a sale", () => {
  const { money } = runPlan([capIn("2026-11-01"), capOut("2026-11-02", "fair-notice", 30),
    line("2026-11-05", "fair-notice", "in", 30, "Refund for the address", { capital: true, pot: "addresses", why: "The address was cancelled and refunded in full." })]);
  assert.deepEqual([money.money_in_gbp, money.money_out_gbp, money.profit_gbp], [0, 0, 0]);
  assert.deepEqual([money.capital.spent_gbp, money.capital.left_gbp], [0, 500]);
  assert.equal(money.capital.pots.find((p) => p.id === "addresses").left_gbp, 40);
  assert.equal(money.growth.gross_revenue_gbp, 0);
  assert.equal(money.capital.log[0].refund, true);
});

test("a ledger that spends more capital than was put in, or before it was put in, is refused", () => {
  const big = { ...PLAN, pots: [{ ...PLAN.pots[0], planned_gbp: 500 }] };
  assert.match(checkLedger({ entries: [capIn("2026-11-30", 50), capOut("2026-11-30", "fair-notice", 50.01)] }, ids, "2026-11-30", 10, big).join(" "), /more than the lab capital had left/);
  assert.match(checkLedger({ entries: [capOut("2026-11-29", "fair-notice", 5), capIn("2026-11-30")] }, ids, "2026-11-30", 10, PLAN).join(" "), /more than the lab capital had left/);
  assert.match(checkLedger({ entries: [capOut("2026-11-30", "fair-notice", 5)] }, ids, "2026-11-30", 10, PLAN).join(" "), /more than the lab capital had left/);
  assert.deepEqual(checkLedger({ entries: [capIn("2026-11-30"), capOut("2026-11-30", "fair-notice", 40)] }, ids, "2026-11-30", 10, PLAN), []);
});

test("a capital spend must name a pot of the plan and fit inside it", () => {
  assert.match(checkLedger({ entries: [capIn("2026-11-30"), capOut("2026-11-30", "fair-notice", 40.01)] }, ids, "2026-11-30", 10, PLAN).join(" "), /only holds £40\.00/);
  assert.match(checkLedger({ entries: [capIn("2026-11-30"), capOut("2026-11-30", "fair-notice", 5, "nowhere")] }, ids, "2026-11-30", 10, PLAN).join(" "), /must be one of the pots/);
  const noPot = line("2026-11-30", "fair-notice", "out", 5, "Website address", { capital: true, why: "Lets the site apply for adverts later." });
  assert.match(checkLedger({ entries: [capIn("2026-11-30"), noPot] }, ids, "2026-11-30", 10, PLAN).join(" "), /needs a "pot"/);
  const noWhy = line("2026-11-30", "fair-notice", "out", 5, "Website address", { capital: true, pot: "addresses" });
  assert.match(checkLedger({ entries: [capIn("2026-11-30"), noWhy] }, ids, "2026-11-30", 10, PLAN).join(" "), /needs a "why"/);
});

test("capital lines are checked for the wrong marks", () => {
  const both = line("2026-11-30", "fair-notice", "out", 5, "Website address", { capital: true, growth: true, pot: "addresses", why: "Lets the site apply for adverts later." });
  assert.match(checkLedger({ entries: [capIn("2026-11-30"), both] }, ids, "2026-11-30", 10, PLAN).join(" "), /never both/);
  assert.match(checkLedger({ entries: [line("2026-11-30", "fair-notice", "capital_in", 500, "Capital put in")] }, ids, "2026-11-30", 10, PLAN).join(" "), /must be "lab"/);
  assert.match(checkLedger({ entries: [line("2026-11-30", "lab", "out", 5, "A cost", { pot: "addresses" })] }, ids, "2026-11-30", 10, PLAN).join(" "), /"pot" is only for/);
  assert.match(checkLedger({ entries: [line("2026-11-30", "lab", "tax_paid", 5, "Tax", { capital: true, pot: "addresses", why: "Not allowed for a tax payment." })] }, ids, "2026-11-30", 10, PLAN).join(" "), /only a cost/);
});

test("the plan cannot share out more than was put in, and its pots must be well formed", () => {
  assert.match(checkLedger({ entries: [capIn("2026-11-30", 499.99)] }, ids, "2026-11-30", 10, PLAN).join(" "), /more than the £499\.99 of lab capital put in/);
  assert.deepEqual(checkLedger({ entries: [capIn("2026-11-30", 600)] }, ids, "2026-11-30", 10, PLAN), []);
  assert.equal(buildMoney({ entries: [capIn("2026-11-30", 600)] }, config, ventures, NOW, PLAN).money.capital.not_planned_gbp, 100);
  const twice = { pots: [PLAN.pots[0], PLAN.pots[0]] };
  assert.match(checkPlan(twice, []).join(" "), /used twice/);
  assert.match(checkPlan({ pots: [{ id: "x1", name: "Pot", planned_gbp: -1, why: "A reason that is long enough." }] }, []).join(" "), /0 or more/);
  assert.match(checkPlan({}, []).join(" "), /list called "pots"/);
  assert.deepEqual(checkPlan({ pots: [] }, []), []);   // no plan and no capital is fine
});

test("profit put back: 10p of every £1 of total profit is added to the lab capital, and nothing on a loss", () => {
  const plan = { pots: [{ id: "tests", name: "Sales tests", planned_gbp: 500, why: "Small paid tests of something to sell." }] };
  const cap = line("2026-11-30", "lab", "capital_in", 500, "Capital put in");
  // A loss: nothing is added.
  let m = buildMoney({ entries: [cap, line("2026-11-30", "fair-notice", "out", 8.4, "Address", { capital: true, pot: "tests", why: "An address of its own for the site." })] }, withBack, ventures, NOW, plan).money;
  assert.deepEqual([m.capital.reinvest_percent, m.capital.reinvested_gbp, m.capital.pool_gbp, m.capital.left_gbp], [10, 0, 500, 491.6]);
  // A profit of 100 - 8.40 = 91.60: 9.16 is added to the capital.
  const sale = line("2026-11-30", "fair-notice", "in", 100, "Pack sales");
  m = buildMoney({ entries: [cap, line("2026-11-30", "fair-notice", "out", 8.4, "Address", { capital: true, pot: "tests", why: "An address of its own for the site." }), sale] }, withBack, ventures, NOW, plan).money;
  assert.deepEqual([m.profit_gbp, m.capital.reinvested_gbp, m.capital.pool_gbp, m.capital.spent_gbp, m.capital.left_gbp], [91.6, 9.16, 509.16, 8.4, 500.76]);
  // The tax pot and the investment pot are still worked out on the whole profit.
  assert.deepEqual([m.tax_pot_gbp, m.investment_pot_gbp, m.growth.left_gbp], [27.48, 9.16, 10]);
  // Safe to spend keeps back the profit put into the capital as well: 91.60 - 27.48 - 9.16 - 10 - 9.16.
  assert.equal(m.safe_to_spend_gbp, 35.8);
  // The settings file in the repository has the rule switched on at 10%.
  assert.equal(fileConfig.capital_reinvest_percent, 10);
  // With the rule switched off nothing is added.
  m = buildMoney({ entries: [cap, sale] }, config, ventures, NOW, plan).money;
  assert.deepEqual([m.capital.reinvested_gbp, m.capital.pool_gbp], [0, 500]);
});

test("profit put back can be planned and spent, but no more than that", () => {
  const cap = line("2026-11-30", "lab", "capital_in", 500, "Capital put in");
  const sale = line("2026-11-30", "fair-notice", "in", 1000, "Pack sales");
  const ids = ventures.map((v) => v.id);
  const plan = (n) => ({ pots: [{ id: "tests", name: "Sales tests", planned_gbp: n, why: "Small paid tests of something to sell." }] });
  // 10% of the 1,000 profit is 100, so the pots may share out 600 but not 601.
  assert.deepEqual(checkLedger({ entries: [cap, sale] }, ids, "2026-11-30", 10, plan(600), 10), []);
  assert.match(checkLedger({ entries: [cap, sale] }, ids, "2026-11-30", 10, plan(601), 10).join(" "), /more than/);
  assert.match(checkLedger({ entries: [cap, sale] }, ids, "2026-11-30", 10, plan(600), 0).join(" "), /more than/);
});

test("the plan file in the repository fits the ledger in the repository", async () => {
  const plan = JSON.parse(await readFile(new URL("./capital-plan.json", import.meta.url), "utf8"));
  const ledger = JSON.parse(await readFile(new URL("../ledger.json", import.meta.url), "utf8"));
  assert.deepEqual(checkPlan(plan, ledger.entries), []);
  assert.equal(plan.pots.filter((p) => p.reserve === true).length, 1);
});
