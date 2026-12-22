# Mapas de batalla de la Campaña: terreno continuo pintado, como en Empires. La cuadrícula NO se dibuja.
# El mismo dibujo de ríos, montes y sierras decide el arte y las reglas: además del PNG se escribe NOMBRE.json,
# con el tipo de terreno de cada casilla (0 llano, 1 monte, 2 sierra, 3 agua, 4 paso, 5 camino, 6 pueblo).
# uso: python3 campo.py mapa SALIDA.png [escala] [muestras]      (solo casillas: agregar 'datos')
import sys, os, math, json; AQUI=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, AQUI)
import iso; from iso import *
import edificios as E, alfa as A
W0,H0,X0,Y0=1280,800,640,400
CASILLA=1.5                    # lado de la casilla de juego, en baldosas: 96x48 píxeles
# rios: puntos y ancho; pasos: vados o puentes; montes y sierras: x, y, radio x, radio y (en píxeles del cuadro)
MAPAS={
 'mborore':dict(sem=31,seco=0,rios=[([(420,-80),(470,120),(620,260),(660,430),(820,560),(860,900)],54)],pasos=[(545,190),(742,498)],
   montes=[(130,150,200,130),(110,640,190,140),(330,430,90,60),(980,190,190,120),(1190,420,130,110),(1010,720,120,70),(700,60,90,60)],sierras=[(380,680,120,60),(1010,450,90,50)],
   caminos=[[(-60,420),(200,420),(400,300),(545,190),(740,170),(900,320),(1340,300)],[(200,420),(480,560),(742,498),(900,320)]],pueblos=[(200,390,'g'),(900,340,'g'),(520,590,'g')]),
 'costa':dict(sem=12,seco=0,rios=[([(900,-120),(980,120),(1010,330),(1120,560),(1150,900)],150),([(-80,250),(250,300),(480,240),(720,330),(1010,330)],26)],pasos=[(330,288),(640,300)],
   montes=[(150,90,190,110),(480,110,120,60),(760,120,90,60),(130,520,150,90),(430,700,190,80),(800,660,120,70)],sierras=[(560,470,100,50)],
   caminos=[[(-60,420),(300,400),(330,288),(500,170),(860,200)],[(300,400),(640,400),(640,300),(860,200)],[(640,400),(900,470)]],pueblos=[(230,400,'g'),(840,205,'e'),(890,480,'e')]),
 'piedras':dict(sem=8,seco=1,rios=[([(-80,560),(180,520),(420,600),(640,560),(820,640),(1360,600)],24),([(420,600),(470,760),(440,900)],20)],pasos=[(300,560),(700,585),(1040,625)],
   montes=[(120,480,120,40),(520,540,70,26),(900,690,130,40),(1200,560,90,30),(300,690,80,40)],sierras=[(330,240,170,70),(820,330,150,60),(1090,180,120,60),(620,120,110,45)],
   caminos=[[(300,900),(300,560),(560,380),(980,250),(1340,60)],[(560,380),(700,585),(760,900)]],pueblos=[(980,235,'t'),(560,365,'r'),(210,650,'r')]),
 'borja':dict(sem=19,seco=0,rios=[([(330,-80),(380,140),(330,330),(420,520),(380,900)],64),([(400,480),(640,540),(860,470),(1360,560)],24)],pasos=[(355,240),(400,640),(700,522),(1050,510)],
   montes=[(130,120,150,90),(120,680,160,90),(620,150,140,70),(980,120,130,60),(620,690,150,70),(1160,690,140,70)],sierras=[(760,330,110,50)],
   caminos=[[(-60,340),(180,330),(355,240),(620,290),(980,330),(1340,320)],[(180,330),(230,560),(400,640),(560,600),(700,522),(980,330)]],pueblos=[(180,315,'t'),(980,315,'m'),(570,610,'r')]),
 'purificacion':dict(sem=44,seco=1,rios=[([(180,-100),(230,140),(150,360),(240,560),(170,900)],110),([(180,420),(460,400),(700,470),(1000,400),(1360,440)],26)],pasos=[(430,402),(780,452),(1120,412)],
   montes=[(330,470,90,30),(620,520,110,34),(1000,460,110,32),(420,100,110,50),(1180,660,120,60)],sierras=[(600,220,140,60),(900,650,150,60),(1100,200,110,50)],
   caminos=[[(330,240),(430,402),(560,620),(780,900)],[(330,240),(760,300),(780,452),(1080,560),(1340,600)],[(760,300),(1120,412),(1340,300)]],pueblos=[(340,225,'m'),(760,290,'r'),(1080,570,'r'),(540,610,'r')])}
if __name__=='__main__':
    nom=sys.argv[1]; out=sys.argv[2]; esc=float(sys.argv[3]) if len(sys.argv)>3 else 2; ms=int(sys.argv[4]) if len(sys.argv)>4 else 40; Mp=MAPAS[nom]
    iso.reset(); sc=iso.sc; g=mats(); R.seed(Mp['sem']); SM=Mp['sem']*3.7
    T=lambda px,py:(((px-X0)/32+(py-Y0)/16)/2, ((py-Y0)/16-(px-X0)/32)/2)
    P=lambda x,y:(X0+(x-y)*32, Y0+(x+y)*16)
    sm=lambda a,b,t:(lambda q:q*q*(3-2*q))(max(0,min(1,(t-a)/(b-a))))
    N=lambda x,y,s,o=0:noise.noise(Vector((x*s+o+SM,y*s-o,o*1.3)))
    def dseg(p,a,b):
        dx,dy=b[0]-a[0],b[1]-a[1]; t=max(0,min(1,((p[0]-a[0])*dx+(p[1]-a[1])*dy)/(dx*dx+dy*dy))); return math.hypot(p[0]-a[0]-t*dx,p[1]-a[1]-t*dy)
    # curvas suaves (Catmull-Rom), ya en baldosas
    def suave(pts,n=7):
        q=[pts[0]]+list(pts)+[pts[-1]]; r=[]
        for i in range(1,len(q)-2):
            for k in range(n):
                t=k/n; r.append(tuple(.5*(2*q[i][c]+(q[i+1][c]-q[i-1][c])*t+(2*q[i-1][c]-5*q[i][c]+4*q[i+1][c]-q[i+2][c])*t*t+(3*q[i][c]-q[i-1][c]-3*q[i+1][c]+q[i+2][c])*t**3) for c in(0,1)))
        return [T(*p) for p in r+[q[-1]]]
    RIO=[(suave(p),w/45/2) for p,w in Mp['rios']]; CAM=[suave(p) for p in Mp['caminos']]; PAS=[T(*p) for p in Mp['pasos']]; PUE=[(T(x,y),k) for x,y,k in Mp['pueblos']]
    # distancias a ríos y caminos: se calculan una vez sobre una grilla fina y después se leen
    import numpy as np
    _q=np.arange(-34,34.01,.1); _gx,_gy=np.meshgrid(_q,_q)
    def campo_dist(L):
        d=np.full(_gx.shape,99.)
        for (ax,ay),(bx,by) in zip(L,L[1:]):
            dx,dy=bx-ax,by-ay; t=np.clip(((_gx-ax)*dx+(_gy-ay)*dy)/(dx*dx+dy*dy+1e-9),0,1); d=np.minimum(d,np.hypot(_gx-ax-t*dx,_gy-ay-t*dy))
        return d
    def lector(M):
        M=M.tolist(); k=len(M)-2
        def f(x,y):
            u=min(max((x+34)*10,0),k); v=min(max((y+34)*10,0),k); i=int(u); j=int(v); u-=i; v-=j
            return (M[j][i]*(1-u)+M[j][i+1]*u)*(1-v)+(M[j+1][i]*(1-u)+M[j+1][i+1]*u)*v
        return f
    _r=lector(np.min([campo_dist(L)-w for L,w in RIO],0)); _c=lector(np.min([campo_dist(L) for L in CAM],0))
    def rio(x,y): return _r(x,y)+.16*N(x,y,.9,3)          # negativo: adentro del agua
    def paso(x,y): return min(math.hypot(x-a,y-b) for a,b in PAS)
    cam=_c
    def mancha(L,x,y,s=.28,k=.35):
        px,py=P(x,y); return max([1.0-math.hypot((px-a)/rx,(py-b)/ry) for a,b,rx,ry in L]+[-9])+k*N(x,y,s,9)
    monte=lambda x,y:mancha(Mp['montes'],x,y); sierra=lambda x,y:mancha(Mp['sierras'],x,y,.3,.22); pueblo=lambda x,y:min(math.hypot(x-a,y-b) for (a,b),_ in PUE)
    # --- reglas: tipo de cada casilla
    cas={}
    for i in range(-30,31):
        for j in range(-30,31):
            x,y=(i+.5)*CASILLA,(j+.5)*CASILLA; px,py=P(x,y)
            if not(36<px<W0-36 and 62<py<H0-20): continue
            r=rio(x,y); t=0
            if monte(x,y)>.1: t=1
            if sierra(x,y)>.12: t=2
            if cam(x,y)<.62: t=5
            if r<.12: t=4 if paso(x,y)<1.25 else 3
            cas[f'{i},{j}']=t
    pj=[]
    for (a,b),k in PUE:
        i,j=math.floor(a/CASILLA),math.floor(b/CASILLA); cas[f'{i},{j}']=6; pj.append([i,j,k])
    # cada paso tiene que ser una casilla de verdad
    for a,b in PAS:
        i,j=math.floor(a/CASILLA),math.floor(b/CASILLA)
        if cas.get(f'{i},{j}')==3: cas[f'{i},{j}']=4
    ks=[tuple(map(int,k.split(','))) for k in cas]; i0,i1,j0,j1=min(k[0] for k in ks),max(k[0] for k in ks),min(k[1] for k in ks),max(k[1] for k in ks)
    json.dump(dict(i0=i0,j0=j0,n=i1-i0+1,f=[''.join(str(cas[f'{i},{j}']) if f'{i},{j}' in cas else '.' for i in range(i0,i1+1)) for j in range(j0,j1+1)],p=pj),open(out.rsplit('.',1)[0]+'.json','w'))
    # avisa si algún pueblo queda aislado
    ini=(pj[0][0],pj[0][1]); vis={ini}; pila=[ini]
    while pila:
        i,j=pila.pop()
        for a,b in((1,0),(-1,0),(0,1),(0,-1)):
            k=(i+a,j+b)
            if k not in vis and cas.get(f'{k[0]},{k[1]}',3)!=3: vis.add(k); pila.append(k)
    print(nom,len(cas),'casillas; pueblos comunicados:',[(p[0],p[1]) in vis for p in pj],flush=True)
    if 'datos' in sys.argv: sys.exit()
    # --- terreno
    def height(x,y):
        s=sm(.0,.75,sierra(x,y)); h=.16*N(x,y,.3)+s*(.75+.55*N(x,y,.55,4)); r=rio(x,y); v=1-sm(.5,1.35,paso(x,y))
        h*=sm(.1,1.2,r)*(1-.6*(1-sm(.3,1.1,cam(x,y)))); h*=sm(1.3,2.4,pueblo(x,y))
        return h-(.62*(1-v)+.17*v)*(1-sm(-.42,.38,r))
    def road(x,y):
        w=.14*N(x,y,1.1,5)+.05*N(x,y,4,2); return max(.95*(1-sm(-.08,.2,cam(x,y)-.3+w)), .85*(1-sm(.9,1.5,pueblo(x,y)+w*2)))
    n0,n1,st=-28,28,.12; K=int((n1-n0)/st)+1; V=[];C=[]
    for j in range(K):
        y=n0+j*st
        for i in range(K):
            x=n0+i*st; px,py=P(x,y)
            if -90<px<W0+90 and -90<py<H0+120: V.append(B(x,y,height(x,y))); C.append((road(x,y),1-sm(.0,.5,rio(x,y)),sm(.0,.5,monte(x,y))*.8,1))
            else: V.append(B(x,y,0)); C.append((0,0,0,1))
    F=[(j*K+i,(j+1)*K+i,(j+1)*K+i+1,j*K+i+1) for j in range(K-1) for i in range(K-1)]
    src=open(os.path.join(AQUI,'terreno.py'),encoding='utf8').read(); G_=globals()
    exec(src[src.index("m=bpy.data.materials.new('suelo')"):src.index('# agua: poco')],G_)
    if Mp['seco']:
        for r in nt.nodes:
            if r.type=='VALTORGB' and abs(r.color_ramp.elements[0].color[0]-.10)<.001: r.color_ramp.elements[0].color=(.17,.22,.045,1); r.color_ramp.elements[1].color=(.36,.36,.10,1)
    shore=lambda y:0
    a=src.index('# agua: poco'); exec(src[a:src.index('wv=[]',a)],G_); w.node_tree.nodes['Principled BSDF'].inputs['Alpha'].default_value=.86
    mesh('rio',[B(-30,-30,-.13),B(30,-30,-.13),B(30,30,-.13),B(-30,30,-.13)],[(3,2,1,0)],w)
    import itertools; _n=itertools.count()      # nombres únicos: con miles de matas, los repetidos vuelven muy lento a Blender
    exec(src[src.index('# ---- vegetación'):src.index('def free(')].replace("objects.new('i',d)","objects.new('i%06d'%next(_n),d)"),G_)
    # --- pueblos: el edificio queda detrás del centro, donde se para la tropa
    for (x,y),k in PUE:
        e=.8
        if k=='g': oga(g,(x-1.15,y-.7),2.1,1.15,.95,'x'); oga(g,(x+.55,y-1.45),1.5,1.0,.8,'x'); fire(g,x+.75,y+.55,.7); pot(g,x-.7,y+.6,.1)
        if k=='e': A.carpa(g,x-.9,y-1.0,1.5,1.1,1.0); A.carpa(g,x+.55,y-1.35,1.2,.95,.85); box((x-1.2,y+.5,0),(.3,.3,.26),g.plank); box((x-.85,y+.7,0),(.3,.3,.26),g.plank)
        if k=='t': E.corredor(g,x-.85,y-1.15,2.0,.95,.95,'x','tile',6,.5); box((x+.75,y-1.35,0),(.7,.7,1.75),g.wall); box((x+.75,y-.99,1.15),(.24,.03,.34),g.dark); box((x+.75,y-.99,0),(.3,.03,.6),g.dark); gable(g,(x+.75,y-1.35),.7,.7,1.75,.35,'x','tile',.07); A.cruz(g,x+.75,y-1.35,2.1,.35)
        if k=='r': A.rancho(g,x-.75,y-1.0,1.5,.95,.68); A.rancho(g,x+.75,y-1.35,1.2,.85,.62); [pole((x-1.3+i*.22,y+.75,0),(x-1.3+i*.22,y+.75,.24),.022,g.wood) for i in range(6)]; pole((x-1.35,y+.75,.18),(x-.15,y+.75,.18),.016,g.wood)
        if k=='m': E.corredor(g,x-.9,y-1.15,2.2,1.0,1.0,'x','tile',7,.55); box((x+.95,y-1.35,0),(.95,.8,1.25),g.wall); gable(g,(x+.95,y-1.35),.95,.8,1.25,.45,'x','tile',.1); box((x+.95,y-.94,0),(.3,.03,.62),g.dark); A.cruz(g,x+.95,y-1.35,1.7,.35); A.cruz(g,x-.1,y+.7,0,.8,g.stone)
    # piedras: ocho moldes que se repiten (crear cada una por separado es lentísimo con tantas matas en la escena)
    rocas=[]
    for k in range(8):
        o=ball((0,0,0),(1,R.uniform(.7,1.1),R.uniform(.6,.95)),g.stone,2,.75,k); bpy.ops.object.transform_apply(location=False,rotation=False,scale=True); rocas.append(o.data); bpy.data.objects.remove(o)
    libre=lambda x,y,rr:rio(x,y)>.12+rr*.5 and cam(x,y)>.42+rr*.6 and pueblo(x,y)>1.75+rr and paso(x,y)>.8+rr*.5
    pts=[]
    for _ in range(26000):
        x,y=T(R.uniform(-60,W0+60),R.uniform(-50,H0+110)); q=sm(.02,.3,monte(x,y)); dens=q+(.002 if Mp['seco'] else .007)
        if R.random()>dens or not libre(x,y,.45) or (sierra(x,y)>.1 and R.random()>.1): continue
        if any((x-a)**2+(y-b)**2<(.36 if q>.4 else 2) for a,b in pts): continue
        pts.append((x,y)); put(R.choice(palms) if R.random()<(.05 if Mp['seco'] else .16) else R.choice(trees),x,y,R.uniform(.72,1.12))
    print('arboles',len(pts),flush=True)
    for _ in range(900):
        x,y=T(R.uniform(-40,W0+40),R.uniform(-40,H0+60))
        if libre(x,y,.05) and N(x,y,.5,3)>-.1: put(R.choice(bush),x,y,R.uniform(.35,.95))
    if Mp['seco']: tufts+=[tuft(34,.2,mat('pajabrava',(.34,.30,.08),(.52,.44,.16),1,var=.3,trans=.3)) for _ in range(4)]
    for _ in range(26000):
        x,y=T(R.uniform(-20,W0+20),R.uniform(-20,H0+40))
        if rio(x,y)>.2 and road(x,y)<.3 and N(x,y,.8,1)>-.25: put(R.choice(tufts),x,y,R.uniform(.55,1.15))
    k=0                          # juncos en la orilla y piedras en las sierras y en los vados
    for _ in range(9000):
        x,y=T(R.uniform(-20,W0+20),R.uniform(-20,H0+40)); r=rio(x,y)
        if -.12<r<.16 and paso(x,y)>1.1 and N(x,y,.6,7)>-.05: put(R.choice(reeds),x,y,R.uniform(.5,.95),-.12)
    n=0
    while n<70*len(Mp['sierras']):
        a,b,rx,ry=R.choice(Mp['sierras']); t=R.random()*6.28; q=R.random()**.6; x,y=T(a+rx*.95*q*math.cos(t),b+ry*.95*q*math.sin(t)); n+=1
        if sierra(x,y)>.05 and libre(x,y,0): s=R.uniform(.05,.13) if R.random()<.7 else R.uniform(.16,.34); put(R.choice(rocas),x,y,s,height(x,y)+s*.2)
    for a,b in PAS:
        for _ in range(16):
            x,y=a+R.gauss(0,.55),b+R.gauss(0,.55)
            if rio(x,y)<.15: s=R.uniform(.05,.11); put(R.choice(rocas),x,y,s,-.13)
    print('listo para pintar',flush=True); light(); camera(W0,H0,(0,0),esc); render(out,ms,False)
