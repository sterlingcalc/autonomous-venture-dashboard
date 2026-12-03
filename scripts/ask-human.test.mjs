import test from "node:test";
import assert from "node:assert/strict";
import { parseArgs, linkLines, readReply, findReply, questionBody, run, LABEL, MARK_QUESTION } from "./ask-human.mjs";

// A pretend GitHub that keeps issues and comments in memory.
function fakeGitHub(replies = []) {
  const s = { issues: [], comments: [], calls: [], nextId: 100, polls: 0, removed: false };
  s.api = async (method, path, body) => {
    s.calls.push(method + " " + path);
    if (method === "POST" && path === "/labels") { const e = new Error("exists"); e.status = 422; throw e; }
    if (method === "GET" && path.startsWith("/issues?")) return s.issues.filter((i) => i.state === "open");
    if (method === "POST" && path === "/issues") {
      const i = { number: s.issues.length + 1, title: body.title, body: body.body, state: "open", html_url: "https://github.com/x/y/issues/" + (s.issues.length + 1) };
      s.issues.push(i); return i;
    }
    if (method === "POST" && /\/comments$/.test(path)) {
      const c = { id: s.nextId++, body: body.body, user: { login: "github-actions[bot]" }, html_url: "https://github.com/x/y/issues/1#c" };
      s.comments.push(c); return c;
    }
    if (method === "GET" && /\/comments\?/.test(path)) {
      s.polls++;
      const due = replies.filter((r) => r.atPoll <= s.polls && !r.done);
      for (const r of due) { r.done = true; s.comments.push({ id: s.nextId++, body: r.body, user: { login: r.login }, html_url: "https://github.com/x/y/issues/1#reply" }); }
      return s.comments;
    }
    if (method === "DELETE") { s.removed = true; return null; }
    if (method === "POST" && /\/labels$/.test(path)) return [];
    throw new Error("not faked: " + method + " " + path);
  };
  return s;
}
const env = { GH_TOKEN: "x", GITHUB_REPOSITORY: "sterlingcalc/autonomous-venture-dashboard" };
const clock = () => { let t = 0; return { now: () => t, sleep: async (ms) => { t += ms; } }; };

test("arguments and links", () => {
  const a = parseArgs(["ask", "--title", "T", "--link", "Pull request=https://github.com/a/b/pull/1", "--free-text"]);
  assert.equal(a.mode, "ask"); assert.equal(a["free-text"], true);
  assert.equal(linkLines(a.link), "- [Pull request](https://github.com/a/b/pull/1)");
  assert.throws(() => linkLines(["Bad=javascript:alert(1)"]));
});

test("the first word of a reply decides", () => {
  assert.equal(readReply("approve, go ahead", ["Approve", "Reject"]).choice, "Approve");
  assert.equal(readReply("Reject.", ["Approve", "Reject"]).choice, "Reject");
  assert.equal(readReply("hold until Monday", ["Approve", "Reject"]).choice, null);
});

test("only the owner's own comment counts, and never Arthur's", () => {
  const o = { owner: "sterlingcalc", afterId: 5, options: ["Approve", "Reject"], freeText: false };
  const c = (id, login, body) => ({ id, user: { login }, body, html_url: "u" + id });
  assert.equal(findReply([c(6, "someone-else", "Approve")], o), null);
  assert.equal(findReply([c(4, "sterlingcalc", "Approve")], o), null, "older than the question");
  assert.equal(findReply([c(6, "sterlingcalc", MARK_QUESTION + " Approve")], o), null);
  assert.equal(findReply([c(6, "sterlingcalc", "maybe")], o), null, "free text is off");
  assert.equal(findReply([c(6, "sterlingcalc", "maybe")], { ...o, freeText: true }).text, "maybe");
  assert.equal(findReply([c(6, "SterlingCalc", "Approve")], o).choice, "Approve");
});

test("the question names the owner and the choices", () => {
  const b = questionBody({ owner: "sterlingcalc", question: "Raise the price?", options: ["Approve", "Reject"], freeText: true, links: [], timeoutMinutes: 30 });
  assert.match(b, /@sterlingcalc/); assert.match(b, /\*\*Approve\*\*/); assert.match(b, /your own words/); assert.match(b, /Arthur/);
});

test("notify opens one issue with the label", async () => {
  const gh = fakeGitHub();
  const r = await run({ mode: "notify", title: "T", body: "Done.", link: [] }, env, { api: gh.api });
  assert.equal(r.code, 0); assert.equal(r.out.issue, 1); assert.equal(gh.issues.length, 1);
});

test("a second note with the same title goes on the same issue", async () => {
  const gh = fakeGitHub();
  await run({ mode: "notify", title: "T", body: "One.", link: [] }, env, { api: gh.api });
  await run({ mode: "notify", title: "T", body: "Two.", link: [] }, env, { api: gh.api });
  assert.equal(gh.issues.length, 1); assert.equal(gh.comments.length, 1);
});

test("ask waits, gets the owner's answer and takes the label off", async () => {
  const gh = fakeGitHub([{ atPoll: 2, login: "a-stranger", body: "Approve" }, { atPoll: 3, login: "sterlingcalc", body: "Reject, too dear" }]);
  const r = await run({ mode: "ask", title: "Q", question: "Go?", link: [], "poll-seconds": "5" }, env, { api: gh.api, ...clock() });
  assert.equal(r.code, 0); assert.equal(r.out.answered, true); assert.equal(r.out.choice, "Reject"); assert.equal(gh.removed, true);
});

test("ask gives up at the time limit with exit code 2 and leaves the label on", async () => {
  const gh = fakeGitHub();
  const r = await run({ mode: "ask", title: "Q", question: "Go?", link: [], "timeout-minutes": "1", "poll-seconds": "20" }, env, { api: gh.api, ...clock() });
  assert.equal(r.code, 2); assert.equal(r.out.answered, false); assert.equal(gh.removed, false);
  assert.ok(gh.polls >= 3 && gh.polls <= 4);
});

test("no token means nothing is posted", async () => {
  await assert.rejects(run({ mode: "notify", title: "T", body: "b", link: [] }, {}, {}), /No GH_TOKEN/);
  assert.equal(LABEL, "needs-human");
});
