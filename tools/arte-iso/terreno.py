# Terreno isométrico 1400x720 (1x): la plaza (0,0) cae en el píxel (698,415), igual que en el juego.
# uso: python3 terreno.py SALIDA.png [escala] [muestras]
import sys, os, math; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import iso; from iso import *
import edificios as E
out=sys.argv[1]; esc=float(sys.argv[2]) if len(sys.argv)>2 else 2; ms=int(sys.argv[3]) if len(sys.argv)>3 else 64
iso.reset(); sc=iso.sc; g=mats(); R.seed(21)
T=lambda px,py:(((px-698)/32+(py-415)/16)/2, ((py-415)/16-(px-698)/32)/2)     # píxel -> baldosa
def P(x,y): return (698+(x-y)*32, 415+(x+y)*16)
sm=lambda a,b,t:(lambda q:q*q*(3-2*q))(max(0,min(1,(t-a)/(b-a))))
N=lambda x,y,s,o=0:noise.noise(Vector((x*s+o,y*s-o,o*1.3)))
shore=lambda y: 8.1+.55*math.sin(y*.42+.6)+.35*math.sin(y*.95)+ (0.05*(y+8)**2 if y<-8 else 0)+.12*max(0,y-6)
VILL=[(490,680),(1335,330),(70,520),(1330,110),(60,150)]; VT=[T(*v) for v in VILL]
CANT=T(150,350); CHAC=T(265,615)
STREETS=[((-6.4,2),(6.4,2)),((-6.4,-2),(6.4,-2)),((-2,-6.4),(-2,6.4)),((2,-6.4),(2,6.4)),
         ((6.3,2),(8.4,2)),((-6.3,2),CANT),((-2,6.3),CHAC),((-2,-6.3),(-3.2,-14)),((-3.2,-9),VT[3]),(CHAC,VT[0]),(CANT,VT[2]),(CANT,VT[4])]
def dseg(p,a,b):
    dx,dy=b[0]-a[0],b[1]-a[1]; t=max(0,min(1,((p[0]-a[0])*dx+(p[1]-a[1])*dy)/(dx*dx+dy*dy))); return math.hypot(p[0]-a[0]-t*dx,p[1]-a[1]-t*dy)
def road(x,y):
    w=.12*N(x,y,1.1,5)+.05*N(x,y,4,2)
    d=min(dseg((x,y),a,b)-(.36 if i<4 else .3) for i,(a,b) in enumerate(STREETS)); plaza=max(abs(x),abs(y))-1.72
    lots=min(max(abs(x-a),abs(y-b))-1.35 for a in (-4,0,4) for b in (-4,0,4) if a or b)
    v=min(d,plaza)+w; return max(1-sm(-.06,.16,v), .55*(1-sm(-.3,.35,lots+w*2)), max(.8*(1-sm(.7,1.6,math.hypot(x-a,y-b)+w*3)) for a,b in VT))
def height(x,y):
    r=max(abs(x),abs(y)); h=(.10+.0*r)*N(x,y,.35)*sm(6.5,10,r)
    d=shore(y)-x
    if x>6 : h=h*sm(0,2,d) - .75*(1-sm(-1.6,.55,d))
    return h
# malla del terreno con pintura por vértice: R camino, G arena/orilla, B selva
n0,n1,st=-30,30,.1; K=int((n1-n0)/st)+1; V=[];C=[]
def selva(x,y):
    px,py=P(x,y); e=N(x,y,.22,9)*70
    a=1-sm(195,250,py+e+ (0 if abs(px-698)<420 else -45)); b=1-sm(120,190,px+e*.5) if py<650 else 0
    return max(a, b*.8)
for j in range(K):
    y=n0+j*st
    for i in range(K):
        x=n0+i*st; px,py=P(x,y)
        if -80<px<1480 and -80<py<820:
            V.append(B(x,y,height(x,y))); C.append((road(x,y), 1-sm(.05,.75,shore(y)-x), selva(x,y),1))
        else: V.append(B(x,y,0)); C.append((0,0,0,1))
F=[(j*K+i,(j+1)*K+i,(j+1)*K+i+1,j*K+i+1) for j in range(K-1) for i in range(K-1)]
m=bpy.data.materials.new('suelo'); m.use_nodes=True; nt=m.node_tree; p=nt.nodes['Principled BSDF']; p.inputs['Roughness'].default_value=.95; p.inputs['Specular IOR Level'].default_value=.1
def tex(scale,a,b,det=8,lo=.35,hi=.65):
    q=nt.nodes.new('ShaderNodeNewGeometry'); t=nt.nodes.new('ShaderNodeTexNoise'); t.inputs['Scale'].default_value=scale; t.inputs['Detail'].default_value=det
    nt.links.new(q.outputs['Position'],t.inputs['Vector']); r=nt.nodes.new('ShaderNodeValToRGB'); r.color_ramp.elements[0].position=lo; r.color_ramp.elements[1].position=hi
    r.color_ramp.elements[0].color=(*a,1); r.color_ramp.elements[1].color=(*b,1); nt.links.new(t.outputs['Fac'],r.inputs['Fac']); return r.outputs['Color'],t.outputs['Fac']
def mix(f,a,b,mode='MIX'):
    x=nt.nodes.new('ShaderNodeMixRGB'); x.blend_type=mode
    for i,s in enumerate((f,a,b)):
        if isinstance(s,(int,float)): x.inputs[i].default_value=s
        else: nt.links.new(s,x.inputs[i])
    return x.outputs[0]
g1,_=tex(.45,(.10,.19,.022),(.22,.31,.04)); g2,fine=tex(14,(.45,.45,.45),(1,1,1),6)
grass=mix(.55,g1,g2,'MULTIPLY'); d1,_=tex(1.6,(.36,.22,.11),(.54,.37,.20)); dirt=mix(.35,d1,g2,'MULTIPLY'); s1,_=tex(2,(.46,.35,.20),(.62,.50,.31))
at=nt.nodes.new('ShaderNodeVertexColor'); at.layer_name='Col'; sp=nt.nodes.new('ShaderNodeSeparateColor'); nt.links.new(at.outputs[0],sp.inputs[0])
c=mix(sp.outputs[2],grass,tex(3,(.05,.07,.018),(.12,.12,.04))[0]); c=mix(sp.outputs[1],c,s1); c=mix(sp.outputs[0],c,dirt); nt.links.new(c,p.inputs['Base Color'])
bp=nt.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value=.45; bp.inputs['Distance'].default_value=.05; nt.links.new(fine,bp.inputs['Height']); nt.links.new(bp.outputs[0],p.inputs['Normal'])
o=mesh('suelo',V,F,m,True); ca=o.data.color_attributes.new('Col','FLOAT_COLOR','POINT'); ca.data.foreach_set('color',[q for c in C for q in c])
# agua: poco profunda en la orilla, oscura adentro
w=bpy.data.materials.new('agua'); w.use_nodes=True; nt=w.node_tree; p=nt.nodes['Principled BSDF']; p.inputs['Roughness'].default_value=.12; p.inputs['Specular IOR Level'].default_value=.5
c,f=tex(.5,(.006,.045,.05),(.012,.07,.066)); nt.links.new(c,p.inputs['Base Color'])
q=nt.nodes.new('ShaderNodeNewGeometry'); mp=nt.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(2.2,6,1); mp.inputs['Rotation'].default_value=(0,0,.75); t=nt.nodes.new('ShaderNodeTexNoise'); t.inputs['Scale'].default_value=1.6; t.inputs['Detail'].default_value=5
nt.links.new(q.outputs['Position'],mp.inputs[0]); nt.links.new(mp.outputs[0],t.inputs['Vector']); bp=nt.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value=.22; bp.inputs['Distance'].default_value=.08; nt.links.new(t.outputs['Fac'],bp.inputs['Height']); nt.links.new(bp.outputs[0],p.inputs['Normal'])
wv=[];wc=[]; ys=[-30+k*.3 for k in range(201)]; ds=[-.4,0,.25,.6,1.1,1.8,3,30]; al=[0,.18,.42,.62,.78,.9,.97,1]
for y in ys:
    for d,a in zip(ds,al): wv.append(B(shore(y)+d,y,-.14)); wc+=[a,a,a,1]
L=len(ds); wo=mesh('rio',wv,[(j*L+i,(j+1)*L+i,(j+1)*L+i+1,j*L+i+1) for j in range(len(ys)-1) for i in range(L-1)],w,True)
wo.data.color_attributes.new('A','FLOAT_COLOR','POINT').data.foreach_set('color',wc); va=nt.nodes.new('ShaderNodeVertexColor'); va.layer_name='A'; nt.links.new(va.outputs[0],p.inputs['Alpha'])
# ---- vegetación: cada árbol tiene miles de hojas; se repite por instancias ----
def leaves(blobs,n,size,m,name):
    V,F=[],[]; tot=sum(b[3]**2 for b in blobs)
    for x,y,z,r in blobs:
        for _ in range(int(n*r*r/tot)):
            d=Vector((R.gauss(0,1),R.gauss(0,1),R.gauss(0,1)+.35)).normalized(); c=Vector((x,y,z))+Vector((d.x,d.y,d.z*.8))*r*R.uniform(.78,1.08)
            nn=(d+Vector((R.uniform(-.6,.6),R.uniform(-.6,.6),R.uniform(-.3,.7)))).normalized(); u=nn.orthogonal().normalized(); u.rotate(Matrix.Rotation(R.random()*6.28,3,nn)); v=nn.cross(u); s=size*R.uniform(.6,1.3); k=len(V)
            V+=[c-u*s,c-v*s*.5,c+u*s,c+v*s*.5]; F.append((k,k+1,k+2,k+3))
    return mesh(name,V,F,m,link=False).data
def join(name,objs,link=False):
    bpy.ops.object.select_all(action='DESELECT')
    for o in objs: o.select_set(True)
    bpy.context.view_layer.objects.active=objs[0]; bpy.ops.object.join(); o=bpy.context.object; d=o.data; bpy.data.objects.remove(o); return d
trees=[]
for k in range(7):
    H=R.uniform(.55,1.05); b=[(0,0,H+.35,.42)]+[(math.cos(a)*.38,math.sin(a)*.38,H+R.uniform(.05,.45),R.uniform(.26,.38)) for a in [i*6.28/6+R.random() for i in range(6)]]
    lv=leaves(b,5200,.048,g.leaf[k%3],'copa'); o=bpy.data.objects.new('c',lv); sc.collection.objects.link(o)
    inn=[]
    for x,y,z,r in b: q=ball((x,-y,z),r*.8,g.leaf[2],1); inn.append(q)
    trees.append(join('arbol',[o]+inn+[pole((0,0,-.1),(0,0,H+.2),.07,g.trunk,.045)]+[pole((0,0,H*.6),(bb[0]*.8,-bb[1]*.8,bb[2]),.03,g.trunk,.015) for bb in b[1:4]]))
palms=[]
for k in range(3):
    H=[1.25,1.6,1.0][k]; lean=.16; parts=[pole((lean*math.sin(i/4)*.8,0,H*i/5-.05),(lean*math.sin((i+1)/4)*.8,0,H*(i+1)/5),.055-.004*i,g.trunk,.051-.004*i) for i in range(5)]; tx=lean*math.sin(5/4)*.8
    V,F=[],[]
    for f in range(15):
        a=f/15*6.283+R.uniform(-.15,.15); el=R.uniform(.1,.9); LN=R.uniform(.6,.78); d=Vector((math.cos(a),math.sin(a),0)); sd=Vector((-d.y,d.x,0)); prev=None
        for i in range(17):
            t=i/16; c=Vector((tx,0,H))+d*LN*(t*math.cos(el*.6)+.05)+Vector((0,0,LN*(math.sin(el)*t*1.1-.95*t*t)))
            if prev and i>1:
                ax=(c-prev).normalized(); ll=.24*math.sin(math.pi*min(1,t*.85+.13))
                for s in (1,-1): kk=len(V); e=(sd*s+ax*.7+Vector((0,0,-.35))).normalized(); V+=[c-ax*.014,c+ax*.014,c+e*ll]; F.append((kk,kk+1,kk+2))
            prev=c
    parts.append(mesh('hojas',V,F,g.palm)); palms.append(join('palma',parts))
def tuft(n,h,m):
    V,F=[],[]
    for _ in range(n):
        x,y=R.gauss(0,.05),R.gauss(0,.05); a=R.random()*6.28; k=len(V); q=h*R.uniform(.6,1.2); dx,dy=math.cos(a)*.009,math.sin(a)*.009; bx,by=R.gauss(0,.05),R.gauss(0,.05); V+=[Vector((x-dx,y-dy,0)),Vector((x+dx,y+dy,0)),Vector((x+bx,y+by,q))]; F.append((k,k+1,k+2))
    return mesh('mata',V,F,m,link=False).data
tufts=[tuft(26,.11,g.grass) for _ in range(5)]; reeds=[tuft(22,.36,g.palm) for _ in range(2)]
bush=[join('arbusto',[bpy.data.objects.new('b',leaves([(0,0,.1,.17),(.12,.05,.07,.12)],700,.035,g.leaf[k],'b'))]) if 0 else leaves([(0,0,.1,.17),(.12,.05,.07,.12),(-.08,.1,.08,.12)],1100,.035,g.leaf[k],'b') for k in range(3)]
def put(d,x,y,s,z=None):
    o=bpy.data.objects.new('i',d); o.location=B(x,y,height(x,y) if z is None else z); o.scale=(s,s,s*R.uniform(.9,1.12)); o.rotation_euler=(R.uniform(-.05,.05),R.uniform(-.05,.05),R.random()*6.28); sc.collection.objects.link(o)
def free(x,y,rr=.5):
    if max(abs(x),abs(y))<7.1+rr*.3: return False
    if x>shore(y)-.35-rr*.5: return False
    if rr>.3 and max(x,y)>6 and max(x,y)<9.6 and min(x,y)>-7.5: return False     # que ninguna copa tape la muralla del frente
    if any(math.hypot(x-a,y-b)<2.0+rr for a,b in VT): return False
    if math.hypot((x-CANT[0]),(y-CANT[1]))<2.6+rr*.5 or math.hypot(x-CHAC[0],y-CHAC[1])<3.7+rr*.5: return False
    return min(dseg((x,y),a,b) for a,b in STREETS[4:])>.35+rr
pts=[]; tries=0
while tries<26000:
    tries+=1; px,py=R.uniform(-70,1470),R.uniform(-60,800); x,y=T(px,py); q=selva(x,y); dens=.05+.95*q
    if R.random()>dens or not free(x,y): continue
    dm=.62 if q>.5 else 1.3
    if any((x-a)**2+(y-b)**2<dm*dm for a,b in pts): continue
    pts.append((x,y)); (put(R.choice(palms),x,y,R.uniform(.9,1.25)) if R.random()<(.13 if q>.5 else .45) else put(R.choice(trees),x,y,R.uniform(.8,1.35)))
print('arboles',len(pts))
for _ in range(1500):
    x,y=T(R.uniform(-40,1440),R.uniform(-40,760))
    if free(x,y,.1) and N(x,y,.5,3)>-.05: put(R.choice(bush),x,y,R.uniform(.4,1.1))
for _ in range(15000):
    x,y=T(R.uniform(-20,1420),R.uniform(-20,740))
    if x<shore(y)-.5 and road(x,y)<.35 and N(x,y,.8,1)>-.25: put(R.choice(tufts),x,y,R.uniform(.6,1.25))
y=-16
while y<11:
    if not(-.2<y<3.2) and R.random()<.8: put(R.choice(reeds),shore(y)+R.uniform(-.3,.15),y,R.uniform(.7,1.2),-.12)
    y+=.09
# cantera
for k in range(34):
    a=R.random()*6.28; r=R.uniform(.2,2.1); s=R.uniform(.12,.36) if r>.9 else R.uniform(.35,.62); ball((CANT[0]-.6+math.cos(a)*r,CANT[1]-.2+math.sin(a)*r,s*.25),(s,s*R.uniform(.7,1.1),s*R.uniform(.6,1.0)),g.stone,2,.75,k)
for dx,dy,c in ((1.7,.7,g.red),(1.2,1.6,g.white)): person(g,CANT[0]+dx,CANT[1]+dy,c,3.6)
# chacras: maíz y mandioca en surcos, sobre la grilla
def maiz(h):
    V,F=[],[]
    for _ in range(9):
        a=R.random()*6.28; z=R.uniform(.05,h*.8); d=Vector((math.cos(a),math.sin(a),0)); s=Vector((-d.y,d.x,0))*.018; p0=Vector((0,0,z)); p1=p0+d*.1+Vector((0,0,.09)); p2=p0+d*.2+Vector((0,0,.03)); k=len(V); V+=[p0-s,p0+s,p1+s,p1-s,p2]; F+=[(k,k+1,k+2,k+3),(k+3,k+2,k+4)]
    k=len(V); V+=[Vector((-.012,0,0)),Vector((.012,0,0)),Vector((0,0,h+.1)),Vector((0,-.012,0)),Vector((0,.012,0))]; F+=[(k,k+1,k+2),(k+3,k+4,k+2)]; return mesh('maiz',V,F,g.palm,link=False).data
corn=[maiz(.42) for _ in range(4)]
for fx,fy,kind in ((-1.45,-1.35,0),(1.45,-1.35,1),(-1.45,1.35,1),(1.45,1.35,0)):
    cx,cy=CHAC[0]+fx,CHAC[1]+fy; box((cx,cy,.0),(2.5,2.3,.05),g.dirt)
    for i in range(8):
        yy=cy-1.0+i*.285; pole((cx-1.2,yy,.03),(cx+1.2,yy,.03),.06,g.dirt)
        for j in range(17):
            xx=cx-1.15+j*.143+R.uniform(-.02,.02); put(R.choice(corn) if not kind else bush[1],xx,yy+R.uniform(-.02,.02),R.uniform(.8,1.1) if not kind else R.uniform(.34,.5),.06)
person(g,CHAC[0],CHAC[1]-.3,g.gold,1,prop='cesto'); person(g,CHAC[0]+.1,CHAC[1]+1.2,g.white,3)
for x,y,r in ((10.2,-6,.4),(11.5,-1.5,-.3),(9.6,6.2,1.3),(9.2,-3.2,1.5)): E.canoe(g,x,y,r,1.05,-.16)
cz=T(1240,215); person(g,cz[0],cz[1],g.red,3,prop='arco'); person(g,cz[0]+.5,cz[1]+.4,g.gold,3,prop='lanza')
light(); camera(1400,720,(0,0),esc,dx=-2,dy=55)
render(out,ms,False)
