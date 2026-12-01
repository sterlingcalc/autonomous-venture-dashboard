// Checks the links on every lab website, from the files in sites/.
//
// Two checks:
//   1. Links between our own pages: does the file exist, and does the place on the page (#name) exist?
//   2. Links to other websites (GOV.UK, Acas, councils): does the page still open, has it moved,
//      and for GOV.UK, has it been marked as withdrawn?
//
// It changes no file. It reads no key and needs no sign-in. The result is printed in plain English
// and, on GitHub, written into the run's summary.
// The run fails only when something is plainly wrong: a link between our own pages that leads nowhere,
// an outside page that says "not found", or a GOV.UK page marked as withdrawn.
// A page that has moved, or a website that will not answer a robot, is listed but does not fail the run.
//
//   node tools/check-links.mjs                 both checks
//   node tools/check-links.mjs --inside-only   only the links between our own pages (no internet needed)
//
// It asks each website slowly (two pages at a time, with a short wait), and says honestly who is asking.

import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";

const HERE = path.dirname(fileURLToPath(import.meta.url));
export const SITES = path.join(HERE, "..", "sites");

// Checked elsewhere, or not a page: the pay links are tried by tools/buying-path.check.cjs.
const SKIP_HOSTS = new Set(["buy.stripe.com", "abacus.jasoncameron.dev"]);
const ASKING_AS = "Mozilla/5.0 (compatible; lab-link-check/1.0; a weekly check that our links to your pages still work)";

// ---------- reading the pages ----------

export function htmlFiles(dir) {
  const out = [];
  for (const e of fs.readdirSync(dir, { withFileTypes: true })) {
    const p = path.join(dir, e.name);
    if (e.isDirectory()) out.push(...htmlFiles(p));
    else if (e.name.endsWith(".html")) out.push(p);
  }
  return out.sort();
}

function unescape(s) {
  return s.replace(/&amp;/g, "&").replace(/&#39;/g, "'").replace(/&quot;/g, '"').replace(/&lt;/g, "<").replace(/&gt;/g, ">");
}

// Links and named places in one page. Scripts and comments are taken out first, so a link built
// inside a script is not read as a link on the page.
export function readPage(html) {
  const clean = html.replace(/<!--[\s\S]*?-->/g, "").replace(/<script\b[\s\S]*?<\/script>/gi, "").replace(/<style\b[\s\S]*?<\/style>/gi, "");
  const links = [];
  const ids = new Set();
  for (const tag of clean.match(/<[a-zA-Z][^>]*>/g) || []) {
    const name = /^<([a-zA-Z0-9]+)/.exec(tag)[1].toLowerCase();
    const id = /\sid\s*=\s*"([^"]*)"/i.exec(tag) || /\sid\s*=\s*'([^']*)'/i.exec(tag);
    if (id) ids.add(unescape(id[1]));
    if (name === "a") {
      const nm = /\sname\s*=\s*"([^"]*)"/i.exec(tag);
      if (nm) ids.add(unescape(nm[1]));
    }
    if (name === "a" || name === "img" || name === "link") {
      if (name === "link" && /rel\s*=\s*"?canonical/i.test(tag)) continue;
      const m = /\s(?:href|src)\s*=\s*"([^"]*)"/i.exec(tag) || /\s(?:href|src)\s*=\s*'([^']*)'/i.exec(tag);
      if (m) links.push(unescape(m[1]));
    }
  }
  return { links, ids };
}

// Everything found in sites/: faults in links between our own pages, and the list of outside links.
export function readSites(root = SITES) {
  const pages = new Map();
  for (const f of htmlFiles(root)) pages.set(f, readPage(fs.readFileSync(f, "utf8")));
  const inside = [];
  const outside = new Map();
  for (const [file, page] of pages) {
    const rel = path.relative(root, file);
    const siteDir = path.join(root, rel.split(path.sep)[0]);
    for (const link of page.links) {
      if (/^(mailto:|tel:|data:|javascript:)/i.test(link)) continue;
      if (/^https?:\/\//i.test(link)) {
        let u;
        try { u = new URL(link); } catch { inside.push({ page: rel, link, fault: "is not a proper web address" }); continue; }
        if (SKIP_HOSTS.has(u.hostname)) continue;
        u.hash = "";
        const key = u.toString();
        if (!outside.has(key)) outside.set(key, new Set());
        outside.get(key).add(rel);
        continue;
      }
      if (/^[a-z][a-z0-9+.-]*:/i.test(link)) { inside.push({ page: rel, link, fault: "is an odd kind of link" }); continue; }
      const [beforeHash, hash = ""] = link.split("#");
      const pathPart = decodeURIComponent(beforeHash.split("?")[0]);
      let target = file;
      if (pathPart !== "") {
        target = pathPart.startsWith("/") ? path.join(siteDir, pathPart) : path.resolve(path.dirname(file), pathPart);
        if (fs.existsSync(target) && fs.statSync(target).isDirectory()) target = path.join(target, "index.html");
        if (!fs.existsSync(target)) { inside.push({ page: rel, link, fault: "leads to a page or file that is not there" }); continue; }
      }
      if (hash && target.endsWith(".html")) {
        const t = pages.get(target);
        if (t && !t.ids.has(decodeURIComponent(hash))) inside.push({ page: rel, link, fault: `leads to a place on the page that is not there (#${hash})` });
      }
    }
  }
  return { pageCount: pages.size, inside, outside };
}

// ---------- asking other websites ----------

function sameSpot(a, b) {
  const x = new URL(a), y = new URL(b);
  const host = (h) => h.replace(/^www\./, "");
  const p = (s) => s.replace(/\/+$/, "");
  if (host(x.hostname) !== host(y.hostname)) return false;
  if (p(x.pathname) === p(y.pathname)) return true;
  // A guide that opens on its first part, or a service that opens on its first step, has not moved:
  // the new address is the one asked for with more on the end.
  return y.pathname.startsWith(p(x.pathname) + "/");
}

// What one answer means, in one word. Kept apart from the asking so it can be tested.
//   ok         the page opened
//   moved      it opened, but at a different address
//   gone       the website says the page is not there (404 or 410)
//   withdrawn  GOV.UK shows its "withdrawn" notice on the page
//   refused    the website would not answer a robot, or was too busy, so nothing is known
export function judge({ asked, final, status, body = "", error = "" }) {
  if (error) return { verdict: "refused", why: error };
  if (status === 404 || status === 410) return { verdict: "gone", why: `the website answered ${status}, page not found` };
  if (status >= 200 && status < 300) {
    if (/(^|\.)gov\.uk$/.test(new URL(final).hostname) && /This [a-z ,]{3,60} was withdrawn on/i.test(body)) {
      return { verdict: "withdrawn", why: "GOV.UK shows its notice that this page was withdrawn" };
    }
    if (!sameSpot(asked, final)) return { verdict: "moved", why: `now at ${final}` };
    return { verdict: "ok", why: "" };
  }
  return { verdict: "refused", why: `the website answered ${status}` };
}

const wait = (ms) => new Promise((r) => setTimeout(r, ms));

async function ask(url, tries = 2) {
  let last = { asked: url, final: url, status: 0, error: "no answer" };
  for (let n = 0; n < tries; n++) {
    if (n) await wait(4000);
    let at = url;
    try {
      let res;
      for (let hop = 0; hop < 8; hop++) {
        res = await fetch(at, {
          redirect: "manual",
          headers: { "user-agent": ASKING_AS, accept: "text/html,application/xhtml+xml,application/pdf;q=0.9,*/*;q=0.8", "accept-language": "en-GB,en;q=0.9" },
          signal: AbortSignal.timeout(25000),
        });
        const to = res.headers.get("location");
        if (res.status >= 300 && res.status < 400 && to) { await res.body?.cancel().catch(() => {}); at = new URL(to, at).toString(); continue; }
        break;
      }
      let body = "";
      const type = res.headers.get("content-type") || "";
      if (res.ok && /html/i.test(type) && /(^|\.)gov\.uk$/.test(new URL(at).hostname)) body = (await res.text()).slice(0, 400000);
      else await res.body?.cancel().catch(() => {});
      last = { asked: url, final: at, status: res.status, body };
      if (res.status < 500 && res.status !== 429) return last;
    } catch (e) {
      last = { asked: url, final: at, status: 0, error: e.name === "TimeoutError" ? "no answer within 25 seconds" : `could not connect (${e.cause?.code || e.name})` };
    }
  }
  return last;
}

// Each website is asked two pages at a time with a short wait between; different websites are asked side by side.
export async function askAll(urls, log = () => {}) {
  const byHost = new Map();
  for (const u of urls) {
    const h = new URL(u).hostname;
    if (!byHost.has(h)) byHost.set(h, []);
    byHost.get(h).push(u);
  }
  const results = new Map();
  await Promise.all([...byHost.entries()].map(async ([host, list]) => {
    const queue = [...list];
    const worker = async () => {
      while (queue.length) {
        const u = queue.shift();
        const answer = await ask(u);
        results.set(u, { ...judge(answer), status: answer.status });
        await wait(350);
      }
    };
    await Promise.all([worker(), worker()]);
    log(`${host}: ${list.length} asked`);
  }));
  return results;
}

// ---------- the report ----------

// 'seen' is opens_for_a_reader from tools/check-links.config.json: pages the robot is told are not found,
// but which the lab opened and read on the date given. They are listed apart and are not counted as faults.
export function report({ pageCount, inside, outside }, results, seen = {}) {
  const lines = [];
  const on = (set) => [...set].sort().map((p) => p.replace(/\/?index\.html$/, "/")).join(", ");
  lines.push("## Link check");
  lines.push("");
  lines.push(`Read ${pageCount} pages on the lab's websites.`);
  lines.push("");
  lines.push("### Links between our own pages");
  if (!inside.length) lines.push("All of them work.");
  for (const f of inside) lines.push(`- **${f.page}**: the link \`${f.link}\` ${f.fault}.`);
  let bad = inside.length;
  if (results) {
    const groups = { gone: [], withdrawn: [], moved: [], reader: [], refused: [], ok: [] };
    for (const [url, r] of results) {
      if (r.verdict === "gone" && seen[url]) groups.reader.push([url, { ...r, why: `${r.why}, but the lab opened and read it on ${seen[url]}` }]);
      else groups[r.verdict].push([url, r]);
    }
    for (const g of Object.values(groups)) g.sort((a, b) => a[0].localeCompare(b[0]));
    bad += groups.gone.length + groups.withdrawn.length;
    lines.push("");
    lines.push("### Links to other websites");
    lines.push(`${results.size} different pages asked for. ${groups.ok.length} opened. ${groups.moved.length} have moved. ${groups.gone.length} were not found. ${groups.withdrawn.length} are marked as withdrawn. ${groups.refused.length + groups.reader.length} could not be checked from here.`);
    const section = (title, list, note) => {
      if (!list.length) return;
      lines.push("");
      lines.push(`#### ${title}`);
      if (note) lines.push(note);
      for (const [url, r] of list) lines.push(`- ${url} (${r.why}). On: ${on(outside.get(url))}`);
    };
    section("Not found: put these right", groups.gone, "The website says the page is not there. Find where it went on the official site, read it, and change the link in the site's build script or facts file.");
    section("Marked as withdrawn: read these again", groups.withdrawn, "GOV.UK still shows the page but says it was withdrawn. Read what replaced it before keeping any fact that came from it.");
    section("Moved: worth pointing at the new address", groups.moved, "These still open, because the website sends the reader on. Read the page at its new address before changing the link.");
    section("Not found by this check, but seen open by the lab", groups.reader, "The website tells this check the page is not there, yet the lab has opened and read it. Open each one again by hand at the daily review after a weekly run, and take it off the list in tools/check-links.config.json once this check can open it.");
    section("Could not be checked from here", groups.refused, "The website would not answer a robot or was too busy. This says nothing about whether the page is there. Open one in a browser if in doubt.");
  }
  return { text: lines.join("\n") + "\n", bad };
}

// ---------- run ----------

async function main() {
  const insideOnly = process.argv.includes("--inside-only");
  const found = readSites();
  let results = null;
  if (!insideOnly) {
    let urls = [...found.outside.keys()].sort();
    const limit = Number(process.env.LINK_LIMIT || 0);
    if (limit) urls = urls.slice(0, limit);
    results = await askAll(urls, (m) => console.log(m));
  }
  let seen = {};
  try { seen = JSON.parse(fs.readFileSync(path.join(HERE, "check-links.config.json"), "utf8")).opens_for_a_reader || {}; } catch { /* no list: every "not found" counts */ }
  const { text, bad } = report(found, results, seen);
  console.log(text);
  if (process.env.GITHUB_STEP_SUMMARY) fs.appendFileSync(process.env.GITHUB_STEP_SUMMARY, text);
  if (bad) { console.log(`${bad} link${bad === 1 ? "" : "s"} to put right.`); process.exit(1); }
  console.log("Nothing to put right.");
}

if (process.argv[1] && path.resolve(process.argv[1]) === fileURLToPath(import.meta.url)) {
  main().catch((e) => { console.error(e); process.exit(2); });
}
