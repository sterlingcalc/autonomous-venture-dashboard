// Shared rules for profiles, PINs, change requests and phone alert settings.
// The same file runs on the phone (index.html) and in the GitHub workflow (tools/notify.mjs),
// so both always agree on what a valid change looks like.
//
// How saving works with no sign-in:
//  - The app has no password or key for GitHub, so it cannot write to the repository itself.
//  - Instead it posts each change as a small signed note to a free public "mailbox" (a topic on ntfy.sh).
//  - Every phone reads the mailbox, so a change shows up on other phones within about a minute.
//  - The workflow reads the mailbox too and saves the changes into users.json, alerts.json,
//    requests.json and tasks.json, where they are kept for good. GitHub is asked to run it every 10 minutes but
//    often leaves over an hour between runs, so it also runs after each sales check and each time
//    the dashboard figures change.
//  - The phone that made a change to the profiles keeps its own copy until users.json shows it
//    (see "pending" in profiles.js), so a new PIN works on that phone at once and is never lost.
//
// Honest limits (please read before trusting this with anything that matters):
//  - Everything here is public. A short PIN has few possibilities (10,000 for 4 digits), so anyone who reads
//    users.json can work a PIN out in a blink. The PIN is a convenience lock that keeps the right
//    screen in front of the right person. It is not real security.
//  - Each note is signed with a key made from the sender's PIN. That stops junk and accidents,
//    but not someone who has gone to the trouble of working the PIN out.
(function (root) {
  "use strict";

  // ---------- SHA-256, in plain JavaScript so the phone and the workflow get the same answer ----------

  var K = [
    0x428a2f98, 0x71374491, 0xb5c0fbcf, 0xe9b5dba5, 0x3956c25b, 0x59f111f1, 0x923f82a4, 0xab1c5ed5,
    0xd807aa98, 0x12835b01, 0x243185be, 0x550c7dc3, 0x72be5d74, 0x80deb1fe, 0x9bdc06a7, 0xc19bf174,
    0xe49b69c1, 0xefbe4786, 0x0fc19dc6, 0x240ca1cc, 0x2de92c6f, 0x4a7484aa, 0x5cb0a9dc, 0x76f988da,
    0x983e5152, 0xa831c66d, 0xb00327c8, 0xbf597fc7, 0xc6e00bf3, 0xd5a79147, 0x06ca6351, 0x14292967,
    0x27b70a85, 0x2e1b2138, 0x4d2c6dfc, 0x53380d13, 0x650a7354, 0x766a0abb, 0x81c2c92e, 0x92722c85,
    0xa2bfe8a1, 0xa81a664b, 0xc24b8b70, 0xc76c51a3, 0xd192e819, 0xd6990624, 0xf40e3585, 0x106aa070,
    0x19a4c116, 0x1e376c08, 0x2748774c, 0x34b0bcb5, 0x391c0cb3, 0x4ed8aa4a, 0x5b9cca4f, 0x682e6ff3,
    0x748f82ee, 0x78a5636f, 0x84c87814, 0x8cc70208, 0x90befffa, 0xa4506ceb, 0xbef9a3f7, 0xc67178f2
  ];

  function sha256(text) {
    var bytes = new TextEncoder().encode(String(text));
    var len = bytes.length;
    var total = ((len + 9 + 63) >> 6) << 6;
    var buf = new Uint8Array(total);
    buf.set(bytes);
    buf[len] = 0x80;
    var view = new DataView(buf.buffer);
    view.setUint32(total - 8, Math.floor((len * 8) / 4294967296));
    view.setUint32(total - 4, (len * 8) >>> 0);
    var h = [0x6a09e667, 0xbb67ae85, 0x3c6ef372, 0xa54ff53a, 0x510e527f, 0x9b05688c, 0x1f83d9ab, 0x5be0cd19];
    var w = new Int32Array(64);
    var i, x, y;
    for (var off = 0; off < total; off += 64) {
      for (i = 0; i < 16; i++) w[i] = view.getInt32(off + i * 4);
      for (i = 16; i < 64; i++) {
        x = w[i - 15]; y = w[i - 2];
        w[i] = (w[i - 16] + (((x >>> 7) | (x << 25)) ^ ((x >>> 18) | (x << 14)) ^ (x >>> 3)) +
          w[i - 7] + (((y >>> 17) | (y << 15)) ^ ((y >>> 19) | (y << 13)) ^ (y >>> 10))) | 0;
      }
      var a = h[0], b = h[1], c = h[2], d = h[3], e = h[4], f = h[5], g = h[6], hh = h[7];
      for (i = 0; i < 64; i++) {
        var t1 = (hh + (((e >>> 6) | (e << 26)) ^ ((e >>> 11) | (e << 21)) ^ ((e >>> 25) | (e << 7))) +
          ((e & f) ^ (~e & g)) + K[i] + w[i]) | 0;
        var t2 = ((((a >>> 2) | (a << 30)) ^ ((a >>> 13) | (a << 19)) ^ ((a >>> 22) | (a << 10))) +
          ((a & b) ^ (a & c) ^ (b & c))) | 0;
        hh = g; g = f; f = e; e = (d + t1) | 0; d = c; c = b; b = a; a = (t1 + t2) | 0;
      }
      h[0] = (h[0] + a) | 0; h[1] = (h[1] + b) | 0; h[2] = (h[2] + c) | 0; h[3] = (h[3] + d) | 0;
      h[4] = (h[4] + e) | 0; h[5] = (h[5] + f) | 0; h[6] = (h[6] + g) | 0; h[7] = (h[7] + hh) | 0;
    }
    return h.map(function (n) { return ("0000000" + (n >>> 0).toString(16)).slice(-8); }).join("");
  }

  function randomHex(bytes) {
    var a = new Uint8Array(bytes);
    (root.crypto || globalThis.crypto).getRandomValues(a);
    return Array.prototype.map.call(a, function (n) { return ("0" + n.toString(16)).slice(-2); }).join("");
  }

  // ---------- PINs ----------

  // 4 to 16 digits (the owner asked for a longer code on 4 Dec 2026). A 16-digit code cannot be guessed from the public file.
  var PIN_RE = /^[0-9]{4,16}$/;
  // What is saved in users.json for a PIN: SHA-256 of the user's own random "salt" and the PIN.
  function pinHash(salt, pin) { return sha256(salt + ":" + pin); }
  function newUserId() { return "u_" + randomHex(4); }
  // The key a user's changes are signed with. It can only be made by someone who knows the PIN.
  function signKey(salt, pin) { return sha256("key:" + salt + ":" + pin); }
  function checkPin(user, pin) {
    return !!user && PIN_RE.test(String(pin)) && pinHash(user.salt, pin) === user.pin_hash;
  }
  // A fresh salt and hash for a new PIN.
  function newPin(pin) {
    var salt = randomHex(16);
    return { salt: salt, pin_hash: pinHash(salt, pin) };
  }

  // To check a signature, the checker needs the signer's key. The only thing saved is the PIN's
  // hash, so the checker tries all 10,000 PINs until one fits. This takes a few thousandths of a
  // second, which is exactly why a 4-digit PIN in a public file is not real security.
  var keyCache = {};
  function keyFor(user) {
    if (!user || !user.salt || !user.pin_hash) return null;
    var tag = user.salt + ":" + user.pin_hash;
    if (Object.prototype.hasOwnProperty.call(keyCache, tag)) return keyCache[tag];
    var found = null;
    for (var n = 0; n < 10000; n++) {
      var pin = ("000" + n).slice(-4);
      if (pinHash(user.salt, pin) === user.pin_hash) { found = signKey(user.salt, pin); break; }
    }
    keyCache[tag] = found;
    return found;
  }

  // ---------- the pieces of saved state ----------

  // There is always one admin. The admin adds and removes standard users in "Admin & Users".
  var ADMIN = { id: "admin", role: "admin", name: "Tom" };
  var MAX_USERS = 8;                                    // standard users, on top of the admin
  var USER_ID_RE = /^(u_[0-9a-f]{6,16}|user[12])$/;     // "user1" and "user2" are ids from the first version
  var SALT_RE = /^[0-9a-f]{8,64}$/, HASH_RE = /^[0-9a-f]{64}$/;
  var ALERT_TYPES = [
    { id: "venture_launched", label: "New venture launched", urgent: false },
    { id: "venture_updated", label: "A new page or tool is published", urgent: false },
    { id: "sales_up", label: "Sales or revenue increase", urgent: false },
    { id: "needs_you", label: "New item in \"What I need to do\"", urgent: true },
    { id: "venture_problem", label: "A venture hits an error or goes offline", urgent: true },
    { id: "change_request", label: "A standard user sends a change request", urgent: false }
  ];
  var MAX_NAME = 24, MAX_TEXT = 600, MAX_NOTE = 200, MAX_WAITING = 30, MAX_KEPT = 60;
  var MAX_TITLE = 200, MAX_DONE_WAITING = 20, MAX_DONE_KEPT = 40;
  var TASK_ID_RE = /^[a-z0-9][a-z0-9._-]{0,63}$/;
  var TOO_OLD_MS = 13 * 60 * 60 * 1000;   // the mailbox keeps notes for 12 hours
  var TOO_NEW_MS = 10 * 60 * 1000;        // allow for a phone clock that runs a little fast

  function clone(x) { return JSON.parse(JSON.stringify(x)); }
  function ms(iso) { var t = Date.parse(iso); return isNaN(t) ? 0 : t; }
  function tidy(s, max) {
    // One line of plain text: no control characters, no runs of spaces, cut to length.
    return String(s == null ? "" : s).replace(/[\u0000-\u001f\u007f]+/g, " ").replace(/\s+/g, " ").trim().slice(0, max);
  }
  function tidyBlock(s, max) {
    // Longer text: line breaks are kept, other control characters are not.
    return String(s == null ? "" : s).replace(/\r\n?/g, "\n").replace(/[\u0000-\u0009\u000b-\u001f\u007f]+/g, " ")
      .replace(/\n{3,}/g, "\n\n").trim().slice(0, max);
  }

  // The files are public, so anything that looks like an email address or a long number (a card,
  // phone, order or account number) is taken out of a note typed in the app. A price is left alone.
  function noPrivate(s) {
    return String(s == null ? "" : s).replace(/[^\s@]+@[^\s@]+\.[^\s@]+/g, "[removed]").replace(/\d(?:[ -]?\d){8,}/g, "[removed]");
  }

  // The name a "needs you" item is known by when the admin marks it as done: its own id, or one
  // made from its title for an older item that has no id.
  function taskKey(item) {
    item = item || {};
    if (typeof item.id === "string" && TASK_ID_RE.test(item.id)) return item.id;
    return "t-" + sha256(tidy(item.title, MAX_TITLE)).slice(0, 16);
  }
  // Has the admin marked this "needs you" item as done? The title has to match as well as the id,
  // so an item the lab asks again in different words is not hidden by an old mark.
  function taskDone(tasksDoc, item) {
    var key = taskKey(item), title = tidy(item && item.title, MAX_TITLE);
    var list = (tasksDoc && Array.isArray(tasksDoc.done)) ? tasksDoc.done : [];
    for (var i = 0; i < list.length; i++) if (list[i] && list[i].id === key && list[i].title === title) return list[i];
    return null;
  }

  // The phone alert topic, as typed or pasted. "https://ntfy.sh/my-topic" becomes "my-topic".
  // Returns "" for an empty box and null when it cannot be a topic name.
  function cleanTopic(raw) {
    var t = String(raw == null ? "" : raw).trim().replace(/^https?:\/\//i, "").replace(/^ntfy\.sh\//i, "").replace(/\/+$/, "");
    if (!t) return "";
    if (!/^[A-Za-z0-9_-]{1,64}$/.test(t)) return null;
    // A long name that is the same text twice over was pasted twice by mistake (this happened on
    // 30 Nov 2026: alerts went to the doubled name while the phone followed the single one).
    var half = t.length / 2;
    if (half >= 12 && half % 1 === 0 && t.slice(0, half) === t.slice(half)) t = t.slice(0, half);
    return t;
  }

  // Makes whatever is in users.json safe to use: the admin first, then the users the admin added.
  function normaliseUsers(doc) {
    doc = doc && typeof doc === "object" ? doc : {};
    var list = Array.isArray(doc.users) ? doc.users : [];
    var a = list.filter(function (x) { return x && x.id === ADMIN.id; })[0] || {};
    var users = [{
      id: ADMIN.id, name: tidy(a.name, MAX_NAME) || ADMIN.name, role: "admin",
      salt: SALT_RE.test(a.salt || "") ? a.salt : "", pin_hash: HASH_RE.test(a.pin_hash || "") ? a.pin_hash : ""
    }];
    var seen = {};
    list.forEach(function (u) {
      if (!u || !USER_ID_RE.test(u.id || "") || seen[u.id] || u.enabled === false || users.length > MAX_USERS) return;
      var name = tidy(u.name, MAX_NAME);
      if (!name || !SALT_RE.test(u.salt || "") || !HASH_RE.test(u.pin_hash || "")) return;
      seen[u.id] = true;
      users.push({ id: u.id, name: name, role: "standard", salt: u.salt, pin_hash: u.pin_hash });
    });
    return {
      updated: typeof doc.updated === "string" ? doc.updated : "",
      mailbox: /^[A-Za-z0-9_-]{8,64}$/.test(doc.mailbox || "") ? doc.mailbox : "",
      users: users
    };
  }

  function normaliseAlerts(doc) {
    doc = doc && typeof doc === "object" ? doc : {};
    var types = {};
    ALERT_TYPES.forEach(function (t) { types[t.id] = !(doc.types && doc.types[t.id] === false); });
    return {
      updated: typeof doc.updated === "string" ? doc.updated : "",
      topic: cleanTopic(doc.topic) || "",
      types: types
    };
  }

  function normaliseRequests(doc) {
    doc = doc && typeof doc === "object" ? doc : {};
    var list = (Array.isArray(doc.requests) ? doc.requests : []).filter(function (r) {
      return r && typeof r.id === "string" && typeof r.text === "string";
    }).map(function (r) {
      return {
        id: r.id, at: String(r.at || ""), user: String(r.user || ""), name: tidy(r.name, MAX_NAME),
        venture: tidy(r.venture, 40), text: tidyBlock(r.text, MAX_TEXT),
        status: /^(waiting|approved|rejected|done)$/.test(r.status) ? r.status : "waiting",
        decided_at: String(r.decided_at || ""), note: tidy(r.note, MAX_NOTE)
      };
    });
    return { updated: typeof doc.updated === "string" ? doc.updated : "", requests: list };
  }

  // tasks.json: the "needs you" items the admin has marked as done in the app. "recorded" is filled
  // in by the workflow once it has passed the mark on to the lab (see recordDone in tools/notify.mjs).
  function normaliseTasks(doc) {
    doc = doc && typeof doc === "object" ? doc : {};
    var list = (Array.isArray(doc.done) ? doc.done : []).filter(function (t) {
      return t && TASK_ID_RE.test(t.id || "") && typeof t.title === "string" && ms(t.at);
    }).map(function (t) {
      return {
        id: t.id, title: tidy(t.title, MAX_TITLE), at: String(t.at), note: tidy(t.note, MAX_NOTE),
        recorded: typeof t.recorded === "string" ? t.recorded : "", matched: t.matched === true
      };
    });
    return { updated: typeof doc.updated === "string" ? doc.updated : "", done: list };
  }

  function normalise(state) {
    state = state || {};
    return {
      users: normaliseUsers(state.users),
      alerts: normaliseAlerts(state.alerts),
      requests: normaliseRequests(state.requests),
      tasks: normaliseTasks(state.tasks)
    };
  }

  // ---------- signed notes ----------

  // Builds one note for the mailbox. "key" is the sender's signing key (see signKey).
  function makeCommand(by, key, action, data, at) {
    var body = JSON.stringify({ v: 1, id: "c_" + randomHex(8), at: at || new Date().toISOString(), by: by, do: action, data: data || {} });
    return JSON.stringify({ b: body, s: sha256(key + "\n" + body) });
  }

  // Signs a list of profiles again, with the admin's key as it stands in "usersDoc". The phone that
  // made a change uses this when the mailbox no longer holds its first note and the change has
  // still not been saved into users.json, so the change is not lost.
  function usersNote(usersDoc, list, at) {
    var key = keyFor(normaliseUsers(usersDoc).users[0]);
    return key ? makeCommand(ADMIN.id, key, "set_users", { users: list }, at) : null;
  }

  function parseCommand(text) {
    try {
      var outer = JSON.parse(text);
      if (!outer || typeof outer.b !== "string" || typeof outer.s !== "string") return null;
      var c = JSON.parse(outer.b);
      if (!c || c.v !== 1 || typeof c.id !== "string" || typeof c.by !== "string" || typeof c.do !== "string") return null;
      if (!c.data || typeof c.data !== "object" || !ms(c.at)) return null;
      return { id: c.id, at: c.at, by: c.by, do: c.do, data: c.data, body: outer.b, sig: outer.s };
    } catch (e) { return null; }
  }

  // ---------- what each kind of note is allowed to do ----------

  var handlers = {
    // Admin saves the whole list of profiles: the admin's own name and PIN, plus every standard
    // user that should exist. A user left out of the list is removed.
    set_users: function (state, c, signer) {
      if (signer.role !== "admin" || ms(c.at) <= ms(state.users.updated)) return null;
      var list = Array.isArray(c.data.users) ? c.data.users : [];
      if (!list.length || list.length > 12 || !list[0] || list[0].id !== ADMIN.id) return null;
      var next = [], seen = {};
      for (var i = 0; i < list.length; i++) {
        var u = list[i] || {};
        if (i > 0 && u.enabled === false) continue; // a hidden slot from the first version: drop it
        var name = tidy(u.name, MAX_NAME);
        if (!name || !SALT_RE.test(u.salt || "") || !HASH_RE.test(u.pin_hash || "")) return null;
        if (i > 0 && (!USER_ID_RE.test(u.id || "") || seen[u.id])) return null;
        seen[u.id] = true;
        next.push({ id: u.id, name: name, role: i === 0 ? "admin" : "standard", salt: u.salt, pin_hash: u.pin_hash });
      }
      if (next.length > MAX_USERS + 1) return null;
      state.users.users = next;
      state.users.updated = c.at;
      return { kind: "users" };
    },

    // Admin saves the phone alert topic and the on/off switches.
    set_alerts: function (state, c, signer) {
      if (signer.role !== "admin" || ms(c.at) <= ms(state.alerts.updated)) return null;
      var topic = cleanTopic(c.data.topic);
      if (topic === null) return null;
      var types = {};
      ALERT_TYPES.forEach(function (t) { types[t.id] = !(c.data.types && c.data.types[t.id] === false); });
      state.alerts.topic = topic;
      state.alerts.types = types;
      state.alerts.updated = c.at;
      return { kind: "alerts" };
    },

    // Anyone with a profile sends a change request to the admin's queue.
    request: function (state, c, signer) {
      var rid = c.data.rid, text = tidyBlock(c.data.text, MAX_TEXT);
      if (!/^r_[0-9a-f]{8,24}$/.test(rid || "") || !text) return null;
      var list = state.requests.requests;
      if (list.some(function (r) { return r.id === rid; })) return null;
      if (list.filter(function (r) { return r.status === "waiting"; }).length >= MAX_WAITING) return null;
      var req = { id: rid, at: c.at, user: signer.id, name: signer.name, venture: tidy(c.data.venture, 40), text: text, status: "waiting", decided_at: "", note: "" };
      list.push(req);
      // Keep the file small: drop the oldest requests that have already been dealt with.
      while (list.length > MAX_KEPT) {
        var drop = -1;
        for (var i = 0; i < list.length; i++) if (list[i].status !== "waiting") { drop = i; break; }
        if (drop === -1) break;
        list.splice(drop, 1);
      }
      if (ms(c.at) > ms(state.requests.updated)) state.requests.updated = c.at;
      return { kind: "request", request: req, alerted: c.data.alerted === true };
    },

    // Admin approves or rejects a request (or puts it back to waiting).
    decide: function (state, c, signer) {
      if (signer.role !== "admin" || !/^(approved|rejected|waiting)$/.test(c.data.status || "")) return null;
      var req = state.requests.requests.filter(function (r) { return r.id === c.data.rid; })[0];
      if (!req || req.status === "done") return null;
      if (ms(c.at) <= Math.max(ms(req.decided_at), ms(req.at))) return null;
      req.status = c.data.status;
      req.decided_at = c.at;
      req.note = tidy(c.data.note, MAX_NOTE);
      if (ms(c.at) > ms(state.requests.updated)) state.requests.updated = c.at;
      return { kind: "decision", request: req };
    },

    // Admin marks a "needs you" item as done, with an optional short note (such as the price paid).
    // It only ever says "this item is finished": it cannot add an item or change one.
    task_done: function (state, c, signer) {
      if (signer.role !== "admin" || !TASK_ID_RE.test(c.data.tid || "")) return null;
      var title = tidy(c.data.title, MAX_TITLE);
      if (!title) return null;
      var list = state.tasks.done;
      if (taskDone(state.tasks, { id: c.data.tid, title: title })) return null;
      if (list.filter(function (t) { return !t.recorded; }).length >= MAX_DONE_WAITING) return null;
      var entry = { id: c.data.tid, title: title, at: c.at, note: tidy(noPrivate(c.data.note), MAX_NOTE), recorded: "", matched: false };
      list.push(entry);
      // Keep the file small: drop the oldest marks that have already been passed on.
      while (list.length > MAX_DONE_KEPT) {
        var drop = -1;
        for (var i = 0; i < list.length; i++) if (list[i].recorded) { drop = i; break; }
        if (drop === -1) break;
        list.splice(drop, 1);
      }
      if (ms(c.at) > ms(state.tasks.updated)) state.tasks.updated = c.at;
      return { kind: "task_done", task: entry };
    }
  };

  // Applies every valid note to the saved state, oldest first, and returns the new state.
  // Notes that are unsigned, wrongly signed, too old, already applied or not allowed are skipped.
  function applyCommands(state, messages, now) {
    state = normalise(clone(state || {}));
    now = now || Date.now();
    var applied = [], seen = {};
    var cmds = (messages || []).map(parseCommand).filter(Boolean);
    cmds.sort(function (a, b) { return ms(a.at) - ms(b.at); });
    cmds.forEach(function (c) {
      if (seen[c.id]) return;
      var t = ms(c.at);
      if (t > now + TOO_NEW_MS || t < now - TOO_OLD_MS) return;
      var signer = state.users.users.filter(function (u) { return u.id === c.by; })[0];
      var handler = Object.prototype.hasOwnProperty.call(handlers, c.do) ? handlers[c.do] : null;
      if (!signer || !handler) return;
      var key = keyFor(signer);
      if (!key || sha256(key + "\n" + c.body) !== c.sig) return;
      var result = handler(state, c, { id: signer.id, name: signer.name, role: signer.role });
      if (!result) return;
      seen[c.id] = true;
      result.id = c.id; result.at = c.at; result.by = c.by;
      applied.push(result);
    });
    return { state: state, applied: applied };
  }

  var api = {
    ADMIN: ADMIN, MAX_USERS: MAX_USERS, ALERT_TYPES: ALERT_TYPES, PIN_RE: PIN_RE, MAX_NAME: MAX_NAME, MAX_TEXT: MAX_TEXT, MAX_NOTE: MAX_NOTE, MAX_TITLE: MAX_TITLE,
    sha256: sha256, randomHex: randomHex, pinHash: pinHash, signKey: signKey, checkPin: checkPin, newPin: newPin, newUserId: newUserId, keyFor: keyFor,
    cleanTopic: cleanTopic, tidy: tidy, tidyBlock: tidyBlock, noPrivate: noPrivate, taskKey: taskKey, taskDone: taskDone,
    normalise: normalise, normaliseUsers: normaliseUsers, normaliseAlerts: normaliseAlerts, normaliseRequests: normaliseRequests,
    normaliseTasks: normaliseTasks,
    makeCommand: makeCommand, usersNote: usersNote, parseCommand: parseCommand, applyCommands: applyCommands
  };

  if (typeof module !== "undefined" && module.exports) module.exports = api;
  else root.VentureMailbox = api;
})(typeof window !== "undefined" ? window : globalThis);
