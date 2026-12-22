# render -> archivos del juego: filo oscuro fino en las figuras y WebP
import cv2,numpy as np,os,sys
from PIL import Image
D=sys.argv[1]      # carpeta de destino; se corre desde la carpeta con los renders
for m in('piedras','borja','mborore','costa','purificacion'):
    if os.path.exists(m+'.png'): Image.open(m+'.png').convert('RGB').save(D+m+'.webp',quality=86,method=6)
def alta(a,fil):
    # las lanzas asoman por arriba de su celda: se pasa a celdas de 90 de alto, cada una con su punta de lanza completa
    H=152; X=28; o=np.zeros((fil*(H+X),a.shape[1],4),a.dtype)
    for c in range(fil):
        b=a[c*H:(c+1)*H].copy()
        if c<fil-1: z=b[H-X:]; z[z[...,3]>150]=0
        o[c*(H+X)+X:(c+1)*(H+X)]=b
        if c: t=a[c*H-X:c*H].copy(); t[t[...,3]<=150]=0; o[c*(H+X):c*(H+X)+X]=t
    return o
def filo(src,dst,w,h):
    a=cv2.imread(src,-1); 
    if a.shape[1]!=w: a=cv2.resize(a,(w,h),interpolation=cv2.INTER_AREA)
    if w==2560: a=alta(a,h//152)
    al=a[...,3].astype(np.float32)/255; s=(al>.9).astype(np.uint8); s=cv2.morphologyEx(s,cv2.MORPH_OPEN,np.ones((1,1),np.uint8))
    # la sombra se desvanece antes del borde de la celda, para que no se vea el corte
    n=16; W=w//n; x=np.arange(w)%W; r=np.clip(np.minimum(W-1-x,x)/(W*.2),0,1); al=np.where(s>0,al,al*r[None,:])
    e=cv2.GaussianBlur(cv2.dilate(s,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(3,3))).astype(np.float32),(0,0),.6)*.75
    c=a[...,:3].astype(np.float32); sol=cv2.GaussianBlur(s.astype(np.float32),(0,0),.4); al2=np.maximum(al,e); f=np.where(s[...,None]>0,1,np.clip(sol,0,1)[...,None]); ink=np.array([14,22,32],np.float32)
    ns=(s==0)&(e>al); c[ns]=c[ns]*.0+ink
    Image.fromarray(cv2.cvtColor(np.dstack([c,al2*255]).clip(0,255).astype(np.uint8),cv2.COLOR_BGRA2RGBA)).save(D+dst,quality=90,method=6)
for s,d,w,h in(('siglo19.png','siglo19.webp',2560,1672),('siglo16.png','siglo16.webp',2560,456),('t/tropas.png','tropas.webp',1536,784),('guaranies.png','guaranies.webp',1536,896)):
    if os.path.exists(s): filo(s,d,w,h)
print({f:os.path.getsize(D+f)//1000 for f in sorted(os.listdir(D))})
