// Venture Tracker: reads data.json live, draws the cards, and keeps itself fresh.
// It checks for new figures when opened, when pulled down, and every minute while open.
// The saved copy on the phone is only shown when the internet cannot be reached.
(function () {
  "use strict";

  // When running inside the phone app, always read the live copy online.
  var LIVE_BASE = "https://sterlingcalc.github.io/autonomous-venture-dashboard/";
  var onLiveSite = location.hostname.indexOf("github.io") !== -1;
  // Public copy: needs no sign-in, can be a minute or two behind.
  var PUBLIC_URL = (onLiveSite ? "" : LIVE_BASE) + "data.json";
  // Straight from GitHub: used when a read-only token has been saved in Settings.
  var API_URL = "https://api.github.com/repos/sterlingcalc/autonomous-venture-dashboard/contents/data.json?ref=main";
  var REFRESH_MS = 60 * 1000;
  var TIMEOUT_MS = 10 * 1000;
  var CACHE_KEY = "vt-data";
  var SYNCED_KEY = "vt-synced-at";
  var TOKEN_KEY = "vt-github-token";

  var loadedUiVersion = null;
  var current = null;        // the figures on screen
  var syncState = "checking"; // checking | ok | offline
  var tokenState = "unknown"; // unknown | none | checking | ok | rejected | limited | failed
  var inFlight = null;
  // The Venture Guide helpers (guide.js). If that file did not load, the guides are simply left out.
  var Guide = window.VentureGuide || null;
  var guideInApp = Guide ? Guide.inApp() : false;
  var openGuides = {};       // which guides are unfolded, so a refresh does not fold them shut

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
  var getToken = function () { return (store.get(TOKEN_KEY) || "").trim(); };

  // Theme: follows the phone by default; the button in Settings cycles auto → light → dark.
  var themes = ["auto", "light", "dark"];
  function applyTheme(t) {
    if (t === "auto") document.documentElement.removeAttribute("data-theme");
    else document.documentElement.setAttribute("data-theme", t);
    $("theme").textContent = t === "auto" ? "◐ Auto" : t === "light" ? "☀ Light" : "☾ Dark";
  }
  var theme = store.get("vt-theme") || "auto";
  if (themes.indexOf(theme) === -1) theme = "auto";
  applyTheme(theme);
  $("theme").addEventListener("click", function () {
    theme = themes[(themes.indexOf(theme) + 1) % themes.length];
    store.set("vt-theme", theme);
    applyTheme(theme);
  });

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
        (syncState === "offline" ? " · showing the copy saved on this phone" : "");
    } else if (syncState === "offline") {
      $("updated").textContent = "Can't reach the internet right now.";
    }
  }

  function paintTokenStatus() {
    var token = getToken();
    var text;
    if (!token) text = "No token saved. Using the public copy.";
    else if (tokenState === "ok") text = "Token saved and working (ends in " + token.slice(-4) + "). Reading straight from GitHub.";
    else if (tokenState === "rejected") text = "GitHub did not accept this token. It may be mistyped or out of date. Using the public copy for now.";
    else if (tokenState === "limited") text = "GitHub is limiting this token for the moment. Using the public copy for now.";
    else if (tokenState === "failed") text = "GitHub could not be reached with the token just now. Using the public copy for now.";
    else if (tokenState === "checking") text = "Checking the token…";
    else text = "Token saved (ends in " + token.slice(-4) + "). It will be used as soon as the phone is online.";
    $("token-status").textContent = text;
    $("token-clear").classList.toggle("hidden", !token);
    $("token").placeholder = token ? "Paste a new token to replace it" : "Paste your token here";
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
      ? '<a class="iconbtn primary guide-dl" href="' + esc(Guide.pageUrl(id, { browser: true, print: true })) + '">'
      : '<a class="iconbtn primary guide-dl" href="' + esc(Guide.pageUrl(id, { print: true })) + '" target="_blank" rel="noopener">';
    return '<details class="guide" data-guide="' + esc(id) + '"' + (openGuides[id] ? " open" : "") + ">" +
      "<summary><span>Venture Guide</span></summary>" +
      '<div class="guide-body">' + Guide.sectionsHtml(x.playbook, false) +
      link + "Download Printable Guide</a>" +
      '<p class="sales-note">' + (guideInApp
        ? "Opens a clean copy in your phone's browser. Choose \"Save as PDF\" there to keep it on your phone."
        : "Opens a clean copy and the print screen. Choose \"Save as PDF\" to keep it on your phone.") +
      (updated ? " Guide last updated " + esc(updated) + "." : "") + "</p></div></details>";
  }

  function render(d) {
    current = d;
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

    var sales = d.sales && typeof d.sales === "object" ? d.sales : null;
    $("sales").classList.toggle("hidden", !sales);
    $("sales-body").innerHTML = sales ? salesHtml(sales) : "";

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
      // Shops linked to this business by name show their own sales line.
      var shopLines = ((sales && sales.platforms) || []).filter(function (p) {
        return p.status === "connected" && p.venture && p.venture === x.name;
      }).map(function (p) {
        var m = p.last_30_days || {};
        return '<div class="shop-sales"><b>' + esc(cash(m.total, sales.currency)) + "</b> from " + esc(orders(m.orders)) +
          " in the last 30 days (" + esc(p.name) + ")</div>";
      }).join("");
      return '<article class="card venture"><div class="top"><h3>' + esc(x.name) + '</h3><span class="pill ' + cls + '">' +
        esc(x.status) + "</span></div>" +
        (x.what ? '<div class="next" style="margin-top:4px">' + esc(x.what) + "</div>" : "") +
        '<div class="row3"><div><b>' + esc(x.visitors == null ? "0" : x.visitors) + "</b>Visitors</div>" +
        "<div><b>" + esc(x.leads == null ? "0" : x.leads) + "</b>Sales / sign-ups</div>" +
        "<div><b>" + money(x.revenue_gbp) + "</b>Money in</div></div>" + shopLines +
        '<div class="next"><b>Next step:</b> ' + esc(x.next_step || "Deciding") + "</div>" + guideHtml(x) + "</article>";
    }).join("") : '<section class="card"><h2>My businesses</h2><p class="empty">No businesses launched yet. The first ones are being researched now.</p></section>';

    var q = d.queue || [];
    $("queue").innerHTML = q.length ? q.map(function (x, i) {
      return "<li><span>" + (i + 1) + ".</span><span>" + esc(typeof x === "string" ? x : x.text) + "</span></li>";
    }).join("") : '<li class="empty">Nothing queued.</li>';

    $("accounts").innerHTML = (d.accounts || []).map(function (a) {
      var ok = /signed in|connected/i.test(a.status);
      return '<div class="acc"><span>' + esc(a.name) + (a.note ? ' <span class="sub">· ' + esc(a.note) + "</span>" : "") +
        '</span><span class="' + (ok ? "ok" : "no") + '">' + esc(a.status) + "</span></div>";
    }).join("");

    $("ver").textContent = "Screen version " + (d.ui_version || 1);
  }

  // Remember which guides are unfolded ("toggle" does not bubble, so listen on the way down).
  $("ventures").addEventListener("toggle", function (e) {
    var el = e.target;
    if (el && el.getAttribute && el.getAttribute("data-guide")) openGuides[el.getAttribute("data-guide")] = el.open;
  }, true);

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

  // Tries GitHub directly when a token is saved, then falls back to the public copy.
  function fetchLive() {
    var token = getToken();
    var fromPublic = function () { return fetchJson(PUBLIC_URL + "?t=" + Date.now()); };
    if (!token) { tokenState = "none"; return fromPublic(); }
    return fetchJson(API_URL, { Accept: "application/vnd.github.raw", Authorization: "Bearer " + token })
      .then(function (d) { tokenState = "ok"; return d; })
      .catch(function (err) {
        var problem = err.status === 401 ? "rejected" : (err.status === 403 || err.status === 429) ? "limited" : "failed";
        return fromPublic().then(
          function (d) { tokenState = problem; return d; },
          function (e) { tokenState = err.status ? problem : "unknown"; throw e; }
        );
      });
  }

  function load(showChecking) {
    if (inFlight) return inFlight;
    if (showChecking) { syncState = "checking"; paintStatus(); }
    inFlight = fetchLive()
      .then(function (d) {
        // If the screen design changed online, reload once to pick it up (no new app install needed).
        if (loadedUiVersion !== null && d.ui_version && d.ui_version !== loadedUiVersion && onLiveSite) {
          location.reload();
          return;
        }
        loadedUiVersion = d.ui_version || 1;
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
        paintTokenStatus();
      });
    return inFlight;
  }

  // ---------- settings ----------

  var dialog = $("settings");
  var dialogOpen = function () { return dialog.hasAttribute("open"); };
  $("open-settings").addEventListener("click", function () {
    paintTokenStatus();
    if (dialog.showModal) dialog.showModal(); else dialog.setAttribute("open", "");
  });
  $("close-settings").addEventListener("click", function () {
    $("token").value = "";
    if (dialog.close) dialog.close(); else dialog.removeAttribute("open");
  });
  $("token-save").addEventListener("click", function () {
    var value = $("token").value.replace(/\s+/g, "");
    if (!value) { $("token-status").textContent = "Paste a token into the box first."; return; }
    store.set(TOKEN_KEY, value);
    $("token").value = "";
    tokenState = "checking";
    paintTokenStatus();
    (inFlight || Promise.resolve()).then(function () { tokenState = "checking"; return load(true); });
  });
  $("token-clear").addEventListener("click", function () {
    store.remove(TOKEN_KEY);
    $("token").value = "";
    tokenState = "none";
    paintTokenStatus();
    (inFlight || Promise.resolve()).then(function () { return load(true); });
  });

  // ---------- refreshing ----------

  $("refresh").addEventListener("click", function () { load(true); });

  // Pull down from the top of the page to refresh.
  var ptr = $("ptr"), ptrText = $("ptr-text");
  var PULL_NEEDED = 70, PULL_MAX = 96;
  var startY = null, pulled = 0;
  function closePull() { ptr.classList.remove("pulling"); ptr.style.height = "0px"; pulled = 0; startY = null; }
  document.addEventListener("touchstart", function (e) {
    startY = (e.touches.length === 1 && window.scrollY <= 0 && !dialogOpen() && !inFlight) ? e.touches[0].clientY : null;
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

  load(true);
  // Every minute while the app is open and on screen.
  setInterval(function () { if (!document.hidden) load(); }, REFRESH_MS);
  // And each time the app comes back to the front.
  document.addEventListener("visibilitychange", function () { if (!document.hidden) load(); });
  window.addEventListener("focus", function () { load(); });
  window.addEventListener("online", function () { load(); });
  // Keep the "x min ago" wording fresh between checks.
  setInterval(paintStatus, 15000);

  // On the live site, keep a copy of the screen itself so the app still opens with no signal.
  if (onLiveSite && "serviceWorker" in navigator) {
    navigator.serviceWorker.register("sw.js").catch(function () { /* the app works without it */ });
  }
})();
