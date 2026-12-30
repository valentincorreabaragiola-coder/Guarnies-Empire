# Los jefes del Duelo de jefes: figuras grandes, de costado, con sus poses de pelea.
# uso: python3 duelo.py arac|irala SALIDA_DIR [escala] [muestras]     (una imagen de 380x270 1x por pose; los pies en 150,248)
import sys, os, math; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import iso; from iso import *
quien,out=sys.argv[1:3]; esc=float(sys.argv[3]) if len(sys.argv)>3 else 2; ms=int(sys.argv[4]) if len(sys.argv)>4 else 40
solo=sys.argv[5].split(',') if len(sys.argv)>5 else None
YAW=math.radians(24)
# Cada pose: cadera (adelante, alto), inclinación del torso, pie de cerca, pie de lejos, mano de cerca (F,Z), mano de lejos, ángulo del arma, cabeza
P_={
 'q1':dict(h=(0,.86),t=.10,pn=(-.26,0),pf=(.27,0),mn=(.30,1.20),mf=(.42,1.06),a=1.05),
 'q2':dict(h=(.01,.83),t=.13,pn=(-.26,0),pf=(.27,0),mn=(.31,1.15),mf=(.43,1.02),a=1.0),
 'avi':dict(h=(-.10,.84),t=-.16,pn=(-.36,0),pf=(.24,.05),mn=(-.34,1.58),mf=(.36,1.16),a=2.62),
 'gol':dict(h=(.20,.76),t=.42,pn=(-.38,0),pf=(.52,0),mn=(.84,1.10),mf=(-.05,1.02),a=-.10),
 'gol2':dict(h=(.16,.78),t=.30,pn=(-.36,0),pf=(.46,0),mn=(.74,1.42),mf=(.05,1.0),a=.85),
 'esq':dict(h=(-.34,.66),t=-.38,pn=(-.62,0),pf=(.12,0),mn=(-.22,1.0),mf=(-.02,1.16),a=1.5),
 'rec':dict(h=(-.16,.80),t=-.34,pn=(-.40,0),pf=(.20,.03),mn=(-.12,1.32),mf=(.16,1.36),a=2.0,cab=-.3),
 'car':dict(h=(-.08,.74),t=.05,pn=(-.42,0),pf=(.32,0),mn=(-.16,1.24),mf=(.60,1.30),a=.35),
 'esp':dict(h=(.24,.66),t=.55,pn=(-.55,0),pf=(.62,0),mn=(1.00,1.12),mf=(-.32,1.14),a=.02),
 'rod':dict(h=(-.04,.50),t=.42,pn=(-.42,.05),pf=(.26,0),mn=(.36,.56),mf=(.16,.56),a=-.42,cab=.45,kn=1),
 'vic':dict(h=(0,.90),t=-.04,pn=(-.17,0),pf=(.17,0),mn=(.40,1.66),mf=(.20,.98),a=1.0,cab=-.12)}
if quien=='arac':      # el especial es el arco: tensa y suelta
    P_['car'].update(mf=(.66,1.36),mn=(-.06,1.38),arco=1); P_['esp'].update(h=(.02,.78),t=.10,pn=(-.38,0),pf=(.34,0),mf=(.68,1.40),mn=(-.26,1.44),arco=2)
g=None
def ik(a,b,l1,l2,s):
    """articulación del medio: a y b en (F,L,Z)"""
    d=[b[i]-a[i] for i in range(3)]; D=max(.001,math.sqrt(sum(v*v for v in d))); D2=min(D,l1+l2-.003); k=D2/D; b=tuple(a[i]+d[i]*k for i in range(3)); d=[v*k for v in d]
    x=(l1*l1-l2*l2+D2*D2)/(2*D2); h=math.sqrt(max(0,l1*l1-x*x)); u=[v/D2 for v in d]; n=(-u[2]*s,0,u[0]*s); m=math.hypot(n[0],n[2]) or 1
    return tuple(a[i]+u[i]*x+n[i]/m*h for i in range(3)),b
def figura(p):
    A=YAW; f=(math.cos(A),math.sin(A)); l=(-f[1],f[0]); W=lambda q:(f[0]*q[0]+l[0]*q[1],f[1]*q[0]+l[1]*q[1],q[2])
    tubo=lambda a,b,r,m,r2=None,n=20: pole(W(a),W(b),r,m,r2,n); bola=lambda c,r,m,sub=3: ball(W(c),r,m,sub=sub)
    def miembro(a,b,r1,r2,m,bul=1.12):      # carne: el medio un poco más ancho
        c=tuple((a[i]*.62+b[i]*.38) for i in range(3)); tubo(a,c,r1,m,r1*bul); tubo(c,b,r1*bul,m,r2); bola(a,r1,m); bola(b,r2,m)
    H=(p['h'][0],0,p['h'][1]); t=p['t']; e=lambda s,L=0,k=0:(H[0]+math.sin(t)*s+math.cos(t)*k,L,H[2]+math.cos(t)*s-math.sin(t)*k)   # punto del torso: s hacia arriba, k hacia adelante
    ind=quien=='arac'; piel=g.skin if ind else blanca; manga=piel if ind else tela; pan=piel if ind else calza
    # piernas
    for sd,pie in ((1,p['pn']),(-1,p['pf'])):
        c=(H[0],.095*sd,H[2]-.02); T=(pie[0],.13*sd,pie[1]+.075); r,T=ik(c,T,.43,.42,1)
        if p.get('kn') and sd==1: r=(.02,.13,.07); T=(-.40,.13,.08)
        miembro(c,r,.092,.066,pan); miembro(r,T,.064,.040,pan if not ind else piel,1.18)
        toe=(T[0]+.13,T[1],T[2]-.045) if not(p.get('kn') and sd==1) else (T[0]-.05,T[1],T[2]-.05)
        if ind: miembro((T[0]-.03,T[1],T[2]-.03),toe,.042,.034,piel,1); tubo(tuple(r[i]*.80+T[i]*.20 for i in range(3)),tuple(r[i]*.70+T[i]*.30 for i in range(3)),.079,g.red,.080)
        else: miembro((T[0]-.03,T[1],T[2]-.03),toe,.050,.040,bota,1); tubo(T,(T[0]+(r[0]-T[0])*.45,T[1],T[2]+(r[2]-T[2])*.45),.056,bota,.078)
    # torso
    tubo(e(-.06),e(.12),.135,g.red if ind else calza,.128); tubo(e(.10),e(.30),.125,piel if ind else acero,.165,24); tubo(e(.30),e(.47),.165,piel if ind else acero,.150,24)
    ball(W(e(.47)),(.150,.175,.10),piel if ind else acero,sub=3)
    tubo(e(.50),e(.60),.062,piel,.056)
    if ind:
        for i in range(16):      # taparrabo de flecos
            a=i/16*2*math.pi; ca,sa=math.cos(a),math.sin(a); tubo(e(.02,.13*sa,.13*ca),(e(.02)[0]+.165*ca,.165*sa,H[2]-.24+.03*(i%2)),.030,g.red if i%2 else rojo2,.016,8)
        tubo(e(.03),e(.075),.142,g.gold,.142,24)
        for z in (.22,.27): tubo(e(z),e(z+.018),.158+(z-.22)*.12,urucu,.160+(z-.22)*.12,24)      # pintura de urucú
        for i in range(11):     # collar de colmillos
            a=(i/10-.5)*2.5; q=e(.485-.075*math.cos(a),.135*math.sin(a),.135*math.cos(a)); tubo(q,(q[0]+.02,q[1],q[2]-.055),.013,hueso,.003,6)
        tubo(e(.10,-.05,-.14),e(.47,.10,-.17),.050,cuero,.055,14)       # aljaba
        for i in range(4): tubo(e(.46,.08+.02*i,-.17),e(.60,.09+.03*i,-.19),.007,g.wood,None,6); tubo(e(.55,.088+.028*i,-.185),e(.62,.094+.031*i,-.195),.016,[g.red,g.white][i%2],.008,6)
    else:
        for i in range(12):      # gregüescos acuchillados
            a=i/12*2*math.pi; ca,sa=math.cos(a),math.sin(a); tubo(e(.04,.11*sa,.11*ca),(e(0)[0]+.15*ca,.17*sa,H[2]-.20),.050,g.red if i%2 else g.gold,.044,10)
        tubo(e(.05),e(.09),.142,cuero,.142,24); tubo(e(.09),e(.11),.150,oroM,.150,24)
        tubo(e(.12,0,.012),e(.46,0,.020),.150,acero,.156,24)
        for sd in(1,-1): tubo(e(.40,.10*sd,.13),e(.16,.05*sd,.155),.008,oroM,None,6)
        for i in range(10):      # gorguera
            a=i/10*2*math.pi; bola(e(.555,.075*math.sin(a),.075*math.cos(a)),.032,g.white,2)
    # cabeza
    cb=t*.35+p.get('cab',0); N=e(.60); K=lambda F,L,Z:(N[0]+math.cos(cb)*F+math.sin(cb)*Z,L,N[2]+math.cos(cb)*Z-math.sin(cb)*F)
    ball(W(K(.015,0,.115)),(.108,.100,.130),piel,sub=3); bola(K(.050,0,.045),.066,piel); bola(K(.122,0,.095),.024,piel,2); bola(K(.0,.100,.100),.024,piel,2)
    for sd in(1,-1): bola(K(.104,.046*sd,.130),.0165,g.white,2); bola(K(.117,.047*sd,.130),.010,g.dark,2); tubo(K(.100,.022*sd,.165),K(.092,.075*sd,.158),.0085,g.hair,None,6)
    if p.get('cab',0)<-.2 or p is P_['gol'] or p is P_['vic']: bola(K(.112,0,.040),.021,g.dark,2)
    else: tubo(K(.112,.028,.046),K(.112,-.028,.046),.0065,boca,None,6)
    if ind:
        ball(W(K(-.030,0,.150)),(.118,.112,.120),g.hair,sub=3)
        for i in range(6): tubo(K(-.085,-.07+.028*i,.12),K(-.115,-.08+.032*i,-.12),.030,g.hair,.014,8)
        tubo(K(0,0,.170),K(0,0,.205),.119,g.red,.119,24)
        for i in range(9):
            a=(i/8-.5)*2.5; tubo(K(-.02,.10*math.sin(a),.20),K(-.10-.04*math.cos(a),.28*math.sin(a),.20+.27*math.cos(a*.75)),.026,[g.red,g.gold,turq,g.white][i%4],.008,8)
        for sd in(1,-1): tubo(K(.085,.075*sd,.098),K(.115,.040*sd,.090),.0075,urucu,None,6); tubo(K(.085,.075*sd,.076),K(.115,.040*sd,.070),.0075,urucu,None,6)
        bola(K(.0,.115,.065),.018,g.gold,2)
    else:
        ball(W(K(.060,0,.018)),(.070,.070,.075),barba,sub=3); tubo(K(.112,0,.066),K(.108,.058,.046),.014,barba,.006,8); tubo(K(.112,0,.066),K(.108,-.058,.046),.014,barba,.006,8)
        bola(K(-.04,0,.10),.104,barba); ball(W(K(-.005,0,.185)),(.132,.122,.120),acero,sub=3)      # morrión: copa, cresta y ala
        for i in range(12):
            a=i/12*math.pi; b=(i+1)/12*math.pi; tubo(K(.150*math.cos(a)-.005,0,.185+.175*math.sin(a)),K(.150*math.cos(b)-.005,0,.185+.175*math.sin(b)),.020,acero,None,8)
        for i in range(24):
            a=i/24*2*math.pi; b=(i+1)/24*2*math.pi; al=lambda a:K(.225*math.cos(a),.150*math.sin(a),.172+.055*math.cos(a)**2); tubo(al(a),al(b),.024,acero,None,8); tubo(K(.13*math.cos(a),.12*math.sin(a),.178),al(a),.020,acero,None,6)
        for i in range(5): tubo(K(-.10,.05,.24),K(-.26-.03*i,.05+.015*i,.42-.055*i),.028,g.red,.010,8)
    # brazos: el de lejos primero
    def brazo(sd,mano):
        S=e(.445,.185*sd); M=(mano[0],(.20 if sd>0 else -.13),mano[1]); c,M=ik(S,M,.31,.30,-1 if True else 1)
        miembro(S,c,.066,.050,manga); miembro(c,M,.049,.036,piel if ind else tela,1.12); bola(M,.050,piel if ind else cuero)
        if ind: k=.82; q=tuple(c[i]*(1-k)+M[i]*k for i in range(3)); q2=tuple(c[i]*.05+M[i]*.95 for i in range(3)); tubo(q,q2,.047,g.gold,.045); q=tuple(S[i]*.45+c[i]*.55 for i in range(3)); q2=tuple(S[i]*.35+c[i]*.65 for i in range(3)); tubo(q,q2,.076,g.red,.074)
        else:
            bola((S[0],S[1],S[2]+.015),.098,acero); tubo(S,tuple(S[i]*.55+c[i]*.45 for i in range(3)),.088,acero,.070)
            q=tuple(c[i]*.35+M[i]*.65 for i in range(3)); tubo(q,M,.056,cuero,.050)
        return M
    MF=brazo(-1,p['mf']); MN=brazo(1,p['mn'])
    a=p['a']; d=(math.cos(a),0,math.sin(a)); V=lambda M,s,dx=0:(M[0]+d[0]*s-d[2]*dx,M[1]+.01,M[2]+d[2]*s+d[0]*dx)
    if ind:
        def arco(M,ti,ang=0):
            pt=[(M[0]+.17*math.cos(u)-.12,M[1],M[2]+.56*math.sin(u)/math.sin(1.35)) for u in (-1.35,-1,-.6,-.2,.2,.6,1,1.35)]
            for u,v in zip(pt,pt[1:]): tubo(u,v,.019,g.wood,None,10)
            for k in(3,): tubo(pt[3],pt[4],.027,g.red,None,10)
            for x in(pt[0],pt[-1]): tubo(x,ti,.0045,g.white,None,6)
        if p.get('arco')==1:
            arco(MF,MN); tubo(MN,(MF[0]+.20,MF[1]*.5+MN[1]*.5,MF[2]),.010,g.wood); 
            q=(MF[0]+.20,MF[1]*.5+MN[1]*.5,MF[2]); tubo(q,(q[0]+.09,q[1],q[2]),.026,g.stone,.002,8)
        elif p.get('arco')==2: arco(MF,(MF[0]-.12,MF[1],MF[2]))
        else:
            arco(MF,(MF[0]-.10,MF[1],MF[2])) if p is not P_['rod'] else None
            tubo(V(MN,-.10),V(MN,.42),.021,macana,.030); tubo(V(MN,.42),V(MN,.62),.030,macana,.070,16); bola(V(MN,.63),.074,macana)      # macana
            for s in(.02,.10,.18): tubo(V(MN,s),V(MN,s+.025),.030,g.red,None,10)
            for i in range(6): u=i/6*2*math.pi; q=V(MN,.61); tubo(q,(q[0]+.10*math.cos(u),q[1]+.03,q[2]+.10*math.sin(u)),.016,hueso,.002,6)
    else:
        tubo(V(MN,-.16),V(MN,.02),.018,cuero); bola(V(MN,-.18),.032,oroM,2); tubo(V(MN,.05,-.12),V(MN,.05,.12),.015,oroM,None,10)
        for i in range(8):
            u=i/8*2*math.pi; v=(i+1)/8*2*math.pi; r=.075; q=lambda u:(V(MN,.07,r*math.cos(u))[0],MN[1]+r*math.sin(u),V(MN,.07,r*math.cos(u))[2]); tubo(q(u),q(v),.010,oroM,None,6)
        tubo(V(MN,.06),V(MN,.80),.026,hoja,.018,4); tubo(V(MN,.80),V(MN,.94),.018,hoja,.001,4)
        if p is not P_['rod']:      # rodela en el brazo de lejos
            n=(.96,.28); R_=.235; c=(MF[0]+.05,MF[1]-.02,MF[2]); a0=(c[0],c[1],c[2]); a1=(c[0]+.035,c[1]+.012,c[2]); tubo(a0,a1,R_,g.red,R_*.97,32); tubo(a1,(a1[0]+.02,a1[1]+.007,a1[2]),R_*1.02,oroM,R_*.98,32); tubo((a1[0]+.02,a1[1]+.007,a1[2]),(a1[0]+.032,a1[1]+.011,a1[2]),R_*.86,g.red,R_*.80,32); bola((a1[0]+.04,a1[1]+.014,a1[2]),.06,oroM)
def camara():
    cd=bpy.data.cameras.new('c'); cam=bpy.data.objects.new('c',cd); iso.sc.collection.objects.link(cam); iso.sc.camera=cam; cd.type='ORTHO'; cd.ortho_scale=380/112; cd.clip_end=100
    el=math.radians(7); back=Vector((0,-math.cos(el),math.sin(el))); q=back.to_track_quat('Z','Y'); cam.rotation_euler=q.to_euler()
    cam.location=back*30+q@Vector(((190-150)/112,(248-135)/112,0)); iso.sc.render.resolution_x=int(380*esc); iso.sc.render.resolution_y=int(270*esc)
os.makedirs(out,exist_ok=True)
for n,p in P_.items():
    if solo and n not in solo: continue
    iso.reset(); g=mats()
    cuero=mat('cuero',(.24,.13,.06),(.36,.21,.11),9); urucu=mat('urucu',(.45,.04,.015)); rojo2=mat('rojo2',(.72,.17,.04)); hueso=mat('hueso',(.80,.72,.55)); turq=mat('turquesa',(.03,.34,.30)); macana=mat('macana',(.10,.045,.02),(.17,.08,.035),6)
    blanca=mat('clara',(.62,.34,.20)); tela=mat('tela',(.55,.42,.20),(.62,.48,.24),4); calza=mat('calza',(.10,.075,.06)); bota=mat('bota',(.13,.065,.03)); acero=mat('acero',(.44,.47,.52),rough=.38,spec=.8); oroM=mat('oroM',(.72,.42,.08),rough=.45,spec=.7); hoja=mat('hoja',(.72,.76,.80),rough=.3,spec=.8); barba=mat('barba',(.11,.05,.02)); boca=mat('boca',(.20,.05,.03))
    figura(p); light(); camara(); render(os.path.join(out,'%s-%s.png'%(quien,n)),ms); print('LISTO',quien,n)
