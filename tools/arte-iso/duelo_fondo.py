# Fondo del duelo: un claro a orillas del río Paraguay al caer la tarde.   uso: python3 duelo_fondo.py SALIDA.png [escala] [muestras]
import sys,os,math; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import iso; from iso import *
out=sys.argv[1]; esc=float(sys.argv[2]) if len(sys.argv)>2 else 1; ms=int(sys.argv[3]) if len(sys.argv)>3 else 24
iso.reset(); g=mats(); U=R.uniform
suelo=mat('suelo',(.30,.20,.09),(.44,.31,.15),1.3,bump=.25); pasto=mat('pasto',(.12,.20,.035),(.24,.30,.06),.7,bump=.3); agua=mat('agua',(.10,.24,.27),(.20,.36,.36),.5,rough=.12,spec=.8); lejos=[mat('lej%d'%i,a,b,.5) for i,(a,b) in enumerate((((.075,.15,.07),(.15,.24,.10)),((.11,.19,.09),(.20,.28,.13))))]
cielo=mat('cieloP',(1,.72,.42)); 
def plano(x0,x1,y0,y1,z,m): mesh('pl',[B(x0,y0,z),B(x1,y0,z),B(x1,y1,z),B(x0,y1,z)],[(0,1,2,3)],m)
plano(-40,40,-14,12,0,pasto); plano(-60,60,-40,-14,-.12,agua); plano(-90,90,-90,-40,.1,lejos[0])
# la tierra pisada del claro
v=[B(0,-1.2,.012)]; n=40
for i in range(n): a=i/n*2*math.pi; r=1+U(-.05,.05); v.append(B(7.4*math.cos(a)*r,-1.2+3.6*math.sin(a)*r,.012))
mesh('claro',v,[(0,1+i,1+(i+1)%n) for i in range(n)],suelo)
# monte de la otra orilla
for k in range(620):
    x=U(-62,62); y=-41-U(0,13); al=1.4+1.5*(.5+.5*math.sin(x*.21+1))+.9*math.sin(x*.55); s=U(.55,1.25); ball((x,y,U(.2,max(.6,al))+(-41-y)*.12),(s*1.25,s,s*.95),lejos[k%2],3,.55,k)
for k in range(16):
    x=-58+k*7.6+U(-2,2); y=-42; z=U(5.2,6.8); pole((x,y,0),(x,y,z),.10,g.trunk)
    for i in range(9): a=i/9*6.28; pole((x,y,z),(x+math.cos(a)*1.25,y,z+.45*math.sin(a)-.25),.10,lejos[0],.02,5)
def arbol(x,y,h,s):
    pole((x,y,0),(x+U(-.3,.3),y,h),.17*s,g.trunk,.10*s)
    for k in range(int(22*s)): a=U(0,6.28); r=U(0,1.5)*s; b=U(.45,.95)*s; ball((x+r*math.cos(a),y+r*math.sin(a)*.8,h+U(-.5,1.1)*s),(b,b,b*.8),g.leaf[k%3],2,.55,k)
def palmera(x,y,h):
    p=(x,y,0)
    for i in range(6): q=(x+.10*math.sin(i*.6)*i*.3,y,h*(i+1)/6); pole(p,q,.10-.007*i,g.trunk,.093-.007*i,10); p=q
    for i in range(13):
        a=i/13*6.28+U(-.1,.1); L=U(1.2,1.6); c=p
        for j in range(5): t=(j+1)/5; q=(p[0]+math.cos(a)*L*t,p[1]+math.sin(a)*L*t,p[2]+.55*math.sin(t*2.4)-.75*t*t); pole(c,q,.018,g.palm,.012,5); [pole(tuple(c[m]*.5+q[m]*.5 for m in range(3)),(q[0]-math.sin(a)*sd*.30,q[1]+math.cos(a)*sd*.30,q[2]-.28),.045,g.palm,.004,5) for sd in(1,-1)]; c=q
for x,y,h,s in((-10.8,-6,3.1,1.35),(11.2,-6.5,3.2,1.4),(-14,-9,3.4,1.5),(14.5,-9.5,3.3,1.5),(-8.2,-10.5,2.4,.95),(8.4,-11,2.3,.95)): arbol(x,y,h,s)
for x,y,h in((-7.2,-8.5,4.3),(-6.1,-9.8,3.6),(9.1,-8.8,4.5),(6.9,-11.2,3.5)): palmera(x,y,h)
oga(g,(-3.4,-9.6),4.6,2.6,2.0,'x',.8)
g.fire=mat('fueguito',(1,.36,.05),emis=1.6); fire(g,4.3,-6.2,1.7)
# un bergantín fondeado
bx,by=4.6,-21; N_=24; vv=[]; ff=[]
for i in range(N_+1):       # casco con arrufo: sube en la popa y en la proa
    t=i/N_*2-1; X=bx+t*3.1; W=.85*(1-abs(t)**3.2)+.05; top=.62+.75*max(0,-t)**2.2+.55*max(0,t)**2.6; pr=.35*t
    for zz,ww in((-.15,.55),(top*.5,.95),(top,1.0),(top,-1.0),(top*.5,-.95),(-.15,-.55)): vv.append(B(X+pr*(zz+.15),by+W*ww,zz))
for i in range(N_):
    for k in range(5): ff.append((i*6+k,i*6+k+1,i*6+k+7,i*6+k+6))
mesh('casco',vv,ff,g.plank); 
for zf in(.45,.78): 
    for i in range(N_-1): a,b=vv[i*6+(1 if zf<.5 else 2)],vv[(i+1)*6+(1 if zf<.5 else 2)]; pole((a.x,-a.y+.02,a.z),(b.x,-b.y+.02,b.z),.045,g.wood)
pole((bx,by,.5),(bx,by,5.6),.10,g.wood); pole((bx+1.7,by,.5),(bx+1.7,by,4.3),.08,g.wood); pole((bx-1.7,by,4.7),(bx+1.7,by,4.7),.07,g.wood)
mesh('vela',[B(bx-1.6,by+.1,4.6),B(bx+1.6,by+.1,4.6),B(bx+1.4,by+.45,2.0),B(bx-1.4,by+.45,2.0)],[(0,1,2,3)],g.white); box((bx,by+.32,2.9),(.9,.05,.18),g.red); box((bx,by+.34,2.5),(.18,.05,.95),g.red)
for k in range(900):    # matas
    x=U(-14,14); y=U(-13,3.6)
    if (x/7.2)**2+((y+1.2)/3.5)**2<1: continue
    for j in range(4): pole((x+U(-.06,.06),y,0),(x+U(-.16,.16),y+U(-.1,.1),U(.12,.34)),.022,g.grass,.003,4)
for k in range(26): x=U(-9,9); y=U(-5,2.5); ball((x,y,.03),(U(.05,.14),U(.05,.12),U(.04,.08)),g.stone,1,.4,k)
s=bpy.data.lights.new('sol','SUN'); s.energy=4.2; s.angle=math.radians(3); s.color=(1,.80,.55); o=bpy.data.objects.new('sol',s); iso.sc.collection.objects.link(o); o.rotation_euler=Vector((-.75,-.75,.95)).to_track_quat('Z','Y').to_euler()
w=bpy.data.worlds.new('c'); iso.sc.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(.75,.72,.85,1); w.node_tree.nodes['Background'].inputs[1].default_value=.8
cd=bpy.data.cameras.new('c'); cam=bpy.data.objects.new('c',cd); iso.sc.collection.objects.link(cam); iso.sc.camera=cam; cd.lens=42; cd.sensor_width=36; cd.clip_end=300
cam.location=B(0,11.5,2.35); d=B(0,-8,1.75)-cam.location; cam.rotation_euler=d.to_track_quat('-Z','Y').to_euler()
iso.sc.render.resolution_x=int(920*esc); iso.sc.render.resolution_y=int(400*esc); render(out,ms)
import cv2,numpy as np; from tinta import dibuja      # el cielo se pinta detrás
f=cv2.imread(out,cv2.IMREAD_UNCHANGED).astype(np.float32); h,wd=f.shape[:2]; t=np.clip(np.linspace(0,1,h)/.52,0,1)[:,None,None]; c=np.array([196,176,140],np.float32)*(1-t)+np.array([122,190,246],np.float32)*t; c=np.repeat(c,wd,1)
y,x=np.mgrid[0:h,0:wd]; r=np.hypot(x-wd*.31,(y-h*.30)); c+=np.clip(1-r/(h*.55),0,1)[...,None]**2*np.array([60,60,30]); c[r<h*.052]=(176,232,255)
rr=np.random.default_rng(5); nu=cv2.GaussianBlur(cv2.resize(rr.random((14,9)).astype(np.float32),(wd,h),interpolation=cv2.INTER_CUBIC),(0,0),6*esc); m=np.clip((nu-.56)*3.2,0,.55)[...,None]*(1-t*.4); c=c*(1-m)+np.array([214,222,250])*m
a=f[...,3:]/255; im=np.clip(f[...,:3]*a+c*(1-a),0,255).astype(np.uint8); cv2.imwrite(out,im)
o=dibuja(im,esc,fondo=True); o=cv2.addWeighted(o,.55,dibuja(im,esc*1.1),.45,0); S=os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../v020/assets/duelo/'); cv2.imwrite(S+'rio.jpg',o,[cv2.IMWRITE_JPEG_QUALITY,80,cv2.IMWRITE_JPEG_PROGRESSIVE,1,cv2.IMWRITE_JPEG_OPTIMIZE,1]); print('fondo',o.shape,os.path.getsize(S+'rio.jpg'))
