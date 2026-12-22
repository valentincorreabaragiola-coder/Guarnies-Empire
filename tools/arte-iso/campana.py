# Figuras de la Campaña: jinetes, cañones y soldados de 1516, 1641 y 1811. Render limpio con filo oscuro fino.
# uso: python3 campana.py SALIDA siglo16|siglo19 [escala] [muestras]
# Cada hoja: 16 columnas (4 direcciones x 4 pasos), una fila por tipo; celda de 80x76 con el pie en (40,54).
import sys, os, math; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import iso; from iso import *
CW,CH,PX,PY=80,76,40,54; S=1.24
HOJAS={'siglo16':('jinete','canon','bandeirante'),
 'siglo19':('artigas','gaucho','charrua','blandengue','misionero','liberto','realista','dragon','portugues','jinetepor','canon')}
def hoja(g,filas):
    met=mat('acero',(.42,.44,.46),rough=.35,spec=.7); pal=mat('palido',(.56,.33,.20)); neg=mat('negro',(.03,.025,.03)); marr=mat('pano',(.30,.17,.08)); gris=mat('gris',(.20,.20,.19)); osc=mat('piel2',(.10,.05,.03))
    azul=mat('azulo',(.03,.07,.20)); verde=mat('verdeo',(.04,.13,.07)); blan=mat('blanco',(.86,.84,.78)); cel=mat('celeste',(.25,.48,.70)); crin=mat('crin',(.03,.02,.015)); bronce=mat('bronce',(.52,.33,.10),rough=.35,spec=.7); poncho=mat('poncho',(.42,.10,.05)); vinc=mat('quillango',(.40,.26,.13),(.55,.38,.2),6); beige=mat('beige',(.62,.52,.36))
    pelo={'jinete':((.10,.05,.03),(.17,.09,.05)),'artigas':((.62,.58,.52),(.78,.75,.70)),'gaucho':((.34,.16,.06),(.46,.24,.10)),'charrua':((.30,.17,.09),(.72,.62,.50)),'blandengue':((.22,.10,.05),(.32,.16,.08)),'dragon':((.05,.035,.03),(.11,.07,.05)),'jinetepor':((.40,.26,.13),(.54,.37,.20))}
    for c,k in enumerate(filas):
        cab=mat('caballo_'+k,*pelo[k],5 if k!='charrua' else 3) if k in pelo else None
        for d in range(4):
            for st in range(4):
                sx=(d*4+st-7.5)*CW; sy=(c-(len(filas)-1)/2)*CH+PY-CH/2; x=(sx/32+sy/16)/2; y=(sy/16-sx/32)/2; a=d*math.pi/2
                f=(math.cos(a),math.sin(a)); l=(-f[1],f[0]); P=lambda F,L,Z:(x+(f[0]*F+l[0]*L)*S,y+(f[1]*F+l[1]*L)*S,Z*S)
                q=lambda p0,p1,r0,m,r1=None,n=8:pole(P(*p0),P(*p1),r0*S,m,None if r1 is None else r1*S,n)
                def b(p,r,m,sub=2):      # elipsoide orientado según la figura
                    r=r if isinstance(r,tuple) else (r,r,r); rr=(r[0],r[1],r[2]) if d%2==0 else (r[1],r[0],r[2]); return ball(P(*p),tuple(v*S for v in rr),m,sub)
                w=math.sin(st*math.pi/2)*.08
                if k=='canon':
                    F0=-.02
                    for sd in(1,-1):
                        cx=(F0,.13*sd,.12); p0=P(F0,.115*sd,.12); p1=P(F0,.145*sd,.12); pole(p0,p1,.12*S,g.wood,n=18); pole(P(F0,.105*sd,.12),P(F0,.155*sd,.12),.03*S,met,n=10)
                    q((F0,0,.12),(-.34,0,.03),.028,g.wood,.022); q((F0-.10,0,.165),(.27,0,.215),.05,bronce,.036,14); b((F0-.12,0,.163),.045,bronce); q((.25,0,.212),(.28,0,.216),.043,bronce,.043,14)
                    gente=((-.20,.20,azul if len(filas)>4 else g.red),(-.26,-.21,marr))
                    for i,(u,v,ro) in enumerate(gente):
                        ww=w*(1 if i else -1)
                        for sd in(1,-1): q((u,v+.032*sd,.18),(u+ww*sd,v+.032*sd,.02),.03,neg,.022); q((u,v+.075*sd,.33),(u+.09,v+.06*sd,.22),.024,ro,.02)
                        q((u,v,.15),(u,v,.24),.07,ro,.056,12); q((u,v,.24),(u,v,.35),.056,ro,.07,12); b((u,v,.42),.057,pal)
                        if len(filas)>4: q((u,v,.45),(u,v,.54),.055,neg,.05,12)
                        else: q((u,v,.445),(u,v,.452),.095,met,.095,16); b((u,v,.455),(.065,.06,.045),met)
                    q((-.2,.13,.05),(-.12,.13,.55),.011,g.wood); continue
                monta=cab is not None; base=.30 if monta else 0
                if monta:
                    gal=[(.09,.02),(.02,.09),(-.09,-.02),(-.02,-.09)][st]; alza=.012*(st%2)
                    b((0,0,.30+alza),(.215,.092,.10),cab,3); b((.13,0,.315+alza),(.10,.088,.105),cab,3); b((-.14,0,.315+alza),(.105,.092,.105),cab,3)
                    q((.17,0,.34+alza),(.29,0,.50+alza),.07,cab,.042,10); q((.28,0,.51+alza),(.385,0,.435+alza),.044,cab,.028,10); b((.285,0,.50+alza),(.05,.04,.045),cab)
                    for sd in(1,-1): q((.265,.022*sd,.53+alza),(.262,.028*sd,.575+alza),.013,cab,.003)
                    q((.13,0,.42+alza),(.255,0,.54+alza),.022,crin,.018); q((-.235,0,.35+alza),(-.30,0,.17),.026,crin,.012)
                    for (fx,sd,t) in((.14,1,gal[0]),(.14,-1,gal[1]),(-.16,1,gal[1]*-1),(-.16,-1,gal[0]*-1)):
                        q((fx,.05*sd,.26+alza),(fx+t*.45,.05*sd,.135),.034,cab,.021); q((fx+t*.45,.05*sd,.135),(fx+t*.75-.02,.05*sd,.02),.02,cab,.015); q((fx+t*.75-.02,.05*sd,.028),(fx+t*.75-.015,.05*sd,.0),.02,crin,.024)
                    sil={'charrua':vinc,'artigas':azul,'gaucho':beige}.get(k,marr); b((-.02,0,.375+alza),(.10,.10,.045),sil)
                    base=.255+alza
                Z=lambda v:v+base
                ro={'jinete':g.red,'bandeirante':beige,'artigas':azul,'gaucho':poncho,'charrua':vinc,'blandengue':azul,'misionero':blan,'liberto':cel,'realista':blan,'dragon':azul,'portugues':azul,'jinetepor':verde}[k]
                pi={'charrua':g.skin,'misionero':g.skin,'liberto':osc,'gaucho':g.skin}.get(k,pal); ca={'charrua':pi,'misionero':blan,'gaucho':blan,'bandeirante':marr,'realista':azul,'liberto':blan,'portugues':blan,'jinete':neg}.get(k,neg)
                bota=pi if k in('charrua','misionero') else neg if k not in('bandeirante','gaucho') else marr
                for sd in(1,-1):
                    if monta: q((-.02,.05*sd,Z(.17)),(.045,.115*sd,Z(.04)),.036,ca,.028); q((.045,.115*sd,Z(.05)),(.02,.12*sd,Z(-.10)),.027,bota,.021); b((.045,.12*sd,Z(-.105)),(.036,.02,.016),bota)
                    else: q((0,.036*sd,.19),(w*sd,.036*sd,.02),.032,ca,.024); b((w*sd+.014,.036*sd,.014),(.036,.026,.02),bota)
                    man=(.10,.10*sd,.24) if monta else (-w*sd*.8+.03,.108*sd,.2)
                    q((0,.082*sd,Z(.34)),(man[0],man[1],Z(man[2]-(.02 if monta else 0))),.026,pi if k=='charrua' else ro,.021); b((man[0],man[1],Z(man[2]-(.02 if monta else 0)-.005)),.022,pi)
                q((0,0,Z(.15)),(0,0,Z(.24)),.078,ro,.06,14); q((0,0,Z(.24)),(0,0,Z(.36)),.06,ro if k!='charrua' else pi,.076,14); q((0,0,Z(.232)),(0,0,Z(.252)),.063,marr if k not in('artigas','blandengue') else g.red,.063,14); b((0,0,Z(.435)),.062,pi,3)
                lanza=lambda r,m,h=.80,ban=None:(q((.09,r,Z(.02)),(.03,r,Z(h)),.012,g.wood),q((.03,r,Z(h)),(.022,r,Z(h+.10)),.022,met,.002),ban and box(P(-.045,r,Z(h-.07)),((.13*S,.012*S,.075*S) if d%2==0 else (.012*S,.13*S,.075*S)),ban))
                fusil=lambda s_=1:(q((.075,.10,Z(.17)),(-.02,.095,Z(.62)),.014,g.wood,.009),q((.0,.095,Z(.52)),(-.035,.094,Z(.72)),.007,met,.003))
                cruce=lambda m:(q((.052,-.05,Z(.25)),(.058,.055,Z(.355)),.011,m),q((-.052,-.05,Z(.25)),(-.058,.055,Z(.355)),.011,m))
                galera=lambda m,pl=None:(q((0,0,Z(.462)),(0,0,Z(.555)),.058,m,.062,14),q((.03,0,Z(.462)),(.075,0,Z(.455)),.045,m,.03,10),pl and q((.045,0,Z(.55)),(.04,0,Z(.64)),.014,pl,.01))
                chamb=lambda m,r=.115:(q((0,0,Z(.468)),(0,0,Z(.476)),r,m,r,18),q((0,0,Z(.47)),(0,0,Z(.53)),.06,m,.05,14))
                if k=='jinete': b((-.004,0,Z(.462)),(.074,.07,.05),met,3); q((0,0,Z(.452)),(0,0,Z(.458)),.10,met,.10,18); q((0,0,Z(.25)),(0,0,Z(.362)),.064,met,.08,14); lanza(.125,g.red,.70,g.red); q((-.05,0,Z(.51)),(-.12,0,Z(.58)),.022,g.red,.01)
                if k=='bandeirante': chamb(marr,.125); b((.03,0,Z(.395)),(.045,.05,.035),neg); fusil(); cruce(marr); q((-.07,-.02,Z(.2)),(-.09,-.02,Z(.33)),.045,marr,.05,10)
                if k=='artigas':        # casaca azul con vivos rojos, sombrero y sable en alto
                    q((.0,0,Z(.365)),(.0,0,Z(.385)),.058,g.red,.05,12); chamb(neg,.10); q((0,.055,Z(.478)),(0,-.055,Z(.478)),.02,neg); b((.05,0,Z(.50)),(.012,.018,.018),cel); q((.10,-.10,Z(.24)),(.06,-.16,Z(.60)),.013,met,.005); [b((0,.085*sd,Z(.355)),(.03,.03,.016),g.gold) for sd in(1,-1)]; b((.03,0,Z(.41)),(.03,.03,.016),mat('cano',(.45,.38,.30)))
                    q((-.05,0,Z(.14)),(-.04,0,Z(.34)),.10,azul,.07,14); q((-.13,.12,Z(-.02)),(-.13,.12,Z(.70)),.012,g.wood)
                    for u,m in((0,cel),(.055,blan),(.11,cel)): box(P(-.235,.12,Z(.53)+u),((.20*S,.012*S,.055*S) if d%2==0 else (.012*S,.20*S,.055*S)),m)
                if k=='gaucho': q((0,0,Z(.13)),(0,0,Z(.36)),.115,poncho,.06,14); q((0,0,Z(.17)),(0,0,Z(.195)),.104,g.gold,.10,14); chamb(neg,.10); lanza(.13,None,.84); b((-.02,0,Z(.40)),(.055,.06,.03),g.red)
                if k=='charrua': b((-.014,0,Z(.45)),(.068,.07,.06),g.hair,3); q((-.05,0,Z(.45)),(-.075,0,Z(.31)),.05,g.hair,.03); q((0,0,Z(.455)),(0,0,Z(.472)),.067,blan,.067,16); q((-.03,0,Z(.47)),(-.05,0,Z(.58)),.013,g.white,.004); lanza(.125,None,.92); q((0,-.02,Z(.13)),(0,-.02,Z(.27)),.095,vinc,.062,14); b((.10,-.115,Z(.18)),.024,g.stone); b((.12,-.12,Z(.12)),.024,g.stone)
                if k=='blandengue': galera(neg,g.red); lanza(.125,None,.86,g.red); cruce(blan); q((0,0,Z(.362)),(0,0,Z(.38)),.055,g.red,.05,12)
                if k=='misionero': b((-.014,0,.45),(.066,.066,.058),g.hair,3); q((0,0,.452),(0,0,.47),.067,g.red,.067,16); q((0,0,.225),(0,0,.262),.066,g.red,.066,14); q((.05,.125,0),(.05,.125,.74),.012,g.wood); q((.05,.125,.74),(.05,.125,.84),.022,met,.002); q((-.075,-.06,.18),(-.085,-.02,.42),.03,g.straw,.035)
                if k=='liberto': fusil(); cruce(blan); galera(neg,g.red); q((0,0,.362),(0,0,.38),.055,g.red,.05,12)
                if k=='realista': fusil(); cruce(neg); galera(neg,g.red); q((0,0,.36),(0,0,.382),.057,g.red,.052,12); b((-.09,0,.29),(.035,.06,.05),marr)
                if k=='dragon': galera(neg,g.gold); q((.11,.10,Z(.24)),(.10,.15,Z(.60)),.012,met,.005); cruce(blan); [b((0,.085*sd,Z(.355)),(.03,.03,.016),g.gold) for sd in(1,-1)]; q((0,0,Z(.36)),(0,0,Z(.382)),.057,g.red,.052,12)
                if k=='portugues': fusil(); cruce(blan); galera(neg,verde); q((0,0,.36),(0,0,.382),.057,g.gold,.052,12); b((-.09,0,.29),(.035,.06,.05),marr)
                if k=='jinetepor': galera(neg,g.gold); q((.11,.10,Z(.24)),(.10,.15,Z(.60)),.012,met,.005); cruce(neg); q((0,0,Z(.36)),(0,0,Z(.382)),.057,g.gold,.052,12)
if __name__=='__main__':
    out,nom=sys.argv[1:3]; esc=float(sys.argv[3]) if len(sys.argv)>3 else 2; ms=int(sys.argv[4]) if len(sys.argv)>4 else 40
    iso.reset(); R.seed(3); g=mats(); fl=HOJAS[nom]; hoja(g,fl); catcher(); light(); camera(CW*16,CH*len(fl),scale=esc); iso.sc.cycles.device='CPU'
    render(out,ms)
