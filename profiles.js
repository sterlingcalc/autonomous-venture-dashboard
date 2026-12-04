// Profiles for the dashboard: the "Who's viewing?" screen, the 4-digit PIN keypad, the
// "Admin & Users" panel, change requests, phone alerts and marking a "needs you" item as done.
//
// Nothing here needs a sign-in or a key. Profiles are read from users.json on the public site.
// Changes are posted as signed notes to a public mailbox and saved by a GitHub workflow.
// The rules for all of that live in mailbox.js, where the honest limits are written down too.
(function () {
  "use strict";

  var MB = window.VentureMailbox;
  if (!MB) return; // app.js shows a message when this file could not start

  var LIVE_BASE = "https://sterlingcalc.github.io/autonomous-venture-dashboard/";
  // The app is shown at two addresses: the old one, which also holds the figures, and the lab's own.
  var onDataSite = location.hostname.indexOf("github.io") !== -1;
  var onLiveSite = onDataSite || location.hostname === "app.autonomousventurelab.co.uk";
  var BASE = onDataSite ? "" : LIVE_BASE;
  var NTFY = "https://ntfy.sh";
  var CACHE_KEY = "vt-profiles", OUTBOX_KEY = "vt-outbox", SESSION_KEY = "vt-session", TRIES_KEY = "vt-pin-tries";
  var PENDING_KEY = "vt-pending-users";
  var SYNC_MS = 60 * 1000, TIMEOUT_MS = 10 * 1000;
  var IDLE_LOCK_MS = 5 * 60 * 1000;          // lock again after 5 minutes in the background
  var OUTBOX_KEEP_MS = 13 * 60 * 60 * 1000;  // the mailbox keeps notes for 12 hours
  var RESEND_MS = 3 * 60 * 1000;             // how long to wait before posting a lost profile change again
  var MAX_TRIES = 5, WAIT_MS = 30 * 1000;
  var STARTING_ADMIN_PIN = "0000";

  var base = null;     // users, alerts, requests and done tasks exactly as saved on the site
  var health = null;   // health.json: which venture websites are online
  var notes = [];      // notes read from the mailbox
  var outbox = [];     // notes this phone has written: { m: note, t: when, sent: true/false, k: kind, r: when last re-sent }
  var state = null;    // what is true right now: the saved files plus every valid note
  var session = null;  // who is unlocked on this phone: { id, key }
  // The last change to the profiles made on this phone: { at, users, tried }. It is kept until
  // users.json on the site shows that change (or a later one), so a new PIN works here at once and
  // cannot quietly go back to the old one if the mailbox loses the note.
  var pending = null;
  var mailboxRead = false; // true once the mailbox has been read in full since the screen opened
  var opts = {};
  var syncing = null, lastStamp = 0, hiddenAt = 0, picked = null, typed = "";

  var $ = function (id) { return document.getElementById(id); };
  var esc = function (s) {
    return String(s == null ? "" : s).replace(/[&<>"']/g, function (c) {
      return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c];
    });
  };
  var stamp = function (iso) { var t = Date.parse(iso); return isNaN(t) ? 0 : t; };
  var ago = function (when) { return opts.ago ? opts.ago(when) : ""; };
  var local = {
    get: function (k) { try { return JSON.parse(localStorage.getItem(k)); } catch (e) { return null; } },
    set: function (k, v) { try { localStorage.setItem(k, JSON.stringify(v)); } catch (e) { /* storage full or blocked */ } }
  };
  var tab = {
    // Kept on the device, not just for the tab (the owner's choice, 4 Dec 2026): a device asks for the PIN once
    // and stays unlocked until Lock is pressed or that person's PIN is changed.
    get: function (k) { try { return JSON.parse(localStorage.getItem(k)); } catch (e) { return null; } },
    set: function (k, v) { try { localStorage.setItem(k, JSON.stringify(v)); } catch (e) { /* ignore */ } },
    remove: function (k) { try { localStorage.removeItem(k); } catch (e) { /* ignore */ } }
  };

  function timedFetch(url, options) {
    var ctrl = typeof AbortController === "function" ? new AbortController() : null;
    var timer = ctrl ? setTimeout(function () { ctrl.abort(); }, TIMEOUT_MS) : null;
    options = options || {};
    if (ctrl) options.signal = ctrl.signal;
    return fetch(url, options).finally(function () { if (timer) clearTimeout(timer); });
  }

  // ---------- reading the saved files and the mailbox ----------

  function getFile(name) {
    return timedFetch(BASE + name + "?t=" + Date.now(), { cache: "no-store" }).then(function (r) {
      if (!r.ok) throw new Error("HTTP " + r.status);
      return r.json();
    }).then(function (d) {
      if (!d || typeof d !== "object") throw new Error("not the right file");
      return d;
    }).catch(function () { return null; });
  }

  function readMailbox(topic) {
    return timedFetch(NTFY + "/" + encodeURIComponent(topic) + "/json?poll=1&since=12h").then(function (r) {
      if (!r.ok) throw new Error("HTTP " + r.status);
      return r.text();
    }).then(function (text) {
      var list = [];
      text.split("\n").forEach(function (line) {
        if (!line.trim()) return;
        try {
          var m = JSON.parse(line);
          if (m && m.event === "message" && typeof m.message === "string") list.push(m.message);
        } catch (e) { /* not a note */ }
      });
      return list.slice(-300);
    });
  }

  function mailboxName() { return base && base.users ? MB.normaliseUsers(base.users).mailbox : ""; }

  function postNote(note) {
    var topic = mailboxName();
    if (!topic) return Promise.resolve(false);
    return timedFetch(NTFY + "/" + encodeURIComponent(topic), { method: "POST", body: note })
      .then(function (r) { return r.ok; }, function () { return false; });
  }

  function saveOutbox() { local.set(OUTBOX_KEY, outbox); }
  function savePending() { local.set(PENDING_KEY, pending); }
  function saveCache() { local.set(CACHE_KEY, { base: base, health: health, notes: notes.slice(-100) }); }

  // Sends anything this phone wrote while it had no signal, and forgets notes too old to matter.
  function flushOutbox() {
    var now = Date.now();
    outbox = outbox.filter(function (o) { return o && typeof o.m === "string" && now - o.t < OUTBOX_KEEP_MS; });
    outbox.forEach(function (o) {
      if (o.sent || o.sending) return;
      o.sending = true;
      postNote(o.m).then(function (ok) { o.sending = false; if (ok) { o.sent = true; saveOutbox(); changed(); } });
    });
    saveOutbox();
  }
  function unsentCount() { return outbox.filter(function (o) { return !o.sent; }).length; }

  function recompute() {
    if (!base || !base.users) { state = null; return; }
    var all = notes.concat(outbox.map(function (o) { return o.m; }));
    state = MB.applyCommands(base, all, Date.now()).state;
    holdPending();
  }

  // Keeps this phone's own last change to the profiles in force until the site has it.
  function holdPending() {
    if (!pending || !state) return;
    var at = stamp(pending.at);
    var savedAt = stamp(MB.normaliseUsers(base.users).updated);
    // The site has caught up, or someone changed the profiles again after this phone did.
    if (!at || !Array.isArray(pending.users) || savedAt >= at || stamp(state.users.updated) > at) {
      pending = null; savePending();
      return;
    }
    if (stamp(state.users.updated) === at) return; // the note carrying it has been applied as usual
    var held = MB.normaliseUsers({ updated: pending.at, mailbox: state.users.mailbox, users: pending.users });
    if (held.users[0].pin_hash) state.users = held;
  }

  // If the mailbox no longer holds a note that carries this phone's change (it keeps notes for
  // 12 hours) and the site still has not saved it, post it again so it is not lost.
  function resendPending() {
    if (!pending || !state || !mailboxRead || unsentCount()) return;
    var now = Date.now();
    if (now - (pending.tried || 0) < RESEND_MS) return;
    var waiting = MB.applyCommands(base, notes, now).state.users; // what the workflow would save right now
    if (stamp(waiting.updated) >= stamp(pending.at)) return;      // already on its way
    var at = Math.max(now, stamp(pending.at) + 1, lastStamp + 1);
    lastStamp = at;
    var note = MB.usersNote(waiting, pending.users, new Date(at).toISOString());
    if (!note || MB.applyCommands({ users: waiting }, [note], now).applied.length !== 1) { pending.tried = now; savePending(); return; }
    pending.at = new Date(at).toISOString();
    pending.tried = now;
    savePending();
    var entry = { m: note, t: now, sent: false, sending: true };
    outbox.push(entry);
    saveOutbox();
    recompute();
    postNote(note).then(function (ok) { entry.sending = false; entry.sent = ok; saveOutbox(); });
  }

  // A "done" mark must not be lost either. If the mailbox no longer holds the note and the site has
  // still not saved the mark, the same note is posted again (it is only ever counted once).
  function resendTasks() {
    if (!mailboxRead || !base) return;
    var now = Date.now();
    outbox.forEach(function (o) {
      if (o.k !== "task_done" || !o.sent || o.sending || now - (o.r || o.t) < RESEND_MS || notes.indexOf(o.m) !== -1) return;
      var c = MB.parseCommand(o.m);
      if (!c || MB.taskDone(MB.normaliseTasks(base.tasks), { id: c.data.tid, title: c.data.title })) return;
      o.r = now;
      o.sending = true;
      postNote(o.m).then(function () { o.sending = false; saveOutbox(); });
    });
  }

  function sync() {
    if (syncing) return syncing;
    syncing = Promise.all([getFile("users.json"), getFile("alerts.json"), getFile("requests.json"), getFile("health.json"), getFile("tasks.json")])
      .then(function (r) {
        base = base || {};
        if (r[0]) base.users = r[0];
        if (r[1]) base.alerts = r[1];
        if (r[2]) base.requests = r[2];
        if (r[3]) health = r[3];
        if (r[4]) base.tasks = r[4];
        var topic = mailboxName();
        if (!topic) return;
        // "mailboxRead" is only true when the saved profiles and the mailbox were both read just now.
        return readMailbox(topic).then(function (list) { notes = list; mailboxRead = !!r[0]; }, function () { mailboxRead = false; /* keep the notes already read */ });
      })
      .then(function () {
        recompute();
        if (state) saveCache();
        flushOutbox();
        resendPending();
        resendTasks();
        changed();
      })
      .catch(function (e) { if (window.console) console.error(e); })
      .then(function () { syncing = null; paintPicker(); });
    return syncing;
  }

  // Writes one change: applies it on this phone straight away, then posts it to the mailbox.
  // Returns { applied, sent } where "sent" settles once the post has been tried.
  function send(action, data) {
    if (!session || !state) return { applied: false, sent: Promise.resolve(false) };
    var newest = Date.now();
    [state.users.updated, state.alerts.updated, state.requests.updated].forEach(function (u) { newest = Math.max(newest, stamp(u) + 1); });
    state.requests.requests.forEach(function (r) { newest = Math.max(newest, stamp(r.at) + 1, stamp(r.decided_at) + 1); });
    newest = Math.max(newest, lastStamp + 1);
    lastStamp = newest;
    var note = MB.makeCommand(session.id, session.key, action, data, new Date(newest).toISOString());
    var result = MB.applyCommands(state, [note], Date.now());
    if (result.applied.length !== 1) return { applied: false, sent: Promise.resolve(false) };
    state = result.state;
    var entry = { m: note, t: Date.now(), sent: false, sending: true, k: action };
    outbox.push(entry);
    saveOutbox();
    var sent = postNote(note).then(function (ok) {
      entry.sending = false;
      entry.sent = ok;
      saveOutbox();
      changed();
      return ok;
    });
    return { applied: true, sent: sent };
  }

  // ---------- phone alerts sent straight from the app ----------

  function pushAlert(type, title, message, tags, topicOverride) {
    var alerts = state ? state.alerts : null;
    var topic = topicOverride || (alerts && alerts.topic);
    if (!topic || (!topicOverride && alerts.types[type] === false)) return Promise.resolve(false);
    var urgent = MB.ALERT_TYPES.some(function (t) { return t.id === type && t.urgent; });
    var body = JSON.stringify({ topic: topic, title: title, message: message, priority: urgent ? 5 : 3, tags: tags || [], click: LIVE_BASE });
    return timedFetch(NTFY + "/", { method: "POST", body: body }).then(function (r) { return r.ok; }, function () { return false; });
  }

  // ---------- who is unlocked ----------

  function userById(id) {
    return state ? state.users.users.filter(function (u) { return u.id === id; })[0] || null : null;
  }
  function currentUser() { return session ? userById(session.id) : null; }
  function isAdmin() { var u = currentUser(); return !!u && u.role === "admin"; }
  function roleLabel(u) { return u.role === "admin" ? "Admin" : "Standard user"; }
  function initial(u) { return esc((u.name || "?").trim().charAt(0).toUpperCase() || "?"); }

  function closeDialogs() {
    Array.prototype.forEach.call(document.querySelectorAll("dialog[open]"), function (d) {
      if (d.close) d.close(); else d.removeAttribute("open");
    });
  }
  function openDialog(d) { if (d.showModal) d.showModal(); else d.setAttribute("open", ""); }
  function closeDialog(d) { if (d.close) d.close(); else d.removeAttribute("open"); }

  function paintUserBar() {
    var u = currentUser();
    document.body.classList.toggle("role-admin", !!u && u.role === "admin");
    document.body.classList.toggle("role-standard", !!u && u.role !== "admin");
    if (!u) return;
    $("who").innerHTML = '<span class="avatar small">' + initial(u) + "</span><span><b>" + esc(u.name) + "</b> · " + roleLabel(u) + "</span>";
    var waiting = state.requests.requests.filter(function (r) { return r.status === "waiting"; }).length;
    $("admin-count").textContent = waiting ? String(waiting) : "";
    $("admin-count").classList.toggle("hidden", !waiting);
  }

  function unlock(user, key) {
    session = { id: user.id, key: key };
    tab.set(SESSION_KEY, session);
    document.body.classList.remove("locked");
    paintUserBar();
    if (opts.onUnlock) opts.onUnlock(user);
  }

  function lock() {
    closeDialogs();
    session = null;
    tab.remove(SESSION_KEY);
    document.body.classList.add("locked");
    document.body.classList.remove("role-admin", "role-standard");
    showPicker();
    window.scrollTo(0, 0);
    if (opts.onLock) opts.onLock();
  }

  // After every sync: is the person on screen still allowed to be there?
  function checkSession() {
    if (!session || !state) return;
    var u = userById(session.id);
    if (!u || MB.keyFor(u) !== session.key) lock();
  }

  // ---------- the lock screen ----------

  function showPicker() {
    picked = null; typed = "";
    $("lock-pin").classList.add("hidden");
    $("lock-pick").classList.remove("hidden");
    paintPicker();
  }

  function paintPicker() {
    if (!document.body.classList.contains("locked") || picked) return;
    var tiles = $("lock-tiles"), msg = $("lock-msg");
    if (!state) {
      tiles.innerHTML = "";
      msg.textContent = syncing ? "Loading profiles…" : "The profiles could not be loaded. Check your connection.";
      $("lock-retry").classList.toggle("hidden", !!syncing);
      return;
    }
    $("lock-retry").classList.add("hidden");
    msg.textContent = "Tap your name, then enter your PIN.";
    tiles.innerHTML = state.users.users.filter(function (u) { return u.pin_hash; }).map(function (u) {
      return '<button class="tile" type="button" data-user="' + esc(u.id) + '"><span class="avatar">' + initial(u) + "</span>" +
        "<b>" + esc(u.name) + '</b><span class="sub">' + roleLabel(u) + "</span></button>";
    }).join("");
  }

  function waitLeft() {
    var t = local.get(TRIES_KEY) || {};
    return Math.max(0, (t.until || 0) - Date.now());
  }

  function paintPin(message, bad) {
    var want = Math.max(4, typed.length), row = $("pin-dots");
    while (row.children.length < want) row.appendChild(document.createElement("span"));
    while (row.children.length > want) row.removeChild(row.lastChild);
    var dots = row.children;
    for (var i = 0; i < dots.length; i++) dots[i].classList.toggle("on", i < typed.length);
    var left = waitLeft();
    $("pin-msg").textContent = left ? "Too many wrong tries. Wait " + Math.ceil(left / 1000) + " seconds." : (message || "Enter your PIN");
    $("pin-msg").classList.toggle("bad", !!bad || !!left);
    if (left) setTimeout(function () { if (picked) paintPin(); }, 1000);
  }

  function pickUser(id) {
    var u = userById(id);
    if (!u) return;
    picked = id; typed = "";
    $("lock-pick").classList.add("hidden");
    $("lock-pin").classList.remove("hidden");
    $("pin-avatar").innerHTML = initial(u);
    $("pin-name").textContent = u.name;
    paintPin();
  }

  function pressKey(k) {
    if (!picked || waitLeft()) return;
    if (k === "back") { showPicker(); return; }
    if (k === "del") { typed = typed.slice(0, -1); paintPin(); return; }
    var u0 = userById(picked);
    if (k === "ok") { if (typed.length >= 4) tryPin(u0, typed, true); return; }
    if (!/^[0-9]$/.test(k) || typed.length >= 16) return;
    typed += k;
    paintPin();
    if (typed.length < 4) return;
    // A PIN is 4 to 16 digits. The right one opens the app as soon as it is complete; a wrong one counts
    // when OK is pressed or 16 digits have been typed.
    tryPin(u0, typed, typed.length >= 16);
  }

  function tryPin(u, pin, final) {
    if (!(u && MB.checkPin(u, pin)) && !final) return;
    // A short pause so the last dot is seen filling in before the screen changes.
    setTimeout(function () {
      typed = "";
      if (u && MB.checkPin(u, pin)) {
        local.set(TRIES_KEY, {});
        picked = null;
        unlock(u, MB.signKey(u.salt, pin));
        return;
      }
      var t = local.get(TRIES_KEY) || {};
      t.n = (t.n || 0) + 1;
      if (t.n >= MAX_TRIES) { t.n = 0; t.until = Date.now() + WAIT_MS; }
      local.set(TRIES_KEY, t);
      var box = $("pin-dots");
      box.classList.remove("shake"); void box.offsetWidth; box.classList.add("shake");
      paintPin("Wrong PIN. Try again.", true);
    }, 120);
  }

  // ---------- change requests ----------

  var STATUS_TEXT = { waiting: "Waiting for a decision", approved: "Approved", rejected: "Rejected", done: "Done" };
  function ventureName(id) {
    var v = (opts.ventures ? opts.ventures() : []).filter(function (x) { return x.id === id; })[0];
    return v ? v.name : id;
  }
  function requestHtml(r, withButtons) {
    return '<div class="req"><div class="req-top"><b>' + esc(r.name || "Someone") + "</b>" +
      (r.venture ? ' <span class="sub">· ' + esc(ventureName(r.venture)) + "</span>" : "") +
      '<span class="time">' + esc(ago(r.at)) + "</span></div>" +
      '<p class="req-text">' + esc(r.text) + "</p>" +
      (withButtons
        ? '<div class="btnrow"><button class="iconbtn primary" type="button" data-decide="approved" data-rid="' + esc(r.id) + '">Approve</button>' +
          '<button class="iconbtn" type="button" data-decide="rejected" data-rid="' + esc(r.id) + '">Reject</button></div>'
        : '<span class="pill ' + (r.status === "approved" || r.status === "done" ? "live" : r.status === "rejected" ? "paused" : "") + '">' +
          esc(STATUS_TEXT[r.status] || r.status) + "</span>") +
      "</div>";
  }

  function paintQueue() {
    if (!state || !isAdmin()) return;
    var all = state.requests.requests.slice().sort(function (a, b) { return stamp(b.at) - stamp(a.at); });
    var waiting = all.filter(function (r) { return r.status === "waiting"; });
    var decided = all.filter(function (r) { return r.status !== "waiting"; }).slice(0, 8);
    $("req-queue").innerHTML =
      (waiting.length ? waiting.map(function (r) { return requestHtml(r, true); }).join("") : '<p class="empty">No requests are waiting.</p>') +
      (decided.length ? '<div class="sales-sub">Already decided</div>' + decided.map(function (r) { return requestHtml(r, false); }).join("") : "");
    var unsent = unsentCount();
    $("admin-sync").textContent = unsent
      ? unsent + (unsent === 1 ? " change is" : " changes are") + " saved on this phone and will be sent when it is back online."
      : "Changes show on this phone straight away and reach other phones within about a minute.";
  }

  function paintMyRequests() {
    var u = currentUser();
    if (!state || !u) return;
    var mine = state.requests.requests.filter(function (r) { return r.user === u.id; })
      .sort(function (a, b) { return stamp(b.at) - stamp(a.at); }).slice(0, 8);
    $("my-requests").innerHTML = mine.length ? mine.map(function (r) { return requestHtml(r, false); }).join("")
      : '<p class="empty">You have not sent any requests yet.</p>';
  }

  function openRequest(ventureId) {
    if (!state || !session) return;
    var admin = userById("admin");
    var list = opts.ventures ? opts.ventures() : [];
    $("req-venture").innerHTML = '<option value="">The dashboard in general</option>' + list.map(function (v) {
      return '<option value="' + esc(v.id) + '"' + (v.id === ventureId ? " selected" : "") + ">" + esc(v.name) + "</option>";
    }).join("");
    $("req-text").value = "";
    $("req-msg").textContent = "";
    $("req-who").textContent = admin ? admin.name : "the admin";
    paintMyRequests();
    openDialog($("request"));
  }

  function sendRequest() {
    var u = currentUser();
    var text = MB.tidyBlock($("req-text").value, MB.MAX_TEXT);
    var venture = $("req-venture").value;
    var msg = $("req-msg");
    if (!u) return;
    if (!text) { msg.textContent = "Write what you would like changed first."; return; }
    var button = $("req-send");
    button.disabled = true;
    msg.textContent = "Sending…";
    var about = venture ? " (about " + ventureName(venture) + ")" : "";
    // Try the phone alert first, so the saved request can record whether one already went out.
    pushAlert("change_request", "Change request from " + u.name, text.slice(0, 300) + about, ["speech_balloon"]).then(function (alerted) {
      var r = send("request", { rid: "r_" + MB.randomHex(6), venture: venture, text: text, alerted: alerted });
      if (!r.applied) {
        button.disabled = false;
        msg.textContent = "This request could not be saved. There may be too many requests waiting already.";
        return;
      }
      $("req-text").value = "";
      paintMyRequests();
      changed();
      return r.sent.then(function (ok) {
        button.disabled = false;
        msg.textContent = ok ? "Sent. You can see the answer here once it has been decided."
          : "Saved on this phone. It will be sent as soon as the phone is back online.";
      });
    });
  }

  function decide(rid, status) {
    if (!isAdmin()) return;
    send("decide", { rid: rid, status: status });
    paintQueue();
    paintUserBar();
  }

  // ---------- marking a "needs you" item as done ----------

  // Admin only. Shows as done on this phone at once, then goes to the mailbox like any other change.
  // "item" is the entry from needs_input in data.json. Returns { applied, sent } like send().
  function markDone(item, note) {
    if (!isAdmin() || !item || !item.title) return { applied: false, sent: Promise.resolve(false) };
    return send("task_done", { tid: MB.taskKey(item), title: MB.tidy(item.title, MB.MAX_TITLE), note: MB.tidy(note, MB.MAX_NOTE) });
  }
  function doneMark(item) { return state ? MB.taskDone(state.tasks, item) : null; }

  // ---------- the Admin & Users panel ----------

  function paintUserRows() {
    var users = state.users.users;
    $("user-rows").innerHTML = users.map(function (u) {
      var admin = u.role === "admin";
      var n = "u-" + u.id;
      return '<div class="userrow" data-id="' + esc(u.id) + '">' +
        '<div class="row-head"><span class="avatar small">' + initial(u) + "</span><b>" + esc(u.name) + "</b>" +
        '<span class="sub">' + (admin ? "Admin" : "Standard user") + "</span>" +
        (admin ? "" : '<button class="iconbtn remove" type="button" data-remove="' + esc(u.id) + '">Remove</button>') + "</div>" +
        '<label for="' + n + '-name">Name</label><input id="' + n + '-name" data-f="name" maxlength="' + MB.MAX_NAME + '" value="' + esc(u.name) + '" autocomplete="off">' +
        '<label for="' + n + '-pin">New PIN, 4 to 16 digits (leave empty to keep the current one)</label>' +
        '<input id="' + n + '-pin" data-f="pin" type="password" inputmode="numeric" maxlength="16" autocomplete="new-password" placeholder="••••">' +
        (admin && MB.checkPin(u, STARTING_ADMIN_PIN) ? '<p class="warnline">Still using the starting PIN (' + STARTING_ADMIN_PIN + "). Choose a new one.</p>" : "") +
        "</div>";
    }).join("");
    var full = users.length > MB.MAX_USERS;
    $("add-user").classList.toggle("hidden", full);
    $("add-full").classList.toggle("hidden", !full);
    $("new-name").value = "";
    $("new-pin").value = "";
    $("users-msg").textContent = "";
    $("add-msg").textContent = "";
  }

  // Reads the profile rows as they stand on screen. Returns the list to save, or a problem to show.
  function readUserRows() {
    var out = { list: [], problem: "", ownPin: "", edited: false, newPins: [] };
    Array.prototype.forEach.call($("user-rows").querySelectorAll(".userrow"), function (row) {
      var u = userById(row.getAttribute("data-id"));
      if (!u) return;
      var name = MB.tidy(row.querySelector('[data-f="name"]').value, MB.MAX_NAME);
      var pin = row.querySelector('[data-f="pin"]').value.trim();
      if (!name) out.problem = "Every profile needs a name.";
      if (pin && !MB.PIN_RE.test(pin)) out.problem = "A PIN must be 4 to 16 digits.";
      if (pin || name !== u.name) out.edited = true;
      var next = { id: u.id, name: name, salt: u.salt, pin_hash: u.pin_hash };
      if (pin && !out.problem) {
        var fresh = MB.newPin(pin);
        next.salt = fresh.salt; next.pin_hash = fresh.pin_hash;
        out.newPins.push(u.id === session.id ? "your" : name + "'s");
        if (u.id === session.id) out.ownPin = pin;
      }
      out.list.push(next);
    });
    var names = {};
    out.list.forEach(function (x) {
      var key = x.name.toLowerCase();
      if (names[key] && !out.problem) out.problem = "Two profiles cannot have the same name.";
      names[key] = true;
    });
    return out;
  }

  // "Your new PIN is" / "Your and Sam's new PINs are", for the message after saving.
  function pinWords(newPins) {
    if (!newPins.length) return "";
    var who = newPins.length === 1 ? newPins[0] : newPins.slice(0, -1).join(", ") + " and " + newPins[newPins.length - 1];
    who = who.charAt(0).toUpperCase() + who.slice(1);
    return who + (newPins.length === 1 ? " new PIN is" : " new PINs are") + " in use on this phone now.";
  }

  // Saves a new list of profiles and tells the admin how it went, in the message line "msg".
  // Returns true when the change was saved on this phone.
  function commitUsers(list, ownPin, doneText, msg) {
    msg = msg || $("users-msg");
    var r = send("set_users", { users: list });
    if (!r.applied) {
      msg.textContent = "These changes could not be saved. Check that this phone's clock is right, then try again.";
      show(msg);
      return false;
    }
    // Keep this phone's own copy until the site shows the change (see holdPending).
    pending = { at: state.users.updated, users: JSON.parse(JSON.stringify(state.users.users)), tried: Date.now() };
    savePending();
    if (ownPin) {
      // The admin's own PIN changed, so later changes must be signed with the new one.
      var me = userById(session.id);
      session.key = MB.signKey(me.salt, ownPin);
      tab.set(SESSION_KEY, session);
    }
    paintUserRows();
    paintUserBar();
    msg.textContent = doneText + " Other phones pick this up within about a minute.";
    show(msg);
    r.sent.then(function (ok) {
      if (!ok) msg.textContent = doneText + " This phone has no signal, so other phones will get it when it is back online.";
    });
    return true;
  }

  function show(el) { if (el && el.scrollIntoView) el.scrollIntoView({ block: "nearest" }); }

  function saveUsers() {
    var rows = readUserRows();
    if (rows.problem) { $("users-msg").textContent = rows.problem; show($("users-msg")); return false; }
    if (!rows.edited) { $("users-msg").textContent = "Nothing to save yet. Type a new name or a new PIN first."; show($("users-msg")); return false; }
    var words = pinWords(rows.newPins);
    if (!commitUsers(rows.list, rows.ownPin, "Saved." + (words ? " " + words : ""))) return false;
    return words || "Your changes are saved.";
  }

  // A short message at the bottom of the screen that goes away by itself.
  var toastTimer = null;
  function toast(text) {
    var t = $("toast");
    if (!t) return;
    t.textContent = text;
    t.classList.remove("hidden");
    clearTimeout(toastTimer);
    toastTimer = setTimeout(function () { t.classList.add("hidden"); }, 6000);
  }

  // "Done" (or the Escape key) on Admin & Users. A new name or PIN that was typed but not saved
  // is saved here, so it can never be lost by closing the panel. Returns false when it stays open.
  function closeAdmin() {
    if (!session || !state || !isAdmin()) { closeDialog($("admin")); return true; }
    var half = $("new-name").value.trim() || $("new-pin").value.trim();
    if (half && !$("add-user").classList.contains("hidden")) {
      $("add-msg").textContent = "Press \"Add user\" to finish adding this person, or clear these two boxes.";
      show($("add-msg"));
      return false;
    }
    var rows = readUserRows();
    if (rows.problem) {
      $("users-msg").textContent = rows.problem + " Put it right or clear the box, then press Done again.";
      show($("users-msg"));
      return false;
    }
    if (rows.edited) {
      var saved = saveUsers();
      if (!saved) return false;
      toast("Saved. " + saved);
    }
    closeDialog($("admin"));
    return true;
  }

  function addUser() {
    var msg = $("add-msg");
    var rows = readUserRows();
    var name = MB.tidy($("new-name").value, MB.MAX_NAME);
    var pin = $("new-pin").value.trim();
    if (rows.problem) { msg.textContent = rows.problem; return; }
    if (!name) { msg.textContent = "Type the new person's name first."; return; }
    if (!MB.PIN_RE.test(pin)) { msg.textContent = "Choose a PIN of 4 to 16 digits for " + name + "."; return; }
    if (rows.list.some(function (x) { return x.name.toLowerCase() === name.toLowerCase(); })) { msg.textContent = "There is already a profile called " + name + "."; return; }
    if (rows.list.length > MB.MAX_USERS) { msg.textContent = "That is the most profiles the app can hold. Remove one first."; return; }
    var fresh = MB.newPin(pin);
    rows.list.push({ id: MB.newUserId(), name: name, salt: fresh.salt, pin_hash: fresh.pin_hash });
    commitUsers(rows.list, rows.ownPin, name + " has been added.", msg);
  }

  // "Remove" needs a second tap, so a slip of the thumb does not delete someone.
  function removeUser(button) {
    var id = button.getAttribute("data-remove");
    var u = userById(id);
    if (!u || u.role === "admin") return;
    if (button.getAttribute("data-armed") !== "yes") {
      button.setAttribute("data-armed", "yes");
      button.textContent = "Tap again to remove";
      setTimeout(function () { button.removeAttribute("data-armed"); button.textContent = "Remove"; }, 4000);
      return;
    }
    var rows = readUserRows();
    if (rows.problem) { $("users-msg").textContent = rows.problem; return; }
    commitUsers(rows.list.filter(function (x) { return x.id !== id; }), rows.ownPin, u.name + " has been removed.");
  }

  function paintAlertForm() {
    var a = state.alerts;
    $("ntfy-topic").value = a.topic;
    $("alert-switches").innerHTML = MB.ALERT_TYPES.map(function (t) {
      return '<label class="switchrow"><span>' + esc(t.label) + (t.urgent ? ' <span class="pill paused">Urgent</span>' : "") + "</span>" +
        '<input type="checkbox" class="switch" data-type="' + esc(t.id) + '"' + (a.types[t.id] !== false ? " checked" : "") + "></label>";
    }).join("");
    $("alerts-msg").textContent = a.topic ? "" : "No topic saved yet, so no alerts are being sent.";
  }

  function readAlertForm() {
    var topic = MB.cleanTopic($("ntfy-topic").value);
    var types = {};
    Array.prototype.forEach.call($("alert-switches").querySelectorAll("[data-type]"), function (box) {
      types[box.getAttribute("data-type")] = box.checked;
    });
    return { topic: topic, types: types };
  }

  function saveAlerts() {
    var msg = $("alerts-msg");
    var form = readAlertForm();
    if (form.topic === null) { msg.textContent = "A topic name can only use letters, numbers, - and _ (up to 64 characters)."; return; }
    var r = send("set_alerts", form);
    if (!r.applied) { msg.textContent = "These settings could not be saved. Check that this phone's clock is right, then try again."; return; }
    paintAlertForm();
    msg.textContent = "Saving…";
    r.sent.then(function (ok) {
      msg.textContent = !ok ? "Saved on this phone. It will be sent when this phone is back online."
        : form.topic ? "Saved. Automatic alerts start once this has been saved online, which can take an hour or so. Press \"Send a test alert\" to try it now."
          : "Saved. With no topic, no alerts are sent.";
    });
  }

  function testAlert() {
    var msg = $("alerts-msg");
    var topic = MB.cleanTopic($("ntfy-topic").value);
    if (!topic) { msg.textContent = topic === null ? "That topic name will not work. Use only letters, numbers, - and _." : "Type or paste a topic name first."; return; }
    msg.textContent = "Sending a test alert…";
    pushAlert("test", "Test alert from Autonomous Venture Lab", "Phone alerts are working.", ["white_check_mark"], topic).then(function (ok) {
      msg.textContent = ok ? "Test alert sent. It should reach your phone in a few seconds if the ntfy app follows this exact topic name."
        : "The test alert could not be sent. Check your connection and try again.";
    });
  }

  function suggestTopic() {
    $("ntfy-topic").value = "venture-" + MB.randomHex(10);
    $("alerts-msg").textContent = "New name made. Add this exact name in the ntfy app, then press Save alerts. There is no need to paste it back in here.";
  }

  function openAdmin() {
    if (!state || !isAdmin()) return;
    paintQueue();
    paintUserRows();
    paintAlertForm();
    openDialog($("admin"));
  }

  // ---------- keeping the screen in step ----------

  function changed() {
    checkSession();
    paintPicker();
    if (session && state) {
      paintUserBar();
      if ($("admin").hasAttribute("open")) paintQueue();
      if ($("request").hasAttribute("open")) paintMyRequests();
    }
    if (opts.onChange) opts.onChange();
  }

  function start(options) {
    opts = options || {};

    // Show what this phone already knows straight away, then check for anything newer.
    var cached = local.get(CACHE_KEY);
    if (cached && cached.base && cached.base.users) {
      base = cached.base;
      health = cached.health || null;
      notes = Array.isArray(cached.notes) ? cached.notes : [];
    }
    var saved = local.get(OUTBOX_KEY);
    outbox = Array.isArray(saved) ? saved.map(function (o) { return { m: o.m, t: o.t, sent: !!o.sent, k: o.k || "", r: o.r || 0 }; }) : [];
    var held = local.get(PENDING_KEY);
    pending = held && typeof held === "object" && typeof held.at === "string" && Array.isArray(held.users) ? held : null;
    recompute();

    // Still unlocked from a moment ago (for example after the screen reloaded itself)?
    var s = tab.get(SESSION_KEY);
    if (s && state) {
      var u = userById(s.id);
      if (u && MB.keyFor(u) === s.key) unlock(u, s.key);
    }
    if (!session) showPicker();

    $("lock-tiles").addEventListener("click", function (e) {
      var t = e.target.closest ? e.target.closest("[data-user]") : null;
      if (t) pickUser(t.getAttribute("data-user"));
    });
    $("pin-keys").addEventListener("click", function (e) {
      var t = e.target.closest ? e.target.closest("[data-key]") : null;
      if (t) pressKey(t.getAttribute("data-key"));
    });
    document.addEventListener("keydown", function (e) {
      if (!picked || !document.body.classList.contains("locked")) return;
      if (/^[0-9]$/.test(e.key)) pressKey(e.key);
      else if (e.key === "Backspace") pressKey("del");
      else if (e.key === "Escape") pressKey("back");
    });
    $("lock-retry").addEventListener("click", function () { sync(); paintPicker(); });
    $("lock-now").addEventListener("click", lock);

    $("open-admin").addEventListener("click", openAdmin);
    $("close-admin").addEventListener("click", closeAdmin);
    // The Escape key (and the back button on some phones) closes a panel without pressing Done.
    $("admin").addEventListener("cancel", function (e) { e.preventDefault(); closeAdmin(); });
    // Enter on the keyboard saves, the same as pressing the button.
    $("user-rows").addEventListener("keydown", function (e) { if (e.key === "Enter") { e.preventDefault(); saveUsers(); } });
    $("add-user").addEventListener("keydown", function (e) { if (e.key === "Enter" && e.target.tagName === "INPUT") { e.preventDefault(); addUser(); } });
    $("req-queue").addEventListener("click", function (e) {
      var t = e.target.closest ? e.target.closest("[data-decide]") : null;
      if (t) decide(t.getAttribute("data-rid"), t.getAttribute("data-decide"));
    });
    $("users-save").addEventListener("click", saveUsers);
    $("user-add").addEventListener("click", addUser);
    $("user-rows").addEventListener("click", function (e) {
      var t = e.target.closest ? e.target.closest("[data-remove]") : null;
      if (t) removeUser(t);
    });
    $("alerts-save").addEventListener("click", saveAlerts);
    $("alerts-test").addEventListener("click", testAlert);
    $("topic-suggest").addEventListener("click", suggestTopic);
    // Pasting a name replaces what is in the box. Before this, pasting into a box that already
    // held the name gave the name twice over, and alerts went to a topic no phone followed.
    $("ntfy-topic").addEventListener("paste", function (e) {
      var text = e.clipboardData && e.clipboardData.getData ? e.clipboardData.getData("text") : "";
      if (!text || !text.trim()) return;
      e.preventDefault();
      this.value = text.trim();
    });

    $("open-request").addEventListener("click", function () { openRequest(""); });
    $("close-request").addEventListener("click", function () { closeDialog($("request")); });
    $("req-send").addEventListener("click", sendRequest);

    // Check again every minute while on screen, and whenever the app comes back to the front.
    // After five minutes in the background the app locks itself.
    setInterval(function () { if (!document.hidden) sync(); }, SYNC_MS);
    document.addEventListener("visibilitychange", function () {
      if (document.hidden) { hiddenAt = Date.now(); return; }
      if (session && hiddenAt && Date.now() - hiddenAt > IDLE_LOCK_MS) lock();
      hiddenAt = 0;
      sync();
    });
    window.addEventListener("online", function () { sync(); });

    sync();
    paintPicker();
  }

  window.VentureProfiles = {
    start: start, sync: sync, lock: lock, openRequest: openRequest,
    user: currentUser, isAdmin: isAdmin, toast: toast,
    // "Needs you" items: mark one as done, ask whether one has been, and list the marks (newest first).
    markDone: markDone, doneMark: doneMark,
    doneList: function () {
      return state ? state.tasks.done.slice().sort(function (a, b) { return stamp(b.at) - stamp(a.at); }) : [];
    },
    // How many change requests are waiting for the admin (0 for everyone else). Used for the bell and the menu.
    waiting: function () {
      return state && isAdmin() ? state.requests.requests.filter(function (r) { return r.status === "waiting"; }).length : 0;
    },
    locked: function () { return !session; },
    health: function () { return health; }
  };
})();
