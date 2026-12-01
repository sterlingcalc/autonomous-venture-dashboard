// Checks every link on the lab's websites (the built pages under sites/).
//
// Inside links (to another page or file of the same site) are checked against the files in this repository.
// Outside links (councils, GOV.UK, Acas and so on) are each asked for once, slowly, from GitHub's machines,
// because the cloud command line cannot reach those sites.
//
// It changes no file. The result is printed and written to the run's summary.
// It fails only when an inside link points at nothing, or an outside page is plainly gone (404 or 410).
// A site that refuses robots, times out or has a bad day is listed as "could not tell" and does not fail the run.
//
// Run:  node tools/check-links.mjs            (everything)
//       node tools/check-links.mjs --inside   (inside links only, needs no internet)
import fs from 'node:fs';
import path from 'node:path';

const ROOT = path.resolve(path.dirname(new URL(import.meta.url).pathname), '..');
const SITES = path.join(ROOT, 'sites');
const INSIDE_ONLY = process.argv.includes('--inside');
// Hosts that are the lab's own, or that are checked another way, or that must not be asked for by a robot.
const OWN = { 'fair-notice': 'fairnoticecheck.co.uk', 'job-rights-check': 'jobrightscheck.co.uk' };
const SHARED = 'sterlingcalc.github.io';
const SKIP_HOSTS = new Set(['buy.stripe.com', 'abacus.jasoncameron.dev', 'ntfy.sh', 'fonts.googleapis.com', 'fonts.gstatic.com']);

function walk(dir, out = []) {
  for (const n of fs.readdirSync(dir, { withFileTypes: true })) {
    const p = path.join(dir, n.name);
    if (n.isDirectory()) walk(p, out);
    else if (n.name.endsWith('.html') && !/^google[0-9a-f]+\.html$/.test(n.name)) out.push(p);
  }
  return out;
}

function unescapeHtml(s) {
  return s.replace(/&amp;/g, '&').replace(/&#39;/g, "'").replace(/&quot;/g, '"').replace(/&lt;/g, '<').replace(/&gt;/g, '>');
}

// A link inside the same site: does the file it points at exist?
function insideTarget(siteDir, fromFile, href) {
  let p = href.split('#')[0].split('?')[0];
  if (!p) return true;
  let target;
  if (p.startsWith('/')) target = path.join(siteDir, p);
  else target = path.resolve(path.dirname(fromFile), p);
  if (!target.startsWith(SITES) && !target.startsWith(ROOT)) return false;
  try {
    const st = fs.statSync(target);
    return st.isDirectory() ? fs.existsSync(path.join(target, 'index.html')) : true;
  } catch { return false; }
}

const insideBad = [];            // { page, href }
const outside = new Map();       // url -> Set of pages it is on
let pages = 0, insideCount = 0;

for (const site of fs.readdirSync(SITES)) {
  const siteDir = path.join(SITES, site);
  if (!fs.statSync(siteDir).isDirectory()) continue;
  for (const file of walk(siteDir)) {
    pages++;
    const html = fs.readFileSync(file, 'utf8').replace(/<script[\s\S]*?<\/script>/g, '');
    const rel = path.relative(SITES, file);
    for (const m of html.matchAll(/<a\b[^>]*?\bhref="([^"]*)"/g)) {
      const href = unescapeHtml(m[1].trim());
      if (!href || href.startsWith('#') || /^(mailto:|tel:|javascript:|data:)/i.test(href)) continue;
      if (/^https?:\/\//i.test(href)) {
        let u;
        try { u = new URL(href); } catch { insideBad.push({ page: rel, href }); continue; }
        if (SKIP_HOSTS.has(u.hostname)) continue;
        // A full address that points back at one of the lab's own sites is checked as a file.
        const ownSite = Object.keys(OWN).find((k) => OWN[k] === u.hostname);
        if (ownSite) {
          insideCount++;
          if (!insideTarget(path.join(SITES, ownSite), path.join(SITES, ownSite, 'index.html'), u.pathname)) insideBad.push({ page: rel, href });
          continue;
        }
        if (u.hostname === SHARED) {
          insideCount++;
          const p = u.pathname.replace(/^\/autonomous-venture-dashboard/, '');
          if (!insideTarget(ROOT, path.join(ROOT, 'index.html'), p)) insideBad.push({ page: rel, href });
          continue;
        }
        u.hash = '';
        const key = u.toString();
        if (!outside.has(key)) outside.set(key, new Set());
        outside.get(key).add(rel);
      } else {
        insideCount++;
        // On a site with its own address, a link starting with "/" is from the top of that site's folder.
        if (!insideTarget(siteDir, file, href)) insideBad.push({ page: rel, href });
      }
    }
  }
}

const sleep = (ms) => new Promise((r) => setTimeout(r, ms));

async function ask(url) {
  const ctl = new AbortController();
  const timer = setTimeout(() => ctl.abort(), 25000);
  try {
    const res = await fetch(url, {
      redirect: 'follow', signal: ctl.signal,
      headers: { 'user-agent': 'Mozilla/5.0 (compatible; link-check)', accept: 'text/html,application/pdf,*/*;q=0.8', 'accept-language': 'en-GB,en;q=0.9' },
    });
    try { await res.body?.cancel(); } catch { /* nothing to do */ }
    return { code: res.status };
  } catch (e) {
    return { code: 0, why: e.name === 'AbortError' ? 'no answer in 25 seconds' : String(e.cause?.code || e.message).slice(0, 60) };
  } finally { clearTimeout(timer); }
}

const gone = [], unsure = [];
let fine = 0;
if (!INSIDE_ONLY) {
  // One host at a time for each host, with a pause, so no council's site is hammered.
  const byHost = new Map();
  for (const url of outside.keys()) {
    const h = new URL(url).hostname;
    if (!byHost.has(h)) byHost.set(h, []);
    byHost.get(h).push(url);
  }
  const hosts = [...byHost.keys()];
  let next = 0;
  async function worker() {
    while (next < hosts.length) {
      const h = hosts[next++];
      for (const url of byHost.get(h)) {
        let r = await ask(url);
        if (!(r.code >= 200 && r.code < 400)) { await sleep(4000); r = await ask(url); }
        if (r.code >= 200 && r.code < 400) fine++;
        else if (r.code === 404 || r.code === 410) gone.push({ url, code: r.code });
        else unsure.push({ url, why: r.code ? 'reply ' + r.code : r.why });
        await sleep(1500);
      }
    }
  }
  await Promise.all(Array.from({ length: 6 }, worker));
}

const lines = [];
lines.push('## Links on the lab websites');
lines.push('');
lines.push(`Pages read: ${pages}. Inside links: ${insideCount}. Different outside links: ${outside.size}.`);
lines.push('');
if (insideBad.length) {
  lines.push(`### Inside links that point at nothing (${insideBad.length})`);
  for (const b of insideBad) lines.push(`- on \`${b.page}\`: \`${b.href}\``);
} else lines.push('Every inside link points at a page or file that exists.');
lines.push('');
if (INSIDE_ONLY) lines.push('Outside links were not asked for (inside-only run).');
else {
  lines.push(`Outside links that opened: ${fine} of ${outside.size}.`);
  lines.push('');
  if (gone.length) {
    lines.push(`### Outside pages that are gone (${gone.length})`);
    for (const g of gone) lines.push(`- ${g.url} (reply ${g.code}), linked from: ${[...outside.get(g.url)].slice(0, 6).map((p) => '`' + p + '`').join(', ')}`);
    lines.push('');
  } else lines.push('No outside page is plainly gone.');
  if (unsure.length) {
    lines.push('');
    lines.push(`### Could not tell (${unsure.length}): the site refused a robot, was slow, or had a fault. Open these by hand before changing anything.`);
    for (const g of unsure) lines.push(`- ${g.url} (${g.why}), linked from: ${[...outside.get(g.url)].slice(0, 3).map((p) => '`' + p + '`').join(', ')}`);
  }
}
const text = lines.join('\n') + '\n';
console.log(text);
if (process.env.GITHUB_STEP_SUMMARY) fs.appendFileSync(process.env.GITHUB_STEP_SUMMARY, text);
process.exit(insideBad.length || gone.length ? 1 : 0);
