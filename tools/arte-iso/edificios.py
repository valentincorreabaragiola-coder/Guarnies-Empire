# Edificios isométricos: cada uno ocupa 3x3 baldosas centradas en (0,0).
# uso: python3 edificios.py SALIDA [nombre ...]
import sys, os, math; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import iso; from iso import *

def casa_comunal(g):
    oga(g, (-.35,-.55), 2.5, 1.35, 1.05, 'x'); oga(g, (.75,.75), 1.3, 1.05, .8, 'x', 1)
    for x, y in ((-1.1,.55),(-.9,.72),(-1.25,.8)): pot(g, x, y, .1)
    person(g, -.35,.85, g.white, 2, prop='cesto'); person(g, -.6,.55, g.red, 5); fire(g, -.2,1.2,.7)

def torre(g):
    h = 2.05
    for x in (-.42,.42):
        for y in (-.42,.42): pole((x*1.25,y*1.25,0),(x,y,h+.75),.05,g.wood)
    for z0, z1 in ((.15,1.05),(1.05,1.95)):
        for a, b in (((-.5,.5),(.5,.5)),((.5,-.5),(.5,.5))):
            pole((*a,z0),(b[0]*.92,b[1]*.92,z1),.026,g.wood); pole((*b,z0),(a[0]*.92,a[1]*.92,z1),.026,g.wood)
    for k in range(9): box((0,-.52+k*.13,h),(1.2,.115,.05),g.plank)
    for a, b in (((-.6,.58),(.6,.58)),((.58,-.6),(.58,.6))):
        pole((*a,h+.32),(*b,h+.32),.028,g.wood)
        for k in range(8):
            t=k/7; x=a[0]+(b[0]-a[0])*t; y=a[1]+(b[1]-a[1])*t; pole((x,y,h),(x,y,h+.32),.018,g.wood)
    cone_roof(g,(0,0),.85,h+.72,.62)
    person(g,.15,.2,g.red,.8,prop='lanza',z=h+.05)
    for sd in (-.12,.12): pole((sd-.1,.95,0),(sd-.1,.6,h),.022,g.wood)
    for k in range(11): z=.15+k*.18; y=.95-.35*z/h; pole((-.24,y,z),(.04,y,z),.014,g.wood)

def barracas(g):
    oga(g,(-.35,-.6),2.6,1.3,1.0,'x')
    for k in range(6): pole((1.15,-.9+k*.13,0),(1.05,-.9+k*.13,.85),.014,g.wood); pole((1.05,-.9+k*.13,.85),(1.04,-.9+k*.13,.97),.03,g.stone,.002)
    pole((1.1,-1.0,.5),(1.1,-.1,.5),.025,g.wood); flag(g,-1.35,.35,1.35,g.red)
    for x,y,a,c,p in ((-.6,.75,0,g.red,'lanza'),(-.05,.75,3.14,g.gold,'lanza'),(.55,.6,0,g.red,'lanza'),(1.05,.6,3.14,g.white,'lanza')): person(g,x,y,c,a,prop=p)
    for x in (-1.0,-.2,.6,1.3): pole((x,1.3,0),(x,1.3,.32),.03,g.wood)
    pole((-1.05,1.3,.24),(1.35,1.3,.24),.022,g.wood)

def arqueros(g):
    cone_roof(g,(-1.0,-1.0),.62,.55,.5)
    for k in range(6): t=k/6*6.283; pole((-1+.45*math.cos(t),-1+.45*math.sin(t),0),(-1+.45*math.cos(t),-1+.45*math.sin(t),.62),.026,g.wood)
    for y in (-.75,0,.75):     # blancos de paja que miran al patio
        x=-.15 if y<-.5 else -.95
        for s in (-.12,.12): pole((x-.12,y+s,0),(x,y+s,.62),.022,g.wood)
        for r,c,o in ((.27,g.straw,0),(.19,g.white,.03),(.12,g.red,.05),(.05,g.gold,.07)): pole((x+o,y,.45),(x+o+.05,y,.46),r,c,n=20)
        person(g,1.05,y,[g.gold,g.white,g.red][int(y*1.4+1)],3.14159,prop='arco')
    for k in range(3): pole((1.3,-1.25+k*.08,0),(1.25,-1.25+k*.08,.45),.01,g.wood)

def curacion(g):
    for k in range(26):
        t=k/26*6.283
        if .95<t<1.55: continue
        pole((-.25+.78*math.cos(t),-.3+.78*math.sin(t),0),(-.25+.78*math.cos(t),-.3+.78*math.sin(t),.62),.075,g.mud)
    box((-.2,.0,0),(.7,.7,.5),g.dark); cone_roof(g,(-.25,-.3),1.12,.52,1.0)
    for i in range(5):          # huerta de hierbas
        for j in range(3): ball((.35+i*.2,.85+j*.2,.05),(.075,.075,.07),g.leaf[(i+j)%2],2,.8,i*j)
    box((.75,1.05,0),(1.12,.72,.03),g.dirt)
    for y in (-.6,.1): pole((1.15,y,0),(1.15,y,.6),.025,g.wood)
    pole((1.15,-.7,.55),(1.15,.2,.55),.018,g.wood)
    for k in range(5): ball((1.15,-.5+k*.13,.45),(.04,.04,.09),g.leaf[k%3],1,.6,k)
    person(g,.05,.85,g.white,1); pot(g,-1.0,.75,.12); pot(g,-.8,.95,.09)

def puerto(g):          # el muelle entra al agua por +x
    for k in range(26): box((-1.4+k*.115,0,.2),(.1,.8,.045),g.plank)
    for k in range(6):
        for y in (-.38,.38): pole((-1.3+k*.55,y,-.3),(-1.3+k*.55,y,.36),.04,g.wood)
    for x,y in ((.1,-.85),(.9,.8),(1.1,-.75)): canoe(g,x,y)
    for y in (-1.15,-.65): pole((-1.35,y,0),(-1.35,y,.55),.025,g.wood)
    pole((-1.35,-1.25,.5),(-1.35,-.55,.5),.02,g.wood)
    for k in range(5): ball((-1.35,-1.1+k*.11,.42),(.015,.03,.07),g.stone,1)
    person(g,.3,.1,g.gold,0,z=.24); person(g,-.8,-.15,g.white,3,prop='cesto',z=.24); pot(g,-.4,.25,.09)

def canoe(g,x,y,rot=0,L=1.05,z=.0):
    V,F=[],[]; n=14
    for i in range(n+1):
        t=i/n*2-1; w=.15*(1-abs(t)**2.4)+.004; up=.09*abs(t)**3
        for a,b in ((-w,.13+up),(-w*.6,.01+up),(w*.6,.01+up),(w,.13+up),(w*.72,.12+up),(w*.4,.05+up),(-w*.4,.05+up),(-w*.72,.12+up)):
            c,s=math.cos(rot),math.sin(rot); V.append(B(x+t*L/2*c-a*s,y+t*L/2*s+a*c,z+b))
    for i in range(n):
        for k in range(8): F.append((i*8+k,i*8+(k+1)%8,i*8+8+(k+1)%8,i*8+8+k))
    mesh('canoa',V,F,g.wood)

def corredor(g,cx,cy,L,W,H,axis,roof,n=6,rh=.75):
    """casa encalada con galería de horcones hacia cámara"""
    box((cx,cy,0),(L+.25,W+.75,.07) if axis=='x' else (W+.75,L+.25,.07),g.stone)
    box((cx,cy-.12,0) if axis=='x' else (cx-.12,cy,0),(L,W,H) if axis=='x' else (W,L,H),g.wall)
    P=(lambda a,k,z:(cx+a,cy-.12+W/2+k,z)) if axis=='x' else (lambda a,k,z:(cx-.12+W/2+k,cy+a,z))
    D=(lambda w:(w,.05)) if axis=='x' else (lambda w:(.05,w))
    x,y,_=P(0,.0,0); box((x,y,.07),(*D(.36),.55),g.dark)
    for a in (-L*.36,-L*.2,L*.2,L*.36):
        x,y,_=P(a,0,0); box((x,y,.34),(*D(.17),.22),g.dark); box((x,y,.31),(*D(.23),.03),g.wood)
    for k in range(n): a=-L/2+.03+(L-.06)*k/(n-1); pole(P(a,.33,.05),P(a,.33,H),.036,g.wood)
    pole(P(-L/2-.08,.33,H-.02),P(L/2+.08,.33,H-.02),.036,g.wood)
    x,y,_=P(0,.012,0); box((x,y,H-.2),(*D(L),.07),g.red)
    # tímpanos
    for e in (1,-1):
        t=e*L/2; f=lambda s,z:B(cx+t,cy+s,z) if axis=='x' else B(cx+s,cy+t,z)
        mesh('timpano',[f(-W/2-.1,H),f(W/2+.1,H),f(0,H+rh*.86)],[(0,1,2)],g.wall)
    gable(g,(cx,cy),L,W+.42,H-.0,rh,axis,roof,ov=.14)

def cabildo(g):
    corredor(g,0,-.4,2.6,1.05,1.05,'x','straw',7,.72); flag(g,-1.3,.65,1.75,g.red)
    box((.8,-.4,1.4),(.44,.44,.85),g.wall); box((.8,-.17,1.85),(.2,.03,.26),g.dark); box((1.03,-.4,1.85),(.03,.2,.26),g.dark); ball((.8,-.16,1.97),.06,g.gold)
    cone_roof(g,(.8,-.4),.42,2.2,.36)
    for x,y,a,c in ((-.6,.8,0,g.red),(-.25,.85,3.1,g.white),(.45,1.0,4.5,g.gold),(.95,.75,3,g.blue)): person(g,x,y,c,a)

def universidad(g):
    corredor(g,0,-.35,2.6,1.05,1.05,'x','tile',7,.62); flag(g,1.38,.7,1.4,g.blue)
    box((-.95,-.35,1.2),(.12,.55,.75),g.wall); box((-.88,-.35,1.5),(.03,.26,.28),g.dark); ball((-.87,-.35,1.62),.06,g.gold); box((-.95,-.35,1.95),(.2,.65,.06),g.tile)
    box((-.75,1.05,0),(.5,.3,.26),g.plank)
    for k in range(3): box((-.9+k*.14,1.05,.26),(.1,.16,.04+.02*k),[g.red,g.white,g.blue][k])
    for x,y,c in ((.2,.95,g.white),(.45,1.15,g.gold),(.7,.95,g.red)): person(g,x,y,c,3.3,.95)
    person(g,-.2,1.05,g.blue,0)

def templo(g):          # la puerta mira a la plaza (+x)
    oga(g,(-.35,-.05),2.6,1.55,1.65,'y',1.15)
    for y in (-1.05,-.65,.55,.95):
        pole((.75,y,0),(.75,y,.85),.03,g.wood)
        for k,c in enumerate((g.red,g.gold,g.blue)): pole((.75,y,.82),(.75+.04*(k-1),y+.13*(k-1),1.12),.022,c,.004)
    fire(g,1.05,-.05,1.0)
    for a,c in ((.6,g.white),(1.7,g.red),(4.3,g.gold),(5.4,g.white)): person(g,1.05+.42*math.cos(a),-.05+.6*math.sin(a),c,a+3.14)

def aldea_vecina(g):
    oga(g,(-.7,-.45),1.6,.9,.72,'x',1); oga(g,(.7,-.5),.95,1.35,.72,'y',1); oga(g,(-.35,.85),1.4,.85,.66,'x',1)
    fire(g,.6,.75,.7); person(g,.95,.9,g.white,3.5); person(g,.4,1.1,g.red,5)

def muro(g, front):
    A=6.3; gates={'x':[2],'y':[-2]}       # portones donde salen las calles
    def seg(axis,c,gs):
        t=-A; k=0
        while t<=A+.01:
            if not any(abs(t-q)<.62 for q in gs):
                h=.62+.07*math.sin(k*2.3)+R.uniform(-.03,.03); j=R.uniform(-.02,.02); x,y=(c+j,t) if axis=='x' else (t,c+j)
                pole((x,y,0),(x,y,h),.066,g.wood,n=7); pole((x,y,h),(x,y,h+.12),.066,g.plank,.004,7)
            t+=.142; k+=1
        for z in (.2,.45):
            cuts=[-A]+[v for q in sorted(gs) for v in (q-.62,q+.62)]+[A]
            for a,b in zip(cuts[::2],cuts[1::2]):
                o=.08; p=(lambda q:(c+o,q,z)) if axis=='x' else (lambda q:(q,c+o,z)); pole(p(a),p(b),.026,g.wood)
        for q in gs:
            for e in (-.62,.62):
                x,y=(c,q+e) if axis=='x' else (q+e,c); pole((x,y,0),(x,y,1.15),.085,g.wood); ball((x,y,1.18),.1,g.straw)
            a,b=((c,q-.75,1.0),(c,q+.75,1.0)) if axis=='x' else ((q-.75,c,1.0),(q+.75,c,1.0)); pole(a,b,.05,g.wood)
            f=(c+.02,q,.78) if axis=='x' else (q,c+.02,.78); box(f,(.02,.36,.22) if axis=='x' else (.36,.02,.22),g.red)
    if front: seg('x',A,[2]); seg('y',A,[-2])
    else: seg('x',-A,[2]); seg('y',-A,[-2])

def gente(g):           # 4 ropas x 4 direcciones x 4 pasos, separadas en la grilla de pantalla (48x56)
    for c,cl in enumerate((g.white,g.red,g.gold,g.blue)):
        for d in range(4):
            for s in range(4):
                sx=(d*4+s-7.5)*48; sy=(c-1.5)*56+14; x=(sx/32+sy/16)/2; y=(sy/16-sx/32)/2
                R.seed(c); person(g,x,y,cl,d*math.pi/2,1,s,'cesto' if c==3 else None)

ALL=dict(casa_comunal=casa_comunal,torre=torre,barracas=barracas,arqueros=arqueros,curacion=curacion,puerto=puerto,universidad=universidad,templo=templo,cabildo=cabildo,aldea_vecina=aldea_vecina,muro_fondo=lambda g:muro(g,0),muro_frente=lambda g:muro(g,1),gente=gente)
if __name__=='__main__':
    out=sys.argv[1]; names=sys.argv[2:] or list(ALL)
    for n in names:
        iso.reset(); R.seed(3); g=mats(); ALL[n](g); catcher(); light()
        if n.startswith('muro'): camera(864,480,dy=-10)
        elif n=='gente': camera(768,224,scale=3)
        else: camera(256,224,dy=32,scale=3)    # el centro de la planta queda 32 px por debajo del medio
        render(f'{out}/{n}.png',72); print('LISTO',n,flush=True)
