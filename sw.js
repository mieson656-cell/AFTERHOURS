const CACHE = "d3n-afterhours-v2";
const CORE = ["./", "./index.html", "./manifest.webmanifest", "./icon.svg", ...Array.from({length:8}, (_,i) => "./wallpapers/" + String(i+1).padStart(2,"0") + ".svg")];
self.addEventListener("install", event => {
  event.waitUntil(caches.open(CACHE).then(cache => cache.addAll(CORE.map(path => new Request(path, {cache: "reload"})))).then(() => self.skipWaiting()));
});
self.addEventListener("activate", event => {
  event.waitUntil(caches.delete("d3n-afterhours-v1").then(() => self.clients.claim()));
});
self.addEventListener("fetch", event => {
  if (event.request.method !== "GET") return;
  event.respondWith(caches.match(event.request, {cacheName: CACHE}).then(cached => cached || fetch(event.request).then(response => {
    if (response.ok && new URL(event.request.url).origin === self.location.origin) {
      const copy = response.clone();
      caches.open(CACHE).then(cache => cache.put(event.request, copy));
    }
    return response;
  }).catch(() => caches.match("./index.html", {cacheName: CACHE}))));
});
