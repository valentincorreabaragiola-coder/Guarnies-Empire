# Arte del modo Desembarco: edificios que mejoran, carabela, cosas para recoger y tropas de los dos bandos.
# uso: python3 alfa.py SALIDA [nombre ...]   (después pasa por tinta.py)
import sys, os, math; D=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, D)
import iso; from iso import *
import edificios as E
src=open(os.path.join(D,'terreno.py'),encoding='utf8').read(); his=open(os.path.join(D,'historia.py'),encoding='utf8').read()
def lona(): return mat('lona',(.70,.62,.46),(.86,.80,.66),1.2,trans=.3)
def tela(p,m,name='tela'): return mesh(name,[B(*q) for q in p],[tuple(range(len(p)))],m)
def carpa(g,x,y,L=1.3,W=1.0,H=.85,ax='x',m=None):
    m=m or lona(); Q=(lambda a,b,z:(x+a,y+b,z)) if ax=='x' else (lambda a,b,z:(x+b,y+a,z))
    for s in (1,-1): tela([Q(-L/2,0,H),Q(L/2,0,H),Q(L/2,s*W/2,.02),Q(-L/2,s*W/2,.02)],m)
    tela([Q(-L/2,0,H),Q(-L/2,W/2,.02),Q(-L/2,-W/2,.02)],m); tela([Q(L/2,0,H),Q(L/2,-W/2,.02),Q(L/2,-W*.1,.02)],m); tela([Q(L/2-.02,0,H*.98),Q(L/2-.02,W/2,.02),Q(L/2-.02,-W/2,.02)],g.dark); tela([Q(L/2+.01,0,H),Q(L/2+.12,W/2+.05,.02),Q(L/2+.01,W*.18,.02)],m)
    pole(Q(-L/2-.1,0,H),Q(L/2+.12,0,H),.024,g.wood)
    for e in(-L/2,L/2): pole(Q(e,0,0),Q(e,0,H+.08),.028,g.wood)
def espadas(g,x,y,n=4):
    for a in(0,.7): pole((x,y+a,0),(x,y+a,.45),.026,g.wood)
    pole((x,y-.06,.4),(x,y+.76,.4),.02,g.wood)
    for k in range(n): yy=y+.1+k*.16; pole((x+.1,yy,.03),(x+.02,yy,.44),.016,g.stone,.012); pole((x+.03,yy-.05,.4),(x+.03,yy+.05,.4),.012,g.gold)
def lanzas(g,x,y,n=6):
    for k in range(n): pole((x+.1,y+k*.12,0),(x,y+k*.12,.95),.014,g.wood); pole((x,y+k*.12,.95),(x-.01,y+k*.12,1.07),.028,g.stone,.002)
    pole((x+.05,y-.08,.55),(x+.05,y+n*.12,.55),.022,g.wood)
def blanco(g,x,y):
    for s in(-.12,.12): pole((x-.12,y+s,0),(x,y+s,.62),.022,g.wood)
    for r,c,o in((.27,g.straw,0),(.19,g.white,.03),(.12,g.red,.05),(.05,g.gold,.07)): pole((x+o,y,.45),(x+o+.05,y,.46),r,c,n=20)
def rancho(g,cx,cy,L,W,h,ax='x',m=None,techo='straw'):
    box((cx,cy,0),(L,W,h) if ax=='x' else (W,L,h),m or g.mud); f=(lambda a,k:(cx+a,cy+W/2+k)) if ax=='x' else (lambda a,k:(cx+W/2+k,cy+a))
    x,y=f(0,0); box((x,y,0),(.36,.05,h*.8) if ax=='x' else (.05,.36,h*.8),g.dark)
    for a in(-L*.33,L*.33): x,y=f(a,0); box((x,y,h*.45),(.2,.05,.2) if ax=='x' else (.05,.2,.2),g.dark)
    gable(g,(cx,cy),L,W,h,.7,ax,techo,.2)
    for e in(1,-1):
        t=e*L/2; q=(lambda s,z:B(cx+t,cy+s,z)) if ax=='x' else (lambda s,z:B(cx+s,cy+t,z)); mesh('timp',[q(-W/2,h),q(W/2,h),q(0,h+.6)],[(0,1,2)],m or g.mud)
def cruz(g,x,y,z,h=.5,m=None): pole((x,y,z),(x,y,z+h),.028,m or g.wood); pole((x-.13,y,z+h*.7),(x+.13,y,z+h*.7),.026,m or g.wood)
def fogata(g): fire(g,0,0,1.3); [pole((.55*math.cos(a)-.25*math.sin(a),.55*math.sin(a)+.25*math.cos(a),.06),(.55*math.cos(a)+.25*math.sin(a),.55*math.sin(a)-.25*math.cos(a),.06),.07,g.trunk) for a in(.8,2.4,4.2)]
def centro_e1(g): carpa(g,-.2,-.35,1.8,1.35,1.15); flag(g,1.0,.2,1.5,g.red); [box(p,(.3,.3,.26),g.plank) for p in((-1.0,.75,0),(-.65,.85,0),(-.85,.78,.26))]; pole((.2,1.0,0),(.2,1.0,.34),.15,g.wood,.13,12); pole((.55,1.05,0),(.55,1.05,.34),.15,g.wood,.13,12)
def centro_e2(g): E.corredor(g,0,-.35,2.5,1.05,1.0,'x','straw',6,.7); flag(g,1.35,.7,1.6,g.red); box((-1.0,1.0,0),(.34,.3,.26),g.plank)
def centro_e3(g): E.corredor(g,0,-.4,2.6,1.05,1.1,'x','tile',7,.65); box((.8,-.4,1.4),(.5,.5,1.0),g.wall); box((.8,-.14,1.95),(.22,.03,.28),g.dark); gable(g,(.8,-.4),.5,.5,2.4,.3,'x','tile',.08); flag(g,-1.35,.7,1.8,g.red)
def centro_g1(g): cone_roof(g,(-.1,-.2),1.0,.6,.75); [pole((-.1+.8*math.cos(k*.785),-.2+.8*math.sin(k*.785),0),(-.1+.8*math.cos(k*.785),-.2+.8*math.sin(k*.785),.7),.032,g.wood) for k in range(8)]; pot(g,.9,.8,.13); pot(g,.65,.95,.1); flag(g,1.1,-.3,1.3,g.gold)
def centro_g2(g): oga(g,(-.1,-.35),2.6,1.45,1.15,'x'); flag(g,1.35,.5,1.4,g.gold); pot(g,-1.0,.9,.13); pot(g,-.75,1.0,.1)
def centro_g3(g): oga(g,(-.1,-.35),2.8,1.65,1.55,'x',1.1); [(pole((x,.75,0),(x,.75,.9),.03,g.wood),[pole((x,.75,.87),(x+.13*(k-1),.75+.04*(k-1),1.17),.022,c,.004) for k,c in enumerate((g.red,g.gold,g.blue))]) for x in(-1.0,-.6,.6,1.0)]; flag(g,1.4,.55,1.7,g.gold)
def barraca_e1(g): carpa(g,-.35,-.35,1.7,1.2,1.0); espadas(g,.95,-.5); flag(g,-1.3,.5,1.2,g.red); box((.2,1.0,0),(.9,.12,.2),g.wood)
def barraca_e2(g): rancho(g,-.35,-.45,2.0,1.15,.8); espadas(g,1.1,-1.0); lanzas(g,1.15,.1); flag(g,-1.35,.5,1.4,g.red)
def barraca_e3(g): rancho(g,-.35,-.5,2.2,1.2,1.0,'x',g.wall,'tile'); espadas(g,1.15,-1.1); lanzas(g,1.15,-.2); blanco(g,-.9,.85); blanco(g,-.2,1.0); flag(g,-1.4,.4,1.7,g.red)
def barraca_g1(g): cone_roof(g,(-.35,-.35),.9,.55,.65); [pole((-.35+.7*math.cos(k*.785),-.35+.7*math.sin(k*.785),0),(-.35+.7*math.cos(k*.785),-.35+.7*math.sin(k*.785),.62),.03,g.wood) for k in range(8)]; [(pole((1.0,-.6+k*.16,0),(.95,-.6+k*.16,.42),.026,g.wood,.045)) for k in range(5)]; pole((1.0,-.7,.3),(1.0,.2,.3),.02,g.wood); flag(g,-1.2,.6,1.1,g.gold)
def barraca_g2(g): oga(g,(-.35,-.45),2.1,1.2,.95,'x'); lanzas(g,1.1,-.6); flag(g,-1.3,.55,1.3,g.gold)
def barraca_g3(g): oga(g,(-.35,-.55),2.5,1.35,1.15,'x'); lanzas(g,1.15,-.8); blanco(g,-.9,.85); blanco(g,-.2,1.0); flag(g,-1.4,.4,1.6,g.gold)
def templo_e1(g): rancho(g,-.2,-.1,1.7,1.15,.75,'y'); cruz(g,-.2,.9,1.4); cruz(g,1.0,.9,0,1.0); box((.9,-.6,0),(.4,.5,.3),g.plank); box((.9,-.6,.3),(.2,.26,.05),g.red)
def templo_e2(g):
    rancho(g,-.3,-.1,2.3,1.3,1.1,'y',g.wall,'tile'); box((-.3,1.15,0),(.95,.4,1.75),g.wall); box((-.3,1.36,1.25),(.34,.03,.34),g.dark); ball((-.3,1.36,1.4),.085,g.gold); box((-.3,1.36,0),(.36,.04,.7),g.dark); gable(g,(-.3,1.15),.95,.4,1.75,.3,'x','tile',.06); cruz(g,-.3,1.15,2.05,.42,g.gold)
    box((.95,-.6,0),(.45,.6,.32),g.plank); [box((.95,-.8+k*.16,.32),(.2,.11,.05+.02*k),[g.red,g.blue,g.gold][k]) for k in range(3)]
def templo_g1(g): oga(g,(-.3,-.05),2.0,1.25,1.15,'y'); fire(g,1.0,-.05,.8); [pole((.7,y,0),(.7,y,.75),.028,g.wood) for y in(-.8,.75)]
def casa_e(g): rancho(g,-.05,-.15,1.7,1.05,.72); pole((.95,.7,0),(.95,.7,.3),.13,g.wood,.12,12); box((-.9,.85,0),(.5,.25,.22),g.trunk)
def casa_g(g): oga(g,(-.05,-.15),1.9,1.2,.95,'x'); pot(g,.95,.7,.12); pot(g,-.95,.75,.1)
def carabela(g):
    # casco y velas de la escena "Las velas", apoyada en el agua de la orilla
    g2=dict(globals(),g=g,sc=iso.sc,V3=lambda x,y,z:(x,-y,z)); a=his.index("sail=mat("); exec(his[a:his.index("def put(d,x,y,s)")],g2); g2['nave'](0,0,.62,.45)
    for o in iso.sc.objects: o.location.z+=.18
def canoa(g): E.canoe(g,0,0,.25,2.5,.02); person(g,-.5,-.12,g.gold,.2,1.2,z=.05); person(g,.5,.12,g.red,.2,1.2,z=.05); pole((.75,.42,.1),(.55,.1,.75),.02,g.wood)
def veg(names):
    ns=dict(globals(),g=iso_g[0],sc=iso.sc,R=R); exec(src[src.index('def leaves('):src.index('bush=[')],ns); return ns
iso_g=[None]
def plantar(d,x,y,s,rot=0): o=bpy.data.objects.new('p',d); o.location=B(x,y,0); o.scale=(s,s,s); o.rotation_euler=(0,0,rot); iso.sc.collection.objects.link(o)
def cosas(g):      # 8 celdas de 160x112 con el pie en (48,88): árbol, árbol, palma, tocón, piedra, maíz, oro, venado
    iso_g[0]=g; v=veg(0); c=lambda k:((-592+160*k)/64,(592-160*k)/64)
    P=lambda k,a,b,z=0:(c(k)[0]+a+1.0,c(k)[1]+b+1.0,z)
    for k,(d,s) in enumerate(((v['trees'][0],1.2),(v['trees'][3],1.3),(v['palms'][1],1.15))): x,y,_=P(k,0,0); plantar(d,x,y,s,k)
    pole(P(3,0,0,0),P(3,0,0,.2),.13,g.trunk,.11,12); pole(P(3,0,0,.2),P(3,0,0,.205),.105,g.straw,n=12)
    for k in range(7): a=k*.9; ball(P(4,.3*math.cos(a)*(k>0),.3*math.sin(a)*(k>0),.08),(.3-.02*k,.26,.3-.025*k),g.stone,2,.7,k)
    for i in range(3):
        for j in range(3):
            x,y,_=P(5,(i-1)*.26,(j-1)*.26); h=.62
            pole((x,y,0),(x,y,h),.016,g.palm)
            for q in range(5): a=q*2.4+i+j; z=.12+q*.09; tela([(x,y,z),(x+.13*math.cos(a)-.02*math.sin(a),y+.13*math.sin(a)+.02*math.cos(a),z+.12),(x+.25*math.cos(a),y+.25*math.sin(a),z+.03),(x+.13*math.cos(a)+.02*math.sin(a),y+.13*math.sin(a)-.02*math.cos(a),z+.1)],g.palm)
            ball((x+.04,y+.03,h*.7),(.035,.035,.075),g.corn)
    for k in range(5): a=k*1.26; ball(P(6,.24*math.cos(a)*(k>0),.24*math.sin(a)*(k>0),.07),(.24-.02*k,.2,.22-.02*k),g.stone,2,.7,k+9)
    oro=mat('oro',(.95,.62,.08),rough=.3,spec=.6)
    for k in range(9): a=k*.7; ball(P(6,.2*math.cos(a),.2*math.sin(a),.16+.05*(k%3)),.05,oro,1,.3,k)
    vn=mat('venado',(.36,.19,.08),(.48,.27,.12),9); x,y,_=P(7,0,0)
    ball((x,y,.42),(.27,.13,.14),vn); ball((x+.27,y,.62),(.09,.055,.06),vn); pole((x+.2,y,.46),(x+.26,y,.62),.055,vn,.042); ball((x-.27,y,.46),.045,g.white)
    for a,b in((.17,.07),(.17,-.07),(-.17,.07),(-.17,-.07)): pole((x+a,y+b,.4),(x+a*1.05,y+b,0),.027,vn,.017)
    for s in(1,-1): pole((x+.24,y+.03*s,.67),(x+.18,y+.13*s,.85),.013,g.white,.006); pole((x+.21,y+.08*s,.76),(x+.27,y+.12*s,.86),.01,g.white,.004)
TROPA=('capitan','espadero','lancero','ballestero','colono','macanero','saqueador')
def tropas(g):     # 7 filas x (4 direcciones x 4 pasos)
    S=1.24; met=mat('acero',(.42,.44,.46),rough=.35,spec=.7); pal=mat('palido',(.56,.33,.20)); neg=mat('negro',(.03,.025,.03)); marr=mat('pano',(.30,.17,.08)); gris=mat('gris',(.20,.20,.19))
    for c,k in enumerate(TROPA):
        for d in range(4):
            for st in range(4):
                sx=(d*4+st-7.5)*48; sy=(c-3)*56+14; x=(sx/32+sy/16)/2; y=(sy/16-sx/32)/2; a=d*math.pi/2
                f=(math.cos(a),math.sin(a)); l=(-f[1],f[0]); P=lambda F,L,Z:(x+(f[0]*F+l[0]*L)*S,y+(f[1]*F+l[1]*L)*S,Z*S); w=math.sin(st*math.pi/2)*.08
                q=lambda p0,p1,r0,m,r1=None,n=8:pole(P(*p0),P(*p1),r0*S,m,None if r1 is None else r1*S,n); b=lambda p,r,m,**z:ball(P(*p),tuple(v*S for v in r) if isinstance(r,tuple) else r*S,m,**z)
                nat=k=='macanero'; pi=g.skin if nat else pal; ro={'capitan':g.red,'espadero':g.red,'lancero':g.gold,'ballestero':g.blue,'colono':g.white,'macanero':g.gold,'saqueador':neg}[k]; ca=pi if nat else {'colono':marr,'saqueador':gris}.get(k,neg)
                for sd in(1,-1):
                    q((0,.036*sd,.19),(w*sd,.036*sd,.02),.032,ca,.024); b((w*sd+.014,.036*sd,.014),(.036,.026,.02),pi if nat else marr)
                    q((0,.082*sd,.34),(-w*sd*.8+.03,.108*sd,.2),.026,pi if nat else ro,.021); b((-w*sd*.8+.03,.108*sd,.195),.022,pi)
                q((0,0,.15),(0,0,.24),.078,ro,.06,14); q((0,0,.24),(0,0,.36),.06,met if k in('capitan','espadero') else (pi if nat else ro),.076,14); q((0,0,.232),(0,0,.252),.063,marr,.063,14); b((0,0,.435),.062,pi,sub=3)
                if k!='macanero' and k!='saqueador': b((.03,0,.40),(.045,.05,.03),marr)
                if k in('capitan','espadero','lancero'): b((-.004,0,.462),(.074,.07,.05),met,sub=3); q((0,0,.452),(0,0,.458),.10,met,.10,18); q((-.06,0,.50),(.06,0,.50),.012,met)
                if k=='capitan': q((-.05,0,.50),(-.13,0,.60),.026,g.red,.012); q((-.05,0,.12),(-.035,0,.35),.115,g.red,.075,14); q((.04,.125,.2),(.16,.13,.52),.013,met,.004); q((.03,.09,.21),(.05,.16,.21),.01,g.gold)
                if k=='espadero':
                    q((.04,.125,.2),(.14,.13,.48),.013,met,.004); q((.03,.09,.21),(.05,.16,.21),.01,g.gold); p0=(.07,-.135,.25); pole(P(*p0),P(p0[0]+.022,p0[1],p0[2]),.092*S,g.red,n=20); pole(P(.09,-.135,.25),P(.10,-.135,.25),.035*S,g.gold,n=14)
                if k=='lancero': q((.05,.125,0),(.05,.125,.74),.012,g.wood); q((.05,.125,.74),(.05,.125,.84),.024,met,.002)
                if k=='ballestero': b((-.012,0,.468),(.075,.075,.035),marr); q((.06,.09,.27),(.22,.03,.29),.017,g.wood); q((.19,-.07,.285),(.21,.04,.29),.011,met); q((.21,.04,.29),(.19,.14,.285),.011,met)
                if k=='colono': q((0,0,.468),(0,0,.476),.115,g.straw,.115,18); q((0,0,.47),(0,0,.53),.06,g.straw,.045,14)
                if k=='macanero': b((-.014,0,.45),.066,g.hair,sub=3); q((0,0,.45),(0,0,.468),.068,g.gold,.068,16); [q((-.02,.035*t,.468),(-.05,.07*t,.60),.016,[g.red,g.white,g.red][t+1],.006) for t in(-1,0,1)]; q((.04,.125,.18),(.13,.13,.50),.015,g.wood,.038)
                if k=='saqueador': b((-.004,0,.455),(.068,.068,.055),g.red,sub=3); q((-.05,.02,.45),(-.12,.03,.38),.022,g.red,.008); q((.04,.125,.2),(.15,.13,.42),.014,met,.02); b((.05,0,.405),(.02,.05,.022),neg)
ALL={k:v for k,v in globals().items() if k.split('_')[0] in('centro','barraca','templo','casa') and callable(v)}; ALL.update(fogata=fogata,carabela=carabela,canoa=canoa,cosas=cosas,tropas=tropas,muro2_fondo=0,muro2_frente=0)
if __name__=='__main__':
    out=sys.argv[1]; names=sys.argv[2:] or list(ALL)
    for n in names:
        iso.reset(); R.seed(3); g=mats()
        if n.startswith('muro2'): g.wood=g.plank=mat('muro',(.38,.34,.28),(.56,.51,.43),3,bump=.7); E.muro(g,n.endswith('frente'))
        else: ALL[n](g)
        catcher(); light()
        if n.startswith('muro2'): camera(864,480,dy=-10)
        elif n=='cosas': camera(1280,112,scale=2.5)
        elif n=='tropas': camera(768,392,scale=3)
        elif n=='carabela': camera(300,280,dy=70,scale=2.5)
        else: camera(256,224,dy=32,scale=3)
        render(f'{out}/{n}.png',40); print('LISTO',n,flush=True)
