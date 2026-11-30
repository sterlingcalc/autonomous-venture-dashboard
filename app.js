// Venture Tracker: reads data.json live, draws the cards, and keeps itself fresh.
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
  var onLiveSite = location.hostname.indexOf("github.io") !== -1;
  // The public copy: needs no sign-in, and can be a minute or two behind.
  var PUBLIC_URL = (onLiveSite ? "" : LIVE_BASE) + "data.json";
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
    copy: '<rect x="9" y="9" width="11" height="11" rx="2"/><path d="M5 15V6a2 2 0 0 1 2-2h9"/>',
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
  $("open-claude").insertAdjacentHTML("afterbegin", icon("chat"));
  $("copy-summary").insertAdjacentHTML("afterbegin", icon("copy"));

  // ---------- light or dark ----------

  // Light is the usual look. The button in Settings goes light → dark → follow this device.
  var themes = ["light", "dark", "auto"];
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
  var theme = store.get("vt-theme") || "light";
  if (themes.indexOf(theme) === -1) theme = "light";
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
    grid.innerHTML = tasks.map(function (t) {
      var on = t.on !== false;
      var next = on ? nextRun(t, now) : null;
      var left = next ? next - now.getTime() : 0;
      var part = next ? 1 - left / taskLength(t) : 0;
      var opens = String(t.opens || "tasks").split("#");
      return '<article class="card task"><div class="task-top"><span class="ico square">' + icon(t.icon) + "</span><h3>" + esc(t.name) + "</h3>" +
        '<span class="okdot' + (on ? "" : " off") + '" title="' + (on ? "Switched on" : "Switched off") + '">' + icon(on ? "check" : "pause") + "</span></div>" +
        '<p class="task-when">' + esc(t.when || "") + "</p>" +
        '<span class="pill ' + (on ? "live" : "paused") + '">' + (on ? "Active" : "Paused") + "</span>" +
        '<p class="task-next">' + (next ? "Next run: " + esc(whenLabel(next)) : "Not due to run") + "</p>" +
        '<div class="ring">' + ringSvg(part) + '<div class="mid">' +
        (next ? "<b>" + esc(waitText(left)) + "</b><span>until next run</span>" : "<b>Paused</b><span>switched off</span>") + "</div></div>" +
        '<p class="task-what">' + esc(t.what || "") + "</p>" +
        '<div class="task-foot"><span>' + icon("clock") + (next ? esc(timeOf(next)) : "–") + "</span><span>" + esc(t.where || "") + "</span></div>" +
        '<button class="navbtn" type="button" data-go="' + esc(opens[0]) + '"' + (opens[1] ? ' data-scroll="' + esc(opens[1]) + '"' : "") + ">" +
        esc(t.button || "See today's work") + "</button></article>";
    }).join("");
  }

  // ---------- Tax & Profit ----------

  // "2026-11-30" as "30 Nov 2026", with no clock or time zone involved.
  function plainDay(s, long) {
    var m = /^(\d{4})-(\d{2})-(\d{2})$/.exec(String(s || ""));
    if (!m) return "";
    return new Date(Number(m[1]), Number(m[2]) - 1, Number(m[3])).toLocaleDateString("en-GB", { day: "numeric", month: long ? "long" : "short", year: "numeric" });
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

  // The "Open Lightyear" button in the investment card. The owner asked for it (30 Nov 2026): it is a shortcut
  // to the investing app he uses, not a recommendation. A web page can only open another app when that app
  // publishes a link for it, and Lightyear does not. So on a phone the button opens Lightyear's page in the
  // app store, where the button says "Open" once the app is installed. On a PC it opens Lightyear's website.
  function safeLink(u) { return typeof u === "string" && /^https:\/\//.test(u) ? u : ""; }
  function investAppHtml(a) {
    var site = a && typeof a === "object" ? safeLink(a.website) : "";
    if (!site || !a.name) return "";
    var store = device === "ios" ? safeLink(a.ios) : device === "android" ? safeLink(a.android) : "";
    // Inside the Android app a plain link is handed to the phone, which opens the store. In a browser it opens a new tab.
    var how = guideInApp ? "" : ' target="_blank" rel="noopener"';
    var name = esc(a.name);
    return '<div class="invest-app"><a class="navbtn" href="' + esc(store || site) + '"' + how + ">" + icon("out") + "Open " + name + "</a>" +
      '<p class="sales-note">' + (store
        ? "This opens " + name + " in the " + (device === "ios" ? "App Store" : "Play Store") + ". Tap <b>Open</b> there to go into the app. If it is not installed yet, the same page has the button to get it."
        : "This opens the " + name + " website. Use <b>Login</b> at the top to open your account in the browser.") + "</p>" +
      '<div class="more">' + (store ? '<a href="' + esc(site) + '"' + how + ">" + name + " website</a>" : "") +
      (!store && safeLink(a.ios) ? '<a href="' + esc(a.ios) + '"' + how + ">iPhone app</a>" : "") +
      (!store && safeLink(a.android) ? '<a href="' + esc(a.android) + '"' + how + ">Android app</a>" : "") + "</div></div>";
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
      " for the lab to spend on the businesses. It is not a sale, so it is never counted as profit and it is not taxed. Nothing is bought until you have paid for it yourself.";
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
      $("tax-pot").textContent = $("safe").textContent = $("invest-pot").textContent = $("grow-pot").textContent = "–";
      $("tax-pot-sub").textContent = $("safe-sub").textContent = $("invest-sub").textContent = $("invest-rate").textContent =
        $("grow-sub").textContent = $("grow-rate").textContent = $("grow-count").textContent = "";
      $("split-body").innerHTML = $("year-body").innerHTML = $("money-by").innerHTML = $("invest-body").innerHTML = $("grow-body").innerHTML =
        '<p class="empty">The tax and profit figures have not been worked out yet.</p>';
      $("ledger").innerHTML = $("grow-log").innerHTML = '<li class="empty">Nothing to show yet.</li>';
      $("assume").innerHTML = $("invest-app").innerHTML = "";
      $("year-dates").textContent = $("ledger-count").textContent = "";
      $("years-card").classList.add("hidden");
      paintCapital(null);
      return;
    }
    paintCapital(m.capital);
    var pot = Number(m.tax_pot_gbp) || 0, safe = Number(m.safe_to_spend_gbp) || 0, profit = Number(m.profit_gbp) || 0;
    var pct = Number(m.pot_percent) || 0;
    // The investment pot: a share of profit worked out before tax. "invest" is what is still to put in.
    var invest = Number(m.investment_pot_gbp) || 0, invested = Number(m.invested_gbp) || 0;
    var investPct = Number(m.investment_percent) || 0, investTarget = Number(m.investment_target_gbp) || 0;
    $("home-invest").textContent = money(invest);
    $("invest-pot").textContent = money(invest);
    $("invest-sub").textContent = invest > 0
      ? "Put this into investments. It is " + investPct + "p of every £1 of profit, worked out before tax."
      : investTarget > 0 ? "Nothing more to put in right now. " + money(invested) + " is already invested."
        : "Nothing to invest yet. When profit comes in, " + investPct + "p of every £1 goes here, worked out before tax.";
    $("invest-rate").textContent = investPct + "% of profit before tax";
    $("invest-body").innerHTML =
      '<div class="acc"><span>' + (profit < 0 ? "Loss so far" : "Profit before tax") + "</span><b>" + esc(signed(profit)) + "</b></div>" +
      '<div class="acc"><span>' + investPct + "% of that for investing</span><b>" + esc(money(investTarget)) + "</b></div>" +
      (invested > 0 ? '<div class="acc"><span>Already invested</span><b>' + esc(money(invested)) + "</b></div>" : "") +
      '<div class="acc"><span>Still to put in</span><b>' + esc(money(invest)) + "</b></div>" +
      '<ul class="year-lines"><li>This is worked out on profit <b>before tax</b>. The tax pot is not made smaller by it, because money put into investments is not a business cost.</li>' +
      "<li>When you have moved money into investments, say how much in the project chat and it comes off this pot.</li>" +
      "<li>It is a figure for budgeting, not advice on what to invest in.</li></ul>";
    $("invest-app").innerHTML = investAppHtml(m.investment_app);

    // The growth budget (owner's rule, 30 Nov 2026): a share of all money received, worked out before costs,
    // tax and investing. It is the most the lab may spend on growing the businesses. "growLeft" is what is unspent.
    var g = m.growth && typeof m.growth === "object" ? m.growth : {};
    var growPct = Number(g.percent) || 0, growIn = Number(g.gross_revenue_gbp) || 0, growUnlocked = Number(g.unlocked_gbp) || 0;
    var growSpent = Number(g.spent_gbp) || 0, growLeft = Number(g.left_gbp) || 0;
    $("home-grow").textContent = money(growLeft);
    $("grow-pot").textContent = money(growLeft);
    $("grow-sub").textContent = growLeft > 0
      ? "Kept for growing the businesses. It is " + growPct + "p of every £1 received, before tax and investing."
      : growUnlocked > 0 ? "All of the growth budget so far has been spent. More unlocks as money comes in."
        : "Nothing to spend yet. When money comes in, " + growPct + "p of every £1 received unlocks here.";
    $("grow-rate").textContent = growPct + "% of money in, before tax";
    $("grow-body").innerHTML =
      '<div class="acc"><span>All money received so far</span><b>' + esc(money(growIn)) + "</b></div>" +
      '<div class="acc"><span>' + growPct + "% of that unlocked for growth</span><b>" + esc(money(growUnlocked)) + "</b></div>" +
      '<div class="acc"><span>Spent so far</span><b>' + esc(money(growSpent)) + "</b></div>" +
      '<div class="acc"><span>Left to spend</span><b>' + esc(money(growLeft)) + "</b></div>" +
      '<ul class="year-lines"><li>This is worked out on all money received, <b>before costs, before tax and before the investment pot</b>. It is separate from the investment pot.</li>' +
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
      ? "What is left of the profit after the tax pot, the investment pot and the growth budget."
      : profit < 0 ? "More has been spent than earned so far (" + signed(profit) + "), so nothing is safe to spend."
        : "Nothing has been earned yet.";
    if (m.note) $("tax-note-text").textContent = m.note;

    // The bar that splits confirmed profit into the tax pot, tax already paid, and what is safe to spend.
    var paid = Number(m.tax_paid_gbp) || 0, forInvesting = invest + invested, whole = pot + paid + forInvesting + growLeft + safe;
    var part = function (n) { return (n / whole * 100).toFixed(1); };
    $("split-body").innerHTML =
      '<div class="acc"><span>Money in</span><b>' + esc(money(m.money_in_gbp)) + "</b></div>" +
      '<div class="acc"><span>Money out</span><b>' + esc(money(m.money_out_gbp)) + "</b></div>" +
      '<div class="acc"><span>' + (profit < 0 ? "Loss so far" : "Confirmed profit") + "</span><b>" + esc(signed(profit)) + "</b></div>" +
      (whole > 0
        ? '<div class="split" style="margin-top:14px" role="img" aria-label="Tax ' + esc(money(pot + paid)) + ", investing " + esc(money(forInvesting)) +
          ", growth budget left " + esc(money(growLeft)) + ", safe to spend " + esc(money(safe)) + '">' +
          '<i class="t" style="width:' + part(pot + paid) + '%"></i><i class="v" style="width:' + part(forInvesting) + '%"></i><i class="g" style="width:' + part(growLeft) + '%"></i><i class="s" style="width:' + part(safe) + '%"></i></div>' +
          '<div class="legend"><span class="t">Tax' + (paid > 0 ? " (pot and already paid) " : " pot ") + esc(money(pot + paid)) + "</span>" +
          '<span class="v">Investing' + (invested > 0 ? " (pot and already invested) " : " pot ") + esc(money(forInvesting)) + "</span>" +
          '<span class="g">Growth budget left ' + esc(money(growLeft)) + "</span>" +
          "<span>Safe to spend " + esc(money(safe)) + "</span></div>"
        : '<p class="sales-note">No profit to split yet. As soon as money is confirmed, this shows how much of it is tax pot, how much is for investing, how much is growth budget and how much is safe to spend.</p>');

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

  // One line on a business card saying whether its website is opening. Checked about once an hour.
  function siteLine(x) {
    var h = Profiles ? Profiles.health() : null;
    var site = h && h.sites && Guide ? h.sites[Guide.idOf(x)] : null;
    if (!site) return "";
    if (site.status === "offline") {
      return '<div class="site-line no">● Website offline' + (site.since ? " since " + esc(dayAndTime(site.since)) : "") + "</div>";
    }
    return '<div class="site-line">● Website online</div>';
  }

  function doneHtml(list) {
    return list.map(function (c) {
      var text = typeof c === "string" ? c : c.text;
      var t = typeof c === "string" ? "" : timeOf(c.time);
      return '<li><span class="tick">' + icon("check") + "</span><span>" + esc(text) + "</span>" +
        (t ? '<span class="time">' + t + "</span>" : "") + "</li>";
    }).join("");
  }

  function render(d) {
    current = d;
    $("profit").textContent = signed(d.total_profit_gbp);   // a loss reads "−£10.20", never "£-10.20"
    $("streams").textContent = d.active_streams || 0;
    $("now").textContent = d.working_on_now || "Taking a short break between tasks.";

    // Things waiting on the owner. One he has marked as done drops out of the list at once and is
    // shown underneath as "Marked as done", so he can see it stuck.
    var needs = openNeeds(d);
    var marks = recentMarks();
    $("needs").classList.toggle("hidden", !needs.length && !marks.length);
    $("needs-list").innerHTML = needs.length ? needs.map(function (x) {
      var n = x.item;
      return "<li><div><b>" + esc(n.title) + "</b>" + esc(n.detail || "") +
        (n.link ? ' <a href="' + esc(n.link) + '" target="_blank" rel="noopener">Open</a>' : "") +
        doneButton(x.index) + "</div></li>";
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

    var done = d.completed_today || [];
    $("done").innerHTML = done.length ? doneHtml(done) : '<li class="empty">Nothing finished yet today.</li>';
    $("done-top").innerHTML = done.length ? doneHtml(done.slice(0, 3)) : '<li class="empty">Nothing finished yet today.</li>';

    var v = d.ventures || [];
    var live = v.filter(function (x) { return /live|earning/i.test(x.status); }).length;
    $("live-count").textContent = live + (v.length > live ? " of " + v.length : "");
    $("live-ring").innerHTML = ringSvg(v.length ? live / v.length : 0);

    $("ventures").innerHTML = v.length ? v.map(function (x) {
      var cls = /live|earning/i.test(x.status) ? "live" : /pause|stuck|offline|error/i.test(x.status) ? "paused" : "";
      // Shops linked to this business by name show their own sales line.
      var shopLines = ((sales && sales.platforms) || []).filter(function (p) {
        return p.status === "connected" && p.venture && p.venture === x.name;
      }).map(function (p) {
        var m = p.last_30_days || {};
        return '<div class="shop-sales"><b>' + esc(cash(m.total, sales.currency)) + "</b> from " + esc(orders(m.orders)) +
          " in the last 30 days (" + esc(p.name) + ")</div>";
      }).join("");
      return '<article class="card venture"><div class="top-row"><span class="ico square">' + icon("store") + "</span><h3>" + esc(x.name) +
        '</h3><span class="pill ' + cls + '">' + esc(x.status) + "</span></div>" +
        (x.what ? '<div class="next" style="margin-top:10px">' + esc(x.what) + "</div>" : "") + siteLine(x) +
        '<div class="row3"><div><b>' + esc(x.visitors == null ? "0" : x.visitors) + "</b>Visitors</div>" +
        "<div><b>" + esc(x.leads == null ? "0" : x.leads) + "</b>Sales / sign-ups</div>" +
        "<div><b>" + money(x.revenue_gbp) + "</b>Money in</div></div>" + shopLines +
        '<div class="next"><b>Next step:</b> ' + esc(x.next_step || "Deciding") + "</div>" + guideHtml(x) +
        (Guide ? '<button class="iconbtn req-btn standard-only" type="button" data-request="' + esc(Guide.idOf(x)) + '">Request Change</button>' : "") +
        "</article>";
    }).join("") : '<section class="card"><p class="empty">No businesses launched yet. The first ones are being researched now.</p></section>';

    var q = d.queue || [];
    $("queue").innerHTML = q.length ? q.map(function (x, i) {
      return '<li><span class="num-chip">' + (i + 1) + "</span><span>" + esc(typeof x === "string" ? x : x.text) + "</span></li>";
    }).join("") : '<li class="empty">Nothing queued.</li>';

    var ups = Array.isArray(d.appUpgrades) ? d.appUpgrades : [];
    $("upgrades-card").classList.toggle("hidden", !ups.length);
    $("upgrades").innerHTML = ups.map(function (u) {
      var when = new Date(u.date);
      return '<li><span class="tick">' + icon("check") + "</span><span>" + esc(u.note) + "</span>" +
        (isNaN(when) ? "" : '<span class="time">' + esc(when.toLocaleDateString("en-GB", { day: "numeric", month: "short" })) + "</span>") + "</li>";
    }).join("");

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
  function doneButton(index) {
    return '<button class="iconbtn primary done-btn" type="button" data-done="' + index + '">' + icon("check") + "Mark as done</button>";
  }

  var doneItem = null;
  function openDone(index) {
    var n = ((current && current.needs_input) || [])[index];
    if (!n || !n.title || !Profiles || !Profiles.isAdmin()) return;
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
          (n.link ? ' <a href="' + esc(n.link) + '" target="_blank" rel="noopener">Open</a>' : "") +
          "<br>" + doneButton(x.index) + "</div>");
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
      ? "Installed. Look for Venture Tracker on your home screen, desktop or Start menu."
      : asApp
        ? "This app is already installed here. To put it on another device, open the app's link there and follow the steps for that device."
        : "Put Venture Tracker on your home screen or desktop. It is free, takes about a minute, and there is no app store.";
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

  // ---------- "Copy Status Summary" in the top bar ----------

  // "Open in Claude" beside it is a plain link in index.html: it opens the project chat in the Claude app
  // or a new tab, and the dashboard stays where it was.
  // The summary is a plain-text snapshot of the figures on screen, for pasting into a new chat. It is put
  // together only from what the dashboard already shows (data.json, plus the website checks and the count
  // of change requests), so nothing private can end up in it. Tax figures keep their "estimate" label.
  var MONTHS = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"];
  function utcStamp(when) {
    var t = when ? new Date(when) : new Date();
    if (isNaN(t)) return "";
    return t.getUTCDate() + " " + MONTHS[t.getUTCMonth()] + " " + t.getUTCFullYear() + ", " + two(t.getUTCHours()) + ":" + two(t.getUTCMinutes()) + " UTC";
  }
  var oneLine = function (s) { return String(s == null ? "" : s).replace(/\s+/g, " ").trim(); };
  function statusSummary(d) {
    var L = [];
    var m = d.money && typeof d.money === "object" ? d.money : null;
    var updated = utcStamp(newestChange(d));
    L.push("VENTURE LAB STATUS SUMMARY");
    if (updated) L.push("Figures last updated: " + updated);
    L.push("Copied from the dashboard: " + utcStamp() + (syncState === "offline" ? " (offline, so this is the copy saved on this device)" : ""));

    L.push("", "MONEY (confirmed money only)");
    L.push("- Total profit: " + signed(d.total_profit_gbp));
    if (m) {
      L.push("- Money in: " + money(m.money_in_gbp) + " | Money out: " + money(m.money_out_gbp));
      L.push("- Safe-to-spend profit: " + money(m.safe_to_spend_gbp));
      L.push("- Tax pot to set aside (estimate): " + money(m.tax_pot_gbp));
      L.push("- Investment pot to put in: " + money(m.investment_pot_gbp));
      var g = m.growth && typeof m.growth === "object" ? m.growth : null;
      if (g) L.push("- Growth budget left to spend: " + money(g.left_gbp) + " (unlocked " + money(g.unlocked_gbp) + ", spent " + money(g.spent_gbp) + ")");
    }
    var sales = d.sales && typeof d.sales === "object" ? d.sales : null;
    if (sales && sales.last_30_days) {
      L.push("- Shop sales, last 30 days: " + cash(sales.last_30_days.total, sales.currency) + " from " + orders(sales.last_30_days.orders) + " (sales are not profit)");
    }
    L.push("- Income streams earning: " + (Number(d.active_streams) || 0));

    var c = m && m.capital && typeof m.capital === "object" ? m.capital : null;
    if (c) {
      L.push("", "LAB CAPITAL (the owner's own money, not profit and not taxed)");
      L.push("- Left to spend: " + money(c.left_gbp) + " of " + money(c.put_in_gbp) + " put in (spent " + money(c.spent_gbp) + ")");
      L.push("- Kept in reserve: " + money(c.reserve_gbp) + " | Planned for use: " + money(c.to_use_gbp));
      (Array.isArray(c.pots) ? c.pots : []).forEach(function (p) {
        if (!p || !p.name) return;
        L.push("- Pot: " + oneLine(p.name) + ": " + money(p.left_gbp) + " left of " + money(p.planned_gbp));
      });
    }

    var v = Array.isArray(d.ventures) ? d.ventures : [];
    var live = v.filter(function (x) { return /live|earning/i.test(x.status); }).length;
    var h = Profiles ? Profiles.health() : null;
    var offline = [];
    L.push("", "LIVE SITES (" + live + " of " + v.length + " live)");
    if (!v.length) L.push("- No businesses launched yet.");
    v.forEach(function (x) {
      var check = h && h.sites && Guide ? h.sites[Guide.idOf(x)] : null;
      if (check && check.status === "offline") offline.push(x.name);
      L.push("- " + oneLine(x.name) + ": " + oneLine(x.status || "No status") +
        (check ? ", website " + (check.status === "offline" ? "OFFLINE" : "online") : "") +
        ", money in " + money(x.revenue_gbp) + ", sales or sign-ups " + oneLine(x.leads == null ? 0 : x.leads));
      var site = x.playbook && safeLink(x.playbook.site);
      if (site) L.push("  " + site);
    });

    var counted = v.filter(function (x) { return x.page_views && typeof x.page_views === "object" && typeof x.page_views.total === "number"; });
    L.push("", "PAGE VIEWS (pages opened, not people)");
    if (!counted.length) L.push("- Not counted yet.");
    var views = 0;
    counted.forEach(function (x) {
      var pv = x.page_views;
      views += pv.total;
      var top = (Array.isArray(pv.top) ? pv.top : []).slice(0, 3).filter(function (t) { return t && t.page; }).map(function (t) {
        return oneLine(t.page) + " " + (Number(t.views) || 0);
      }).join(", ");
      L.push("- " + oneLine(x.name) + ": " + pv.total + (top ? " (most read: " + top + ")" : "") +
        (pv.updated && utcStamp(pv.updated) ? ", counted " + utcStamp(pv.updated) : ""));
    });
    if (counted.length > 1) L.push("- All sites together: " + views);

    var needs = ((d.needs_input) || []).filter(function (n) {
      return n && n.title && !(Profiles && Profiles.doneMark && Profiles.doneMark(n));
    });
    var waiting = Profiles && Profiles.isAdmin() && Profiles.waiting ? Profiles.waiting() : 0;
    L.push("", "WAITING ON ME (" + (needs.length + (waiting ? 1 : 0) + offline.length) + ")");
    needs.forEach(function (n) {
      L.push("- " + oneLine(n.title) + (n.detail ? ": " + oneLine(n.detail) : ""));
      if (safeLink(n.link)) L.push("  " + n.link);
    });
    if (waiting) L.push("- " + waiting + (waiting === 1 ? " change request" : " change requests") + " waiting in Admin & Users");
    offline.forEach(function (name) { L.push("- " + oneLine(name) + " website is offline"); });
    if (!needs.length && !waiting && !offline.length) L.push("- Nothing right now.");

    var q = Array.isArray(d.queue) ? d.queue : [];
    var first = q.slice(0, 5);
    L.push("", "NEXT JOBS IN THE QUEUE (" + (q.length > first.length ? "first " + first.length + " of " + q.length : String(q.length)) + ")");
    if (!q.length) L.push("- Nothing queued.");
    first.forEach(function (x, i) { L.push((i + 1) + ". " + oneLine(typeof x === "string" ? x : x && x.text)); });

    if (d.working_on_now) L.push("", "WORKING ON NOW", oneLine(d.working_on_now));
    L.push("", "Tax figures are estimates for budgeting only. Check them before filing with HMRC.");
    return L.join("\n");
  }

  // Copies text with the modern way first, then the older way for phones and app shells that refuse it.
  function copyText(text) {
    var oldWay = function () {
      var box = document.createElement("textarea");
      box.value = text;
      box.setAttribute("readonly", "");
      box.style.cssText = "position:fixed;top:0;left:0;width:1px;height:1px;opacity:0";
      document.body.appendChild(box);
      var ok = false;
      try { box.select(); box.setSelectionRange(0, text.length); ok = document.execCommand("copy"); } catch (e) { ok = false; }
      document.body.removeChild(box);
      return ok;
    };
    try {
      if (navigator.clipboard && navigator.clipboard.writeText) {
        return navigator.clipboard.writeText(text).then(function () { return true; }, function () { return oldWay(); });
      }
    } catch (e) { /* fall through to the older way */ }
    return Promise.resolve(oldWay());
  }

  var copiedTimer = null;
  $("copy-summary").addEventListener("click", function () {
    if (!current) {
      if (Profiles) Profiles.toast("The figures have not loaded yet. Try again in a moment.");
      return;
    }
    var text = statusSummary(current);
    copyText(text).then(function (ok) {
      if (!ok) {
        // Could not reach the clipboard: show the text so it can be copied by hand.
        $("summary-text").value = text;
        openBox($("summary-box"));
        return;
      }
      var btn = $("copy-summary");
      // Hold the button at its size while it says "Copied", so the two buttons do not jump about.
      if (!btn.classList.contains("copied")) btn.style.width = btn.offsetWidth + "px";
      btn.classList.add("copied");
      $("copy-summary-text").textContent = "Copied";
      clearTimeout(copiedTimer);
      copiedTimer = setTimeout(function () {
        btn.classList.remove("copied");
        btn.style.width = "";
        $("copy-summary-text").textContent = "Copy Status Summary";
      }, 2500);
      if (Profiles) Profiles.toast("Status summary copied. Paste it into your chat.");
    });
  });
  $("close-summary").addEventListener("click", function () { closeBox($("summary-box")); });
  $("summary-text").addEventListener("focus", function () { this.select(); });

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
