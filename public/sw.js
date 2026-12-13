const CACHE_NAME = 'nimas-arcade-offline-v7';
const PRECACHE_URLS = [
  '/',
  '/index.html',
  '/manifest.json',
  '/vocab_bank.json',
  '/pytest_questions.json',
  '/arena_bank.json',
  '/bamboozle_tiles.json',
  '/piq_items.json',
  '/syntax_questions.json',
  '/meteor_targets.json',
  '/wheel_sectors.json',
  '/classroom_profiles.json',
  '/codebreaker_puzzles.json',
  '/bgm_manifest.json',
  '/wasm/space_physics.wasm',
  '/js/space3d-bundle.js',
  '/js/space3d-bundle.css'
];

self.addEventListener('install', (event) => {
  event.waitUntil(
    caches.open(CACHE_NAME).then((cache) => {
      return Promise.allSettled(
        PRECACHE_URLS.map((url) => cache.add(url).catch(() => null))
      );
    }).then(() => self.skipWaiting())
  );
});

self.addEventListener('activate', (event) => {
  event.waitUntil(
    caches.keys().then((keys) =>
      Promise.all(
        keys.map((key) => {
          if (key !== CACHE_NAME) {
            return caches.delete(key);
          }
          return null;
        })
      )
    ).then(() => self.clients.claim())
  );
});

self.addEventListener('fetch', (event) => {
  if (event.request.method !== 'GET') return;
  event.respondWith(
    fetch(event.request)
      .then((response) => {
        if (response && response.status === 200 && response.type === 'basic') {
          const clone = response.clone();
          caches.open(CACHE_NAME).then((cache) => cache.put(event.request, clone));
        }
        return response;
      })
      .catch(() => caches.match(event.request, { ignoreSearch: true }))
  );
});
