// Checks for tools/page-views.mjs. Run with:  node --test tools/page-views.test.mjs
import test from "node:test";
import assert from "node:assert/strict";
import { readFile } from "node:fs/promises";
import { keysFromSitemap, readCounter, summarise, applyToData } from "./page-views.mjs";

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
  const later = { "fair-notice": summarise({ home: 5 }, new Date("2026-12-02T04:40:00Z")) };
  assert.equal(applyToData(data, later), false);
  assert.equal(data.ventures[0].page_views.updated, "2026-12-01T04:40:00Z");
});
