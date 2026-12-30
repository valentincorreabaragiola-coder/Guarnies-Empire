# Música original de Imperio Guaraní. Todo el sonido se genera acá: no usa muestras ni melodías ajenas.
#   python3 componer-anterior.py carpeta_de_salida      (necesita numpy, scipy y ffmpeg)
# Compás de 6/8 con el bajo en 3/4, como en la polca paraguaya. El motivo "tu-ru-rún" son dos corcheas y una nota larga.
import sys,subprocess,os
import numpy as np
from scipy.signal import lfilter,butter,sosfilt,fftconvolve
R=44100;rng=np.random.default_rng(1516)
N={'C':0,'D':2,'E':4,'F':5,'G':7,'A':9,'B':11}
def hz(s):
    k=N[s[0]]+(1 if '#' in s else 0)+12*(int(s[-1])+1);return 440*2**((k-69)/12)
def filt(x,f,t='low',o=2):return sosfilt(butter(o,f,t,fs=R,output='sos'),x)
class Pista:
    def __init__(s,seg):s.b=np.zeros((int(R*(seg+5)),2))
    def put(s,t,x,g=1,pan=0):
        i=int(t*R);x=x[:max(0,len(s.b)-i)];a=(pan+1)*np.pi/4;s.b[i:i+len(x),0]+=x*g*np.cos(a);s.b[i:i+len(x),1]+=x*g*np.sin(a)
def arpa(f,d=2.2,br=.5):            # cuerda pulsada (Karplus-Strong) afinada con retardo fraccionario
    n=int(R*d);p=R/f-.5;L=int(p);fr=p-L;e=rng.uniform(-1,1,L);e=filt(np.tile(e,3),900+br*5200)[L:2*L];e-=e.mean()
    x=np.zeros(n);x[:L]=e;g=.5**(1/(f*(.55+120/f)));
    a=np.zeros(L+3);a[0]=1;c=g*.5;a[L]-=c*(1-fr);a[L+1]-=c;a[L+2]-=c*fr
    y=lfilter([1],a,x);y*=np.minimum(1,np.arange(n)/40);y[-2000:]*=np.linspace(1,0,2000);return y/(np.abs(y).max()+1e-9)
def flauta(f,d,vib=1):              # mimby: flauta de caña, con soplo
    n=int(R*(d+.12));t=np.arange(n)/R;v=.0045*vib*np.clip((t-.18)/.3,0,1)*np.sin(2*np.pi*5.1*t)-.012*np.exp(-t/.03);ph=2*np.pi*np.cumsum(f*(1+v))/R
    env=np.minimum(1,t/.05)*np.clip((d+.12-t)/.12,0,1)*(1+.12*np.sin(2*np.pi*5.1*t)*np.clip(t-.2,0,1))
    x=np.sin(ph)+.32*np.sin(2*ph)+.16*np.sin(3*ph)+.05*np.sin(4*ph)
    so=filt(rng.normal(size=n),[f*.8,min(f*3.5,9000)],'band')*(.1+.35*np.exp(-t/.04));return (x+so)*env*.6
def cuerdas(f,d,br=1800,at=.12):    # grupo de cuerdas graves
    n=int(R*(d+.35));t=np.arange(n)/R;x=0
    for k in range(5):
        ph=(f*(1+(k-2)*.0022)*t+rng.random()+.0007*np.sin(2*np.pi*(4.6+k*.3)*t+k)*f/4.6)%1;x=x+(2*ph-1)
    return filt(filt(x,br),f*.7,'high')*np.minimum(1,t/at)*np.clip((d+.35-t)/.35,0,1)*.16
def metal(f,d):                     # trompas que apoyan el final
    n=int(R*(d+.2));t=np.arange(n)/R;e=np.minimum(1,t/.06)*np.clip((d+.2-t)/.2,0,1);x=0
    for h in range(1,9):x=x+np.sin(2*np.pi*f*h*t+.02*h*np.sin(2*np.pi*4.8*t))/h**1.1*np.minimum(1,t/(.02+.018*h))
    return x*e*.3
def bombo(v=1):
    n=int(R*.75);t=np.arange(n)/R;return np.tanh((np.sin(2*np.pi*(58*t+2.2*(1-np.exp(-t/.035))))*np.exp(-t/.2)*1.5+filt(rng.normal(size=n),900)*np.exp(-t/.018)*.9)*v)
def aro():
    n=int(R*.1);t=np.arange(n)/R;return (np.sin(2*np.pi*820*t)*.6+np.sin(2*np.pi*1370*t)*.4+filt(rng.normal(size=n),2500,'high')*.5)*np.exp(-t/.018)
def maraca(l=.05):
    n=int(R*l*3);t=np.arange(n)/R;return filt(rng.normal(size=n),[4500,11000],'band')*np.minimum(1,t/(l*.4))*np.exp(-t/l)
AC={'Em':['E2','B2','E3','G3','B3','E4'],'D':['D2','A2','D3','F#3','A3','D4'],'C':['C2','G2','C3','E3','G3','C4'],'G':['G2','D3','G3','B3','D4','G4'],'B':['B2','F#3','B3','D#4','F#4','B4'],'Am':['A2','E3','A3','C4','E4','A4'],'Bm':['B2','F#3','B3','D4','F#4','B4']}
def mezcla(p,seg,sal,nombre,kb,fin):
    n=int(R*2.6);t=np.arange(n)/R;x=p.b;w=np.zeros_like(x)
    for c in range(2):
        ir=filt(rng.normal(size=n),5200)*np.exp(-t/.55);ir[:int(.018*R)]*=.1;ir/=np.sqrt((ir**2).sum());w[:,c]=fftconvolve(filt(x[:,c],180,'high'),ir)[:len(x)]
    y=(x+w*.24)[:int(R*(seg+fin))];y[-int(R*1.6):]*=np.linspace(1,0,int(R*1.6))[:,None]**1.5
    y=np.tanh(y/np.percentile(np.abs(y),99.7)*.5);y*=.89/np.abs(y).max()
    w=os.path.join(sal,nombre+'.f32');y.astype('<f4').tofile(w)
    subprocess.run(['ffmpeg','-y','-v','error','-f','f32le','-ar',str(R),'-ac','2','-i',w,'-c:a','libmp3lame','-b:a',kb,os.path.join(sal,nombre+'.mp3')],check=True);os.remove(w)
    print(nombre,round(len(y)/R,1),'s, pico',round(np.abs(y).max(),2),'nivel',round(20*np.log10(np.sqrt((y**2).mean())),1),'dB')
A1='''E5 1 D5 1 B4 1 E5 1 D5 1 B4 1|G5 1 F#5 1 E5 4|F#5 1 E5 1 D5 1 A4 3|B4 1 D5 1 E5 4|G5 1 F#5 1 E5 1 C5 3|F#5 1 E5 1 D5 1 A4 3|B4 1 A4 1 G4 1 B4 3|F#4 3 B4 3'''
A2=A1.rsplit('|',2)[0]+'|G5 1 F#5 1 E5 1 D5 1 B4 1 D5 1|E5 6'
B1='''B5 4 A5 2|F#5 3 A5 3|G5 4 F#5 1 E5 1|E5 6|D5 2 G5 2 B5 2|A5 3 F#5 3|G5 2 F#5 2 E5 2|D#5 3 F#5 3'''
CA=['Em','Em','D','Em','C','D','Em','B'];CA2=['Em','Em','D','Em','C','D','B','Em'];CB=['G','D','Em','C','G','D','C','B']
def baja(n):return n[:-1]+str(int(n[-1])-1)
def notas(m):
    for b,c in enumerate(m.split('|')):
        t=0;w=c.split()
        for k in range(0,len(w),2):yield b,t,w[k],float(w[k+1]);t+=float(w[k+1])
        assert t==6,(c,t)
def tema(sal):
    q=60/116/3;B=6*q;P=Pista(B*37);b=0
    def base(acs,niv):
        nonlocal b
        for i,ac in enumerate(acs):
            T=(b+i)*B;a=AC[ac]
            for k in(0,2,4):P.put(T+k*q,arpa(hz(a[0] if k==0 else a[1]),1.1,.25),.62 if k==0 else .42,-.1)          # bajo en 3
            for k,j in enumerate([2,3,4,5,4,3]):P.put(T+k*q+rng.uniform(0,.006),arpa(hz(a[j]),1.4,.6),.24+.05*(k%3==0),.38)
            if niv>0:
                P.put(T,bombo(1),.75);P.put(T+3*q,bombo(.8),.5);P.put(T+2*q,aro(),.12,.25);P.put(T+5*q,aro(),.14,.25)
                for k in range(6):P.put(T+k*q,maraca(.03 if k%3 else .05),.07 if k%3 else .13,-.45)
            if niv>1:
                for j in(1,2,4):P.put(T,cuerdas(hz(a[j]),B*.96),.42,(-.5,.1,.5)[j//2])
            if niv>2:
                P.put(T+4*q,bombo(.7),.4);P.put(T+5*q,bombo(.7),.4)
        b+=len(acs)
    # entrada: tu-ru-rún, tu-ru-rún, tu-ru-rún
    for i in range(4):
        for h in(0,3):
            for k,(n,g) in enumerate([('B2',.5),('B2',.55),('E3',.95)]):
                t=i*B+(h+k)*q;P.put(t,cuerdas(hz(n),q*.62,1300+350*i,.012),(.8+.2*i)*g,-.15);P.put(t,bombo(.9 if k==2 else .6),(.35+.1*i)*g)
                if i>1:P.put(t,arpa(hz(n[0]+'4'),.7,.8),.4*g,.4)
    b=4
    def voz(m,b0,f,oc=False):
        for bb,t,n,d in notas(m):f((b0+bb)*B+t*q,baja(n) if oc else n,d*q)
    A=b;base(CA,1);voz(A1,A,lambda t,n,d:(P.put(t,arpa(hz(n),1.6,.95),.62,.12),P.put(t,arpa(hz(baja(n)),1.6,.7),.3,.2)))
    A=b;base(CA2,2);voz(A2,A,lambda t,n,d:(P.put(t,flauta(hz(n),d*.95),.34,-.12),P.put(t,arpa(hz(n),1.4,.9),.36,.2)))
    A=b;base(CB,2);voz(B1,A,lambda t,n,d:P.put(t,flauta(hz(n),d*.97),.36,-.1));voz(B1,A,lambda t,n,d:P.put(t,cuerdas(hz(n),d*.95,2600),.5,.3),True)
    A=b;base(CA2,3);voz(A2,A,lambda t,n,d:(P.put(t,flauta(hz(n),d*.95),.34,-.15),P.put(t,arpa(hz(n),1.4,1),.42,.25)));voz(A2,A,lambda t,n,d:P.put(t,metal(hz(n),d*.92),.42,.05),True)
    T=b*B
    for k in(0,1,2):P.put(T+k*q,bombo(1),.7+.1*(k==2))
    for n in('E2','B2','E3','B3'):P.put(T+2*q,cuerdas(hz(n),1.5,1900,.02),.6);P.put(T+2*q,arpa(hz(n),2.4,.7),.4)
    mezcla(P,b*B+2*q,sal,'tema','112k',3.4)
def aldea(sal):                     # calma: arpa, mimby y monte
    q=60/66/3;B=6*q;P=Pista(B*25)
    seq=['Em','C','G','D','Am','C','Em','Bm','C','D','G','Em','Am','C','Bm','Em']+['G','D','Em','C','Am','D','Em','Em']
    mel={1:'B4 3 D5 3|E5 6|D5 2 B4 1 A4 3|A4 6',9:'G5 3 E5 3|F#5 2 E5 1 D5 3|B4 6|G4 3 B4 3|C5 3 E5 3|E5 2 D5 1 C5 3|D5 3 B4 3|E5 6',17:'B4 3 D5 3|A4 6|G4 2 A4 1 B4 3|E4 6|C5 3 A4 3|F#4 3 A4 3|E4 6'}
    for i,ac in enumerate(seq):
        T=i*B;a=AC[ac]
        for k,j in enumerate([0,2,3,5,4,3]):P.put(T+k*q+rng.uniform(0,.02),arpa(hz(a[j]),2.8,.38),.42 if k==0 else .25+rng.uniform(-.03,.03),(-.2,.1,.3,.45,.3,.1)[k])
        for j in(1,2,4):P.put(T,cuerdas(hz(a[j]),B*1.02,850,.7),.3,(-.6,0,.6)[j//2])
        if i%2==0:P.put(T,bombo(.45),.22);P.put(T+3*q,bombo(.35),.13)
        P.put(T+3*q,maraca(.09),.035,-.5)
    for b0,m in mel.items():
        for bb,t,n,d in notas(m):P.put((b0-1+bb)*B+t*q,flauta(hz(n),d*q*.97),.24,-.2)
    n=len(P.b);t=np.arange(n)/R;g=filt(rng.normal(size=n),[300,900],'band')*(.5+.5*np.sin(2*np.pi*t/11))*.02;P.b+=g[:,None]   # viento
    for k in range(16):               # pájaros lejanos
        t0=rng.uniform(1,len(seq)*B-2);f0=rng.uniform(2300,3600);pan=rng.uniform(-.8,.8)
        for r in range(rng.integers(2,5)):
            m=int(R*.09);u=np.arange(m)/R;P.put(t0+r*.15,np.sin(2*np.pi*(f0*u+2600*u*u))*np.hanning(m),.022,pan)
    mezcla(P,len(seq)*B,sal,'aldea','96k',3)
if __name__=='__main__':
    s=sys.argv[1];os.makedirs(s,exist_ok=True);tema(s);aldea(s)
