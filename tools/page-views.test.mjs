// Checks for tools/page-views.mjs. Run with:  node --test tools/page-views.test.mjs
import test from "node:test";
import assert from "node:assert/strict";
import { readFile } from "node:fs/promises";
import { keysFromSitemap, readCounter, readCounterPatiently, summarise, applyToData, dayLine, withDay } from "./page-views.mjs";

const reply = (status, body) => ({ status, ok: status >= 200 && status < 300, json: async () => body });
const NOW = new Date("2026-12-01T04:40:00.123Z");

test("counter names come from the page list: 'home' for the front page, the folder name for the rest", () => {
  const base = "https://example.github.io/repo/sites/fair-notice/";
  const xml = `<urlset><url><loc>${base}</loc></url><url><loc>${base}landlord-register/</loc></url>` +
    `<url><loc>${base}landlord-register/</loc></url><url><loc>https://example.github.io/repo/sites/other/x-page/</loc></url></urlset>`;
  assert.deepEqual(keysFromSitemap(xml, "fair-notice"), ["home", "landlord-register"]);
});

test("a site at its own address: counter names come from what follows the address", () => {
  const base = "https://example.co.uk/";
  const xml = `<urlset><url><loc>${base}</loc></url><url><loc>${base}landlord-register/</loc></url>` +
    `<url><loc>https://other.example/x-page/</loc></url></urlset>`;
  assert.deepEqual(keysFromSitemap(xml, "fair-notice", base), ["home", "landlord-register"]);
  assert.deepEqual(keysFromSitemap(xml, "fair-notice", "https://example.co.uk"), ["home", "landlord-register"]);
  assert.deepEqual(keysFromSitemap(xml, "fair-notice"), []);
});

test("every page in the real Fair Notice page list has a counter name, and the build script uses the same space", async () => {
  const xml = await readFile(new URL("../sites/fair-notice/sitemap.xml", import.meta.url), "utf8");
  const config = JSON.parse(await readFile(new URL("./page-views.config.json", import.meta.url), "utf8"));
  const build = await readFile(new URL("./build_fair_notice.py", import.meta.url), "utf8");
  const pages = (xml.match(/<loc>/g) || []).length;
  assert.ok(pages >= 16);
  assert.equal(keysFromSitemap(xml, "fair-notice", config.sites["fair-notice"].address).length, pages);
  assert.ok(build.includes(`COUNT_SPACE = "${config.sites["fair-notice"].space}"`));
  const page = await readFile(new URL("../sites/fair-notice/landlord-register/index.html", import.meta.url), "utf8");
  assert.ok(page.includes(`${config.service}/hit/${config.sites["fair-notice"].space}/landlord-register'`));
});

test("a counter that does not exist yet is 0, and a broken reply is an error, never a guess", async () => {
  const asked = [];
  const ok = async (url) => { asked.push(url); return reply(200, { value: 42 }); };
  assert.equal(await readCounter("https://c.example", "space", "home", ok), 42);
  assert.deepEqual(asked, ["https://c.example/get/space/home"]);
  assert.equal(await readCounter("https://c.example", "space", "home", async () => reply(404, { error: "Key not found" })), 0);
  await assert.rejects(readCounter("https://c.example", "space", "home", async () => reply(429, {})), /replied 429/);
  await assert.rejects(readCounter("https://c.example", "space", "home", async () => reply(200, { nope: 1 })), /no number/);
});

test("the summary adds the pages up and lists the most-read ones", () => {
  const s = summarise({ home: 1200, "a-page": 3, "b-page": 0, "c-page": 3 }, NOW);
  assert.equal(s.visitors, "1,206 page views");
  assert.equal(s.page_views.total, 1206);
  assert.deepEqual(s.page_views.top, [{ page: "home", views: 1200 }, { page: "a-page", views: 3 }, { page: "c-page", views: 3 }]);
  assert.equal(s.page_views.updated, "2026-12-01T04:40:00Z");
  assert.match(s.page_views.note, /not people/);
  assert.equal(summarise({ home: 1 }, NOW).visitors, "1 page view");
  assert.equal(summarise({ home: 0 }, NOW).visitors, "0 page views");
});

test("only the page view lines of the matching business change, and only when a figure changed", () => {
  const data = { sales: { keep: 1 }, money: { keep: 2 }, ventures: [
    { id: "fair-notice", visitors: "Not counted yet", revenue_gbp: 0, playbook: { site: "x" } }, { id: "other", visitors: "untouched" }] };
  const first = { "fair-notice": summarise({ home: 5 }, NOW) };
  assert.equal(applyToData(data, first), true);
  assert.equal(data.ventures[0].visitors, "5 page views");
  assert.deepEqual(data.ventures[0].playbook, { site: "x" });
  assert.equal(data.ventures[1].visitors, "untouched");
  assert.deepEqual([data.sales, data.money], [{ keep: 1 }, { keep: 2 }]);
  const later = { "fair-notice": summarise({ home: 5 }, new Date("2026-12-01T20:40:00Z")) };
  assert.equal(applyToData(data, later), false);
  assert.equal(data.ventures[0].page_views.updated, "2026-12-01T04:40:00Z");
});

test("a line is kept for each day, with running totals, and the first count of a new day is saved", () => {
  const presses = (buy, sample) => [
    { key: "landlord-pack-buy-press", what: "Buy button pressed on the sales page", count: buy },
    { key: "landlord-pack-free-sample", what: "Free sample downloaded", count: sample }];
  const data = { ventures: [{ id: "fair-notice" }, { id: "host-rules-check" }] };
  const at = (iso, counts, p) => summarise(counts, new Date(iso), p, "landlord-pack");
  assert.equal(applyToData(data, {
    "fair-notice": at("2026-12-01T20:40:00Z", { home: 80, "landlord-pack": 17 }, presses(0, 0)),
    "host-rules-check": summarise({ home: 44 }, new Date("2026-12-01T20:40:00Z")) }), true);
  const pv = () => data.ventures[0].page_views;
  assert.deepEqual(pv().by_day, [{ date: "2026-12-01", total: 97, sales_page: 17, buy: 0, sample: 0 }]);
  assert.match(pv().by_day_note, /not people and not sales/);
  // A site with nothing to buy keeps the date and the total only.
  assert.deepEqual(data.ventures[1].page_views.by_day, [{ date: "2026-12-01", total: 44 }]);
  // The counter names are not saved with the presses the dashboard shows.
  assert.deepEqual(pv().presses, [{ what: "Buy button pressed on the sales page", count: 0 }, { what: "Free sample downloaded", count: 0 }]);
  // The same figures on a new day: saved, because that day has no line yet.
  assert.equal(applyToData(data, { "fair-notice": at("2026-12-02T04:40:00Z", { home: 80, "landlord-pack": 17 }, presses(0, 0)) }), true);
  assert.equal(pv().by_day.length, 2);
  // The same figures later the same day: nothing to save.
  assert.equal(applyToData(data, { "fair-notice": at("2026-12-02T12:40:00Z", { home: 80, "landlord-pack": 17 }, presses(0, 0)) }), false);
  // A later count the same day takes the place of that day's line.
  assert.equal(applyToData(data, { "fair-notice": at("2026-12-02T20:40:00Z", { home: 90, "landlord-pack": 40 }, presses(1, 3)) }), true);
  assert.deepEqual(pv().by_day, [
    { date: "2026-12-01", total: 97, sales_page: 17, buy: 0, sample: 0 },
    { date: "2026-12-02", total: 130, sales_page: 40, buy: 1, sample: 3 }]);
});

test("day lines stay in date order, only the newest 60 are kept, and a broken line is dropped", () => {
  let days = [{ date: "2026-12-03", total: 3 }, { date: "nonsense", total: 1 }, null, { date: "2026-12-01", total: "x" }];
  days = withDay(days, { date: "2026-12-02", total: 2 });
  assert.deepEqual(days.map((d) => d.date), ["2026-12-02", "2026-12-03"]);
  for (let i = 0; i < 70; i++) days = withDay(days, { date: new Date(Date.UTC(2027, 0, 1 + i)).toISOString().slice(0, 10), total: i });
  assert.equal(days.length, 60);
  assert.equal(days[59].date, "2027-03-11");
  assert.deepEqual(dayLine({ home: 2, kit: 5 }, new Date("2026-12-05T01:00:00Z"), null, "not-a-page"), { date: "2026-12-05", total: 7 });
});

test("button presses are listed apart and never added to the page views", () => {
  const presses = [{ what: "Buy button pressed on the sales page", count: 2 }, { what: "Free sample downloaded", count: 7 }];
  const s = summarise({ home: 10, "landlord-pack": 4 }, NOW, presses);
  assert.equal(s.visitors, "14 page views");
  assert.equal(s.page_views.total, 14);
  assert.deepEqual(s.page_views.presses, presses);
  assert.match(s.page_views.presses_note, /not a sale/);
  assert.equal("presses" in summarise({ home: 10 }, NOW).page_views, false);
  const data = { ventures: [{ id: "fair-notice" }] };
  assert.equal(applyToData(data, { "fair-notice": s }), true);
  assert.equal(applyToData(data, { "fair-notice": summarise({ home: 10, "landlord-pack": 4 }, NOW, presses) }), false);
  const more = [{ what: "Buy button pressed on the sales page", count: 3 }, { what: "Free sample downloaded", count: 7 }];
  assert.equal(applyToData(data, { "fair-notice": summarise({ home: 10, "landlord-pack": 4 }, NOW, more) }), true);
  assert.equal(data.ventures[0].page_views.presses[0].count, 3);
});

test("each sales page counts presses under the names the settings file lists", async () => {
  const config = JSON.parse(await readFile(new URL("./page-views.config.json", import.meta.url), "utf8"));
  const shop = JSON.parse(await readFile(new URL("./shop.config.json", import.meta.url), "utf8"));
  for (const [id, site] of Object.entries(config.sites)) {
    // A site with nothing to sell has no sales page and must list no press counters.
    if (!shop[id] && site.sales_page) {
      // A pack that is not in tools/shop.config.json: its own sales page must count each press listed.
      const page = await readFile(new URL(`../sites/${id}/${site.sales_page}/index.html`, import.meta.url), "utf8");
      const listed = Object.keys(site.presses || {});
      assert.ok(listed.length >= 1, id);
      for (const key of listed) {
        assert.match(key, /^[A-Za-z0-9_.-]{3,64}$/);
        assert.ok(page.includes(`/hit/${site.space}/${key}'`), `${id}: the sales page does not count "${key}"`);
      }
      continue;
    }
    if (!shop[id]) { assert.equal(Object.keys(site.presses || {}).length, 0, id); continue; }
    const html = await readFile(new URL(`../sites/${id}/${shop[id].folder}/index.html`, import.meta.url), "utf8");
    const keys = Object.keys(site.presses || {});
    assert.equal(keys.length, 2, id);
    for (const key of keys) {
      assert.match(key, /^[A-Za-z0-9_.-]{3,64}$/);
      assert.ok(html.includes(`"${key}"`), `${id}: the sales page does not count "${key}"`);
    }
    assert.ok(html.includes(`/hit/${site.space}/`), id);
  }
});

test("a 'too many requests' reply is waited out and asked again, and still an error if it never clears", async () => {
  const waits = [];
  const wait = async (ms) => { waits.push(ms); };
  let calls = 0;
  const busyTwice = async () => (++calls <= 2 ? reply(429, {}) : reply(200, { value: 7 }));
  assert.equal(await readCounterPatiently("https://c.example", "space", "home", { fetcher: busyTwice, wait }), 7);
  assert.deepEqual(waits, [12000, 12000]);
  let asked = 0;
  const alwaysBusy = async () => { asked++; return { ...reply(429, {}), headers: { get: (h) => (h === "retry-after" ? "3" : null) } }; };
  waits.length = 0;
  await assert.rejects(readCounterPatiently("https://c.example", "space", "home", { fetcher: alwaysBusy, wait, tries: 3 }), /replied 429/);
  assert.equal(asked, 3);
  assert.deepEqual(waits, [3000, 3000]);
  // any other error is not retried
  let once = 0;
  await assert.rejects(readCounterPatiently("https://c.example", "space", "home", { fetcher: async () => { once++; return reply(500, {}); }, wait }), /replied 500/);
  assert.equal(once, 1);
});
