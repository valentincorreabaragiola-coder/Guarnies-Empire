# Aldeas que se visitan en One Life: escena de 1000x560 (1x). La baldosa (0,0), con el fuego, cae en el píxel (500,300).
# 'plata' es la costa vacía del modo Desembarco: 1400x900 con la baldosa (0,0) en (640,430).
# uso: python3 visita.py selva|pampa|rio|plata SALIDA.png [escala] [muestras]
import sys, os, math; AQUI=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, AQUI)
import iso; from iso import *
import edificios as E
kind=sys.argv[1]; out=sys.argv[2]; esc=float(sys.argv[3]) if len(sys.argv)>3 else 2; ms=int(sys.argv[4]) if len(sys.argv)>4 else 48
iso.reset(); sc=iso.sc; g=mats(); R.seed({'selva':5,'pampa':11,'rio':17,'plata':23}[kind])
W0,H0,X0,Y0=(1400,900,640,430) if kind=='plata' else (1000,560,500,300)
T=lambda px,py:(((px-X0)/32+(py-Y0)/16)/2, ((py-Y0)/16-(px-X0)/32)/2)
def P(x,y): return (X0+(x-y)*32, Y0+(x+y)*16)
sm=lambda a,b,t:(lambda q:q*q*(3-2*q))(max(0,min(1,(t-a)/(b-a))))
N=lambda x,y,s,o=0:noise.noise(Vector((x*s+o,y*s-o,o*1.3)))
# las casas; el juego usa estos mismos puntos para no dejar caminar por encima
CASAS=[] if kind=='plata' else [(-4,-.6),(-.6,-4),(-4.6,3.4),(3.4,-4.6)]
orilla={'selva':99,'pampa':8.6,'rio':5.2,'plata':9.6}[kind]
shore=lambda y: orilla+.5*math.sin(y*.42+.6)+.3*math.sin(y*.95)
CAMINO=((0,0),(9.2,2)) if kind=='plata' else ((0,0),(1.2,9.5))                      # por acá se llega y se vuelve
def dseg(p,a,b):
    dx,dy=b[0]-a[0],b[1]-a[1]; t=max(0,min(1,((p[0]-a[0])*dx+(p[1]-a[1])*dy)/(dx*dx+dy*dy))); return math.hypot(p[0]-a[0]-t*dx,p[1]-a[1]-t*dy)
def road(x,y):
    w=.16*N(x,y,1.1,5)+.05*N(x,y,4,2); fuerza=1 if kind=='selva' else .75
    v=min([math.hypot(x,y)-1.7,dseg((x,y),*CAMINO)-.38]+[dseg((x,y),(0,0),c)-.24 for c in CASAS]+[math.hypot(x-a,y-b)-1.2 for a,b in CASAS])
    return fuerza*(1-sm(-.1,.3,v+w))
def height(x,y):
    r=math.hypot(x,y); h=(.14 if kind=='selva' else .3)*N(x,y,.22)*sm(6,11,r); d=shore(y)-x
    return h*sm(0,2,d)-.75*(1-sm(-1.6,.55,d)) if orilla<50 else h
def selva(x,y):
    if kind!='selva': return 0
    px,py=P(x,y); q=math.hypot((px-X0)/430,(py-Y0-30)/215)+N(x,y,.25,9)*.28; return sm(.93,1.08,q)*(1 if dseg((x,y),*CAMINO)>.9 else 0)
n0,n1,st=(-30,32,.12) if kind=='plata' else (-22,22,.1); K=int((n1-n0)/st)+1; V=[];C=[]
for j in range(K):
    y=n0+j*st
    for i in range(K):
        x=n0+i*st; px,py=P(x,y)
        if -80<px<W0+80 and -80<py<H0+120: V.append(B(x,y,height(x,y))); C.append((road(x,y),1-sm(.05,.75,shore(y)-x),selva(x,y),1))
        else: V.append(B(x,y,0)); C.append((0,0,0,1))
F=[(j*K+i,(j+1)*K+i,(j+1)*K+i+1,j*K+i+1) for j in range(K-1) for i in range(K-1)]
# suelo, agua y vegetación: las mismas recetas de terreno.py
src=open(os.path.join(AQUI,'terreno.py'),encoding='utf8').read()
exec(src[src.index("m=bpy.data.materials.new('suelo')"):src.index('# agua: poco')])
if kind!='selva':      # pasto más seco y claro
    for r in nt.nodes:
        if r.type=='VALTORGB' and abs(r.color_ramp.elements[0].color[0]-.10)<.001: r.color_ramp.elements[0].color=(.20,.23,.05,1); r.color_ramp.elements[1].color=(.40,.38,.12,1)
if orilla<50: exec(src[src.index('# agua: poco'):src.index('# ---- vegetación')])
exec(src[src.index('# ---- vegetación'):src.index('def free(')])
def libre(x,y,rr):
    if math.hypot(x,y)<4.4+rr or x>shore(y)-.4-rr*.5: return False
    if any(math.hypot(x-a,y-b)<2.1+rr for a,b in CASAS) or dseg((x,y),*CAMINO)<.7+rr*.6: return False
    px,py=P(x,y); return not(py>Y0+20 and abs(px-X0)<330 and rr>.3 and kind!='selva') and not (py>Y0+20 and selva(x,y)<.5 and rr>.3)
pts=[]
for _ in range(16000):
    px,py=R.uniform(-60,W0+60),R.uniform(-50,H0+110); x,y=T(px,py); q=selva(x,y); dens={'selva':.02+.98*q,'pampa':.006,'rio':.03,'plata':0}[kind]
    if R.random()>dens or not libre(x,y,.5): continue
    if any((x-a)**2+(y-b)**2<(.4 if q>.5 else 2.2) for a,b in pts): continue
    pts.append((x,y)); pal={'selva':.12,'pampa':.1,'rio':.8}[kind]; put(R.choice(palms if R.random()<pal else trees),x,y,R.uniform(.85,1.3))
print('arboles',len(pts))
for _ in range(700 if kind=='selva' else 420 if kind=='plata' else 320):
    x,y=T(R.uniform(-40,W0+40),R.uniform(-40,H0+60))
    if libre(x,y,.1): put(R.choice(bush),x,y,R.uniform(.4,1.0))
if kind!='selva': tufts+=[tuft(34,.24,mat('pajabrava',(.34,.30,.08),(.52,.44,.16),1,var=.3,trans=.3)) for _ in range(4)]
for _ in range(9000 if kind=='selva' else 30000 if kind=='plata' else 14000):
    x,y=T(R.uniform(-20,W0+20),R.uniform(-20,H0+40))
    if x<shore(y)-.4 and road(x,y)<.3 and selva(x,y)<.8 and N(x,y,.8,1)>-.25: put(R.choice(tufts),x,y,R.uniform(.6,1.25))
if orilla<50:
    y=-24
    while y<26:
        if not(-1<y<2) and R.random()<.8: put(R.choice(reeds),shore(y)+R.uniform(-.3,.15),y,R.uniform(.7,1.2),-.12)
        y+=.09
# ---- casas ----
estera=mat('estera',(.42,.31,.14),(.62,.49,.25),9,var=.25,bump=.4)
def toldo(cx,cy,axis):
    """toldo de esteras sobre estacas: bajo, abierto al frente, techo inclinado hacia atrás"""
    L,D,hf,hb=2.2,1.25,.86,.56
    Q=(lambda a,b,z:(cx+a,cy+b,z)) if axis=='x' else (lambda a,b,z:(cx+b,cy+a,z))
    for a in (-L/2,-L/6,L/6,L/2): pole(Q(a,D/2,0),Q(a,D/2,hf+.12),.032,g.wood); pole(Q(a,-D/2,0),Q(a,-D/2,hb+.1),.03,g.wood)
    pole(Q(-L/2-.1,D/2,hf),Q(L/2+.1,D/2,hf),.028,g.wood); pole(Q(-L/2-.1,-D/2,hb),Q(L/2+.1,-D/2,hb),.028,g.wood)
    def tiras(p,q,r,s,n):       # panel de juncos cosidos, tira por tira
        p,q,r,s=[Vector(B(*k)) for k in (p,q,r,s)]; V,F=[],[]
        nn=(q-p).cross(s-p).normalized()*.02
        for k in range(n):
            a,b=k/n,(k+.93)/n; o=nn*R.uniform(-1,1); i=len(V); V+=[p.lerp(q,a)+o,p.lerp(q,b)+o,s.lerp(r,b)+o,s.lerp(r,a)+o]; F.append((i,i+1,i+2,i+3))
        mesh('estera',V,F,estera)
    for k in range(4):          # techo: cuatro esteras que se pisan
        a=-L/2-.12+k*(L+.24)/4; tiras(Q(a,-D/2-.14,hb+.02+k%2*.03),Q(a+L/4+.12,-D/2-.14,hb+.02+k%2*.03),Q(a+L/4+.12,D/2+.18,hf+.06+k%2*.03),Q(a,D/2+.18,hf+.06+k%2*.03),9)
    tiras(Q(-L/2,-D/2,0),Q(L/2,-D/2,0),Q(L/2,-D/2,hb),Q(-L/2,-D/2,hb),34)
    for a in (-L/2,L/2): tiras(Q(a,-D/2,0),Q(a,D/2,0),Q(a,D/2,hf),Q(a,-D/2,hb),20)
    box(Q(0,-.05,.0),(L*.8,.7,.03) if axis=='x' else (.7,L*.8,.03),mat('cuero',(.24,.13,.06),(.38,.23,.12),5))
for k,(x,y) in enumerate(CASAS):
    ax='x' if k in (1,3) else 'y'
    if kind=='selva':
        L,W,H=[(2.7,1.4,1.05),(2.3,1.5,1.2),(2.1,1.3,.95),(2.5,1.35,1.0)][k]; oga(g,(x,y),L,W,H,ax)
    else: toldo(x,y,ax)
if kind!='plata': fire(g,0,0,1.15)
for x,y in ((1.1,-1.9),(1.35,-1.7),(1.0,-1.6)) if kind!='plata' else (): pot(g,x,y,.12)
for y in (-2.3,-1.5) if kind!='plata' else (): pole((-2.1,y,0),(-2.1,y,.6),.028,g.wood)      # cueros y pescado secándose
if kind!='plata': pole((-2.1,-2.4,.56),(-2.1,-1.4,.56),.02,g.wood)
for k in range(4 if kind!='plata' else 0): box((-2.1,-2.2+k*.2,.22),(.02,.15,.32),mat('cuero2',(.36,.2,.1),(.5,.32,.17),4))
if orilla<50:
    for y,r in ((-3.4,1.3),(2.6,1.2)) if kind!='plata' else (): E.canoe(g,shore(y)+.9,y,r,1.05,-.16)
    if kind=='rio':
        for y,r in ((-1,1.5),(.7,1.4),(5.2,.2)): E.canoe(g,shore(y)+(.35 if r>1 else 2.4),y,r,1.05,-.1)
light(); camera(W0,H0,(0,0),esc,dx=X0-W0/2,dy=Y0-H0/2) if kind=='plata' else camera(W0,H0,(0,0),esc,dx=0,dy=20)
render(out,ms,False)
