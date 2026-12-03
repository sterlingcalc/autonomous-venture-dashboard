// Keeps a copy of the dashboard screen on the phone, so the app still opens with no signal.
// It always asks the internet first and only uses the saved copy when that fails.
// It only looks after the dashboard's own few files (the screen and the printable Venture Guide page). Everything else on this address
// (the figures in data.json, the profile and alert files, and the websites under sites/) is left completely alone.
var CACHE = "vt-screen-v4";
var FILES = ["", "index.html", "app.js", "guide.js", "mailbox.js", "profiles.js", "arthur.js", "guide.html", "icon.svg", "manifest.webmanifest",
  "icon-192.png", "icon-512.png", "icon-maskable-512.png", "apple-touch-icon.png",
  "fonts/space-grotesk.woff2", "fonts/inter.woff2", "fonts/jetbrains-mono.woff2"];
var scope = new URL(self.registration.scope);

self.addEventListener("install", function (event) {
  event.waitUntil(
    caches.open(CACHE)
      .then(function (cache) { return cache.addAll(FILES.map(function (f) { return scope.pathname + f; })); })
      .then(function () { return self.skipWaiting(); })
  );
});

self.addEventListener("activate", function (event) {
  // Clear out saved copies left by an older version of this file, then start looking after open screens.
  event.waitUntil(
    caches.keys()
      .then(function (names) {
        return Promise.all(names.filter(function (n) { return n.indexOf("vt-screen-") === 0 && n !== CACHE; })
          .map(function (n) { return caches.delete(n); }));
      })
      .then(function () { return self.clients.claim(); })
  );
});

self.addEventListener("fetch", function (event) {
  var url = new URL(event.request.url);
  if (event.request.method !== "GET" || url.origin !== scope.origin) return;
  if (url.pathname.indexOf(scope.pathname) !== 0) return;
  if (FILES.indexOf(url.pathname.slice(scope.pathname.length)) === -1) return;

  var key = url.origin + url.pathname; // ignore things like ?v=2
  event.respondWith(
    fetch(event.request, { cache: "no-cache" })
      .then(function (response) {
        if (response.ok) {
          var copy = response.clone();
          caches.open(CACHE).then(function (cache) { return cache.put(key, copy); });
        }
        return response;
      })
      .catch(function () {
        return caches.match(key).then(function (saved) { return saved || Response.error(); });
      })
  );
});

// ---------- Arthur's push alerts ----------
// An alert arrives sealed for this device only. It carries the matter's number and, for a yes-or-no
// question, a one-use pass that lets "Approve" be sent without opening the app.

self.addEventListener("push", function (event) {
  var d = {};
  try { d = event.data ? event.data.json() : {}; } catch (e) { d = {}; }
  var actions = d.issue ? [{ action: "call", title: "Answer Call" }] : [];
  if (d.issue && d.approve) actions.push({ action: "approve", title: "Approve" });
  event.waitUntil(self.registration.showNotification(d.title || "Arthur", {
    body: d.body || "Something needs you.",
    tag: "arthur-" + (d.issue || "note"),
    renotify: true,
    requireInteraction: !!d.issue,
    icon: scope.pathname + "icon-192.png",
    badge: scope.pathname + "icon-192.png",
    data: { issue: d.issue || null, approve: d.approve || null },
    actions: actions
  }));
});

function arthurSay(title, body, issue) {
  return self.registration.showNotification(title, { body: body, tag: "arthur-result-" + issue, icon: scope.pathname + "icon-192.png", data: { issue: null, approve: null } });
}

// Opens the app on the call, or tells an app that is already open to start it.
function arthurCall(issue) {
  var address = scope.pathname + (issue ? "?autostart=call&issue=" + issue : "");
  return self.clients.matchAll({ type: "window", includeUncontrolled: true }).then(function (list) {
    for (var i = 0; i < list.length; i++) {
      if (list[i].url.indexOf(scope.origin + scope.pathname) === 0 && "focus" in list[i]) {
        if (issue) list[i].postMessage({ arthur: "call", issue: issue });
        return list[i].focus();
      }
    }
    return self.clients.openWindow(address);
  });
}

function arthurApprove(issue, pass) {
  return fetch(scope.pathname + "arthur.config.json", { cache: "no-cache" })
    .then(function (r) { return r.json(); })
    .then(function (c) {
      var worker = String((c && c.worker) || "").replace(/\/+$/, "");
      if (worker.indexOf("https://") !== 0) throw new Error("no server");
      return fetch(worker + "/approve", { method: "POST", headers: { "content-type": "application/json" }, body: JSON.stringify({ issue: issue, token: pass }) });
    })
    .then(function (r) {
      if (r.ok) return arthurSay("Approved", "Recorded on #" + issue + ". Arthur will carry on.", issue);
      return arthurSay("Not approved", r.status === 409 ? "#" + issue + " is no longer waiting." : "That did not go through. Tap to open the app.", issue);
    })
    .catch(function () { return arthurSay("Not approved", "No connection. Tap to open the app and try again.", issue); });
}

self.addEventListener("notificationclick", function (event) {
  var d = event.notification.data || {};
  event.notification.close();
  if (event.action === "approve" && d.issue && d.approve) { event.waitUntil(arthurApprove(d.issue, d.approve)); return; }
  event.waitUntil(arthurCall(d.issue));
});
