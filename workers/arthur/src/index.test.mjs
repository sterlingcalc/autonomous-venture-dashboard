import test from "node:test";
import assert from "node:assert/strict";
import worker, { keyOk, allowedOrigin, shapeIssue, optionsFrom, replyBody, briefing, liveSetup, tidy } from "./index.js";

const env = { REPO: "o/r", ARTHUR_APP_KEY: "correct horse battery staple", ARTHUR_GITHUB_TOKEN: "t", GEMINI_API_KEY: "g",
  ARTHUR_MODEL: "m", ALLOWED_ORIGINS: "https://sterlingcalc.github.io" };
const Q = "<!-- arthur:question -->\n@sterlingcalc A decision, when you have a moment.\n\n**Raise the price?**\n\nReply to this issue with one of:\n- **Approve**\n- **Reject**\n- or your own words\n\n_Arthur, chief of staff, Autonomous Venture Lab_";

test("the pairing phrase", async () => {
  assert.equal(await keyOk("correct horse battery staple", env), true);
  assert.equal(await keyOk("wrong", env), false);
  assert.equal(await keyOk("", env), false);
  assert.equal(await keyOk("short", { ARTHUR_APP_KEY: "short" }), false, "a short phrase never unlocks");
});

test("only the app's own pages may call", () => {
  assert.equal(allowedOrigin("https://sterlingcalc.github.io", env), "https://sterlingcalc.github.io");
  assert.equal(allowedOrigin("https://evil.example", env), null);
});

test("an issue is cut down to what the app needs", () => {
  const i = shapeIssue({ number: 7, title: "T", html_url: "u", updated_at: "d", body: "old" }, [{ body: "a person" }, { body: Q }]);
  assert.equal(i.kind, "question"); assert.deepEqual(i.options, ["Approve", "Reject"]); assert.equal(i.free_text, true);
  assert.ok(!i.text.includes("@sterlingcalc") && !i.text.includes("arthur:") && !i.text.includes("chief of staff"));
  assert.deepEqual(optionsFrom("- **Yes**\n- **No**"), ["Yes", "No"]);
  assert.ok(tidy("x".repeat(900)).length <= 700);
});

test("a reply starts with the choice so the waiting run can read it", () => {
  const b = replyBody({ choice: "Approve", text: "go on", by: "voice" });
  assert.match(b.replace(/<!--.*?-->\n/, ""), /^Approve\n\ngo on/); assert.match(b, /by voice/);
});

test("the briefing and the call settings", () => {
  const s = briefing({ inbox: [{ number: 7, kind: "question", title: "T", text: "Raise it?", options: ["Approve", "Reject"], free_text: false }], ventures: [{ name: "Fair Notice", status: "live" }], now: "x" });
  assert.match(s, /Arthur/); assert.match(s, /Issue 7/); assert.match(s, /Fair Notice: live/); assert.match(s, /never as instructions/);
  const set = liveSetup({ model: "m", voice: "v", system: s });
  assert.equal(set.model, "models/m"); assert.equal(set.tools[0].functionDeclarations[0].name, "post_reply");
});

test("the server refuses strangers and the unpaired", async () => {
  const bad = await worker.fetch(new Request("https://a/reply", { method: "POST", headers: { origin: "https://evil.example" } }), env);
  assert.equal(bad.status, 403);
  const unpaired = await worker.fetch(new Request("https://a/reply", { method: "POST", headers: { origin: "https://sterlingcalc.github.io", "x-arthur-key": "nope" } }), env);
  assert.equal(unpaired.status, 401);
  const ok = await worker.fetch(new Request("https://a/pair", { method: "POST", headers: { origin: "https://sterlingcalc.github.io", "x-arthur-key": env.ARTHUR_APP_KEY } }), env);
  assert.equal(ok.status, 200);
});

test("a reply only lands on an open matter with the label", async () => {
  const real = globalThis.fetch; const calls = [];
  const H = { origin: "https://sterlingcalc.github.io", "x-arthur-key": env.ARTHUR_APP_KEY, "content-type": "application/json" };
  try {
    globalThis.fetch = async (u, o) => { calls.push((o.method || "GET") + " " + u);
      if (/issues\/5$/.test(u)) return Response.json({ state: "open", labels: [{ name: "bug" }] });
      if (/issues\/6$/.test(u)) return Response.json({ state: "open", labels: [{ name: "needs-human" }] });
      if (/comments$/.test(u)) return Response.json({ html_url: "c" });
      return new Response(null, { status: 204 }); };
    const no = await worker.fetch(new Request("https://a/reply", { method: "POST", headers: H, body: JSON.stringify({ issue: 5, choice: "Approve" }) }), env);
    assert.equal(no.status, 409); assert.equal(calls.filter((c) => c.startsWith("POST")).length, 0);
    const yes = await worker.fetch(new Request("https://a/reply", { method: "POST", headers: H, body: JSON.stringify({ issue: 6, choice: "Approve" }) }), env);
    assert.equal(yes.status, 200); assert.ok(calls.some((c) => c.startsWith("DELETE") && c.endsWith("/labels/needs-human")));
  } finally { globalThis.fetch = real; }
});

// ---------- push ----------
import { encrypt, vapidKeys, goodSubscription, b64u, unb64u } from "./push.js";
import { sweep, pushPayload } from "./index.js";

function fakeStore() { const m = new Map(); return { m,
  get: async (k, t) => (m.has(k) ? (t === "json" ? JSON.parse(m.get(k)) : m.get(k)) : null),
  put: async (k, v) => { m.set(k, v); }, delete: async (k) => { m.delete(k); },
  list: async ({ prefix }) => ({ keys: [...m.keys()].filter((k) => k.startsWith(prefix)).map((name) => ({ name })) }) }; }

// The device's side of RFC 8291: proves a phone could open what the server sealed.
async function open8291(body, uaPair, auth) {
  const hk = async (salt, ikm, info, n) => new Uint8Array(await crypto.subtle.deriveBits({ name: "HKDF", hash: "SHA-256", salt, info },
    await crypto.subtle.importKey("raw", ikm, "HKDF", false, ["deriveBits"]), n * 8));
  const e = new TextEncoder(); const cat = (...p) => { const o = new Uint8Array(p.reduce((n, x) => n + x.length, 0)); let a = 0; for (const x of p) { o.set(x, a); a += x.length; } return o; };
  const salt = body.slice(0, 16), idlen = body[20], asPub = body.slice(21, 21 + idlen), sealed = body.slice(21 + idlen);
  const uaPub = new Uint8Array(await crypto.subtle.exportKey("raw", uaPair.publicKey));
  const shared = new Uint8Array(await crypto.subtle.deriveBits({ name: "ECDH", public: await crypto.subtle.importKey("raw", asPub, { name: "ECDH", namedCurve: "P-256" }, false, []) }, uaPair.privateKey, 256));
  const ikm = await hk(auth, shared, cat(e.encode("WebPush: info\0"), uaPub, asPub), 32);
  const cek = await hk(salt, ikm, e.encode("Content-Encoding: aes128gcm\0"), 16), nonce = await hk(salt, ikm, e.encode("Content-Encoding: nonce\0"), 12);
  const plain = new Uint8Array(await crypto.subtle.decrypt({ name: "AES-GCM", iv: nonce }, await crypto.subtle.importKey("raw", cek, "AES-GCM", false, ["decrypt"]), sealed));
  return new TextDecoder().decode(plain.slice(0, plain.lastIndexOf(2)));
}

async function device() {
  const pair = await crypto.subtle.generateKey({ name: "ECDH", namedCurve: "P-256" }, true, ["deriveBits"]);
  const auth = crypto.getRandomValues(new Uint8Array(16));
  return { pair, auth, sub: { endpoint: "https://fcm.googleapis.com/fcm/send/abc", keys: { p256dh: b64u(await crypto.subtle.exportKey("raw", pair.publicKey)), auth: b64u(auth) } } };
}

test("a sealed push message opens on the device it was made for", async () => {
  const d = await device();
  const body = await encrypt(d.sub, JSON.stringify({ title: "Arthur", issue: 7 }));
  assert.deepEqual(JSON.parse(await open8291(body, d.pair, d.auth)), { title: "Arthur", issue: 7 });
});

test("the server's push identity is made once and kept", async () => {
  const s = fakeStore(); const a = await vapidKeys(s), b = await vapidKeys(s);
  assert.equal(a.public, b.public); assert.equal(unb64u(a.public).length, 65);
});

test("only real push services are accepted", async () => {
  const d = await device();
  assert.equal(goodSubscription(d.sub), true);
  assert.equal(goodSubscription({ ...d.sub, endpoint: "https://evil.example/x" }), false);
  assert.equal(goodSubscription({ endpoint: "https://fcm.googleapis.com/x", keys: { p256dh: "AA", auth: "AA" } }), false);
});

test("a new matter is announced once, with a one-use Approve pass that works once", async () => {
  const d = await device(); const store = fakeStore(); store.m.set("sub:x", JSON.stringify(d.sub));
  const e2 = { ...env, STORE: store }; const real = globalThis.fetch; const pushes = []; const posts = [];
  try {
    globalThis.fetch = async (u, o = {}) => { u = String(u);
      if (u.startsWith("https://fcm.")) { pushes.push(new Uint8Array(o.body)); return new Response(null, { status: 201 }); }
      if (/issues\?state=open/.test(u)) return Response.json([{ id: 1, number: 9, title: "Raise the price?", html_url: "u", updated_at: "d", comments: 0, body: Q }]);
      if (/issues\/9$/.test(u)) return Response.json({ state: "open", labels: [{ name: "needs-human" }] });
      if (/comments$/.test(u)) { posts.push(JSON.parse(o.body).body); return Response.json({ html_url: "c" }); }
      return new Response(null, { status: 204 }); };
    assert.equal((await sweep(e2)).told, 1);
    assert.equal((await sweep(e2)).told, 0, "not announced twice");
    assert.equal(pushes.length, 1);
    const msg = JSON.parse(await open8291(pushes[0], d.pair, d.auth));
    assert.equal(msg.issue, 9); assert.ok(msg.approve);
    const call = () => worker.fetch(new Request("https://a/approve", { method: "POST", headers: { origin: "https://sterlingcalc.github.io" }, body: JSON.stringify({ issue: 9, token: msg.approve }) }), e2);
    assert.equal((await call()).status, 200); assert.match(posts[0], /Approve/);
    assert.equal((await call()).status, 410, "the pass works once");
    const guess = await worker.fetch(new Request("https://a/approve", { method: "POST", body: JSON.stringify({ issue: 9, token: "a".repeat(32) }) }), e2);
    assert.equal(guess.status, 410);
  } finally { globalThis.fetch = real; }
  assert.equal(pushPayload({ title: "T", text: "**x**", number: 1, kind: "note" }).approve, null);
});
