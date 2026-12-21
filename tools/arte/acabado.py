# Acabado de ilustración para los renders: contorno de tinta, pinceladas suaves, color cálido y papel.
# Uso: python3 acabado.py terreno entrada.png salida.jpg   |   python3 acabado.py sprite entrada.png salida.png
import sys, cv2, numpy as np
mode, src, dst = sys.argv[1:4]
im = cv2.imread(src, cv2.IMREAD_UNCHANGED)
alpha = im[..., 3] if im.shape[2] == 4 else None
rgb = im[..., :3]
H, W = rgb.shape[:2]
rng = np.random.default_rng(9)

def grade(o):
    o = o.astype(np.float32) / 255
    o = o * np.array([.94, 1.0, 1.05])                        # BGR: un poco más cálido
    lum = o.mean(2, keepdims=True); o = lum + (o - lum) * 1.12  # más saturado
    o = np.clip((o - .5) * 1.06 + .5, 0, 1)                   # más contraste
    return o

st = cv2.stylization(rgb, sigma_s=25 if mode == 'sprite' else 35, sigma_r=.22)
o8 = cv2.addWeighted(st, .35, rgb, .65, 0)
o = grade(o8)
# tinta: bordes de luminancia (en el terreno no hay líneas de Blender, se agregan acá)
g = cv2.GaussianBlur(cv2.cvtColor(rgb, cv2.COLOR_BGR2GRAY), (0, 0), 1.2)
ed = cv2.Canny(g, 28 if mode == 'terreno' else 40, 80 if mode == 'terreno' else 120)
ed = cv2.GaussianBlur(ed.astype(np.float32) / 255, (0, 0), .8)
o *= (1 - .45 * np.clip(ed * 1.6, 0, 1))[..., None]
# papel y grano
grain = (rng.random((H, W)).astype(np.float32) - .5) * .035
paper = cv2.GaussianBlur(rng.random((H // 4 + 1, W // 4 + 1)).astype(np.float32), (0, 0), 1.5)
paper = cv2.resize(paper, (W, H)) - .5
o += (grain + paper * .05)[..., None]
if mode == 'terreno':
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    v = 1 - .18 * (((xx - W / 2) / (W * .6)) ** 2 + ((yy - H / 2) / (H * .65)) ** 2)
    o *= v[..., None]
o8 = np.clip(o * 255, 0, 255).astype(np.uint8)
if alpha is not None:
    cv2.imwrite(dst, np.dstack([o8, alpha]))
else:
    cv2.imwrite(dst, o8, [cv2.IMWRITE_JPEG_QUALITY, 82])
