// Venture Guide: the plain-English "playbook" kept on each business in data.json.
// This one file is shared by the dashboard (app.js) and the printable page (guide.html),
// so both always show the same five sections in the same order.
(function () {
  "use strict";

  var LIVE_PATH = "sterlingcalc.github.io/autonomous-venture-dashboard/";

  // The five sections, in the order they are shown. "key" is the field name inside "playbook".
  var SECTIONS = [
    { key: "what_it_does", title: "What it does" },
    { key: "how_it_makes_money", title: "How it makes money" },
    { key: "what_was_built", title: "What was built and where it lives" },
    { key: "how_it_runs", title: "How it runs automatically" },
    { key: "what_you_need_to_do", title: "What you need to do (if anything)", empty: "Nothing right now." }
  ];

  function esc(s) {
    return String(s == null ? "" : s).replace(/[&<>"']/g, function (c) {
      return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c];
    });
  }

  // "Fair Notice" -> "fair-notice". Used when a business has no "id" of its own.
  function slug(name) {
    return String(name || "").toLowerCase().replace(/[^a-z0-9]+/g, "-").replace(/^-+|-+$/g, "");
  }
  function idOf(venture) { return (venture && (venture.id || slug(venture.name))) || ""; }

  function hasGuide(venture) {
    return !!(venture && venture.playbook && typeof venture.playbook === "object");
  }

  // One line of a section. A line is plain text, or { "text": "...", "link": "https://..." }.
  // On the dashboard a link becomes a small "Open" button; on the printable page the address is written out.
  function lineHtml(item, printed) {
    if (item == null) return "";
    if (typeof item !== "object") return esc(item);
    var text = esc(item.text || "");
    var link = /^https?:\/\//i.test(item.link || "") ? String(item.link) : "";
    if (!link) return text;
    if (printed) {
      return text + ' <a class="g-url" href="' + esc(link) + '">' + esc(link.replace(/^https?:\/\//i, "")) + "</a>";
    }
    return text + ' <a href="' + esc(link) + '" target="_blank" rel="noopener">Open</a>';
  }

  // The five numbered sections as HTML. Pass printed = true for the printable page.
  function sectionsHtml(playbook, printed) {
    playbook = playbook || {};
    return SECTIONS.map(function (s, i) {
      var value = playbook[s.key];
      var lines = Array.isArray(value) ? value : (value == null || value === "" ? [] : [value]);
      lines = lines.filter(function (x) { return x != null && x !== ""; });
      var body;
      if (!lines.length) body = "<p>" + esc(s.empty || "Not written yet.") + "</p>";
      else if (lines.length === 1) body = "<p>" + lineHtml(lines[0], printed) + "</p>";
      else body = "<ul>" + lines.map(function (x) { return "<li>" + lineHtml(x, printed) + "</li>"; }).join("") + "</ul>";
      return '<section class="g-sec"><h4><span class="g-num">' + (i + 1) + "</span><span>" + esc(s.title) + "</span></h4>" + body + "</section>";
    }).join("");
  }

  function updatedText(playbook) {
    var d = new Date(playbook && playbook.updated);
    return isNaN(d) ? "" : d.toLocaleDateString("en-GB", { day: "numeric", month: "long", year: "numeric" });
  }

  // True inside the Android app (and other apps that show web pages in their own window).
  // Those windows cannot print or save a PDF, so the printable page has to open in the phone's browser.
  function inApp() {
    var c = window.Capacitor;
    try { if (c && typeof c.isNativePlatform === "function" && c.isNativePlatform()) return true; } catch (e) { /* ignore */ }
    return /; wv\)/.test(navigator.userAgent || "");
  }

  // Address of the printable page for one business (or for every business when id is empty).
  // "browser" gives the full address starting http://. The Android app keeps https:// pages of this
  // site inside itself, but hands any other kind of address to the phone's browser, which is where
  // "Save as PDF" works. GitHub then moves the browser on to the safe https:// address by itself.
  function pageUrl(id, opts) {
    opts = opts || {};
    var query = [];
    if (id) query.push("venture=" + encodeURIComponent(id));
    if (opts.print) query.push("print=1");
    var page = "guide.html" + (query.length ? "?" + query.join("&") : "");
    return opts.browser ? "http://" + LIVE_PATH + page : page;
  }

  window.VentureGuide = {
    SECTIONS: SECTIONS, esc: esc, slug: slug, idOf: idOf, hasGuide: hasGuide,
    sectionsHtml: sectionsHtml, updatedText: updatedText, inApp: inApp, pageUrl: pageUrl
  };
})();
