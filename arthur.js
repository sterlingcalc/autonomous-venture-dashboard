// Arthur in the app: the "Action needed" card, the one-tap replies and the live voice call.
//
// The card lists the open GitHub issues labelled needs-human. Approve, Reject and Text reply post the
// owner's answer through Arthur's server (workers/arthur), which holds the keys: this page holds none.
// "Talk to Arthur" opens a live voice call with Google's Gemini Live API, using a one-use pass from that
// server. Arthur speaks first, can be interrupted, and records an answer only after a spoken yes.
// A device must be paired once (a phrase the owner chose) before it can reply, call or get push alerts.
(function () {
  "use strict";

  var REPO = "sterlingcalc/autonomous-venture-dashboard";
  var LIVE_BASE = "https://sterlingcalc.github.io/autonomous-venture-dashboard/";
  // The app is shown at two addresses: the old one, which also holds the figures, and the lab's own.
  var onDataSite = location.hostname.indexOf("github.io") !== -1;
  var onLiveSite = onDataSite || location.hostname === "app.autonomousventurelab.co.uk";
  var KEY = "vt-arthur-key";
  var $ = function (id) { return document.getElementById(id); };
  var Profiles = window.VentureProfiles || null;
  var card = $("arthur-card");
  if (!card) return;

  var worker = "";       // the address of Arthur's server, from arthur.config.json
  var items = null;      // the matters waiting, or null before the first read
  var readError = "";
  var pending = null;    // { issue, choice, text } while "Send this?" is showing
  var typing = null;     // the issue number whose text box is open
  var busy = false;
  var note = "";         // one line under the card's buttons
  var pairing = false;
  var alertsOn = false;
  var call = null;       // the live call, when one is open

  var store = {
    get: function (k) { try { return localStorage.getItem(k); } catch (e) { return null; } },
    set: function (k, v) { try { localStorage.setItem(k, v); } catch (e) { /* blocked */ } },
    remove: function (k) { try { localStorage.removeItem(k); } catch (e) { /* ignore */ } }
  };
  var ESC = { "&": "&amp;", "<": "&lt;", ">": "&gt;", "\"": "&quot;", "'": "&#39;" };
  var esc = function (s) { return String(s == null ? "" : s).replace(/[&<>"']/g, function (c) { return ESC[c]; }); };
  var paired = function () { return !!store.get(KEY); };
  var allowed = function () { return !!Profiles && !Profiles.locked() && Profiles.isAdmin(); };
  function ago(iso) {
    var m = Math.round((Date.now() - new Date(iso).getTime()) / 60000);
    if (!(m >= 0)) return "";
    if (m < 1) return "just now";
    if (m < 60) return m + " min ago";
    if (m < 1440) return Math.round(m / 60) + " h ago";
    return Math.round(m / 1440) + " d ago";
  }

  // ---------- the look ----------

  var css = document.createElement("style");
  css.textContent =
    "#arthur-card h2 .count{margin-left:8px;min-width:24px;height:24px;padding:0 7px;border-radius:999px;background:var(--btn);color:var(--btn-text);font-size:13px;display:inline-flex;align-items:center;justify-content:center;font-variant-numeric:tabular-nums}" +
    "#arthur-card .a-top{display:flex;gap:10px;align-items:center;flex-wrap:wrap;margin-bottom:6px}" +
    "#arthur-card .a-call{flex:1 1 auto;min-height:48px;font-size:15px;font-weight:700;border-radius:12px;justify-content:center}" +
    "#arthur-card .a-item{border-top:1px solid var(--line);padding:12px 0}" +
    "#arthur-card .a-meta{display:flex;gap:8px;align-items:center;font-size:12px;color:var(--muted)}" +
    "#arthur-card .a-meta .t{margin-left:auto;white-space:nowrap}" +
    "#arthur-card .a-title{font-weight:700;font-size:15px;margin:6px 0 4px;overflow-wrap:anywhere}" +
    "#arthur-card .a-text{font-size:14px;color:var(--muted);white-space:pre-line;overflow-wrap:anywhere;display:-webkit-box;-webkit-line-clamp:5;-webkit-box-orient:vertical;overflow:hidden}" +
    "#arthur-card .a-btns{display:flex;gap:8px;flex-wrap:wrap;margin-top:10px}" +
    "#arthur-card .a-btns .iconbtn{flex:1 1 90px;min-height:46px;justify-content:center}" +
    "#arthur-card .iconbtn:disabled{opacity:.45}" +
    "#arthur-card .a-no{border-color:var(--line2)}" +
    "#arthur-card textarea,#arthur-card input[type=password]{width:100%;box-sizing:border-box;margin-top:10px;border:1px solid var(--line2);background:var(--bg);color:var(--text);border-radius:10px;padding:10px;font:inherit;font-size:16px}" +
    "#arthur-card .a-chat{max-height:320px;overflow-y:auto;display:flex;flex-direction:column;gap:6px;margin:8px 0}" +
    "#arthur-card .a-msg{margin:0;padding:8px 12px;border-radius:14px;font-size:14px;max-width:85%;white-space:pre-line;overflow-wrap:anywhere}" +
    "#arthur-card .a-msg.me{align-self:flex-end;background:var(--btn);color:var(--btn-text)}" +
    "#arthur-card .a-msg.him{align-self:flex-start;background:var(--bg);border:1px solid var(--line)}" +
    "#arthur-card .a-chatbar{display:flex;gap:8px}" +
    "#arthur-card .a-chatbar input{flex:1;min-width:0;border:1px solid var(--line2);background:var(--bg);color:var(--text);border-radius:10px;padding:10px;font:inherit;font-size:16px}" +
    "#arthur-card .a-chatbar .iconbtn{min-height:46px;justify-content:center}" +
    "#arthur-card .a-note{font-size:13px;color:var(--muted);margin:8px 0 0}" +
    "#arthur-card .a-foot{display:flex;gap:14px;flex-wrap:wrap;border-top:1px solid var(--line);padding-top:6px;margin-top:10px}" +
    "#arthur-card .a-link{display:inline-flex;align-items:center;background:none;border:0;padding:8px 0;min-height:44px;color:var(--link);font:inherit;font-size:13px;font-weight:600;cursor:pointer;text-decoration:none}" +
    "#arthur-call{position:fixed;inset:0;z-index:90;background:#0b0f17;color:#f1f5f9;display:flex;flex-direction:column;padding:calc(20px + env(safe-area-inset-top)) 20px calc(20px + env(safe-area-inset-bottom))}" +
    "#arthur-call.hidden{display:none}" +
    "#arthur-call .c-head{text-align:center;margin-top:8px}" +
    "#arthur-call .c-name{font-size:28px;font-weight:700}" +
    "#arthur-call .c-state{color:#94a3b8;font-size:14px;margin-top:4px;min-height:1.3em}" +
    "#arthur-call .c-ring{width:120px;height:120px;border-radius:50%;margin:22px auto 10px;border:2px solid rgba(52,211,153,.35);display:flex;align-items:center;justify-content:center;font-size:44px;font-weight:700;color:#34d399;transition:transform .12s,border-color .12s}" +
    "#arthur-call.speaking .c-ring{border-color:#34d399;transform:scale(1.05)}" +
    "#arthur-call .c-log{flex:1;overflow-y:auto;margin:10px auto;width:min(100%,560px);font-size:15px;line-height:1.45}" +
    "#arthur-call .c-log p{margin:0 0 10px}" +
    "#arthur-call .c-log .me{color:#94a3b8}" +
    "#arthur-call .c-log .sys{color:#34d399;font-size:13px}" +
    "#arthur-call .c-btns{display:flex;gap:12px;justify-content:center;width:min(100%,560px);margin:0 auto}" +
    "#arthur-call button{min-height:56px;border-radius:999px;border:0;font:inherit;font-size:16px;font-weight:700;padding:0 26px;cursor:pointer}" +
    "#arthur-call button.hidden{display:none}" +
    "#arthur-call .c-end{background:#ef4444;color:#fff;flex:1}" +
    "#arthur-call .c-mute{background:#161f30;color:#f1f5f9;border:1px solid rgba(255,255,255,.14)}" +
    "#arthur-call .c-answer{background:#34d399;color:#052e1f;flex:1}";
  document.head.appendChild(css);

  // ---------- talking to Arthur's server ----------

  function api(path, body) {
    var headers = {};
    if (body) headers["content-type"] = "application/json";
    if (paired() && path !== "/inbox" && path !== "/push/key") headers["x-arthur-key"] = store.get(KEY);
    return fetch(worker + path, { method: body ? "POST" : "GET", headers: headers, body: body ? JSON.stringify(body) : undefined })
      .then(function (r) { return r.json().catch(function () { return {}; }).then(function (d) { d.__status = r.status; return d; }); });
  }

  function loadConfig() {
    return fetch((onDataSite ? "" : LIVE_BASE) + "arthur.config.json?t=" + Date.now())
      .then(function (r) { return r.json(); })
      .then(function (c) { worker = String((c && c.worker) || "").replace(/\/+$/, ""); if (!/^https:\/\//.test(worker)) worker = ""; })
      .catch(function () { worker = ""; });
  }

  // With no server yet, the list still shows: the issues are public, so GitHub can be asked directly.
  function readDirect() {
    return fetch("https://api.github.com/repos/" + REPO + "/issues?state=open&labels=needs-human&per_page=20", { headers: { accept: "application/vnd.github+json" } })
      .then(function (r) { if (!r.ok) throw new Error("x"); return r.json(); })
      .then(function (list) {
        return list.filter(function (i) { return !i.pull_request; }).map(function (i) {
          var text = String(i.body || "").replace(/<!--[\s\S]*?-->/g, "").replace(/^@[\w-]+\s+/m, "").replace(/\n*_Arthur, chief of staff[^\n]*_\s*$/, "").trim();
          return { number: i.number, title: i.title, url: i.html_url, updated: i.updated_at, kind: /arthur:question/.test(i.body || "") ? "question" : "note",
            options: ["Approve", "Reject"], free_text: true, text: text.slice(0, 700) };
        });
      });
  }

  function refresh() {
    if (!allowed()) return Promise.resolve();
    var read = worker ? api("/inbox").then(function (d) { if (!d.items) throw new Error("x"); return d.items; }).catch(readDirect) : readDirect();
    return read.then(function (list) { items = list; readError = ""; paint(); })
      .catch(function () { readError = "The list could not be read just now."; paint(); });
  }

  // ---------- the card ----------

  function itemHtml(i) {
    var open = pending && pending.issue === i.number;
    var html = '<div class="a-item"><div class="a-meta"><span class="pill">' + (i.kind === "question" ? "Decision" : "For you") + "</span><span>#" + i.number +
      '</span><span class="t">' + esc(ago(i.updated)) + '</span></div><div class="a-title">' + esc(i.title) + '</div><div class="a-text">' + esc(i.text) + "</div>";
    if (open) {
      html += '<p class="a-note" role="status">' + (pending.choice === "Noted" ? "Mark this as read?" : "Send “" + esc(pending.choice || pending.text) + "” to Arthur?") + "</p>" +
        '<div class="a-btns"><button class="iconbtn primary" type="button" data-a="send"' + (busy ? " disabled" : "") + ">" + (busy ? "Sending…" : "Send") +
        '</button><button class="iconbtn" type="button" data-a="cancel"' + (busy ? " disabled" : "") + ">Cancel</button></div>";
    } else if (typing === i.number) {
      html += '<textarea id="arthur-text" rows="3" maxlength="1000" placeholder="Your reply to Arthur" aria-label="Your reply"></textarea>' +
        '<div class="a-btns"><button class="iconbtn primary" type="button" data-a="text-ok" data-i="' + i.number + '">Reply</button>' +
        '<button class="iconbtn" type="button" data-a="cancel">Cancel</button></div>';
    } else {
      var can = worker && paired();
      // A question gets Approve and Reject. A note for information gets "Got it", which clears it.
      html += '<div class="a-btns">' + (i.kind === "question"
        ? '<button class="iconbtn primary" type="button" data-a="pick" data-c="Approve" data-i="' + i.number + '"' + (can ? "" : " disabled") + ">Approve</button>" +
          '<button class="iconbtn a-no" type="button" data-a="pick" data-c="Reject" data-i="' + i.number + '"' + (can ? "" : " disabled") + ">Reject</button>"
        : '<button class="iconbtn primary" type="button" data-a="pick" data-c="Noted" data-i="' + i.number + '"' + (can ? "" : " disabled") + ">Got it</button>") +
        '<button class="iconbtn" type="button" data-a="text" data-i="' + i.number + '"' + (can ? "" : " disabled") + ">Text reply</button></div>" +
        '<a class="a-link" href="' + esc(i.url) + '" target="_blank" rel="noopener noreferrer">Open on GitHub</a>';
    }
    return html + "</div>";
  }

  function paint() {
    if (!allowed()) { card.classList.add("hidden"); return; }
    card.classList.remove("hidden");
    var n = items ? items.length : 0;
    var html = "<h2>Action needed" + (n ? '<span class="count">' + n + "</span>" : "") + "</h2>" +
      '<div class="a-top"><button class="iconbtn primary a-call" type="button" data-a="call"' + (worker && paired() ? "" : " disabled") + ">Talk to Arthur</button>" +
      '<button class="iconbtn a-call" type="button" data-a="chat"' + (worker && paired() ? "" : " disabled") + ">" + (chatOpen ? "Close chat" : "Message Arthur") + "</button></div>";
    if (chatOpen && worker && paired()) html += chatHtml();
    if (!worker) html += '<p class="a-note">Arthur is not connected yet. The steps are in owner-steps/arthur-setup.md. Until then you can read what is waiting and answer on GitHub.</p>';
    else if (!paired() && !pairing) html += '<p class="a-note">Pair this device once to reply here or to call Arthur.</p>';
    if (note) html += '<p class="a-note" role="status">' + esc(note) + "</p>";
    if (items === null) html += '<p class="a-note">' + esc(readError || "Reading…") + "</p>";
    else if (!n) html += '<p class="empty">Nothing needs you. Arthur will say when something does.</p>';
    else html += items.map(itemHtml).join("");
    if (pairing) {
      html += '<input type="password" id="arthur-phrase" autocomplete="off" placeholder="Your pairing phrase" aria-label="Pairing phrase">' +
        '<div class="a-btns"><button class="iconbtn primary" type="button" data-a="pair-ok">Pair</button><button class="iconbtn" type="button" data-a="cancel">Cancel</button></div>';
    }
    if (worker) {
      html += '<div class="a-foot">' + (paired()
        ? (pushPossible() ? '<button class="a-link" type="button" data-a="' + (alertsOn ? "alerts-off" : "alerts-on") + '">' + (alertsOn ? "Turn alerts off on this device" : "Turn on alerts on this device") + "</button>" : '<span class="a-note">Alerts and calls need the Chrome version: open this page in Chrome, then Add to Home screen.</span>') +
          '<button class="a-link" type="button" data-a="unpair">Unpair this device</button>'
        : (pairing ? "" : '<button class="a-link" type="button" data-a="pair">Pair this device</button>')) + "</div>";
    }
    var keepM = $("arthur-msg") ? $("arthur-msg").value : null;
    var keep = $("arthur-text") ? $("arthur-text").value : null, keepP = $("arthur-phrase") ? $("arthur-phrase").value : null;
    if (card.__html !== html) { card.__html = html; card.innerHTML = html; }
    if (keep !== null && $("arthur-text")) $("arthur-text").value = keep;
    if (keepP !== null && $("arthur-phrase")) $("arthur-phrase").value = keepP;
    if (keepM !== null && $("arthur-msg")) $("arthur-msg").value = keepM;
  }

  // ---------- text chat with Arthur ----------
  var chat = [], chatOpen = false, chatBusy = false;
  try { chat = JSON.parse(sessionStorage.getItem("arthur-chat") || "[]"); } catch (e) { chat = []; }
  function chatSave() { try { sessionStorage.setItem("arthur-chat", JSON.stringify(chat.slice(-20))); } catch (e) { /* ignore */ } }
  function chatHtml() {
    var h = '<div class="a-chat" id="arthur-chat" aria-live="polite">';
    if (!chat.length) h += '<p class="a-note">Ask Arthur anything about the businesses, or answer a matter in your own words.</p>';
    chat.forEach(function (m) { h += '<p class="a-msg ' + (m.role === "user" ? "me" : "him") + '">' + esc(m.text) + "</p>"; });
    if (chatBusy) h += '<p class="a-msg him a-typing">Arthur is thinking…</p>';
    return h + '</div><div class="a-chatbar"><input type="text" id="arthur-msg" autocomplete="off" maxlength="2000" placeholder="Message Arthur" aria-label="Message Arthur">' +
      '<button class="iconbtn primary" type="button" data-a="chat-send"' + (chatBusy ? " disabled" : "") + ">Send</button></div>";
  }
  function chatSend() {
    var box = $("arthur-msg"), t = box ? (box.value || "").trim() : "";
    if (!t || chatBusy) return;
    chat.push({ role: "user", text: t }); chatBusy = true; chatSave(); box.value = ""; paint();
    var slow = new Promise(function (_, no) { setTimeout(function () { no(new Error("slow")); }, 45000); });
    Promise.race([api("/chat", { messages: chat.slice(-20) }), slow]).then(function (d) {
      chat.push({ role: "arthur", text: d.reply || (d.__status === 401 ? "This device is not paired, or the phrase has changed." : d.error || "I could not answer just now.") });
      if (d.cleared && d.cleared.length) { items = (items || []).filter(function (x) { return d.cleared.indexOf(x.number) < 0; }); }
    }).catch(function (e) { chat.push({ role: "arthur", text: e && e.message === "slow" ? "That took too long. Try again." : "No connection. Try again." }); })
      .then(function () { chatBusy = false; chatSave(); paint(); var c = $("arthur-chat"); if (c) c.scrollTop = c.scrollHeight; var m = $("arthur-msg"); if (m) m.focus(); });
  }
  card.addEventListener("keydown", function (e) { if (e.key === "Enter" && e.target && e.target.id === "arthur-msg") { e.preventDefault(); chatSend(); } });

  function sendReply(p, by) {
    return api("/reply", { issue: p.issue, choice: p.choice || "", text: p.text || "", by: by || "app" }).then(function (d) {
      if (d.__status === 401) { return { ok: false, error: "This device is not paired, or the phrase has changed." }; }
      return d.ok ? { ok: true } : { ok: false, error: d.error || "It could not be sent." };
    }).catch(function () { return { ok: false, error: "No connection. Nothing was sent." }; });
  }

  card.addEventListener("click", function (e) {
    var b = e.target.closest ? e.target.closest("[data-a]") : null;
    if (!b || b.disabled) return;
    var a = b.getAttribute("data-a"), i = Number(b.getAttribute("data-i"));
    note = "";
    if (a === "pick") { pending = { issue: i, choice: b.getAttribute("data-c") }; typing = null; }
    else if (a === "text") { typing = i; pending = null; setTimeout(function () { var t = $("arthur-text"); if (t) t.focus(); }, 0); }
    else if (a === "text-ok") {
      var t = ($("arthur-text").value || "").trim();
      if (!t) { note = "Type your reply first."; } else { pending = { issue: i, text: t }; typing = null; }
    }
    else if (a === "cancel") { pending = null; typing = null; pairing = false; }
    else if (a === "send" && pending && !busy) {
      busy = true; paint();
      sendReply(pending).then(function (r) {
        busy = false;
        if (r.ok) { var gone = pending.issue; items = (items || []).filter(function (x) { return x.number !== gone; }); note = "Done. That's off your list."; pending = null; setTimeout(refresh, 4000); }
        else note = r.error;
        paint();
      });
      return;
    }
    else if (a === "pair") { pairing = true; setTimeout(function () { var p = $("arthur-phrase"); if (p) p.focus(); }, 0); }
    else if (a === "pair-ok") {
      var phrase = ($("arthur-phrase").value || "").trim();
      if (phrase.length < 16) { note = "The phrase is at least 16 characters."; paint(); return; }
      store.set(KEY, phrase);
      api("/pair", {}).then(function (d) {
        if (d.ok) { pairing = false; note = "This device is paired."; alertsCheck(); } else { store.remove(KEY); note = d.error || "That phrase was not accepted."; }
        paint();
      }).catch(function () { store.remove(KEY); note = "No connection. Try again."; paint(); });
      return;
    }
    else if (a === "unpair") { alertsOff(true).then(function () { store.remove(KEY); note = "This device is no longer paired."; paint(); }); return; }
    else if (a === "alerts-on") { alertsStart(); return; }
    else if (a === "alerts-off") { alertsOff(); return; }
    else if (a === "call") { startCall(null); return; }
    else if (a === "chat") { chatOpen = !chatOpen; paint(); if (chatOpen) { var c = $("arthur-chat"); if (c) c.scrollTop = c.scrollHeight; var m = $("arthur-msg"); if (m) m.focus(); } return; }
    else if (a === "chat-send") { chatSend(); return; }
    paint();
  });

  // ---------- push alerts ----------

  function pushPossible() { return onLiveSite && "serviceWorker" in navigator && "PushManager" in window && "Notification" in window; }
  function keyBytes(b64) {
    var s = atob(b64.replace(/-/g, "+").replace(/_/g, "/")), out = new Uint8Array(s.length);
    for (var i = 0; i < s.length; i++) out[i] = s.charCodeAt(i);
    return out;
  }
  function alertsCheck() {
    if (!pushPossible()) return;
    navigator.serviceWorker.ready.then(function (reg) { return reg.pushManager.getSubscription(); })
      .then(function (sub) { alertsOn = !!sub && Notification.permission === "granted"; paint(); }).catch(function () { /* leave off */ });
  }
  function alertsStart() {
    note = "Asking your phone…"; paint();
    var slow = setTimeout(function () { if (!alertsOn && note === "Asking your phone…") { note = "No answer yet. If no question appeared, allow notifications for this app in your browser or phone settings, then press again."; paint(); } }, 9000);
    Notification.requestPermission().then(function (p) {
      if (p !== "granted") throw new Error("Alerts are blocked for this app in your phone's settings.");
      return Promise.all([navigator.serviceWorker.ready, api("/push/key")]);
    }).then(function (r) {
      if (!r[1].key) throw new Error(r[1].error || "Arthur's server is not ready for alerts.");
      return r[0].pushManager.subscribe({ userVisibleOnly: true, applicationServerKey: keyBytes(r[1].key) });
    }).then(function (sub) { return api("/push/subscribe", { subscription: sub.toJSON(), test: true }); })
      .then(function (d) {
        if (!d.ok) throw new Error(d.error || "The alert could not be switched on.");
        alertsOn = true; note = "Alerts are on. A test alert is on its way."; paint();
      }).catch(function (e) { note = (e && e.message) || "The alert could not be switched on."; paint(); });
  }
  function alertsOff(quiet) {
    if (!pushPossible()) return Promise.resolve();
    return navigator.serviceWorker.ready.then(function (reg) { return reg.pushManager.getSubscription(); }).then(function (sub) {
      if (!sub) return;
      var j = sub.toJSON();
      return api("/push/unsubscribe", { subscription: j }).catch(function () {}).then(function () { return sub.unsubscribe(); });
    }).then(function () { alertsOn = false; if (!quiet) { note = "Alerts are off on this device."; paint(); } }).catch(function () { /* ignore */ });
  }

  // ---------- the live voice call ----------

  function b64FromInt16(pcm) {
    var bytes = new Uint8Array(pcm.buffer, pcm.byteOffset, pcm.byteLength), s = "";
    for (var i = 0; i < bytes.length; i += 0x8000) s += String.fromCharCode.apply(null, bytes.subarray(i, i + 0x8000));
    return btoa(s);
  }
  function int16FromB64(b64) {
    var s = atob(b64), bytes = new Uint8Array(s.length);
    for (var i = 0; i < s.length; i++) bytes[i] = s.charCodeAt(i);
    return new Int16Array(bytes.buffer, 0, bytes.length >> 1);
  }
  // Microphone sound at any rate, turned into 16,000 samples a second of 16-bit sound, which is what the API takes.
  function to16k(float32, rate) {
    var ratio = rate / 16000, n = Math.floor(float32.length / ratio), out = new Int16Array(n);
    for (var i = 0; i < n; i++) {
      var at = i * ratio, a = Math.floor(at), b = Math.min(a + 1, float32.length - 1), v = float32[a] + (float32[b] - float32[a]) * (at - a);
      v = Math.max(-1, Math.min(1, v));
      out[i] = v < 0 ? v * 0x8000 : v * 0x7fff;
    }
    return out;
  }

  function callBox() {
    var el = $("arthur-call");
    if (el) return el;
    el = document.createElement("div");
    el.id = "arthur-call"; el.className = "hidden";
    el.setAttribute("role", "dialog"); el.setAttribute("aria-label", "Call with Arthur");
    el.innerHTML = '<div class="c-head"><div class="c-ring" aria-hidden="true">A</div><div class="c-name">Arthur</div><div class="c-state" id="arthur-state" role="status"></div></div>' +
      '<div class="c-log" id="arthur-log" aria-live="polite"></div>' +
      '<div class="c-btns"><button class="c-answer hidden" id="arthur-answer" type="button">Answer</button>' +
      '<button class="c-mute" id="arthur-mute" type="button" aria-pressed="false">Mute</button><button class="c-end" id="arthur-end" type="button">End call</button></div>';
    document.body.appendChild(el);
    $("arthur-end").addEventListener("click", function () {
      if (call) endCall(""); else { this.textContent = "End call"; el.classList.add("hidden"); }
    });
    $("arthur-mute").addEventListener("click", function () {
      if (!call) return;
      call.muted = !call.muted;
      this.textContent = call.muted ? "Unmute" : "Mute"; this.setAttribute("aria-pressed", String(call.muted));
    });
    $("arthur-answer").addEventListener("click", function () {
      this.classList.add("hidden");
      var c = call;
      if (c && c.out) c.out.resume().then(function () { if (call === c && c.begin) c.begin(); });
    });
    return el;
  }
  function state(text) { var s = $("arthur-state"); if (s) s.textContent = text; }
  function logLine(who, text) {
    var log = $("arthur-log"); if (!log || !text) return;
    var last = log.lastElementChild;
    if (last && last.className === who && who !== "sys") last.textContent += text;
    else { var p = document.createElement("p"); p.className = who; p.textContent = (who === "me" ? "You: " : who === "sys" ? "" : "Arthur: ") + text; log.appendChild(p); }
    log.scrollTop = log.scrollHeight;
  }

  function startCall(issue, fromAlert) {
    if (call || !worker || !paired()) return;
    var box = callBox();
    $("arthur-log").innerHTML = ""; $("arthur-mute").textContent = "Mute"; $("arthur-end").textContent = "End call"; $("arthur-answer").classList.add("hidden");
    box.classList.remove("hidden", "speaking");
    state("Calling…");
    var AC = window.AudioContext || window.webkitAudioContext;
    if (!AC || !navigator.mediaDevices || !navigator.mediaDevices.getUserMedia || !window.WebSocket) {
      state("This browser cannot make the call. Use the buttons instead."); $("arthur-end").textContent = "Close"; return;
    }
    var c = call = { issue: issue, fromAlert: !!fromAlert, muted: false, sources: [], nextAt: 0, begun: false };
    c.out = new AC();
    // Asked for now, while the tap that opened the call still counts as the user's own action.
    var micAsk = navigator.mediaDevices.getUserMedia({ audio: { echoCancellation: true, noiseSuppression: true, autoGainControl: true, channelCount: 1 } });
    Promise.all([api("/session", {}), micAsk]).then(function (r) {
      if (call !== c) { r[1].getTracks().forEach(function (t) { t.stop(); }); return; }
      var s = r[0];
      c.stream = r[1];
      if (!s.pass) { throw new Error(s.__status === 401 ? "This device is not paired, or the phrase has changed." : s.error || "Arthur could not be reached."); }
      if (s.items) { items = s.items; paint(); }
      c.ws = new WebSocket(s.address + "?access_token=" + encodeURIComponent(s.pass));
      c.ws.onopen = function () { c.ws.send(JSON.stringify({ setup: s.setup })); };
      c.ws.onmessage = function (ev) { readFrame(ev.data).then(function (m) { if (m && call === c) onMessage(c, m, s); }); };
      c.ws.onerror = function () { if (call === c) endCall("The line dropped."); };
      c.ws.onclose = function (ev) { if (call === c) endCall(c.begun ? "The call has ended." : "The call could not connect" + (ev && ev.reason ? ": " + String(ev.reason).slice(0, 120) : ".")); };
    }).catch(function (e) {
      micAsk.then(function (st) { st.getTracks().forEach(function (t) { t.stop(); }); }).catch(function () {});
      var msg = e && (e.name === "NotAllowedError" || e.name === "NotFoundError") ? "The microphone is blocked or missing. Allow it for this app, then try again." : (e && e.message) || "The call could not start.";
      if (call === c) endCall(msg);
    });
  }

  function readFrame(data) {
    if (typeof data === "string") return Promise.resolve(safeJson(data));
    if (data && data.text) return data.text().then(safeJson);
    if (data instanceof ArrayBuffer) return Promise.resolve(safeJson(new TextDecoder().decode(data)));
    return Promise.resolve(null);
  }
  function safeJson(t) { try { return JSON.parse(t); } catch (e) { return null; } }

  function onMessage(c, m, s) {
    if (m.setupComplete) {
      // Arthur speaks first: the microphone opens and he is told the call has connected.
      c.begin = function () {
        if (c.begun) return; c.begun = true;
        state("Connected");
        startMic(c);
        var first = s.opening + (c.issue ? " Start with issue " + c.issue + "." : "");
        c.ws.send(JSON.stringify({ clientContent: { turns: [{ role: "user", parts: [{ text: first }] }], turnComplete: true } }));
      };
      // A phone may hold sound back until the screen is touched (for example when opened from an alert).
      var go = function () { if (call !== c) return; if (c.out.state === "running") c.begin(); else { state("Arthur is calling"); $("arthur-answer").classList.remove("hidden"); } };
      c.out.resume().then(go, go);
      return;
    }
    var sc = m.serverContent;
    if (sc) {
      if (sc.interrupted) stopSound(c);
      var parts = (sc.modelTurn && sc.modelTurn.parts) || [];
      for (var i = 0; i < parts.length; i++) if (parts[i].inlineData && parts[i].inlineData.data) play(c, parts[i].inlineData.data);
      if (sc.outputTranscription && sc.outputTranscription.text) logLine("arthur", sc.outputTranscription.text);
      if (sc.inputTranscription && sc.inputTranscription.text) logLine("me", sc.inputTranscription.text);
    }
    if (m.toolCall && m.toolCall.functionCalls) m.toolCall.functionCalls.forEach(function (f) { runTool(c, f); });
    if (m.goAway) logLine("sys", "The line will close shortly.");
  }

  // The one thing Arthur can do: record the owner's answer. Refused here too unless he said yes.
  function runTool(c, f) {
    var a = f.args || {};
    var answer = function (response) {
      if (call === c && c.ws.readyState === 1) c.ws.send(JSON.stringify({ toolResponse: { functionResponses: [{ id: f.id, name: f.name, response: response }] } }));
    };
    if (f.name !== "post_reply") return answer({ ok: false, error: "Unknown function." });
    var n = Number(a.issue_number);
    var known = (items || []).some(function (x) { return x.number === n; });
    if (a.confirmed !== true) return answer({ ok: false, error: "Not confirmed. Read the answer back and wait for a clear yes." });
    if (!known) return answer({ ok: false, error: "No waiting matter has that number." });
    var choice = a.decision === "Approve" || a.decision === "Reject" ? a.decision : "";
    var text = String(a.message || "").slice(0, 1000);
    if (!choice && !text) return answer({ ok: false, error: "The reply is empty." });
    sendReply({ issue: n, choice: choice, text: text }, "voice").then(function (r) {
      if (r.ok) { items = (items || []).filter(function (x) { return x.number !== n; }); paint(); logLine("sys", "Recorded on #" + n + ": " + (choice || text)); }
      else logLine("sys", "Not recorded: " + r.error);
      answer(r.ok ? { ok: true, result: "Posted and cleared." } : { ok: false, error: r.error });
    });
  }

  function startMic(c) {
    var AC = window.AudioContext || window.webkitAudioContext;
    try { c.inp = new AC({ sampleRate: 16000 }); } catch (e) { c.inp = new AC(); }
    var src = c.inp.createMediaStreamSource(c.stream);
    var node = c.inp.createScriptProcessor(2048, 1, 1), quiet = c.inp.createGain();
    quiet.gain.value = 0;
    node.onaudioprocess = function (ev) {
      if (call !== c || c.muted || !c.ws || c.ws.readyState !== 1) return;
      var pcm = to16k(ev.inputBuffer.getChannelData(0), c.inp.sampleRate);
      if (pcm.length) c.ws.send(JSON.stringify({ realtimeInput: { audio: { data: b64FromInt16(pcm), mimeType: "audio/pcm;rate=16000" } } }));
    };
    src.connect(node); node.connect(quiet); quiet.connect(c.inp.destination);
    c.node = node;
    if (c.inp.state !== "running") c.inp.resume();
  }

  // Arthur's voice arrives as short pieces of 24,000-a-second sound; each is queued to follow the last.
  function play(c, b64) {
    var pcm = int16FromB64(b64);
    if (!pcm.length) return;
    var buf = c.out.createBuffer(1, pcm.length, 24000), ch = buf.getChannelData(0);
    for (var i = 0; i < pcm.length; i++) ch[i] = pcm[i] / 0x8000;
    var src = c.out.createBufferSource();
    src.buffer = buf; src.connect(c.out.destination);
    var at = Math.max(c.out.currentTime + 0.03, c.nextAt);
    src.start(at); c.nextAt = at + buf.duration;
    c.sources.push(src);
    var box = $("arthur-call"); box.classList.add("speaking");
    src.onended = function () {
      c.sources = c.sources.filter(function (x) { return x !== src; });
      if (!c.sources.length) box.classList.remove("speaking");
    };
  }
  // He was interrupted: stop at once and drop what was queued.
  function stopSound(c) {
    c.sources.forEach(function (s) { try { s.onended = null; s.stop(); } catch (e) { /* already stopped */ } });
    c.sources = []; c.nextAt = 0;
    var box = $("arthur-call"); if (box) box.classList.remove("speaking");
  }

  // With a reason, the call screen stays up showing it until "Close" is pressed. With none, it closes.
  function endCall(why) {
    var c = call; if (!c) return;
    call = null;
    stopSound(c);
    try { if (c.node) { c.node.onaudioprocess = null; c.node.disconnect(); } } catch (e) { /* ignore */ }
    try { if (c.stream) c.stream.getTracks().forEach(function (t) { t.stop(); }); } catch (e) { /* ignore */ }
    try { if (c.ws) { c.ws.onclose = null; c.ws.onerror = null; c.ws.close(); } } catch (e) { /* ignore */ }
    try { if (c.inp) c.inp.close(); } catch (e) { /* ignore */ }
    try { c.out.close(); } catch (e) { /* ignore */ }
    var box = $("arthur-call");
    if (why) { state(why); $("arthur-answer").classList.add("hidden"); $("arthur-end").textContent = "Close"; }
    else if (box) box.classList.add("hidden");
    refresh();
  }

  // ---------- starting up ----------

  // Opened from an alert: ?autostart=call&issue=7 starts the call straight away on a paired device.
  var auto = null;
  try {
    var q = new URLSearchParams(location.search);
    if (q.get("autostart") === "call") {
      auto = { issue: Number(q.get("issue")) || null };
      history.replaceState(null, "", location.pathname + location.hash);
    }
  } catch (e) { /* no autostart */ }
  if (navigator.serviceWorker) {
    navigator.serviceWorker.addEventListener("message", function (ev) {
      if (ev.data && ev.data.arthur === "call") { auto = { issue: Number(ev.data.issue) || null }; tick(); }
    });
  }

  var wasAllowed = false, lastRead = 0, steady = 0;
  function tick() {
    var ok = allowed();
    steady = ok ? steady + 1 : 0;
    if (ok !== wasAllowed) {
      wasAllowed = ok;
      if (ok) { lastRead = 0; alertsCheck(); }
      else if (call && !call.fromAlert) endCall("");
    }
    // Painted on every tick (it only touches the page when something changed), so a profile check that
    // briefly says "locked" in the middle of a read can never leave the card hidden.
    paint();
    // A call answered from an alert starts at once, with no PIN (the owner's choice, 4 Dec 2026). The device must
    // already be paired, and the alert only ever reaches a device he switched alerts on for.
    if (auto && worker && paired() && !call) { var a0 = auto; auto = null; startCall(a0.issue, true); }
    else if (auto && !(worker && paired())) { auto = null; note = worker ? "Pair this device to take Arthur's calls." : ""; }
    if (!ok) return;
    // Every minute, or after five seconds when the first read has not come back.
    if (!document.hidden && Date.now() - lastRead > (items === null ? 5000 : 60000)) { lastRead = Date.now(); refresh(); }
  }
  loadConfig().then(function () { paint(); tick(); setInterval(tick, 1500); });
  document.addEventListener("visibilitychange", function () { if (!document.hidden) { lastRead = 0; tick(); } });

  // For the check in tools/arthur.browser-check.cjs only.
  window.VentureArthur = { to16k: to16k, refresh: refresh };
})();
