#!/usr/bin/env node
// Arthur's way of reaching the owner from an automatic run, through a GitHub issue.
//
//   node scripts/ask-human.mjs notify --title "Fair Notice: new page ready" --body "What happened." \
//        --link "Pull request=https://github.com/..." --link "Preview=https://..."
//   node scripts/ask-human.mjs ask --title "Fair Notice: change the price?" --question "Move the pack from £9 to £12?" \
//        --options "Approve,Reject" --timeout-minutes 30
//
// notify: posts a short summary on an issue labelled needs-human, naming the owner so GitHub Mobile alerts him.
// ask:    posts a question with choices, then checks the issue for the owner's reply in the foreground
//         (never a background process), and prints the answer as JSON. With no reply in time it exits with 2:
//         the run then takes the safe path and does NOT do the thing it asked about.
//
// Only a comment from the owner's own GitHub account counts as a reply.
// It needs GH_TOKEN or GITHUB_TOKEN with "issues: write". It never prints the token.

import { pathToFileURL } from "node:url";

export const LABEL = "needs-human";
export const MARK_QUESTION = "<!-- arthur:question -->";
export const MARK_NOTE = "<!-- arthur:note -->";
const SIGN = "\n\n_Arthur, chief of staff, Autonomous Venture Lab_";

export function parseArgs(argv) {
  const out = { mode: argv[0], link: [] };
  for (let i = 1; i < argv.length; i++) {
    const a = argv[i];
    if (!a.startsWith("--")) throw new Error("Did not understand: " + a);
    const key = a.slice(2);
    if (key === "free-text" || key === "no-mention") { out[key] = true; continue; }
    const val = argv[++i];
    if (val === undefined) throw new Error("--" + key + " needs a value");
    if (key === "link") out.link.push(val); else out[key] = val;
  }
  return out;
}

export function linkLines(links) {
  return (links || []).map((l) => {
    const at = l.indexOf("=");
    const label = at > 0 ? l.slice(0, at).trim() : "Link";
    const url = (at > 0 ? l.slice(at + 1) : l).trim();
    if (!/^https:\/\/[^\s)]+$/.test(url)) throw new Error("A link must be a full https address: " + url);
    return "- [" + label.replace(/[\[\]]/g, "") + "](" + url + ")";
  }).join("\n");
}

export function noteBody({ owner, body, links, mention = true }) {
  const l = linkLines(links);
  return MARK_NOTE + "\n" + (mention ? "@" + owner + " " : "") + "For your information.\n\n" + String(body || "").trim() +
    (l ? "\n\n" + l : "") + SIGN;
}

export function questionBody({ owner, question, options, freeText, links, timeoutMinutes, mention = true }) {
  const l = linkLines(links);
  const opts = options.map((o) => "- **" + o + "**").join("\n");
  return MARK_QUESTION + "\n" + (mention ? "@" + owner + " " : "") + "A decision, when you have a moment.\n\n" +
    "**" + String(question).trim() + "**\n\n" +
    "Reply to this issue with one of:\n" + opts +
    (freeText ? "\n- or your own words" : "") +
    (l ? "\n\n" + l : "") +
    "\n\nI shall wait " + timeoutMinutes + " minutes. Without an answer I take the cautious course and leave this open." + SIGN;
}

// Turns the owner's comment into an answer. The first word decides when it matches a choice.
export function readReply(text, options) {
  const clean = String(text || "").replace(/<!--[\s\S]*?-->/g, "").trim();
  const first = clean.split(/[\s.,!:;]+/)[0].toLowerCase();
  const hit = options.find((o) => o.toLowerCase() === first) ||
    options.find((o) => clean.toLowerCase() === o.toLowerCase());
  return { choice: hit || null, text: clean };
}

// The first comment after the question that the owner wrote himself and that is not one of Arthur's own.
export function findReply(comments, { owner, afterId, options, freeText }) {
  for (const c of comments) {
    if (c.id <= afterId) continue;
    if (!c.user || c.user.login.toLowerCase() !== owner.toLowerCase()) continue;
    const b = c.body || "";
    if (b.includes(MARK_QUESTION) || b.includes(MARK_NOTE)) continue;
    const r = readReply(b, options);
    if (!r.text) continue;
    if (!r.choice && !freeText) continue;
    return { ...r, comment_url: c.html_url };
  }
  return null;
}

export function makeApi({ repo, token, fetchImpl = fetch }) {
  return async function api(method, path, body) {
    const res = await fetchImpl("https://api.github.com/repos/" + repo + path, {
      method,
      headers: {
        authorization: "Bearer " + token,
        accept: "application/vnd.github+json",
        "x-github-api-version": "2022-11-28",
        "user-agent": "venture-lab-ask-human",
        ...(body ? { "content-type": "application/json" } : {}),
      },
      body: body ? JSON.stringify(body) : undefined,
    });
    if (res.status === 204) return null;
    const data = await res.json().catch(() => null);
    if (!res.ok) {
      const e = new Error("GitHub said " + res.status + " for " + method + " " + path + (data && data.message ? ": " + data.message : ""));
      e.status = res.status;
      throw e;
    }
    return data;
  };
}

async function ensureLabel(api) {
  try {
    await api("POST", "/labels", { name: LABEL, color: "FBCA04", description: "Arthur is waiting for the owner" });
  } catch (e) { if (e.status !== 422) throw e; }
}

// Finds the open issue with this title, or the one named with --issue, or opens a new one. Returns the issue and the comment id to wait after.
export async function post(api, { issue, title, body }) {
  await ensureLabel(api);
  let n = issue ? Number(issue) : null;
  if (!n) {
    const open = await api("GET", "/issues?state=open&labels=" + encodeURIComponent(LABEL) + "&per_page=100");
    const same = (open || []).find((i) => !i.pull_request && i.title === title);
    if (same) n = same.number;
  }
  if (!n) {
    const made = await api("POST", "/issues", { title, body, labels: [LABEL] });
    return { number: made.number, url: made.html_url, afterId: 0 };
  }
  const c = await api("POST", "/issues/" + n + "/comments", { body });
  try { await api("POST", "/issues/" + n + "/labels", { labels: [LABEL] }); } catch (e) { /* the comment is what matters */ }
  return { number: n, url: c.html_url, afterId: c.id };
}

export async function waitForReply(api, { number, owner, afterId, options, freeText, timeoutMs, pollMs, sleep, now = Date.now }) {
  const end = now() + timeoutMs;
  for (;;) {
    const comments = [];
    for (let page = 1; page <= 10; page++) {
      const batch = await api("GET", "/issues/" + number + "/comments?per_page=100&page=" + page);
      comments.push(...(batch || []));
      if (!batch || batch.length < 100) break;
    }
    const r = findReply(comments, { owner, afterId, options, freeText });
    if (r) return r;
    if (now() + pollMs > end) return null;
    await sleep(pollMs);
  }
}

// Best effort: asks Arthur's server to send the push alert now. Without this the server's own timer
// finds the new matter within about two minutes. Needs ARTHUR_APP_KEY; never fails the run.
export async function announce(env, fetchImpl = fetch) {
  try {
    if (!env.ARTHUR_APP_KEY) return false;
    const { readFile } = await import("node:fs/promises");
    const cfg = JSON.parse(await readFile(new URL("../arthur.config.json", import.meta.url), "utf8"));
    if (!/^https:\/\//.test(cfg.worker || "")) return false;
    const res = await fetchImpl(cfg.worker.replace(/\/+$/, "") + "/announce", { method: "POST", headers: { "x-arthur-key": env.ARTHUR_APP_KEY }, signal: AbortSignal.timeout(15000) });
    return res.ok;
  } catch (e) { return false; }
}

export async function run(args, env, deps = {}) {
  const repo = args.repo || env.GITHUB_REPOSITORY || "sterlingcalc/autonomous-venture-dashboard";
  const owner = args.owner || env.ASK_HUMAN_OWNER || repo.split("/")[0];
  const token = env.GH_TOKEN || env.GITHUB_TOKEN;
  if (!token) throw new Error("No GH_TOKEN or GITHUB_TOKEN is set, so nothing was posted.");
  if (!args.title) throw new Error("--title is needed");
  const api = deps.api || makeApi({ repo, token, fetchImpl: deps.fetchImpl });
  const sleep = deps.sleep || ((ms) => new Promise((r) => setTimeout(r, ms)));
  const mention = !args["no-mention"];

  if (args.mode === "notify") {
    if (!args.body) throw new Error("--body is needed");
    const p = await post(api, { issue: args.issue, title: args.title, body: noteBody({ owner, body: args.body, links: args.link, mention }) });
    if (!deps.api) await announce(env, deps.fetchImpl);
    return { code: 0, out: { mode: "notify", issue: p.number, url: p.url } };
  }
  if (args.mode === "ask") {
    if (!args.question) throw new Error("--question is needed");
    const options = String(args.options || "Approve,Reject").split(",").map((s) => s.trim()).filter(Boolean);
    const timeoutMinutes = Math.min(Math.max(Number(args["timeout-minutes"] || env.ASK_HUMAN_TIMEOUT_MINUTES || 30), 1), 300);
    const pollMs = Math.max(Number(args["poll-seconds"] || 30), 5) * 1000;
    const freeText = !!args["free-text"];
    const p = await post(api, { issue: args.issue, title: args.title,
      body: questionBody({ owner, question: args.question, options, freeText, links: args.link, timeoutMinutes, mention }) });
    if (!deps.api) await announce(env, deps.fetchImpl);
    const r = await waitForReply(api, { number: p.number, owner, afterId: p.afterId, options, freeText,
      timeoutMs: timeoutMinutes * 60000, pollMs, sleep, now: deps.now });
    if (!r) return { code: 2, out: { mode: "ask", answered: false, issue: p.number, url: p.url, note: "No reply in " + timeoutMinutes + " minutes. Take the safe path: do not do the thing asked about." } };
    try { await api("DELETE", "/issues/" + p.number + "/labels/" + encodeURIComponent(LABEL)); } catch (e) { /* already off */ }
    return { code: 0, out: { mode: "ask", answered: true, choice: r.choice, text: r.text, issue: p.number, url: r.comment_url } };
  }
  throw new Error("Use: ask-human.mjs notify|ask --title ... (see the top of the file)");
}

if (import.meta.url === pathToFileURL(process.argv[1] || "").href) {
  try {
    const { code, out } = await run(parseArgs(process.argv.slice(2)), process.env);
    console.log(JSON.stringify(out));
    process.exit(code);
  } catch (e) {
    console.error("ask-human: " + e.message);
    process.exit(1);
  }
}
