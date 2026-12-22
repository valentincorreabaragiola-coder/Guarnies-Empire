from PIL import Image,ImageEnhance
import numpy as np
def fade(n):
    im=Image.open(n+'.png').convert('RGBA')
    if n.startswith('muro') or n=='gente': return im
    a=np.array(im); w=a.shape[1]; r=np.clip((w-1-np.arange(w))/110,0,1); a[...,3]=(a[...,3]*r[None,:]).astype('uint8'); return Image.fromarray(a)   # la sombra larga se desvanece en el borde
D='/home/claude/guarnies-empire/v020/assets/'
for n in 'cabildo templo universidad casa_comunal barracas arqueros curacion torre puerto aldea_vecina muro_fondo muro_frente gente'.split(): fade(n).save(D+f'aldea/{n}.webp',quality=86,method=6)
t=Image.open('terreno.png').convert('RGB'); print(t.size); t.save(D+'fondos/aldea.jpg',quality=84,optimize=True,progressive=True); t.resize((420,216),Image.LANCZOS).save(D+'fondos/aldea-mini.jpg',quality=80)
