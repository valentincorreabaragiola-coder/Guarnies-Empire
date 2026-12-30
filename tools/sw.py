# Arma los tres sw.js (raíz, v019 y v020) que guardan el juego en el celular.
# Cada imagen y cada música lleva la huella de su contenido: al actualizar, el celular baja solo lo que cambió.
# uso: python3 tools/sw.py      (correrlo antes de subir cada versión)
import os, hashlib, json
R=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'); V=os.path.join(R,'v020')
A={}
for d,_,fs in os.walk(os.path.join(V,'assets')):
    for f in sorted(fs):
        if f.endswith('.md'): continue
        p=os.path.join(d,f); A[os.path.relpath(p,V).replace(os.sep,'/')]=hashlib.sha1(open(p,'rb').read()).hexdigest()[:10]
A=dict(sorted(A.items()))
# lo que se baja de entrada para jugar sin internet; el resto se guarda la primera vez que se usa
YA=[k for k in A if k.split('/')[1] in('aldea','historia','intro','letras') or k in('assets/fondos/aldea.jpg','assets/fondos/aldea-mini.jpg','assets/fondos/territorios.jpg','assets/fondos/menu.jpg','assets/musica/tema.ogg','assets/musica/aldea.ogg')]
cod=hashlib.sha1((json.dumps(A)+''.join(open(os.path.join(V,f),encoding='utf8').read() for f in('index.html','campana.js','duelo.js'))).encode()).hexdigest()[:8]
T='''// Guarda el juego para que abra sin internet. Este archivo lo arma tools/sw.py: no se edita a mano.
const VERSION='@P@@C@',ARTE='imperio-arte',JUEGO=new URL('@J@',self.registration.scope).href;
const BASE=@B@;
const A=@A@;
const YA=@Y@;
const llave=k=>JUEGO+k+'?h='+A[k];
async function trae(k){const c=await caches.open(ARTE),v=await c.match(llave(k));if(v)return v;const r=await fetch(JUEGO+k,{cache:'no-cache'});if(r.ok)await c.put(llave(k),r.clone()).catch(()=>{});return r;}
self.addEventListener('install',e=>{e.waitUntil(caches.open(VERSION).then(c=>c.addAll(BASE.map(u=>new Request(u,{cache:'no-cache'})))).then(async()=>{for(let i=0;i<YA.length;i+=4)await Promise.all(YA.slice(i,i+4).map(k=>trae(k).catch(()=>{})));}).then(()=>self.skipWaiting()));});
self.addEventListener('activate',e=>{e.waitUntil((async()=>{
  for(const k of await caches.keys())if(k!==VERSION&&@D@)await caches.delete(k);
  const c=await caches.open(ARTE),ok=new Set(Object.keys(A).map(llave));for(const r of await c.keys())if(!ok.has(r.url))await c.delete(r);   // arte viejo
  await self.clients.claim();})());});
// Partidas guardadas > Bajar todo: guarda cada dibujo y cada música para jugar sin internet
self.addEventListener('message',e=>{if(!e.data||e.data.tipo!=='baja-todo'||!e.ports[0])return;const p=e.ports[0];e.waitUntil((async()=>{const K=Object.keys(A);let n=0,mal=0;for(let i=0;i<K.length;i+=4){await Promise.all(K.slice(i,i+4).map(async k=>{try{const r=await trae(k);if(!r.ok)mal++;}catch(_){mal++;}n++;}));p.postMessage({n,t:K.length});}p.postMessage({fin:1,mal});})());});
self.addEventListener('fetch',e=>{if(e.request.method!=='GET')return;const u=e.request.url.split(/[?#]/)[0],k=u.startsWith(JUEGO)?decodeURI(u.slice(JUEGO.length)):'';
  if(A[k]){e.respondWith(trae(k));return;}
  if(new URL(u).origin!==location.origin)return;
  e.respondWith(primero(e));});
// El juego: se pide lo último, pero si la red falla o tarda más de 2,5 segundos se abre la copia guardada (y lo nuevo queda para la próxima).
let flojo=0;      // cuándo falló la red por última vez: si fue recién, ya no se la espera
async function primero(e){const v=await caches.match(e.request,{ignoreSearch:true});
  if(!v){const r=await fetch(e.request);if(r.ok){const c=await caches.open(VERSION);await c.put(e.request,r.clone()).catch(()=>{});}return r;}
  const red=fetch(e.request.url,{cache:'no-cache',signal:AbortSignal.timeout(20000)}).then(async r=>{if(r.ok){const c=await caches.open(VERSION);await c.put(e.request,r.clone()).catch(()=>{});}return r;});
  e.waitUntil(red.catch(()=>{}));
  return Promise.race([red.then(r=>r.ok?r:v).catch(()=>v),new Promise(y=>setTimeout(()=>{flojo=Date.now();y(v);},Date.now()-flojo<20000?0:2500))]);}
'''
for dest,pre,j,base,d in((os.path.join(R,'sw.js'),'imperio-raiz-','v020/',['./','./index.html','./manifest.json','./icon-192.png','./icon-512.png','v020/index.html','v020/campana.js','v020/duelo.js'],"(k.startsWith('imperio-raiz-')||k.startsWith('imperio-v0.'))"),
                      (os.path.join(V,'sw.js'),'imperio-v020-','./',['./','./index.html','./campana.js','./duelo.js','./manifest.json','./icon-192.png','./icon-512.png'],"k.startsWith('imperio-v020')"),
                      (os.path.join(R,'v019','sw.js'),'imperio-v019-','../v020/',['./','./index.html','./manifest.json','./icon-192.png','./icon-512.png','../v020/index.html','../v020/campana.js','../v020/duelo.js'],"k.startsWith('imperio-v019')")):
    s=T
    for a,b in(('@P@',pre),('@C@',cod),('@J@',j),('@B@',json.dumps(base)),('@A@',json.dumps(A,separators=(',',':'))),('@Y@',json.dumps(YA,separators=(',',':'))),('@D@',d)): s=s.replace(a,b)
    open(dest,'w',encoding='utf8').write(s)
print(cod,len(A),'archivos;',len(YA),'de entrada:',round(sum(os.path.getsize(os.path.join(V,k)) for k in YA)/1e6,2),'MB')
