// Guarda el juego para que abra sin internet. Cambiá VERSION en cada actualización.
const VERSION = 'imperio-v020-4';
const FILES = ['./', './index.html', './manifest.json', './icon-192.png', './icon-512.png', './assets/fondos/aldea.jpg', './assets/fondos/aldea-mini.jpg', './assets/fondos/territorios.jpg', './assets/fondos/menu.jpg', './assets/aldea/cabildo.webp', './assets/aldea/templo.webp', './assets/aldea/universidad.webp', './assets/aldea/casa_comunal.webp', './assets/aldea/barracas.webp', './assets/aldea/arqueros.webp', './assets/aldea/curacion.webp', './assets/aldea/torre.webp', './assets/aldea/puerto.webp', './assets/aldea/aldea_vecina.webp', './assets/aldea/muro_fondo.webp', './assets/aldea/muro_frente.webp', './assets/aldea/gente.webp', './assets/historia/velas.jpg', './assets/historia/fuerte.jpg', './assets/musica/tema.mp3', './assets/musica/aldea.mp3'];
self.addEventListener('install', e => {
  e.waitUntil(caches.open(VERSION).then(c => c.addAll(FILES)).then(() => self.skipWaiting()));
});
self.addEventListener('activate', e => {
  e.waitUntil(caches.keys().then(keys => Promise.all(keys.filter(k => k !== VERSION && k.startsWith('imperio-v020')).map(k => caches.delete(k)))).then(() => self.clients.claim()));
});
self.addEventListener('fetch', e => {
  if (e.request.method !== 'GET') return;
  const net = () => fetch(e.request).then(r => {
    if (r.ok || r.type === 'opaque') { const copy = r.clone(); caches.open(VERSION).then(c => c.put(e.request, copy)).catch(() => {}); }
    return r;
  });
  // Imágenes y música: primero la copia guardada, así no se vuelven a bajar cada vez (se renuevan al cambiar VERSION).
  if (/\.(webp|jpg|png|svg|woff2|mp3)$/.test(new URL(e.request.url).pathname)) {
    e.respondWith(caches.open(VERSION).then(c => c.match(e.request)).then(r => r || net()));
    return;
  }
  // El resto: primero la red (para recibir actualizaciones), y si no hay conexión, la copia guardada.
  e.respondWith(net().catch(() => caches.match(e.request)));
});
