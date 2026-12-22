# Pasa los renders a dibujo a mano para One Life: colores planos, contorno de tinta y grano de papel.
# uso: python3 tinta.py ENTRADA SALIDA [escala del dibujo respecto de 1x] [calidad]
import sys, cv2, numpy as np
TINTA=np.array([18,30,44],np.float32)      # marrón muy oscuro (BGR)
def dibuja(im,k,fino=1.0,fondo=False):
    al=None
    if im.shape[2]==4: al=im[...,3].astype(np.float32)/255; im=im[...,:3]
    h,w=im.shape[:2]; s=im
    if al is not None:                      # relleno afuera de la silueta para que el borde no ensucie el color
        m=(al<.6).astype(np.uint8); s=cv2.inpaint(im,m,3,cv2.INPAINT_TELEA) if h*w<5e5 else np.where(m[...,None]>0,cv2.blur(im,(9,9)),im).astype(np.uint8)
    ch=cv2.resize(s,(int(w/k*1.25),int(h/k*1.25)),interpolation=cv2.INTER_AREA) if fondo else s
    n=5 if fondo else 3
    if fondo: ch=cv2.medianBlur(ch,5)
    for _ in range(n): ch=cv2.bilateralFilter(ch,9 if fondo else int(5*k/2)|1,34,7 if fondo else 3*k/2)
    p=cv2.resize(ch,(w,h),interpolation=cv2.INTER_CUBIC)
    # tonos en escalones suaves
    lab=cv2.cvtColor(p,cv2.COLOR_BGR2LAB).astype(np.float32); L=lab[...,0]; q=26.; b=L/q; f=b-np.floor(b); L2=(np.floor(b)+1/(1+np.exp(-(f-.5)*9)))*q
    lab[...,0]=np.clip(L2*.97+12,0,255); lab[...,1:]=128+(lab[...,1:]-128)*1.12
    c=cv2.cvtColor(np.clip(lab,0,255).astype(np.uint8),cv2.COLOR_LAB2BGR).astype(np.float32)
    # líneas: diferencia de gaussianas sobre la imagen ya aplanada
    g=cv2.cvtColor(p,cv2.COLOR_BGR2GRAY).astype(np.float32)/255; g=np.log(g+.06)
    sg=.62*k*fino; d=cv2.GaussianBlur(g,(0,0),sg)-cv2.GaussianBlur(g,(0,0),sg*1.7)
    ln=np.clip((-d-(.020 if fondo else .016))/(.055 if fondo else .045),0,1)*(.62 if fondo else .8)
    r=np.random.default_rng(4); tr=cv2.resize(r.random((h//14+2,w//14+2)).astype(np.float32),(w,h),interpolation=cv2.INTER_CUBIC); ln*=np.clip(.55+tr*.75,0,1)     # el trazo aprieta y afloja
    c=c*(1-ln[...,None])+TINTA*ln[...,None]
    pap=cv2.GaussianBlur(r.random((h,w)).astype(np.float32),(0,0),1.1*k/2)-.5; c*=1+pap[...,None]*.16
    if al is None: return np.clip(c,0,255).astype(np.uint8)
    solido=(al>.86).astype(np.uint8); gr=max(1,round(.62*k*fino)); e=cv2.dilate(solido,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(2*gr+1,)*2)).astype(np.float32); e=cv2.GaussianBlur(e,(0,0),.45*k/2)
    sd=cv2.GaussianBlur(solido.astype(np.float32),(0,0),.4*k/2); borde=np.clip(e-sd,0,1); col=c*(1-borde[...,None])+TINTA*borde[...,None]
    sombra=np.where(solido>0,1,al)          # la sombra del piso queda, un poco más liviana
    a2=np.maximum(np.maximum(e,sd),np.where(solido>0,1,al*.85)); afuera=(e<.02)&(solido==0); col[afuera]=TINTA*.6
    return np.dstack([np.clip(col,0,255),np.clip(a2*255,0,255)]).astype(np.uint8)
if __name__=='__main__':
    ent,sal=sys.argv[1:3]; k=float(sys.argv[3]) if len(sys.argv)>3 else 2; cal=int(sys.argv[4]) if len(sys.argv)>4 else 84
    im=cv2.imread(ent,cv2.IMREAD_UNCHANGED); fondo=sal.endswith('.jpg'); o=dibuja(im[...,:3] if fondo else im,k,fondo=fondo)
    if fondo and 'visita' in sys.argv:      # en las aldeas visitadas, las casas y el fuego llevan el trazo fino de los edificios
        d=dibuja(im[...,:3],k*1.1); m=np.zeros(im.shape[:2],np.float32)
        for x,y,rx,ry,dy in ((-4,-.6,72,56,-22),(-.6,-4,72,56,-22),(-4.6,3.4,72,56,-22),(3.4,-4.6,72,56,-22),(0,0,24,26,-10),(1.15,-1.75,26,20,-6),(-2.1,-1.9,30,28,-10)):
            cv2.ellipse(m,(int((500+(x-y)*32)*k),int((300+(x+y)*16+dy)*k)),(int(rx*k),int(ry*k)),0,0,360,1,-1)
        m=cv2.GaussianBlur(m,(0,0),7*k)[...,None]; o=(o*(1-m)+d*m).astype(np.uint8)
    if fondo: cv2.imwrite(sal,o,[cv2.IMWRITE_JPEG_QUALITY,cal,cv2.IMWRITE_JPEG_PROGRESSIVE,1,cv2.IMWRITE_JPEG_OPTIMIZE,1])
    else: cv2.imwrite(sal,o,[cv2.IMWRITE_WEBP_QUALITY,cal])
