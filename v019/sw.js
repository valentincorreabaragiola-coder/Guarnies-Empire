// Guarda el juego para que abra sin internet. Cambiá VERSION en cada actualización.
const VERSION = 'imperio-v019-22';
const FILES = ['./', './index.html', './manifest.json', './icon-192.png', './icon-512.png', '../v020/index.html', '../v020/assets/fondos/aldea.jpg', '../v020/assets/fondos/aldea-mini.jpg', '../v020/assets/fondos/territorios.jpg', '../v020/assets/fondos/menu.jpg', '../v020/assets/aldea/cabildo.webp', '../v020/assets/aldea/templo.webp', '../v020/assets/aldea/universidad.webp', '../v020/assets/aldea/casa_comunal.webp', '../v020/assets/aldea/barracas.webp', '../v020/assets/aldea/arqueros.webp', '../v020/assets/aldea/curacion.webp', '../v020/assets/aldea/torre.webp', '../v020/assets/aldea/puerto.webp', '../v020/assets/aldea/aldea_vecina.webp', '../v020/assets/aldea/muro_fondo.webp', '../v020/assets/aldea/muro_frente.webp', '../v020/assets/aldea/gente.webp', '../v020/assets/historia/velas.jpg', '../v020/assets/historia/fuerte.jpg', '../v020/assets/musica/tema.mp3', '../v020/assets/musica/aldea.mp3'];
self.addEventListener('install', e => {
  e.waitUntil(caches.open(VERSION).then(c => c.addAll(FILES)).then(() => self.skipWaiting()));
});
self.addEventListener('activate', e => {
  e.waitUntil(caches.keys().then(keys => Promise.all(keys.filter(k => k !== VERSION && (k.startsWith('imperio-v019-'))).map(k => caches.delete(k)))).then(() => self.clients.claim()));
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
