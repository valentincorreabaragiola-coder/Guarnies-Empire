# Natives Empire · equipo de arte
# Biblioteca común para todos los renders de Blender: materiales, modelos, luz y estilo.
# Estilo: 3D con volumen real, luz de tarde cálida, contorno de tinta hecho a mano y acabado de ilustración.
import bpy, math, random
from mathutils import Vector

_M = {}; _TX = {}
EL = math.radians(50)          # elevación de la cámara: vista fija de tres cuartos, como Age of Empires
PX = 10                        # píxeles de pantalla (1x) por unidad de Blender

def reset(seed=7):
    random.seed(seed); _M.clear(); _TX.clear()
    bpy.ops.wm.read_factory_settings(use_empty=True)
    try: bpy.ops.preferences.addon_enable(module='cycles')
    except Exception: pass
    return bpy.context.scene

# ---------- materiales ----------
def mat(name, col, rough=.9, tex=None, tex2=None, scale=8, emis=None, es=0, spec=.15, bump=0):
    if name in _M: return _M[name]
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt = m.node_tree; b = nt.nodes['Principled BSDF']
    b.inputs['Roughness'].default_value = rough
    if 'Specular IOR Level' in b.inputs: b.inputs['Specular IOR Level'].default_value = spec
    if tex:
        if tex == 'wave':
            t = nt.nodes.new('ShaderNodeTexWave'); t.inputs['Scale'].default_value = scale; t.inputs['Distortion'].default_value = 7
            try: t.bands_direction = 'Z'
            except Exception: pass
        else:
            t = nt.nodes.new('ShaderNodeTexNoise'); t.inputs['Scale'].default_value = scale; t.inputs['Detail'].default_value = 8
        r = nt.nodes.new('ShaderNodeValToRGB')
        r.color_ramp.elements[0].color = (*col, 1); r.color_ramp.elements[1].color = (*tex2, 1)
        nt.links.new(t.outputs['Fac'], r.inputs['Fac']); nt.links.new(r.outputs['Color'], b.inputs['Base Color'])
        if bump:
            bp = nt.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = bump
            nt.links.new(t.outputs['Fac'], bp.inputs['Height']); nt.links.new(bp.outputs['Normal'], b.inputs['Normal'])
    else:
        b.inputs['Base Color'].default_value = (*col, 1)
    if emis:
        b.inputs['Emission Color'].default_value = (*emis, 1); b.inputs['Emission Strength'].default_value = es
    _M[name] = m
    return m

def M():
    return dict(
     grass=mat('pasto', (.10,.22,.05), tex='noise', tex2=(.30,.40,.10), scale=.6, bump=.3),
     grass2=mat('pasto2', (.26,.34,.11), tex='noise', tex2=(.46,.50,.20), scale=2.5),
     dirt=mat('tierra', (.40,.27,.14), tex='noise', tex2=(.62,.46,.26), scale=3, bump=.4),
     path=mat('camino', (.50,.36,.20), tex='noise', tex2=(.66,.52,.32), scale=5),
     thatch=mat('paja', (.52,.36,.13), tex='wave', tex2=(.88,.70,.36), scale=16, bump=.8),
     thatch2=mat('paja2', (.46,.31,.11), tex='wave', tex2=(.80,.60,.30), scale=20, bump=.8),
     adobe=mat('adobe', (.86,.80,.68), tex='noise', tex2=(.95,.92,.84), scale=6, bump=.2),
     wattle=mat('pared', (.42,.28,.15), tex='noise', tex2=(.58,.42,.24), scale=12, bump=.6),
     wood=mat('madera', (.22,.12,.05), tex='noise', tex2=(.34,.20,.09), scale=20),
     wood2=mat('madera2', (.36,.22,.10)),
     dark=mat('oscuro', (.03,.02,.01)),
     red=mat('rojo', (.55,.13,.06)), ocre=mat('ocre', (.78,.56,.18)), blue=mat('azul', (.10,.30,.45)),
     leaf=mat('hoja', (.05,.15,.04), tex='noise', tex2=(.15,.30,.07), scale=1.5, bump=.6),
     leaf2=mat('hoja2', (.09,.21,.05), tex='noise', tex2=(.25,.38,.10), scale=1.8, bump=.6),
     leaf3=mat('hoja3', (.13,.24,.05), tex='noise', tex2=(.36,.44,.12), scale=2, bump=.6),
     palm=mat('palmera', (.13,.25,.06)),
     maize=mat('maiz', (.30,.40,.10), tex='noise', tex2=(.62,.58,.22), scale=4),
     trunk=mat('tronco', (.28,.20,.12), tex='noise', tex2=(.44,.33,.20), scale=12),
     rock=mat('piedra', (.36,.34,.30), tex='noise', tex2=(.62,.60,.54), scale=3, bump=1.2),
     water=mat('agua', (.06,.16,.20), rough=.12, spec=.8),
     fire=mat('fuego', (1,.5,.1), emis=(1,.45,.08), es=30),
     cloth=[mat('ropa%d'%i, c) for i,c in enumerate([(.86,.80,.66),(.55,.12,.06),(.80,.60,.16),(.30,.20,.12)])],
     skin=mat('piel', (.42,.24,.14)), straw=mat('fardo', (.80,.62,.30), tex='wave', tex2=(.92,.78,.46), scale=30))

def obj(o, m, smooth=True):
    if m is not None: o.data.materials.append(m)
    if smooth:
        for p in o.data.polygons: p.use_smooth = True
    return o
def sphere(loc, scale, m, seg=24, rings=12, rot=(0,0,0)):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=seg, ring_count=rings, location=loc, rotation=rot)
    o = bpy.context.object; o.scale = scale; return obj(o, m)
def cyl(loc, r, d, m, rot=(0,0,0), v=12, smooth=True):
    bpy.ops.mesh.primitive_cylinder_add(vertices=v, radius=r, depth=d, location=loc, rotation=rot)
    return obj(bpy.context.object, m, smooth)
def cone(loc, r1, r2, d, m, rot=(0,0,0), v=16):
    bpy.ops.mesh.primitive_cone_add(vertices=v, radius1=r1, radius2=r2, depth=d, location=loc, rotation=rot)
    return obj(bpy.context.object, m)
def box(loc, size, m, rot=(0,0,0)):
    bpy.ops.mesh.primitive_cube_add(location=loc, rotation=rot); o = bpy.context.object
    o.scale = (size[0]/2, size[1]/2, size[2]/2); return obj(o, m, False)
def tex(name, kind, sc):
    if name not in _TX:
        t = bpy.data.textures.new(name, kind); t.noise_scale = sc; _TX[name] = t
    return _TX[name]
def bumpy(loc, scale, m, amt=.4, sc=.3, sub=3):
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=sub, location=loc)
    o = bpy.context.object; o.scale = scale
    md = o.modifiers.new('d', 'DISPLACE'); md.texture = tex('nubes%.2f' % sc, 'CLOUDS', sc); md.strength = amt
    return obj(o, m)
def shaggy(o, amt=.1):
    md = o.modifiers.new('fleco', 'DISPLACE'); md.texture = tex('stucci', 'STUCCI', .06); md.strength = amt
def rot_xy(v, a): return Vector((v.x*math.cos(a)-v.y*math.sin(a), v.x*math.sin(a)+v.y*math.cos(a), v.z))

# ---------- modelos ----------
def oga(x, y, rot, L, W, H, m, mm):
    """Casa larga guaraní: techo de paja que baja casi hasta el suelo, extremos redondeados, puerta en la punta."""
    o = sphere((x, y, 0), (L/2, W/2, H), m, seg=48, rings=24, rot=(0, 0, rot)); shaggy(o, .08)
    for k in range(4):   # ataduras horizontales de la paja
        z = H * (.16 + k * .2); s = math.sqrt(max(0, 1 - (z / H) ** 2))
        bpy.ops.mesh.primitive_torus_add(major_radius=1, minor_radius=.04, location=(x, y, z), rotation=(0, 0, rot))
        t = bpy.context.object; t.scale = (L/2*s + .03, W/2*s + .03, 1); obj(t, mm['wood'])
    d = rot_xy(Vector((L/2 - .25, 0, 0)), rot)
    sphere((x + d.x, y + d.y, .25), (.45, .95, 1.6), mm['dark'], seg=12, rings=8, rot=(0, 0, rot))
    cyl((x, y, H * .985), .13, L * .78, mm['wood'], rot=(0, math.pi/2, rot), v=8)
    # horcones de la punta
    for s_ in (-1, 1):
        e = rot_xy(Vector((L/2 - .1, s_ * .7, 0)), rot); cyl((x + e.x, y + e.y, .9), .08, 1.8, mm['wood'], v=6)
    return o

def gable(x, y, rot, L, W, Hw, Hr, wall, roof, mm, porch=False, posts=6):
    """Casa a dos aguas con paredes (adobe o barro) y techo de paja; corredor de horcones opcional."""
    box((x, y, Hw/2), (L, W, Hw), wall, rot=(0, 0, rot))
    # techo: prisma triangular
    import bmesh
    me = bpy.data.meshes.new('techo'); bm = bmesh.new()
    ov = .6 if not porch else 1.0; hw = W/2 + ov; hl = L/2 + .4
    vs = [bm.verts.new(v) for v in [(-hl,-hw,0),(hl,-hw,0),(hl,hw,0),(-hl,hw,0),(-hl,0,Hr),(hl,0,Hr)]]
    for f in [(0,1,5,4),(2,3,4,5),(0,4,3),(1,2,5),(0,3,2,1)]: bm.faces.new([vs[i] for i in f])
    bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new('techo', me); bpy.context.collection.objects.link(o)
    o.location = (x, y, Hw - .05); o.rotation_euler = (0, 0, rot); obj(o, roof, False)
    sub = o.modifiers.new('s', 'SUBSURF'); sub.levels = 2; sub.render_levels = 2; sub.subdivision_type = 'SIMPLE'
    shaggy(o, .07)
    cyl((x, y, Hw + Hr - .05), .12, L + .8, mm['wood'], rot=(0, math.pi/2, rot), v=8)
    # puerta y ventanas
    f = rot_xy(Vector((0, -W/2 - .02, 0)), rot)
    box((x + f.x, y + f.y, .95), (1.1, .1, 1.9), mm['dark'], rot=(0, 0, rot))
    for s_ in (-1, 1):
        g = rot_xy(Vector((s_ * L * .3, -W/2 - .02, 0)), rot)
        box((x + g.x, y + g.y, Hw * .62), (.7, .1, .6), mm['dark'], rot=(0, 0, rot))
    if porch:
        for k in range(posts):
            t = -L/2 + .3 + k * (L - .6) / (posts - 1); p = rot_xy(Vector((t, -W/2 - .85, 0)), rot)
            cyl((x + p.x, y + p.y, Hw/2), .1, Hw, mm['wood'], v=8)
        p = rot_xy(Vector((0, -W/2 - .85, 0)), rot)
        cyl((x + p.x, y + p.y, Hw), .1, L, mm['wood'], rot=(0, math.pi/2, rot), v=6)
        box((x + p.x * .7, y + p.y * .7, .08), (L + .4, 2.2, .16), mm['dirt'], rot=(0, 0, rot))

def cone_hut(x, y, r, h, wallh, mm, roof):
    cyl((x, y, wallh/2), r * .82, wallh, mm['wattle'], v=24)
    c = cone((x, y, wallh + h/2 - .1), r, 0, h, roof, v=32); shaggy(c, .09)
    f = Vector((0, -r * .82, 0)); box((x + f.x, y + f.y, .75), (.8, .1, 1.5), mm['dark'])

def tree(x, y, s, mm, kind=0, z=0):
    cyl((x, y, z + 1.2*s), .22*s, 2.4*s, mm['trunk'], v=8)
    ms = [mm['leaf'], mm['leaf2'], mm['leaf3']]
    n = 3 + kind % 2
    for k in range(n):
        a = k / n * math.pi * 2 + random.random(); r = .9 * s
        bumpy((x + math.cos(a) * r, y + math.sin(a) * r, z + (2.6 + random.random() * .8) * s), (1.5*s, 1.5*s, 1.25*s), ms[(kind + k) % 3], amt=.7*s, sc=.35)
    bumpy((x, y, z + 3.4*s), (1.7*s, 1.7*s, 1.4*s), ms[kind % 3], amt=.7*s, sc=.35)

def palm(x, y, h, mm, z=0):
    lean = random.uniform(-.2, .2); prev = Vector((x, y, z))
    for s_ in range(6):
        t = (s_ + 1) / 6; p = Vector((x + lean * h * t * t, y, z + h * t))
        d = p - prev; c = (p + prev) / 2
        bpy.ops.mesh.primitive_cylinder_add(vertices=8, radius=.2 - .05 * t, depth=d.length, location=c)
        o = bpy.context.object; o.rotation_euler = d.to_track_quat('Z', 'Y').to_euler(); obj(o, mm['trunk']); prev = p
    for k in range(10):
        a = k / 10 * math.pi * 2
        sphere((prev.x + math.cos(a) * 1.5, prev.y + math.sin(a) * 1.5, prev.z - .35), (1.8, .32, .07), mm['palm'], seg=10, rings=6, rot=(0, math.radians(24), a))

def person(x, y, c, mm, s=1):
    cyl((x, y, .55*s), .22*s, 1.1*s, mm['cloth'][c % 4], v=10)
    sphere((x, y, 1.3*s), (.2*s, .2*s, .22*s), mm['skin'], seg=10, rings=6)
    sphere((x, y, 1.38*s), (.21*s, .21*s, .14*s), mm['dark'], seg=10, rings=6)

def canoe(x, y, a, mm, z=0):
    sphere((x, y, z), (2.6, .5, .42), mm['wood2'], seg=16, rings=8, rot=(0, 0, a))
    sphere((x, y, z + .2), (2.3, .36, .28), mm['dark'], seg=16, rings=8, rot=(0, 0, a))

# ---------- luz, cámara y estilo ----------
def light(sc, strength=3.2, sky=(.78, .70, .60), sky_s=.8, az=-135, el=42):
    wd = bpy.data.worlds.new('cielo'); sc.world = wd; wd.use_nodes = True
    bg = wd.node_tree.nodes['Background']; bg.inputs['Color'].default_value = (*sky, 1); bg.inputs['Strength'].default_value = sky_s
    bpy.ops.object.light_add(type='SUN', rotation=(math.radians(90 - el), 0, math.radians(az)))
    s = bpy.context.object; s.data.energy = strength; s.data.color = (1, .80, .58); s.data.angle = math.radians(4)

def ortho_cam(sc, center, width_units):
    """Cámara ortográfica fija a 50°: un punto del suelo (x, y) cae en pantalla en (x, y·sen50)."""
    d = Vector((0, math.cos(EL), -math.sin(EL)))
    bpy.ops.object.camera_add(location=Vector(center) - d * 200)
    c = bpy.context.object; c.rotation_euler = (math.pi/2 - EL, 0, 0)
    c.data.type = 'ORTHO'; c.data.ortho_scale = width_units; c.data.clip_end = 1000; sc.camera = c
    return c

def render_setup(sc, W, H, samples, out, transparent=False, line=1.0):
    r = sc.render; r.resolution_x = W; r.resolution_y = H; r.resolution_percentage = 100
    r.engine = 'CYCLES'; sc.cycles.samples = samples; sc.cycles.use_denoising = True; sc.cycles.device = 'CPU'
    sc.cycles.max_bounces = 4; sc.cycles.diffuse_bounces = 2; sc.cycles.glossy_bounces = 1; sc.cycles.transparent_max_bounces = 4
    r.film_transparent = transparent
    try: sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Punchy'
    except Exception: pass
    sc.view_settings.exposure = -.1
    r.use_freestyle = True; r.line_thickness_mode = 'ABSOLUTE'; r.line_thickness = line
    fs = sc.view_layers[0].freestyle_settings
    ls = fs.linesets[0] if fs.linesets else fs.linesets.new('lineas')
    ls.select_by_visibility = True; ls.select_silhouette = True; ls.select_border = False; ls.select_crease = False
    st = ls.linestyle or bpy.data.linestyles.new('trazo'); ls.linestyle = st
    st.color = (.09, .05, .02); st.thickness = 1.6 * line
    try:
        nm = st.geometry_modifiers.new('ruido', 'SPATIAL_NOISE'); nm.amplitude = .8 * line; nm.scale = 14; nm.octaves = 2
        tm = st.thickness_modifiers.new('trazo', 'ALONG_STROKE'); tm.mapping = 'CURVE'
    except Exception: pass
    r.image_settings.color_mode = 'RGBA' if transparent else 'RGB'
    r.filepath = out

def shadow_catcher(size=60):
    bpy.ops.mesh.primitive_plane_add(size=size, location=(0, 0, 0)); p = bpy.context.object
    p.is_shadow_catcher = True; return p

# ---------- plantillas e instancias (mucho más rápido que crear cada objeto) ----------
def template(build, name):
    """Construye un modelo en el origen, lo junta en una sola malla y lo saca de la escena."""
    before = set(bpy.data.objects)
    build()
    new = [o for o in bpy.data.objects if o not in before]
    bpy.ops.object.select_all(action='DESELECT')
    for o in new: o.select_set(True)
    bpy.context.view_layer.objects.active = new[0]
    bpy.ops.object.convert(target='MESH')
    if len(new) > 1: bpy.ops.object.join()
    o = bpy.context.view_layer.objects.active; me = o.data; me.name = name
    bpy.data.objects.remove(o)
    return me

def place(me, loc, rz=0, s=1):
    o = bpy.data.objects.new(me.name, me); bpy.context.collection.objects.link(o)
    o.location = loc; o.rotation_euler = (0, 0, rz); o.scale = (s, s, s); return o
