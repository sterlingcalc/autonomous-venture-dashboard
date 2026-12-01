// Checks for the sales sync, using made-up shop replies. Run with:  node --test tools/sync-sales.test.mjs
import test from "node:test";
import assert from "node:assert/strict";
import { runSync, dayStart, putSalesBlock, findTopLevelValue, shopList } from "./sync-sales.mjs";

const NOW = Date.parse("2026-11-30T12:00:00Z");
const DATA = '{\n  "ui_version": 1,\n  "last_updated": "2026-11-30T02:28:00Z",\n  "working_on_now": "Say \\"hi\\" {to} £ [it]",\n  "ventures": [\n    {\n      "name": "Fair Notice"\n    }\n  ],\n  "accounts": [\n    {\n      "name": "GitHub"\n    }\n  ]\n}';
// Every shop linked to the lab business, as a later run would set it once that business has a shop.
const LINKED = { ventures: { stripe: "Fair Notice", shopify: "Fair Notice", woocommerce: "Fair Notice" } };
const reply = (body, status = 200) => ({ ok: status >= 200 && status < 300, status, json: async () => body });
const secs = (iso) => Date.parse(iso) / 1000;

function fakeShops(routes) {
  const calls = [];
  return {
    calls, retryDelayMs: 0,
    fetch: async (url, options = {}) => {
      calls.push({ url, options });
      for (const [match, handler] of routes) if (url.includes(match)) return handler(url, options);
      throw new Error("no route");
    },
  };
}

test("no keys set: every shop is skipped and nothing fails", async () => {
  const http = fakeShops([]);
  const r = await runSync({ env: {}, dataText: DATA, now: NOW, http, config: LINKED });
  assert.equal(http.calls.length, 0);
  assert.equal(r.changed, true); // first run adds the block
  assert.deepEqual(r.sales.platforms.map((p) => p.status), ["not_set_up", "not_set_up", "not_set_up"]);
  assert.deepEqual(r.sales.last_30_days, { total: 0, orders: 0 });
  const again = await runSync({ env: {}, dataText: r.text, now: NOW + 15 * 60000, http, config: LINKED });
  assert.equal(again.changed, false);
  assert.equal(again.text, r.text);
});

test("only the sales block changes; the rest of the file is kept letter for letter", async () => {
  const r = await runSync({ env: {}, dataText: DATA, now: NOW, http: fakeShops([]), config: LINKED });
  assert.ok(r.text.startsWith(DATA.slice(0, DATA.lastIndexOf("\n}"))));
  const parsed = JSON.parse(r.text);
  assert.equal(parsed.working_on_now, 'Say "hi" {to} £ [it]');
  assert.equal(parsed.last_updated, "2026-11-30T02:28:00Z");
  const replaced = putSalesBlock(r.text, { hello: [1, 2] });
  assert.deepEqual(JSON.parse(replaced).sales, { hello: [1, 2] });
  assert.ok(replaced.startsWith(DATA.slice(0, DATA.lastIndexOf("\n}"))));
  assert.equal(findTopLevelValue('{"a":{"sales":1},"b":"}"}', "sales").found, false);
  assert.deepEqual(JSON.parse(putSalesBlock("{}", { a: 1 })), { sales: { a: 1 } });
  assert.deepEqual(JSON.parse(putSalesBlock('{"sales":1,"z":[{"sales":2}]}', { a: 1 })), { sales: { a: 1 }, z: [{ sales: 2 }] });
});

test("UK day starts are right in winter and summer", () => {
  assert.equal(new Date(dayStart(Date.parse("2026-11-30T12:00:00Z"))).toISOString(), "2026-11-30T00:00:00.000Z");
  assert.equal(new Date(dayStart(Date.parse("2026-07-10T23:30:00Z"))).toISOString(), "2026-07-10T23:00:00.000Z");
  assert.equal(new Date(dayStart(Date.parse("2026-07-10T12:00:00Z"), 1)).toISOString(), "2026-07-08T23:00:00.000Z");
  assert.equal(new Date(dayStart(Date.parse("2026-10-26T12:00:00Z"), 2)).toISOString(), "2026-10-23T23:00:00.000Z");
});

test("Stripe: paid sales counted, refunds taken off, test and failed payments ignored, pages followed", async () => {
  const page1 = { has_more: true, data: [
    { id: "ch_1", paid: true, status: "succeeded", captured: true, livemode: true, currency: "gbp", amount: 24900, amount_refunded: 0, created: secs("2026-11-30T09:15:42Z"), billing_details: { email: "private@example.com" } },
    { id: "ch_2", paid: true, status: "succeeded", captured: true, livemode: true, currency: "gbp", amount: 9900, amount_refunded: 900, created: secs("2026-11-27T10:00:00Z") },
    { id: "ch_3", paid: false, status: "failed", livemode: true, currency: "gbp", amount: 5000, amount_refunded: 0, created: secs("2026-11-30T08:00:00Z") },
  ] };
  const page2 = { has_more: false, data: [
    { id: "ch_4", paid: true, status: "succeeded", captured: true, livemode: true, currency: "gbp", amount: 1000, amount_refunded: 1000, created: secs("2026-11-20T08:00:00Z") },
    { id: "ch_5", paid: true, status: "succeeded", captured: true, livemode: false, currency: "gbp", amount: 7777, amount_refunded: 0, created: secs("2026-11-20T08:00:00Z") },
    { id: "ch_6", paid: true, status: "succeeded", captured: true, livemode: true, currency: "usd", amount: 2000, amount_refunded: 0, created: secs("2026-11-10T08:00:00Z") },
    { id: "ch_7", paid: true, status: "succeeded", captured: true, livemode: true, currency: "jpy", amount: 500, amount_refunded: 0, created: secs("2026-11-10T08:00:00Z") },
  ] };
  const http = fakeShops([["api.stripe.com", (url) => reply(url.includes("starting_after=ch_3") ? page2 : page1)]]);
  const r = await runSync({ env: { STRIPE_SECRET_KEY: "sk_live_abc" }, dataText: DATA, now: NOW, http, config: { ventures: { stripe: "Fair Notice" } } });
  const stripe = r.sales.platforms[0];
  assert.equal(stripe.status, "connected");
  assert.deepEqual(stripe.today, { total: 249, orders: 1 });
  assert.deepEqual(stripe.last_7_days, { total: 339, orders: 2 });
  assert.deepEqual(r.sales.last_30_days, { total: 339, orders: 2 });
  assert.deepEqual(r.sales.other_currencies, [{ currency: "JPY", total: 500, orders: 1 }, { currency: "USD", total: 20, orders: 1 }]);
  assert.deepEqual(r.sales.recent[0], { time: "2026-11-30T09:15:00Z", platform: "Stripe", venture: "Fair Notice", amount: 249, currency: "GBP" });
  assert.equal(http.calls[0].options.headers.Authorization, "Bearer sk_live_abc");
  assert.ok(http.calls[0].url.includes(`created[gte]=${secs("2026-11-01T00:00:00Z")}`));
  // Nothing private or secret reaches the file.
  assert.ok(!/private@example|sk_live|ch_1/.test(r.text));
});

test("Stripe test key is refused in plain words", async () => {
  const http = fakeShops([]);
  const r = await runSync({ env: { STRIPE_SECRET_KEY: "sk_test_abc" }, dataText: DATA, now: NOW, http, config: LINKED });
  assert.equal(r.sales.platforms[0].status, "problem");
  assert.match(r.sales.platforms[0].note, /test key/);
  assert.equal(http.calls.length, 0);
});

test("Shopify: fixed token, paid orders only, second page followed", async () => {
  const order = (createdAt, amount, status = "PAID", extra = {}) => ({ createdAt, cancelledAt: null, test: false, displayFinancialStatus: status, currentTotalPriceSet: { shopMoney: { amount, currencyCode: "GBP" } }, ...extra });
  const pages = [
    { data: { orders: { pageInfo: { hasNextPage: true, endCursor: "c1" }, nodes: [order("2026-11-30T10:00:00Z", "19.99"), order("2026-11-29T10:00:00Z", "5.01", "PENDING"), order("2026-11-29T11:00:00Z", "30.00", "PAID", { test: true })] } } },
    { data: { orders: { pageInfo: { hasNextPage: false, endCursor: null }, nodes: [order("2026-11-12T10:00:00Z", "10.00", "PARTIALLY_REFUNDED"), order("2026-11-12T12:00:00Z", "40.00", "PAID", { cancelledAt: "2026-11-13T00:00:00Z" })] } } },
  ];
  const http = fakeShops([["/graphql.json", (url, o) => reply(JSON.parse(o.body).variables.after ? pages[1] : pages[0])]]);
  const r = await runSync({ env: { SHOPIFY_STORE_DOMAIN: "https://My-Shop.myshopify.com/", SHOPIFY_ACCESS_TOKEN: "shpat_x" }, dataText: DATA, now: NOW, http, config: LINKED });
  const shop = r.sales.platforms[1];
  assert.equal(shop.status, "connected");
  assert.deepEqual(shop.today, { total: 19.99, orders: 1 });
  assert.deepEqual(shop.last_30_days, { total: 29.99, orders: 2 });
  assert.ok(http.calls[0].url.startsWith("https://my-shop.myshopify.com/admin/api/"));
  assert.equal(http.calls[0].options.headers["X-Shopify-Access-Token"], "shpat_x");
  assert.ok(!/my-shop|shpat_x/i.test(r.text));
});

test("Shopify: client ID and secret are swapped for a token; a wrong address is refused", async () => {
  const http = fakeShops([
    ["/admin/oauth/access_token", () => reply({ access_token: "day-token", expires_in: 86399 })],
    ["/graphql.json", () => reply({ data: { orders: { pageInfo: { hasNextPage: false }, nodes: [] } } })],
  ]);
  const r = await runSync({ env: { SHOPIFY_STORE_DOMAIN: "my-shop", SHOPIFY_CLIENT_ID: "id", SHOPIFY_CLIENT_SECRET: "sec" }, dataText: DATA, now: NOW, http, config: LINKED });
  assert.equal(r.sales.platforms[1].status, "connected");
  assert.equal(http.calls[0].options.body, "grant_type=client_credentials&client_id=id&client_secret=sec");
  assert.equal(http.calls[1].options.headers["X-Shopify-Access-Token"], "day-token");
  const bad = await runSync({ env: { SHOPIFY_STORE_DOMAIN: "shop.example.com", SHOPIFY_ACCESS_TOKEN: "t" }, dataText: DATA, now: NOW, http: fakeShops([]), config: LINKED });
  assert.equal(bad.sales.platforms[1].status, "problem");
  const half = await runSync({ env: { SHOPIFY_STORE_DOMAIN: "my-shop" }, dataText: DATA, now: NOW, http: fakeShops([]), config: LINKED });
  assert.equal(half.sales.platforms[1].status, "not_set_up");
  assert.match(half.sales.platforms[1].note, /missing/);
});

test("WooCommerce: paid orders, refunds taken off, falls back when the host drops the sign-in header", async () => {
  const rows = [
    { id: 1, status: "completed", currency: "GBP", total: "50.00", date_created_gmt: "2026-11-30T07:30:10", refunds: [{ id: 9, total: "-12.50" }] },
    { id: 2, status: "processing", currency: "GBP", total: "20.00", date_created_gmt: "2026-11-25T07:30:10", refunds: [] },
    { id: 3, status: "on-hold", currency: "GBP", total: "99.00", date_created_gmt: "2026-11-25T07:30:10", refunds: [] },
    { id: 4, status: "refunded", currency: "GBP", total: "15.00", date_created_gmt: "2026-11-25T07:30:10", refunds: [{ id: 8, total: "-15.00" }] },
  ];
  const http = fakeShops([["/wp-json/wc/v3/orders", (url, o) => (o.headers?.Authorization ? reply({}, 401) : reply(rows))]]);
  const r = await runSync({ env: { WOO_URL: "https://shop.example.com/", WOO_CONSUMER_KEY: "ck_1", WOO_CONSUMER_SECRET: "cs_1" }, dataText: DATA, now: NOW, http, config: LINKED });
  const woo = r.sales.platforms[2];
  assert.equal(woo.status, "connected");
  assert.deepEqual(woo.today, { total: 37.5, orders: 1 });
  assert.deepEqual(woo.last_30_days, { total: 57.5, orders: 2 });
  assert.ok(http.calls.at(-1).url.includes("consumer_key=ck_1"));
  assert.ok(http.calls[0].url.includes("after=2026-11-01T00%3A00%3A00&"));
  assert.ok(!/shop\.example|ck_1|cs_1/.test(r.text));
  const plain = await runSync({ env: { WOO_URL: "http://shop.example.com", WOO_CONSUMER_KEY: "a", WOO_CONSUMER_SECRET: "b" }, dataText: DATA, now: NOW, http: fakeShops([]), config: LINKED });
  assert.match(plain.sales.platforms[2].note, /https/);
});

test("a shop that stops answering keeps its last good figures and never fails the run", async () => {
  const good = fakeShops([["api.stripe.com", () => reply({ has_more: false, data: [{ id: "ch_1", paid: true, status: "succeeded", captured: true, livemode: true, currency: "gbp", amount: 4200, amount_refunded: 0, created: secs("2026-11-30T09:00:00Z") }] })]]);
  const first = await runSync({ env: { STRIPE_SECRET_KEY: "rk_live_1" }, dataText: DATA, now: NOW, http: good, config: LINKED });
  const down = fakeShops([["api.stripe.com", () => reply({}, 503)]]);
  const second = await runSync({ env: { STRIPE_SECRET_KEY: "rk_live_1" }, dataText: first.text, now: NOW + 900000, http: down, config: LINKED });
  assert.equal(down.calls.length, 3); // tried three times
  assert.equal(second.sales.platforms[0].status, "problem");
  assert.deepEqual(second.sales.today, { total: 42, orders: 1 });
  assert.equal(second.sales.recent.length, 1);
  assert.equal(second.warnings.length, 1);
  const denied = fakeShops([["api.stripe.com", () => reply({}, 401)]]);
  const third = await runSync({ env: { STRIPE_SECRET_KEY: "rk_live_1" }, dataText: first.text, now: NOW, http: denied, config: LINKED });
  assert.equal(denied.calls.length, 1);
  assert.match(third.sales.platforms[0].note, /did not accept the key/);
  const back = await runSync({ env: { STRIPE_SECRET_KEY: "rk_live_1" }, dataText: second.text, now: NOW + 1800000, http: good, config: LINKED });
  assert.equal(back.sales.platforms[0].status, "connected");
  assert.equal(back.sales.last_updated, "2026-11-30T12:30:00Z");
});

test("recent sales can be switched off", async () => {
  const http = fakeShops([["api.stripe.com", () => reply({ has_more: false, data: [{ id: "ch_1", paid: true, status: "succeeded", captured: true, livemode: true, currency: "gbp", amount: 4200, amount_refunded: 0, created: secs("2026-11-30T09:00:00Z") }] })]]);
  const r = await runSync({ env: { STRIPE_SECRET_KEY: "sk_live_1" }, dataText: DATA, now: NOW, http, config: { ...LINKED, recent_sales_to_show: 0 } });
  assert.deepEqual(r.sales.recent, []);
  assert.deepEqual(r.sales.today, { total: 42, orders: 1 });
});

test("shops not linked to a lab business are never read, even when their keys are saved", async () => {
  const env = { STRIPE_SECRET_KEY: "sk_live_old", SHOPIFY_STORE_DOMAIN: "old-shop", SHOPIFY_ACCESS_TOKEN: "t", WOO_URL: "https://old.example.com", WOO_CONSUMER_KEY: "a", WOO_CONSUMER_SECRET: "b" };
  // The settings file as it ships: no shop is linked.
  const none = fakeShops([]);
  const r1 = await runSync({ env, dataText: DATA, now: NOW, http: none, config: { ventures: { stripe: "", shopify: "", woocommerce: "" } } });
  assert.equal(none.calls.length, 0);
  assert.deepEqual(r1.sales.platforms.map((p) => p.status), ["not_set_up", "not_set_up", "not_set_up"]);
  assert.deepEqual(r1.sales.last_30_days, { total: 0, orders: 0 });
  // No settings at all, and a name that is not one of the lab's businesses.
  const r2 = await runSync({ env, dataText: DATA, now: NOW, http: none });
  const r3 = await runSync({ env, dataText: DATA, now: NOW, http: none, config: { ventures: { stripe: "Some Older Shop", shopify: "fair notice", woocommerce: "Fair Notice " } } });
  // Only WooCommerce in r3 is tried (three attempts), because its name matches once spaces are trimmed.
  assert.equal(none.calls.length, 3);
  assert.ok(none.calls.every((c) => c.url.includes("/wp-json/wc/v3/orders")));
  assert.deepEqual(r2.sales.platforms.map((p) => p.status), ["not_set_up", "not_set_up", "not_set_up"]);
  assert.equal(r3.sales.platforms[0].status, "not_set_up");
  assert.equal(r3.sales.platforms[0].venture, "");
  assert.equal(r3.sales.platforms[1].status, "not_set_up");
  // A lab business that is later removed from data.json stops its shop being read.
  const gone = fakeShops([]);
  const r4 = await runSync({ env, dataText: DATA.replace('"Fair Notice"', '"Renamed"'), now: NOW, http: gone, config: LINKED });
  assert.equal(gone.calls.length, 0);
  assert.deepEqual(r4.sales.platforms.map((p) => p.venture), ["", "", ""]);
});

// ---------- two Stripe accounts, one for each business ----------

const TWO_DATA = DATA.replace('{\n      "name": "Fair Notice"\n    }', '{\n      "name": "Fair Notice"\n    },\n    {\n      "name": "Job Rights Check"\n    }');
const TWO = { ventures: { stripe: "", shopify: "", woocommerce: "" }, stripe_accounts: [
  { secret: "STRIPE_KEY_FAIR_NOTICE", venture: "Fair Notice" },
  { secret: "STRIPE_KEY_JOB_RIGHTS_CHECK", venture: "Job Rights Check" },
] };
const charge = (id, pence, iso) => ({ id, paid: true, status: "succeeded", captured: true, livemode: true, currency: "gbp", amount: pence, amount_refunded: 0, created: secs(iso) });
// Answers each Stripe call from the key it was made with, so the test shows each account is read with its own key.
const twoStripes = (byKey) => fakeShops([["api.stripe.com", (url, options) => {
  const key = String(options.headers.Authorization).replace("Bearer ", "");
  return byKey[key] ? byKey[key]() : reply({}, 401);
}]]);

test("two Stripe accounts: each is read with its own key and shown under its own business", async () => {
  const http = twoStripes({
    rk_live_fn: () => reply({ has_more: false, data: [charge("ch_a", 1200, "2026-11-30T09:00:00Z")] }),
    rk_live_jrc: () => reply({ has_more: false, data: [charge("ch_b", 1900, "2026-11-30T10:00:00Z"), charge("ch_c", 1900, "2026-11-29T10:00:00Z")] }),
  });
  const env = { STRIPE_KEY_FAIR_NOTICE: "rk_live_fn", STRIPE_KEY_JOB_RIGHTS_CHECK: "rk_live_jrc" };
  const r = await runSync({ env, dataText: TWO_DATA, now: NOW, http, config: TWO });
  assert.equal(http.calls.length, 2);
  assert.deepEqual(r.sales.platforms.map((p) => [p.id, p.name, p.venture, p.status]), [
    ["stripe-fair-notice", "Stripe", "Fair Notice", "connected"],
    ["stripe-job-rights-check", "Stripe", "Job Rights Check", "connected"],
    ["shopify", "Shopify", "", "not_set_up"],
    ["woocommerce", "WooCommerce", "", "not_set_up"],
  ]);
  assert.deepEqual(r.sales.platforms[0].last_30_days, { total: 12, orders: 1 });
  assert.deepEqual(r.sales.platforms[1].last_30_days, { total: 38, orders: 2 });
  assert.deepEqual(r.sales.today, { total: 31, orders: 2 });
  assert.deepEqual(r.sales.last_30_days, { total: 50, orders: 3 });
  assert.deepEqual(r.sales.recent.map((x) => [x.venture, x.amount]), [["Job Rights Check", 19], ["Fair Notice", 12], ["Job Rights Check", 19]]);
  // Nothing private and no key reaches the file.
  assert.ok(!/rk_live|ch_a|ch_b|STRIPE_KEY/.test(r.text));
});

test("two Stripe accounts: one key missing or one account down never hides the other", async () => {
  const http = twoStripes({ rk_live_fn: () => reply({ has_more: false, data: [charge("ch_a", 1200, "2026-11-30T09:00:00Z")] }) });
  // Only one key saved: the other account is skipped quietly.
  const one = await runSync({ env: { STRIPE_KEY_FAIR_NOTICE: "rk_live_fn" }, dataText: TWO_DATA, now: NOW, http, config: TWO });
  assert.equal(http.calls.length, 1);
  assert.deepEqual(one.sales.platforms.slice(0, 2).map((p) => p.status), ["connected", "not_set_up"]);
  assert.equal(one.warnings.length, 0);
  // Both saved, then one account stops answering: its last good figures and its own latest sale stay.
  const both = twoStripes({
    rk_live_fn: () => reply({ has_more: false, data: [charge("ch_a", 1200, "2026-11-30T09:00:00Z")] }),
    rk_live_jrc: () => reply({ has_more: false, data: [charge("ch_b", 1900, "2026-11-30T10:00:00Z")] }),
  });
  const env = { STRIPE_KEY_FAIR_NOTICE: "rk_live_fn", STRIPE_KEY_JOB_RIGHTS_CHECK: "rk_live_jrc" };
  const first = await runSync({ env, dataText: TWO_DATA, now: NOW, http: both, config: TWO });
  const half = twoStripes({ rk_live_fn: () => reply({ has_more: false, data: [charge("ch_a", 1200, "2026-11-30T09:00:00Z"), charge("ch_d", 1200, "2026-11-30T11:00:00Z")] }), rk_live_jrc: () => reply({}, 503) });
  const second = await runSync({ env, dataText: first.text, now: NOW + 900000, http: half, config: TWO });
  assert.deepEqual(second.sales.platforms.slice(0, 2).map((p) => p.status), ["connected", "problem"]);
  assert.deepEqual(second.sales.platforms[0].today, { total: 24, orders: 2 });
  assert.deepEqual(second.sales.platforms[1].today, { total: 19, orders: 1 });
  assert.deepEqual(second.sales.recent.map((x) => [x.venture, x.amount]), [["Fair Notice", 12], ["Job Rights Check", 19], ["Fair Notice", 12]]);
  assert.equal(second.warnings.length, 1);
});

test("two Stripe accounts: only lab businesses and only secrets named STRIPE_KEY_... are ever read", async () => {
  const http = twoStripes({ sk_live_old: () => reply({ has_more: false, data: [charge("ch_x", 99900, "2026-11-30T09:00:00Z")] }) });
  const env = { STRIPE_SECRET_KEY: "sk_live_old", STRIPE_KEY_OLD_SHOP: "sk_live_old", GITHUB_TOKEN: "sk_live_old", STRIPE_KEY_FAIR_NOTICE: "sk_live_old" };
  const config = { ventures: { stripe: "Fair Notice" }, stripe_accounts: [
    { secret: "GITHUB_TOKEN", venture: "Fair Notice" },          // not a Stripe secret name: dropped
    { secret: "STRIPE_SECRET_KEY", venture: "Fair Notice" },     // the old single name: dropped
    { secret: "STRIPE_KEY_OLD_SHOP", venture: "Some Older Shop" }, // not a lab business: listed but never read
    { secret: "STRIPE_KEY_FAIR_NOTICE", venture: "Fair Notice" },
    { secret: "STRIPE_KEY_OLD_SHOP", venture: "Fair Notice" },   // a second key for the same business: dropped
  ] };
  assert.deepEqual(shopList(config).map((s) => [s.id, s.secret || ""]), [
    ["stripe-some-older-shop", "STRIPE_KEY_OLD_SHOP"], ["stripe-fair-notice", "STRIPE_KEY_FAIR_NOTICE"], ["shopify", ""], ["woocommerce", ""],
  ]);
  const r = await runSync({ env, dataText: TWO_DATA, now: NOW, http, config });
  assert.equal(http.calls.length, 1);
  assert.deepEqual(r.sales.platforms.slice(0, 2).map((p) => [p.venture, p.status]), [["", "not_set_up"], ["Fair Notice", "connected"]]);
  // With no stripe_accounts the old single line is used, exactly as before.
  assert.deepEqual(shopList({ ventures: { stripe: "Fair Notice" } }).map((s) => s.id), ["stripe", "shopify", "woocommerce"]);
  assert.deepEqual(shopList({ stripe_accounts: [] }).map((s) => s.id), ["stripe", "shopify", "woocommerce"]);
});
