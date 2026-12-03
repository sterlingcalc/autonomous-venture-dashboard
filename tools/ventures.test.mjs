import test from "node:test";
import assert from "node:assert/strict";
import { statusOf, views7, build } from "./ventures.mjs";
import { dates, total, readAll } from "./cf-analytics.mjs";
import { checkOne } from "./venture-health.mjs";

test("status words become live, building or paused", () => {
  assert.equal(statusOf("Live"), "live");
  assert.equal(statusOf("Live, website offline"), "paused");
  assert.equal(statusOf("Being built"), "building");
});

test("page views in the last 7 days come from the running totals", () => {
  const days = [{ date: "2026-12-01", total: 100 }, { date: "2026-12-05", total: 150 }, { date: "2026-12-09", total: 400 }];
  assert.deepEqual(views7(days, "2026-12-09"), { page_views: 300, up_to: "2026-12-09", days_counted: 7 });
  assert.equal(views7(days.slice(0, 2), "2026-12-05").page_views, 150);
  assert.equal(views7([], "2026-12-05"), null);
});

test("the registry keeps Cloudflare's figures and marks a shared address", () => {
  const data = { ventures: [{ id: "a", name: "A", status: "Live", playbook: { site: "https://a.example/" } },
    { id: "b", name: "B", status: "Live", playbook: { site: "https://sterlingcalc.github.io/autonomous-venture-dashboard/sites/b/" } }] };
  const out = build(data, { ventures: { a: { launched: "2026-12-01", primary_kpi: "x" } } }, { ventures: [{ id: "a", traffic_7d: { requests: 5 } }] }, "2026-12-03T00:00:00Z");
  assert.equal(out.ventures[0].traffic_7d.requests, 5);
  assert.equal(out.ventures[0].own_address, true);
  assert.equal(out.ventures[1].own_address, false);
  assert.equal(out.ventures[1].launched, null);
});

test("Cloudflare dates are the 7 whole days before today, and totals add up", () => {
  assert.deepEqual(dates("2026-12-10T05:00:00Z"), { from: "2026-12-03", to: "2026-12-09" });
  const t = total([{ sum: { requests: 10, pageViews: 4 }, uniq: { uniques: 3 } }, { sum: { requests: 5, pageViews: 1 }, uniq: { uniques: 2 } }], { from: "a", to: "b" }, "now");
  assert.equal(t.requests, 15); assert.equal(t.page_views, 5); assert.equal(t.daily_visitors_added_up, 5);
});

test("Cloudflare traffic is read only for sites with their own address, and a zone number never shows", async () => {
  const asked = [];
  const http = async (url, init) => {
    asked.push(url);
    if (url.includes("/zones?name=bad.example")) return { ok: false, status: 403, json: async () => ({ success: false, errors: [{ message: "no access to 0123456789abcdef0123456789abcdef" }] }) };
    if (url.includes("/zones?")) return { ok: true, status: 200, json: async () => ({ success: true, result: [{ id: "z1" }] }) };
    assert.equal(init.headers.Authorization, "Bearer t");
    return { ok: true, status: 200, json: async () => ({ data: { viewer: { zones: [{ httpRequests1dGroups: [{ sum: { requests: 7, pageViews: 2 }, uniq: { uniques: 1 } }] }] } } }) };
  };
  const reg = { ventures: [{ id: "a", own_address: true, domain: "a.example" }, { id: "b", own_address: false, domain: "sterlingcalc.github.io" }, { id: "c", own_address: true, domain: "bad.example" }] };
  const notes = await readAll(reg, "t", http, "2026-12-10T05:00:00Z");
  assert.equal(reg.ventures[0].traffic_7d.requests, 7);
  assert.equal(reg.ventures[1].traffic_7d, undefined);
  assert.ok(!asked.some((u) => u.includes("github.io")));
  assert.ok(notes.join(" ").includes("(number hidden)") && !notes.join(" ").includes("0123456789abcdef"));
});

test("the health check finds a missing buy link and a wrong-address page that answers 200", async () => {
  const page = "<html><head><title>A good site</title></head><body>" + "x".repeat(2000) + "</body></html>";
  const reply = (status, text) => ({ status, text: async () => text });
  const v = { id: "a", name: "A", url: "https://a.example/", own_address: true, sales_page: "pack/", pay_link_starts: "https://buy.stripe.com/" };
  const good = async (url) => url.endsWith("sitemap.xml") ? reply(200, "<loc>https://a.example/</loc>") : url.endsWith("robots.txt") ? reply(200, "Sitemap: x")
    : url.includes("no-such-page") ? reply(404, "") : url.endsWith("pack/") ? reply(200, page + "https://buy.stripe.com/abc") : reply(200, page);
  assert.deepEqual((await checkOne(v, good, 1)).faults, []);
  const bad = async (url) => url.includes("no-such-page") ? reply(200, page) : url.endsWith("pack/") ? reply(200, page) : good(url);
  const r = await checkOne(v, bad, 1);
  assert.equal(r.ok, false); assert.equal(r.faults.length, 2);
});
