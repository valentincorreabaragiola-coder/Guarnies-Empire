# Fondo de la aldea (1400 x 720 en el juego, se renderiza al doble): selva, cantera, chacras,
# coto de caza, río Paraná con playa y canoas, plaza y caminos. Los edificios van aparte, como sprites.
import sys, math, random
sys.path.insert(0, __file__.rsplit('/', 1)[0])
import bpy
from mathutils import Vector
from comun import *

W, H, SAMPLES, OUT = int(sys.argv[-4]), int(sys.argv[-3]), int(sys.argv[-2]), sys.argv[-1]
sc = reset(5); mm = M()
SN = math.sin(EL)
def G(u, v, z=0):  # coordenadas del juego (px) -> suelo de Blender
    return Vector((u / PX, (720 - v) / PX / SN, z))

# ---- río: orilla curva abajo a la derecha ----
SHORE = [(560, 760), (700, 600), (820, 520), (960, 455), (1120, 410), (1280, 385), (1460, 372)]
def shore_v(u):  # v de la orilla en la columna u (None si no hay río)
    if u < SHORE[0][0]: return None
    for (a, b), (c, d) in zip(SHORE, SHORE[1:]):
        if a <= u <= c: return b + (d - b) * (u - a) / (c - a)
    return SHORE[-1][1]
def in_water(u, v, m=0):
    s = shore_v(u); return s is not None and v > s + m

# ---- terreno: grilla con leve relieve y la barranca del río ----
bpy.ops.mesh.primitive_grid_add(x_subdivisions=280, y_subdivisions=200, size=1, location=(0, 0, 0))
g = bpy.context.object
for vt in g.data.vertices:
    u = (vt.co.x + .5) * 1560 - 80; v = (vt.co.y + .5) * -880 + 800
    p = G(u, v); s = shore_v(u)
    z = .25 * math.sin(u * .013) * math.cos(v * .017) + .15 * math.sin(u * .041 + v * .03)
    e = (u - 698) ** 2 / 420 ** 2 + (v - 392) ** 2 / 230 ** 2
    z *= min(1, max(0, (e - .6) * 2))
    if s is not None:
        d = v - s
        if d > 0: z = min(z, -.15 - min(d, 30) * .045)
        elif d > -22: z = min(z, .02 + (-d) * .004) - (.12 if d > -8 else 0)
    if 300 < u < 480 and 300 < v < 420: z -= .4 * math.exp(-((u - 150 - 240) ** 2 + (v - 360) ** 2) / 2000)
    vt.co = (p.x, p.y, z)
obj(g, mm['grass'])
# agua
bpy.ops.mesh.primitive_plane_add(size=1, location=G(1100, 650, -.55)); w = bpy.context.object; w.scale = (120, 120, 1); obj(w, mm['water'], False)

def disc(u, v, rx, ry, m, z=.04, n=48):
    c = G(u, v, z); bpy.ops.mesh.primitive_circle_add(vertices=n, radius=1, fill_type='NGON', location=c)
    o = bpy.context.object; o.scale = (rx / PX, ry / PX / SN, 1); obj(o, m, False); return o
T_STAMP = {}
def strip(pts, wpx, m, z=.07):
    """Camino continuo: se estampan discos superpuestos a lo largo de la línea (sin uniones visibles)."""
    key = (wpx, m.name)
    if key not in T_STAMP:
        T_STAMP[key] = template(lambda: [disc(0, 720, wpx / 2, wpx / 2 * SN, m, z=0, n=20)], 'sello')
    for (a, b), (c, d) in zip(pts, pts[1:]):
        L = math.hypot(c - a, d - b); n = max(2, int(L / (wpx * .22)))
        for k in range(n + 1):
            t = k / n; q = G(a + (c - a) * t, b + (d - b) * t, z + random.random() * .002)
            place(T_STAMP[key], q, 0, random.uniform(.92, 1.08))

# ---- plaza y caminos ----
disc(698, 392, 112, 48, mm['dirt'], z=.09)
disc(698, 392, 120, 52, mm['path'], z=.08)
strip([(698, 360), (700, 300), (705, 240), (712, 170)], 26, mm['path'])
strip([(590, 400), (470, 410), (330, 395), (215, 372)], 26, mm['path'])
strip([(630, 425), (480, 500), (360, 560), (290, 600)], 26, mm['path'])
strip([(810, 405), (960, 410), (1090, 360), (1200, 290), (1270, 250)], 24, mm['path'])
strip([(760, 430), (820, 480), (880, 500)], 22, mm['path'])   # bajada al puerto

# ---- cantera: piedras y frente de roca ----
for k in range(26):
    u = 150 + random.uniform(-80, 80); v = 360 + random.uniform(-45, 45); r = random.uniform(.5, 1.6)
    bumpy(G(u, v, r * .3), (r * 1.3, r, r * .8), mm['rock'], amt=.5, sc=.5, sub=2)
for k in range(5):
    bumpy(G(80 + k * 30, 318 + (k % 2) * 8, 1.0), (2.2, 1.6, 2.2), mm['rock'], amt=.8, sc=.6, sub=3)
for k in range(4): person(*G(140 + k * 25, 380 + (k % 2) * 10).xy, k, mm)

# ---- chacras de maíz y mandioca ----
T_MAIZ = template(lambda: [cone((0, 0, .55), .28, 0, 1.1, mm['maize'], v=6)], 'maiz')
T_MAND = template(lambda: [bumpy((0, 0, .25), (.35, .35, .3), mm['leaf3'], amt=.15, sc=.4, sub=2)], 'mandioca')
for p in range(4):
    u0 = 130 + p * 75; v0 = 610 + (p % 2) * 18
    disc(u0 + 28, v0 + 22, 36, 30, mm['dirt'], z=.04, n=6)
    for i in range(6):
        for j in range(5):
            q = G(u0 + 6 + i * 9, v0 + 6 + j * 9)
            place(T_MAIZ if p % 2 == 0 else T_MAND, q, random.random() * 3, random.uniform(.85, 1.15))
for k in range(3): person(*G(170 + k * 70, 690).xy, k + 1, mm)

# ---- selva: bosque denso arriba, más ralo en el coto de caza ----
def ok_tree(u, v):
    if in_water(u, v, -14): return False
    if (u - 698) ** 2 / 360 ** 2 + (v - 392) ** 2 / 175 ** 2 < 1: return False   # aldea
    if 60 < u < 250 and 300 < v < 430: return False                                 # cantera
    if 100 < u < 450 and 570 < v < 720: return False                                # chacras
    if 1180 < u < 1360 and 180 < v < 290: return False                              # claro del coto
    if 670 < u < 740 and 150 < v < 300: return False                                # sendero norte
    for vd in [(490, 680), (1335, 330), (70, 520), (1330, 110), (60, 150)]:         # aldeas vecinas
        if (u - vd[0]) ** 2 + (v - vd[1]) ** 2 < 55 ** 2: return False
    return True
T_TREE = [template(lambda k=k: tree(0, 0, 1, mm, kind=k), 'arbol%d' % k) for k in range(8)]
T_PALM = [template(lambda: palm(0, 0, 7, mm), 'palmera%d' % k) for k in range(4)]
n = 0
for k in range(5200):
    u = random.uniform(-40, 1440); v = random.uniform(-30, 760)
    dense = v < 230 or u < 60 or (u > 1150 and v < 340)
    if not dense and random.random() > .12: continue
    if not ok_tree(u, v): continue
    q = G(u, v); s = random.uniform(.8, 1.35) * (1.15 if v < 120 else 1)
    if random.random() < .14 and v > 150: place(random.choice(T_PALM), q, random.random() * 6, random.uniform(.85, 1.15))
    else: place(random.choice(T_TREE), q, random.random() * 6, s)
    n += 1
    if n > 700: break
# palmeras sueltas junto a la playa y la plaza
for (u, v) in [(540, 470), (585, 300), (860, 300), (900, 470), (1010, 395), (1150, 360), (460, 300), (980, 330)]:
    q = G(u, v); place(random.choice(T_PALM), q, random.random() * 6, random.uniform(.95, 1.2))
# coto: carpinchos y tatúes como bultitos
for k in range(5):
    q = G(1230 + random.uniform(-40, 40), 240 + random.uniform(-30, 30)); sphere((q.x, q.y, .35), (.7, .45, .4), mm['wood2'], seg=12, rings=8)
# canoas en la playa y en el agua
for (u, v, a) in [(880, 505, .4), (905, 512, .5), (1000, 470, .3), (1080, 520, .2), (1180, 470, .45)]:
    q = G(u, v); canoe(q.x, q.y, a, mm, z=-.2 if in_water(u, v) else .3)
# gente que pesca en la orilla
for k, (u, v) in enumerate([(860, 492), (940, 478), (1040, 445)]): person(*G(u, v).xy, k, mm)

light(sc, strength=3.0, sky=(.62, .66, .74), sky_s=.55, az=-140, el=38)
ortho_cam(sc, G(700, 360), 140)
render_setup(sc, W, H, SAMPLES, OUT, line=W / 2800 * 1.3)
sc.render.use_freestyle = False   # con cientos de árboles el contorno se agrega después, en la etapa de acabado
sc.view_layers[0].use_pass_z = True
bpy.ops.render.render(write_still=True)
print('OK', OUT, n)
