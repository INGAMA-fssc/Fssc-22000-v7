const CACHE_NAME = 'ingama-planta-v42';
const ASSETS = [
  '/',
  '/index.html',
  '/manifest.json',
  '/logo.png',
  '/icon-192.png',
  '/icon-512.png',
  '/js/core.js?v=40',
  '/js/rc-pd-01.js?v=40',
  '/js/rc-pd-02.js?v=28',
  '/js/rc-pd-03.js?v=35',
  '/js/rc-pd-04.js?v=40',
  '/js/rc-pd-05.js?v=39',
  '/js/rc-pd-06.js?v=42',
  '/js/rc-pd-07.js?v=36',
  '/js/traz-excel.js?v=42',
  '/js/calidad-cc.js?v=28',
];

self.addEventListener('install', (event) => {
  event.waitUntil(
    caches.open(CACHE_NAME).then((cache) => cache.addAll(ASSETS)).then(() => self.skipWaiting())
  );
});

self.addEventListener('activate', (event) => {
  event.waitUntil(
    caches.keys().then((keys) =>
      Promise.all(keys.filter((k) => k !== CACHE_NAME).map((k) => caches.delete(k)))
    ).then(() => self.clients.claim())
  );
});

self.addEventListener('fetch', (event) => {
  const url = new URL(event.request.url);
  // Nunca cachear llamadas a API / Supabase
  if (event.request.method !== 'GET' || url.pathname.startsWith('/api/') || url.hostname.includes('supabase.co')) {
    return;
  }
  event.respondWith(
    fetch(event.request)
      .then((res) => {
        if (res && res.status === 200) {
          const clone = res.clone();
          caches.open(CACHE_NAME).then((c) => c.put(event.request, clone));
        }
        return res;
      })
      .catch(() => caches.match(event.request).then((r) => r || caches.match('/index.html')))
  );
});
