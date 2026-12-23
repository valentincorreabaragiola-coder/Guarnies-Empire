# Escenas de la historia en 3D (Blender): python3 historia.py velas|fuerte|carabelas|rey SALIDA.png [ancho] [muestras]
import sys, os, math; D=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, D)
import iso; from iso import *
cual,out=sys.argv[1],sys.argv[2]; W=int(sys.argv[3]) if len(sys.argv)>3 else 1688; ms=int(sys.argv[4]) if len(sys.argv)>4 else 64
iso.reset(); sc=iso.sc; g=mats(); R.seed(5)
src=open(os.path.join(D,'terreno.py'),encoding='utf8').read()          # mismos árboles, palmeras y matas que la aldea
exec(src[src.index('def leaves('):src.index('bush=[')])
FU=cual=='fuerte'; CA=cual=='carabelas'; RE=cual=='rey'      # los dos finales usan la misma costa que las velas
# acá x va a la derecha, y hacia el fondo y z hacia arriba (Blender directo)
V3=lambda x,y,z:(x,-y,z)            # para las piezas de iso.py, que invierten y
N=lambda x,y,s,o=0:noise.noise(Vector((x*s+o,y*s-o,o*1.3)))
sm=lambda a,b,t:(lambda q:q*q*(3-2*q))(max(0,min(1,(t-a)/(b-a))))
def shore(x): return (7.5-.10*x+1.1*math.sin(x*.23+.8)+.5*math.sin(x*.7)) if not FU else (12.5+.12*x+1.2*math.sin(x*.2+2)+.4*math.sin(x*.8))
def H(x,y):
    d=shore(x)-y; return sm(-1.5,5,d)*1.0-.55+.16*N(x,y,.3)*sm(0,3,d)+.05*N(x,y,1.3,4)*sm(0,1,d)
nx,ny=300,170; V=[];C=[]
for j in range(ny):
    y=-6+j*.16
    for i in range(nx):
        x=-26+i*52/(nx-1); d=shore(x)-y; V.append((x,y,H(x,y))); path=(1-sm(.5,1.3,abs(x-1.5-.8*math.sin(y*.5))+.3*N(x,y,1,3))) if FU else 0
        C+=[max(path,(.9*(1-sm(3.5,5,math.hypot((x+3.2)/1.25,y-8)))) if FU else 0),1-sm(1.2,3.6,d+.7*N(x,y,.7,2)),0,1]
m=bpy.data.materials.new('suelo'); m.use_nodes=True; nt=m.node_tree; p=nt.nodes['Principled BSDF']; p.inputs['Roughness'].default_value=.95; p.inputs['Specular IOR Level'].default_value=.1
exec(src[src.index('def tex(scale'):src.index('at=nt.nodes')])
at=nt.nodes.new('ShaderNodeVertexColor'); at.layer_name='Col'; sp=nt.nodes.new('ShaderNodeSeparateColor'); nt.links.new(at.outputs[0],sp.inputs[0])
c=mix(sp.outputs[1],grass,s1); c=mix(sp.outputs[0],c,dirt); nt.links.new(c,p.inputs['Base Color'])
bp=nt.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value=.5; bp.inputs['Distance'].default_value=.05; nt.links.new(fine,bp.inputs['Height']); nt.links.new(bp.outputs[0],p.inputs['Normal'])
o=mesh('suelo',V,[(j*nx+i,j*nx+i+1,(j+1)*nx+i+1,(j+1)*nx+i) for j in range(ny-1) for i in range(nx-1)],m,True); o.data.color_attributes.new('Col','FLOAT_COLOR','POINT').data.foreach_set('color',C)
# agua
w=bpy.data.materials.new('agua'); w.use_nodes=True; nt=w.node_tree; p=nt.nodes['Principled BSDF']; p.inputs['Base Color'].default_value=(.035,.075,.075,1) if not FU else (.07,.06,.035,1); p.inputs['Roughness'].default_value=.1; p.inputs['Specular IOR Level'].default_value=.6
q=nt.nodes.new('ShaderNodeNewGeometry'); mp=nt.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(.55,2.2,1); nt.links.new(q.outputs['Position'],mp.inputs[0]); bp=nt.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value=.35; bp.inputs['Distance'].default_value=.12
t=nt.nodes.new('ShaderNodeTexNoise'); t.inputs['Scale'].default_value=1.5; t.inputs['Detail'].default_value=6; nt.links.new(mp.outputs[0],t.inputs['Vector']); nt.links.new(t.outputs['Fac'],bp.inputs['Height']); nt.links.new(bp.outputs[0],p.inputs['Normal'])
mesh('mar',[(-400,2,-.42),(400,2,-.42),(400,900,-.42),(-400,900,-.42)],[(0,1,2,3)],w)
foam=mat('espuma',(.85,.82,.74),rough=.6)
for k,(of,tk) in enumerate(((.55,.05),(1.5,.03))) if not FU else ():
    vv=[];n=260
    for i in range(n):
        x=-26+i*52/(n-1); y=shore(x)+of+.25*N(x,k,.9,k+2); h=tk*(.5+max(0,N(x,k,1.7,3)))*2; vv+=[(x,y-h,-.405),(x,y+h,-.40)]
    mesh('ola',vv,[(2*i,2*i+2,2*i+3,2*i+1) for i in range(n-1) if N(i*.21,k,1,7)>-.12],foam)
sail=mat('lona',(.70,.62,.46),(.86,.80,.66),1.2,trans=.45); hull=mat('casco',(.10,.05,.022),(.22,.12,.05),2.5,bump=.3); trim=mat('borda',(.33,.19,.08),(.45,.28,.12),3)
def nave(cx,cy,s,rot,velas=True,tres=True):
    """carabela de tres palos: casco armado por cuadernas, castillo de popa, velas infladas"""
    parts=[]; M=Matrix.Translation((cx,cy,-.42))@Matrix.Rotation(rot,4,'Z')@Matrix.Scale(s,4)
    L=3.1; ns,np_=26,10; vv=[]
    def hw(t): return .86*(1-max(0,t)**2.7)*(1-.38*max(0,-t)**2.2)
    def top(t): return .80+.42*t*t+(.42 if t<-.48 else 0)+(.20 if t>.70 else 0)
    for i in range(ns+1):
        t=-1+2*i/ns; tt=min(t,.985)
        for k in range(np_+1):
            a=k/np_*2-1; z=abs(a)**1.5*(top(t)+.35)-.35; b=hw(tt)*(1-(1-abs(a))**2.6)*(1-.16*max(0,abs(a)-.6)); vv.append((L*t+(.18*(z) if t>.8 else 0),math.copysign(b,a),z))
    K=np_+1; parts.append(mesh('casco',vv,[(i*K+k,(i+1)*K+k,(i+1)*K+k+1,i*K+k+1) for i in range(ns) for k in range(np_)]+[tuple(range(K))],hull))
    dk=[];
    for i in range(ns+1):
        t=-1+2*i/ns; z=top(t)-.13; b=hw(min(t,.985))*.9; dk+=[(L*t,-b,z),(L*t,b,z)]
    parts.append(mesh('cubierta',dk,[(2*i,2*i+2,2*i+3,2*i+1) for i in range(ns)],trim))
    for sg in(1,-1):
        for lv in(.0,-.22):
            for i in range(ns-1):
                t0,t1=-1+2*i/ns,-1+2*(i+1)/ns; f=lambda t:(L*t,-sg*(hw(min(t,.985))*(.98 if lv<0 else .95)+.02),top(t)+lv); parts.append(pole(f(t0),f(t1),.035,trim,n=5))
    def P(a,b,r,m,r2=None): parts.append(pole(V3(*a),V3(*b),r,m,r2,n=8))
    masts=[(.15,4.6,.075),(1.75,3.5,.06)]+([(-1.75,3.3,.055)] if tres else [])
    for x,h,r in masts: P((x,0,.3),(x,0,h),r,trim,r*.55)
    P((2.7,0,1.15),(4.1,0,1.9),.055,trim,.03)
    def cuadra(x,z0,z1,wd,b=.55):
        P((x+.1,-wd,z1),(x+.1,wd,z1),.045,trim)
        if not velas: parts.append(ball(V3(x+.12,0,z1-.1),(.11,wd*.9,.1),sail)); return
        n=12; vv=[]
        for j in range(n+1):
            v=j/n
            for i in range(n+1):
                u=i/n*2-1; vv.append((x+.12+b*math.sin(math.pi*min(1,v*.92+.04))*(1-.55*u*u),u*wd*(1+.10*v),z1+(z0-z1)*v+.12*v*u*u))
        parts.append(mesh('vela',vv,[(j*(n+1)+i,j*(n+1)+i+1,(j+1)*(n+1)+i+1,(j+1)*(n+1)+i) for j in range(n) for i in range(n)],sail,True))
    cuadra(.15,1.45,3.35,1.25,.7); cuadra(.15,3.4,4.3,.72,.3); cuadra(1.75,1.55,3.0,.95,.5)
    if tres:
        P((-2.9,.12,1.35),(-.85,.12,3.75),.04,trim)
        if velas:
            n=10; vv=[]
            for j in range(n+1):
                for i in range(n+1):
                    u,v=i/n,j/n; a=Vector((-2.9,0,1.4)).lerp(Vector((-.85,0,3.7)),u); b=Vector((-2.9,0,1.4)).lerp(Vector((-1.15,0,1.5)),u); q_=a.lerp(b,v); vv.append((q_.x,.15+.32*math.sin(math.pi*u)*math.sin(math.pi*v),q_.z))
            parts.append(mesh('latina',vv,[(j*(n+1)+i,j*(n+1)+i+1,(j+1)*(n+1)+i+1,(j+1)*(n+1)+i) for j in range(n) for i in range(n)],sail,True))
    for x,h,r in masts:
        for sg in(1,-1):
            for dx in(-.35,0,.35): P((x+dx,sg*hw(x/L)*.95,.95),(x,0,h*.86),.011,g.dark)
    P((4.05,0,1.88),(1.75,0,3.4),.011,g.dark); P((1.75,0,3.4),(.15,0,4.4),.011,g.dark)
    P((.15,0,4.55),(.15,0,4.95),.015,trim); parts.append(mesh('gallardete',[(.15,0,4.9),(.15,0,4.7),(1.0,.15,4.78)],[(0,1,2)],g.red))
    bpy.context.view_layer.update()
    for o in parts: o.matrix_world=M@o.matrix_world
def put(d,x,y,s):
    o=bpy.data.objects.new('i',d); o.location=(x,y,H(x,y)-.03); o.scale=(s,s,s*R.uniform(.9,1.12)); o.rotation_euler=(R.uniform(-.06,.06),R.uniform(-.06,.06),R.random()*6.28); sc.collection.objects.link(o)
def gente(x,y,c,a,s=1.9,prop=None): person(g,x,-y,c,-a,s,prop=prop,z=H(x,y))
if not FU:
    if CA: nave(-4.6,25,1.5,-.62); nave(4.6,34,1.5,-.5); nave(-15,42,1.5,-.66); nave(-1.6,66,1.6,-.45)
    elif RE: nave(-2.6,19.5,1.45,-.12,False); nave(-17,52,1.5,-.5); nave(2.5,60,1.5,-.5)
    else: nave(-3.4,33,1.5,-.5); nave(4.6,47,1.5,-.42); nave(-13,58,1.5,-.6)
    for x,y,s in((-4.7,5.0,2.9),(-5.9,2.6,2.2),(-9.5,6.0,3.0),(11.8,3.8,2.7),(14,5,3)): put(R.choice(palms),x,y,s)
    for x,y,s in((-12.8,3.6,2.4),(-14.5,6.5,2.6),(12.8,2.6,2.6),(15,5.5,2.6)): put(R.choice(trees),x,y,s)
    hierro=mat('hierro',(.35,.36,.38),rough=.35,spec=.8)
    def yelmo(x,y,s): z=H(x,y)+.435*s; ball(V3(x,y,z+.03),.071*s,hierro); pole(V3(x,y,z),V3(x,y,z+.035),.1*s,hierro,.08*s,14)
    if CA:
        # la aldea espera en fila; en el pasto, un falconete capturado
        for x,y,c in((-2.3,3.5,g.red),(-1.3,3.7,g.white),(-.35,3.5,g.red),(.65,3.7,g.gold),(1.6,3.5,g.red)): gente(x,y,c,1.5,2.2,prop='lanza')
        for x,y in((-1.3,3.7),(.65,3.7)): yelmo(x,y,2.2)
        x,y=2.75,3.1; z=H(x,y); pole(V3(x+.45,y-.25,z+.42),V3(x-.75,y+.35,z+.82),.14,hierro,.10,14); pole(V3(x+1.1,y-.5,z+.05),V3(x,y,z+.45),.08,g.wood)
        for a in(-.3,.3): pole(V3(x-.02,y+a-.04,z+.34),V3(x+.02,y+a+.04,z+.34),.34,g.wood,n=16)
    elif RE:
        oro=mat('oro',(.75,.48,.10),rough=.3,spec=.9); capa=mat('capa',(.30,.02,.03)); seda=mat('seda',(.62,.50,.62))
        for i in range(16): box((-.6-i*.05,-(6.0+i*.62),-.08),(1.5,.5,.07),g.plank)
        def corona(x,y,s,c):
            z=H(x,y)+.50*s; pole(V3(x,y,z-.02*s),V3(x,y,z+.03*s),.062*s,c,.066*s,14)
            for k in range(6): a=k*math.pi/3; pole(V3(x+.06*s*math.cos(a),y+.06*s*math.sin(a),z+.02*s),V3(x+.068*s*math.cos(a),y+.068*s*math.sin(a),z+.075*s),.014*s,c,.003)
        def manto(x,y,s,c,r=.17): z=H(x,y); pole(V3(x,y+.03,z),V3(x,y+.03,z+.33*s),r*s,c,.06*s,16)
        # llegan el rey y su hija; los recibe la casa del cacique
        gente(-.75,5.0,g.dark,-1.5,2.4); manto(-.75,5.0,2.4,capa); corona(-.75,5.0,2.4,oro)
        gente(.35,4.9,seda,-1.5,2.2); manto(.35,4.9,2.2,seda,.19); corona(.35,4.9,2.2,oro)
        for x in(-2.2,1.7): gente(x,5.4,g.blue,-1.5,2.2,prop='lanza'); yelmo(x,5.4,2.2)
        gente(-.6,2.7,g.red,1.5,2.3); gente(.45,2.6,g.white,1.55,2.2); gente(-1.7,2.3,g.gold,1.4,2.1,prop='cesto'); gente(1.4,2.2,g.gold,1.7,1.7)
    else: gente(-.2,3.2,g.white,1.5,2.3); gente(-1.5,2.7,g.red,1.35,2.4,prop='lanza'); gente(.8,2.6,g.gold,1.7,1.7)
else:
    nave(9.5,21,1.35,-.15,False)
    def pal(x,y,h=1.5): z=H(x,y); pole(V3(x,y,z-.2),V3(x,y,z+h),.13,g.wood,.12,7); pole(V3(x,y,z+h),V3(x,y,z+h+.28),.12,g.wood,.01,7)
    x0,x1,y0,y1=-7.2,.4,5.6,10.6
    n=int((x1-x0)/.25)
    for i in range(n+1):
        x=x0+(x1-x0)*i/n; pal(x,y1,1.5+R.uniform(-.1,.1)); (pal(x,y0,1.5+R.uniform(-.1,.1)) if not -3.4<x<-2.0 else None)
    for i in range(20): y=y0+(y1-y0)*i/19; pal(x0,y,1.5+R.uniform(-.1,.1)); pal(x1,y,1.5+R.uniform(-.1,.1))
    for x in(-3.45,-1.95): pole(V3(x,y0,.1),V3(x,y0,2.9),.14,g.wood)
    pole(V3(-3.7,y0,2.7),V3(-1.7,y0,2.7),.11,g.wood)
    def casa(x,y,a,b,h): z=H(x,y); box((x,-y,z),(a,b,h),g.mud); box((x,-(y-b/2-.01),z),(.5,.06,h*.75),g.dark); gable(g,(x,-y),a,b,z+h,h*.95,'x','straw',.3)
    casa(-5.2,8.6,2.6,1.8,1.25); casa(-1.4,9.0,2.2,1.7,1.15)
    tx,ty=-.6,6.6; z=H(tx,ty)
    for a in(-.6,.6):
        for b in(-.6,.6): pole(V3(tx+a,ty+b,z),V3(tx+a*.8,ty+b*.8,z+3.3),.09,g.wood)
    box((tx,-ty,z+2.4),(1.35,1.35,.1),g.plank); cone_roof(g,(tx,-ty),1.05,z+3.3,.85)
    pole(V3(-6.6,6.2,.4),V3(-6.6,6.2,4.6),.05,g.wood); mesh('bandera',[(-6.6,6.2,4.5),(-6.6,6.2,3.8),(-5.5,6.35,3.75),(-5.45,6.35,4.4)],[(0,1,2,3)],g.red)
    for x,y,s in((-10.6,4.4,2.6),(-12.4,7.5,2.8),(8.6,2.0,2.6),(11.5,4.6,2.8),(-9.4,1.6,2.2)): put(R.choice(palms),x,y,s)
    for x,y,s in((-13.5,4.5,2.6),(-15.5,8.5,2.8),(-11.6,10.5,2.6),(12.2,7.2,2.7),(14.5,8,2.7),(-14,12,2.8)): put(R.choice(trees),x,y,s)
    gente(.9,1.4,g.white,1.9); gente(1.7,1.7,g.red,2.0,prop='cesto'); gente(-2.4,4.2,g.blue,-1.3); gente(-3.3,4.4,g.dark,-1.2,prop='lanza')
    hier=mat('hierro',(.35,.36,.38),rough=.35,spec=.8)
    for x,y in((-2.4,4.2),(-3.3,4.4)):      # casco de hierro de los soldados
        z=H(x,y)+.435*1.9; ball(V3(x,y,z+.03),.135,hier); pole(V3(x,y,z+.0),V3(x,y,z+.035),.19,hier,.15,14); pole(V3(x,y,z+.1),V3(x,y,z+.33),.03,hier,.004)
    pole(V3(2.6,14,-.6),V3(4.6,17.5,-.6+.35),.0,g.wood) if 0 else None
    for i in range(12): box((3.2+i*.28,-(12.3+i*.5),-.12),(1.3,.4,.06),g.plank,-.5)
for _ in range(4200):
    x,y=R.uniform(-16,16),R.uniform(-3.5,13); d=shore(x)-y
    if d>2.4+N(x,y,.9)*1.5 and not(FU and (abs(x-1.5-.8*math.sin(y*.5))<.9 or math.hypot((x+3.2)/1.25,y-8)<4)): put(R.choice(tufts),x,y,R.uniform(1.4,2.7))
# otra orilla, lejana
for k in range(700 if FU else 0):
    x=R.uniform(-60,60); put(R.choice(trees),0,0,1); o=sc.collection.objects[-1]; o.location=(R.uniform(-75,75),56+R.uniform(0,14),-3.4+R.uniform(-.6,.6)); s=R.uniform(3,4.6); o.scale=(s,s,s)
# luz: amanecer rasante en las velas, tarde en el fuerte
s=bpy.data.lights.new('sol','SUN'); s.energy=3.6 if not FU else 4.4; s.angle=math.radians(1.5); s.color=(1,.66,.36) if not FU else (1,.80,.55)
if CA: s.energy=2.6; s.color=(1,.42,.20)
if RE: s.energy=4.2; s.color=(1,.86,.64)
o=bpy.data.objects.new('sol',s); sc.collection.objects.link(o); o.rotation_euler=Vector((.75,.42,.32) if not FU else (-.8,-.35,.75)).to_track_quat('Z','Y').to_euler()
wd=bpy.data.worlds.new('cielo'); sc.world=wd; wd.use_nodes=True; nt=wd.node_tree; bg=nt.nodes['Background']; tc=nt.nodes.new('ShaderNodeTexCoord'); se=nt.nodes.new('ShaderNodeSeparateXYZ'); nt.links.new(tc.outputs['Generated'],se.inputs[0])
nz=nt.nodes.new('ShaderNodeTexNoise'); mp=nt.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(2,2,13); nt.links.new(tc.outputs['Generated'],mp.inputs[0]); nt.links.new(mp.outputs[0],nz.inputs['Vector']); nz.inputs['Detail'].default_value=7
rp=nt.nodes.new('ShaderNodeValToRGB'); el=rp.color_ramp.elements; stops=[(0,(.95,.50,.22)),(.07,(.98,.60,.32)),(.18,(.72,.46,.42)),(.42,(.26,.29,.44)),(1,(.09,.15,.32))] if not FU else [(0,(.86,.74,.56)),(.10,(.72,.74,.70)),(.35,(.36,.52,.68)),(1,(.13,.27,.50))]
if CA: stops=[(0,(.62,.17,.07)),(.06,(.50,.15,.09)),(.16,(.22,.12,.13)),(.42,(.08,.08,.12)),(1,(.03,.04,.08))]
if RE: stops=[(0,(.92,.80,.58)),(.08,(.80,.80,.72)),(.30,(.42,.60,.76)),(1,(.13,.30,.56))]; o.rotation_euler=Vector((-.55,-.6,.62)).to_track_quat('Z','Y').to_euler()
while len(el)<len(stops): el.new(.5)
for e,(a,cc) in zip(el,stops): e.position=a; e.color=(*cc,1)
nt.links.new(se.outputs['Z'],rp.inputs[0]); r2=nt.nodes.new('ShaderNodeValToRGB'); r2.color_ramp.elements[0].position=.52; r2.color_ramp.elements[1].position=.72; nt.links.new(nz.outputs['Fac'],r2.inputs[0])
mx=nt.nodes.new('ShaderNodeMixRGB'); nt.links.new(r2.outputs[0],mx.inputs[0]); nt.links.new(rp.outputs[0],mx.inputs[1]); mx.inputs[2].default_value=(.10,.08,.09,1) if CA else (.97,.94,.88,1) if RE else (1,.72,.52,1) if not FU else (.95,.90,.82,1); nt.links.new(mx.outputs[0],bg.inputs[0]); bg.inputs[1].default_value=.75
cd=bpy.data.cameras.new('c'); cam=bpy.data.objects.new('c',cd); sc.collection.objects.link(cam); sc.camera=cam; cd.lens=34; cd.sensor_width=36; cd.clip_end=2000
cam.location=(2.6,-9.5,4.3) if not FU else (1.6,-11,5.2); tg=Vector((3.2,30,1.5)) if not FU else Vector((.9,12,1.0)); cam.rotation_euler=(tg-cam.location).to_track_quat('-Z','Y').to_euler()
sc.render.resolution_x=W; sc.render.resolution_y=int(W*780/1688); render(out,ms,False)
