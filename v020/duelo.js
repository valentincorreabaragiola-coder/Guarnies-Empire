// ===================== DUELO DE JEFES =====================
// Minijuego en tiempo real, puro gesto: un toque golpea, deslizar esquiva y el dedo apretado suelta el especial.
// El rival siempre avisa antes de pegar. Se carga recién cuando se abre.
(function(){
const {$,show,toast}=window.__juego,V='assets/duelo/',W=844,H=390,rnd=Math.random,quieto=matchMedia('(prefers-reduced-motion:reduce)');
const POSE='q1 q2 avi gol gol2 esq rec car esp rod vic'.split(' '),CW=380,CH=270,PX=150,PY=248,SUELO=358;
const JEFE={
 arac:{n:'Aracaré',d:'Cacique cario',a:'Macana y arco',esp:'Flecha certera',tiro:1},
 irala:{n:'Irala',d:'Capitán español',a:'Espada y rodela',esp:'Estocada a fondo'}};
const DUELO=[
 {id:'ara',a:'arac',b:'irala',f:'rio',t:'Aracaré contra Irala',an:'1542 · Río Paraguay',
  h:'En 1542, Aracaré se plantó contra las expediciones que salían de Asunción. El gobernador Cabeza de Vaca mandó ejecutarlo, e Irala cumplió la orden. Su hermano, el cacique Tabaré, encabezó después un gran alzamiento.'},
 {id:'zap',t:'Zapicán contra Garay',an:'1574 · Banda Oriental'},
 {id:'mbo',t:'Abiarú contra Pedroso de Barros',an:'1641 · Mbororé'}];
// ---- reglas: segundos y vida. Todo lo que hace a la dificultad está en NIV, una fila por round ----
const VIDA=240,G_DUR=.29,G_PEGA=.09,E_DUR=.44,E_SALVA=.37,CARGA=.38,TIEMPO=45,A_GANAR=2;
const NIV=[{avi:.74,esp:[.75,1.35],da:36,aguanta:3,abre:1.05},{avi:.61,esp:[.60,1.15],da:41,aguanta:3,abre:.95},{avi:.52,esp:[.45,.95],da:46,aguanta:2,abre:.85}];
const K='imperio-duelo',lee=()=>{try{return JSON.parse(localStorage.getItem(K))||{};}catch(e){return {};}},gua=o=>{try{localStorage.setItem(K,JSON.stringify(o));}catch(e){}};
// ---- pantalla ----
const sec=document.createElement('section');sec.id='duelo';sec.className='screen';sec.style.cssText='background:#1c120b;touch-action:none;overflow:hidden';
const flecha='<svg aria-hidden="true" width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="#e8c77a" stroke-width="2.6" stroke-linecap="round"><path d="M15 5l-7 7 7 7"/></svg>';
sec.innerHTML='<canvas id="duCv" style="position:absolute;inset:0;width:844px;height:390px;touch-action:none"></canvas>'+
 '<button id="duSal" class="cuad panel" aria-label="Salir del duelo" style="position:absolute;left:6px;top:6px;z-index:5">'+flecha+'</button>'+
 '<button id="duPra" class="btn-wood" style="position:absolute;right:10px;bottom:10px;z-index:5;height:44px;padding:0 16px;border-radius:9px;font-weight:800;font-size:14px;display:none">Saltar práctica</button>'+
 '<div id="duAv" class="sr" role="status" aria-live="polite" style="position:absolute;width:1px;height:1px;overflow:hidden;clip-path:inset(50%)"></div>'+
 '<div id="duE" style="position:absolute;inset:0;z-index:12;display:none"></div>';
$('menu').after(sec);
const css=document.createElement('style');css.textContent='#duE{background:rgba(18,11,7,.62);padding:14px 20px;flex-direction:column;gap:10px}#duE h2{margin:0;font:400 27px/1.1 "Marcellus SC",serif;color:#fbf1dc}#duE p{margin:0;font-size:15px;line-height:1.4;color:#f0e0bd}'+
 '#duE .cb{display:flex;align-items:center;gap:12px;flex:none}#duE .cb .cuad{position:static;flex:none}#duE .fi{display:flex;gap:16px;flex:1;min-height:0;justify-content:center}'+
 '#duE .je{width:300px;padding:0;border-radius:12px;border:2px solid #7a5530;background:#2a1a10;overflow:hidden;display:flex;flex-direction:column;text-align:left;color:#fbf1dc;font-family:"Alegreya Sans",sans-serif}#duE .je:active{transform:scale(.98)}#duE .je canvas{width:296px;height:182px;flex:none;background:linear-gradient(#6f8a86,#c9a873 78%,#a5814f 78%)}#duE .je div{padding:8px 14px}#duE .je b{display:block;font:400 22px "Marcellus SC",serif;color:#f6cf7e}#duE .je small{display:block;font-size:14px;font-weight:700;color:#e6d3ac}'+
 '#duE .du{display:flex;align-items:center;gap:14px;width:100%;min-height:74px;padding:8px 18px;border-radius:10px;text-align:left;font-family:"Alegreya Sans",sans-serif}#duE .du b{display:block;font:400 20px "Marcellus SC",serif;color:#fbf1dc}#duE .du small{font-size:14px;font-weight:700;color:#e6d3ac}#duE .du span{flex:1}#duE .du em{font-style:normal;font-weight:800;font-size:14px;color:#f6cf7e}#duE .du[disabled]{opacity:1;background:#241710;border-color:#4a3420}#duE .du[disabled] b,#duE .du[disabled] small,#duE .du[disabled] em{color:#b39c78}'+
 '#duE .fin{margin:auto;width:600px;padding:18px 22px;display:flex;flex-direction:column;gap:10px}#duE .fin h2{font-size:32px;color:#f6cf7e}#duE .fin h3{margin:4px 0 0;font:400 18px "Marcellus SC",serif;color:#f6cf7e}#duE .bt{display:flex;gap:10px;margin-top:4px}#duE .bt button{flex:1;height:48px;border-radius:9px;font:800 15px "Alegreya Sans",sans-serif}';
document.head.appendChild(css);
const cv=$('duCv'),c=cv.getContext('2d'),E=$('duE');let DP=1;
const IM={};function im(n){if(!IM[n]){const i=new Image();i.src=V+n;IM[n]=i;i._ya=new Promise((y,m)=>{i.onload=y;i.onerror=()=>{delete IM[n];m();};});}return IM[n];}
// ---- sonido: ruiditos hechos en el momento, solo si la música está encendida ----
let au=null;function son(t){const M=window.musica;if(!M||!M.on||!M.vol)return;try{au=au||new (window.AudioContext||window.webkitAudioContext)();if(au.state==='suspended')au.resume();
 const n=au.currentTime,g=au.createGain(),v=M.vol/100,P={aire:[.10,.16,900,2600,0],pega:[.13,.55,240,70,120],duro:[.20,.75,180,50,80],cubre:[.12,.35,2400,1500,900],listo:[.30,.22,0,0,520],aviso:[.10,.16,0,0,740]}[t],d=P[0];
 g.gain.setValueAtTime(P[1]*v,n);g.gain.exponentialRampToValueAtTime(.001,n+d);g.connect(au.destination);
 if(P[2]){const b=au.createBuffer(1,au.sampleRate*d|0,au.sampleRate),q=b.getChannelData(0);for(let i=0;i<q.length;i++)q[i]=rnd()*2-1;const s=au.createBufferSource(),f=au.createBiquadFilter();s.buffer=b;f.type=t==='aire'?'bandpass':'lowpass';f.frequency.setValueAtTime(P[2],n);f.frequency.exponentialRampToValueAtTime(P[3],n+d);s.connect(f);f.connect(g);s.start(n);}
 if(P[4]){const o=au.createOscillator();o.type=t==='cubre'?'square':'triangle';o.frequency.setValueAtTime(P[4],n);o.frequency.exponentialRampToValueAtTime(t==='listo'?P[4]*2:P[4]*.6,n+d);o.connect(g);o.start(n);o.stop(n+d);}}catch(e){}}
// ---- estado ----
let D=null,G=null,raf=0,ult=0;const activo=()=>sec.classList.contains('on');
const nuevo=(q,l)=>({q,l,hp:VIDA,ve:VIDA,mt:0,st:'q',t:0,x:l?556:288,dx:0,gol:0,seg:0,sig:1,cola:0,luz:0,rd:0});
function pasa(p,st){p.st=st;p.t=0;p.ya=0;}
function flota(x,y,t,col,g){G.fl.push({x,y,t,col,g:g||20,v:0});}
function chispa(x,y,n,col){for(let i=0;i<n;i++){const a=rnd()*6.28,v=60+rnd()*190;G.ch.push({x,y,vx:Math.cos(a)*v,vy:Math.sin(a)*v-60,t:.25+rnd()*.25,col});}}
function sacude(f){if(!quieto.matches)G.sac=Math.max(G.sac,f);}
function empieza(d,yo,pra){D=d;const el=yo===d.a?d.b:d.a;E.style.display='none';$('duSal').style.display='';$('duPra').style.display=pra?'block':'none';
 G={yo,el,r:0,g:[0,0],pra:pra?{e:0,n:0}:null,fase:'carga',t:0,A:nuevo(yo,0),B:nuevo(el,1),fl:[],ch:[],fe:null,sac:0,hs:0,len:1,reloj:TIEMPO};
 const g=G;Promise.all([im(yo+'.webp')._ya,im(el+'.webp')._ya,im(d.f+'.jpg')._ya]).then(()=>{if(G===g)round();}).catch(()=>{toast('No se pudieron bajar los dibujos. Probá con internet.');salir();});arranca();}
function round(){const a=G.A.mt,b=G.B.mt;G.A=nuevo(G.yo,0);G.B=nuevo(G.el,1);G.A.mt=a;G.B.mt=b;G.fe=null;G.reloj=TIEMPO;G.fase='listo';G.t=0;G.len=1;G.dedo=null;G.B.sig=1.2;}
const N=()=>NIV[Math.min(2,G.r)];
// ---- golpes ----
function pega(de,a,da,fuerte){const B=a===G.B,dir=a.l?1:-1,x=a.x-dir*22,y=SUELO-128-rnd()*30;
 if(a.st==='esq'&&a.t<E_SALVA){flota(a.x,SUELO-250,a.l?'Esquivó':'¡Esquivaste!',a.l?'#ffd9c9':'#c9f0ff',18);return false;}
 if(a.st==='cub'&&!fuerte){a.hp=Math.max(1,a.hp-1);son('cubre');chispa(x,y,6,'#dfe6ee');flota(x,y-20,'Cubierto','#dfe6ee',16);a.dx=dir*8;return false;}
 if(a.st==='des')da*=1.6;if(B&&a.st==='avi')da*=.35;da=Math.round(G.pra?0:da);a.hp=Math.max(0,a.hp-da);a.luz=.12;a.dx=dir*(fuerte?46:18);
 G.hs=fuerte?.11:.045;sacude(fuerte?9:4);son(fuerte?'duro':'pega');chispa(x,y,fuerte?18:8,fuerte?'#ffd36a':'#fff1c9');if(da)flota(x,y-26,'-'+da,a.l?'#ffe08a':'#ff9d7a',fuerte?30:22);
 if(fuerte&&navigator.vibrate&&!a.l)try{navigator.vibrate(30);}catch(e){}
 if(a.hp<=0){cae(a);return true;}
 if(!(B&&(a.st==='avi'||a.st==='carE'||a.st==='des')))pasa(a,'rec');
 return true;}
function cae(p){const o=p===G.A?G.B:G.A;pasa(p,'rod');pasa(o,'vic');G.g[o.l]++;G.fase='ko';G.t=0;G.len=quieto.matches?1:.35;G.dedo=null;}
// ---- lo que hace el jugador ----
const libre=p=>p.st==='q'||p.st==='gol'&&p.t>G_DUR-.10||p.st==='rec'&&p.t>.18;
function golpea(){const p=G.A;if(G.fase!=='pelea')return;if(!libre(p)){if(p.st==='gol')p.cola=1;return;}p.seg=p.tg>0?p.seg%3+1:1;p.tg=.55;pasa(p,'gol');son('aire');}
function esquiva(){const p=G.A;if(G.fase!=='pelea')return;if(p.st==='esq'||p.st==='esp'||p.st==='rod')return;if(p.st==='rec'&&p.t<.12)return;p.cola=0;pasa(p,'esq');son('aire');}
function aprieta(){const p=G.A;if(G.fase!=='pelea'||!libre(p))return false;if(p.mt<100){flota(p.x,SUELO-262,'Falta carga: golpeá más','#ffe9b0',17);return false;}pasa(p,'car');return true;}
function suelta(){if(G&&G.A.st==='car')pasa(G.A,'q');}
// ---- paso del tiempo ----
function mover(dt){const {A,B}=G;G.t+=dt;G.sac=Math.max(0,G.sac-dt*32);
 G.fl=G.fl.filter(f=>(f.v+=dt)<.9);G.ch=G.ch.filter(k=>{k.t-=dt;k.x+=k.vx*dt;k.y+=k.vy*dt;k.vy+=520*dt;return k.t>0;});
 for(const p of[A,B]){p.t+=dt;p.luz=Math.max(0,p.luz-dt);p.rd+=dt;p.tg=Math.max(0,(p.tg||0)-dt);p.dx*=Math.pow(.004,dt);p.ve+=(p.hp-p.ve)*Math.min(1,dt*3);}
 if(G.fase==='listo'){if(G.t>1.5){G.fase='pelea';G.t=0;}return;}
 if(G.fase==='ko'){if(G.t>.5)G.len=1;if(G.t>2.1)sigue();return;}
 if(G.fase!=='pelea')return;
 if(!G.pra){G.reloj-=dt;if(G.reloj<=0){G.reloj=0;if(A.hp===B.hp){G.reloj=6;flota(W/2,130,'¡Tiempo extra!','#ffe08a',26);}else cae(A.hp<B.hp?A:B);return;}}
 // jugador
 if(G.dedo&&!G.dedo.uso&&performance.now()-G.dedo.t>210){G.dedo.uso=aprieta()?2:1;}
 if(A.st==='gol'){if(!A.ya&&A.t>=G_PEGA){A.ya=1;const t=A.seg===3;if(pega(A,B,t?9:5,0)){A.mt=Math.min(100,A.mt+(B.st==='des'?13:8));if(A.mt>=100&&!A.av){A.av=1;son('listo');flota(A.x,SUELO-262,'¡Especial listo!','#ffe08a',20);}golpeado();practica('gol');}}if(A.t>=G_DUR){pasa(A,'q');if(A.cola){A.cola=0;golpea();}}}
 else if(A.st==='esq'&&A.t>=E_DUR||A.st==='rec'&&A.t>=.30)pasa(A,'q');
 else if(A.st==='car'&&A.t>=CARGA){pasa(A,'esp');A.mt=0;A.av=0;especial(A,B);}
 else if(A.st==='esp'&&A.t>=.55)pasa(A,'q');
 // flecha
 const f=G.fe;if(f){f.x+=f.v*dt;const o=f.de.l?A:B;if(f.v>0?f.x>o.x-20:f.x<o.x+20){G.fe=null;dioEspecial(f.de,o);}}
 rival(dt);}
function especial(de,a){son('duro');if(JEFE[de.q].tiro)G.fe={de,x:de.x+(de.l?-70:70),y:SUELO-157,v:de.l?-1050:1050};else de.pend=.10;}
function dioEspecial(de,a){if(a===G.B&&(a.st==='cub'))a.st='des';if(pega(de,a,a===G.B?52:N().da*1.6,1)){if(!de.l)practica('esp');}else if(!a.l)practica('esq');}
let cuenta=0;function golpeado(){const B=G.B;if(G.pra&&G.pra.e!==1)return;if(B.st==='des')return;cuenta++;if(cuenta>=N().aguanta&&(B.st==='rec'||B.st==='q')){cuenta=0;pasa(B,'cub');}}
// el rival: espera, avisa, pega y, si le erra, queda descubierto
function rival(dt){const {A,B}=G,n=N(),pr=G.pra;for(const p of[A,B])if(p.pend){p.pend-=dt;if(p.pend<=0){p.pend=0;dioEspecial(p,p.l?A:B);}}
 B.mt=Math.min(100,B.mt+dt*(pr?0:4.5));
 if(B.st==='rec'){if(B.t>=.26){pasa(B,'q');B.sig=Math.min(B.sig,.42);}return;}
 if(B.st==='cub'){if(B.t>=.62){cuenta=0;ataca(.8);}return;}
 if(B.st==='q'){if(pr&&pr.e!==1)return;B.sig-=dt;if(B.sig<=0)ataca(1);return;}
 if(B.st==='avi'){if(B.t>=B.du){pasa(B,'gol');son('aire');}return;}
 if(B.st==='gol'){if(!B.ya&&B.t>=.06){B.ya=1;const dio=pega(B,A,n.da,0);if(!dio){B.erro=1;practica('esq');}else B.mt=Math.min(100,B.mt+10);}if(B.t>=.32){if(B.erro){B.erro=0;pasa(B,'des');cuenta=0;flota(B.x,SUELO-262,'¡Descubierto!','#b9ffb0',20);}else{pasa(B,'q');B.sig=espera();}}return;}
 if(B.st==='carE'){if(B.t>=B.du){pasa(B,'esp');B.mt=0;especial(B,A);}return;}
 if(B.st==='esp'){if(B.t>=.62){pasa(B,A.st==='rec'||A.luz?'q':'des');B.sig=espera();}return;}
 if(B.st==='des'){if(B.t>=n.abre*(pr?1.3:1)){pasa(B,'q');B.sig=espera();}}}
const espera=()=>{const e=N().esp;return e[0]+rnd()*(e[1]-e[0]);};
function ataca(k){const B=G.B;if(B.mt>=100&&!G.pra){pasa(B,'carE');B.du=1.05-.1*G.r;son('listo');}else{pasa(B,'avi');B.du=G.pra?1.05:N().avi*k*(.92+rnd()*.2);son('aviso');}}
// ---- la práctica: tres pasos, sin perder vida ----
const PRA=[['gol',5,'Tocá la pantalla para golpear'],['esq',2,'Cuando levante el arma, deslizá el dedo para esquivar'],['esp',1,'Dejá el dedo apretado para tu ataque especial']];
function practica(q){const p=G.pra;if(!p||PRA[p.e][0]!==q)return;if(++p.n<PRA[p.e][1])return;p.n=0;p.e++;G.A.mt=0;G.A.av=0;if(p.e===2)G.A.mt=100;pasa(G.B,'q');G.B.sig=.8;son('listo');if(p.e>=3){p.e=2;finPractica();}else avisa(PRA[p.e][2]);}
function finPractica(){const o=lee();o.pra=1;gua(o);G.pra=null;$('duPra').style.display='none';G.r=0;G.A.mt=0;G.B.mt=0;round();}
$('duPra').onclick=()=>{if(G&&G.pra)finPractica();};
const avisa=t=>{$('duAv').textContent=t;};
function sigue(){const g=G.g;if(g[0]>=A_GANAR||g[1]>=A_GANAR){fin(g[0]>=A_GANAR);return;}G.r++;round();}
// ---- dibujo ----
const SH={};function hoja(q){const i=im(q+'.webp'),k=q+DP;if(SH[k])return SH[k];if(!i.complete||!i.naturalWidth)return null;for(const j in SH)if(j.startsWith(q)&&j!==k)delete SH[j];
 const w=Math.round(CW*DP),h=Math.round(CH*DP),a=document.createElement('canvas'),b=document.createElement('canvas');a.width=b.width=w*4;a.height=b.height=h*3;const g=a.getContext('2d');g.imageSmoothingQuality='high';for(let n=0;n<11;n++)g.drawImage(i,n%4*i.naturalWidth/4,(n>>2)*i.naturalHeight/3,i.naturalWidth/4,i.naturalHeight/3,n%4*w,(n>>2)*h,w,h);
 const z=b.getContext('2d');z.drawImage(a,0,0);z.globalCompositeOperation='source-in';z.fillStyle='#fff6df';z.fillRect(0,0,b.width,b.height);return SH[k]={a,b,w,h};}     // b: la silueta clara del destello
function pose(p){switch(p.st){case'q':case'des':return (p.t+p.l*.4)%.9<.45?'q1':'q2';case'gol':return p.t<.05&&!p.l?'avi':p.seg===2&&!p.l?'gol2':'gol';case'avi':return'avi';case'esq':case'cub':return'esq';case'rec':return'rec';case'car':case'carE':return'car';case'esp':return'esp';case'rod':return p.t<.16?'rec':'rod';case'vic':return p.t<.4?'q1':'vic';}return'q1';}
function corre(p){let d=0;const u=(t,a,b)=>Math.max(0,Math.min(1,(t-a)/(b-a))),s=x=>x*x*(3-2*x);      // cuánto se adelanta o se echa atrás
 if(p.st==='gol')d=62*(p.t<.09?s(u(p.t,0,.08)):1-s(u(p.t,.16,p.l?.32:G_DUR)));if(p.st==='avi')d=-20*s(u(p.t,0,.2));if(p.st==='esq')d=-58*Math.sin(Math.PI*Math.min(1,p.t/E_DUR));if(p.st==='car'||p.st==='carE')d=-16;
 if(p.st==='esp'&&!JEFE[p.q].tiro)d=104*(p.t<.12?s(u(p.t,0,.11)):1-s(u(p.t,.32,.55)));if(p.st==='des')d=16;return d*(p.l?-1:1)+p.dx;}
function jefe(p){const S=hoja(p.q);if(!S)return;const n=POSE.indexOf(pose(p)),x=p.x+corre(p),ti=p.st==='avi'||p.st==='carE';let y=SUELO;
 c.fillStyle='rgba(40,22,10,.34)';c.beginPath();c.ellipse(x,SUELO-2,62,9,0,0,7);c.fill();
 c.save();c.translate(x,y);if(p.l)c.scale(-1,1);if(p.st==='des'&&!quieto.matches)c.rotate(Math.sin(p.t*9)*.03);
 const pinta=(h,a)=>{c.globalAlpha=a;c.drawImage(h,n%4*S.w,(n>>2)*S.h,S.w,S.h,-PX,-PY,CW,CH);};pinta(S.a,1);
 if(p.luz>0)pinta(S.b,Math.min(.85,p.luz*8));else if(ti)pinta(S.b,.16+.16*Math.sin(p.t*24));else if(p.st==='car')pinta(S.b,.4*p.t/CARGA);c.restore();c.globalAlpha=1;
 if(ti){const g=p.st==='carE',k=Math.min(1,p.t/p.du),yy=y-268+(g?-4:0);c.beginPath();c.arc(x,yy,17,0,7);c.fillStyle=g?'#f6b53a':'#c5341c';c.fill();c.lineWidth=4;c.strokeStyle='#fff1c9';c.beginPath();c.arc(x,yy,17,-1.57,-1.57+6.283*(1-k));c.stroke();texto('!',x,yy+8,24,'#fff');}
 if(p.st==='des')for(let i=0;i<3;i++){const a=p.t*5+i*2.1;c.fillStyle='#ffe08a';c.beginPath();c.arc(x+Math.cos(a)*30,y-244+Math.sin(a)*8,4,0,7);c.fill();}
 if(p.st==='car'){c.lineWidth=5;c.strokeStyle='#ffe08a';c.beginPath();c.arc(x,y-120,96-46*p.t/CARGA,0,7);c.stroke();}}
function texto(t,x,y,s,col,al,f){c.font=(f?'400 ':'800 ')+s+'px '+(f?'"Marcellus SC",serif':'"Alegreya Sans",sans-serif');c.textAlign=al||'center';c.lineJoin='round';c.lineWidth=Math.max(3,s*.2);c.strokeStyle='rgba(26,14,8,.9)';c.strokeText(t,x,y);c.fillStyle=col;c.fillText(t,x,y);}
function rr(x,y,w,h,r,col){c.fillStyle=col;c.beginPath();c.roundRect(x,y,w,h,r);c.fill();}
function barra(p){const l=p.l,x=l?W-18-300:62,w=300,F=(v,col,y,h)=>{const q=w*v;if(q>0)rr(l?x:x+w-q,y,q,h,3,col);};     // la vida se gasta desde el centro hacia afuera
 rr(x-3,11,w+6,22,5,'rgba(32,18,10,.9)');F(p.ve/VIDA,'#f0d9a8',14,16);F(p.hp/VIDA,p.hp>VIDA*.3?'#6fae3f':'#d2452a',14,16);rr(x-3,35,w+6,11,4,'rgba(32,18,10,.9)');F(p.mt/100,p.mt>=100?(Math.sin(performance.now()/110)>0?'#fff0b8':'#f6b53a'):'#c98a22',37.5,6);
 texto(JEFE[p.q].n,l?x+w:x,66,20,'#fbf1dc',l?'right':'left',1);for(let i=0;i<A_GANAR;i++){const X=l?x+10+i*20:x+w-10-i*20;c.beginPath();c.arc(X,60,7,0,7);c.fillStyle=G.g[p.l]>i?'#f6cf7e':'rgba(32,18,10,.8)';c.fill();c.lineWidth=2;c.strokeStyle='#f6cf7e';c.stroke();}}
function pinta(){c.setTransform(DP,0,0,DP,0,0);const f=IM[D.f+'.jpg'];c.save();if(G.sac)c.translate((rnd()-.5)*G.sac,(rnd()-.5)*G.sac);
 if(f&&f.complete&&f.naturalWidth)c.drawImage(f,-38,-5,920,400);else{c.fillStyle='#1c120b';c.fillRect(0,0,W,H);}
 if(G.fase==='carga'){c.restore();texto('Preparando el duelo…',W/2,H/2,24,'#fbf1dc','center',1);return;}
 const {A,B}=G,pri=A.st==='gol'||A.st==='esp';jefe(pri?B:A);jefe(pri?A:B);
 if(G.fe){const e=G.fe,s=Math.sign(e.v);c.strokeStyle='#5a3a1c';c.lineWidth=4;c.beginPath();c.moveTo(e.x-s*72,e.y);c.lineTo(e.x,e.y);c.stroke();c.fillStyle='#e8e2d2';c.beginPath();c.moveTo(e.x+s*16,e.y);c.lineTo(e.x-s*2,e.y-6);c.lineTo(e.x-s*2,e.y+6);c.fill();c.fillStyle='#d2452a';c.fillRect(e.x-s*72-6,e.y-5,12,10);}
 G.ch.forEach(k=>{c.globalAlpha=Math.min(1,k.t*5);c.fillStyle=k.col;c.fillRect(k.x-2.5,k.y-2.5,5,5);});c.globalAlpha=1;c.restore();
 G.fl.forEach(f=>{c.globalAlpha=Math.min(1,(.9-f.v)*3);texto(f.t,f.x,f.y-f.v*30,f.g,f.col);});c.globalAlpha=1;
 if(!G.pra){barra(A);barra(B);rr(W/2-24,8,58,36,8,'rgba(32,18,10,.9)');texto(Math.ceil(G.reloj),W/2+5,35,26,G.reloj<10?'#ff9d7a':'#fbf1dc');}
 else{const p=G.pra,q=PRA[p.e];rr(W/2-255,10,510,66,12,'rgba(32,18,10,.9)');texto('Práctica '+(p.e+1)+' de 3',W/2,31,16,'#f6cf7e');texto(q[2],W/2,58,20,'#fbf1dc');for(let i=0;i<q[1];i++){c.beginPath();c.arc(W/2+(i-(q[1]-1)/2)*18,90,6,0,7);c.fillStyle=i<p.n?'#f6cf7e':'rgba(32,18,10,.75)';c.fill();c.lineWidth=2;c.strokeStyle='#f6cf7e';c.stroke();}}
 if(G.fase==='listo'){const t=G.t;texto(G.pra?'Práctica':'Round '+(G.r+1),W/2,176,46,'#fbf1dc','center',1);if(t>.85)texto('¡A pelear!',W/2,222,30,'#f6cf7e','center',1);}
 if(G.fase==='ko')texto(G.A.st==='vic'?'¡Round ganado!':'Round perdido',W/2,176,44,G.A.st==='vic'?'#f6cf7e':'#ffb59a','center',1);}
function cuadro(ts){if(!G||!activo()){raf=0;return;}raf=requestAnimationFrame(cuadro);let dt=Math.min(.05,(ts-(ult||ts))/1000);ult=ts;if(document.hidden)return;
 if(G.hs>0)G.hs-=dt;else mover(dt*G.len);if(G)pinta();}
function talla(){const s=Math.min(2,Math.max(1,window.__juego.SC*(window.devicePixelRatio||1)));if(Math.abs(s-DP)>.01||cv.width!==Math.round(W*s)){DP=s;cv.width=Math.round(W*DP);cv.height=Math.round(H*DP);}}
function arranca(){talla();if(!raf){ult=0;raf=requestAnimationFrame(cuadro);}}
addEventListener('resize',()=>{if(activo())talla();});
// ---- los gestos ----
cv.addEventListener('pointerdown',e=>{if(!G||e.button>0)return;e.preventDefault();try{cv.setPointerCapture(e.pointerId);}catch(_){}if(G.dedo&&G.dedo.uso===2)return;G.dedo={id:e.pointerId,x:e.clientX,y:e.clientY,t:performance.now(),uso:0};});
cv.addEventListener('pointermove',e=>{const d=G&&G.dedo;if(!d||d.id!==e.pointerId||d.uso)return;if(Math.hypot(e.clientX-d.x,e.clientY-d.y)>20*Math.max(.8,window.__juego.SC)){d.uso=3;esquiva();}});
function arriba(e){const d=G&&G.dedo;if(!d||d.id!==e.pointerId)return;G.dedo=null;if(e.type==='pointerup'&&!d.uso)golpea();else if(d.uso===2)suelta();}
cv.addEventListener('pointerup',arriba);cv.addEventListener('pointercancel',arriba);cv.addEventListener('contextmenu',e=>e.preventDefault());
addEventListener('keydown',e=>{if(!activo()||!G||E.style.display!=='none'||e.repeat)return;if(e.code==='Space'||e.key==='z'){golpea();e.preventDefault();}else if(e.key.startsWith('Arrow'))esquiva();else if(e.key==='x')aprieta();});
addEventListener('keyup',e=>{if(e.key==='x')suelta();});
// ---- hojas: lista, elegir jefe y final ----
const cab=(t,s)=>'<div class="cb"><button class="cuad panel" data-v="1" aria-label="Volver">'+flecha+'</button><div><h2>'+t+'</h2>'+(s?'<p>'+s+'</p>':'')+'</div></div>';
function hojaDe(h){E.innerHTML=h;E.style.display='flex';$('duSal').style.display='none';}
function lista(){G=null;show('duelo');window.musica.pon('batalla');sec.style.background='#1c120b url('+V+'rio.jpg) center/cover';limpia();const o=lee().gan||{};$('duPra').style.display='none';
 hojaDe(cab('Duelo de jefes','Al mejor de tres rounds. Puro reflejo, sin botones.')+DUELO.map((d,i)=>'<button class="du btn-wood" data-d="'+i+'"'+(d.a?'':' disabled')+'><span><b>'+(i+1)+'. '+d.t+'</b><small>'+d.an+'</small></span><em>'+(d.a?o[d.id]?'Ganado ✓':'Jugar':'En camino')+'</em></button>').join(''));}
function limpia(){talla();c.setTransform(1,0,0,1,0,0);c.clearRect(0,0,cv.width,cv.height);}
function elegir(i){D=DUELO[i];hojaDe(cab('¿Quién querés ser?',D.t+' · '+D.an)+'<div class="fi">'+[D.a,D.b].map(q=>{const j=JEFE[q];return '<button class="je" data-q="'+q+'"><canvas width="592" height="364"></canvas><div><b>'+j.n+'</b><small>'+j.d+' · '+j.a+'</small><small>Especial: '+j.esp+'</small></div></button>';}).join('')+'</div>');
 [...E.querySelectorAll('.je')].forEach(b=>{const q=b.dataset.q,i=im(q+'.webp');i._ya.then(()=>{const g=b.querySelector('canvas').getContext('2d');g.imageSmoothingQuality='high';g.drawImage(i,60,0,592,364,0,0,592,364);}).catch(()=>{});});}
function fin(gano){G.fase='fin';const o=lee();if(gano){o.gan=o.gan||{};o.gan[D.id]=1;gua(o);}const y=G.yo,j=JEFE[gano?y:G.el];
 hojaDe('<div class="panel fin"><h2>'+(gano?'¡Ganaste el duelo!':'Ganó '+j.n)+'</h2><p>'+(gano?j.n+' queda en pie, '+G.g[0]+' a '+G.g[1]+'.':'Mirá el aviso rojo sobre su cabeza: es el momento de deslizar.')+'</p><h3>Qué pasó de verdad</h3><p>'+D.h+'</p><p style="color:#c9ab7c;font-size:14px">Este duelo es imaginado: no hay registro de una pelea así entre los dos.</p><div class="bt"><button class="btn-red" data-r="1">Revancha</button><button class="btn-wood" data-c="1">Cambiar de jefe</button><button class="btn-wood" data-v="2">Salir</button></div></div>');avisa(gano?'Ganaste el duelo':'Perdiste el duelo');}
function salir(){G=null;E.style.display='none';show('menu');}
E.addEventListener('click',e=>{const b=e.target.closest('button');if(!b||b.disabled)return;const s=b.dataset;if(s.d)elegir(+s.d);else if(s.q)empieza(D,s.q,!lee().pra);else if(s.r)empieza(D,G.yo,0);else if(s.c){const i=DUELO.indexOf(D);lista();elegir(i);}else if(s.v==='2')salir();else if(s.v){E.querySelector('.fi')?lista():salir();}});
$('duSal').onclick=()=>{lista();};
window.duelo={abrir:lista,_:()=>G};      // _: para las pruebas
})();
