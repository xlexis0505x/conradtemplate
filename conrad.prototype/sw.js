const CACHE_NAME = 'conrad-static-v4';
const IMMUTABLE_PREFIXES = ['/assets/', '/_external/', '/models/', '/draco/', '/data/', '/js/', '/css/'];
const ROOT_ENGINES = ['/bio-relay-engine.js', '/dispenser-engine.js', '/globe-engine.js'];

self.addEventListener('install', (event) => {
  self.skipWaiting();
});

self.addEventListener('activate', (event) => {
  event.waitUntil(
    caches.keys().then((keys) =>
      Promise.all(keys.filter((k) => k !== CACHE_NAME).map((k) => caches.delete(k)))
    ).then(() => self.clients.claim())
  );
});

self.addEventListener('fetch', (event) => {
  const req = event.request;
  if (req.method !== 'GET') return;

  const url = new URL(req.url);
  if (url.origin !== self.location.origin) return;

  const path = url.pathname;
  const isImmutable = IMMUTABLE_PREFIXES.some((prefix) => path.includes(prefix)) ||
    ROOT_ENGINES.some((engine) => path.endsWith(engine));
  if (!isImmutable) return;

  // Stale-while-revalidate for large static assets (bypasses GitHub Pages 600s max-age on repeat visits)
  event.respondWith(
    caches.open(CACHE_NAME).then((cache) =>
      cache.match(req).then((cached) => {
        const networkFetch = fetch(req)
          .then((res) => {
            if (res && res.status === 200 && res.type === 'basic') {
              cache.put(req, res.clone());
            }
            return res;
          })
          .catch(() => cached);
        return cached || networkFetch;
      })
    )
  );
});
