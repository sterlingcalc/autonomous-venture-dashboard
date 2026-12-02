// Keeps a copy of the dashboard screen on the phone, so the app still opens with no signal.
// It always asks the internet first and only uses the saved copy when that fails.
// It only looks after the dashboard's own few files (the screen and the printable Venture Guide page). Everything else on this address
// (the figures in data.json, the profile and alert files, and the websites under sites/) is left completely alone.
var CACHE = "vt-screen-v3";
var FILES = ["", "index.html", "app.js", "guide.js", "mailbox.js", "profiles.js", "guide.html", "icon.svg", "manifest.webmanifest",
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
