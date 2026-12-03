// The Autonomous Venture Lab app (first called Venture Tracker): reads data.json live, draws the cards, and keeps itself fresh.
// It checks for new figures when opened, when pulled down, and every minute while open.
// The saved copy on the phone is only shown when the internet cannot be reached.
// Nothing is shown until someone picks a profile and enters their PIN (see profiles.js).
// Everything is read from the public site, so there is nothing to sign in to and no key to paste.
// The same page is the Android app, the iPhone home screen app and the Windows app:
// phones get tabs along the bottom, wide screens get a menu down the left.
// The "Tax & Profit" screen is drawn from the "money" block of data.json, which tools/money.mjs
// works out from ledger.json. This file only shows those figures. It never does the tax sums itself.
(function () {
  "use strict";

  // When running inside the phone app, always read the live copy online.
  var LIVE_BASE = "https://sterlingcalc.github.io/autonomous-venture-dashboard/";
  // The app is shown at two addresses: the old one, which also holds the figures, and the lab's own.
  var onDataSite = location.hostname.indexOf("github.io") !== -1;
  var onLiveSite = onDataSite || location.hostname === "app.autonomousventurelab.co.uk";
  // The public copy: needs no sign-in, and can be a minute or two behind.
  var PUBLIC_URL = (onDataSite ? "" : LIVE_BASE) + "data.json";
  var REFRESH_MS = 60 * 1000;
  var TIMEOUT_MS = 10 * 1000;
  var CACHE_KEY = "vt-data";
  var SYNCED_KEY = "vt-synced-at";

  var loadedUiVersion = null;
  var current = null;        // the figures on screen
  var syncState = "checking"; // checking | ok | offline
  var inFlight = null;
  // The Venture Guide helpers (guide.js). If that file did not load, the guides are simply left out.
  var Guide = window.VentureGuide || null;
  var guideInApp = Guide ? Guide.inApp() : false;
  var openGuides = {};       // which guides are unfolded, so a refresh does not fold them shut
  // Profiles and the PIN lock (profiles.js). The dashboard stays hidden until someone unlocks it.
  var Profiles = window.VentureProfiles || null;
  var started = false;

  var $ = function (id) { return document.getElementById(id); };
  var store = {
    get: function (k) { try { return localStorage.getItem(k); } catch (e) { return null; } },
    set: function (k, v) { try { localStorage.setItem(k, v); } catch (e) { /* storage full or blocked */ } },
    remove: function (k) { try { localStorage.removeItem(k); } catch (e) { /* ignore */ } }
  };
  var esc = function (s) {
    return String(s == null ? "" : s).replace(/[&<>"']/g, function (c) {
      return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c];
    });
  };
  var money = function (n) {
    return "£" + Number(n || 0).toLocaleString("en-GB", { minimumFractionDigits: 2, maximumFractionDigits: 2 });
  };
  var cash = function (n, currency) {
    if (!currency || currency === "GBP") return money(n);
    try { return new Intl.NumberFormat("en-GB", { style: "currency", currency: currency }).format(Number(n || 0)); }
    catch (e) { return Number(n || 0).toFixed(2) + " " + currency; }
  };
  var orders = function (n) { n = Number(n || 0); return n + (n === 1 ? " order" : " orders"); };
  var timeOf = function (iso) {
    if (!iso) return "";
    var d = new Date(iso);
    return isNaN(d) ? "" : d.toLocaleTimeString("en-GB", { hour: "2-digit", minute: "2-digit" });
  };
  var dayAndTime = function (iso) {
    var d = new Date(iso);
    return isNaN(d) ? "" : d.toLocaleString("en-GB", { day: "numeric", month: "short", hour: "2-digit", minute: "2-digit" });
  };
  var ago = function (when) {
    var mins = Math.round((Date.now() - new Date(when).getTime()) / 60000);
    if (isNaN(mins)) return "";
    if (mins < 1) return "just now";
    if (mins < 60) return mins + " min ago";
    var h = Math.round(mins / 60);
    if (h < 24) return h + (h === 1 ? " hour ago" : " hours ago");
    var days = Math.round(h / 24);
    return days + (days === 1 ? " day ago" : " days ago");
  };
  var two = function (n) { return (n < 10 ? "0" : "") + n; };
  // "2026-11-30" for a day on this device's own clock.
  var dayKey = function (d) { return d.getFullYear() + "-" + two(d.getMonth() + 1) + "-" + two(d.getDate()); };
  var openBox = function (d) { if (d.showModal) d.showModal(); else d.setAttribute("open", ""); };
  var closeBox = function (d) { if (d.close) d.close(); else d.removeAttribute("open"); };
  // An earlier version let a GitHub token be saved on the phone. It is no longer used, so clear it out.
  store.remove("vt-github-token");

  // ---------- the small pictures on buttons and cards ----------

  var ICONS = {
    home: '<path d="M3 10.5 12 3l9 7.5V20a1 1 0 0 1-1 1h-5v-6H9v6H4a1 1 0 0 1-1-1z"/>',
    store: '<path d="M4 9.5V20a1 1 0 0 0 1 1h14a1 1 0 0 0 1-1V9.5"/><path d="M3 9l1.5-5h15L21 9a3 3 0 0 1-6 0 3 3 0 0 1-6 0 3 3 0 0 1-6 0z"/><path d="M10 21v-6h4v6"/>',
    calendar: '<rect x="3" y="5" width="18" height="16" rx="2"/><path d="M3 10h18M8 3v4M16 3v4"/>',
    tasks: '<rect x="5" y="4" width="14" height="17" rx="2"/><path d="M9 4V3h6v1M9 13l2 2 4-4"/>',
    settings: '<circle cx="12" cy="12" r="3"/><path d="M19.4 15a1.65 1.65 0 0 0 .33 1.82l.06.06a2 2 0 0 1 0 2.83 2 2 0 0 1-2.83 0l-.06-.06a1.65 1.65 0 0 0-1.82-.33 1.65 1.65 0 0 0-1 1.51V21a2 2 0 0 1-2 2 2 2 0 0 1-2-2v-.09A1.65 1.65 0 0 0 9 19.4a1.65 1.65 0 0 0-1.82.33l-.06.06a2 2 0 0 1-2.83 0 2 2 0 0 1 0-2.83l.06-.06a1.65 1.65 0 0 0 .33-1.82 1.65 1.65 0 0 0-1.51-1H3a2 2 0 0 1-2-2 2 2 0 0 1 2-2h.09A1.65 1.65 0 0 0 4.6 9a1.65 1.65 0 0 0-.33-1.82l-.06-.06a2 2 0 0 1 0-2.83 2 2 0 0 1 2.83 0l.06.06a1.65 1.65 0 0 0 1.82.33H9a1.65 1.65 0 0 0 1-1.51V3a2 2 0 0 1 2-2 2 2 0 0 1 2 2v.09a1.65 1.65 0 0 0 1 1.51 1.65 1.65 0 0 0 1.82-.33l.06-.06a2 2 0 0 1 2.83 0 2 2 0 0 1 0 2.83l-.06.06a1.65 1.65 0 0 0-.33 1.82V9a1.65 1.65 0 0 0 1.51 1H21a2 2 0 0 1 2 2 2 2 0 0 1-2 2h-.09a1.65 1.65 0 0 0-1.51 1z"/>',
    user: '<circle cx="12" cy="8" r="4"/><path d="M4 21a8 8 0 0 1 16 0"/>',
    bell: '<path d="M6 8a6 6 0 0 1 12 0c0 7 3 9 3 9H3s3-2 3-9"/><path d="M10.3 21a1.9 1.9 0 0 0 3.4 0"/>',
    refresh: '<path d="M21 12a9 9 0 1 1-2.6-6.4L21 8"/><path d="M21 3v5h-5"/>',
    menu: '<path d="M4 6h16M4 12h16M4 18h16"/>',
    clock: '<circle cx="12" cy="12" r="9"/><path d="M12 7v5l3 2"/>',
    check: '<path d="M5 12.5l4.5 4.5L19 7.5"/>',
    pause: '<path d="M9 6v12M15 6v12"/>',
    chart: '<path d="M5 20v-6M12 20V5M19 20v-10"/>',
    sync: '<path d="M4 9h15l-3.5-3.5M20 15H5l3.5 3.5"/>',
    globe: '<circle cx="12" cy="12" r="9"/><path d="M3 12h18M12 3a14 14 0 0 1 0 18M12 3a14 14 0 0 0 0 18"/>',
    phone: '<rect x="7" y="2" width="10" height="20" rx="2.5"/><path d="M11 18h2"/>',
    pound: '<path d="M17 20H7c1.6-1.5 2.2-3.2 2.2-5.2V8.5a3.8 3.8 0 0 1 7.3-1.5M6 13h8"/>',
    layers: '<path d="M12 3 3 8l9 5 9-5z"/><path d="M3 13l9 5 9-5"/>',
    percent: '<path d="M19 5 5 19"/><circle cx="7" cy="7" r="2.5"/><circle cx="17" cy="17" r="2.5"/>',
    lock: '<rect x="4" y="10" width="16" height="11" rx="2"/><path d="M8 10V7a4 4 0 0 1 8 0v3"/>',
    wallet: '<path d="M19 9V6a1 1 0 0 0-1-1H5a2 2 0 0 0 0 4h15a1 1 0 0 1 1 1v9a1 1 0 0 1-1 1H5a2 2 0 0 1-2-2V7"/><path d="M16.5 14.5h.01"/>',
    info: '<circle cx="12" cy="12" r="9"/><path d="M12 11v6M12 7.5h.01"/>',
    trend: '<path d="M3 17l6-6 4 4 8-8"/><path d="M15 7h6v6"/>',
    grow: '<path d="M12 21v-9"/><path d="M12 14c0-4-3-6.5-7.5-6.5C4.5 11.5 7.5 14 12 14z"/><path d="M12 11.5c0-3.5 2.5-5.5 6.5-5.5 0 3.5-2.5 5.5-6.5 5.5z"/>',
    chat: '<path d="M21 11.5a8.5 8.5 0 0 1-12.3 7.6L3 21l1.9-5.7A8.5 8.5 0 1 1 21 11.5z"/>',
    out: '<path d="M14 4h6v6"/><path d="M20 4l-9 9"/><path d="M18 14v5a1 1 0 0 1-1 1H5a1 1 0 0 1-1-1V7a1 1 0 0 1 1-1h5"/>'
  };
  function icon(name) {
    return '<svg class="i" viewBox="0 0 24 24" aria-hidden="true">' + (ICONS[name] || ICONS.clock) + "</svg>";
  }
  Array.prototype.forEach.call(document.querySelectorAll("[data-icon]"), function (el) {
    el.innerHTML = icon(el.getAttribute("data-icon"));
  });
  $("refresh").insertAdjacentHTML("afterbegin", icon("refresh"));
  $("open-alerts").insertAdjacentHTML("afterbegin", icon("bell"));
  $("open-menu").insertAdjacentHTML("afterbegin", icon("menu"));
  // "Open in Claude" is a plain link in index.html: it opens the project chat in the Claude app or a new tab.
  $("open-claude").insertAdjacentHTML("afterbegin", icon("chat"));

  // ---------- the standard card ----------

  // Every list in the app is drawn with the same card: a pill and a badge on the top row with the time on the
  // right, a one-line headline, and the full note underneath when the card is tapped.
  // The screen is redrawn every minute, so which cards are open is remembered here by each card's own key.
  var openCards = {};
  function isOpen(k, def) { return Object.prototype.hasOwnProperty.call(openCards, k) ? openCards[k] : !!def; }
  // Cards that fold shut (Tax & Profit, Settings) remember their state on this device.
  var folds = {};
  try { folds = JSON.parse(store.get("vt-folds")) || {}; } catch (e) { folds = {}; }
  Array.prototype.forEach.call(document.querySelectorAll("details.fold[id]"), function (el) {
    if (typeof folds[el.id] === "boolean") el.open = folds[el.id];
  });
  document.addEventListener("toggle", function (e) {
    var el = e.target;
    if (!el || !el.getAttribute) return;
    var k = el.getAttribute("data-k");
    if (k) openCards[k] = el.open;
    if (el.id && el.classList.contains("fold") && folds[el.id] !== el.open) { folds[el.id] = el.open; store.set("vt-folds", JSON.stringify(folds)); }
  }, true);
  // Only touch the page when what is drawn has really changed, so an open card or a scroll place is not lost.
  function setHtml(el, html) {
    if (!el || el.__html === html) return;
    el.__html = html;
    el.innerHTML = html;
  }
  function hash(str) {
    var h = 0;
    for (var i = 0; i < str.length; i++) h = (h * 31 + str.charCodeAt(i)) | 0;
    return (h >>> 0).toString(36);
  }
  // o: k (key), pill, pillCls, tag, tagCls, time, head, sub, extra (html inside the top part), body (html), open, cls, flat
  function fc(o) {
    var top = '<span class="fc-top">' + (o.pill ? '<span class="pill ' + (o.pillCls || "") + '">' + (o.pillHtml || "") + esc(o.pill) + "</span>" : "") +
      (o.tag ? '<span class="tag ' + (o.tagCls || "") + '">' + esc(o.tag) + "</span>" : "") +
      '<span class="fc-time">' + esc(o.time || "") + "</span></span>" +
      '<span class="fc-head">' + esc(o.head) + "</span>" + (o.sub ? '<span class="fc-sub">' + esc(o.sub) + "</span>" : "") + (o.extra || "");
    return '<details class="fc ' + (o.cls || "") + '" data-k="' + esc(o.k) + '"' + (isOpen(o.k, o.open) ? " open" : "") + "><summary>" + top +
      '</summary><div class="fc-body">' + (o.body || "") + "</div></details>";
  }
  // Text made safe, with any https address in it turned into a link.
  function linked(text) {
    return esc(text).replace(/https:\/\/[^\s<]+[^\s<.,;:)]/g, function (a) {
      return '<a href="' + a + '" target="_blank" rel="noopener noreferrer">' + a + "</a>";
    });
  }
  function firstSentence(text) {
    var m = /^(.{20,}?[.!?])(\s|$)/.exec(String(text || ""));
    return m ? m[1] : String(text || "");
  }
  var upper = function (t) { return t ? t.charAt(0).toUpperCase() + t.slice(1) : t; };

  // ---------- reading a log line ----------

  // A line of finished work is plain text such as "Life UK Coach: a new page on ... (the site now has 192 pages)".
  // This picks out which business it belongs to, what kind of work it was, a figure for the badge and a short headline.
  // Nothing is changed in the data: the full line is always shown when the card is opened.
  var CATS = { launch: "Launch", content: "Content", ops: "Ops" };
  function ventureNames() { return ((current && current.ventures) || []).map(function (v) { return v.name; }).filter(Boolean); }
  function parseLine(c) {
    var text = String(typeof c === "string" ? c : (c && c.text) || ""), time = typeof c === "string" ? "" : (c && c.time) || "";
    var names = ventureNames(), low = text.toLowerCase(), project = "", rest = text;
    var m = /^([^:]{2,40}):\s+/.exec(text), prefix = m ? m[1] : "";
    var named = names.filter(function (n) { return prefix.toLowerCase() === n.toLowerCase(); })[0];
    var mentioned = names.filter(function (n) { return low.indexOf(n.toLowerCase()) !== -1; })[0];
    if (named) { project = named; rest = text.slice(m[0].length); }
    else if (mentioned) project = mentioned;
    else if (prefix && prefix.split(/\s+/).length <= 3 && !/\d/.test(prefix)) { project = prefix; rest = text.slice(m[0].length); }
    var cat = /\b(launched|went on sale|now on sale|went live|is now live|now live at|new business|new website)\b/i.test(text) ? "launch"
      : /\b(new pages?|a page|page on|practice tests?|new guides?|new questions|calculator|checker|wording tool|site now has)\b/i.test(text) ? "content" : "ops";
    if (!project) project = /\b(email|inbox|support@)/i.test(text) ? "Email / Ops" : /\b(app|dashboard|screen)\b/i.test(text) ? "App" : cat === "launch" ? "Launch" : cat === "content" ? "Content" : "Ops";
    var pages = /site now has ([\d,]+) pages/i.exec(text) || /\(([\d,]+) pages\)/.exec(text);
    var price = /£\d[\d,]*(\.\d\d)?/.exec(text);
    var tag = pages ? pages[1] + " pages" : cat === "launch" && /stripe/i.test(text) ? "Stripe live" : price && cat !== "content" ? price[0] : CATS[cat];
    var head = upper(rest.replace(/\s*\((the )?site now has [\d,]+ pages\)\s*$/i, "").trim());
    var d = time ? new Date(time) : null;
    if (d && isNaN(d)) d = null;
    return { text: text, time: time, date: d, day: d ? dayKey(d) : "", project: project, cat: cat, tag: tag, tagCls: cat === "launch" ? "ok" : "",
      head: head, pages: pages ? Number(pages[1].replace(/,/g, "")) : null, k: "a:" + hash(time + text) };
  }
  function dayLabel(key) {
    var now = new Date(), y = new Date(now.getFullYear(), now.getMonth(), now.getDate() - 1);
    return key === dayKey(now) ? "Today" : key === dayKey(y) ? "Yesterday" : plainDay(key, true).replace(/ \d{4}$/, "");
  }
  function lineCard(p, o) {
    o = o || {};
    return fc({ k: (o.pre || "") + p.k, pill: p.project, tag: p.tag, tagCls: p.tagCls, time: p.date ? (o.withDay ? dayAndTime(p.time) : timeOf(p.time)) : "", head: p.head,
      body: "<p>" + linked(p.text) + '</p><dl class="meta">' + (p.date ? "<dt>When</dt><dd>" + esc(p.date.toLocaleString("en-GB", { weekday: "short", day: "numeric", month: "short", year: "numeric", hour: "2-digit", minute: "2-digit" })) + "</dd>" : "") +
        "<dt>Belongs to</dt><dd>" + esc(p.project) + "</dd><dt>Kind of work</dt><dd>" + CATS[p.cat] + "</dd></dl>" });
  }

  // The list of finished work on the Tasks screen: filter buttons, a search box, and back-to-back updates
  // to the same site folded into one card.
  var FILTERS = [["all", "All"], ["launch", "Launches"], ["content", "Content / Pages"], ["ops", "Comms / Ops"]];
  var feed = { filter: "all", group: store.get("vt-feed-group") !== "off", q: "", limit: 30 };
  var limits = { queue: 12, ups: 5 };
  var parsedFrom = null, parsedNames = "", parsed = [];
  function paintFeed() {
    var d = current;
    if (!d) return;
    var list = d.completed_today || [], names = ventureNames().join("|");
    if (list !== parsedFrom || names !== parsedNames) { parsed = list.map(parseLine); parsedFrom = list; parsedNames = names; }
    var counts = { all: parsed.length, launch: 0, content: 0, ops: 0 };
    parsed.forEach(function (p) { counts[p.cat]++; });
    setHtml($("feed-chips"), FILTERS.map(function (f) {
      return '<button class="chip-b" type="button" data-filter="' + f[0] + '" aria-pressed="' + (feed.filter === f[0]) + '">' + f[1] + '<span class="n">' + counts[f[0]] + "</span></button>";
    }).join("") + '<button class="chip-b sep" type="button" data-group aria-pressed="' + feed.group + '" title="Fold back-to-back updates to the same site into one card">Group similar</button>');
    var q = feed.q.trim().toLowerCase();
    var shown = parsed.filter(function (p) {
      return (feed.filter === "all" || p.cat === feed.filter) && (!q || p.text.toLowerCase().indexOf(q) !== -1 || p.project.toLowerCase().indexOf(q) !== -1);
    });
    // Fold runs of two or more page updates to the same site on the same day into one card.
    var cards = [];
    for (var i = 0; i < shown.length; i++) {
      var p = shown[i], run = [p];
      if (feed.group && !q && p.cat === "content") {
        while (i + 1 < shown.length && shown[i + 1].cat === "content" && shown[i + 1].project === p.project && shown[i + 1].day === p.day) run.push(shown[++i]);
      }
      cards.push(run);
    }
    var html = "", lastDay = null;
    cards.slice(0, feed.limit).forEach(function (run) {
      var p = run[0];
      if (p.day !== lastDay && p.day) { html += '<h3 class="day-h">' + esc(dayLabel(p.day)) + "</h3>"; }
      lastDay = p.day || lastDay;
      if (run.length === 1) { html += lineCard(p); return; }
      var withPages = run.filter(function (r) { return r.pages != null; });
      var from = withPages.length ? withPages[withPages.length - 1].pages : null, to = withPages.length ? withPages[0].pages : null;
      html += fc({ k: "g:" + p.k, cls: "group", pill: p.project, tag: run.length + " updates", time: p.date ? timeOf(run[run.length - 1].time) + " – " + timeOf(p.time) : "",
        head: (to != null && from !== to ? "Pages " + from + " → " + to + ". Newest: " : "Newest: ") + p.head,
        body: '<div class="feed">' + run.map(function (r) { return lineCard(r, { pre: "in:" }); }).join("") + "</div>" });
    });
    setHtml($("done"), html || '<p class="empty">' + (parsed.length ? "Nothing matches. Try another filter or search." : "Nothing finished yet.") + "</p>");
    $("feed-count").textContent = shown.length === parsed.length ? parsed.length + " in all" : shown.length + " of " + parsed.length;
    $("feed-more").classList.toggle("hidden", cards.length <= feed.limit);
    $("feed-more").textContent = "Show more (" + Math.max(0, cards.length - feed.limit) + " left)";
    setHtml($("done-top"), parsed.length ? parsed.slice(0, 3).map(function (x) { return lineCard(x, { pre: "top:", withDay: true }); }).join("") : '<p class="empty">Nothing finished yet.</p>');
  }
  $("feed-chips").addEventListener("click", function (e) {
    var t = e.target.closest ? e.target.closest("button") : null;
    if (!t) return;
    if (t.hasAttribute("data-group")) { feed.group = !feed.group; store.set("vt-feed-group", feed.group ? "on" : "off"); }
    else { feed.filter = t.getAttribute("data-filter"); feed.limit = 30; }
    paintFeed();
  });
  $("feed-q").addEventListener("input", function () { feed.q = this.value; feed.limit = 30; paintFeed(); });
  document.addEventListener("click", function (e) {
    var t = e.target.closest ? e.target.closest("[data-more]") : null;
    if (!t || !current) return;
    var which = t.getAttribute("data-more");
    if (which === "feed") { feed.limit += 30; paintFeed(); } else { limits[which] = 9999; paintLists(current); }
  });

  // "Up next" and "App upgrades" on the Tasks screen, as the same cards.
  function paintLists(d) {
    var q = d.queue || [];
    $("queue-count").textContent = q.length ? q.length + " lined up" : "";
    setHtml($("queue"), q.length ? q.slice(0, limits.queue).map(function (x, i) {
      var text = String(typeof x === "string" ? x : (x && x.text) || ""), rest = text, state = "Ready", cls = "ok";
      var m = /^(BLOCKED|WAITING|IN HAND)\b[^:]*:\s*/i.exec(text), w = !m && /^(?:On|From|After|By|Until) (\d{1,2} [A-Z][a-z]+)[^:]{0,24}:\s*/.exec(text);
      if (m) { rest = text.slice(m[0].length); state = /^b/i.test(m[1]) ? "Blocked" : /^w/i.test(m[1]) ? "Waiting" : "In hand"; cls = state === "Blocked" ? "warn" : state === "Waiting" ? "" : "ok"; }
      else if (w) { rest = text.slice(w[0].length); state = "From " + w[1]; cls = ""; }
      var p = parseLine(rest);
      return fc({ k: "q:" + hash(text), pill: p.project, tag: state, tagCls: cls, time: "#" + (i + 1), head: p.head,
        body: "<p>" + linked(text) + '</p><dl class="meta"><dt>Place in line</dt><dd>' + (i + 1) + " of " + q.length + "</dd><dt>Belongs to</dt><dd>" + esc(p.project) + "</dd></dl>" });
    }).join("") : '<p class="empty">Nothing queued.</p>');
    $("queue-more").classList.toggle("hidden", q.length <= limits.queue);
    $("queue-more").textContent = "Show all " + q.length;

    var ups = Array.isArray(d.appUpgrades) ? d.appUpgrades : [];
    $("upgrades-card").classList.toggle("hidden", !ups.length);
    $("ups-count").textContent = ups.length ? ups.length + " so far" : "";
    setHtml($("upgrades"), ups.slice(0, limits.ups).map(function (u) {
      var when = new Date(u.date), note = String(u.note || "");
      return fc({ k: "u:" + hash(u.date + note), pill: "App", tag: "Done", tagCls: "ok", time: isNaN(when) ? "" : when.toLocaleDateString("en-GB", { day: "numeric", month: "short" }),
        head: firstSentence(note), body: "<p>" + linked(note) + "</p>" });
    }).join(""));
    $("ups-more").classList.toggle("hidden", ups.length <= limits.ups);
    $("ups-more").textContent = "Show all " + ups.length;
  }

  // ---------- light or dark ----------

  // Dark is the usual look since 2 Dec 2026 (the same studio style as the lab's website). The button in Settings
  // goes dark → light → follow this device. A phone that had chosen a look before that day is moved to dark once.
  var themes = ["dark", "light", "auto"];
  function applyTheme(t) {
    document.documentElement.setAttribute("data-theme", t);
    $("theme").textContent = t === "auto" ? "Follows this device" : t === "light" ? "Light" : "Dark";
    // Colour the phone's status bar to match the page.
    try {
      var bg = getComputedStyle(document.documentElement).getPropertyValue("--bg").trim();
      var meta = document.querySelector('meta[name="theme-color"]');
      if (bg && meta) meta.setAttribute("content", bg);
    } catch (e) { /* the page still works without it */ }
  }
  if (!store.get("vt-studio-look")) { store.set("vt-theme", "dark"); store.set("vt-studio-look", "1"); }
  var theme = store.get("vt-theme") || "dark";
  if (themes.indexOf(theme) === -1) theme = "dark";
  applyTheme(theme);
  $("theme").addEventListener("click", function () {
    theme = themes[(themes.indexOf(theme) + 1) % themes.length];
    store.set("vt-theme", theme);
    applyTheme(theme);
    drawChart();
  });

  // ---------- moving between the six screens ----------

  // [screen, name on the phone tabs, name in the left menu, picture]
  var NAV = [
    ["home", "Home", "Dashboard", "home"],
    ["businesses", "Businesses", "Businesses", "store"],
    ["money", "Tax", "Tax &amp; Profit", "percent"],
    ["schedule", "Schedule", "Schedule", "calendar"],
    ["tasks", "Tasks", "Tasks", "tasks"],
    ["settings", "Settings", "Settings", "settings"]
  ];
  var VIEWS = NAV.map(function (n) { return n[0]; });
  var view = "home";
  $("nav-tabs").innerHTML = NAV.map(function (n) {
    return '<button type="button" data-go="' + n[0] + '">' + icon(n[3]) + "<span>" + n[1] + "</span></button>";
  }).join("");
  $("nav-side").innerHTML = NAV.map(function (n) {
    return (n[0] === "settings" ? "<hr>" : "") + '<button type="button" data-go="' + n[0] + '">' + icon(n[3]) + "<span>" + n[2] + "</span></button>";
  }).join("");

  function viewFromAddress() {
    var h = (location.hash || "").replace(/^#/, "");
    return VIEWS.indexOf(h) === -1 ? "home" : h;
  }
  function go(to, opts) {
    opts = opts || {};
    view = VIEWS.indexOf(to) === -1 ? "home" : to;
    document.body.setAttribute("data-view", view);
    Array.prototype.forEach.call(document.querySelectorAll("#nav-tabs button, #nav-side button"), function (b) {
      if (b.getAttribute("data-go") === view) b.setAttribute("aria-current", "page"); else b.removeAttribute("aria-current");
    });
    // Keep the screen name in the address, so the phone's Back button steps back through the screens.
    if (!opts.fromAddress && viewFromAddress() !== view) {
      try { location.hash = view; } catch (e) { /* the screen has still changed */ }
    }
    if (view === "home") drawChart();
    if (view === "schedule") paintSchedule();
    var target = opts.scroll ? $(opts.scroll) : null;
    if (target && target.scrollIntoView) target.scrollIntoView({ block: "start" });
    else window.scrollTo(0, 0);
  }
  window.addEventListener("hashchange", function () {
    if (viewFromAddress() !== view) go(viewFromAddress(), { fromAddress: true });
  });

  // One listener for every button that opens a screen, a pop-up, or presses another button for you.
  document.addEventListener("click", function (e) {
    var t = e.target.closest ? e.target.closest("[data-go],[data-press],[data-open]") : null;
    if (!t) return;
    // A choice made inside the menu or the alerts list closes that pop-up first.
    var box = t.closest("dialog");
    if (box && (box.id === "menu" || box.id === "alerts-box")) closeBox(box);
    if (t.hasAttribute("data-go")) go(t.getAttribute("data-go"), { scroll: t.getAttribute("data-scroll") });
    else if (t.hasAttribute("data-press")) { var b = $(t.getAttribute("data-press")); if (b) b.click(); }
    else { var d = $(t.getAttribute("data-open")); if (d) openBox(d); }
  });
  $("close-menu").addEventListener("click", function () { closeBox($("menu")); });
  $("open-alerts").addEventListener("click", function () { paintAlerts(); openBox($("alerts-box")); });
  $("close-alerts").addEventListener("click", function () { closeBox($("alerts-box")); });

  // ---------- drawing ----------

  function newestChange(d) {
    var a = d && d.last_updated, b = d && d.sales && d.sales.last_updated;
    if (a && b) return new Date(b) > new Date(a) ? b : a;
    return a || b || "";
  }

  function paintStatus() {
    var badge = $("sync");
    var synced = Number(store.get(SYNCED_KEY)) || 0;
    if (syncState === "checking") {
      badge.className = "badge checking";
      badge.textContent = "Checking for new figures…";
    } else if (syncState === "ok") {
      badge.className = "badge";
      badge.textContent = "Last synced " + ago(synced);
    } else {
      badge.className = "badge offline";
      badge.textContent = synced ? "Offline · last synced " + ago(synced) : "Offline · not synced yet";
    }
    var when = newestChange(current);
    if (current) {
      $("updated").textContent = (when ? "Last updated " + ago(when) : "") +
        (syncState === "offline" ? " · showing the copy saved on this device" : "");
    } else if (syncState === "offline") {
      $("updated").textContent = "Can't reach the internet right now.";
    }
  }

  // The quiet line at the top of the lock screen: today's date and when this device last fetched the figures.
  function paintLockStat() {
    var el = $("lock-stat"), synced = Number(store.get(SYNCED_KEY)) || 0;
    if (!el) return;
    var day = new Date().toLocaleDateString("en-GB", { weekday: "short", day: "numeric", month: "short" });
    // A narrow phone has room for one of the two: the last sync if there is one, the date if not.
    el.innerHTML = synced ? '<span class="lock-day">' + esc(day) + " · </span>Synced " + esc(ago(synced)) : esc(day);
  }
  paintLockStat();
  setInterval(paintLockStat, 30000);

  // A ring that fills up. "part" is from 0 (empty) to 1 (full).
  function ringSvg(part, colour) {
    var r = 52, round = 2 * Math.PI * r;
    part = Math.max(0, Math.min(1, Number(part) || 0));
    return '<svg viewBox="0 0 120 120" aria-hidden="true"><circle class="track" cx="60" cy="60" r="' + r + '" fill="none" stroke="var(--line)" stroke-width="10"/>' +
      '<circle class="bar" cx="60" cy="60" r="' + r + '" fill="none" stroke="' + (colour || "var(--brand)") + '" stroke-width="10" stroke-linecap="round" ' +
      'stroke-dasharray="' + round.toFixed(1) + '" stroke-dashoffset="' + (round * (1 - part)).toFixed(1) + '"/></svg>';
  }

  // Total profit for each of the last few days, oldest first. It only uses confirmed figures:
  // "profit_history" in data.json holds the total at the end of each day, and today is the live total.
  // A day with no entry carries the last known total forward. Before the first entry the total was £0.
  function profitSeries(d, days) {
    var history = (Array.isArray(d.profit_history) ? d.profit_history : []).filter(function (h) {
      return h && /^\d{4}-\d{2}-\d{2}$/.test(h.date) && isFinite(Number(h.profit_gbp));
    }).sort(function (a, b) { return a.date < b.date ? -1 : a.date > b.date ? 1 : 0; });
    var out = [], now = new Date();
    for (var i = days - 1; i >= 0; i--) {
      var day = new Date(now.getFullYear(), now.getMonth(), now.getDate() - i);
      var key = dayKey(day), value = 0;
      history.forEach(function (h) { if (h.date <= key) value = Number(h.profit_gbp); });
      if (i === 0) value = Number(d.total_profit_gbp) || 0;
      out.push({ day: day, value: value });
    }
    return out;
  }

  // The green line chart on the navy card. Drawn to fit the card, so it is redrawn when the window changes size.
  function drawChart() {
    var box = $("chart");
    if (!current || !box) return;
    var points = profitSeries(current, 7);
    var W = Math.max(260, Math.round(box.clientWidth || 320));
    var H = W > 520 ? 200 : 150;
    var left = 12, right = 12, top = 16, bottom = 26;
    var values = points.map(function (p) { return p.value; });
    var low = Math.min(0, Math.min.apply(null, values)), high = Math.max.apply(null, values);
    var span = (high - low) || 1;
    var x = function (i) { return left + (W - left - right) * i / (points.length - 1); };
    var y = function (v) { return top + (H - top - bottom) * (1 - (v - low) / span); };
    var floor = H - bottom;
    var svg = '<svg viewBox="0 0 ' + W + " " + H + '" width="' + W + '" height="' + H + '">' +
      '<defs><linearGradient id="chart-fill" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#2fc98e" stop-opacity=".55"/>' +
      '<stop offset="1" stop-color="#2fc98e" stop-opacity="0"/></linearGradient></defs>';
    for (var g = 0; g <= 3; g++) {
      var gy = top + (H - top - bottom) * g / 3;
      svg += '<line x1="' + left + '" x2="' + (W - right) + '" y1="' + gy.toFixed(1) + '" y2="' + gy.toFixed(1) + '" stroke="#fff" stroke-opacity=".13"/>';
    }
    points.forEach(function (p, i) {
      svg += '<line x1="' + x(i).toFixed(1) + '" x2="' + x(i).toFixed(1) + '" y1="' + top + '" y2="' + floor + '" stroke="#fff" stroke-opacity=".13"/>';
    });
    var line = points.map(function (p, i) { return (i ? "L" : "M") + x(i).toFixed(1) + " " + y(p.value).toFixed(1); }).join(" ");
    svg += '<path d="' + line + " L" + x(points.length - 1).toFixed(1) + " " + floor + " L" + x(0).toFixed(1) + " " + floor + ' Z" fill="url(#chart-fill)"/>' +
      '<path d="' + line + '" fill="none" stroke="#2fc98e" stroke-width="3.5" stroke-linecap="round" stroke-linejoin="round"/>';
    points.forEach(function (p, i) {
      var label = i === points.length - 1 ? "Today" : p.day.toLocaleDateString("en-GB", { weekday: "short" });
      var full = p.day.toLocaleDateString("en-GB", { weekday: "long", day: "numeric", month: "long" });
      svg += '<circle cx="' + x(i).toFixed(1) + '" cy="' + y(p.value).toFixed(1) + '" r="5" fill="#232b4f" stroke="#fff" stroke-width="2.5"><title>' +
        esc(full + ": " + money(p.value)) + "</title></circle>" +
        '<text x="' + x(i).toFixed(1) + '" y="' + (H - 6) + '" text-anchor="' + (i === 0 ? "start" : i === points.length - 1 ? "end" : "middle") + '"' +
        (i === 0 ? ' dx="-6"' : i === points.length - 1 ? ' dx="6"' : "") + ">" + esc(label) + "</text>";
    });
    box.innerHTML = svg + "</svg>";

    var first = values[0], last = values[values.length - 1], change = last - first;
    var sign = change < 0 ? "−" : "+";
    $("growth").innerHTML = first > 0 && change !== 0
      ? "Growth <b>" + sign + Math.abs(change / first * 100).toFixed(1) + "%</b>"
      : "Last 7 days <b>" + sign + esc(money(Math.abs(change))) + "</b>";
    $("hero-note").textContent = last > 0
      ? "Confirmed money only. Shop sales are shown separately until the money is confirmed."
      : last < 0 ? "Confirmed money only. More has been spent than earned so far."
        : "Confirmed money only. Nothing has been earned yet.";
  }
  var resizeTimer = null;
  window.addEventListener("resize", function () {
    clearTimeout(resizeTimer);
    resizeTimer = setTimeout(function () { if (view === "home") drawChart(); }, 150);
  });

  // ---------- the scheduled tasks ----------

  // How far the clocks in a place (for example "Europe/London") are ahead of world time at a given moment.
  function zoneAhead(date, zone) {
    try {
      var p = {};
      new Intl.DateTimeFormat("en-GB", { timeZone: zone, hourCycle: "h23", year: "numeric", month: "numeric", day: "numeric",
        hour: "numeric", minute: "numeric", second: "numeric" }).formatToParts(date).forEach(function (x) { p[x.type] = Number(x.value); });
      return Date.UTC(p.year, p.month - 1, p.day, p.hour % 24, p.minute, p.second) - Math.floor(date.getTime() / 1000) * 1000;
    } catch (e) { return 0; }
  }
  function taskLength(t) {
    if (t.repeats === "minutes") return (Number(t.every) || 60) * 60000;
    if (t.repeats === "hour") return 3600000;
    if (t.repeats === "week") return 7 * 86400000;
    return 86400000;
  }
  // When a task from "schedule" in data.json will next start, worked out from its real timetable.
  function nextRun(t, now) {
    var ms = now.getTime(), minute = (Number(t.minute) || 0) * 60000;
    if (t.repeats === "minutes") {
      var step = taskLength(t), shift = (Number(t.offset) || 0) * 60000;
      return (Math.floor((ms - shift) / step) + 1) * step + shift;
    }
    if (t.repeats === "hour") {
      var slot = Math.floor(ms / 3600000) * 3600000 + minute;
      return slot > ms ? slot : slot + 3600000;
    }
    // Once a day or once a week, at a clock time in one place.
    var zone = t.timezone || "Europe/London";
    var there = new Date(ms + zoneAhead(now, zone));
    for (var i = 0; i < 9; i++) {
      var wall = Date.UTC(there.getUTCFullYear(), there.getUTCMonth(), there.getUTCDate() + i, Number(t.hour) || 0, Number(t.minute) || 0);
      if (t.repeats === "week" && new Date(wall).getUTCDay() !== Number(t.weekday)) continue;
      var guess = wall - zoneAhead(new Date(wall - zoneAhead(now, zone)), zone);
      if (guess > ms) return guess;
    }
    return null;
  }
  function whenLabel(ms) {
    var d = new Date(ms), now = new Date();
    var tomorrow = new Date(now.getFullYear(), now.getMonth(), now.getDate() + 1);
    var day = dayKey(d) === dayKey(now) ? "Today" : dayKey(d) === dayKey(tomorrow) ? "Tomorrow" : d.toLocaleDateString("en-GB", { weekday: "long" });
    return day + ", " + timeOf(ms);
  }
  function waitText(ms) {
    var mins = Math.max(1, Math.ceil(ms / 60000));
    if (mins < 60) return mins + " min";
    if (mins < 1440) {
      var h = Math.floor(mins / 60), m = mins % 60;
      return m ? h + "h " + two(m) + "m" : h + (h === 1 ? " hour" : " hours");
    }
    var days = Math.round(mins / 1440);
    return days + (days === 1 ? " day" : " days");
  }

  function paintSchedule() {
    var grid = $("schedule-grid");
    if (!current || !grid) return;
    var tasks = Array.isArray(current.schedule) ? current.schedule : [];
    if (!tasks.length) {
      grid.innerHTML = '<section class="card"><p class="empty">No scheduled tasks are listed yet.</p></section>';
      return;
    }
    var now = new Date();
    setHtml(grid, tasks.map(function (t) {
      var on = t.on !== false;
      var next = on ? nextRun(t, now) : null;
      var left = next ? next - now.getTime() : 0;
      var part = next ? Math.max(0, Math.min(1, 1 - left / taskLength(t))) : 0;
      var opens = String(t.opens || "tasks").split("#");
      return fc({ k: "s:" + (t.id || t.name), pill: on ? "Active" : "Paused", pillCls: on ? "live" : "paused",
        tag: next ? "in " + waitText(left) : "", time: next ? whenLabel(next) : "Not due to run", head: t.name, sub: t.when || "",
        extra: '<span class="bar-s" role="img" aria-label="' + (next ? esc(waitText(left)) + " until the next run" : "Switched off") + '"><i style="width:' + (part * 100).toFixed(1) + '%"></i></span>',
        body: "<p>" + esc(t.what || "") + '</p><dl class="meta"><dt>Next run</dt><dd>' + (next ? esc(whenLabel(next)) + " (in " + esc(waitText(left)) + ")" : "Switched off") + "</dd>" +
          "<dt>How often</dt><dd>" + esc(t.when || "") + "</dd>" + (t.where ? "<dt>Runs</dt><dd>" + esc(t.where) + "</dd>" : "") + "</dl>" +
          '<button class="navbtn" type="button" data-go="' + esc(opens[0]) + '"' + (opens[1] ? ' data-scroll="' + esc(opens[1]) + '"' : "") + ">" +
          esc(t.button || "See today's work") + "</button>" });
    }).join(""));
  }

  // ---------- Tax & Profit ----------

  // "2026-11-30" as "30 Nov 2026", with no clock or time zone involved.
  function plainDay(s, long) {
    var m = /^(\d{4})-(\d{2})-(\d{2})$/.exec(String(s || ""));
    if (!m) return "";
    return new Date(Number(m[1]), Number(m[2]) - 1, Number(m[3])).toLocaleDateString("en-GB", { day: "numeric", month: long ? "long" : "short", year: "numeric" });
  }
  // "Day by day" on a business card: what each of the last 7 days brought, worked out as the rise from
  // one day line to the next (page_views.by_day, kept by tools/page-views.mjs). The lines hold running
  // totals at the last count of each day, so this is a rough guide. Pages opened and buttons pressed,
  // never people or sales. The oldest line has nothing before it, so it is shown as the starting line.
  function dayByDayHtml(x) {
    var days = (x.page_views && Array.isArray(x.page_views.by_day)) ? x.page_views.by_day.filter(function (d) {
      return d && plainDay(d.date) && isFinite(Number(d.total));
    }) : [];
    if (!days.length) return "";
    var rise = function (now, before, key) {
      if (now[key] == null) return null;
      return Math.max(0, Number(now[key]) - Number(before && before[key] != null ? before[key] : 0));
    };
    var count = function (n, one, many) { return "<b>" + esc(n.toLocaleString("en-GB")) + "</b> " + (n === 1 ? one : many); };
    var rows = [];
    for (var i = days.length - 1; i >= 0 && rows.length < 7; i--) {
      var d = days[i], prev = days[i - 1], first = !prev, bits = [];
      var base = first ? {} : prev;
      bits.push(count(rise(d, base, "total"), "page opened", "pages opened") + (first ? " so far" : ""));
      var sp = rise(d, base, "sales_page"), sm = rise(d, base, "sample"), by = rise(d, base, "buy");
      if (sp != null) bits.push(count(sp, "on the sales page", "on the sales page"));
      if (sm != null) bits.push(count(sm, "free sample", "free samples"));
      if (by != null) bits.push(count(by, "buy button press", "buy button presses"));
      rows.push('<li><span class="day">' + esc(plainDay(d.date).replace(/ \d{4}$/, "")) + (first ? " (start)" : "") + "</span><span>" + bits.join(", ") + "</span></li>");
    }
    return '<details class="days"><summary>Day by day</summary><ul>' + rows.join("") +
      '</ul><p>What each day added, counted three times a day. Pages opened and buttons pressed, not people and not sales.</p></details>';
  }
  // "−£12.50" for a loss, "£12.50" otherwise.
  function signed(n) { n = Number(n || 0); return (n < 0 ? "−" : "") + money(Math.abs(n)); }

  function yearHtml(y) {
    var tax = Number(y.tax_estimate_gbp) || 0, paid = Number(y.tax_paid_gbp) || 0;
    var html = '<div class="row3 fit" style="margin-top:0"><div><b>' + esc(money(y.money_in_gbp)) + "</b>Money in</div><div><b>" + esc(money(y.money_out_gbp)) +
      "</b>Money out</div><div><b>" + esc(signed(y.profit_gbp)) + "</b>" + (Number(y.profit_gbp) < 0 ? "Loss" : "Profit") + "</div></div>" +
      '<div class="acc"><span>Estimated tax on this profit</span><b>' + esc(money(tax)) + "</b></div>";
    if (paid > 0) html += '<div class="acc"><span>Tax already paid</span><b>' + esc(money(paid)) + "</b></div>";
    html += '<div class="acc"><span>Still to set aside</span><b>' + esc(money(y.tax_pot_gbp)) + "</b></div>";
    return html;
  }

  // Lab capital (owner's cash injection, 30 Nov 2026): the owner's own money put in for the lab to spend on the
  // businesses. It is not a sale, so it is shown apart from profit, the tax pot and the growth budget.
  function paintCapital(c) {
    c = c && typeof c === "object" ? c : {};
    var putIn = Number(c.put_in_gbp) || 0, spent = Number(c.spent_gbp) || 0, left = Number(c.left_gbp) || 0;
    var reserve = Number(c.reserve_gbp) || 0, toUse = Number(c.to_use_gbp) || 0;
    var has = putIn > 0;
    ["capital-pot-card", "capital-plan-card", "capital-log-card", "home-capital-row"].forEach(function (id) { $(id).classList.toggle("hidden", !has); });
    if (!has) return;
    $("home-capital").textContent = money(left);
    $("capital-pot").textContent = money(left);
    var first = Array.isArray(c.put_in) && c.put_in.length ? c.put_in[c.put_in.length - 1] : null;
    $("capital-sub").textContent = "Your own money, put in" + (first && c.put_in.length === 1 ? " on " + plainDay(first.date, true) : "") +
      " for the lab to spend on the businesses. It is not a sale, so it is never counted as profit and it is not taxed. Nothing is bought until you have paid for it yourself." +
      // Profit put back (owner's rule, 30 Nov 2026): a share of total profit is added to the lab capital.
      (Number(c.reinvest_percent) > 0 ? " Your rule: " + Number(c.reinvest_percent) + "p of every £1 of profit is added to it. Added from profit so far: " + money(Number(c.reinvested_gbp) || 0) + "." : "");
    $("capital-three").innerHTML = "<span>Put in<b>" + esc(money(putIn)) + "</b></span><span>Spent so far<b>" + esc(money(spent)) + "</b></span>" +
      "<span>Kept in reserve<b>" + esc(money(reserve)) + "</b></span>";
    var pots = Array.isArray(c.pots) ? c.pots : [];
    $("capital-plan-date").textContent = c.plan_updated ? "Set " + plainDay(c.plan_updated) : "";
    $("capital-plan").innerHTML = (pots.length ? pots.map(function (p) {
      var planned = Number(p.planned_gbp) || 0, potSpent = Number(p.spent_gbp) || 0;
      var used = planned > 0 ? Math.min(100, potSpent / planned * 100).toFixed(1) : "0";
      return '<div class="cap-pot"><div class="top"><span>' + esc(p.name) + "</span><b>" + esc(money(planned)) + "</b></div>" +
        '<div class="bar" role="img" aria-label="' + esc(money(potSpent)) + " spent of " + esc(money(planned)) + '"><i style="width:' + used + '%"></i></div>' +
        '<p><b>' + esc(money(potSpent)) + " spent, " + esc(money(p.left_gbp)) + " left.</b>" + (p.status ? " " + esc(p.status) : "") + "</p>" +
        "<p><b>Why:</b> " + esc(p.why || "") + "</p>" +
        (p.measure ? "<p><b>How it is judged:</b> " + esc(p.measure) + "</p>" : "") + "</div>";
    }).join("") : '<p class="empty">No plan has been set for the capital yet.</p>') +
      (Number(c.not_planned_gbp) > 0 ? '<p class="sales-note">' + esc(money(c.not_planned_gbp)) + " of the capital is not in any part of the plan yet.</p>" : "") +
      '<ul class="year-lines"><li>' + esc(money(toUse)) + " is planned for use and " + esc(money(reserve)) + " is kept in reserve.</li>" +
      "<li>Each thing bought is a business cost, so it lowers the profit. The capital itself is never counted as money in.</li>" +
      "<li>This is separate from the growth budget, which is 10p of every £1 the businesses earn.</li></ul>";
    var rows = Array.isArray(c.log) ? c.log : [], total = Number(c.items) || rows.length;
    $("capital-count").textContent = total ? total + (total === 1 ? " line" : " lines") : "";
    $("capital-log").innerHTML = rows.length ? rows.map(function (r) {
      return '<li><span class="sign' + (r.refund ? " in" : "") + '">' + (r.refund ? "+" : "−") + '</span><span class="what">' + esc(r.what) +
        '<span class="sub">' + esc((r.refund ? "Money back · " : "") + (r.name || r.venture || "")) + " · " + esc(plainDay(r.date)) + "</span>" +
        '<span class="why"><b>Why:</b> ' + esc(r.why || "") + "</span></span>" +
        '<span class="amt' + (r.refund ? " in" : "") + '">' + (r.refund ? "+" : "−") + esc(money(r.amount_gbp)) + "</span></li>";
    }).join("") + (total > rows.length ? '<li class="empty">Showing the newest ' + rows.length + " of " + total + " lines.</li>" : "")
      : '<li class="empty">Nothing has been spent from the lab capital. Each thing bought will be listed here with the reason for it.</li>';
  }

  function paintMoney(d) {
    var m = d.money && typeof d.money === "object" ? d.money : null;
    $("money-card").classList.toggle("hidden", !m);
    if (!m) {
      $("tax-pot").textContent = $("safe").textContent = $("grow-pot").textContent = "–";
      $("tax-pot-sub").textContent = $("safe-sub").textContent =
        $("grow-sub").textContent = $("grow-rate").textContent = $("grow-count").textContent = "";
      $("split-body").innerHTML = $("year-body").innerHTML = $("money-by").innerHTML = $("grow-body").innerHTML =
        '<p class="empty">The tax and profit figures have not been worked out yet.</p>';
      $("ledger").innerHTML = $("grow-log").innerHTML = '<li class="empty">Nothing to show yet.</li>';
      $("assume").innerHTML = "";
      $("year-dates").textContent = $("ledger-count").textContent = "";
      $("years-card").classList.add("hidden");
      paintCapital(null);
      return;
    }
    paintCapital(m.capital);
    var pot = Number(m.tax_pot_gbp) || 0, safe = Number(m.safe_to_spend_gbp) || 0, profit = Number(m.profit_gbp) || 0;
    var pct = Number(m.pot_percent) || 0;
    // The growth budget (owner's rule, 30 Nov 2026): a share of all money received, worked out before costs,
    // and tax. It is the most the lab may spend on growing the businesses. "growLeft" is what is unspent.
    var g = m.growth && typeof m.growth === "object" ? m.growth : {};
    var growPct = Number(g.percent) || 0, growIn = Number(g.gross_revenue_gbp) || 0, growUnlocked = Number(g.unlocked_gbp) || 0;
    var growSpent = Number(g.spent_gbp) || 0, growLeft = Number(g.left_gbp) || 0;
    $("home-grow").textContent = money(growLeft);
    $("grow-pot").textContent = money(growLeft);
    $("grow-sub").textContent = growLeft > 0
      ? "Kept for growing the businesses. It is " + growPct + "p of every £1 received, before tax."
      : growUnlocked > 0 ? "All of the growth budget so far has been spent. More unlocks as money comes in."
        : "Nothing to spend yet. When money comes in, " + growPct + "p of every £1 received unlocks here.";
    $("grow-rate").textContent = growPct + "% of money in, before tax";
    $("grow-body").innerHTML =
      '<div class="acc"><span>All money received so far</span><b>' + esc(money(growIn)) + "</b></div>" +
      '<div class="acc"><span>' + growPct + "% of that unlocked for growth</span><b>" + esc(money(growUnlocked)) + "</b></div>" +
      '<div class="acc"><span>Spent so far</span><b>' + esc(money(growSpent)) + "</b></div>" +
      '<div class="acc"><span>Left to spend</span><b>' + esc(money(growLeft)) + "</b></div>" +
      '<ul class="year-lines"><li>This is worked out on all money received, <b>before costs and before tax</b>.</li>' +
      "<li>It is the most that can be spent on growing the businesses. Everything bought with it is listed with the reason.</li>" +
      "<li>Each thing bought is a business cost, so it lowers the profit and the tax pot with it.</li>" +
      (growIn > 0 ? "" : "<li>Until money comes in, nothing is spent at all.</li>") + "</ul>";
    var growRows = Array.isArray(g.log) ? g.log : [], growTotal = Number(g.items) || growRows.length;
    $("grow-count").textContent = growTotal ? growTotal + (growTotal === 1 ? " line" : " lines") : "";
    $("grow-log").innerHTML = growRows.length ? growRows.map(function (r) {
      return '<li><span class="sign' + (r.refund ? " in" : "") + '">' + (r.refund ? "+" : "−") + '</span><span class="what">' + esc(r.what) +
        '<span class="sub">' + esc((r.refund ? "Money back · " : "") + (r.name || r.venture || "")) + " · " + esc(plainDay(r.date)) + "</span>" +
        '<span class="why"><b>Why:</b> ' + esc(r.why || "") + "</span></span>" +
        '<span class="amt' + (r.refund ? " in" : "") + '">' + (r.refund ? "+" : "−") + esc(money(r.amount_gbp)) + "</span></li>";
    }).join("") + (growTotal > growRows.length ? '<li class="empty">Showing the newest ' + growRows.length + " of " + growTotal + " lines.</li>" : "")
      : '<li class="empty">Nothing has been spent from the growth budget. Each thing bought will be listed here with the reason for it.</li>';
    $("home-pot").textContent = money(pot);
    $("home-safe").textContent = money(safe);
    $("tax-pot").textContent = money(pot);
    $("safe").textContent = money(safe);
    $("tax-pot-sub").textContent = pot > 0
      ? "Keep this back for HMRC. It is " + pct + "p of every £1 of profit."
      : profit > 0 ? "Nothing more to set aside right now."
        : "Nothing to set aside yet. When profit comes in, " + pct + "p of every £1 goes here.";
    $("safe-sub").textContent = safe > 0
      ? "What is left of the profit after the tax pot and the growth budget."
      : profit < 0 ? "More has been spent than earned so far (" + signed(profit) + "), so nothing is safe to spend."
        : "Nothing has been earned yet.";
    if (m.note) $("tax-note-text").textContent = m.note;

    // The bar that splits confirmed profit into the tax pot, tax already paid, and what is safe to spend.
    var paid = Number(m.tax_paid_gbp) || 0, whole = pot + paid + growLeft + safe;
    var part = function (n) { return (n / whole * 100).toFixed(1); };
    $("split-body").innerHTML =
      '<div class="acc"><span>Money in</span><b>' + esc(money(m.money_in_gbp)) + "</b></div>" +
      '<div class="acc"><span>Money out</span><b>' + esc(money(m.money_out_gbp)) + "</b></div>" +
      '<div class="acc"><span>' + (profit < 0 ? "Loss so far" : "Confirmed profit") + "</span><b>" + esc(signed(profit)) + "</b></div>" +
      (whole > 0
        ? '<div class="split" style="margin-top:14px" role="img" aria-label="Tax ' + esc(money(pot + paid)) +
          ", growth budget left " + esc(money(growLeft)) + ", safe to spend " + esc(money(safe)) + '">' +
          '<i class="t" style="width:' + part(pot + paid) + '%"></i><i class="g" style="width:' + part(growLeft) + '%"></i><i class="s" style="width:' + part(safe) + '%"></i></div>' +
          '<div class="legend"><span class="t">Tax' + (paid > 0 ? " (pot and already paid) " : " pot ") + esc(money(pot + paid)) + "</span>" +
          '<span class="g">Growth budget left ' + esc(money(growLeft)) + "</span>" +
          "<span>Safe to spend " + esc(money(safe)) + "</span></div>"
        : '<p class="sales-note">No profit to split yet. As soon as money is confirmed, this shows how much of it is tax pot, how much is growth budget and how much is safe to spend.</p>');

    var y = m.tax_year || {};
    $("year-dates").textContent = y.starts ? plainDay(y.starts) + " to " + plainDay(y.ends) : "";
    var lines = [];
    if (y.over_trading_allowance) {
      lines.push("Money in has passed <b>£1,000</b> in this tax year. HMRC must be told by <b>" + esc(plainDay(y.tell_hmrc_by, true)) +
        "</b>, unless you already send a tax return.");
    } else {
      lines.push("Money in is under <b>£1,000</b> in this tax year. If all of your self-employed income together stays at £1,000 or less, there may be no tax to pay on it. The pot is kept anyway, to be safe.");
    }
    if (y.pay_by) lines.push("The tax return and the payment for this tax year are due by <b>" + esc(plainDay(y.pay_by, true)) + "</b>.");
    if (m.rates_need_checking) lines.push("A new tax year has started. The rates are being checked again.");
    $("year-body").innerHTML = yearHtml(y) + '<ul class="year-lines">' + lines.map(function (l) { return "<li>" + l + "</li>"; }).join("") + "</ul>";

    var rows = Array.isArray(m.recent) ? m.recent : [];
    var total = Number(m.entries) || rows.length;
    $("ledger-count").textContent = total ? total + (total === 1 ? " line" : " lines") : "";
    $("ledger").innerHTML = rows.length ? rows.map(function (r) {
      var isCap = r.type === "capital_in", isIn = r.type === "in" || isCap, isTax = r.type === "tax_paid", isInvest = r.type === "invested";
      return '<li><span class="sign' + (isIn ? " in" : "") + '">' + (isIn ? "+" : "−") + '</span><span class="what">' + (r.growth ? '<span class="tag-grow">Growth budget</span>' : "") +
        (r.capital || isCap ? '<span class="tag-cap">Lab capital</span>' : "") + esc(r.what) +
        '<span class="sub">' + esc(isTax ? "Tax paid to HMRC" : isInvest ? "Moved into investments" : isCap ? "Your own money put in. Not a sale and not profit" : r.name || r.venture || "") + " · " + esc(plainDay(r.date)) + "</span></span>" +
        '<span class="amt' + (isIn ? " in" : "") + '">' + (isIn ? "+" : "−") + esc(money(r.amount_gbp)) + "</span></li>";
    }).join("") + (total > rows.length ? '<li class="empty">Showing the newest ' + rows.length + " of " + total + " lines.</li>" : "")
      : '<li class="empty">No money has come in or gone out yet. Every pound will be listed here on the day it is confirmed.</li>';

    var by = Array.isArray(m.by_business) ? m.by_business : [];
    $("money-by").innerHTML = by.length ? by.map(function (b) {
      return '<div class="acc"><span>' + esc(b.name) + '<br><span class="sub">In ' + esc(money(b.money_in_gbp)) + " · Out " + esc(money(b.money_out_gbp)) +
        "</span></span><b>" + esc(signed(b.profit_gbp)) + "</b></div>";
    }).join("") : '<p class="empty">No businesses yet.</p>';

    var earlier = Array.isArray(m.earlier_years) ? m.earlier_years : [];
    $("years-card").classList.toggle("hidden", !earlier.length);
    $("years-body").innerHTML = earlier.map(function (e) {
      return '<div class="sales-sub" style="margin-top:6px">' + esc(plainDay(e.starts)) + " to " + esc(plainDay(e.ends)) + "</div>" + yearHtml(e) +
        (Number(e.tax_pot_gbp) > 0 && e.pay_by ? '<p class="sales-note">Due to HMRC by ' + esc(plainDay(e.pay_by, true)) + ".</p>" : "");
    }).join("");

    $("assume").innerHTML = (Array.isArray(m.assumptions) ? m.assumptions : []).map(function (a) { return "<li>" + esc(a) + "</li>"; }).join("");
  }

  function salesHtml(s) {
    var cur = s.currency || "GBP";
    var shops = s.platforms || [];
    var active = shops.filter(function (p) { return p.status === "connected" || p.status === "problem"; });
    if (!active.length) {
      var waiting = shops.filter(function (p) { return p.venture; }).map(function (p) { return p.venture; });
      if (waiting.length) {
        return '<p class="empty">' + esc(waiting.join(" and ")) + (waiting.length > 1 ? " each have" : " has") +
          " a shop, but the 15-minute sales check cannot read " + (waiting.length > 1 ? "them" : "it") +
          " yet. It needs a read-only key saved for each shop. Until then the lab looks in the shop by hand, and any sale is reported in the changelog.</p>";
      }
      return '<p class="empty">None of the businesses built here has a shop yet, so there are no sales to show. Only shops that belong to these businesses are counted.</p>';
    }
    var cell = function (label, p) {
      p = p || {};
      return "<div><b>" + esc(cash(p.total, cur)) + "</b>" + label + "<br>" + esc(orders(p.orders)) + "</div>";
    };
    var html = '<div class="row3" style="margin-top:0">' + cell("Today", s.today) + cell("Last 7 days", s.last_7_days) +
      cell("Last 30 days", s.last_30_days) + "</div>";

    var others = (s.other_currencies || []).map(function (o) {
      return esc(cash(o.total, o.currency)) + " from " + esc(orders(o.orders));
    });
    if (others.length) {
      html += '<p class="sales-note">Also taken in the last 30 days in other currencies, not added to the totals above: ' + others.join(", ") + ".</p>";
    }

    html += shops.map(function (p) {
      var label = p.status === "connected" ? "Connected" : p.status === "problem" ? "Needs attention" : "Not set up yet";
      return '<div class="acc"><span>' + esc(p.name) + (p.venture ? ' <span class="sub">· ' + esc(p.venture) + "</span>" : "") +
        '</span><span class="' + (p.status === "connected" ? "ok" : p.status === "problem" ? "no" : "sub") + '">' + label + "</span></div>" +
        (p.note ? '<p class="sales-note" style="margin-top:0">' + esc(p.note) + "</p>" : "");
    }).join("");

    var recent = s.recent || [];
    if (recent.length) {
      html += '<div class="sales-sub">Latest sales</div><ul class="list">' + recent.map(function (r) {
        return '<li><span class="amount">' + esc(cash(r.amount, r.currency)) + '</span><span class="sub">' + esc(r.platform) +
          (r.venture ? " · " + esc(r.venture) : "") + '</span><span class="time">' + esc(dayAndTime(r.time)) + "</span></li>";
      }).join("") + "</ul>";
    }
    html += '<p class="sales-note">Shops are checked every 15 minutes.' +
      (s.last_updated ? " These figures last changed " + esc(ago(s.last_updated)) + "." : "") + "</p>";
    return html;
  }

  // The fold-out Venture Guide on a business card, with its "Download Printable Guide" button.
  function guideHtml(x) {
    if (!Guide || !Guide.hasGuide(x)) return "";
    var id = Guide.idOf(x);
    var updated = Guide.updatedText(x.playbook);
    // In a browser the printable page opens in a new tab and goes straight to the print screen.
    // The Android app cannot print, so there the button hands the page to the phone's browser.
    var link = guideInApp
      ? '<a class="navbtn guide-dl" href="' + esc(Guide.pageUrl(id, { browser: true, print: true })) + '">'
      : '<a class="navbtn guide-dl" href="' + esc(Guide.pageUrl(id, { print: true })) + '" target="_blank" rel="noopener">';
    return '<details class="guide" data-guide="' + esc(id) + '"' + (openGuides[id] ? " open" : "") + ">" +
      "<summary><span>Venture Guide</span></summary>" +
      '<div class="guide-body">' + Guide.sectionsHtml(x.playbook, false) +
      link + "Download Printable Guide</a>" +
      '<p class="sales-note">' + (guideInApp
        ? "Opens a clean copy in your phone's browser. Choose \"Save as PDF\" there to keep it on your phone."
        : "Opens a clean copy and the print screen. Choose \"Save as PDF\" to keep it on your phone.") +
      (updated ? " Guide last updated " + esc(updated) + "." : "") + "</p></div></details>";
  }

  // A small tag on a business card saying whether its website is opening. Checked about once an hour.
  function siteTag(x) {
    var h = Profiles ? Profiles.health() : null;
    var site = h && h.sites && Guide ? h.sites[Guide.idOf(x)] : null;
    if (!site) return "";
    if (site.status === "offline") {
      return '<span class="tag warn">Website offline' + (site.since ? " since " + esc(dayAndTime(site.since)) : "") + "</span>";
    }
    return '<span class="tag ok">Website online</span>';
  }
  // A row on a business card that unfolds: its name, a one-line look at what is inside, and the whole of it when tapped.
  function rowd(k, label, preview, html) {
    return '<details class="rowd" data-k="' + esc(k) + '"' + (isOpen(k) ? " open" : "") + "><summary><span>" + esc(label) + '</span><span class="pv">' + esc(preview) +
      "</span></summary><div>" + html + "</div></details>";
  }

  function render(d) {
    current = d;
    $("profit").textContent = signed(d.total_profit_gbp);   // a loss reads "−£10.20", never "£-10.20"
    $("streams").textContent = d.active_streams || 0;
    var nowText = d.working_on_now || "Taking a short break between tasks.";
    setHtml($("now-card"), fc({ k: "now", pill: "Live", pillCls: "live", pillHtml: '<span class="pulse"></span>', time: d.last_updated ? "Updated " + ago(d.last_updated) : "",
      head: firstSentence(nowText), body: "<p>" + linked(nowText) + "</p>" }));

    // Things waiting on the owner. One he has marked as done drops out of the list at once and is
    // shown underneath as "Marked as done", so he can see it stuck.
    var needs = openNeeds(d);
    var marks = recentMarks();
    $("needs").classList.toggle("hidden", !needs.length && !marks.length);
    $("needs-list").innerHTML = needs.length ? needs.map(function (x) {
      var n = x.item;
      return '<li><div><span class="fc-top"><span class="pill paused">Needs you</span>' + (answeredInClaude(n) ? '<span class="tag">Answer in Claude</span>' : "") + "</span><b>" + esc(n.title) + "</b>" + esc(n.detail || "") +
        (n.link && !answeredInClaude(n) ? ' <a href="' + esc(n.link) + '" target="_blank" rel="noopener">Open</a>' : "") +
        doneButton(x.index, n) + "</div></li>";
    }).join("") : '<li><span class="empty">Nothing needs you right now.</span></li>';
    $("done-marks").innerHTML = marks.length ? '<div class="sales-sub">Marked as done</div><ul class="list">' + marks.map(function (m) {
      return '<li><span class="tick">' + icon("check") + "</span><div><b>" + esc(m.title) + '</b><span class="done-line">Marked as done ' + esc(ago(m.at)) +
        (m.note ? " · Your note: " + esc(m.note) : "") + " · " +
        (!m.recorded ? "The lab picks this up on its next run." : m.matched ? "Passed on to the lab." : "It was already off the list.") +
        "</span></div></li>";
    }).join("") + "</ul>" : "";

    var sales = d.sales && typeof d.sales === "object" ? d.sales : null;
    $("sales").classList.toggle("hidden", !sales);
    $("sales-body").innerHTML = sales ? salesHtml(sales) : "";
    var month = (sales && sales.last_30_days) || {};
    $("sales-30").textContent = cash(month.total, sales && sales.currency);
    $("sales-30-orders").textContent = orders(month.orders);

    paintFeed();
    paintLists(d);

    var v = d.ventures || [];
    var live = v.filter(function (x) { return /live|earning/i.test(x.status); }).length;
    $("live-count").textContent = live + (v.length > live ? " of " + v.length : "");
    $("live-ring").innerHTML = ringSvg(v.length ? live / v.length : 0);

    setHtml($("ventures"), v.length ? v.map(function (x) {
      var cls = /live|earning/i.test(x.status) ? "live" : /pause|stuck|offline|error/i.test(x.status) ? "paused" : "";
      var id = Guide ? Guide.idOf(x) : x.id || x.name;
      // Shops linked to this business by name show their own sales line.
      var shopLines = ((sales && sales.platforms) || []).filter(function (p) {
        return p.status === "connected" && p.venture && p.venture === x.name;
      }).map(function (p) {
        var m = p.last_30_days || {};
        return '<div class="shop-sales"><b>' + esc(cash(m.total, sales.currency)) + "</b> from " + esc(orders(m.orders)) +
          " in the last 30 days (" + esc(p.name) + ")</div>";
      }).join("");
      // Button presses on the sales page (buy button, free sample), read with the page views.
      // They are shown apart from sales on purpose: a press of the buy button is not a sale.
      var presses = (x.page_views && Array.isArray(x.page_views.presses)) ? x.page_views.presses : [];
      var pressRow = presses.length ? rowd("v:" + id + ":press", "Buttons pressed", presses.map(function (p) { return (Number(p.count) || 0); }).join(" · "),
        presses.map(function (p) { return esc(p.what) + ": <b>" + esc(Number(p.count) || 0) + "</b>"; }).join("<br>") + "<br>Presses, not sales. Counted since 1 December 2026.") : "";
      // "325 page views" is shown as the figure 325 over the words "Page views": pages opened, not people.
      var pv = /^([\d,]+) page views?$/i.exec(String(x.visitors == null ? "" : x.visitors));
      var next = x.next_step || "Deciding";
      return '<article class="card venture"><div class="fc-top"><span class="pill ' + cls + '">' + esc(x.status) + "</span>" + siteTag(x) +
        '<span class="fc-time">' + (x.playbook && x.playbook.site ? esc(String(x.playbook.site).replace(/^https?:\/\//, "").replace(/\/.*$/, "")) : "") + "</span></div>" +
        "<h3>" + esc(x.name) + "</h3>" +
        '<div class="row3"><div><b>' + esc(pv ? pv[1] : x.visitors == null ? "0" : x.visitors) + "</b>" + (pv ? "Page views" : "Visitors") + "</div>" +
        "<div><b>" + esc(x.leads == null ? "0" : x.leads) + "</b>Sales / sign-ups</div>" +
        "<div><b>" + money(x.revenue_gbp) + "</b>Money in</div></div>" + shopLines +
        rowd("v:" + id + ":next", "Next step", firstSentence(next), esc(next)) +
        (x.what ? rowd("v:" + id + ":what", "What it is", firstSentence(x.what), esc(x.what)) : "") +
        weekHtml(x, id) + pressRow + dayByDayHtml(x) + guideHtml(x) +
        (Guide ? '<button class="iconbtn req-btn standard-only" type="button" data-request="' + esc(id) + '">Request Change</button>' : "") +
        "</article>";
    }).join("") + autoRunsHtml() : '<section class="card"><p class="empty">No businesses launched yet. The first ones are being researched now.</p></section>');

    var accs = d.accounts || [];
    $("accounts-count").textContent = accs.length ? accs.filter(function (a) { return /signed in|connected/i.test(a.status); }).length + " of " + accs.length + " ready" : "";
    $("accounts").innerHTML = (d.accounts || []).map(function (a) {
      var ok = /signed in|connected/i.test(a.status);
      return '<div class="acc"><span>' + esc(a.name) + (a.note ? ' <span class="sub">· ' + esc(a.note) + "</span>" : "") +
        '</span><span class="' + (ok ? "ok" : "no") + '">' + esc(a.status) + "</span></div>";
    }).join("");

    $("ver").textContent = "Screen version " + (d.ui_version || 1);
    paintMoney(d);
    drawChart();
    paintSchedule();
    paintAlerts();
  }

  // Remember which guides are unfolded ("toggle" does not bubble, so listen on the way down).
  $("ventures").addEventListener("toggle", function (e) {
    var el = e.target;
    if (el && el.getAttribute && el.getAttribute("data-guide")) openGuides[el.getAttribute("data-guide")] = el.open;
  }, true);

  // "Request Change" on a business card (standard users only).
  $("ventures").addEventListener("click", function (e) {
    var t = e.target.closest ? e.target.closest("[data-request]") : null;
    if (t && Profiles) Profiles.openRequest(t.getAttribute("data-request"));
  });

  // ---------- "Mark as done" on the things that need the owner ----------

  // The items still waiting, each with its place in needs_input so a button can point back at it.
  function openNeeds(d) {
    var list = [];
    ((d && d.needs_input) || []).forEach(function (n, i) {
      if (!n || !n.title) return;
      if (Profiles && Profiles.doneMark && Profiles.doneMark(n)) return;
      list.push({ item: n, index: i });
    });
    return list;
  }
  // The last few items the owner marked as done, from the past week.
  function recentMarks() {
    if (!Profiles || !Profiles.doneList || !Profiles.isAdmin()) return [];
    var weekAgo = Date.now() - 7 * 24 * 60 * 60 * 1000;
    return Profiles.doneList().filter(function (m) { return Date.parse(m.at) > weekAgo; }).slice(0, 5);
  }
  // An item that asks for a yes or a choice ("answer_in": "claude") is answered in Claude, not here,
  // so it gets an "Answer in Claude" button that opens its link and no "Mark as done".
  function answeredInClaude(n) {
    return !!n && n.answer_in === "claude" && /^https:\/\/claude\.ai\//.test(n.link || "");
  }
  function doneButton(index, n) {
    if (answeredInClaude(n)) {
      return '<a class="iconbtn primary done-btn" href="' + esc(n.link) + '" target="_blank" rel="noopener noreferrer">Answer in Claude</a>';
    }
    return '<button class="iconbtn primary done-btn" type="button" data-done="' + index + '">' + icon("check") + "Mark as done</button>";
  }

  var doneItem = null;
  function openDone(index) {
    var n = ((current && current.needs_input) || [])[index];
    if (!n || !n.title || !Profiles || !Profiles.isAdmin() || answeredInClaude(n)) return;
    doneItem = n;
    $("done-what").textContent = n.title;
    // The lab can ask for one thing to be typed with the tick, such as the price paid ("done_asks").
    var asks = typeof n.done_asks === "string" ? n.done_asks.trim().slice(0, 120) : "";
    $("done-note-label").textContent = asks || "Add a note (you can leave this empty)";
    $("done-note").value = "";
    $("done-msg").textContent = "";
    openBox($("done-box"));
  }
  function confirmDone() {
    if (!doneItem || !Profiles) return;
    var r = Profiles.markDone(doneItem, $("done-note").value);
    if (!r.applied) {
      $("done-msg").textContent = "This could not be saved. Check that this phone's clock is right, then try again.";
      return;
    }
    doneItem = null;
    closeBox($("done-box"));
    Profiles.toast("Marked as done. The lab picks this up on its next run.");
    if (current) render(current);
    paintAlerts();
    r.sent.then(function (ok) {
      if (!ok) Profiles.toast("Marked as done on this phone. It will be sent as soon as the phone is back online.");
    });
  }
  document.addEventListener("click", function (e) {
    var t = e.target.closest ? e.target.closest("[data-done]") : null;
    if (!t) return;
    var box = t.closest("dialog");
    if (box) closeBox(box);
    openDone(Number(t.getAttribute("data-done")));
  });
  $("done-yes").addEventListener("click", confirmDone);
  $("done-no").addEventListener("click", function () { doneItem = null; closeBox($("done-box")); });
  $("done-note").addEventListener("keydown", function (e) { if (e.key === "Enter") { e.preventDefault(); confirmDone(); } });

  // ---------- who is signed in, and the bell ----------

  // The name and first letter shown in the left menu, the top corner and the pop-up menu.
  function paintWho() {
    var u = Profiles ? Profiles.user() : null;
    if (!u) return;
    var letter = (String(u.name || "?").trim().charAt(0) || "?").toUpperCase();
    ["top-avatar", "side-avatar", "menu-avatar"].forEach(function (id) { $(id).textContent = letter; });
    $("side-who").textContent = u.name;
    $("menu-name").textContent = u.name;
    $("menu-role").textContent = u.role === "admin" ? "Admin" : "Standard user";
    paintAlerts();
  }

  // The bell lists anything waiting on the person looking: owner's steps, change requests, a website that is down.
  function paintAlerts() {
    var admin = Profiles ? Profiles.isAdmin() : false;
    var waiting = admin && Profiles.waiting ? Profiles.waiting() : 0;
    var items = [];
    if (admin) {
      openNeeds(current).forEach(function (x) {
        var n = x.item;
        items.push('<div class="alert-item warn"><b>' + esc(n.title) + "</b>" + esc(n.detail || "") +
          (n.link && !answeredInClaude(n) ? ' <a href="' + esc(n.link) + '" target="_blank" rel="noopener">Open</a>' : "") +
          "<br>" + doneButton(x.index, n) + "</div>");
      });
      if (waiting) {
        items.push('<div class="alert-item"><b>' + waiting + (waiting === 1 ? " change request is" : " change requests are") + " waiting for you</b>" +
          'Approve or reject in Admin &amp; Users.<br><button class="iconbtn primary" type="button" data-press="open-admin">Open Admin &amp; Users</button></div>');
      }
    }
    var h = Profiles ? Profiles.health() : null;
    Object.keys((h && h.sites) || {}).forEach(function (id) {
      var site = h.sites[id];
      if (site && site.status === "offline") {
        items.push('<div class="alert-item warn"><b>' + esc(site.name || id) + " website is offline</b>" +
          (site.since ? "Since " + esc(dayAndTime(site.since)) + ". " : "") + "It is checked about once an hour.</div>");
      }
    });
    $("bell-dot").classList.toggle("hidden", !items.length);
    $("menu-count").textContent = waiting ? String(waiting) : "";
    $("menu-count").classList.toggle("hidden", !waiting);
    $("alerts-list").innerHTML = items.length ? items.join("") : '<p class="empty" style="margin-bottom:12px">Nothing needs you right now.</p>';
  }

  // ---------- fetching ----------

  function fetchJson(url, headers) {
    var ctrl = typeof AbortController === "function" ? new AbortController() : null;
    var timer = ctrl ? setTimeout(function () { ctrl.abort(); }, TIMEOUT_MS) : null;
    return fetch(url, { cache: "no-store", headers: headers || {}, signal: ctrl ? ctrl.signal : undefined })
      .then(function (r) {
        if (!r.ok) { var e = new Error("HTTP " + r.status); e.status = r.status; throw e; }
        return r.json();
      })
      .then(function (d) {
        if (!d || typeof d !== "object") throw new Error("not the dashboard data");
        return d;
      })
      .finally(function () { if (timer) clearTimeout(timer); });
  }

  function fetchLive() { return fetchJson(PUBLIC_URL + "?t=" + Date.now()); }

  // Two small extra files, read after the main figures. If either cannot be read the app carries on without it.
  //  VENTURES.json     one line of facts for each business, with 7 days of traffic (tools/ventures.mjs)
  //  claude-runs.json  the last times Claude was run from a script (tools/claude-run.sh)
  var registry = null, autoRuns = null;
  function fetchExtras() {
    var base = PUBLIC_URL.replace(/data\.json$/, ""), t = "?t=" + Date.now();
    return Promise.all([
      fetchJson(base + "VENTURES.json" + t).then(function (r) { registry = r; }, function () {}),
      fetchJson(base + "claude-runs.json" + t).then(function (r) { autoRuns = r; }, function () {})
    ]).then(function () { if (current) render(current); });
  }
  function regOf(id) {
    var list = (registry && registry.ventures) || [];
    for (var i = 0; i < list.length; i++) if (list[i].id === id) return list[i];
    return null;
  }
  var num = function (n) { return (Number(n) || 0).toLocaleString("en-GB"); };
  // "Last 7 days" on a business card: our own page counters, and Cloudflare's figures when they have been read.
  function weekHtml(x, id) {
    var r = regOf(x.id || id); if (!r) return "";
    var pv = r.page_views_7d, cf = r.traffic_7d, lines = [];
    if (pv) lines.push("Pages opened, by our own counters: <b>" + esc(num(pv.page_views)) + "</b>" + (pv.days_counted < 7 ? " (only " + esc(pv.days_counted) + " day" + (pv.days_counted === 1 ? "" : "s") + " counted so far)" : ""));
    if (cf) lines.push("Cloudflare, " + esc(cf.from) + " to " + esc(cf.to) + ": <b>" + esc(num(cf.page_views)) + "</b> page views, <b>" + esc(num(cf.requests)) + "</b> requests, <b>" +
      esc(num(cf.daily_visitors_added_up)) + "</b> daily visitors added up. Cloudflare counts search engine robots too, and a visitor on two days is counted twice.");
    else lines.push(r.own_address ? "Cloudflare traffic is not connected yet." : "No Cloudflare figures: this site is on the shared free address.");
    if (r.primary_kpi) lines.push("Judged on: " + esc(r.primary_kpi));
    if (r.launched) lines.push("Live since " + esc(r.launched));
    var preview = cf ? num(cf.page_views) + " views · " + num(cf.requests) + " requests" : pv ? num(pv.page_views) + " pages opened" : "No figures yet";
    return rowd("v:" + id + ":week", "Last 7 days", preview, lines.join("<br>"));
  }
  function autoRunsHtml() {
    var runs = (autoRuns && Array.isArray(autoRuns.runs)) ? autoRuns.runs : [];
    if (!runs.length) return "";
    return '<details class="card fold" id="auto-runs" data-k="auto-runs"' + (isOpen("auto-runs") ? " open" : "") + '><summary><span>Automatic runs</span><span class="sub">' +
      esc(runs.length) + " · last " + esc(runs[0].ok ? "finished" : runs[0].status || "failed") + "</span></summary>" +
      runs.slice(0, 10).map(function (r, i) {
        return fc({ k: "run:" + (r.at || i), pill: r.ok ? "Finished" : upper(r.status || "failed"), pillCls: r.ok ? "live" : "paused", tag: (Number(r.turns) || 0) + " turns",
          time: String(r.at || "").slice(5, 16).replace(/^(\d\d)-(\d\d)T/, function (m, mo, d) { return Number(d) + " " + ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"][Number(mo) - 1] + " "; }), head: r.name || "Run", body: esc(r.summary || "No summary was given.") + "<br>Took " + esc(Number(r.seconds) || 0) + " seconds." });
      }).join("") + "</details>";
  }

  function load(showChecking) {
    // Nothing is fetched or shown while the lock screen is up.
    if (!Profiles || Profiles.locked()) return Promise.resolve();
    if (inFlight) return inFlight;
    if (showChecking) { syncState = "checking"; paintStatus(); }
    inFlight = fetchLive()
      .then(function (d) {
        // If the screen design changed online, reload once to pick it up (no new app install needed).
        var newScreen = loadedUiVersion !== null && d.ui_version && d.ui_version !== loadedUiVersion && onLiveSite;
        // Never reload over an open panel: something half typed there (a new PIN, a change request)
        // would be lost. The reload happens at the next check after the panel is closed.
        if (newScreen && !document.querySelector("dialog[open]")) {
          location.reload();
          return;
        }
        if (!newScreen) loadedUiVersion = d.ui_version || 1;
        store.set(CACHE_KEY, JSON.stringify(d));
        store.set(SYNCED_KEY, String(Date.now()));
        syncState = "ok";
        render(d);
        fetchExtras();
      }, function () {
        // Offline (or GitHub unreachable): show the copy saved on this phone.
        syncState = "offline";
        if (!current) {
          try { var cached = JSON.parse(store.get(CACHE_KEY)); if (cached) render(cached); } catch (e) { /* no saved copy */ }
        }
      })
      .catch(function (e) { if (window.console) console.error(e); })
      .then(function () {
        inFlight = null;
        paintStatus();
      });
    return inFlight;
  }

  // ---------- installing on a home screen or desktop ----------

  // The dashboard can be added to an iPhone home screen or installed on a Windows PC, where it opens
  // like an app. There is no app store and nothing to pay. This pop-up shows the steps for each device.
  var dialogOpen = function () { return !!document.querySelector("dialog[open]"); };
  var installBox = $("install");
  var installOffer = null;   // Chrome and Edge hand over their own "Install" box when the page can be installed
  var justInstalled = false;
  var device = (function () {
    var ua = navigator.userAgent || "";
    if (/iPhone|iPad|iPod/.test(ua) || (/Macintosh/.test(ua) && navigator.maxTouchPoints > 1)) return "ios";
    if (/Android/.test(ua)) return "android";
    if (/Windows/.test(ua)) return "windows";
    if (/Macintosh/.test(ua)) return "mac";
    return "";
  })();
  // True when this is already the installed app (or the Android app), not a browser tab.
  function runningAsApp() {
    if (guideInApp || navigator.standalone === true) return true;
    try {
      return window.matchMedia("(display-mode: standalone)").matches || window.matchMedia("(display-mode: window-controls-overlay)").matches;
    } catch (e) { return false; }
  }
  function paintInstall() {
    var asApp = runningAsApp() || justInstalled;
    $("lock-install").classList.toggle("hidden", asApp);
    $("install-row").textContent = asApp ? "Put this app on another device" : "Put this app on your home screen or desktop";
    $("open-install").textContent = asApp ? "Show me how" : "Install";
    $("menu-install").textContent = asApp ? "Install on another device" : "Install this app";
    // The green card on the Home screen.
    $("install-card-title").textContent = asApp ? "Add a device" : "Get the app";
    $("install-card-sub").textContent = asApp ? "Same app, same PIN" : "Free, no app store";
    $("install-title").textContent = asApp ? "Install on another device" : "Install this app";
    $("install-lead").textContent = justInstalled
      ? "Installed. Look for Autonomous Venture Lab on your home screen, desktop or Start menu."
      : asApp
        ? "This app is already installed here. To put it on another device, open the app's link there and follow the steps for that device."
        : "Put Autonomous Venture Lab on your home screen or desktop. It is free, takes about a minute, and there is no app store.";
    $("install-now-box").classList.toggle("hidden", !installOffer || asApp);
    // Put this device's steps first and unfold them.
    var steps = $("install-steps");
    Array.prototype.forEach.call(steps.querySelectorAll(".how"), function (el) {
      var mine = !asApp && el.getAttribute("data-device") === device;
      var tag = el.querySelector(".yours");
      if (mine && !tag) {
        el.querySelector("summary").insertAdjacentHTML("beforeend", '<span class="yours">This device</span>');
        steps.insertBefore(el, steps.firstChild);
        el.open = true;
      } else if (!mine && tag) tag.parentNode.removeChild(tag);
    });
  }
  window.addEventListener("beforeinstallprompt", function (e) {
    e.preventDefault(); // keep the offer for the "Install now" button
    installOffer = e;
    paintInstall();
  });
  window.addEventListener("appinstalled", function () {
    installOffer = null;
    justInstalled = true;
    paintInstall();
  });
  function openInstall() {
    $("install-msg").textContent = "";
    paintInstall();
    openBox(installBox);
  }
  $("lock-install").addEventListener("click", openInstall);
  $("open-install").addEventListener("click", openInstall);
  $("install-card").addEventListener("click", openInstall);
  $("close-install").addEventListener("click", function () { closeBox(installBox); });
  $("install-now").addEventListener("click", function () {
    var offer = installOffer;
    if (!offer) return;
    installOffer = null; // the browser lets each offer be used once
    offer.prompt();
    Promise.resolve(offer.userChoice).then(function (choice) {
      if (choice && choice.outcome === "accepted") justInstalled = true;
      else $("install-msg").textContent = "Not installed. You can still follow the steps below.";
      paintInstall();
    }, function () { paintInstall(); });
  });
  $("install-copy").addEventListener("click", function () {
    var done = function (ok) {
      $("install-msg").textContent = ok ? "Link copied. Paste it into the browser on the other device." : "The link is: " + LIVE_BASE;
    };
    try { navigator.clipboard.writeText(LIVE_BASE).then(function () { done(true); }, function () { done(false); }); }
    catch (e) { done(false); }
  });
  paintInstall();

  // ---------- refreshing ----------

  $("refresh").addEventListener("click", function () { load(true); if (Profiles) Profiles.sync(); });

  // Pull down from the top of the page to refresh.
  var ptr = $("ptr"), ptrText = $("ptr-text");
  var PULL_NEEDED = 70, PULL_MAX = 96;
  var startY = null, pulled = 0;
  function closePull() { ptr.classList.remove("pulling"); ptr.style.height = "0px"; pulled = 0; startY = null; }
  document.addEventListener("touchstart", function (e) {
    var locked = !Profiles || Profiles.locked();
    startY = (e.touches.length === 1 && window.scrollY <= 0 && !dialogOpen() && !inFlight && !locked) ? e.touches[0].clientY : null;
    pulled = 0;
  }, { passive: true });
  document.addEventListener("touchmove", function (e) {
    if (startY === null) return;
    var dy = e.touches[0].clientY - startY;
    if (dy <= 0 || window.scrollY > 0) { if (pulled) { ptr.classList.remove("pulling"); ptr.style.height = "0px"; pulled = 0; } return; }
    pulled = Math.min(PULL_MAX, dy * 0.5);
    ptr.classList.add("pulling");
    ptr.style.height = pulled + "px";
    ptrText.textContent = pulled >= PULL_NEEDED ? "Let go to refresh" : "Pull down to refresh";
  }, { passive: true });
  var endPull = function () {
    if (startY === null) return;
    if (pulled >= PULL_NEEDED) {
      ptr.classList.remove("pulling");
      ptr.style.height = "40px";
      ptrText.textContent = "Refreshing…";
      startY = null;
      load(true).then(closePull);
    } else closePull();
  };
  document.addEventListener("touchend", endPull);
  document.addEventListener("touchcancel", closePull);

  // ---------- starting up ----------

  // Runs once, the first time someone unlocks. From then on the timers keep the figures fresh,
  // and load() does nothing by itself whenever the lock screen is up.
  function startDashboard() {
    paintWho();
    go(viewFromAddress(), { fromAddress: true });
    if (started) { load(true); return; }
    started = true;
    // Show the copy saved on this device straight away, then fetch the live figures.
    try { var saved = JSON.parse(store.get(CACHE_KEY)); if (saved && typeof saved === "object") render(saved); } catch (e) { /* no saved copy */ }
    load(true);
    // Every minute while the app is open and on screen.
    setInterval(function () { if (!document.hidden) load(); }, REFRESH_MS);
    // And each time the app comes back to the front.
    document.addEventListener("visibilitychange", function () { if (!document.hidden) load(); });
    window.addEventListener("focus", function () { load(); });
    window.addEventListener("online", function () { load(); });
    // Keep the "x min ago" wording and the countdowns on the task cards fresh between checks.
    setInterval(paintStatus, 15000);
    setInterval(function () { if (!document.hidden && view === "schedule") paintSchedule(); }, 30000);
  }

  if (Profiles) {
    Profiles.start({
      ago: ago,
      ventures: function () {
        return ((current && current.ventures) || []).map(function (v) {
          return { id: Guide ? Guide.idOf(v) : v.id || v.name, name: v.name };
        });
      },
      onUnlock: startDashboard,
      // The lock screen covers everything; the figures stay in memory for next time. The next person starts on Home.
      onLock: function () { if (viewFromAddress() !== "home") { try { location.hash = "home"; } catch (e) { /* ignore */ } } },
      // Profiles, requests or website checks changed: redraw so the cards stay in step.
      onChange: function () { if (!Profiles.locked()) { paintWho(); if (current) render(current); } }
    });
  } else {
    $("lock-msg").textContent = "This screen could not start. Check your connection, then close the app and open it again.";
  }

  // On the live site, keep a copy of the screen itself so the app still opens with no signal.
  if (onLiveSite && "serviceWorker" in navigator) {
    navigator.serviceWorker.register("sw.js").catch(function () { /* the app works without it */ });
  }
})();
