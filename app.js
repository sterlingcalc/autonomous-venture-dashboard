// Venture Tracker: fetches data.json, draws the cards, refreshes hourly and on every open.
(function () {
  "use strict";

  // When running inside the phone app, always read the live copy online.
  var LIVE_BASE = "https://sterlingcalc.github.io/autonomous-venture-dashboard/";
  var onLiveSite = location.hostname.indexOf("github.io") !== -1;
  var DATA_URL = (onLiveSite ? "" : LIVE_BASE) + "data.json";
  var REFRESH_MS = 60 * 60 * 1000;
  var CACHE_KEY = "vt-data";
  var loadedUiVersion = null;

  var $ = function (id) { return document.getElementById(id); };
  var esc = function (s) {
    return String(s == null ? "" : s).replace(/[&<>"']/g, function (c) {
      return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c];
    });
  };
  var money = function (n) {
    return "£" + Number(n || 0).toLocaleString("en-GB", { minimumFractionDigits: 2, maximumFractionDigits: 2 });
  };
  var timeOf = function (iso) {
    if (!iso) return "";
    var d = new Date(iso);
    return isNaN(d) ? "" : d.toLocaleTimeString("en-GB", { hour: "2-digit", minute: "2-digit" });
  };
  var ago = function (iso) {
    var mins = Math.round((Date.now() - new Date(iso).getTime()) / 60000);
    if (isNaN(mins)) return "";
    if (mins < 1) return "just now";
    if (mins < 60) return mins + " min ago";
    var h = Math.round(mins / 60);
    if (h < 24) return h + (h === 1 ? " hour ago" : " hours ago");
    var days = Math.round(h / 24);
    return days + (days === 1 ? " day ago" : " days ago");
  };

  // Theme: follows the phone by default; the button cycles auto → light → dark.
  var themes = ["auto", "light", "dark"];
  function applyTheme(t) {
    if (t === "auto") document.documentElement.removeAttribute("data-theme");
    else document.documentElement.setAttribute("data-theme", t);
    $("theme").textContent = t === "auto" ? "◐ Auto" : t === "light" ? "☀ Light" : "☾ Dark";
  }
  var theme = localStorage.getItem("vt-theme") || "auto";
  applyTheme(theme);
  $("theme").addEventListener("click", function () {
    theme = themes[(themes.indexOf(theme) + 1) % themes.length];
    localStorage.setItem("vt-theme", theme);
    applyTheme(theme);
  });

  function render(d) {
    $("updated").textContent = d.last_updated ? "Last updated " + ago(d.last_updated) : "";
    $("profit").textContent = money(d.total_profit_gbp);
    $("streams").textContent = d.active_streams || 0;
    $("now").textContent = d.working_on_now || "Taking a short break between tasks.";

    var needs = d.needs_input || [];
    $("needs").classList.toggle("hidden", needs.length === 0);
    $("needs-list").innerHTML = needs.map(function (n) {
      return "<li><div><b>" + esc(n.title) + "</b>" + esc(n.detail || "") +
        (n.link ? ' <a href="' + esc(n.link) + '" target="_blank" rel="noopener">Open</a>' : "") +
        "</div></li>";
    }).join("");

    var done = d.completed_today || [];
    $("done").innerHTML = done.length ? done.map(function (c) {
      var text = typeof c === "string" ? c : c.text;
      var t = typeof c === "string" ? "" : timeOf(c.time);
      return '<li><span class="tick">✓</span><span>' + esc(text) + "</span>" +
        (t ? '<span class="time">' + t + "</span>" : "") + "</li>";
    }).join("") : '<li class="empty">Nothing finished yet today.</li>';

    var v = d.ventures || [];
    $("ventures").innerHTML = v.length ? v.map(function (x) {
      var cls = /live|earning/i.test(x.status) ? "live" : /pause|stuck/i.test(x.status) ? "paused" : "";
      return '<article class="card venture"><div class="top"><h3>' + esc(x.name) + '</h3><span class="pill ' + cls + '">' +
        esc(x.status) + "</span></div>" +
        (x.what ? '<div class="next" style="margin-top:4px">' + esc(x.what) + "</div>" : "") +
        '<div class="row3"><div><b>' + esc(x.visitors == null ? "0" : x.visitors) + "</b>Visitors</div>" +
        "<div><b>" + esc(x.leads == null ? "0" : x.leads) + "</b>Sales / sign-ups</div>" +
        "<div><b>" + money(x.revenue_gbp) + "</b>Money in</div></div>" +
        '<div class="next"><b>Next step:</b> ' + esc(x.next_step || "Deciding") + "</div></article>";
    }).join("") : '<section class="card"><h2>My businesses</h2><p class="empty">No businesses launched yet. The first ones are being researched now.</p></section>';

    var q = d.queue || [];
    $("queue").innerHTML = q.length ? q.map(function (x, i) {
      return "<li><span>" + (i + 1) + ".</span><span>" + esc(typeof x === "string" ? x : x.text) + "</span></li>";
    }).join("") : '<li class="empty">Nothing queued.</li>';

    $("accounts").innerHTML = (d.accounts || []).map(function (a) {
      var ok = /signed in/i.test(a.status);
      return '<div class="acc"><span>' + esc(a.name) + (a.note ? ' <span class="sub">· ' + esc(a.note) + "</span>" : "") +
        '</span><span class="' + (ok ? "ok" : "no") + '">' + esc(a.status) + "</span></div>";
    }).join("");

    $("ver").textContent = "Screen version " + (d.ui_version || 1);
  }

  function load() {
    return fetch(DATA_URL + "?t=" + Date.now(), { cache: "no-store" })
      .then(function (r) { if (!r.ok) throw new Error(r.status); return r.json(); })
      .then(function (d) {
        // If the screen design changed online, reload once to pick it up (no new app install needed).
        if (loadedUiVersion !== null && d.ui_version && d.ui_version !== loadedUiVersion && onLiveSite) {
          location.reload();
          return;
        }
        loadedUiVersion = d.ui_version || 1;
        localStorage.setItem(CACHE_KEY, JSON.stringify(d));
        render(d);
      })
      .catch(function () {
        var cached = localStorage.getItem(CACHE_KEY);
        if (cached) { render(JSON.parse(cached)); $("updated").textContent += " · offline, showing last saved copy"; }
        else $("updated").textContent = "Can't reach the internet right now.";
      });
  }

  load();
  setInterval(load, REFRESH_MS);
  // Refresh each time the app comes back to the front.
  document.addEventListener("visibilitychange", function () { if (!document.hidden) load(); });
  window.addEventListener("focus", load);
  // Keep the "x min ago" text fresh.
  setInterval(function () {
    var c = localStorage.getItem(CACHE_KEY);
    if (c) { var d = JSON.parse(c); if (d.last_updated) $("updated").textContent = "Last updated " + ago(d.last_updated); }
  }, 60000);
})();
