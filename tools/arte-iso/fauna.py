# Fauna de la cuenca del Plata: una fila por especie x (4 direcciones x 4 pasos), separadas a 96x72 en el render.
# uso: python3 fauna.py SALIDA.png PRIMERA ULTIMA [escala] [muestras]     (las filas van en el orden de ESPECIES)
# después: python3 empaquetar_fauna.py CARPETA_DE_RENDERS SALIDA           (una tira por especie, celdas de 64x56, pies en 28,42)
import sys, os, math; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import iso; from iso import *
ESPECIES=('yaguarete','puma','aguara','zorro','gato','carpincho','ciervo','tapir','pecari','oso','coati','tatu','lobito','yacare','lagarto','tortuga','yarara','caraya','nandu','chaja','garza','flamenco','tucan','loro')
def main():
    out=sys.argv[1]; i0,i1=int(sys.argv[2]),int(sys.argv[3]); esc=float(sys.argv[4]) if len(sys.argv)>4 else 3; ms=int(sys.argv[5]) if len(sys.argv)>5 else 40
    iso.reset(); g=mats(); L=ESPECIES[i0:i1]; n=len(L); M=lambda k,a,b=None,s=10,**z:mat(k,a,b,s,**z)
    neg=M('negro',(.02,.016,.014)); bla=M('blanco',(.78,.74,.66)); mor=M('hocico',(.05,.03,.025)); gris=M('gris',(.20,.19,.17),(.34,.32,.28)); ojo=M('ojo',(.9,.62,.08))
    jag=M('jag',(.72,.40,.10),(.86,.56,.18),6); pum=M('pum',(.50,.29,.13),(.64,.40,.20)); roj=M('agu',(.56,.20,.05),(.70,.30,.09)); zor=M('zor',(.32,.24,.16),(.52,.42,.30),18); gat=M('gat',(.42,.32,.18),(.62,.50,.32),20)
    car=M('car',(.26,.14,.06),(.40,.24,.11),14); cie=M('cie',(.46,.19,.06),(.60,.28,.10)); tap=M('tap',(.13,.10,.08),(.22,.17,.13)); pec=M('pec',(.13,.11,.09),(.30,.26,.21),24); oso=M('oso',(.17,.14,.11),(.32,.28,.22),20)
    coa=M('coa',(.30,.15,.06),(.44,.24,.11)); tat=M('tat',(.34,.24,.15),(.52,.39,.26),22); lob=M('lob',(.15,.08,.04),(.24,.14,.07)); yac=M('yac',(.09,.12,.05),(.20,.23,.10),18); lag=M('lag',(.10,.11,.07),(.52,.50,.34),26)
    tor=M('tor',(.12,.14,.05),(.30,.28,.12),16); yar=M('yar',(.20,.13,.06),(.50,.38,.22),22); mon=M('mon',(.05,.035,.025),(.11,.07,.045)); nan=M('nan',(.24,.21,.18),(.42,.38,.33),16); cha=M('cha',(.22,.22,.22),(.36,.36,.35))
    fla=M('fla',(.80,.28,.24),(.92,.46,.38)); ver=M('ver',(.08,.36,.05),(.22,.56,.09)); nar=M('nar',(.90,.38,.03)); am=M('am',(.92,.66,.08)); ros=M('ros',(.72,.36,.30)); osc=M('pata',(.10,.08,.07))
    for c,k in enumerate(L):
      for d in range(4):
        for st in range(4):
            sx=(d*4+st-7.5)*96; sy=(c-(n-1)/2)*72+14; x0=(sx/32+sy/16)/2; y0=(sy/16-sx/32)/2; a=d*math.pi/2; f=(math.cos(a),math.sin(a)); l=(-f[1],f[0]); w=math.sin(st*math.pi/2)
            P=lambda F,S_,Z:(x0+f[0]*F+l[0]*S_,y0+f[1]*F+l[1]*S_,Z)
            q=lambda p,r,a0,m,a1=None,nn=8:pole(P(*p),P(*r),a0,m,a1,nn)
            def b(p,r,m,**z):                    # r=(largo, ancho, alto) en el sentido del animal
                if not isinstance(r,tuple): return ball(P(*p),r,m,**z)
                o=ball(P(*p),r,m,**z); o.rotation_euler=(0,0,-a); return o
            def patas(dx,sy_,h,r,m,r2=None,pie=None,paso=.07):
                for i,(u,s) in enumerate(((1,1),(1,-1),(-1,1),(-1,-1))):
                    e=w*paso*(1 if (u*s>0) else -1); q((dx*u,sy_*s,h),(dx*u+e,sy_*s,.01),r,m,r2 or r*.7)
                    if pie: b((dx*u+e+.012,sy_*s,.018),(r*1.25,r*.95,.02),pie)
            def cola(pts,r,m,fin=None):
                for i,(u,v) in enumerate(zip(pts,pts[1:])): q(u,v,r*(1-i*.12),fin if fin and i==len(pts)-2 else m,r*(1-(i+1)*.12))
            def orejas(F,S_,Z,r,m,h=.05):
                for s in(1,-1): q((F,S_*s,Z),(F-.01,S_*s*1.25,Z+h),r,m,.006)
            def ojos(F,S_,Z,r=.011,m=neg):
                for s in(1,-1): b((F,S_*s,Z),r,m)
            felino=k in('yaguarete','puma','gato')
            if felino:
                e={'yaguarete':1.12,'puma':1.0,'gato':.66}[k]; m={'yaguarete':jag,'puma':pum,'gato':gat}[k]; h=.23*e
                patas(.19*e,.065*e,h,.045*e,m,.032*e,m,.08*e); b((0,0,h+.03*e),(.27*e,.095*e,.098*e),m); b((.16*e,0,h+.045*e),(.12*e,.10*e,.11*e),m); b((-.17*e,0,h+.04*e),(.11*e,.092*e,.10*e),m); b((0,0,h-.035*e),(.2*e,.07*e,.06*e),bla)
                b((.32*e,0,h+.10*e),(.088*e,.08*e,.075*e),m,sub=3); b((.395*e,0,h+.075*e),(.04*e,.046*e,.034*e),bla); b((.43*e,0,h+.09*e),.016*e,mor); ojos(.385*e,.042*e,h+.125*e,.013*e)
                for s in(1,-1): b((.29*e,.058*e*s,h+.17*e),.028*e,m if k!='gato' else neg)
                cola([(-.26*e,0,h+.05*e),(-.38*e,.02*w*e,h-.02*e),(-.48*e,.05*w*e,h-.03*e),(-.56*e,.07*w*e,h+.05*e)],.026*e,m,neg)
                if k!='puma':                    # manchas sobre el lomo y los costados
                    rr=random.Random(5)
                    for i in range(46 if k=='yaguarete' else 26):
                        u=rr.uniform(-.27,.27)*e; t=rr.uniform(-1.5,1.5); R0=.100*e*(1-(u/(.33*e))**2*.45); b((u,R0*math.sin(t),h+.034*e+R0*math.cos(t)*1.0),(.021*e,.019*e,.019*e),neg,sub=1)
                    for i in range(8): t=i*.8; b((.31*e+.03*e*math.cos(t),.055*e*math.sin(t),h+.165*e),.010*e,neg,sub=1)
            elif k in('aguara','zorro'):
                e=1.0 if k=='aguara' else .72; m=roj if k=='aguara' else zor; h=(.34 if k=='aguara' else .22)*e; pt=neg if k=='aguara' else m
                patas(.16*e,.045*e,h,.028*e,pt,.018*e,paso=.10*e); b((0,0,h+.03),(.23*e,.075*e,.085*e),m); b((.14*e,0,h+.06*e),(.10*e,.075*e,.10*e),m); q((.18*e,0,h+.09*e),(.27*e,0,h+.18*e),.05*e,m,.04*e)
                if k=='aguara': b((.12*e,0,h+.125*e),(.12*e,.03*e,.03*e),neg)
                b((.30*e,0,h+.20*e),(.07*e,.055*e,.055*e),m); q((.34*e,0,h+.19*e),(.43*e,0,h+.17*e),.034*e,m if k=='aguara' else bla,.014*e); b((.435*e,0,h+.172*e),.014*e,neg); orejas(.285*e,.038*e,h+.23*e,.030*e,m,.085*e); ojos(.35*e,.034*e,h+.215*e)
                cola([(-.22*e,0,h+.05*e),(-.33*e,.02*w,h),(-.43*e,.03*w,h-.07*e)],.045*e,m,bla if k=='aguara' else neg)
            elif k=='carpincho':
                patas(.15,.075,.13,.034,car,.026,osc,.05); b((0,0,.20),(.25,.125,.125),car,sub=3); b((.24,0,.27),(.10,.072,.075),car); b((.315,0,.255),(.055,.062,.06),car); b((.365,0,.275),(.012,.03,.016),mor); ojos(.27,.062,.315); [b((.20,.05*s,.335),.018,car) for s in(1,-1)]
            elif k=='ciervo':
                patas(.17,.055,.34,.026,cie,.017,neg,.09); b((0,0,.38),(.26,.085,.10),cie); q((.18,0,.40),(.29,0,.56),.055,cie,.038); b((.33,0,.60),(.085,.045,.048),cie); b((.405,0,.585),(.022,.028,.024),neg); ojos(.345,.042,.62); b((-.26,0,.42),(.03,.03,.05),bla)
                for s in(1,-1): q((.29,.035*s,.62),(.25,.10*s,.66),.022,cie,.008); q((.31,.025*s,.64),(.27,.10*s,.78),.013,bla,.009); q((.285,.075*s,.73),(.34,.11*s,.82),.010,bla,.004); q((.27,.10*s,.78),(.23,.15*s,.86),.010,bla,.004); q((.27,.10*s,.78),(.31,.13*s,.88),.010,bla,.004)
            elif k=='tapir':
                patas(.18,.08,.22,.042,tap,.034,osc,.06); b((0,0,.29),(.29,.125,.135),tap,sub=3); q((.20,0,.33),(.32,0,.38),.09,tap,.065); b((.35,0,.375),(.10,.058,.06),tap); q((.42,0,.365),(.475,0,.30),.032,tap,.02); ojos(.385,.052,.40); [b((.29,.055*s,.455),(.02,.012,.034),bla) for s in(1,-1)]
            elif k=='pecari':
                patas(.13,.055,.15,.024,pec,.016,neg,.05); b((0,0,.21),(.20,.085,.105),pec,sub=3); q((.12,0,.215),(.13,0,.225),.108,bla,.10,16); b((.20,0,.22),(.10,.07,.08),pec); q((.25,0,.205),(.345,0,.18),.05,pec,.03); b((.35,0,.18),(.008,.026,.026),ros); ojos(.27,.05,.245); orejas(.19,.045,.28,.022,pec,.045)
                for i in range(6): q((-.12+i*.05,0,.30),(-.14+i*.05,0,.345),.012,neg,.003)
            elif k=='oso':
                patas(.17,.07,.19,.036,oso,.03,None,.06); b((0,0,.25),(.25,.09,.105),oso,sub=3); q((.10,.07,.27),(.24,.04,.24),.03,neg,.02); q((.10,-.07,.27),(.24,-.04,.24),.03,neg,.02); q((.20,0,.27),(.31,0,.27),.055,oso,.035); q((.31,0,.27),(.50,0,.20),.034,oso,.012); ojos(.335,.03,.285)
                cola([(-.22,0,.27),(-.34,.01*w,.25),(-.46,.02*w,.20),(-.56,.03*w,.13)],.085,oso)
            elif k=='coati':
                patas(.10,.04,.10,.02,coa,.014,neg,.045); b((0,0,.15),(.15,.06,.065),coa); b((.17,0,.18),(.05,.042,.042),coa); q((.19,0,.175),(.29,0,.155),.026,bla,.010); b((.295,0,.155),.012,neg); ojos(.20,.028,.20); orejas(.155,.03,.21,.014,bla,.02)
                cola([(-.13,0,.17),(-.18,.01*w,.27),(-.20,.02*w,.38),(-.19,.03*w,.47)],.028,coa); [q((-.165-.012*i,.008*w*i,.22+.075*i),(-.168-.012*i,.008*w*i,.245+.075*i),.031,neg,.030) for i in range(4)]
            elif k=='tatu':
                patas(.08,.045,.06,.018,tat,.014,None,.03); b((0,0,.095),(.145,.082,.085),tat,sub=3); [q((-.075+i*.045,0,.095),(-.065+i*.045,0,.095),.0865-abs(i-1.7)*.006,mor,.0865-abs(i-1.7)*.006,16) for i in range(4)]
                b((.155,0,.085),(.05,.032,.032),tat); q((.17,0,.08),(.225,0,.06),.022,tat,.008); orejas(.145,.018,.11,.013,tat,.04); cola([(-.13,0,.08),(-.20,.01*w,.05),(-.27,.02*w,.03)],.022,tat); ojos(.18,.024,.095,.007)
            elif k=='lobito':
                patas(.13,.05,.08,.024,lob,.02,None,.04); b((0,0,.12),(.21,.065,.068),lob,sub=3); b((.22,0,.165),(.065,.05,.048),lob); b((.265,0,.15),(.03,.038,.026),bla); b((.292,0,.16),.012,neg); ojos(.25,.033,.185); cola([(-.18,0,.12),(-.29,.03*w,.08),(-.39,.05*w,.04)],.045,lob); b((.13,0,.10),(.08,.045,.05),bla)
            elif k=='yacare':
                for i,(u,s) in enumerate(((1,1),(1,-1),(-1,1),(-1,-1))): e=w*.05*(1 if u*s>0 else -1); q((.16*u,.07*s,.08),(.17*u+e,.15*s,.012),.03,yac,.02)
                b((0,0,.085),(.27,.10,.065),yac,sub=3); b((0,0,.05),(.24,.085,.04),bla); q((.20,0,.10),(.32,0,.10),.075,yac,.062); q((.30,0,.095),(.52,0,.07),.058,yac,.030); q((.32,0,.062),(.51,0,.05),.05,bla,.026); [b((.335,.04*s,.15),.022,yac) for s in(1,-1)]; ojos(.35,.052,.155,.010,ojo)
                cola([(-.22,0,.085),(-.36,.05*w,.07),(-.50,-.04*w,.055),(-.64,.07*w,.04)],.072,yac); [q((-.50+i*.075,(.03*w if i<3 else 0)+.03*s,.10+min(i,5)*.008),(-.52+i*.075,.03*s,.15+min(i,4)*.008),.016,yac,.003) for i in range(9) for s in(1,-1)]
            elif k=='lagarto':
                for i,(u,s) in enumerate(((1,1),(1,-1),(-1,1),(-1,-1))): e=w*.04*(1 if u*s>0 else -1); q((.09*u,.035*s,.05),(.10*u+e,.10*s,.01),.018,lag,.011)
                b((0,0,.06),(.16,.05,.045),lag); q((.13,0,.07),(.24,0,.075),.036,lag,.024); b((.245,0,.075),(.03,.024,.02),lag); ojos(.24,.022,.09,.007); cola([(-.13,0,.055),(-.25,.04*w,.04),(-.36,-.03*w,.03),(-.48,.05*w,.02)],.036,lag)
            elif k=='tortuga':
                patas(.075,.07,.05,.024,lag,.02,None,.025); b((0,0,.075),(.125,.10,.075),tor,sub=3); [b((.06*math.cos(i*1.05),.05*math.sin(i*1.05),.125),(.022,.02,.018),mor,sub=1) for i in range(6)]; q((.10,0,.07),(.175,0,.10),.024,lag,.022); b((.185,0,.105),(.03,.024,.022),lag); ojos(.195,.02,.115,.006)
            elif k=='yarara':
                pts=[(.24-.058*i,.055*math.sin(i*1.05+st*math.pi/2),.022+(.05 if i==0 else .02 if i==1 else 0)) for i in range(10)]
                for i,(u,v) in enumerate(zip(pts,pts[1:])): r=.026*(1-abs(i-3.5)*.09); q(u,v,r,yar if i%2 else tat,r*.97); b(v,r,yar)
                b((.265,pts[0][1],.08),(.040,.030,.020),yar); ojos(.28,pts[0][1]+.018,.09,.006,ojo); q((.30,pts[0][1],.075),(.335,pts[0][1],.072),.004,g.red,.002)
            elif k=='caraya':
                patas(.10,.05,.15,.026,mon,.02,None,.06); b((0,0,.20),(.16,.075,.08),mon,sub=3); b((.15,0,.28),(.06,.058,.06),mon); b((.195,0,.27),(.022,.035,.036),mor); b((.15,0,.225),(.05,.055,.05),coa); ojos(.205,.018,.295,.008,bla); cola([(-.14,0,.22),(-.22,0,.32),(-.22,.02*w,.44),(-.14,.03*w,.50),(-.08,.03*w,.45)],.022,mon)
            else:                                # aves
                def zanco(h,sep,r,m,paso=.10):
                    for s in(1,-1): e=w*paso*s; q((0,sep*s,h),(-.02+e*.4,sep*s,h*.5),r,m,r*.8); q((-.02+e*.4,sep*s,h*.5),(e,sep*s,.01),r*.8,m,r*.7); q((e-.01,sep*s,.012),(e+.05,sep*s,.012),r*.8,m,r*.4)
                def cuello(pts,r,m): cola(pts,r,m)
                if k=='nandu':
                    zanco(.34,.05,.022,gris,.13); b((-.02,0,.43),(.20,.125,.125),nan,sub=3); b((-.15,0,.40),(.10,.10,.09),nan); [b((-.04,.105*s,.42),(.15,.04,.085),gris) for s in(1,-1)]; cuello([(.13,0,.47),(.21,0,.58),(.20,0,.70),(.24,0,.78)],.036,nan); b((.255,0,.79),(.045,.032,.032),nan); q((.28,0,.785),(.345,0,.775),.018,osc,.006); ojos(.27,.027,.80,.008)
                if k=='chaja':
                    zanco(.17,.04,.018,ros); b((0,0,.26),(.16,.095,.10),cha,sub=3); b((-.13,0,.27),(.09,.06,.04),neg); cuello([(.10,0,.31),(.14,0,.41)],.038,cha); q((.125,0,.375),(.135,0,.395),.043,neg,.042,12); b((.15,0,.44),(.04,.034,.034),cha); q((.175,0,.435),(.22,0,.42),.015,osc,.005); q((.12,0,.455),(.07,0,.48),.012,cha,.003); ojos(.165,.028,.45,.008,g.red)
                if k in('garza','flamenco'):
                    m=bla if k=='garza' else fla; h=.30 if k=='garza' else .36; zanco(h,.025,.011,osc if k=='garza' else ros,.08); b((-.01,0,h+.05),(.14,.062,.065),m,sub=3); b((-.12,0,h+.04),(.08,.04,.035),m if k=='garza' else neg)
                    cuello([(.10,0,h+.08),(.15,0,h+.16),(.10,0,h+.24),(.14,0,h+.32)],.021,m); b((.155,0,h+.335),(.036,.024,.024),m)
                    if k=='garza': q((.18,0,h+.335),(.28,0,h+.315),.012,am,.003)
                    else: q((.18,0,h+.33),(.225,0,h+.305),.014,bla,.012); q((.225,0,h+.305),(.235,0,h+.27),.012,neg,.005)
                    ojos(.165,.021,h+.342,.006)
                if k in('tucan','loro'):         # estas dos vuelan: los pasos son el aleteo
                    z=.55; up=(.13,.03,-.09,.03)[st]; m=neg if k=='tucan' else ver; b((0,0,z),(.11,.05,.05),m); b((.105,0,z+.025),(.045,.04,.04),bla if k=='tucan' else ver); q((-.09,0,z),(-.23,0,z-.015),.03,m if k=='tucan' else am,.02)
                    if k=='tucan': q((.13,0,z+.025),(.25,0,z+.005),.03,nar,.012); b((.255,0,z+.0),.012,neg)
                    else: q((.135,0,z+.025),(.165,0,z+.0),.02,am,.005)
                    ojos(.125,.034,z+.04,.007,neg if k=='loro' else g.blue)
                    for s in(1,-1):
                        V=[B(*P(.06,.03*s,z+.02)),B(*P(-.07,.03*s,z+.02)),B(*P(-.10,.17*s,z+.02+up*.7)),B(*P(-.03,.27*s,z+.02+up)),B(*P(.05,.17*s,z+.02+up*.75))]; mesh('ala',V+[v-Vector((0,0,.014)) for v in V],[(0,1,2,3,4),(9,8,7,6,5)]+[(i,(i+1)%5,5+(i+1)%5,5+i) for i in range(5)],m)
    catcher(); light(); camera(1536,72*n,scale=esc); render(out,ms)
main()
