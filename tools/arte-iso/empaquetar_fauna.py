# Corta los renders de fauna.py y los pasa a tinta: una tira de 16 cuadros por especie, celdas de 64x56 con los pies en (28,42).
import sys,cv2,numpy as np,re,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from tinta import dibuja
E=re.search(r"ESPECIES=\((.*?)\)",open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'fauna.py')).read()).group(1).replace("'","").split(',')
K=2.5; ent,sal=sys.argv[1:3]; os.makedirs(sal,exist_ok=True); r=lambda v:int(round(v*K)); W,H=r(64),r(56)
for h,i0 in(('f0',0),('f1',12)):
    im=cv2.imread(f'{ent}/{h}.png',cv2.IMREAD_UNCHANGED)
    for c in range(12):
        n=E[i0+c]; t=np.zeros((H,W*16,4),np.uint8)
        for j in range(16):
            # el pie cae en el centro de la celda de 96x72, 14 más abajo
            x=r(j*96+48-28); y=r(c*72+36+14-42); y0=max(0,y); q=im[y0:y+H,x:x+W].copy(); t[y0-y:y0-y+q.shape[0],j*W:(j+1)*W]=q
        if n in('tucan','loro'): t[r(33):]=0
        t[:,:,3][t[:,:,3]<10]=0
        for j in range(16): t[:,j*W:j*W+2]=0; t[:,(j+1)*W-2:(j+1)*W]=0
        cv2.imwrite(f'{sal}/{n}.webp',dibuja(t,K),[cv2.IMWRITE_WEBP_QUALITY,82])
