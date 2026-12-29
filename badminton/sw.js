// Serves the app from the phone, so it opens with no signal.
// Change VERSION whenever a file in this folder changes, so phones pick up the update.
const PREFIX = 'badminton-score-';
const VERSION = PREFIX + '3';
const FILES = ['./', 'manifest.webmanifest', 'icon-180.png', 'icon-192.png', 'icon-512.png'];

self.addEventListener('install', e => {
  e.waitUntil(caches.open(VERSION)
    .then(c => c.addAll(FILES.map(f => new Request(f, {cache: 'reload'}))))
    .then(() => self.skipWaiting()));
});

self.addEventListener('activate', e => {
  // The site's other pages share this cache storage: remove only this app's old copies.
  e.waitUntil(caches.keys()
    .then(keys => Promise.all(keys.filter(k => k.startsWith(PREFIX) && k !== VERSION).map(k => caches.delete(k))))
    .then(() => self.clients.claim()));
});

self.addEventListener('fetch', e => {
  if (e.request.method !== 'GET') return;
  e.respondWith((async () => {
    const cache = await caches.open(VERSION);
    const hit = await cache.match(e.request.mode === 'navigate' ? './' : e.request, {ignoreSearch: true});
    return hit || fetch(e.request);
  })());
});
