# Los ocho personajes de One Life: 8 filas x (4 direcciones x 4 pasos), celdas de 48x56 con los pies en (24,42).
# uso: python3 personajes.py SALIDA.png [escala] [muestras]
import sys, os, math; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import iso; from iso import *
out=sys.argv[1]; esc=float(sys.argv[2]) if len(sys.argv)>2 else 3; ms=int(sys.argv[3]) if len(sys.argv)>3 else 64
iso.reset(); sc=iso.sc; g=mats(); S=1.28
verde=mat('verde',(.07,.17,.05)); lila=mat('lila',(.22,.06,.26)); cuero=mat('cuero',(.24,.13,.06),(.38,.23,.12),14); jag=mat('jaguar',(.03,.015,.005),(.62,.36,.10),26); turq=mat('turquesa',(.03,.32,.26)); pint=mat('urucu',(.42,.05,.02))
ropa=dict(gue=g.red,arq=g.gold,paj=g.white,art=cuero,cza=verde,com=g.blue,agr=g.white,nob=lila)
def figura(k,x,y,a,step):
    f=(math.cos(a),math.sin(a)); l=(-f[1],f[0]); P=lambda F,L,Z:(x+(f[0]*F+l[0]*L)*S,y+(f[1]*F+l[1]*L)*S,Z*S); c=ropa[k]; w=math.sin(step*math.pi/2)*.08
    q=lambda p0,p1,r0,m,r1=None,n=8: pole(P(*p0),P(*p1),r0*S,m,None if r1 is None else r1*S,n); b=lambda p,r,m,**z: ball(P(*p),tuple(v*S for v in r) if isinstance(r,tuple) else r*S,m,**z)
    for sd in (1,-1):                      # piernas y brazos
        q((0,.036*sd,.18),(w*sd,.036*sd,.01),.028,g.skin,.021); b((w*sd+.012,.036*sd,.012),.024,g.skin)
        q((0,.08*sd,.335),(-w*sd*.9+.03,.105*sd,.2),.021,g.skin,.018); b((-w*sd*.9+.03,.105*sd,.195),.021,g.skin)
        if k=='gue': q((0,.081*sd,.30),(-w*sd*.25+.008,.089*sd,.27),.024,g.red)
    largo=k in('arq','agr','paj','nob')
    q((0,0,.07 if largo else .13),(0,0,.24),.085 if largo else .075,c,.058,14); q((0,0,.24),(0,0,.355),.056,c if largo or k=='com' else g.skin,.072,14)
    q((0,0,.232),(0,0,.25),.061,g.gold if k!='arq' else g.red,.061,14); b((0,0,.352),.045,g.skin)
    b((0,0,.43),.062,g.skin,sub=3); b((-.014,0,.446),.066,g.hair,sub=3)
    if k in('arq','agr'):                  # trenza
        for i in range(5): b((-.07-.006*i,0,.42-.035*i),.024-.002*i,g.hair)
    def vincha(m): q((0,0,.448),(0,0,.466),.0675,m,.0675,16)
    def plumas(n,h,ms,ab=1.2,x0=-.02):
        for i in range(n):
            t=(i/(n-1)-.5)*2*ab if n>1 else 0; q((x0,.05*math.sin(t),.468),(x0-.035,(.05+h*.75)*math.sin(t),.468+h*math.cos(t*.8)),.017,ms[i%len(ms)],.006,6)
    m1=(.03,.125,.2)
    if k=='gue':
        vincha(g.red); plumas(3,.12,[g.red,g.gold,g.red],.5); q((0,0,.27),(0,0,.285),.068,pint,.068,14)
        q((.05,.125,.02),(.05,.125,.7),.012,g.wood); q((.05,.125,.7),(.05,.125,.79),.024,g.stone,.002)
        p0=(.07,-.135,.25); pole(P(*p0),P(p0[0]+.022,p0[1]-.004,p0[2]),.095*S,cuero,n=20); pole(P(p0[0]+.02,p0[1],p0[2]),P(p0[0]+.03,p0[1],p0[2]),.035*S,g.gold,n=14)
    if k=='arq':
        vincha(g.red); plumas(1,.10,[g.white]); T=(-1.4,-.7,0,.7,1.4); pts=[(.05+.07*math.cos(t),.14,.27+.24*math.sin(t)) for t in T]
        for u,v in zip(pts,pts[1:]): q(u,v,.011,g.wood)
        q(pts[0],pts[-1],.003,g.white); q((-.08,.05,.22),(-.10,-.05,.42),.03,cuero,.034)
        for i in range(3): q((-.10+.012*i,-.05,.42),(-.105+.014*i,-.065,.49),.006,g.red)
    if k=='paj':
        vincha(turq); plumas(9,.17,[g.red,g.gold,turq,g.white],1.35); q((-.05,0,.12),(-.03,0,.35),.115,g.white,.075,14)
        for i in range(9): t=2.0+i*.285; q((.105*math.cos(t)-.04,.105*math.sin(t),.125),(.09*math.cos(t)-.045,.09*math.sin(t),.2),.016,[g.red,g.gold,turq][i%3],.01,6)
        q(m1,(.07,.14,.30),.01,g.wood); b((.08,.145,.34),.04,g.gold); q((-.0,-.125,0),(0,-.125,.55),.011,g.wood); b((0,-.125,.56),.022,g.red)
    if k=='art':
        vincha(g.straw); box(P(.062,0,.15),(.02,.10*S,.17*S) if abs(f[0])>.5 else (.10*S,.02,.17*S),g.straw); q((.03,.125,.16),(.11,.13,.36),.012,g.wood); b((.12,.13,.36),(.05,.026,.03),g.stone)
    if k=='cza':
        plumas(1,.09,[turq]); vincha(cuero); q((-.045,0,.17),(-.025,0,.35),.085,jag,.075,14); b((-.03,0,.485),(.055,.055,.03),jag)
        for sd in(1,-1): b((-.03,.045*sd,.51),.017,jag)
        q((.05,.125,.0),(.05,.125,.62),.011,g.wood); q((.05,.125,.62),(.05,.125,.69),.02,g.white,.002)
    if k=='com':
        vincha(g.straw); q((-.115,0,.17),(-.125,0,.42),.075,g.straw,.095,14); b((-.13,.03,.44),.05,g.clay); b((-.12,-.05,.44),.045,g.red); b((-.15,-.01,.46),.04,g.gold); q((.05,-.125,0),(.05,-.125,.42),.011,g.wood)
    if k=='agr':
        q((0,0,.505),(0,0,.575),.06,g.straw,.10,16)
        for i in range(6): b((.055*math.cos(i*1.05),.055*math.sin(i*1.05),.585),.03,[g.corn,g.corn,g.palm][i%3])
        q((.05,.125,0),(.05,.125,.46),.012,g.wood); q((0,0,.10),(0,0,.12),.084,g.red,.083,14)
    if k=='nob':
        vincha(g.gold); plumas(7,.13,[turq,g.red,turq,g.gold],1.1); q((-.035,0,.08),(-.02,0,.35),.112,g.red,.078,16); q((0,0,.33),(0,0,.345),.074,g.gold,.07,16); b((.075,0,.31),.02,turq); q((.06,.125,0),(.06,.125,.5),.012,g.gold); b((.06,.125,.51),.024,g.red)
for c,k in enumerate(('gue','arq','paj','art','cza','com','agr','nob')):
    for d in range(4):
        for s in range(4):
            sx=(d*4+s-7.5)*48; sy=(c-3.5)*56+14; figura(k,(sx/32+sy/16)/2,(sy/16-sx/32)/2,d*math.pi/2,s)
catcher(); light(); camera(768,448,scale=esc); render(out,ms)
