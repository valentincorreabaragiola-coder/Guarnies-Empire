# Dibuja los dos mapas realistas del Desembarco en la boca del río San Juan (costa de Colonia):
#   assets/vida/san_juan.webp   mapa de la zona: costas e islas reales (GSHHG) y color del terreno de NASA Blue Marble
#   assets/vida/plata_real.webp suelo del modo "mapa realista": la misma costa del juego, pintada como una foto aérea
# pide: pip install basemap-data basemap-data-hires cairocffi opencv-python numpy
# uso:  python3 tools/mapas/san_juan.py
import os,numpy as np,cv2,cairocffi as C
import mpl_toolkits.basemap_data as bd
D=list(bd.__path__)[0];OUT=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..','v020','assets','vida')
rg=np.random.default_rng(1516)
def ruido(h,w,s,ky=1.0):
    n=rg.standard_normal((max(3,int(h/(s*ky))+3),max(3,int(w/s)+3))).astype('f4')
    n=cv2.resize(n,(w,h),interpolation=cv2.INTER_CUBIC);return n/n.std()
def capas(h,w,L,ky=1.0):
    r=sum(a*ruido(h,w,s,ky) for s,a in L);return r/r.std()
def mez(a,b,k): return a+(np.asarray(b,'f4')-a)*k[...,None]
def suave(x,a,b): t=np.clip((x-a)/(b-a),0,1);return t*t*(3-2*t)
# ---------- mapa de la zona ----------
W0,W1,S0,S1=-58.95,-57.15,-34.90,-33.80;w=1240;h=int(w*(S1-S0)*110.9/((W1-W0)*91.8));px=lambda lo,la:((lo-W0)/(W1-W0)*w,(S1-la)/(S1-S0)*h)
b=open(D+'/gshhs_f.dat','rb').read();pol=[]
for l in open(D+'/gshhsmeta_f.dat'):
    q=l.split();s,n=float(q[3]),float(q[4])
    if n<S0 or s>S1: continue
    a=np.frombuffer(b[int(q[5]):int(q[5])+int(q[6])],'<f4').reshape(-1,2);x=np.where(a[:,0]>180,a[:,0]-360,a[:,0])
    if x.max()<W0 or x.min()>W1: continue
    pol.append((int(q[0]),float(q[1]),np.c_[x,a[:,1]]))
sf=C.ImageSurface(C.FORMAT_A8,w,h);c=C.Context(sf)
for t,ar,a in sorted(pol,key=lambda p:(p[0],-p[1])):
    c.set_operator(C.OPERATOR_OVER if t%2 else C.OPERATOR_CLEAR)
    for i,(lo,la) in enumerate(a): c.line_to(*px(lo,la)) if i else c.move_to(*px(lo,la))
    c.close_path();c.fill()
t=np.frombuffer(sf.get_data(),'u1').reshape(h,sf.get_stride())[:,:w].astype('f4')/255
# los puertos y canales de hoy (Buenos Aires y La Plata) se borran: en 1516 no estaban
for lo,la,R in((-58.36,-34.60,46),(-57.89,-34.845,40)):
    X,Y=map(int,px(lo,la));y0,y1,x0,x1=max(0,Y-R),min(h,Y+R),max(0,X-R),min(w,X+R);z=t[y0:y1,x0:x1];K=np.ones((15,15),'u1');t[y0:y1,x0:x1]=cv2.GaussianBlur(cv2.morphologyEx(cv2.morphologyEx(z,cv2.MORPH_CLOSE,K,borderType=cv2.BORDER_REPLICATE),cv2.MORPH_OPEN,K,borderType=cv2.BORDER_REPLICATE),(0,0),.7)
bm=cv2.cvtColor(cv2.imread(D+'/bmng.jpg'),cv2.COLOR_BGR2RGB);H,Wb=bm.shape[:2]
fx=lambda lo:(lo+180)/360*Wb;fy=lambda la:(90-la)/180*H
mx,my=np.meshgrid(np.linspace(fx(W0),fx(W1),w)-.5,np.linspace(fy(S1),fy(S0),h)-.5)
nasa=cv2.remap(bm,mx.astype('f4'),my.astype('f4'),cv2.INTER_CUBIC).astype('f4')
# los píxeles de agua de Blue Marble (azul marino) no sirven para la tierra: se rellenan con la tierra vecina
az=(nasa[...,2]<=nasa[...,1]*.95).astype('f4')*cv2.erode(t,np.ones((9,9)))
bl=lambda z:cv2.GaussianBlur(z,(0,0),26);tie=bl(nasa*az[...,None])/(bl(az)[...,None]+1e-3)
tie=np.where((bl(az)>.03)[...,None],tie,np.array([84,96,52],'f4'))
v=capas(h,w,[(60,.8),(22,.7),(8,.6),(3,.4)]);tie=(tie-tie.mean((0,1)))*.8+np.array([112,118,66]);tie=tie*(1+.10*v[...,None])
g2=capas(h,w,[(34,.8),(12,.8),(5,.5)]);tie=mez(tie,[74,92,44],suave(g2,.5,1.8)*.75);tie=mez(tie,[158,148,98],suave(-g2,.9,2.2)*.5)
em=cv2.GaussianBlur(v,(0,0),1.2);tie*=(1+.16*np.clip(np.roll(em,-2,1)-np.roll(em,2,1)+np.roll(em,-2,0)-np.roll(em,2,0),-1.5,1.5))[...,None]
dt=cv2.distanceTransform((t<.5).astype('u1'),cv2.DIST_L2,5);dl=cv2.distanceTransform((t>.5).astype('u1'),cv2.DIST_L2,5)
tie=mez(tie,[58,76,40],.42*np.exp(-dl/14)*suave(v,-.6,.8))
f=capas(h,w,[(150,1),(50,.6),(18,.35)],.5);ag=np.zeros((h,w,3),'f4')+[134,112,80];ag=mez(ag,[104,98,84],suave(dt,10,190)*.75);ag+=f[...,None]*4.5;ag=mez(ag,[166,144,106],.7*np.exp(-dt/7))
im=tie*t[...,None]+ag*(1-t[...,None])
sf=C.ImageSurface(C.FORMAT_ARGB32,w,h);c=C.Context(sf);c.set_line_cap(C.LINE_CAP_ROUND);c.set_line_join(C.LINE_JOIN_ROUND)
# curso aproximado del río San Juan (los datos de costa no lo traen)
RIO=[(-57.990,-34.292),(-57.965,-34.272),(-57.945,-34.240),(-57.912,-34.222),(-57.890,-34.190),(-57.848,-34.172),(-57.815,-34.135),(-57.765,-34.118),(-57.725,-34.085),(-57.66,-34.065)]
P=[px(*p) for p in RIO]
for i in range(len(P)-1):
    a,b2=P[i],P[i+1];z=P[i-1] if i else a;y=P[i+2] if i+2<len(P) else b2
    c.set_source_rgba(.50,.42,.30,1);c.set_line_width(6.2-.55*i);c.move_to(*a);c.curve_to(a[0]+(b2[0]-z[0])/6,a[1]+(b2[1]-z[1])/6,b2[0]-(y[0]-a[0])/6,b2[1]-(y[1]-a[1])/6,*b2);c.stroke()
r=np.frombuffer(sf.get_data(),'u1').reshape(h,sf.get_stride()//4,4)[:,:w].astype('f4');al=r[...,3:]/255;im=im*(1-al)+r[...,2::-1]*1.0
yy,xx=np.mgrid[0:h,0:w];vi=1-.16*np.clip(np.hypot((xx-w/2)/(w*.62),(yy-h/2)/(h*.62))-.55,0,1)
cv2.imwrite(OUT+'/san_juan.webp',cv2.cvtColor(np.clip(im*vi[...,None],0,255).astype('u1'),cv2.COLOR_RGB2BGR),[cv2.IMWRITE_WEBP_QUALITY,80])
# ---------- suelo realista del Desembarco (mismas medidas que plata.jpg) ----------
E=2;w,h=1400*E,900*E;xx,yy=np.meshgrid(np.arange(w,dtype='f4')/E,np.arange(h,dtype='f4')/E)
a=(xx-640)/32;b=(yy-430)/16;q0,q1=(a+b)/2,(b-a)/2
d=q0-(9.6+.5*np.sin(q1*.42+.6)+.3*np.sin(q1*.95))          # la misma orilla que usa el juego
k=.55
g=capas(h,w,[(420,1),(170,.9),(70,.6)],k);m=capas(h,w,[(60,.8),(24,.9),(11,.6)],k);fi=capas(h,w,[(7,.7),(3.2,1),(1.6,.8)],.8)
s=np.zeros((h,w,3),'f4')+[122,124,66];s=mez(s,[151,143,88],suave(g,-.2,1.5)*.85);s=mez(s,[84,102,46],suave(-g,-.1,1.4)*.85);s=mez(s,[163,146,104],suave(m+.4*g,1.0,2.1)*.75);s=mez(s,[70,88,38],suave(m-.5*g,.9,1.9)*.7)
s*=(1+.085*fi)[...,None]
# matas con su sombra, como se ven desde el aire
mt=np.zeros((h,w),'f4');so=np.zeros((h,w),'f4')
for i in range(5200):
    x,y=rg.random()*w,rg.random()*h;yi,xi=int(y),int(x)
    if rg.random()>.25+.35*suave(-g[yi,xi],-1,1.2) or d[yi,xi]>-.9 or abs(q0[yi,xi])<7 and abs(q1[yi,xi])<7 and rg.random()<.8: continue
    for j in range(rg.integers(1,5)):
        r_=rg.uniform(2.5,8.5);X,Y=x+rg.normal()*r_*1.3,y+rg.normal()*r_*.7
        cv2.ellipse(so,(int(X+r_*.8),int(Y+r_*.45)),(int(r_*1.15),max(1,int(r_*.6))),0,0,360,1,-1,cv2.LINE_AA);cv2.ellipse(mt,(int(X),int(Y)),(int(r_),max(1,int(r_*.72))),0,0,360,float(rg.uniform(.55,1)),-1,cv2.LINE_AA)
so=cv2.GaussianBlur(so,(0,0),2);mt=cv2.GaussianBlur(mt,(0,0),.9);s*=(1-.36*so)[...,None];s=mez(s,[64,84,36],np.clip(mt,0,1)*.9);gy=cv2.Sobel(mt,cv2.CV_32F,1,1,ksize=3) if False else (np.roll(mt,2,1)-np.roll(mt,-2,1)+np.roll(mt,2,0)-np.roll(mt,-2,0));s-=np.clip(gy,-1,1)[...,None]*np.array([17,19,9])
# plaza pisada y sendero hasta la playa, en el mismo lugar que en el mapa dibujado
bo=.10*m+.05*fi;pl=1-suave(np.hypot((xx-641)/80,(yy-430)/43)+bo,.86,1.12);t_=np.clip((q0-1.5)/7.6,0,1);se=(1-suave(np.abs(q1-1.15-.5*t_)+.3*bo,.42,.85))*suave(q0,1,2)*(1-suave(q0,9.0,9.6));p=np.maximum(pl,se);s=mez(s,np.array([172,146,108])*1.0,p*.9);s*=(1+.03*fi*p)[...,None]
# playa, resaca y agua color del Plata
e=d+.10*m+.03*fi;s=mez(s,[196,176,134],suave(e,-.95,-.5)*.95);s=mez(s,[142,118,82],suave(e,-.22,.02)*.85)
r1=capas(h,w,[(260,1),(90,.7),(34,.4)],.35);r2=capas(h,w,[(20,.6),(9,1),(4,.7)],.32)
ag=np.zeros((h,w,3),'f4')+[136,113,80];ag=mez(ag,[104,95,76],suave(d,.6,7));ag+=(3.6*r1+3.0*r2)[...,None];ag=mez(ag,[172,150,112],(1-suave(d,.05,.9))*.7)
s=mez(s,ag,suave(e,-.05,.12)) if False else s+(ag-s)*suave(e,-.04,.12)[...,None]
es=np.exp(-((e-.10)/.045)**2)*suave(r2+m*.5,-.7,.6);s=mez(s,[232,224,204],es*.75)
es=np.exp(-((e-.52-.08*r1)/.05)**2)*suave(r2,-.1,1);s=mez(s,[206,192,162],es*.4)
s=np.clip(s,0,255).astype('u1');cv2.imwrite(OUT+'/plata_real.webp',cv2.cvtColor(s,cv2.COLOR_RGB2BGR),[cv2.IMWRITE_WEBP_QUALITY,68])
for n in('san_juan','plata_real'):print(n,round(os.path.getsize(f'{OUT}/{n}.webp')/1e3),'kB')
