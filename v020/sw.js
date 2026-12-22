// Guarda el juego para que abra sin internet. Cambiá VERSION en cada actualización.
const VERSION = 'imperio-v020-isometrica';
const FILES = ['./', './index.html', './manifest.json', './icon-192.png', './icon-512.png', './assets/fondos/aldea.jpg', './assets/fondos/aldea-mini.jpg', './assets/fondos/territorios.jpg', './assets/fondos/menu.jpg', './assets/aldea/cabildo.webp', './assets/aldea/templo.webp', './assets/aldea/universidad.webp', './assets/aldea/casa_comunal.webp', './assets/aldea/barracas.webp', './assets/aldea/arqueros.webp', './assets/aldea/curacion.webp', './assets/aldea/torre.webp', './assets/aldea/puerto.webp', './assets/aldea/aldea_vecina.webp', './assets/aldea/muro_fondo.webp', './assets/aldea/muro_frente.webp', './assets/aldea/gente.webp'];
self.addEventListener('install', e => {
  e.waitUntil(caches.open(VERSION).then(c => c.addAll(FILES)).then(() => self.skipWaiting()));
});
self.addEventListener('activate', e => {
  e.waitUntil(caches.keys().then(keys => Promise.all(keys.filter(k => k !== VERSION && k.startsWith('imperio-v020')).map(k => caches.delete(k)))).then(() => self.clients.claim()));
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
