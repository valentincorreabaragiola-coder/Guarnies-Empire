# Escena 3D de la pantalla principal de Natives Empire (Blender, modelado por código).
# Aldea guaraní junto al río al atardecer, 1516: casas largas de paja, fuego en la plaza, canoas,
# selva en las lomas y la carabela de Solís a lo lejos. Render con líneas a mano (Freestyle).
import bpy, math, random, sys, bmesh
from mathutils import Vector
random.seed(11)
W, H, SAMPLES = int(sys.argv[-3]), int(sys.argv[-2]), int(sys.argv[-1])
OUT = '/tmp/w/blender/menu_raw.png'

bpy.ops.wm.read_factory_settings(use_empty=True)
try: bpy.ops.preferences.addon_enable(module='cycles')
except Exception: pass
sc = bpy.context.scene

def mat(name, col, rough=.9, emis=None, es=0, spec=.2, tex=None, tex2=None, scale=8):
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt = m.node_tree; b = nt.nodes['Principled BSDF']
    b.inputs['Roughness'].default_value = rough
    if 'Specular IOR Level' in b.inputs: b.inputs['Specular IOR Level'].default_value = spec
    if tex:  # mezcla de dos colores con ruido o vetas (paja, pasto, tierra)
        if tex == 'wave':
            t = nt.nodes.new('ShaderNodeTexWave'); t.inputs['Scale'].default_value = scale; t.inputs['Distortion'].default_value = 6
            t.bands_direction = 'Z' if hasattr(t, 'bands_direction') else t.bands_direction
        else:
            t = nt.nodes.new('ShaderNodeTexNoise'); t.inputs['Scale'].default_value = scale; t.inputs['Detail'].default_value = 8
        r = nt.nodes.new('ShaderNodeValToRGB')
        r.color_ramp.elements[0].color = (*col, 1); r.color_ramp.elements[1].color = (*tex2, 1)
        nt.links.new(t.outputs['Fac'], r.inputs['Fac']); nt.links.new(r.outputs['Color'], b.inputs['Base Color'])
    else:
        b.inputs['Base Color'].default_value = (*col, 1)
    if emis:
        b.inputs['Emission Color'].default_value = (*emis, 1); b.inputs['Emission Strength'].default_value = es
    return m

def obj(o, m, smooth=True):
    if m: o.data.materials.append(m)
    if smooth:
        for p in o.data.polygons: p.use_smooth = True
    return o

TEXC = None
def bumpy(loc, scale, m, sub=2, amt=.35):
    global TEXC
    if TEXC is None:
        TEXC = bpy.data.textures.new('nubes', 'CLOUDS'); TEXC.noise_scale = .28
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=3, location=loc)
    o = bpy.context.object; o.scale = scale
    md = o.modifiers.new('d', 'DISPLACE'); md.texture = TEXC; md.strength = amt; md.mid_level = .5
    return obj(o, m)

def sphere(loc, scale, m, seg=24, rings=12, rot=(0,0,0)):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=seg, ring_count=rings, location=loc, rotation=rot)
    o = bpy.context.object; o.scale = scale; return obj(o, m)

def cyl(loc, r, d, m, rot=(0,0,0), v=12):
    bpy.ops.mesh.primitive_cylinder_add(vertices=v, radius=r, depth=d, location=loc, rotation=rot)
    return obj(bpy.context.object, m)

def cone(loc, r1, r2, d, m, rot=(0,0,0), v=10):
    bpy.ops.mesh.primitive_cone_add(vertices=v, radius1=r1, radius2=r2, depth=d, location=loc, rotation=rot)
    return obj(bpy.context.object, m)

# ---- materiales ----
M = dict(
 grass=mat('pasto', (.22,.32,.10), tex='noise', tex2=(.42,.46,.16), scale=3),
 dirt=mat('tierra', (.42,.28,.14), tex='noise', tex2=(.60,.44,.24), scale=6),
 thatch=mat('paja', (.55,.38,.14), tex='wave', tex2=(.86,.68,.34), scale=14),
 thatch2=mat('paja2', (.48,.32,.12), tex='wave', tex2=(.78,.58,.28), scale=18),
 wood=mat('madera', (.20,.11,.05)),
 dark=mat('oscuro', (.03,.02,.01)),
 leaf=mat('hoja', (.06,.17,.05), tex='noise', tex2=(.16,.30,.08), scale=4),
 leaf2=mat('hoja2', (.10,.22,.06), tex='noise', tex2=(.24,.36,.10), scale=5),
 palm=mat('palmera', (.14,.26,.07)),
 trunk=mat('tronco', (.30,.22,.14), tex='noise', tex2=(.45,.34,.22), scale=20),
 water=mat('agua', (.16,.20,.22), rough=.18, spec=.9),
 fire=mat('fuego', (1,.5,.1), emis=(1,.45,.08), es=40),
 sail=mat('vela', (.90,.86,.76)),
 hull=mat('casco', (.18,.10,.05)),
 skin=mat('piel', (.42,.24,.14)),
 cloth=[mat('ropa%d'%i, c) for i,c in enumerate([(.85,.80,.68),(.55,.12,.06),(.80,.62,.18),(.85,.80,.68)])],
 smoke=None)

# ---- terreno: llano con lomas detrás y barranca hacia el río ----
bpy.ops.mesh.primitive_grid_add(x_subdivisions=160, y_subdivisions=160, size=260, location=(0, 60, 0))
g = bpy.context.object
for v in g.data.vertices:
    x, y = v.co.x, v.co.y + 60
    h = 0.0
    if y > 30: h += (y - 30) * .10 + 6 * math.sin(x * .045) * math.cos(y * .05) + 3 * math.sin(x * .11 + 1)   # lomas de selva
    h += .35 * math.sin(x * .3) * math.sin(y * .27)
    river = -8 - y * .15 + .015 * x * x * 0  # el río corre por delante, a la derecha
    d = (-x * .55 + y) + 16                 # distancia a la orilla (diagonal, adelante a la derecha)
    if d < 0: h = min(h, -1.2 + d * .05)
    elif d < 4: h = min(h, -1.2 + d * .4)
    v.co.z = h
obj(g, M['grass'])
# plaza de tierra
bpy.ops.mesh.primitive_circle_add(vertices=48, radius=11, fill_type='NGON', location=(0, 4, .06))
p = bpy.context.object; p.scale = (1.25, 1, 1); obj(p, M['dirt'], smooth=False)
# caminos
for a in (0.6, 2.2, 3.9):
    bpy.ops.mesh.primitive_plane_add(size=1, location=(math.cos(a) * 20, 4 + math.sin(a) * 15, .05), rotation=(0, 0, a))
    o = bpy.context.object; o.scale = (22, 2.2, 1); obj(o, M['dirt'], smooth=False)
# río
bpy.ops.mesh.primitive_plane_add(size=400, location=(0, 0, -.9)); obj(bpy.context.object, M['water'], smooth=False)

# ---- casas largas (oga guasu): techo de paja hasta el suelo ----
def oga(x, y, rot, L, Wd, Hh, m):
    o = sphere((x, y, 0), (L / 2, Wd / 2, Hh), m, seg=48, rings=24, rot=(0, 0, rot))
    md = o.modifiers.new('fleco', 'DISPLACE'); t = bpy.data.textures.new('fl', 'STUCCI'); t.noise_scale = .08; md.texture = t; md.strength = .12
    for k in range(4):
        z = Hh * (.18 + k * .2); sc_ = math.sqrt(max(0, 1 - (z / Hh) ** 2))
        bpy.ops.mesh.primitive_torus_add(major_radius=1, minor_radius=.035, location=(x, y, z), rotation=(0, 0, rot)); t2 = bpy.context.object; t2.scale = (L / 2 * sc_ + .02, Wd / 2 * sc_ + .02, 1); obj(t2, M['wood'])
    # puerta en el extremo
    d = Vector((math.cos(rot), math.sin(rot), 0)) * (L / 2 - .15)
    sphere((x + d.x, y + d.y, .2), (.35, .9, 1.4), M['dark'], seg=12, rings=8, rot=(0, 0, rot))
    # cumbrera
    cyl((x, y, Hh * .98), .12, L * .8, M['wood'], rot=(0, math.pi / 2, rot), v=8)
houses = [(-14, 10, .25, 16, 6.5, 5.2), (13, 13, -.35, 17, 7, 5.6), (-3, 20, .05, 20, 7.5, 6.2),
          (-34, -6, .9, 12, 5.5, 4.4), (-24, -1, .8, 12, 5.5, 4.4), (-30, 20, .3, 14, 6, 5), (30, 22, -.4, 13, 6, 4.8)]
for i, h in enumerate(houses): oga(*h, M['thatch'] if i % 2 == 0 else M['thatch2'])

# ---- fuego y leña en la plaza ----
for k in range(6):
    a = k / 6 * math.pi * 2
    cyl((math.cos(a) * .5, 4 + math.sin(a) * .5, .25), .09, 1.4, M['wood'], rot=(math.pi / 2.6, 0, a), v=6)
cone((0, 4, .9), .55, 0, 1.6, M['fire'], v=8)
bpy.ops.object.light_add(type='POINT', location=(0, 4, 1.6)); L1 = bpy.context.object
L1.data.energy = 2500; L1.data.color = (1, .55, .2); L1.data.shadow_soft_size = .6

# ---- gente ----
def person(x, y, c):
    cyl((x, y, .55), .22, 1.1, M['cloth'][c], v=10)
    sphere((x, y, 1.3), (.2, .2, .22), M['skin'], seg=10, rings=6)
    sphere((x, y, 1.38), (.21, .21, .14), M['dark'], seg=10, rings=6)
for k in range(16):
    a = k / 16 * math.pi * 2 + random.random() * .3; r = 3 + random.random() * 4
    person(math.cos(a) * r * 1.2, 4 + math.sin(a) * r, k % 4)
for k in range(8): person(-8 + random.random() * 18, -6 - random.random() * 6, k % 4)

# ---- palmeras y selva ----
def palm(x, y, h, z0=0):
    lean = random.uniform(-.25, .25)
    for s in range(5):
        t = s / 5
        cyl((x + lean * h * t, y, z0 + h * t + h / 10), .22 - .05 * t, h / 5 + .05, M['trunk'], rot=(0, lean * .9, 0), v=8)
    top = (x + lean * h, y, z0 + h)
    for k in range(9):
        a = k / 9 * math.pi * 2
        o = sphere((top[0] + math.cos(a) * 1.6, top[1] + math.sin(a) * 1.6, top[2] - .4), (1.9, .35, .08), M['palm'], seg=10, rings=6, rot=(math.radians(-25) * 0, math.radians(28), a))
def zh(x, y):  # altura del terreno (misma fórmula que arriba)
    h = 0
    if y > 30: h += (y - 30) * .10 + 6 * math.sin(x * .045) * math.cos(y * .05) + 3 * math.sin(x * .11 + 1)
    return h
for k in range(14):
    x = random.uniform(-45, 45); y = random.uniform(-8, 30)
    if abs(x) < 16 and -4 < y < 24: continue
    if -x * .55 + y < -12: continue
    palm(x, y, random.uniform(7, 11))
for k in range(260):  # selva densa en las lomas
    x = random.uniform(-120, 120); y = random.uniform(32, 150)
    r = random.uniform(3, 7)
    bumpy((x, y, zh(x, y) + r * .6), (r, r, r * .85), M['leaf'] if k % 2 else M['leaf2'], amt=1.2)
for k in range(40):  # matorral a los costados de la aldea
    x = random.choice([-1, 1]) * random.uniform(36, 80); y = random.uniform(-10, 34)
    if -x * .55 + y < -10: continue
    r = random.uniform(2, 4.5); bumpy((x, y, r * .5), (r, r, r * .8), M['leaf2'], amt=.9)

# ---- canoas en la orilla ----
for k, (x, y, a) in enumerate([(32, -1.5, .55), (38, 2.0, .5), (44, 4.6, .6), (26, -6, .5)]):
    sphere((x, y, -.75), (3.2, .55, .45), M['hull'], seg=16, rings=8, rot=(0, 0, a))

# ---- la carabela de Solís a lo lejos ----
cx, cy = 46, -30
sphere((cx, cy, -.4), (9, 2.6, 2.6), M['hull'], seg=24, rings=12)
bpy.ops.mesh.primitive_cube_add(location=(cx, cy, -3)); o = bpy.context.object; o.scale = (12, 4, 2.6); obj(o, M['water'], smooth=False)  # tapa la mitad de abajo
for k, (dx, hh) in enumerate([(-4, 11), (0.5, 14), (5, 9)]):
    cyl((cx + dx, cy, hh / 2 + 1), .16, hh, M['wood'], v=6)
    for j in range(2):
        bpy.ops.mesh.primitive_plane_add(size=1, location=(cx + dx + .4, cy, 3 + j * hh * .38 + hh * .1), rotation=(math.pi / 2, 0, math.pi / 2 + .5))
        o = bpy.context.object; o.scale = (hh * .42 - j * 1.2, hh * .28, 1); obj(o, M['sail'], smooth=False)

# ---- cielo de atardecer y sol bajo ----
wd = bpy.data.worlds.new('cielo'); sc.world = wd; wd.use_nodes = True
nt = wd.node_tree; bg = nt.nodes['Background']
sk = nt.nodes.new('ShaderNodeTexSky')
try:
    sk.sky_type = 'NISHITA'; sk.sun_elevation = math.radians(4); sk.sun_rotation = math.radians(215); sk.air_density = 2.2; sk.dust_density = 4
except Exception:
    pass
bg.inputs['Color'].default_value = (.85, .62, .50, 1); bg.inputs['Strength'].default_value = .9
bpy.ops.object.light_add(type='SUN', rotation=(math.radians(80), 0, math.radians(-145)))
sun = bpy.context.object; sun.data.energy = 3.0; sun.data.color = (1, .62, .32); sun.data.angle = math.radians(3)

# ---- cámara: vista elevada de tres cuartos, como en Age of Empires ----
bpy.ops.object.camera_add(location=(-14, -82, 22))
cam = bpy.context.object; sc.camera = cam
tgt = Vector((10, 10, 13)); d = tgt - cam.location
cam.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
cam.data.lens = 30

# ---- render ----
r = sc.render; r.resolution_x = W; r.resolution_y = H; r.film_transparent = True
sc.view_settings.exposure = .5; r.engine = 'CYCLES'; sc.cycles.samples = SAMPLES; sc.cycles.use_denoising = True; sc.cycles.device = 'CPU'
sc.cycles.max_bounces = 4; sc.cycles.diffuse_bounces = 2; sc.cycles.glossy_bounces = 2
try: sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Punchy'
except Exception:
    try: sc.view_settings.look = 'Punchy'
    except Exception: pass
# líneas a mano
r.use_freestyle = True; r.line_thickness_mode = 'ABSOLUTE'; r.line_thickness = max(1.0, W / 1100)
vl = sc.view_layers[0]; fs = vl.freestyle_settings
ls = fs.linesets[0] if fs.linesets else fs.linesets.new('lineas')
ls.select_by_visibility = True; ls.select_silhouette = True; ls.select_border = True; ls.select_crease = False
st = ls.linestyle or bpy.data.linestyles.new('trazo')
ls.linestyle = st; st.color = (.10, .05, .02); st.thickness = max(1.4, W / 560)
try:
    nm = st.geometry_modifiers.new('ruido', 'SPATIAL_NOISE'); nm.amplitude = 1.2; nm.scale = 18; nm.octaves = 2
    tm = st.thickness_modifiers.new('trazo', 'ALONG_STROKE'); tm.mapping = 'CURVE'
    am = st.alpha_modifiers.new('alfa', 'DISTANCE_FROM_CAMERA'); am.range_min = 40; am.range_max = 220
except Exception as e:
    print('freestyle modifiers', e)
r.image_settings.color_mode = 'RGBA'
r.filepath = OUT
bpy.ops.render.render(write_still=True)
print('OK', OUT)
