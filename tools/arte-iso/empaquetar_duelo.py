# Junta las poses de cada jefe en una sola hoja de 4 columnas y le pasa la tinta.   uso: python3 empaquetar_duelo.py DIR
import sys,cv2,numpy as np,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); from tinta import dibuja
D=sys.argv[1]; S=os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../v020/assets/duelo/'); os.makedirs(S,exist_ok=True)
for q in('arac','irala'):
    F=[dibuja(cv2.imread('%s/%s-%s.png'%(D,q,n),cv2.IMREAD_UNCHANGED),2) for n in 'q1 q2 avi gol gol2 esq rec car esp rod vic'.split()]
    F.append(np.zeros_like(F[0])); h=np.vstack([np.hstack(F[i:i+4]) for i in(0,4,8)]); cv2.imwrite(S+q+'.webp',h,[cv2.IMWRITE_WEBP_QUALITY,82]); print(q,h.shape,os.path.getsize(S+q+'.webp')); cv2.imwrite(D+'/'+q+'-hoja.png',cv2.resize((h[...,:3]*(h[...,3:]/255.)+np.array([110,150,150])*(1-h[...,3:]/255.)).astype(np.uint8),None,fx=.45,fy=.45,interpolation=cv2.INTER_AREA))
