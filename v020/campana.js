// ===================== CAMPAÑA =====================
// Batallas por turnos fuera de la aldea. El mapa es un terreno continuo: la cuadrícula existe para las reglas, pero no se dibuja.
// Cada tropa es una formación en rombo y se desplaza según su peso y el terreno. Se carga recién cuando se abre.
(function(){
const J=window.__juego,{$,put,show,toast}=J,V='assets/campana/',rnd=Math.random;
// ---- casillas: 96x48, en perspectiva ----
const MW=1280,MH=800,cx0=640,cy0=400,HW=48,HH=24,key=(i,j)=>i+','+j;
const pos=(i,j)=>[cx0+(i-j)*HW,cy0+(i+j+1)*HH],cel=(x,y)=>{const u=(x-cx0)/HW,v=(y-cy0)/HH;return [Math.floor((v+u)/2),Math.floor((v-u)/2)];};
const lejos=(a,b)=>Math.max(Math.abs(a.i-b.i),Math.abs(a.j-b.j));
// ---- terreno: costo de paso según el tipo de tropa y su peso; def = cuánto daño recibe el que está ahí ----
const TER=[{n:'Campo abierto',def:1},{n:'Monte',def:.72},{n:'Sierra',def:.75},{n:'Agua',def:1},{n:'Paso del río',def:1.2},{n:'Camino',def:1},{n:'Pueblo',def:.65}];
const PASA={pie:[[1,1,1.2],[1.4,1.7,2.4],[1.4,1.7,2.4],0,[1.4,1.6,2.2],[.7,.7,.75],[1,1,1]],cab:[[1,1,1.2],[2.2,2.6,3.4],[1.9,2.3,3],0,[1.4,1.6,2],[.7,.7,.7],[1,1,1]],art:[[1.3,1.3,1.3],[9,9,9],[3,3,3],0,[2.4,2.4,2.4],[.7,.7,.7],[1,1,1]]};
const PESO=['','Liviano','Medio','Pesado'],LENTO=[0,5.2,3.8,2.2];      // casillas por segundo al caminar
// ---- tropas: h = hoja, f = fila; k = clase; p = peso; m = movimiento; al = alcance; con = plata ----
const T={
 // 1516 y 1641
 g_lan:{n:'Lanceros guaraníes',h:'gua',f:0,k:'pie',p:1,m:4,hp:60,at:22,al:1,tag:'lanza',con:18},
 g_arq:{n:'Arqueros guaraníes',h:'gua',f:1,k:'pie',p:1,m:4,hp:46,at:20,al:2,tag:'tiro',ar:'flecha',con:20},
 g_mac:{n:'Macaneros',h:'tro',f:5,k:'pie',p:1,m:4,hp:66,at:25,al:1,tag:'corte',con:22},
 g_jef:{n:'Cacique',h:'gua',f:7,k:'pie',p:1,m:4,hp:80,at:26,al:1,tag:'corte',gen:1},
 // lo que los guaraníes les sacaron a los europeos
 g_can:{n:'Falconete capturado',h:'s16',f:1,k:'art',p:3,m:2.6,hp:56,at:44,al:3,tag:'art',ar:'bala',con:50},
 g_jin:{n:'Jinetes guaraníes',h:'s16',f:0,k:'cab',p:2,m:5.4,hp:80,at:31,al:1,tag:'cab',con:42},
 g_hie:{n:'Guerreros con hierro',h:'tro',f:6,k:'pie',p:2,m:3.6,hp:82,at:28,al:1,tag:'corte',con:30},
 e_esp:{n:'Rodeleros',h:'tro',f:1,k:'pie',p:3,m:3,hp:84,at:26,al:1,tag:'corte',con:28},
 e_pic:{n:'Piqueros',h:'tro',f:2,k:'pie',p:2,m:3,hp:70,at:22,al:1,tag:'lanza',con:22},
 e_bal:{n:'Ballesteros',h:'tro',f:3,k:'pie',p:2,m:3,hp:52,at:25,al:2,tag:'tiro',ar:'flecha',con:26},
 e_jin:{n:'Jinetes acorazados',h:'s16',f:0,k:'cab',p:3,m:5,hp:86,at:32,al:1,tag:'cab',con:45},
 e_can:{n:'Falconete',h:'s16',f:1,k:'art',p:3,m:2.6,hp:44,at:40,al:3,tag:'art',ar:'bala',con:50},
 e_jef:{n:'Capitán',h:'tro',f:0,k:'pie',p:3,m:3,hp:92,at:28,al:1,tag:'corte',gen:1},
 b_ban:{n:'Bandeirantes',h:'s16',f:2,k:'pie',p:2,m:3.4,hp:62,at:27,al:2,tag:'tiro',ar:'humo',con:30},
 b_mam:{n:'Mamelucos',h:'tro',f:6,k:'pie',p:1,m:4,hp:62,at:24,al:1,tag:'corte',con:22},
 b_jef:{n:'Capitán de la bandeira',h:'s16',f:2,k:'pie',p:2,m:3.4,hp:84,at:30,al:2,tag:'tiro',ar:'humo',gen:1},
 // siglo XIX
 o_art:{n:'José Artigas',h:'s19',f:0,k:'cab',p:2,m:6,hp:100,at:28,al:1,tag:'cab',gen:1},
 o_and:{n:'Andresito Guacurarí',h:'s19',f:3,k:'cab',p:2,m:6,hp:96,at:28,al:1,tag:'cab',gen:1},
 o_gau:{n:'Gauchos de lanza',h:'s19',f:1,k:'cab',p:1,m:6.4,hp:62,at:25,al:1,tag:'cab',con:26},
 o_cha:{n:'Lanceros charrúas',h:'s19',f:2,k:'cab',p:1,m:7,hp:62,at:28,al:1,tag:'cab',con:30},
 o_bla:{n:'Blandengues',h:'s19',f:3,k:'cab',p:2,m:5.6,hp:76,at:28,al:1,tag:'cab',con:36},
 o_mis:{n:'Milicia guaraní misionera',h:'s19',f:4,k:'pie',p:1,m:4,hp:66,at:22,al:1,tag:'lanza',con:18},
 o_lib:{n:'Infantería de libertos',h:'s19',f:5,k:'pie',p:2,m:3.4,hp:66,at:27,al:2,tag:'tiro',ar:'humo',con:30},
 o_can:{n:'Cañón oriental',h:'s19',f:10,k:'art',p:3,m:2.6,hp:46,at:42,al:3,tag:'art',ar:'bala',con:52},
 r_inf:{n:'Infantería realista',h:'s19',f:6,k:'pie',p:2,m:3.2,hp:68,at:27,al:2,tag:'tiro',ar:'humo',con:30},
 r_dra:{n:'Dragones',h:'s19',f:7,k:'cab',p:2,m:5.4,hp:76,at:29,al:1,tag:'cab',con:38},
 r_can:{n:'Artillería realista',h:'s19',f:10,k:'art',p:3,m:2.6,hp:46,at:42,al:3,tag:'art',ar:'bala',con:52},
 r_jef:{n:'Comandante realista',h:'s19',f:7,k:'cab',p:2,m:5,hp:92,at:29,al:1,tag:'cab',gen:1},
 p_inf:{n:'Infantería portuguesa',h:'s19',f:8,k:'pie',p:2,m:3.2,hp:70,at:27,al:2,tag:'tiro',ar:'humo',con:30},
 p_cab:{n:'Caballería portuguesa',h:'s19',f:9,k:'cab',p:2,m:5.4,hp:76,at:29,al:1,tag:'cab',con:38},
 p_jef:{n:'Comandante portugués',h:'s19',f:9,k:'cab',p:2,m:5,hp:92,at:29,al:1,tag:'cab',gen:1}};
const HOJA={gua:{s:'guaranies.webp',f:8,w:48,h:56,px:24,py:42},tro:{s:'tropas.webp',f:7,w:48,h:56,px:24,py:42},s16:{s:'siglo16.webp',f:3,w:80,h:90,px:40,py:68},s19:{s:'siglo19.webp',f:11,w:80,h:90,px:40,py:68}};
const BANDO={guarani:['#d9a02a','#7a3a12','Guaraníes'],espana:['#c4372a','#f0c23a','Españoles'],bandeira:['#4a5a68','#c9b48a','Bandeirantes'],oriental:['#3f7fc0','#f4f1e6','Orientales'],realista:['#c4372a','#f0c23a','Realistas'],portugal:['#2f6a45','#f4f1e6','Portugueses'],absoluto:['#5a2a5e','#e8c77a','Absolutistas']};
// ventaja de una clase contra otra
const VENT=(a,b,te)=>a.tag==='lanza'&&b.k==='cab'?1.5:a.k==='cab'&&b.k==='art'?1.6:a.k==='cab'&&b.tag==='tiro'&&(te===0||te===5)?1.3:a.k==='cab'&&te===1?.7:a.tag==='tiro'&&b.p===3&&b.k==='pie'?.85:a.k==='art'&&te===6?1.25:1;
// ---- batallas ----
const BAT={
 carabelas:{mapa:'costa',t:'Las cuatro carabelas',a:'Río de la Plata',yo:'guarani',el:'espana',pla:65,pe:0,rin:1,max:9,lim:14,def:1,ob:[1,0,0],nota:'Batalla imaginada',
  obj:'Que la aldea siga en pie hasta el turno 14',txt:'Cuatro carabelas, cuatro desembarcos.',
  a_:[['g_jef',230,420],['g_lan',330,400],['g_lan',290,470],['g_arq',240,370],['g_arq',310,440],['g_mac',390,420]],b_:[['e_esp',800,230],['e_pic',760,260],['e_bal',850,250]],
  llega:[{t:3,u:[['e_pic',830,480],['e_bal',870,470]],m:'Desembarca la segunda carabela, en el embarcadero'},{t:5,u:[['e_jin',850,230],['e_jin',890,220],['e_pic',820,250]],m:'Desembarca la tercera carabela: trae caballos'},{t:7,u:[['e_jef',850,480],['e_can',870,500],['e_esp',820,460]],m:'Desembarca la última carabela, con el capitán'}]},
 costa:{mapa:'costa',t:'La costa',a:'1516 · Río de la Plata',yo:'guarani',el:'espana',pla:50,pe:20,lim:25,nota:'Batalla imaginada',
  obj:'Tomá los dos campamentos españoles',txt:'Los españoles desembarcaron con hierro, caballos y un falconete. Pegan fuerte pero se mueven despacio: el monte y los pasos del río son tuyos.',
  a_:[['g_jef',210,440],['g_lan',330,400],['g_lan',280,480],['g_arq',240,360],['g_arq',330,470],['g_mac',400,420],['g_mac',300,350]],b_:[['e_jef',850,240],['e_esp',760,240],['e_pic',800,430],['e_bal',860,300],['e_jin',900,200],['e_can',850,470]]},
 mborore:{mapa:'mborore',t:'Mbororé',a:'1641 · Río Uruguay',yo:'guarani',el:'bandeira',pla:50,pe:40,lim:22,
  obj:'Tomá el campamento de la otra orilla y echá a la bandeira',txt:'Los guaraníes de las misiones, con Nicolás Ñeenguirú, salen a frenar a los bandeirantes que bajan a cazar esclavos. En la historia, ganaron.',
  a_:[['g_jef',230,420],['g_lan',330,330],['g_lan',480,560],['g_arq',300,420],['g_arq',430,600],['g_mac',420,300],['g_mac',560,560]],b_:[['b_jef',930,350],['b_ban',800,260],['b_ban',860,420],['b_ban',980,340],['b_mam',740,180],['b_mam',820,560],['b_mam',880,280],['b_mam',980,500]],ene:[1]},
 piedras:{mapa:'piedras',t:'Las Piedras',a:'18 de mayo de 1811',yo:'oriental',el:'realista',pla:30,pe:30,lim:18,
  obj:'Tomá Las Piedras',txt:'José Posadas salió de Montevideo con infantería y cañones. Artigas tiene sobre todo gente de a caballo: conviene rodear por las cuchillas y caer sobre la artillería.',
  a_:[['o_art',300,610],['o_bla',300,540],['o_bla',400,560],['o_gau',230,560],['o_gau',500,490],['o_gau',220,650]],b_:[['r_jef',960,270],['r_inf',820,300],['r_inf',760,360],['r_inf',900,220],['r_can',860,330],['r_dra',1000,200],['r_inf',1020,280]],ene:[0]},
 borja:{mapa:'borja',t:'San Borja',a:'1816 · Misiones orientales',yo:'oriental',el:'portugal',pla:50,pe:45,lim:20,
  obj:'Cruzá el río Uruguay y tomá San Borja',txt:'Andresito Guacurarí, comandante guaraní, cruza el Uruguay para recuperar los pueblos de las Misiones. En la historia no pudo: los refuerzos portugueses llegaron antes. Acá, apurate.',
  a_:[['o_and',190,350],['o_mis',250,280],['o_mis',240,380],['o_mis',230,530],['o_lib',300,560],['o_gau',150,300],['o_can',130,350]],b_:[['p_jef',960,350],['p_inf',900,310],['p_inf',980,280],['p_inf',760,300],['p_cab',1060,340],['r_can',930,280]],ene:[1],llega:{t:7,u:[['p_cab',1230,320],['p_inf',1230,340]],m:'Llegan refuerzos portugueses por el este'}},
 mesa:{mapa:'purificacion',t:'La mesa larga',a:'1820 · Purificación',yo:'oriental',el:'absoluto',pla:70,pe:70,lim:11,def:1,nota:'Batalla imaginada',
  obj:'Que Purificación siga en pie hasta el turno 11',txt:'Los delegados de España, Portugal, Brasil y los pueblos del Plata ya están sentados en Purificación. Los absolutistas de las dos coronas mandan un ejército para que nadie firme.',
  a_:[['o_art',370,270],['o_and',420,330],['o_bla',470,340],['o_gau',560,310],['o_lib',420,250],['o_lib',760,330],['o_mis',360,320],['o_mis',540,600]],b_:[['r_jef',1190,560],['r_inf',1080,560],['r_inf',980,540],['p_inf',1130,470],['p_inf',1190,330],['r_dra',1060,330],['p_cab',900,600],['r_can',1140,590]],ene:[2],llega:{t:5,u:[['p_cab',1230,300],['r_inf',1230,590],['r_dra',780,770]],m:'Los absolutistas reciben otra columna'}}};
// recursos del bando para reclutar en un pueblo
const LEVA={guarani:['g_lan','g_arq','g_mac'],espana:['e_pic','e_esp','e_bal'],bandeira:['b_mam','b_ban'],oriental:['o_gau','o_mis','o_lib','o_can'],realista:['r_inf','r_dra'],portugal:['p_inf','p_cab'],absoluto:['r_inf','p_inf','r_dra']};

// ---- pantalla ----
const sec=document.createElement('section');sec.id='camp';sec.className='screen';sec.style.cssText='background:#4c5f2c;touch-action:none';
const flecha='<svg aria-hidden="true" width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="#e8c77a" stroke-width="2.6" stroke-linecap="round"><path d="M15 5l-7 7 7 7"/></svg>';
sec.innerHTML='<canvas id="kCv" style="position:absolute;inset:0;width:844px;height:390px;touch-action:none"></canvas>'+
 '<button id="kSal" class="cuad panel" aria-label="Volver al menú" style="position:absolute;left:6px;top:6px;z-index:5">'+flecha+'</button>'+
 '<div id="kTop" class="panel" style="position:absolute;left:58px;top:6px;z-index:4;height:46px;padding:0 12px;display:flex;align-items:center;gap:14px;font-size:14px;font-weight:800;pointer-events:none"></div>'+
 '<button id="kFin" class="btn-red" style="position:absolute;right:8px;bottom:8px;z-index:5;height:46px;padding:0 16px;border-radius:9px;font-size:13px;font-weight:800;letter-spacing:.06em;text-transform:uppercase">Terminar turno</button>'+
 '<div id="kFic" class="panel" style="position:absolute;left:6px;bottom:6px;z-index:5;width:262px;padding:8px 10px;display:none;flex-direction:column;gap:3px"></div>'+
 '<div id="kPue" class="panel scroll" style="position:absolute;right:6px;top:58px;z-index:6;width:236px;max-height:270px;padding:8px;display:none;flex-direction:column;gap:5px"></div>'+
 '<div id="kEsc" style="position:absolute;inset:0;z-index:12;display:none"></div>';
$('menu').after(sec);
const css=document.createElement('style');css.textContent='#kFic h3,#kPue h3{margin:0;font:400 18px "Marcellus SC",serif;color:#fbf1dc}#kFic p,#kPue p{margin:0;font-size:12.5px;line-height:1.3;color:#d9c39a}#kFic .d{display:flex;flex-wrap:wrap;gap:2px 12px;font-size:12.5px;font-weight:700}#kFic .d b{color:#f6cf7e}#kPue .lact,#kEsc .lact{width:100%}'+
 '#kEsc .hoja{position:absolute;right:0;top:0;bottom:0;width:430px;padding:20px 22px;background:linear-gradient(90deg,rgba(24,14,8,.84),rgba(24,14,8,.96) 16%);overflow-y:auto;display:flex;flex-direction:column;gap:9px}#kEsc .hoja>*{flex-shrink:0}#kEsc h2{margin:0;font:400 28px/1.05 "Marcellus SC",serif;color:#fbf1dc}#kEsc .f{font-size:13px;font-weight:800;color:#f6cf7e}#kEsc p{margin:0;font-size:15px;line-height:1.4;color:#ecdcb8;max-width:none}#kEsc .h{font-size:13px;color:#c9ab7c;border-left:3px solid #7a5530;padding-left:9px}#kEsc .lact b{font-size:14.5px}#kEsc .lact small{font-size:12px}'+
 '#kEsc .lista{position:absolute;inset:0;padding:16px 20px;background:rgba(18,11,7,.86);display:flex;flex-direction:column;gap:10px;overflow-y:auto}#kEsc .lista>*{flex-shrink:0}#kEsc .car{flex:1;min-width:0;border-radius:10px;overflow:hidden;border:2px solid #7a5530;background:#2a1a10;padding:0;text-align:left;color:#f3e6c8;display:flex;flex-direction:column}#kEsc .car i{display:block;height:128px;background-size:cover;background-position:center}#kEsc .car span{padding:9px 13px 12px;display:flex;flex-direction:column;gap:3px;font-size:13px;line-height:1.35;color:#d9c39a}#kEsc .car b{font:400 21px "Marcellus SC",serif;color:#fbf1dc}#kEsc .car small{font-size:12.5px;font-weight:800;color:#f6cf7e}';
document.head.appendChild(css);
const cv=$('kCv'),cx=cv.getContext('2d');
const IM={};function im(n){if(!IM[n]){const i=new Image();i.onload=()=>{ok(i)&&pide();};i.src=V+n;IM[n]=i;}return IM[n];}
const ok=i=>i.complete&&i.naturalWidth>0;
let DP=2,LAM={},lamDp=0;
// cada hoja se achica una sola vez al tamaño exacto de la pantalla y después se copia píxel a píxel
function lam(h,e){const k=h+e;let l=LAM[k];if(l)return l;const H=HOJA[h],i=im(H.s);if(!ok(i))return null;const cw=Math.round(H.w*e*DP),ch=Math.round(H.h*e*DP),c=document.createElement('canvas'),sw=i.naturalWidth/16,sh=i.naturalHeight/H.f;c.width=cw*16;c.height=ch*H.f;const g=c.getContext('2d');g.imageSmoothingQuality='high';
  for(let a=0;a<16;a++)for(let b=0;b<H.f;b++)g.drawImage(i,a*sw,b*sh,sw,sh,a*cw,b*ch,cw,ch);return LAM[k]={c,cw,ch,w:cw/DP,h:ch/DP};}
let G=null,B=null,mapa=null,on=false,raf=0,ult=0,cam={x:0,y:0,m:null},sel=null,alc=null,mira=null,anim=[],flo=[],ocupado=false,sucio=true,fase='',alFin=null,hist=null,prev=null;
function pide(){sucio=true;if(on&&!raf){ult=0;raf=requestAnimationFrame(cuadro);}}      // sin cambios en pantalla no se dibuja nada
const tipo=u=>T[u.t],vivas=l=>G.u.filter(u=>u.l===l&&u.hp>0),en=(i,j)=>G.u.find(u=>u.hp>0&&u.i===i&&u.j===j),te=(i,j)=>{const f=mapa.f[j-mapa.j0],c=f&&f[i-mapa.i0];return c===undefined||c==='.'?3:+c;};
const pue=(i,j)=>G.p.find(p=>p.i===i&&p.j===j),col=l=>BANDO[l?B.el:B.yo];
function cerca(x,y,libre){const c=cel(x,y);let m=null,d=1e9;for(let i=c[0]-6;i<=c[0]+6;i++)for(let j=c[1]-6;j<=c[1]+6;j++){if(te(i,j)===3||(libre&&en(i,j)))continue;const p=pos(i,j),q=Math.hypot(p[0]-x,(p[1]-y)*2);if(q<d){d=q;m=[i,j];}}return m;}
let nid=1;function pone(t,l,x,y){const c=cerca(x,y,1);if(!c)return null;const u={id:nid++,t,l,i:c[0],j:c[1],hp:T[t].hp,d:l?2:0,mv:0,at:0,xp:0};G.u.push(u);return u;}

// ---- reglas ----
function alcance(u,tope){const t=tipo(u),D={},P={},Q=[[0,u.i,u.j]];D[key(u.i,u.j)]=0;const enc={};G.u.forEach(o=>{if(o.hp>0)enc[key(o.i,o.j)]=o;});
  while(Q.length){let b=0;for(let k=1;k<Q.length;k++)if(Q[k][0]<Q[b][0])b=k;const [d,i,j]=Q.splice(b,1)[0];if(d>D[key(i,j)])continue;
    // zona de control: al entrar junto a un enemigo hay que frenar
    if(d>0&&tope<90&&G.u.some(o=>o.hp>0&&o.l!==u.l&&Math.max(Math.abs(o.i-i),Math.abs(o.j-j))===1))continue;
    for(let a=-1;a<2;a++)for(let c=-1;c<2;c++){if(!a&&!c)continue;const x=i+a,y=j+c,tt=te(x,y);if(tt===3)continue;if(a&&c&&te(i+a,j)===3&&te(i,j+c)===3)continue;const o=enc[key(x,y)];if(o&&o.l!==u.l&&tope<90)continue;
      const n=d+PASA[t.k][tt][t.p-1]*(a&&c?1.35:1);if(n>tope+1e-6)continue;const k=key(x,y);if(D[k]===undefined||n<D[k]-1e-6){D[k]=n;P[k]=[i,j];Q.push([n,x,y]);}}}
  return {D,P};}
const libreEn=k=>{const [i,j]=k.split(',').map(Number);return !en(i,j);};
function camino(P,i,j){const r=[];let k=[i,j];while(k){r.unshift(k);k=P[key(k[0],k[1])];}return r;}
const jefe=u=>G.u.some(o=>o.hp>0&&o.l===u.l&&o!==u&&tipo(o).gen&&lejos(o,u)<=2);
function danio(a,b,i,j){const A=tipo(a),Z=tipo(b),t=te(b.i,b.j),fl=G.u.filter(o=>o.hp>0&&o.l===a.l&&o!==a&&lejos(o,b)===1).length;
  return A.at*(.45+.55*a.hp/A.hp)*TER[t].def*VENT(A,Z,t)*(1+.12*Math.min(3,fl))*(jefe(a)?1.2:1)*(1+.08*Math.min(5,a.xp))*(a.l?B.mur||1:B.bon||1);}
const cuenta=(a,b)=>{const d=Math.min(b.hp,Math.round(danio(a,b)));let r=0;if(b.hp-d>0&&lejos(a,b)<=tipo(b).al){const q=b.hp;b.hp-=d;r=Math.min(a.hp,Math.round(danio(b,a)*(tipo(b).k==='art'&&lejos(a,b)===1?.35:.65)));b.hp=q;}return [d,r];};

// ---- acciones, con animación ----
const espera=s=>new Promise(r=>{anim.push({t:0,d:s,f:()=>{},r});pide();});
function mueve(u,cam_,costo){return new Promise(r=>{const v=LENTO[tipo(u).p];const s=cam_.slice(1);u.mv=1;if(!s.length){r();return;}let k=0;u.x0=pos(cam_[0][0],cam_[0][1]);
  anim.push({t:0,d:1e9,f:(a,dt)=>{const w=PASA[tipo(u).k][te(s[k][0],s[k][1])][tipo(u).p-1];a.q=(a.q||0)+dt*v/Math.max(.7,w);const A=k?cam_[k]:cam_[0],Z=s[k],di=Z[0]-A[0],dj=Z[1]-A[1];u.d=Math.abs(di)>=Math.abs(dj)?(di>0?0:2):(dj>0?1:3);
    const p=pos(A[0],A[1]),q=pos(Z[0],Z[1]),c=Math.min(1,a.q);u.v=[p[0]+(q[0]-p[0])*c,p[1]+(q[1]-p[1])*c];u.ph=(u.ph||0)+dt*(tipo(u).k==='cab'?10:8);
    if(a.q>=1){a.q=0;k++;if(k>=s.length){u.v=null;u.ph=0;u.i=Z[0];u.j=Z[1];a.d=0;toma(u);}}},r});pide();});}
function toma(u){const p=pue(u.i,u.j);if(p&&p.l!==u.l){p.l=u.l;p.lev=1;if(!u.l){G.pl[0]+=10;toast('Tomaste '+p.n+' (+10 plata)');}else toast(BANDO[B.el][2]+' tomaron '+p.n);flo.push({t:'⚑',x:pos(u.i,u.j)[0],y:pos(u.i,u.j)[1]-50,c:'#ffe08a',v:1.3});}}
const mira2=(a,b)=>{const p=pos(a.i,a.j),q=pos(b.i,b.j),di=b.i-a.i,dj=b.j-a.j;a.d=Math.abs(di)>=Math.abs(dj)?(di>0?0:2):(dj>0?1:3);};
function golpe(a,b,d){return new Promise(r=>{mira2(a,b);const A=tipo(a),p=pos(a.i,a.j),q=pos(b.i,b.j);let dado=0;const dur=A.ar?.62:.42;
  anim.push({t:0,d:dur+.25,f:(z,dt)=>{const c=z.t/dur;if(!A.ar){const k=Math.sin(Math.min(1,c)*Math.PI)*.42;a.v=c<1?[p[0]+(q[0]-p[0])*k,p[1]+(q[1]-p[1])*k]:null;a.ph=(a.ph||0)+dt*10;}else a.tiro=Math.max(0,1-c*2.2);
    z.dib=A.ar&&c<1?()=>proyectil(A.ar,p,q,c):null;
    if(!dado&&c>=(A.ar?.8:.5)){dado=1;b.hp=Math.max(0,b.hp-d);b.gol=.3;flo.push({t:'−'+d,x:q[0],y:q[1]-46,c:b.l?'#ffe08a':'#ff9a80',v:1.2});for(let k=0;k<7;k++)flo.push({p:1,x:q[0]+rnd()*30-15,y:q[1]-14-rnd()*12,vx:rnd()*70-35,vy:-50*rnd()-14,c:['#c9b48a','#9a8458','#7a6a48'][k%3],v:.5});}},r:()=>{a.v=null;a.ph=0;a.tiro=0;r();}});pide();});}
function proyectil(k,p,q,c){const n=k==='bala'?1:5;for(let s=0;s<n;s++){const o=[(s%3-1)*13,(Math.floor(s/3)-.5)*9],t=Math.max(0,Math.min(1,c*1.35-s*.05)),x=p[0]+(q[0]-p[0])*t+o[0],y=p[1]+(q[1]-p[1])*t-20-Math.sin(t*Math.PI)*(k==='flecha'?42:k==='bala'?26:2)+o[1];if(t>=1||t<=0)continue;
    if(k==='flecha'){const a=Math.atan2(q[1]-p[1],q[0]-p[0])+(t-.5)*1.1;cx.strokeStyle='#3a2414';cx.lineWidth=2;cx.beginPath();cx.moveTo(x-Math.cos(a)*8,y-Math.sin(a)*8);cx.lineTo(x+Math.cos(a)*7,y+Math.sin(a)*7);cx.stroke();}
    else{cx.fillStyle='#20180f';cx.beginPath();cx.arc(x,y,k==='bala'?4.5:1.8,0,7);cx.fill();}}
  if(k!=='flecha'){const a=Math.atan2(q[1]-p[1],q[0]-p[0]);for(let s=0;s<(k==='bala'?7:9);s++){const r=6+c*20+s%4*3;cx.fillStyle='rgba(238,232,216,'+Math.max(0,.5-c*.5)+')';cx.beginPath();cx.arc(p[0]+Math.cos(a)*(22+c*26+s*3)+(s%3-1)*12,p[1]-22+Math.sin(a)*(14+c*10)-c*16+(s%2)*7,r*.6,0,7);cx.fill();}}}
async function pelea(a,b){const [d0,r0]=cuenta(a,b),az=()=>.9+rnd()*.2;a.at=1;a.mv=1;await golpe(a,b,Math.max(1,Math.round(d0*az())));
  if(b.hp>0&&r0>0){await golpe(b,a,Math.max(1,Math.round(r0*az())));if(a.hp<=0)b.xp++;}else if(b.hp<=0){a.xp++;if(!a.l)G.pl[0]+=4;}
  [a,b].forEach(u=>{if(u.hp<=0){u.ido=1;}});await espera(.28);G.u=G.u.filter(u=>u.hp>0);
  if([a,b].some(u=>u.hp<=0&&tipo(u).gen)){const c=[a,b].find(u=>u.hp<=0);toast(c.l?'¡Cayó el '+tipo(c).n.toLowerCase()+'! Los suyos pierden empuje':tipo(c).n+' se retira herido');}}

// ---- turnos ----
function renta(l){return G.p.filter(p=>p.l===l).length*(l?B.rin||6:7);}
function cura(l){vivas(l).forEach(u=>{if(!u.mv&&!u.at){const m=tipo(u).hp,p=pue(u.i,u.j),n=Math.min(m-u.hp,p?16:6);if(n>0){u.hp+=n;const q=pos(u.i,u.j);flo.push({t:'+'+n,x:q[0],y:q[1]-46,c:'#a6e08a',v:1});}}u.mv=0;u.at=0;});G.p.forEach(p=>{if(p.l===l)p.lev=0;});}
const olas=()=>[].concat(B.llega||[]);      // refuerzos del rival, una o varias tandas
function fin(){if(fase==='fin')return true;const obj=G.p.filter(p=>p.ob),el=vivas(1).length,yo=vivas(0).length;let r=0;
  if(!el&&!olas().some(o=>G.t<o.t))r=1;else if(!yo)r=-1;else if(B.def){if(obj.some(p=>p.l===1))r=-1;else if(G.t>B.lim)r=1;}else if(obj.length&&obj.every(p=>p.l===0))r=1;else if(G.t>B.lim)r=-1;
  if(r){fase='fin';guarda(1);setTimeout(()=>cierre(r>0),500);return true;}return false;}
async function terminar(){if(ocupado||fase!=='yo'||hist)return;elige(null);ocupado=true;cura(0);fase='el';pinta();
  try{await turnoRival();}catch(e){console.error(e);}
  cura(1);G.t++;if(!fin()){G.pl[0]+=renta(0);G.pl[1]+=renta(1);
    olas().forEach(o=>{if(G.t!==o.t)return;o.u.forEach(q=>pone(q[0],1,q[1],q[2]));toast(o.m);});
    fase='yo';guarda();}
  ocupado=false;pinta();pide();}
// el rival: cada tropa elige el ataque que más le conviene, y si no puede atacar avanza hacia un pueblo o hacia el jugador
async function turnoRival(){
  for(const u of vivas(1).sort((a,b)=>tipo(b).al-tipo(a).al)){if(u.hp<=0||fase==='fin')continue;const t=tipo(u),yo=vivas(0);if(!yo.length)break;
    const R=alcance(u,t.m),casas=Object.keys(R.D).filter(k=>k===key(u.i,u.j)||libreEn(k)).map(k=>k.split(',').map(Number));let m=null,mp=-1e9;const i0=u.i,j0=u.j,def=p=>TER[te(p[0],p[1])].def;
    const guardia=!B.def&&(t.gen||pue(u.i,u.j)&&pue(u.i,u.j).ob);
    for(const c of casas){if(guardia&&Math.max(Math.abs(c[0]-i0),Math.abs(c[1]-j0))>(t.gen?2:0))continue;if(t.k==='art'&&(c[0]!==i0||c[1]!==j0))continue;u.i=c[0];u.j=c[1];
      for(const e of yo){const d=lejos(u,e);if(d>t.al||(t.k==='art'&&d<2&&yo.length>1&&false))continue;const [da,re]=cuenta(u,e);let s=da-re*.7*(t.gen?1.6:1)+(da>=e.hp?26:0)+(tipo(e).gen?6:0)-def(c)*6+(t.al>1?d*2.5:0);const p=pue(c[0],c[1]);if(p&&p.l===0)s+=18;if(s>mp){mp=s;m={c,e};}}
      const p=pue(c[0],c[1]);if(p&&p.l===0&&!guardia){const s=30+(p.ob?40:0);if(s>mp){mp=s;m={c,e:null};}}}
    u.i=i0;u.j=j0;
    if(m){mirar(u);if(m.c[0]!==i0||m.c[1]!==j0)await mueve(u,camino(R.P,m.c[0],m.c[1]));if(m.e&&m.e.hp>0){await pelea(u,m.e);}if(fin())return;continue;}
    if(guardia)continue;
    if(!B.def&&!G.alerta&&!yo.some(e=>lejos(e,u)<=9))continue;G.alerta=1;
    // avanza: camino más corto hacia el pueblo ajeno o la tropa más cercana
    const L=alcance(u,99);let g=null,gd=1e9;G.p.filter(p=>p.l===0).forEach(p=>{const d=(L.D[key(p.i,p.j)]||999)-(B.def&&p.ob?7:3);if(d<gd){gd=d;g=[p.i,p.j];}});yo.forEach(e=>{const d=L.D[key(e.i,e.j)]||999;if(d<gd){gd=d;g=[e.i,e.j];}});if(!g)continue;
    const ruta=camino(L.P,g[0],g[1]);let paso=null;for(const c of ruta)if(R.D[key(c[0],c[1])]!==undefined&&(libreEn(key(c[0],c[1]))))paso=c;
    if(paso){mirar(u);await mueve(u,camino(R.P,paso[0],paso[1]));if(fin())return;}}
  G.p.filter(p=>p.l===1&&!p.lev&&!en(p.i,p.j)).forEach(p=>{const o=LEVA[B.el].filter(k=>T[k].con<=G.pl[1]);if(!o.length||vivas(1).length>=(B.max||9))return;const k=o[Math.floor(rnd()*o.length)];G.pl[1]-=T[k].con;const u=pone(k,1,...pos(p.i,p.j));if(u){u.mv=u.at=1;p.lev=1;}});}
function mirar(u){const p=pos(u.i,u.j);cam.m=[p[0]-422,p[1]-205];}

// ---- elegir, mover y atacar con el dedo ----
function elige(u){sel=u;mira=null;prev=null;alc=null;$('kPue').style.display='none';if(u&&!u.l&&!u.mv&&!u.at)alc=alcance(u,tipo(u).m);manchaDe();pinta();pide();}
const puedeDar=(u,e)=>!u.at&&(tipo(u).k!=='art'||!u.mv||lejos(u,e)<=tipo(u).al)&&lejos(u,e)<=tipo(u).al;
function toca(x,y){if(ocupado||fase!=='yo'||hist)return;
  // se elige la tropa más cercana al dedo: las figuras están por encima de su casilla
  let o=null,od=34;G.u.forEach(u=>{const p=pos(u.i,u.j),d=Math.hypot(p[0]-x,(p[1]-16-y)*1.25);if(d<od){od=d;o=u;}});
  const c=cel(x,y),yo=sel&&!sel.l?sel:null;
  if(o&&o.l&&yo&&!yo.at){let desde=null;if(lejos(yo,o)<=tipo(yo).al)desde=[yo.i,yo.j];else if(alc){let m=1e9;Object.keys(alc.D).forEach(k=>{if(!libreEn(k))return;const [i,j]=k.split(',').map(Number),d=Math.max(Math.abs(i-o.i),Math.abs(j-o.j));if(d>tipo(yo).al)return;const s=alc.D[k]*.5+TER[te(i,j)].def*4-d*3;if(s<m){m=s;desde=[i,j];}});}
    if(desde){if(mira===o){ataca(yo,o,desde);return;}const a=[yo.i,yo.j];yo.i=desde[0];yo.j=desde[1];prev=cuenta(yo,o);yo.i=a[0];yo.j=a[1];mira=o;pinta();pide();return;}
    sel=o;alc=null;mira=null;prev=null;manchaDe();pinta();pide();return;}
  const p=pue(c[0],c[1]);
  if(o&&o===sel&&p&&!p.l){abrePue(p);return;}
  if(o&&o!==sel){elige(o);return;}
  if(yo&&alc&&alc.D[key(c[0],c[1])]!==undefined&&!en(c[0],c[1])){anda(yo,c);return;}
  if(p&&!p.l){elige(null);abrePue(p);return;}
  elige(null);}
async function anda(u,c){ocupado=true;const r=camino(alc.P,c[0],c[1]);alc=null;mancha=null;await mueve(u,r);ocupado=false;if(fin()){pinta();return;}guarda();if(vivas(1).some(e=>puedeDar(u,e)))elige(u);else elige(null);}
async function ataca(u,e,d){ocupado=true;const r=alc&&(d[0]!==u.i||d[1]!==u.j)?camino(alc.P,d[0],d[1]):null;alc=null;mancha=null;mira=null;prev=null;pinta();if(r)await mueve(u,r);await pelea(u,e);ocupado=false;elige(null);if(!fin())guarda();}
function abrePue(p){const P=$('kPue'),lib=!en(p.i,p.j);let h='<h3>'+p.n+'</h3>';if(p.lev)h+='<p>Este pueblo ya reunió gente en este turno.</p>';else if(!lib)h+='<p>Para reunir gente, dejá libre la plaza.</p>';else if(vivas(0).length>=12)h+='<p>Ya tenés doce tropas: no entra más gente.</p>';
  h+=leva().map(k=>{const t=T[k];return '<button class="lact" data-lv="'+k+'"'+(p.lev||!lib||G.pl[0]<t.con||vivas(0).length>=12?' disabled':'')+'><b>'+t.n+'</b><small>'+t.con+' plata · '+PESO[t.p].toLowerCase()+' · mueve '+Math.floor(t.m)+'</small></button>';}).join('');P._p=p;P.style.display='flex';put(P,h);}
const leva=()=>LEVA[B.yo].concat(B.mas||[]);
$('kPue').addEventListener('click',e=>{const b=e.target.closest('[data-lv]');if(!b||b.disabled||ocupado)return;const p=$('kPue')._p,t=T[b.dataset.lv];if(G.pl[0]<t.con||en(p.i,p.j))return;G.pl[0]-=t.con;const u=pone(b.dataset.lv,0,...pos(p.i,p.j));if(u){u.mv=u.at=1;p.lev=1;toast(t.n+': listos para el próximo turno');}$('kPue').style.display='none';guarda();pinta();pide();});
$('kFin').addEventListener('click',terminar);
$('kSal').addEventListener('click',()=>{if(ocupado){toast('Esperá a que termine el movimiento');return;}if(G&&fase==='yo')guarda();alMenu();});

// ---- guardar ----
const KS='imperio-campana',lee=()=>{try{return JSON.parse(localStorage.getItem(KS))||{};}catch(e){return {};}};
let ens=null;                                 // escena mirada desde «Escenas»: no se guarda nada
function escribe(o){if(ens)return;try{localStorage.setItem(KS,JSON.stringify(o));}catch(e){}}
function guarda(borra){if(!G)return;const o=lee();if(borra)delete o.bat;else if(!B.suelta)o.bat={k:B.k,g:{...G,u:G.u.map(u=>({id:u.id,t:u.t,l:u.l,i:u.i,j:u.j,hp:u.hp,d:u.d,mv:u.mv,at:u.at,xp:u.xp}))},mas:B.mas,bon:B.bon,ley:B.ley};escribe(o);}

// ---- dibujo ----
let mancha=null;
// hasta dónde llega la tropa: una sola mancha de bordes suaves, sin marcar casillas
function manchaDe(){mancha=null;if(!alc)return;const c=document.createElement('canvas'),e=.5;c.width=MW*e;c.height=MH*e;const g=c.getContext('2d'),L=Object.keys(alc.D).filter(libreEn).map(k=>pos(...k.split(',').map(Number)));
  const pin=(r,f,op)=>{g.globalCompositeOperation=op;g.fillStyle=f;g.beginPath();L.forEach(p=>{g.moveTo((p[0]+58+r)*e,p[1]*e);g.ellipse(p[0]*e,p[1]*e,(56+r)*e,(28+r*.6)*e,0,0,7);});g.fill();};
  g.filter='blur(1px)';pin(3,'#ffe9a8','source-over');pin(-1.5,'#000','destination-out');g.filter='none';const c2=document.createElement('canvas');c2.width=c.width;c2.height=c.height;const h=c2.getContext('2d');h.fillStyle='#ffe9a8';h.beginPath();L.forEach(p=>{h.moveTo((p[0]+56)*e,p[1]*e);h.ellipse(p[0]*e,p[1]*e,55*e,27*e,0,0,7);});h.fill();g.globalCompositeOperation='source-over';g.globalAlpha=.24;g.drawImage(c2,0,0);mancha=c;}
const px=v=>Math.round(v*DP)/DP,ROMBO=[[0,-11],[-21,0],[21,0],[0,11]],ROMBOC=[[0,-13],[-25,0],[25,0],[0,13]];
function tropa(u){const t=tipo(u),H=HOJA[t.h],p=u.v||pos(u.i,u.j),C=col(u.l),e=t.h==='s16'||t.h==='s19'?(t.k==='pie'?.86:t.k==='art'?1:.82):.86,l=lam(t.h,t.gen?e*1.14:e);
  if(u===sel||u===mira){cx.beginPath();cx.ellipse(p[0],p[1],40,20,0,0,7);cx.fillStyle=u.l?'rgba(210,50,30,.32)':'rgba(255,224,138,.34)';cx.fill();cx.lineWidth=2.5;cx.strokeStyle=u.l?'#ff6a4a':'#ffe08a';cx.stroke();}
  else{cx.beginPath();cx.ellipse(p[0],p[1],36,18,0,0,7);cx.fillStyle=C[0]+'55';cx.fill();}
  if(!l)return;const n=t.k==='art'?1:t.gen?1:Math.max(1,Math.ceil(u.hp/t.hp*4)),R=t.k==='cab'?ROMBOC:ROMBO,L=n===1?[[0,2]]:n===2?[R[1],R[2]]:n===3?[R[0],R[1],R[2]]:R,g=t.gen?1.14*e:e;
  if(u.mv&&u.at&&!u.l&&fase==='yo')cx.globalAlpha=.72;if(u.ido)cx.globalAlpha=.35;
  L.forEach((o,k)=>{const ph=u.ph?Math.floor(u.ph+k*1.3)%4:0,sac=u.gol>0?Math.sin(u.gol*60+k)*2:0;cx.drawImage(l.c,(u.d*4+ph)*l.cw,t.f*l.ch,l.cw,l.ch,px(p[0]+o[0]-H.px*g+sac),px(p[1]+o[1]-H.py*g),l.w,l.h);});cx.globalAlpha=1;
  // bandera y vida
  const y=p[1]-(t.k==='cab'?64:54)-(t.gen?6:0),w=34;cx.fillStyle='#20140c';cx.fillRect(px(p[0]-w/2-1),px(y),w+2,7);cx.fillStyle=u.hp/t.hp<.35?'#e8602f':u.l?'#d8452e':'#7fc06a';cx.fillRect(px(p[0]-w/2),px(y+1),w*u.hp/t.hp,5);
  cx.fillStyle='#20140c';cx.fillRect(px(p[0]-w/2-13),px(y-4),12,13);cx.fillStyle=C[0];cx.fillRect(px(p[0]-w/2-12),px(y-3),10,11);cx.fillStyle=C[1];cx.fillRect(px(p[0]-w/2-12),px(y+1),10,3.5);
  if(t.gen)estrella(p[0]+w/2+8,y+3,6.5);else for(let k=0;k<Math.min(3,u.xp);k++){cx.fillStyle='#ffe08a';cx.fillRect(px(p[0]-w/2+k*7),px(y-5),5,3);}}
function estrella(x,y,r){cx.beginPath();for(let k=0;k<10;k++){const a=-Math.PI/2+k*Math.PI/5,q=k%2?r*.45:r;cx.lineTo(x+Math.cos(a)*q,y+Math.sin(a)*q);}cx.closePath();cx.fillStyle='#ffd45a';cx.fill();cx.lineWidth=1;cx.strokeStyle='#20140c';cx.stroke();}
function bandera(p){const q=pos(p.i,p.j),C=p.l<0?['#d8cdb4','#a89878']:col(p.l),x=q[0]+34,y=q[1]-4;cx.strokeStyle='#2a1a0e';cx.lineWidth=2.6;cx.beginPath();cx.moveTo(x,y);cx.lineTo(x,y-46);cx.stroke();cx.fillStyle=C[0];cx.beginPath();cx.moveTo(x+1,y-46);cx.quadraticCurveTo(x+12,y-50,x+25,y-44);cx.lineTo(x+25,y-29);cx.quadraticCurveTo(x+12,y-34,x+1,y-30);cx.closePath();cx.fill();cx.lineWidth=1;cx.strokeStyle='#20140c';cx.stroke();cx.fillStyle=C[1];cx.fillRect(x+1.5,y-40.5,23,4.5);if(p.ob)estrella(x+13,y-56,6.5);
  cx.font='400 14px "Marcellus SC",serif';cx.textAlign='center';cx.lineWidth=3.5;cx.strokeStyle='rgba(26,18,9,.85)';cx.strokeText(p.n,q[0],q[1]+34);cx.fillStyle='#fbf1dc';cx.fillText(p.n,q[0],q[1]+34);}
function dibuja(){const s=J.SC,dp=Math.min(2,s*(window.devicePixelRatio||1)),w=Math.round(844*dp),h=Math.round(390*dp);if(cv.width!==w||cv.height!==h){cv.width=w;cv.height=h;}if(lamDp!==dp){LAM={};lamDp=dp;}DP=dp;
  cam.x=Math.max(0,Math.min(MW-844,cam.x));cam.y=Math.max(0,Math.min(MH-390,cam.y));const X=Math.round(cam.x*dp),Y=Math.round(cam.y*dp);cx.setTransform(dp,0,0,dp,-X,-Y);
  const f=im(B.mapa+'.webp');if(ok(f)){const k=f.naturalWidth/MW;cx.drawImage(f,X/dp*k,Y/dp*k,844*k,390*k,X/dp,Y/dp,844,390);}else{cx.fillStyle='#4c5f2c';cx.fillRect(cam.x-1,cam.y-1,846,392);}
  if(mancha)cx.drawImage(mancha,0,0,MW,MH);
  const yo=sel&&!sel.l&&!sel.at?sel:null;if(yo)vivas(1).forEach(e=>{const cerca_=lejos(yo,e)<=tipo(yo).al||alc&&Object.keys(alc.D).some(k=>{const [i,j]=k.split(',').map(Number);return Math.max(Math.abs(i-e.i),Math.abs(j-e.j))<=tipo(yo).al&&libreEn(k);});if(cerca_){const p=pos(e.i,e.j);cx.beginPath();cx.ellipse(p[0],p[1],42,21,0,0,7);cx.lineWidth=3;cx.strokeStyle='#ff5a3a';cx.stroke();}});
  G.p.forEach(bandera);G.u.map(u=>[(u.v||pos(u.i,u.j))[1],u]).sort((a,b)=>a[0]-b[0]).forEach(z=>tropa(z[1]));anim.forEach(a=>a.dib&&a.dib());
  if(mira&&prev){const p=pos(mira.i,mira.j),t='−'+prev[0]+(prev[1]?'   ·   recibís −'+prev[1]:'');cx.font='800 14px "Alegreya Sans",sans-serif';const an=cx.measureText(t).width+20;cx.fillStyle='rgba(32,20,12,.92)';cx.beginPath();cx.roundRect(p[0]-an/2,p[1]-94,an,24,7);cx.fill();cx.fillStyle='#ffe9b0';cx.textAlign='center';cx.fillText(t,p[0],p[1]-77);}
  flo.forEach(o=>{cx.globalAlpha=Math.min(1,o.v*2);if(o.p){cx.fillStyle=o.c;cx.fillRect(o.x-2.5,o.y-2.5,5,5);}else{cx.font='800 18px "Alegreya Sans",sans-serif';cx.textAlign='center';cx.lineWidth=4;cx.strokeStyle='#20140c';cx.strokeText(o.t,o.x,o.y);cx.fillStyle=o.c;cx.fillText(o.t,o.x,o.y);}cx.globalAlpha=1;});}
function cuadro(ts){raf=0;if(!on||!G)return;const dt=Math.min(.05,(ts-(ult||ts))/1000);ult=ts;let vivo=false;
  anim.slice().forEach(a=>{a.t+=dt;a.f(a,dt);if(a.t>=a.d){anim.splice(anim.indexOf(a),1);a.r();}});
  flo=flo.filter(o=>{o.v-=dt;if(o.p){o.vy+=200*dt;o.x+=o.vx*dt;o.y+=o.vy*dt;}else o.y-=24*dt;return o.v>0;});G.u.forEach(u=>{if(u.gol>0)u.gol-=dt;});
  if(cam.m){const a=Math.max(0,Math.min(MW-844,cam.m[0])),b=Math.max(0,Math.min(MH-390,cam.m[1]));cam.x+=(a-cam.x)*Math.min(1,dt*7);cam.y+=(b-cam.y)*Math.min(1,dt*7);if(Math.hypot(a-cam.x,b-cam.y)<.6)cam.m=null;}
  vivo=anim.length||flo.length||cam.m||G.u.some(u=>u.gol>0);if(sucio||vivo){sucio=false;dibuja();}
  if((anim.length||flo.length||cam.m||sucio)&&!raf)raf=requestAnimationFrame(cuadro);else if(!raf)ult=0;}
(function(){let d=null;const P=e=>{const r=cv.getBoundingClientRect();return [(e.clientX-r.left)/J.SC,(e.clientY-r.top)/J.SC];};
  cv.addEventListener('pointerdown',e=>{const p=P(e);d={x:p[0],y:p[1],cx:cam.x,cy:cam.y,m:0,id:e.pointerId};try{cv.setPointerCapture(e.pointerId);}catch(_){}});
  cv.addEventListener('pointermove',e=>{if(!d||d.id!==e.pointerId)return;const p=P(e);if(!d.m&&Math.hypot(p[0]-d.x,p[1]-d.y)>9)d.m=1;if(d.m){cam.m=null;cam.x=d.cx-(p[0]-d.x);cam.y=d.cy-(p[1]-d.y);pide();}});
  cv.addEventListener('pointerup',e=>{if(!d||d.id!==e.pointerId)return;if(!d.m)toca(d.x+cam.x,d.y+cam.y);d=null;});cv.addEventListener('pointercancel',()=>{d=null;});addEventListener('resize',()=>pide());
  document.addEventListener('visibilitychange',()=>{ult=0;if(!document.hidden)pide();});})();
function pinta(){if(!G)return;put($('kTop'),'<span style="color:#fbf1dc">'+B.t+'</span><span style="color:#c9ab7c">Turno <b style="color:#fbf1dc">'+Math.min(G.t,B.lim)+'</b> de '+B.lim+'</span><span style="color:#f6cf7e">'+G.pl[0]+' plata <small style="color:#9fc27a">+'+renta(0)+'</small></span>');
  $('kFin').disabled=fase!=='yo';$('kFin').textContent=fase==='el'?'Turno rival…':'Terminar turno';const F=$('kFic');
  const u=sel&&sel.hp>0?sel:null;F.style.display=u?'flex':'none';if(!u)return;const t=tipo(u),z=te(u.i,u.j);
  put(F,'<h3>'+t.n+'</h3><div class="d"><span>Vida <b>'+u.hp+'/'+t.hp+'</b></span><span>Ataque <b>'+t.at+'</b></span><span>Alcance <b>'+t.al+'</b></span><span>Peso <b>'+PESO[t.p].toLowerCase()+'</b></span><span>Mueve <b>'+Math.floor(t.m)+'</b></span></div><p>'+TER[z].n+(TER[z].def<1?': recibe menos daño':TER[z].def>1?': recibe más daño':'')+(t.gen?'. Las tropas cercanas pegan 20% más':'')+'</p>'+
    (mira?'<p style="color:#ffb59a;font-weight:800">Tocá otra vez a '+tipo(mira).n.toLowerCase()+' para atacar</p>':!u.l&&u.at?'<p>Ya actuó en este turno</p>':!u.l&&!u.mv?'<p style="color:#f6cf7e;font-weight:800">Tocá la zona clara para mover</p>':''));}

// ---- empezar una batalla ----
const NOM={costa:['Aldea','Real de la costa','Embarcadero'],mborore:['Mbororé','Campamento de la bandeira','Acaraguá'],piedras:['Las Piedras','Estancia','Canelón Chico'],borja:['Santo Tomé','San Borja','Paso del río'],purificacion:['Purificación','Estancia del medio','Posta del este','Rincón del sur']};
const DUE={costa:[0,1,1],mborore:[0,1,0],piedras:[1,-1,0],borja:[0,1,-1],purificacion:[0,0,1,-1]},OBJ={costa:[0,1,1],mborore:[0,1,0],piedras:[1,0,0],borja:[0,1,0],purificacion:[1,0,0,0]};
async function empieza(k,op,gu){op=op||{};B={...BAT[k],k,...op};B.a_=B.a_.concat(op.ex||[]);im(B.mapa+'.webp');
  try{mapa=await fetch(V+B.mapa+'.json').then(r=>{if(!r.ok)throw 0;return r.json();});}catch(e){toast('No se pudo cargar el mapa. Revisá la conexión');show('menu');return;}
  cierraEsc();anim=[];flo=[];ocupado=false;fase='yo';mancha=null;
  if(gu){G=gu;nid=Math.max(0,...G.u.map(u=>u.id))+1;}
  else{G={t:1,pl:[B.pla,B.pe],u:[],p:mapa.p.map((q,n)=>({i:q[0],j:q[1],n:NOM[B.mapa][n],l:DUE[B.mapa][n],ob:(B.ob||OBJ[B.mapa])[n]})),alerta:0};B.a_.forEach(q=>pone(q[0],0,q[1],q[2]));B.b_.forEach(q=>pone(q[0],1,q[1],q[2]));}
  new Set(G.u.map(u=>HOJA[T[u.t].h].s)).forEach(im);on=true;const j=vivas(0).find(u=>tipo(u).gen)||vivas(0)[0];sel=null;alc=null;mira=null;if(j){const p=pos(j.i,j.j);cam={x:p[0]-300,y:p[1]-215,m:null};}
  pinta();pide();if(!gu){guarda();toast(B.obj);}}
function cierra(){on=false;G=null;anim=[];cancelAnimationFrame(raf);raf=0;LAM={};mancha=null;cierraEsc();}
// ---- hojas de historia, elección y resultado ----
const E=$('kEsc');function cierraEsc(){E.style.display='none';E.innerHTML='';hist=null;}
function hoja(o){hist=1;E.style.display='block';E.style.background=o.fondo?'#1c120b url('+o.fondo+') left center/cover':'rgba(18,11,7,.45)';
  E.innerHTML=(o.fig?'<div aria-hidden="true" style="position:absolute;left:18px;bottom:22px;display:flex;align-items:flex-end">'+o.fig.map(f=>retrato(f[0],f[1])).join('')+'</div>':'')+'<div class="hoja scroll"><div class="f">'+o.f+'</div><h2>'+o.t+'</h2>'+o.p.map(x=>'<p>'+x+'</p>').join('')+(o.h?'<p class="h">'+o.h+'</p>':'')+o.op.map((q,n)=>'<button class="lact'+(n?'':' own')+'" data-q="'+n+'"><b>'+q[0]+'</b>'+(q[1]?'<small>'+q[1]+'</small>':'')+'</button>').join('')+'</div>';
  E.onclick=e=>{const b=e.target.closest('[data-q]');if(b)o.op[+b.dataset.q][2]();};}
function retrato(t,d){const q=T[t],H=HOJA[q.h],k=H.w>50?2.05:2.5;return '<span style="display:block;flex:none;margin-right:'+-H.w*k*.34+'px;width:'+H.w*k+'px;height:'+H.h*k+'px;background:url('+V+H.s+') '+-(d*4)*H.w*k+'px '+-q.f*H.h*k+'px/'+16*H.w*k+'px '+H.f*H.h*k+'px;filter:drop-shadow(0 4px 6px rgba(0,0,0,.45))"></span>';}
function cierre(g){$('kPue').style.display='none';const v=vivas(0).length,f=alFin,b=B;hoja({f:b.a,t:g?'Victoria':'Derrota',p:[g?(b.def?'Aguantaron hasta el final. '+b.t+' sigue en pie.':'El campo es tuyo en '+Math.min(G.t,b.lim)+' turnos, con '+v+' tropas en pie.'):(v?'Se acabó el tiempo o se perdió el lugar que había que cuidar.':'No quedó ninguna tropa en pie.')],
  op:g?[['Seguir','',()=>{cierraEsc();f?f(true,v):menuBat();}]]:[['Volver a intentar','Con las mismas tropas',()=>empieza(b.k,b.ley||{suelta:b.suelta})],[f&&!f.hist?'Aceptar la derrota':'Volver','',()=>{cierraEsc();f&&!f.hist?f(false,v):alMenu();}]]});}

// ---- batalla suelta ----
const tarj=(k,x)=>'<button class="car" data-b="'+k+'"><i style="background-image:url('+V+BAT[k].mapa+'.webp)"></i><span><small>'+BAT[k].a+(BAT[k].nota?' · '+BAT[k].nota.toLowerCase():'')+'</small><b>'+BAT[k].t+'</b>'+BAT[k].txt+'</span></button>';
const cab=(t,s)=>'<div style="display:flex;align-items:center;gap:12px"><button class="cuad panel" style="position:static;flex:none" data-x="1" aria-label="Volver al menú">'+flecha+'</button><div><h2>'+t+'</h2><div class="f">'+s+'</div></div></div>';
function menuBat(){ens=null;cierra();show('camp');hist=1;alFin=null;E.style.display='block';E.style.background='#1c120b';E.innerHTML='<div class="lista scroll">'+cab('Batallas','Elegí un combate')+'<div style="display:flex;gap:14px">'+tarj('costa')+tarj('mborore')+'</div></div>';
  E.onclick=e=>{if(e.target.closest('[data-x]')){cierra();show('menu');return;}const b=e.target.closest('[data-b]');if(b){alFin=null;empieza(b.dataset.b,{suelta:1,ley:{suelta:1}});}};}
// desde el mapa de territorios: se pelea por esa tierra
// la batalla final de la campaña
function final(op,f){ens=null;cierra();show('camp');const o={suelta:1,...op};o.ley={...o};alFin=(g,v)=>{cierra();f(g,v);};empieza('carabelas',o);}
function porTierra(o){ens=null;cierra();show('camp');const k=o.el==='p'?'mborore':'costa',op={suelta:1,t:o.n,a:o.a,nota:''};op.ley={...op};alFin=(g)=>{cierra();o.fin(g);};empieza(k,op);}

// ===================== PARTE II · LOS PUEBLOS LIBRES =====================
let C=null;const F=n=>V+n+'.webp',guardaC=()=>{const o=lee();o.art=C;escribe(o);};
const suma=o=>{Object.keys(o).forEach(k=>{C[k]=Math.max(0,Math.min(10,(C[k]||0)+o[k]));});};
const pasa=(n,o)=>()=>{if(o)suma(o);C.c=n;guardaC();capitulo();};
const ef=(a,u,n)=>[a&&'autonomía '+(a>0?'+':'−')+Math.abs(a),u&&'unión '+(u>0?'+':'−')+Math.abs(u),n&&'pueblos nativos '+(n>0?'+':'−')+Math.abs(n)].filter(Boolean).join(' · ');
function pelea2(k,op,sig){return ()=>{const o={...op,ley:null};o.ley={...op};alFin=(g,v)=>{C.v=(C.v||0)+v;pasa(sig)();};alFin.hist=1;empieza(k,o);};}
const CAP={
 ini:()=>({f:'Natives Empire · Parte II',t:'Los Pueblos Libres',fondo:F('piedras'),fig:[['o_cha',0],['o_art',0],['o_mis',0]],p:['1811. La Banda Oriental se levanta contra Montevideo. Al frente va José Artigas, capitán de blandengues, y con él cabalgan gauchos, libertos, charrúas y guaraníes de las Misiones.','Tus decisiones mueven tres cosas: la <b>autonomía</b> del Plata, la <b>unión</b> con España, Portugal y Brasil, y la confianza de los <b>pueblos nativos</b>.'],h:'Es historia imaginada. Los hechos de 1811 a 1816 ocurrieron; desde ahí, este juego toma otro camino.',op:[['Empezar','',pasa('car')]]}),
 car:()=>({f:'Abril de 1811',t:'La gente que se suma',fondo:F('piedras'),fig:[['o_gau',0],['o_cha',0]],p:['Un jinete charrúa llega al campamento. Su gente conoce cada paso y cada cuchilla, y pregunta qué va a pasar con sus tierras cuando esto termine.'],op:[
  ['«La tierra es de ustedes y lo vamos a escribir»','Se suman lanceros charrúas · '+ef(0,0,2),()=>{C.cha=2;pasa('pie',{nat:2})();}],
  ['«Peleen con nosotros y después se verá»','Vienen algunos charrúas y sumás un cañón · '+ef(1,0,-1),()=>{C.cha=1;C.can=1;pasa('pie',{aut:1,nat:-1})();}],
  ['Llamar también a los esclavizados: el que pelea queda libre','Se suma infantería de libertos · '+ef(1,0,1),()=>{C.cha=1;C.lib=1;pasa('pie',{aut:1,nat:1})();}]]}),
 pie:()=>({f:BAT.piedras.a,t:'Las Piedras',fondo:F('piedras'),fig:[['r_inf',1],['r_jef',1]],p:[BAT.piedras.txt,'<b>'+BAT.piedras.obj+'.</b> Tenés '+BAT.piedras.lim+' turnos.'],op:[['Dar batalla','',pelea2('piedras',{ex:[].concat(C.cha>0?[['o_cha',420,500]]:[],C.cha>1?[['o_cha',480,430]]:[],C.lib?[['o_lib',340,600]]:[],C.can?[['o_can',300,680]]:[])},'cle')]]}),
 cle:()=>({f:'Tarde del 18 de mayo',t:'Los vencidos',fondo:F('piedras'),fig:[['o_art',0],['r_jef',2]],p:['Posadas se rinde. Hay heridos de los dos lados tirados en el pasto, y algunos piden desquite.'],h:'De ese día quedó la orden de Artigas de curar a los heridos y tener clemencia con los vencidos.',op:[
  ['Curar a todos y dejar ir a los que juren no volver','La noticia llega a España · '+ef(0,2,0),pasa('ins',{uni:2})],['Curarlos y canjearlos por presos de Montevideo',ef(1,1,0),pasa('ins',{aut:1,uni:1})],['Llevarlos presos a la frontera',ef(2,-1,0),pasa('ins',{aut:2,uni:-1})]]}),
 ins:()=>({f:'Abril de 1813',t:'Las Instrucciones',fondo:F('purificacion'),fig:[['o_art',0]],p:['El congreso oriental tiene que decidir qué piden sus diputados. Nadie quiere volver a obedecer a un virrey. La pregunta es qué hacer con España.'],h:'En la historia real, las Instrucciones pedían la independencia absoluta. Acá empieza el desvío.',op:[
  ['Gobierno propio, y una mesa común con las coronas','Cada pueblo se gobierna; nadie manda sobre otro · '+ef(1,3,0),pasa('tie',{aut:1,uni:3})],['Gobierno propio primero; la mesa común, cuando nos reconozcan',ef(3,1,0),pasa('tie',{aut:3,uni:1})],['Que cada pueblo nativo mande también su diputado',ef(1,1,2),pasa('tie',{aut:1,uni:1,nat:2})]]}),
 tie:()=>({f:'Septiembre de 1815',t:'El reparto de tierras',fondo:F('purificacion'),fig:[['o_mis',0],['o_cha',0]],p:['En Purificación se escribe el Reglamento de Tierras. Hay estancias abandonadas y mucha gente sin nada. ¿Quién elige primero?'],h:'El reglamento de 1815 daba prioridad a negros libres, zambos, indios y criollos pobres.',op:[
  ['Los más infelices primero, y tierra en común para charrúas y guaraníes','Más tropas nativas en Misiones · '+ef(0,0,3),()=>{C.mis=2;pasa('bor',{nat:3})();}],['Por partes iguales, con ganado para cada familia','Más plata en Misiones · '+ef(1,0,1),()=>{C.plata=1;pasa('bor',{aut:1,nat:1})();}],['Devolver algunas estancias para calmar a Madrid','Más plata en Misiones · '+ef(-1,2,-2),()=>{C.plata=1;pasa('bor',{aut:-1,uni:2,nat:-2})();}]]}),
 bor:()=>({f:BAT.borja.a,t:'Andresito cruza el Uruguay',fondo:F('borja'),fig:[['o_and',0],['o_mis',0]],p:[BAT.borja.txt,'<b>'+BAT.borja.obj+'.</b> Los refuerzos portugueses llegan en el turno '+BAT.borja.llega.t+'.'],op:[['Cruzar el río','',pelea2('borja',{pla:BAT.borja.pla+(C.plata?35:0),mas:C.cha?['o_cha']:[],ex:C.mis?[['o_mis',180,420],['o_cha',260,330]]:[['o_mis',180,420]]},'rio')]]}),
 rio:()=>({f:'Primavera de 1816',t:'Una carta a Río de Janeiro',fondo:F('borja'),fig:[['o_and',0],['p_jef',2]],p:['San Borja es de los guaraníes otra vez. En Río vive toda la corte de Portugal, que un año antes hizo de Brasil un reino con los mismos derechos que Lisboa. Es un buen momento para escribirles.'],op:[
  ['Ofrecer paz y una silla en la mesa común','Portugal y Brasil escuchan · '+ef(0,3,0),pasa('jun',{uni:3})],['Paz, si las Misiones quedan gobernadas por guaraníes',ef(1,1,2),pasa('jun',{aut:1,uni:1,nat:2})],['Que primero saquen sus tropas de la frontera',ef(2,0,0),pasa('jun',{aut:2})]]}),
 jun:()=>({f:'1820',t:'Las coronas ceden',fondo:F('purificacion'),fig:[['r_jef',1],['p_jef',1]],p:['En enero, el ejército que España había juntado para reconquistar América se subleva y el rey tiene que jurar la Constitución. En agosto, Oporto también se levanta y pide Cortes.','Las dos coronas mandan delegados al Plata. Por primera vez, vienen a conversar.'],h:'Las dos revoluciones de 1820 ocurrieron. El viaje de los delegados, no.',op:[
  ['Reunirlos en Purificación, con los caciques sentados a la mesa',ef(0,1,2),pasa('mes',{uni:1,nat:2})],['Reunirlos en Purificación, solo con los gobiernos',ef(1,2,-1),pasa('mes',{aut:1,uni:2,nat:-1})]]}),
 mes:()=>({f:BAT.mesa.a,t:'La mesa larga',fondo:F('purificacion'),fig:[['r_jef',1],['p_inf',1]],p:[BAT.mesa.txt,'<b>'+BAT.mesa.obj+'.</b>'],op:[['Defender la mesa','',pelea2('mesa',{pla:BAT.mesa.pla+(C.uni>=7?25:0),mas:C.cha?['o_cha']:[],ex:C.nat>=6?[['o_cha',620,310],['o_cha',470,260],['o_can',390,210]]:[['o_can',390,210]]},'fin')]]}),
 fin:()=>{const a=C.aut||0,u=C.uni||0,n=C.nat||0,buena=u>=6;let t,p;
  if(buena&&n>=6){t='La Comunidad Iberoamericana';p=['España, Portugal, Brasil y los pueblos de habla hispana firman como iguales. Cada uno con su gobierno, sus leyes y su bandera; en común, el comercio, la defensa y una asamblea que se junta cada dos años en una ciudad distinta.','En la primera sesión se habla en castellano, en portugués y en guaraní. Los charrúas y los guaraníes tienen bancas propias, y su tierra queda escrita en el tratado.'];}
  else if(buena){t='Una Comunidad con una silla vacía';p=['España, Portugal, Brasil y los pueblos de habla hispana firman como iguales, cada uno con su gobierno, y comparten comercio, defensa y asamblea.','Pero en la mesa falta gente. Los charrúas y los guaraníes que pelearon por ella miran la firma desde afuera. Esa deuda va a volver.'];}
  else if(n>=6){t='La Liga de los Pueblos';p=['Las coronas reconocen al Plata, pero la mesa común queda en un tratado de comercio. Lo que sí nace es otra cosa: una liga de provincias donde los pueblos nativos gobiernan su tierra y mandan sus propios diputados.','La puerta con España, Portugal y Brasil queda entornada.'];}
  else{t='Un tratado frágil';p=['Se firma un acuerdo entre España, Portugal, Brasil y el Plata, pero cada parte lo lee a su manera. No hay guerra, y tampoco hay confianza.','Los pueblos nativos siguen esperando la respuesta que pidieron en 1811.'];}
  return {f:'Diciembre de 1820',t,fondo:F('purificacion'),fig:[['o_cha',0],['o_art',0],['o_mis',0]],p:p.concat(['Autonomía <b>'+a+'</b> · Unión <b>'+u+'</b> · Pueblos nativos <b>'+n+'</b>']),op:ens?[['Volver a las escenas','',()=>alMenu()]]:[['Jugar de nuevo','Hay cuatro finales',()=>{C=nueva();guardaC();capitulo();}],['Volver al menú','',()=>alMenu()]]};}};
const nueva=()=>({c:'ini',aut:3,uni:0,nat:2});
const ORD=['ini','car','pie','cle','ins','tie','bor','rio','jun','mes'];
function anota(){if(ens||!window.vistaEscena)return;if(C.c!=='fin'){ORD.slice(0,ORD.indexOf(C.c)+1).forEach(k=>window.vistaEscena('p_'+k));return;}ORD.forEach(k=>window.vistaEscena('p_'+k));window.vistaEscena('p_fin'+(10+((C.uni||0)>=6?0:2)+((C.nat||0)>=6?0:1)));}
function ensayo(k,v,f){cierra();ens=f;C={...nueva(),cha:1,...v,c:k};capitulo();}
const alMenu=()=>{const f=ens;ens=null;cierra();f?f():show('menu');};
function capitulo(){cierra();show('camp');anota();const o=CAP[C.c]();hoja(o);const x=document.createElement('button');x.className='cuad panel';x.setAttribute('aria-label','Volver al menú');x.style.cssText='position:absolute;left:6px;top:6px';x.innerHTML=flecha;x.onclick=alMenu;E.appendChild(x);}
function artigas(otra){ens=null;const o=lee();C=otra||!o.art||o.art.c==='fin'?nueva():o.art;if(!otra&&o.bat&&o.bat.k&&C.c!=='ini'&&SIG[o.bat.k]===C.c){show('camp');alFin=(g,v)=>{C.v=(C.v||0)+v;pasa(SIG2[o.bat.k])();};alFin.hist=1;empieza(o.bat.k,{mas:o.bat.mas,ley:o.bat.ley},o.bat.g);return;}if(otra){delete o.bat;escribe(o);}guardaC();capitulo();}
const SIG={piedras:'pie',borja:'bor',mesa:'mes'},SIG2={piedras:'cle',borja:'rio',mesa:'fin'};
window.campana={batallas:menuBat,artigas,porTierra,final,ensayo,hay:()=>{const o=lee();return !!(o.art&&o.art.c!=='ini'&&o.art.c!=='fin');},
 _t:{get G(){return G;},get B(){return B;},get C(){return C;},set C(v){C=v;},get fase(){return fase;},get ocupado(){return ocupado;},T,te,alcance,cuenta,lejos,vivas:l=>vivas(l),capitulo,empieza,elige,toca,terminar,pos,en,CAP,ataca,anda,tipo,key,libreEn}};
})();
