# Barcos para navegar hasta la costa en el modo Desembarco.
# uso: python3 navegar.py SALIDA [carabela_mar] [carabela_ancla] [bote] [canoa_mar]     (después pasa solo por tinta.py)
#  carabela_mar : 16 rumbos, hoja de 4x4 celdas de 300x280, centro del casco en (150,210)
#  carabela_ancla: una vista con las velas recogidas
#  bote, canoa_mar: hojas de 16 rumbos x 5 filas, celdas de 144x112 con el casco en (72,70).
#                  filas 0 a 3: remada con el jefe a bordo; fila 4: sin el jefe
import sys, os, math, cv2, numpy as np; D=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,D)
import iso; from iso import *
import edificios as E
from PIL import Image
from tinta import dibuja
his=open(os.path.join(D,'historia.py'),encoding='utf8').read(); TAU=2*math.pi
def barco(g,rot,velas):
    g2=dict(globals(),g=g,sc=iso.sc,V3=lambda x,y,z:(x,-y,z)); a=his.index("sail=mat("); c=his[a:his.index("def put(d,x,y,s)")].replace("ball(V3(x+.12,0,z1-.1),(.11,wd*.9,.1),sail); parts.append(bpy.context.object)","parts.append(pole(V3(x+.12,-wd*.9,z1-.06),V3(x+.12,wd*.9,z1-.06),.12,sail,n=10))")
    exec(c,g2); g2['nave'](0,0,.62,rot,velas)
    for o in iso.sc.objects: o.location.z+=.18
def casco(g,x,y,a,L,W,H,m,borda):
    """bote abierto: puntas finas, borda y tablones para sentarse"""
    f=(math.cos(a),math.sin(a)); P=lambda u,v,z:(x+f[0]*u-f[1]*v,y+f[1]*u+f[0]*v,z); n=18; V=[];F=[]
    w=lambda t:W/2*(1-max(0,t)**2.6)*(1-.32*max(0,-t)**4)+.004; up=lambda t:H+.11*abs(t)**3
    for i in range(n+1):
        t=i/n*2-1
        for k,(b,z) in enumerate(((-1,1),(-.72,.25),(-.3,0),(.3,0),(.72,.25),(1,1),(.86,1),(.6,.36),(.25,.2),(-.25,.2),(-.6,.36),(-.86,1))): V.append(B(*P(t*L/2,b*w(t),z*up(t)-.03)))
    K=12; F=[(i*K+k,i*K+(k+1)%K,(i+1)*K+(k+1)%K,(i+1)*K+k) for i in range(n) for k in range(K)]+[tuple(range(K))]
    mesh('bote',V,F,m)
    for s in(1,-1):
        for i in range(n): t0,t1=i/n*2-1,(i+1)/n*2-1; pole(P(t0*L/2,s*w(t0),up(t0)-.03),P(t1*L/2,s*w(t1),up(t1)-.03),.022,borda,n=6)
    return P,w
def cuerpo(g,P,u,s,ropa,piel,z=.02,sent=True,ad=0,gorro=None,mira=1):
    """persona sentada (o parada) mirando a proa (1) o a popa (-1)"""
    q=lambda a,b,r0,m,r1=None,n=8:pole(P(u+a[0]*s*mira+0,a[1]*s,z+a[2]*s),P(u+b[0]*s*mira,b[1]*s,z+b[2]*s),r0*s,m,None if r1 is None else r1*s,n)
    b=lambda p,r,m:ball(P(u+p[0]*s*mira,p[1]*s,z+p[2]*s),tuple(v*s for v in r) if isinstance(r,tuple) else r*s,m,3)
    h=.12 if sent else .19
    for sd in(1,-1):
        if sent: q((0,.04*sd,h),(.13,.045*sd,h+.01),.03,ropa,.026); q((.13,.045*sd,h+.01),(.15,.045*sd,.03),.024,piel,.02)
        else: q((0,.036*sd,.19),(.01,.036*sd,.02),.032,g.dark,.024)
    q((0,0,h-.03),(ad*.4,0,h+.06),.075,ropa,.062,14); q((ad*.4,0,h+.05),(ad,0,h+.17),.062,ropa,.076,14); b((ad+.01,0,h+.245),.062,piel)
    if gorro=='pelo': b((ad-.006,0,h+.262),.066,g.hair); q((ad,0,h+.262),(ad,0,h+.28),.068,g.red,.068,16)
    elif gorro=='paja': q((ad,0,h+.278),(ad,0,h+.286),.115,g.straw,.115,18); q((ad,0,h+.28),(ad,0,h+.34),.06,g.straw,.045,14)
    elif gorro=='tela': b((ad-.004,0,h+.266),(.068,.068,.055),g.red)
    return q,b,h
def bote(g,x,y,a,st,jefe):
    met=mat('acero',(.42,.44,.46),rough=.35,spec=.7); pal=mat('palido',(.56,.33,.20)); blanca=mat('camisa',(.80,.74,.60))
    P,w=casco(g,x,y,a,2.35,.78,.2,g.plank,g.wood); fase=st/4*TAU; ad=-.05*math.cos(fase); s=1.32
    for u in(-.5,.12): box_=pole(P(u,-.33,.12),P(u,.33,.12),.035,g.wood)
    for k,u in enumerate((-.5,.12)):
        for sd in(1,-1):
            PP=lambda a_,b_,z_,sd=sd:P(a_,b_+.17*sd,z_)
            q,b,h=cuerpo(g,PP,u,s,[blanca,g.blue][(k+(sd>0))%2],pal,.05,True,ad,['paja','tela'][(k+(sd<0))%2],-1)
            # el remo gira en la borda: adelante y arriba, atrás y en el agua
            r=math.cos(fase); lev=max(0,math.sin(fase)); m0=(u-.2-.09*r,.12*sd,.30+.03*r); tol=(u-.16,.40*sd,.22); fu=(u-.16+.34*r,.98*sd,.0+.26*lev)
            pole(P(*m0),P(*tol),.016,g.wood); pole(P(*tol),P(*fu),.016,g.wood); e=(fu[0]+.09*r,fu[1]+.16*sd,fu[2]-.03+.03*lev); pole(P(*fu),P(*e),.045,g.plank,.05,6)
            for z2 in(1,-1): pole(P(u-ad*s*.9,.17*sd+.08*z2,.05+(h+.15)*s),P(*m0),.024,pal,.02)
    box(P(-.86,0,.02),(.24,.24,.18),g.wood,-a)
    if jefe:
        q,b,h=cuerpo(g,P,.72,s,g.red,pal,.06,False,.01,None,1); q((-.03,0,.12),(-.01,0,.36),.10,g.red,.08,14); q((.01,0,.24),(.01,0,.36),.066,met,.078,14); b((.006,0,.466),(.074,.07,.05),met); q((.01,0,.455),(.01,0,.462),.10,met,.10,18); q((-.05,0,.50),(-.13,0,.60),.026,g.red,.012); q((.0,.08,.33),(.18,.11,.40),.024,pal,.02)
def canoa(g,x,y,a,st,jefe):
    P,w=casco(g,x,y,a,2.7,.46,.17,g.wood,g.trunk); fase=st/4*TAU; r=math.cos(fase); lev=max(0,math.sin(fase)); s=1.32
    for k,(u,ro) in enumerate(((-.85,g.gold),(-.25,g.red),(.35,g.white))):
        sd=1 if k%2 else -1; q,b,h=cuerpo(g,P,u,s,ro,g.skin,.05,True,.05*r,'pelo',1)
        top=(u+.12+.10*r,.05*sd,.05+.40*s); ag=(u+.20+.24*r,.42*sd,-.02+.24*lev); pole(P(*top),P(*ag),.014,g.wood); e=(ag[0]+.02*r,ag[1]+.03*sd,ag[2]-.13); pole(P(*ag),P(*e),.05,g.plank,.03,6)
        md=tuple((p+q_)/2 for p,q_ in zip(top,ag)); pole(P(u+.05*r*s,.07*sd*s,.05+(h+.15)*s),P(*md),.024,g.skin,.02); pole(P(u+.05*r*s,-.07*sd*s,.05+(h+.15)*s),P(*top),.024,g.skin,.02)
    if jefe:
        q,b,h=cuerpo(g,P,.92,s,g.gold,g.skin,.05,False,.01,'pelo',1); [q((-.02,.035*t,.468),(-.06,.08*t,.62),.017,[g.red,g.white,g.blue][t+1],.006) for t in(-1,0,1)]; q((.05,.125,0),(.05,.125,.76),.013,g.wood); q((.05,.125,.76),(.05,.125,.86),.024,g.stone,.002)
def guarda(im,sal,k,q=70):
    im[...,3][im[...,3]<10]=0; Image.fromarray(cv2.cvtColor(dibuja(im,k),cv2.COLOR_BGRA2RGBA)).save(sal,quality=q,alpha_quality=70,method=6); print('LISTO',sal,os.path.getsize(sal)//1024,'KB',flush=True)
if __name__=='__main__':
    out=sys.argv[1]; T='/tmp/navegar.png'
    for n in sys.argv[2:] or('carabela_mar','carabela_ancla','bote','canoa_mar'):
        if n.startswith('carabela'):
            K=2; L=[]
            for d in range(16 if n=='carabela_mar' else 1):
                iso.reset(); R.seed(3); g=mats(); barco(g,-(d*TAU/16) if n=='carabela_mar' else math.pi*.93,n=='carabela_mar'); catcher(); light(); camera(300,280,dy=70,scale=K); render(T,32); L.append(cv2.imread(T,cv2.IMREAD_UNCHANGED))
            guarda(np.vstack([np.hstack(L[i:i+4]) for i in range(0,16,4)]) if len(L)>1 else L[0],f'{out}/{n}.webp',K)
        else:
            K=2; iso.reset(); R.seed(3); g=mats(); CW,CH=144,112
            for d in range(16):
                for f in range(5):
                    sx=(d-7.5)*CW; sy=(f-2)*CH+14; (bote if n=='bote' else canoa)(g,(sx/32+sy/16)/2,(sy/16-sx/32)/2,d*TAU/16,f if f<4 else 1,f<4)
            catcher(); light(); camera(CW*16,CH*5,scale=K);
            render(T,32); guarda(cv2.imread(T,cv2.IMREAD_UNCHANGED),f'{out}/{n}.webp',K)
