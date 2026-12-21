// Guarda el juego para que abra sin internet. Cambiá VERSION en cada actualización.
const VERSION = 'imperio-v019-aparte';
const FILES = ['./', './index.html', './manifest.json', './icon-192.png', './icon-512.png', './assets/fondos/aldea.jpg', './assets/fondos/aldea-mini.jpg', './assets/fondos/territorios.jpg', './assets/fondos/menu.jpg'];
self.addEventListener('install', e => {
  e.waitUntil(caches.open(VERSION).then(c => c.addAll(FILES)).then(() => self.skipWaiting()));
});
self.addEventListener('activate', e => {
  e.waitUntil(caches.keys().then(keys => Promise.all(keys.filter(k => k !== VERSION).map(k => caches.delete(k)))).then(() => self.clients.claim()));
});
self.addEventListener('fetch', e => {
  if (e.request.method !== 'GET') return;
  // Primero la red (para recibir actualizaciones), y si no hay conexión, la copia guardada.
  e.respondWith(
    fetch(e.request).then(r => {
      const copy = r.clone();
      caches.open(VERSION).then(c => c.put(e.request, copy)).catch(() => {});
      return r;
    }).catch(() => caches.match(e.request))
  );
});
