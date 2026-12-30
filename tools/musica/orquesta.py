# Banda sonora de Imperio Guaraní con instrumentos grabados. Todas las piezas salen de la melodía original del juego, con un arreglo por modo.
#   python3 orquesta.py salida [pieza ...]      (necesita numpy, scipy, mido, fluidsynth, ffmpeg y el banco MuseScore_General, licencia MIT)
import sys,os,subprocess,random
import warnings;warnings.filterwarnings('ignore')
import numpy as np, mido
from scipy.io import wavfile
from scipy.ndimage import uniform_filter1d
from scipy.signal import butter,sosfilt,fftconvolve
SF='/usr/share/sounds/sf3/MuseScore_General_Full.sf3';R=44100;S=sys.argv[1];os.makedirs(S,exist_ok=True)
N={'C':0,'D':2,'E':4,'F':5,'G':7,'A':9,'B':11};K=lambda s:N[s[0]]+('#' in s)+12*(int(s[-1])+1)
# --- cada instrumento graba en su propia pista ---
ST={};L=[];INI=[];FIN=0
def T(b,q=0):b+=int(q//6);q%=6;return INI[b]+q*L[min(b,len(L)-1)]/6 if b<len(L) else INI[-1]+(b-len(L))*1.5+q*.25
def I(n,prog,db,pan,rev,bank=0,lo=0,hi=0):ST[n]=dict(p=prog,db=db,pan=pan,rev=rev,bank=bank,ev=[],lo=lo,hi=hi)
def orquesta(comp,niv={}):
    global L,INI,rng
    random.seed(1516);rng=np.random.default_rng(1516);ST.clear();L=comp;INI=[0]
    for x in L:INI.append(INI[-1]+x)
    #            programa  nivel  paneo reverb
    I('arpa',46,-19,.32,.30);I('arpa2',46,-24,.42,.32);I('guit',24,-24,-.38,.16,lo=110);I('bajo',32,-22,0,.08,hi=1400)
    I('mimby',75,-19,-.1,.42);I('flauta',73,-19.5,-.16,.36);I('viol',48,-20,-.3,.42);I('grave',48,-23,.2,.40);I('chelo',42,-21,.28,.34)
    I('trompa',60,-22,.14,.5);I('coro',52,-29,0,.6);I('timb',47,-23,.06,.42);I('bombo',116,-21,-.04,.24);I('kit',0,-31,-.4,.14,bank=128)
    I('guit1',24,-19,-.12,.30);I('violin',40,-22,-.2,.40)
    for k,v in niv.items():ST[k]['db']+=v
def nota(i,t,k,d,v,h=.007):
    t=max(0,t+random.gauss(0,h));k=K(k) if isinstance(k,str) else k;ST[i]['ev']+= [(t,1,k,max(1,min(127,int(v+random.gauss(0,3))))),(t+max(.05,d),0,k,0)]
def expr(i,t0,t1,a,b):
    n=max(2,int((t1-t0)/.05))
    for j in range(n+1):ST[i]['ev'].append((t0+(t1-t0)*j/n,2,11,int(a+(b-a)*j/n)))
AC={'Em':'E2 B2 E3 G3 B3 E4','D':'D2 A2 D3 F#3 A3 D4','C':'C2 G2 C3 E3 G3 C4','G':'G2 D3 G3 B3 D4 G4','B':'B2 F#3 B3 D#4 F#4 B4','Am':'A2 E3 A3 C4 E4 A4','F':'F2 C3 F3 A3 C4 F4','Dm':'D2 A2 D3 F3 A3 D4','A#':'A#1 F2 A#2 D3 F3 A#3','Gm':'G2 D3 G3 A#3 D4 G4','A':'A2 E3 A3 C#4 E4 A4','Bm':'B2 F#3 B3 D4 F#4 B4'};AC={k:v.split() for k,v in AC.items()}
A1='E5 1 D5 1 B4 1 E5 1 D5 1 B4 1|G5 1 F#5 1 E5 4|F#5 1 E5 1 D5 1 A4 3|B4 1 D5 1 E5 4|G5 1 F#5 1 E5 1 C5 3|F#5 1 E5 1 D5 1 A4 3|B4 1 A4 1 G4 1 B4 3|F#4 3 B4 3'
A2=A1.rsplit('|',2)[0]+'|G5 1 F#5 1 E5 1 D5 1 B4 1 D5 1|E5 6'
B1='B5 4 A5 2|F#5 3 A5 3|G5 4 F#5 1 E5 1|E5 6|D5 2 G5 2 B5 2|A5 3 F#5 3|G5 2 F#5 2 E5 2|D#5 3 F#5 3'
CA='Em Em D Em C D Em B'.split();CA2='Em Em D Em C D B Em'.split();CB='G D Em C G D C B'.split()
def voz(i,m,b0,v,o=0,leg=1.02,ador=0):
    for b,c in enumerate(m.split('|')):
        q=0;w=c.split()
        for j in range(0,len(w),2):
            d=float(w[j+1]);k=K(w[j])+12*o;t=T(b0+b,q);f=T(b0+b,q+d)-t;ar=[0,5,2,6,4,6,3,0][b%8]
            if ador and d>=3 and random.random()<.7:nota(i,t-.055,k+2,.05,v-16,.002)      # adorno corto antes de la nota larga
            nota(i,t,k,f*leg,v+ar+(6 if q in(0,3) else -5)+(3 if d>=3 else 0));q+=d
def cuerda(i,b0,acs,sel,v,a,b):
    n=len(acs);expr(i,T(b0),T(b0+n),a,b)
    for j,ac in enumerate(acs):
        for s in sel:nota(i,T(b0+j)-.05,AC[ac][s],T(b0+j+1)-T(b0+j)+.12,v,.012)
def ritmo(b0,acs,fz,perc=1):
    for j,ac in enumerate(acs):
        b=b0+j;a=AC[ac];r=a[2:] if ac!='B' else a[1:5]
        for q,k,v in((0,0,92),(2,1,76),(4,1,80)):nota('bajo',T(b,q),a[k] if K(a[k])>=36 else K(a[k]),.3,v+fz)                       # bajo en tres
        for q,dn,v in((0,1,66),(1,0,44),(2,1,56),(3,1,72),(4,0,50),(5,1,58)):                                                     # rasguido de polca
            z=r if dn else r[::-1][:3]
            for s,k in enumerate(z):nota('guit',T(b,q)+s*(.011 if dn else .008),k,.3 if q in(0,3) else .16,v+fz-s*2,.003)
        for q,s in enumerate((2,3,4,5,4,3)):nota('arpa2',T(b,q),K(a[s])+12,.9,52+fz+(9 if q%3==0 else 0))
        if perc:
            for q,v in((0,92),(3,74),(5,46)) if j%2 else ((0,92),(3,74)):nota('bombo',T(b,q),43,.4,v+fz)
            for q in range(6):nota('kit',T(b,q),70,.1,(74 if q%3==0 else 48)+fz)
            for q in(2,5):nota('kit',T(b,q),37,.1,42+fz)
def llama(i,b,v,ks=('B3','B3','E4'),q0=0,largo=3):                                                                                 # tu-ru-rún
    for k,(n,q) in enumerate(zip(ks,(0,1,2))):nota(i,T(b,q0+q),n,(T(b,q0+q+1)-T(b,q0+q))*(.82 if k<2 else largo),v+(0,3,11)[k],.004)
def tema():
    global FIN
    # 8 compases libres, 2 que empujan y después la polca a pulso firme. En 15,4 s entra todo (la carabela en la intro)
    orquesta([1.62]*8+[1.22]*2+[1.08]*32)
    # 1) amanecer: arpa sola, el llamado lejano y el mimby
    for b,ac in enumerate(['Em','Em','C','Em','Em','D','C','B']):
        a=AC[ac]
        for q,s in enumerate((0,2,3,5,4,3)):nota('arpa',T(b,q)+.006*q,K(a[s])+(12 if s>2 else 0),2.6,(66 if q==0 else 50)+b*1.6,.016)
    cuerda('grave',0,['Em','Em','C','Em','Em','D','C','B'],(1,2),62,26,96)
    llama('trompa',0,56);llama('trompa',2,58);expr('trompa',0,T(4),78,92)
    voz('mimby','B4 3 D5 3|E5 6|D5 1 B4 1 A4 1 B4 3|B4 6',1,72,1-1,1.03,1)
    cuerda('viol',4,['Em','D','C','B'],(3,4,5),64,30,104);voz('chelo','E3 4 G3 2|F#3 6|E3 3 G3 3|F#3 6',4,76)
    voz('mimby','F#5 2 E5 1 D5 3|E5 2 D5 1 C5 3|B4 6',5,76,0,1.03,1)
    for b,v in((4,44),(5,50),(6,58),(7,66)):nota('bombo',T(b),40,.6,v);nota('timb',T(b),['E2','D3','C3','B2'][b-4],1.2,v-4)
    # 2) tu-ru-rún que crece
    for b in(8,9):
        for h in(0,3):
            g=(b-8)*8+h*1.6;llama('trompa',b,84+g,('B3','B3','E4'),h,.9);llama('trompa',b,76+g,('E3','E3','B3'),h,.9);llama('grave',b,92+g,('B2','B2','E3'),h,.9);llama('viol',b,88+g,('B3','B3','E4'),h,.9);llama('bombo',b,84+g,(43,43,41),h);llama('timb',b,70+g,('B2','B2','E2'),h,1)
    expr('viol',T(8),T(10),88,118);expr('grave',T(8),T(10),92,118);expr('trompa',T(8),T(10),88,112)
    for j in range(14):nota('timb',T(9,3)+j*(T(10)-T(9,3))/14,'B2',.12,40+j*4,.003)
    nota('kit',T(10),49,2.5,84)
    # 3) todo junto  4) respiro con arpa  5) la melodía larga  6) final
    b=10;ritmo(b,CA2,6);voz('flauta',A2,b,96,0,1.02,1);voz('arpa',A2,b,84);voz('viol',A2,b,92,-1);voz('trompa','E3 3 B3 3|E4 6|D4 3 A3 3|B3 6|C4 3 G3 3|D4 3 A3 3|B3 3 F#3 3|E3 6',b,80);cuerda('grave',b,CA2,(1,2),86,100,108);expr('viol',T(b),T(b+8),104,112);expr('trompa',T(b),T(b+8),96,100)
    b=18;ritmo(b,CA,-12,0);voz('arpa',A1,b,86);voz('arpa',A1,b,64,-1);cuerda('grave',b,CA,(1,3),58,64,84);voz('chelo','E3 6|G3 6|F#3 6|E3 6|G3 6|A3 6|G3 6|F#3 6',b,66)
    for j in range(8):nota('bombo',T(b+j),43,.4,54+j*2)
    b=26;ritmo(b,CB,-2);voz('viol',B1,b,92);voz('mimby',B1,b,86,0,1.02,1);voz('chelo',B1,b,80,-2);cuerda('grave',b,CB,(1,2),74,82,104);cuerda('coro',b,CB,(3,4,5),66,60,108);expr('viol',T(b),T(b+8),90,116)
    b=34;ritmo(b,CA2,8);voz('flauta',A2,b,100,0,1.02,1);voz('arpa',A2,b,88);voz('viol',A2,b,98);voz('viol',A2,b,86,-1);voz('trompa',A2,b,88,-1);cuerda('grave',b,CA2,(1,2),92,104,120);cuerda('coro',b,CA2,(3,4,5),70,84,110);expr('viol',T(b),T(b+8),110,122);expr('trompa',T(b),T(b+8),104,116);nota('kit',T(b),49,2.5,80)
    for j in(0,2,4,6):nota('timb',T(b+j),['E2','D3','C3','B2'][j//2],.9,84)
    f=T(42);G=lambda i,ks,v,q=0,d=.3:[nota(i,f+q*.19,k,d,v,.004) for k in ks]
    for q,d,v in((0,.15,90),(1,.15,94),(2,2.4,110)):
        e=q==2;G('viol',['E4','G4','B4','E5'] if e else ['B3','D#4','F#4'],v,q,d);G('grave',['E2','B2','E3'] if e else ['B2','F#3'],v,q,d);G('trompa',['E3','B3','E4'] if e else ['B3','F#3'],v-8,q,d);G('bombo',[41],v,q);G('timb',['E2' if e else 'B2'],v-6,q,1);G('guit',AC['Em'] if e else AC['B'][1:5],v-14,q,d)
    expr('viol',f,f+2.8,122,58);expr('grave',f,f+2.8,122,60);expr('trompa',f,f+2.8,112,40);nota('kit',f+.38,49,2.5,78)
    for j,k in enumerate(('E3','B3','E4','G4','B4','E5','G5','B5','E6')):nota('arpa',f+.42+j*.075,k,2.6,86-j*3)
    FIN=f+5.4

def arpegio(i,b0,acs,v,o=0,h=.012,orden=(0,2,3,5,4,3),d=2.2):
    for j,ac in enumerate(acs):
        a=AC[ac]
        for q,s in enumerate(orden):nota(i,T(b0+j,q),K(a[s])+12*(o if s>1 else 0),d,v+(10 if q==0 else 4 if q==3 else 0),h)
def cierre(b,ac,v=70,inst=('grave','arpa')):                       # acorde final que se apaga; la pieza vuelve a empezar
    global FIN
    t=T(b);a=AC[ac]
    if 'grave' in inst:[nota('grave',t,k,2.6,v) for k in a[1:4]];expr('grave',t,t+2.6,92,40)
    for j,k in enumerate(a[1:]):nota('arpa' if 'arpa' in inst else 'guit1',t+j*.09,k,2.8,v-j*2)
    FIN=t+4.2
def desembarco():                                                  # aventura: polca liviana que acompaña mientras se arma el campamento
    orquesta([1.2]*56,{'bombo':-3,'trompa':-3,'viol':-2,'kit':-2,'guit':1})
    b=0;arpegio('arpa',b,CA,58);cuerda('grave',b,CA,(1,2),56,40,86);llama('trompa',1,54);llama('trompa',5,58)
    for j in range(8):nota('bombo',T(b+j),43,.4,50+j*2);nota('bajo',T(b+j),AC[CA[j]][0],.8,70)
    b=8;ritmo(b,CA,-8);voz('arpa',A1,b,88);cuerda('grave',b,CA,(1,3),56,62,80)
    b=16;ritmo(b,CA2,-4);voz('mimby',A2,b,88,0,1.02,1);voz('chelo','E3 6|G3 6|F#3 6|E3 6|G3 6|A3 6|F#3 6|E3 6',b,68);cuerda('grave',b,CA2,(1,2),60,66,86)
    b=24;ritmo(b,CB,-6);voz('viol',B1,b,82);voz('chelo',B1,b,72,-2);cuerda('grave',b,CB,(1,2),62,70,92);expr('viol',T(b),T(b+8),78,106)
    b=32;ritmo(b,'Em Em C C Am Am B B'.split(),-10);arpegio('arpa',b,'Em Em C C Am Am B B'.split(),56);llama('mimby',33,74,('B4','B4','E5'));llama('mimby',35,76,('C5','C5','E5'));llama('mimby',37,78,('C5','C5','E5'));voz('mimby','D#5 3 F#5 3',39,82)
    b=40;ritmo(b,CA2,0);voz('flauta',A2,b,94,0,1.02,1);voz('arpa',A2,b,80);voz('viol',A2,b,82,-1);voz('trompa','E3 3 B3 3|E4 6|D4 3 A3 3|B3 6|C4 3 G3 3|D4 3 A3 3|B3 3 F#3 3|E3 6',b,72);cuerda('grave',b,CA2,(1,2),74,86,104);expr('viol',T(b),T(b+8),92,108)
    b=48;ritmo(b,CB[:4]+'C D Em Em'.split(),-10,0);voz('mimby','B4 4 A4 2|F#4 3 A4 3|G4 4 F#4 1 E4 1|E4 6|E5 3 G5 3|F#5 3 D5 3|E5 6|E5 6',b,80,0,1.02,1);cuerda('grave',b,CB[:4]+'C D Em Em'.split(),(1,2),58,84,56)
    cierre(56,'Em')
def desembarco_real():                                             # amenaza que se acerca y marcha de guerra: melodía propia, tambores, metales graves y cuerdas que empujan
    orquesta([1.38]*44,{'bombo':4,'timb':2,'trompa':2,'grave':1,'coro':5,'kit':1})
    I('metal',57,-20,-.12,.34);I('tuba',58,-23,.1,.26);I('empuje',48,-20,.16,.20);I('toms',117,-23,.22,.24);I('temblor',44,-24,.25,.42);I('caracol',60,-27,-.55,.95,hi=1500)   # caracol: llamado lejano, casi todo sala
    X='Em C Am B Em C F B'.split()
    M1='E4 3 B3 3|C4 3 E4 3|A3 2 B3 1 C4 3|B3 4 D#4 2|E4 3 G4 3|E4 2 D4 1 C4 3|A3 2 C4 1 F4 3|F#4 3 D#4 3'
    M2='G4 4 F#4 1 E4 1|E4 3 G4 3|A4 2 G4 1 E4 3|D#4 3 F#4 3|B4 4 A4 1 G4 1|G4 3 E4 3|F4 3 A4 3|B4 6'
    def motor(b0,acs,v,cu=1):                                       # corcheas cortas en las cuerdas graves, con acento en 1 y 4
        for j,ac in enumerate(acs):
            a=AC[ac]
            for q,k in enumerate((0,0,1,0,2,1)):
                for o in(0,12) if cu else (0,):nota('empuje',T(b0+j,q),K(a[k])+o if not(q==4 and ac in('Em','B')) else K(a[0])+o+1,.13,v+(16 if q%3==0 else 0),.004)
            nota('tuba',T(b0+j),a[0],.5,v+6);nota('tuba',T(b0+j,3),a[0],.4,v)
    def guerra(b0,n,v,todo=1):                                      # tambores: golpe doble, respuesta y relleno cada cuatro compases
        for j in range(n):
            b=b0+j
            for q,k,g in((0,38,0),(1,38,-22),(3,41,-6),(4,41,-24),(5,43,-14)):nota('bombo',T(b,q),k,.6,v+g,.005)
            if todo:
                nota('timb',T(b),AC[X[(b-4)%8]][0],.7,v-14)
                if j%4==3:[nota('toms',T(b,3+h*.5),57-h*2,.3,v-26+h*4,.004) for h in range(6)]
    motor(0,['Em']*4,56,0);guerra(0,4,84,0)
    for b,v in((1,80),(3,90)):llama('metal',b,v,('B2','B2','E3'),0,2.2);llama('trompa',b,v,('E3','E3','B3'),0,2.2)
    motor(4,X,70);guerra(4,8,98);voz('trompa',M1,4,94,-1);voz('metal',M1,4,84,-1)
    motor(12,X,76);guerra(12,8,104);voz('viol',M1,12,98);voz('trompa',M1,12,92,-1);cuerda('coro',12,X,(2,3,4),76,70,110);expr('viol',T(12),T(20),100,118)
    for j in range(4):nota('bombo',T(20+j),38,.8,86+j*8);nota('timb',T(20+j),'E2',1,70+j*8)                                      # se corta todo: queda el tambor y sube
    cuerda('grave',20,['Em','F','Em','B'],(0,1),70,44,112);cuerda('coro',20,['Em','F','Em','B'],(2,3,4),70,40,112)
    for b,ks in((20,('E3','E3','B3')),(21,('E3','E3','C4'))):llama('caracol',b,96,ks,2,2)
    llama('trompa',22,88,('E4','E4','G4'),3,1);nota('temblor',T(20),'B3',4*1.38,70);nota('temblor',T(20),'C4',4*1.38,66);expr('temblor',T(20),T(24),40,122)
    for h in range(12):nota('toms',T(23)+h*1.38/12,45+h//3*3,.2,52+h*5,.003);nota('timb',T(23)+h*1.38/12,'B2',.1,44+h*5,.003)
    nota('kit',T(24),49,2.5,98);motor(24,X,86);guerra(24,8,114);voz('viol',M2,24,106);voz('viol',M2,24,96,-1);voz('trompa',M2,24,102,-1);voz('metal',M1,24,92,-1);cuerda('coro',24,X,(3,4,5),86,96,122);expr('viol',T(24),T(32),112,124)
    nota('kit',T(32),49,2.5,90);motor(32,X,82);guerra(32,8,110);voz('trompa',M1,32,100);voz('metal',M1,32,98,-1);voz('viol',M2,32,96);cuerda('grave',32,X,(1,2),84,96,116);cuerda('coro',32,X,(2,3,4),80,86,112)
    global FIN
    motor(40,['Em']*3,64,0);guerra(40,3,92,0);llama('metal',40,88,('B2','B2','E3'),0,2.2);llama('trompa',41,84,('E3','E3','B3'),0,2.2)
    for q,ks in enumerate((('B2','F#3'),('B2','F#3'),('E2','B2','E3'))):
        for k in ks:nota('metal',T(43,q),k,.2 if q<2 else 1.6,104);nota('grave',T(43,q),k,.2 if q<2 else 1.8,104)
        nota('bombo',T(43,q),38,.8,96+q*12);nota('timb',T(43,q),'B2' if q<2 else 'E2',.9,92+q*8)
    # el acecho: seis compases que van delante de todo lo anterior
    P=6*1.38
    for x in ST.values():x['ev']=[(e[0]+P,)+tuple(e[1:]) for e in x['ev']]
    FIN=T(43)+3.4+P
    for b in range(0,6,2):
        for k,q,d in(('E2',0,8),('F2',8,3.6)):nota('grave',T(b,q),k,d*1.38/6,72+b*3);nota('chelo',T(b,q),K(k)+12,d*1.38/6,60+b*4)
    expr('grave',0,P,34,112);expr('chelo',0,P,30,108)
    for k in('B3','C4'):nota('temblor',T(2),k,4*1.38,62)                                                                        # B y C juntas: tensión que no resuelve
    expr('temblor',T(2),P,20,118)
    for b in range(6):
        g=b*7;nota('timb',T(b),'E2',.9,40+g);nota('timb',T(b,1),'E2',.9,30+g)
        if b>1:
            for q in(3,4,5) if b>3 else (3,):nota('bombo',T(b,q),40,.5,34+g*1.3)
    llama('caracol',1,86,('E3','E3','B3'),2,3.4);llama('caracol',4,92,('E3','E3','C4'),0,3)
    for h in range(12):nota('toms',T(5)+h*1.38/12,43+h//4*3,.2,34+h*6,.003)
def vida():                                                        # One Life: arpa y mimby, para caminar
    orquesta([1.72]*40,{'grave':-3,'viol':-4,'guit1':-3,'bombo':-6,'kit':-4})
    H='G D Em C G D C D'.split();M='Em C G D Em C D Em'.split()
    arpegio('arpa',0,'G C G D'.split(),58,1,.016)
    m1='B4 4 A4 2|F#4 3 A4 3|G4 4 F#4 1 E4 1|E4 6|D4 2 G4 2 B4 2|A4 3 F#4 3|G4 2 E4 2 G4 2|A4 6';m2='E5 2 D5 1 B4 3|G4 3 E5 3|D5 2 B4 1 G4 3|A4 6|B4 2 D5 1 E5 3|G5 2 E5 1 C5 3|A4 3 F#4 3|E4 6'
    arpegio('arpa',4,H,58,1,.016);voz('mimby',m1,4,80,0,1.03,1);cuerda('grave',4,H,(1,2),48,50,74)
    arpegio('arpa',12,M,60,1,.016);voz('mimby',m2,12,82,0,1.03,1);cuerda('grave',12,M,(1,2),50,60,82);cuerda('viol',12,M,(3,4),46,40,76)
    arpegio('guit1',20,H,58,0,.012);voz('arpa',m1,20,84,1);voz('arpa',m1,20,60);cuerda('grave',20,H,(1,2),48,56,74)
    arpegio('arpa',28,M,60,1,.016);arpegio('guit1',28,M,48,0,.012);voz('flauta',m2,28,80,0,1.03,1);voz('chelo','E3 6|G3 6|B3 6|A3 6|G3 6|E3 6|F#3 6|E3 6',28,66);cuerda('viol',28,M,(3,4),50,60,92)
    for b in range(12,36):nota('bombo',T(b),43,.5,46);nota('bombo',T(b,3),43,.4,36);nota('kit',T(b,3),70,.1,40);nota('kit',T(b,5),70,.1,30)
    arpegio('arpa',36,'G C D G'.split(),54,1,.02);voz('mimby','D5 6|E5 3 C5 3|A4 6|B4 6',36,70,0,1.03,1);cierre(40,'G',58)
def cuatro(m):                                                      # melodía escrita en tiempos de 4/4 -> sextos de compás
    return '|'.join(' '.join(x if z%2==0 else str(float(x)*1.5) for z,x in enumerate(c.split())) for c in m.split('|'))
def aldea():                                                       # Campaña: marcha de estrategia en 4/4; la paz se oye en el puente de arpa y mimby
    orquesta([2.42]*36,{'bombo':-2,'timb':-1,'viol':1,'kit':3,'trompa':1,'mimby':-1})
    I('caja',0,-28,.14,.22,bank=128);I('trompeta',56,-23,.22,.42);I('tuba',58,-25,.1,.26);I('empuje',48,-22,.16,.22);I('madera',71,-25,-.24,.34)
    X='Dm A# C A Dm Gm A Dm'.split();Y='F C Dm A# Gm Dm A A'.split();q4=lambda b,t:T(b,t*1.5)
    M1=cuatro('D4 1.5 A3 .5 D4 1 E4 1|F4 2 D4 2|E4 1.5 F4 .5 G4 1 E4 1|C#4 3 A3 1|D4 1.5 A3 .5 D4 1 F4 1|G4 1.5 A4 .5 A#4 1 G4 1|A4 2 C#4 2|D4 4')
    M2=cuatro('A4 2 C5 2|G4 1.5 A4 .5 G4 1 E4 1|F4 2 A4 2|D4 3 F4 1|G4 1.5 A4 .5 A#4 1 D5 1|A4 2 F4 2|E4 1 F4 1 E4 1 C#4 1|A4 4')
    def marcha(b0,acs,v,caja=1,mot=1):
        for j,ac in enumerate(acs):
            a=AC[ac];b=b0+j
            for t,z in((0,0),(1,1),(2,0),(3,1)):nota('bajo',q4(b,t),a[z],.42,76+v)
            nota('tuba',q4(b,0),a[0],.9,74+v);nota('tuba',q4(b,2),a[1],.7,66+v);nota('bombo',q4(b,0),41,.6,80+v);nota('bombo',q4(b,2),43,.5,64+v)
            if mot:
                for h,z in enumerate((2,2,4,2,3,2,4,2)):nota('empuje',q4(b,h/2),a[z],.16,(72 if h%4==0 else 56)+v,.004)
            if caja:
                for t,g in((0,78),(.75,38),(1,64),(1.5,46),(1.75,48),(2,74),(2.75,38),(3,64),(3.5,52))+(((3.66,46),(3.83,54)) if j%4==3 else ()):nota('caja',q4(b,t),38,.1,g+v,.004)
    marcha(0,['Dm','Dm','A#','A'],-10);cuerda('grave',0,['Dm','Dm','A#','A'],(1,2),62,50,100)
    for b,ks,v in((0,('A3','A3','D4'),66),(1,('A3','A3','D4'),72),(2,('A#3','A#3','D4'),78),(3,('A3','A3','E4'),86)):
        for t,n,d in zip((0,.5,1),ks,(.22,.22,1.3)):nota('trompeta' if b%2 else 'trompa',q4(b,t+2*(b==3)),n,d,v)
    marcha(4,X,-10);voz('trompa',M1,4,86);voz('madera',M1,4,70);cuerda('grave',4,X,(1,2),60,62,88);cuerda('viol',4,X,(3,4),48,48,76)
    marcha(12,Y,-4);voz('viol',M2,12,92);voz('chelo',M2,12,82,-1);cuerda('grave',12,Y,(1,2),66,72,104);voz('trompa',cuatro('F4 4|E4 4|D4 4|D4 4|D4 4|D4 4|C#4 4|C#4 2 E4 2'),12,70);expr('viol',T(12),T(20),92,116)
    nota('kit',T(20),49,2.6,86);marcha(20,X,6);voz('trompeta',M1,20,96);voz('trompa',M1,20,92,-1);voz('viol',M1,20,96,1);cuerda('grave',20,X,(1,2),80,92,112);cuerda('coro',20,X,(3,4,5),70,76,108);expr('viol',T(20),T(28),108,120)
    for b in range(20,28):nota('timb',T(b),AC[X[b-20]][1 if X[b-20]=='A#' else 0],1,78)
    arpegio('arpa',28,X,58,0,.012,(0,2,3,5,4,3),2);voz('mimby',M1,28,84,1,1.03,1);cuerda('grave',28,X,(1,2),52,62,80)
    for b in range(32,36):nota('caja',q4(b,0),38,.1,30+(b-32)*8);nota('caja',q4(b,3),38,.1,28+(b-32)*8);nota('caja',q4(b,3.5),38,.1,26+(b-32)*8)
    cierre(36,'Dm',60)
def libres():                                                      # Los Pueblos Libres, el gran final: guitarra criolla que termina en himno triunfal
    orquesta([1.36]*52,{'guit1':1,'bombo':-1,'guit':-1,'coro':5,'trompa':1,'viol':1})
    I('trompeta',56,-21.5,.2,.44);I('caja',0,-29,.14,.24,bank=128)
    X='G D Em C G C D G'.split();Y='C D G Em C G D D'.split()
    H1='D4 3 G4 3|A4 3 F#4 3|G4 2 A4 1 B4 3|C5 2 B4 1 G4 3|B4 3 D5 3|E5 2 D5 1 C5 3|B4 2 A4 1 F#4 3|G4 6'
    H2='E5 3 C5 3|D5 2 C5 1 A4 3|B4 3 D5 3|G5 3 E5 3|E5 2 D5 1 C5 3|D5 3 B4 3|A4 2 B4 1 C5 3|D5 6'
    B2='B3 3 D4 3|F#4 3 D4 3|E4 3 G4 3|E4 3 E4 3|D4 3 G4 3|G4 3 E4 3|D4 3 D4 3|D4 6'                                            # segunda voz
    def base(b0,acs,v,gran=0):
        for j,ac in enumerate(acs):
            a=AC[ac];b=b0+j
            for q,z in((0,0),(3,1)):nota('bajo',T(b,q),a[z],.6,72+v)
            for q,g in((0,92),(3,66),(4,74)):nota('bombo',T(b,q),41 if gran and q==0 else 43,.5,g+v)
            for q,dn,g in((0,1,64),(2,0,46),(3,1,68),(4,0,48),(5,1,56)):
                for z,k in enumerate(a[1:] if dn else a[:2:-1]):nota('guit',T(b,q)+z*.012,k,.28,g+v-z*2,.003)
            if gran:
                nota('timb',T(b),a[0],.9,74+v)
                for q,g in((0,74),(1,40),(2,50),(3,70),(4,46),(5,54))+(((5.5,60),) if j%2 else ()):nota('caja',T(b,q),38,.1,g+v,.004)
    # llamado que abre
    for b,ks,v in((0,('D4','D4','G4'),84),(1,('D4','D4','A4'),88),(2,('E4','E4','B4'),92)):llama('trompeta',b,v,ks,0,2.6);llama('trompa',b,v-4,{0:('B3','B3','D4'),1:('A3','A3','D4'),2:('B3','B3','E4')}[b],0,2.6);nota('timb',T(b),('G2','D2','E2')[b],1,78);nota('bombo',T(b),41,.6,80)
    voz('trompeta','D5 6',3,90);voz('trompa','F#4 6',3,84);cuerda('grave',0,['G','D','Em','D'],(1,2),72,70,108);nota('kit',T(3),49,2.4,70);nota('timb',T(3),'D2',1,84)
    base(4,X,-14);voz('guit1',H1,4,96,0,1.1,1);voz('guit1',B2,4,76,0,1.1);cuerda('grave',4,X,(1,2),46,46,70)
    base(12,X,-8);voz('violin',H1,12,86,0,1.03,1);voz('arpa',H1,12,74);voz('chelo',B2,12,74,-1);cuerda('grave',12,X,(1,2),56,62,90)
    base(20,Y,-2);voz('viol',H2,20,94);voz('trompa','G4 3 E4 3|F#4 3 D4 3|G4 3 B3 3|E4 3 G4 3|G4 3 E4 3|G4 3 D4 3|F#4 6|F#4 3 A4 3',20,84);cuerda('grave',20,Y,(1,2),72,80,112);cuerda('coro',20,Y,(3,4),62,50,104);expr('viol',T(20),T(28),94,120)
    for h in range(12):nota('timb',T(27,3)+h*.68/12,'D2',.1,50+h*4,.003)
    for b0,m,m2,ac in((28,H1,B2,X),(36,H2,'G4 3 E4 3|F#4 3 D4 3|G4 3 B4 3|B4 3 G4 3|G4 3 E4 3|G4 3 G4 3|F#4 3 F#4 3|A4 6',Y)):
        nota('kit',T(b0),49,2.6,94);base(b0,ac,6,1);voz('trompeta',m,b0,100);voz('trompa',m2,b0,96);voz('viol',m,b0,102,0 if m is H2 else 1);voz('viol',m,b0,90,-1);cuerda('grave',b0,ac,(1,2),86,100,120);cuerda('coro',b0,ac,(3,4,5),84,96,122);expr('viol',T(b0),T(b0+8),112,124)
    # final: el himno frena, última respuesta y acorde abierto
    base(44,['C','D','G','G'],8,1);nota('kit',T(44),49,2.6,92);nota('kit',T(46),49,3,100);voz('trompeta','E5 3 E5 3|D5 3 F#5 3|G5 6',44,104);voz('trompa','G4 3 G4 3|F#4 3 A4 3|B4 6',44,100);voz('viol','E5 3 G5 3|F#5 3 A5 3|B5 6',44,104);cuerda('grave',44,['C','D','G','G'],(0,1,2),92,122,70);cuerda('coro',44,['C','D','G','G'],(3,4,5),88,122,70)
    voz('trompeta','D4 1 D4 1 G4 4',47,92);arpegio('guit1',48,['G','C','G'],64,0,.012,(0,2,3,4,3,2),1.6);voz('guit1','B4 3 D5 3|E5 3 C5 3|B4 6',48,78);cuerda('grave',48,['G','C','G'],(1,2),50,64,50)
    cierre(51,'G',60,('grave',))
def graba(nombre):
    # --- grabar cada pista y mezclar en una sala ---
    def filt(x,f,t):return sosfilt(butter(2,f,t,fs=R,output='sos'),x,axis=0)
    n=int(FIN*R);seco=np.zeros((n,2));sala=np.zeros((n,2))
    for nom,s in ST.items():
        if not s['ev']:continue
        mf=mido.MidiFile(ticks_per_beat=1000);tr=mido.MidiTrack();mf.tracks.append(tr);tr.append(mido.MetaMessage('set_tempo',tempo=1000000));ch=9 if s['bank'] else 0
        if not s['bank']:tr.append(mido.Message('program_change',channel=0,program=s['p']))
        u=0
        for t,ty,a,v in sorted(s['ev'],key=lambda e:(e[0],e[1]!=2,e[1])):
            t=int(max(0,t)*1000);tr.append((mido.Message('control_change',channel=ch,control=a,value=max(0,min(127,v)),time=t-u) if ty==2 else mido.Message('note_on' if ty else 'note_off',channel=ch,note=a,velocity=v,time=t-u)));u=t
        m=f'{S}/{nom}.mid';w=f'{S}/{nom}.wav';mf.save(m);subprocess.run(['fluidsynth','-ni','-q','-g','0.6','-R','0','-C','0','-r',str(R),'-O','float','-F',w,SF,m],check=True,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
        x=wavfile.read(w)[1].astype(float);x=np.vstack([x,np.zeros((max(0,n-len(x)),2))])[:n];os.remove(m);os.remove(w)
        if s['lo']:x=filt(x,s['lo'],'high')
        if s['hi']:x=filt(x,s['hi'],'low')
        e=np.sqrt(np.maximum(0,uniform_filter1d((x**2).mean(1),R//5,mode='constant')));act=e[e>e.max()*.12];lv=20*np.log10(np.sqrt((act**2).mean()));g=10**((s['db']-lv)/20)
        x*=g;p=(s['pan']+1)*np.pi/4;x=x*[np.cos(p)*1.414,np.sin(p)*1.414];seco+=x;sala+=x*s['rev'];pass
    # sala de madera: primeros rebotes sueltos y cola que pierde agudos
    m=int(R*2.4);t=np.arange(m)/R;ir=np.zeros((m,2))
    for c in range(2):
        z=rng.normal(size=m);ir[:,c]=filt(z,6500,'low')*np.exp(-t/.17)*.5+filt(z,2600,'low')*np.exp(-t/.42);ir[:int(.022*R),c]=0
        for k in range(9):ir[int(R*rng.uniform(.012,.07)),c]+=rng.choice([-1,1])*rng.uniform(1.2,3)
    ir/=np.sqrt((ir**2).sum(0));h=filt(sala,160,'high');y=seco+np.stack([fftconvolve(h[:,c],ir[:,c])[:n] for c in(0,1)],1)*1.15
    y=filt(y,32,'high');y[-int(R*1.8):]*=np.linspace(1,0,int(R*1.8))[:,None]**1.4
    # un compresor lento y suave, como en una mezcla de banda sonora; sin aplastar los picos
    e=np.sqrt(np.maximum(0,uniform_filter1d((y**2).mean(1),int(R*.3),mode='constant')))+1e-6;db=20*np.log10(e);th=-19;y*=(10**(-np.maximum(0,db-th)*.4/20))[:,None]
    y*=.70/np.percentile(np.abs(y),99.97);y=np.where(np.abs(y)>.8,np.sign(y)*(.8+.17*np.tanh((np.abs(y)-.8)/.17)),y)
    wavfile.write(f'{S}/{nombre}.wav',R,(y*32767).astype('<i2'))
    for a,o in((['-c:a','libmp3lame','-b:a','96k'],'mp3'),(['-ar','48000','-c:a','libopus','-b:a','64k'],'ogg')):subprocess.run(['ffmpeg','-y','-v','error','-i',f'{S}/{nombre}.wav',*a,f'{S}/{nombre}.{o}'],check=True)
    print(nombre,'dura',round(FIN,1))
    for a in range(0,int(FIN),4):print(a,round(20*np.log10(np.sqrt((y[a*R:(a+4)*R]**2).mean())+1e-9),1),end=' | ')
PIEZAS={'tema':tema,'desembarco':desembarco,'desembarco-real':desembarco_real,'vida':vida,'aldea':aldea,'libres':libres}
for p in(sys.argv[2:] or PIEZAS):PIEZAS[p]();graba(p)
