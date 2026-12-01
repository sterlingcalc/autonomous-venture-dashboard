// Tests for tools/check-links.mjs. Run with: node --test tools/check-links.test.mjs
import test from "node:test";
import assert from "node:assert/strict";
import fs from "node:fs";
import os from "node:os";
import path from "node:path";
import { readPage, readSites, judge, report } from "./check-links.mjs";

test("reads links and named places, and leaves scripts and comments alone", () => {
  const p = readPage(`<a href="../a/#top">x</a><img src='pic.png'><h2 id="top">T</h2>
    <!-- <a href="gone/">old</a> --><script>var s='<a href="made-up/">';</script>
    <link rel="canonical" href="https://example.org/"><link rel="stylesheet" href="style.css">
    <a href="https://www.gov.uk/x?a=1&amp;b=2">g</a>`);
  assert.deepEqual(p.links, ["../a/#top", "pic.png", "style.css", "https://www.gov.uk/x?a=1&b=2"]);
  assert.ok(p.ids.has("top"));
});

test("finds a link to a missing page and a missing place on a page", () => {
  const root = fs.mkdtempSync(path.join(os.tmpdir(), "links-"));
  const w = (f, s) => { fs.mkdirSync(path.dirname(path.join(root, f)), { recursive: true }); fs.writeFileSync(path.join(root, f), s); };
  w("one/index.html", `<a href="guide/">ok</a><a href="guide/#facts">ok</a><a href="guide/#nope">bad</a><a href="missing/">bad</a>
    <a href="#here">bad</a><a href="https://www.gov.uk/a#part">out</a><a href="https://buy.stripe.com/x">pay</a><a href="mailto:x">m</a>`);
  w("one/guide/index.html", `<h2 id="facts">F</h2><a href="../">home</a><a href="https://www.gov.uk/a">out</a>`);
  const r = readSites(root);
  assert.equal(r.pageCount, 2);
  assert.deepEqual(r.inside.map((f) => f.link).sort(), ["#here", "guide/#nope", "missing/"]);
  assert.deepEqual([...r.outside.keys()], ["https://www.gov.uk/a"]);
  assert.equal(r.outside.get("https://www.gov.uk/a").size, 2);
  fs.rmSync(root, { recursive: true });
});

test("judges an answer", () => {
  const a = "https://www.gov.uk/guide";
  assert.equal(judge({ asked: a, final: a, status: 200 }).verdict, "ok");
  assert.equal(judge({ asked: a, final: a + "/", status: 200 }).verdict, "ok");
  assert.equal(judge({ asked: "https://gov.uk/guide", final: a, status: 200 }).verdict, "ok");
  assert.equal(judge({ asked: a, final: "https://www.gov.uk/new-guide", status: 200 }).verdict, "moved");
  // A guide that opens on its first part, and a service that opens on its first step, have not moved.
  assert.equal(judge({ asked: a, final: a + "/first-part", status: 200 }).verdict, "ok");
  assert.equal(judge({ asked: "https://service.example/", final: "https://service.example/start", status: 200 }).verdict, "ok");
  assert.equal(judge({ asked: a, final: "https://www.gov.uk/guide-for-landlords", status: 200 }).verdict, "moved");
  assert.equal(judge({ asked: a, final: "https://other.example/guide/first-part", status: 200 }).verdict, "moved");
  assert.equal(judge({ asked: a, final: a, status: 404 }).verdict, "gone");
  assert.equal(judge({ asked: a, final: a, status: 410 }).verdict, "gone");
  assert.equal(judge({ asked: a, final: a, status: 403 }).verdict, "refused");
  assert.equal(judge({ asked: a, final: a, status: 503 }).verdict, "refused");
  assert.equal(judge({ asked: a, final: a, status: 0, error: "no answer within 25 seconds" }).verdict, "refused");
  assert.equal(judge({ asked: a, final: a, status: 200, body: "<h2>This guidance was withdrawn on 1 May 2026</h2>" }).verdict, "withdrawn");
  // The same words on another website are not GOV.UK's notice.
  assert.equal(judge({ asked: "https://www.acas.org.uk/x", final: "https://www.acas.org.uk/x", status: 200, body: "This guidance was withdrawn on 1 May" }).verdict, "ok");
});

test("the report counts only real faults as things to put right", () => {
  const outside = new Map([["https://a.example/1", new Set(["s/index.html"])], ["https://a.example/2", new Set(["s/g/index.html"])], ["https://a.example/3", new Set(["s/index.html"])]]);
  const results = new Map([
    ["https://a.example/1", { verdict: "gone", why: "the website answered 404, page not found" }],
    ["https://a.example/2", { verdict: "moved", why: "now at https://a.example/22" }],
    ["https://a.example/3", { verdict: "refused", why: "the website answered 403" }],
  ]);
  const r = report({ pageCount: 2, inside: [], outside }, results);
  assert.equal(r.bad, 1);
  assert.match(r.text, /Not found: put these right/);
  assert.match(r.text, /On: s\/g\//);
  // A page the lab has opened and read by hand is listed apart and is not a fault.
  const seen = report({ pageCount: 2, inside: [], outside }, results, { "https://a.example/1": "2026-12-01" });
  assert.equal(seen.bad, 0);
  assert.match(seen.text, /seen open by the lab/);
  assert.match(seen.text, /read it on 2026-12-01/);
  assert.doesNotMatch(seen.text, /Not found: put these right/);
  const clean = report({ pageCount: 2, inside: [], outside }, null);
  assert.equal(clean.bad, 0);
  assert.match(clean.text, /All of them work/);
});
