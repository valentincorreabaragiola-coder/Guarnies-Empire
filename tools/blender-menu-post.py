import cv2, numpy as np
im=cv2.imread('menu_raw.png',cv2.IMREAD_UNCHANGED).astype(np.float32)/255
H,W=im.shape[:2]; rgb=im[...,:3]; a=im[...,3:4]
yy=np.linspace(0,1,H)[:,None,None]
# cielo de atardecer pintado (BGR): violeta arriba, naranja en el horizonte
top=np.array([.30,.16,.24]);mid=np.array([.30,.42,.80]);low=np.array([.45,.72,.96])
sky=np.where(yy<.32,top+(mid-top)*(yy/.32),mid+(low-mid)*np.clip((yy-.32)/.12,0,1))
sky=np.broadcast_to(sky,(H,W,3)).copy()
# sol bajo y nubes
xx=np.linspace(0,1,W)[None,:]
sun=np.exp(-(((xx-.33)*W/H)**2+((yy[...,0]-.36)*1.6)**2)/0.01)
sky+=sun[...,None]*np.array([.55,.85,1.0])*.9
rng=np.random.default_rng(3);n=cv2.resize(rng.random((6,10)).astype(np.float32),(W,H),interpolation=cv2.INTER_CUBIC)
n2=cv2.resize(rng.random((14,30)).astype(np.float32),(W,H),interpolation=cv2.INTER_CUBIC)
cl=np.clip((n*.7+n2*.3-.55)*3,0,1)*np.clip(1-yy[...,0]*2.2,0,1)*np.clip(yy[...,0]*5,0,1)
sky=sky*(1-cl[...,None]*.5)+cl[...,None]*np.array([.55,.62,.85])*.5
wm=np.clip((1-a)*(1-0),0,1)
out=rgb*a+sky*(1-a)
water=(a[...,0]>0)&(rgb[...,0]>rgb[...,2]*0.9)&(yy[...,0]>.6)
# grading cálido y estilo ilustrado
out=np.clip(out,0,1)
o8=(out*255).astype(np.uint8)
st=cv2.stylization(o8,sigma_s=40,sigma_r=0.28)
o=cv2.addWeighted(st,.45,o8,.55,0).astype(np.float32)/255
o=o*np.array([.92,1.0,1.08])          # más cálido
# luz de atardecer desde la izquierda
o*=(1.10-.18*xx[...,None]*np.ones((H,1,1)))
# papel
grain=(rng.random((H,W)).astype(np.float32)-.5)*.05
paper=cv2.GaussianBlur(rng.random((H,W)).astype(np.float32),(0,0),2.5)-.5
o+=(grain+paper*.06)[...,None]
# viñeta
v=1-.25*(((xx-.5)/.6)**2+((yy[...,0]-.5)/.7)**2)
o*=np.clip(v,0,1)[...,None]
o8=np.clip(o*255,0,255).astype(np.uint8)
cv2.imwrite('menu.jpg',o8,[cv2.IMWRITE_JPEG_QUALITY,84])
cv2.imwrite('menu_prev.jpg',cv2.resize(o8,(844,390),interpolation=cv2.INTER_AREA))
