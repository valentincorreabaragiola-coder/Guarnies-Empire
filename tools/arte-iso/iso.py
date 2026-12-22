# Natives Empire · arte isométrico 2:1 (versión 0.20)
# Regla de la proyección, la misma en Blender y en el juego:
#   pantalla_x = (x - y) * 32      pantalla_y = (x + y) * 16 - z * 39.19
# Baldosa de 64x32: los bordes del piso tienen pendiente 0,5.
# Cámara: ortográfica, 45° de giro y 30° de altura (sen 30° = 0,5).
# x baja a la derecha, y baja a la izquierda. En Blender: (x, -y, z).
import bpy, math, random, sys
from mathutils import Vector, Matrix, noise
R = random.Random(7)
PPU = 64 / math.sqrt(2)      # píxeles 1x por unidad
sc = None

def reset():
    global sc
    bpy.ops.wm.read_factory_settings(use_empty=True)
    try: bpy.ops.preferences.addon_enable(module='cycles')
    except Exception: pass
    sc = bpy.context.scene; return sc

_m = {}
def mat(name, a, b=None, scale=8, rough=.9, bump=0, emis=0, spec=.15, var=0, trans=0):
    """a/b: colores mezclados por ruido. var: variación por hebra u objeto."""
    if name in _m: return _m[name]
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; p = nt.nodes['Principled BSDF']
    p.inputs['Roughness'].default_value = rough; p.inputs['Specular IOR Level'].default_value = spec
    col = None
    if b:
        g = nt.nodes.new('ShaderNodeNewGeometry')
        t = nt.nodes.new('ShaderNodeTexNoise'); t.inputs['Scale'].default_value = scale; t.inputs['Detail'].default_value = 7
        nt.links.new(g.outputs['Position'], t.inputs['Vector'])
        r = nt.nodes.new('ShaderNodeValToRGB'); r.color_ramp.elements[0].position = .32; r.color_ramp.elements[1].position = .68
        r.color_ramp.elements[0].color = (*a, 1); r.color_ramp.elements[1].color = (*b, 1)
        nt.links.new(t.outputs['Fac'], r.inputs['Fac']); col = r.outputs['Color']
        if bump:
            bp = nt.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = bump; bp.inputs['Distance'].default_value = .05
            nt.links.new(t.outputs['Fac'], bp.inputs['Height']); nt.links.new(bp.outputs['Normal'], p.inputs['Normal'])
    else: p.inputs['Base Color'].default_value = (*a, 1)
    if var:
        g2 = nt.nodes.new('ShaderNodeNewGeometry'); oi = nt.nodes.new('ShaderNodeObjectInfo')
        ad = nt.nodes.new('ShaderNodeMath'); ad.operation = 'MULTIPLY_ADD'; ad.inputs[1].default_value = .6
        ml = nt.nodes.new('ShaderNodeMath'); ml.operation = 'MULTIPLY'; ml.inputs[1].default_value = .4
        nt.links.new(oi.outputs['Random'], ml.inputs[0]); nt.links.new(g2.outputs['Random Per Island'], ad.inputs[0]); nt.links.new(ml.outputs[0], ad.inputs[2])
        mr = nt.nodes.new('ShaderNodeMapRange'); mr.inputs['To Min'].default_value = 1 - var; mr.inputs['To Max'].default_value = 1 + var
        nt.links.new(ad.outputs[0], mr.inputs['Value'])
        h = nt.nodes.new('ShaderNodeHueSaturation'); h.inputs['Color'].default_value = (*a, 1)
        if col: nt.links.new(col, h.inputs['Color'])
        nt.links.new(mr.outputs[0], h.inputs['Value']); col = h.outputs['Color']
    if col: nt.links.new(col, p.inputs['Base Color'])
    if emis:
        p.inputs['Emission Color'].default_value = (*a, 1); p.inputs['Emission Strength'].default_value = emis
    if trans:
        tr = nt.nodes.new('ShaderNodeBsdfTranslucent'); mx = nt.nodes.new('ShaderNodeMixShader'); mx.inputs[0].default_value = trans
        if col: nt.links.new(col, tr.inputs['Color'])
        else: tr.inputs['Color'].default_value = (*a, 1)
        nt.links.new(p.outputs[0], mx.inputs[1]); nt.links.new(tr.outputs[0], mx.inputs[2]); nt.links.new(mx.outputs[0], nt.nodes['Material Output'].inputs[0])
    _m[name] = m; return m

class G: pass
def mats():
    _m.clear(); g = G()
    g.straw = mat('paja', (.34,.20,.065), (.56,.36,.12), 1.6, var=.42)
    g.under = mat('fondo', (.16,.09,.03))
    g.tile = mat('teja', (.42,.12,.05), (.60,.22,.09), 3, var=.3)
    g.wall = mat('cal', (.74,.66,.52), (.88,.82,.70), 2.2, bump=.3)
    g.mud = mat('barro', (.30,.18,.09), (.46,.30,.16), 4, bump=.6)
    g.wood = mat('madera', (.15,.08,.035), (.30,.18,.08), 6, var=.3)
    g.plank = mat('tabla', (.30,.18,.08), (.46,.30,.15), 5, var=.3)
    g.dark = mat('oscuro', (.015,.01,.006))
    g.red = mat('rojo', (.50,.06,.025)); g.gold = mat('ocre', (.80,.50,.10)); g.blue = mat('azul', (.05,.20,.36)); g.white = mat('algodon', (.80,.74,.60))
    g.skin = mat('piel', (.32,.15,.07)); g.hair = mat('pelo', (.012,.008,.006))
    g.fire = mat('fuego', (1,.33,.04), emis=9); g.stone = mat('piedra', (.27,.25,.22), (.46,.43,.38), 3, bump=.7)
    g.grass = mat('hierba', (.13,.24,.035), (.27,.37,.07), 1, var=.3, trans=.3)
    g.leaf = [mat('hoja%d' % i, a, b, .9, var=.35, trans=.35) for i, (a, b) in enumerate([((.035,.13,.02),(.10,.25,.04)), ((.07,.19,.025),(.17,.32,.05)), ((.025,.10,.03),(.07,.19,.05))])]
    g.palm = mat('palma', (.09,.22,.035), (.18,.34,.06), 1, var=.3, trans=.3)
    g.trunk = mat('tronco', (.17,.11,.06), (.30,.22,.14), 5, bump=.5)
    g.clay = mat('ceramica', (.42,.17,.07), (.56,.26,.12), 5); g.corn = mat('maiz', (.85,.55,.08))
    g.dirt = mat('tierra', (.40,.26,.13), (.56,.40,.22), 2, bump=.3)
    return g

# ---- mallas ----
def mesh(name, v, f, m, smooth=False, link=True):
    me = bpy.data.meshes.new('%s%06d' % (name, len(bpy.data.meshes))); me.from_pydata(v, [], f); me.materials.append(m)
    if smooth: me.polygons.foreach_set('use_smooth', [True] * len(me.polygons))
    me.update(); o = bpy.data.objects.new(me.name, me)
    if link: sc.collection.objects.link(o)
    return o

def B(x, y, z=0): return Vector((x, -y, z))   # baldosa -> Blender

def box(c, s, m, rot=0):
    """c: centro en baldosas (x,y) y z de la base; s: medidas en x, y, z"""
    x, y, z = c; a, b, h = s[0]/2, s[1]/2, s[2]; q = Matrix.Rotation(rot, 3, 'Z')
    v = [B(x, y, z) + q @ Vector((i*a, j*b, k*h)) for k in (0,1) for i, j in ((-1,-1),(1,-1),(1,1),(-1,1))]
    return mesh('caja', v, [(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)], m)

def pole(p, q, r, m, r2=None, n=8):
    p, q = B(*p), B(*q); d = (q-p).normalized(); u = d.orthogonal().normalized(); w = d.cross(u); r2 = r if r2 is None else r2
    v = [c + (u*math.cos(a)+w*math.sin(a))*rr for c, rr in ((p,r),(q,r2)) for a in [2*math.pi*k/n for k in range(n)]]
    f = [(k,(k+1)%n,n+(k+1)%n,n+k) for k in range(n)] + [tuple(range(n))[::-1], tuple(range(n,2*n))]
    return mesh('palo', v, f, m, True)

_ico = {}
def ball(c, s, m, sub=2, rough=0, seed=0):
    # la esfera se arma una sola vez por cada nivel de detalle: los operadores de Blender se arrastran con miles de objetos
    if sub not in _ico:
        import bmesh
        bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=sub, radius=1); bm.verts.index_update()
        _ico[sub] = ([tuple(v.co) for v in bm.verts], [tuple(v.index for v in f.verts) for f in bm.faces]); bm.free()
    me = bpy.data.meshes.new('bola%06d' % len(bpy.data.meshes)); me.from_pydata(_ico[sub][0], [], _ico[sub][1]); me.update()
    o = bpy.data.objects.new(me.name, me); o.location = B(*c); sc.collection.objects.link(o)
    o.scale = s if hasattr(s, '__len__') else (s, s, s)
    if rough:
        for v in o.data.vertices: v.co *= 1 + rough * noise.noise(v.co * 1.7 + Vector((seed*3.1, seed, 0)))
    o.data.materials.append(m)
    if not rough: o.data.polygons.foreach_set('use_smooth', [True]*len(o.data.polygons))
    return o

# ---- paja: miles de hebras sobre la superficie del techo ----
def straw(rows, cols, S, m, ln=.30, w=.011, lift=.026, bias=0, hole=None):
    """S(u,v)->Vector (ya en Blender): u a lo largo, v de 0 (cumbrera) a 1 (alero)"""
    V, F = [], []; rows = int(rows*1.25); cols = int(cols*1.7)
    for i in range(rows):
        for j in range(cols):
            u = (j + R.random()) / cols; v = min(1, (i + R.random()*.9) / rows)
            if bias: u = u*(1-bias) + bias*(1-math.cos(math.pi*u))/2
            p = S(u, v)
            if hole and hole(p): continue
            q = S(u, min(1.0, v + .06)); d = q - p
            if d.length < 1e-5: d = S(u, v) - S(u, v - .06)
            d.normalize(); e = S(min(1, u+.01), v) - S(max(0, u-.01), v)
            if e.length < 1e-6: continue
            e.normalize(); n = d.cross(e); n = n if n.z > 0 else -n
            d = (d + e * R.uniform(-.16, .16)).normalized(); L = ln * R.uniform(.6, 1.15); ww = w * R.uniform(.7, 1.4)
            a = p + n * (lift * R.uniform(.1, .5)); b = p + d * L + n * (lift * R.uniform(.7, 1.7)); k = len(V)
            V += [a - e*ww, a + e*ww, b + e*ww*.6, b - e*ww*.6]; F.append((k, k+1, k+2, k+3))
    return mesh('paja', V, F, m)

def surf(S, nu, nv, m):
    V = [S(i/nu, j/nv) for j in range(nv+1) for i in range(nu+1)]
    return mesh('techo', V, [(j*(nu+1)+i, j*(nu+1)+i+1, (j+1)*(nu+1)+i+1, (j+1)*(nu+1)+i) for j in range(nv) for i in range(nu)], m, True)

def oga(g, c, L, W, H, axis='x', dens=1, door=None):
    """oga guasu: casa larga de paja con bóveda y puntas redondeadas"""
    cx, cy = c
    def S(u, v, side=1):
        t = (u*2-1); end = (1 - abs(t)**3.2) ** (1/3.2) if abs(t) < 1 else 0
        a = v * math.pi/2 * .97; l = t * L/2; wd = math.sin(a) ** .85 * W/2 * end * side; z = H * (math.cos(a) ** .8) * (.55 + .45*end) * (1 if end > .02 else .3)
        return B(cx + l, cy + wd, z) if axis == 'x' else B(cx + wd, cy + l, z)
    for s in (1, -1):
        f = lambda u, v, s=s: S(u, v, s)
        def hole(p, s=s):
            a, o = (p.x-cx, -p.y-cy) if axis == 'x' else (-p.y-cy, p.x-cx); return s > 0 and abs(a) < .24 and o > 0 and p.z < H*.58+.12
        surf(f, 60, 14, g.under); straw(int(26*dens), int(210*L/3*dens), f, g.straw, bias=.75, hole=hole)
    for k in range(-3, 4):   # varas que sujetan la cumbrera
        l = k * L * .115; p = lambda s, z: (cx+l+s*.03, cy+s, z) if axis == 'x' else (cx+s, cy+l+s*.03, z)
        pole(p(-.22, H*.93), p(.12, H*1.12), .018, g.wood); pole(p(.22, H*.93), p(-.12, H*1.12), .018, g.wood)
    q = (lambda s: (cx+s, cy, H*1.06)) if axis == 'x' else (lambda s: (cx, cy+s, H*1.06)); pole(q(-L*.40), q(L*.40), .035, g.wood)
    # puerta con marco en el lado largo que mira a cámara
    dz = H*.52; o = W/2*.96
    P = (lambda a, z, k=0: (cx+a, cy+o+k, z)) if axis == 'x' else (lambda a, z, k=0: (cx+o+k, cy+a, z))
    x, y, _ = P(0, 0, -.1); box((x, y, 0), (.44, .34, dz) if axis == 'x' else (.34, .44, dz), g.dark)
    for a in (-.25, .25): pole(P(a, 0, .12), P(a, dz+.06, .06), .035, g.wood)
    pole(P(-.32, dz+.03, .1), P(.32, dz+.03, .1), .035, g.wood)

def cone_roof(g, c, r, z0, h, dens=1, p=.9):
    cx, cy = c
    S = lambda u, v: B(cx + math.cos(u*2*math.pi)*r*v, cy + math.sin(u*2*math.pi)*r*v, z0 + h*(1 - v**p))
    surf(S, 36, 8, g.under); straw(int(20*dens), int(260*r*dens), S, g.straw, ln=.26)
    pole((cx, cy, z0+h-.05), (cx, cy, z0+h+.16), .03, g.wood)

def gable(g, c, L, W, z0, h, axis, kind='straw', ov=.22, hip=0):
    cx, cy = c
    def S(u, v, s):
        t = (u-.5)*(L+2*ov); t *= 1 - hip*(1-v); w = v*(W/2+ov)*s; z = z0 + h*(1-v) - v*.03
        return B(cx+t, cy+w, z) if axis == 'x' else B(cx+w, cy+t, z)
    for s in (1, -1):
        f = lambda u, v, s=s: S(u, v, s); surf(f, 8, 4, g.under)
        if kind == 'straw': straw(22, int(80*L), f, g.straw)
        else:
            V, F = [], []; nc = int(L*13); nr = 13      # tejas curvas en hileras
            for i in range(nr):
                for j in range(nc):
                    k = len(V); u0, u1 = j/nc, (j+.94)/nc; v0, v1 = i/nr, min(1.02, (i+1.18)/nr); up = Vector((0,0,1))
                    for vv, lf in ((v0, .012), (v1, .05)):
                        for t in range(5): V.append(f(u0+(u1-u0)*t/4, vv) + up*(lf + .035*math.sin(math.pi*t/4)))
                    F += [(k+t, k+t+1, k+5+t+1, k+5+t) for t in range(4)]
            mesh('tejas', V, F, g.tile)
    if hip:
        for e in (1, -1):
            def H_(u, v, e=e):
                t = e*(L/2+ov)*(1 - hip*(1-v)); w = (u-.5)*2*v*(W/2+ov); z = z0+h*(1-v)-v*.03
                return B(cx+t, cy+w, z) if axis == 'x' else B(cx+w, cy+t, z)
            surf(H_, 6, 4, g.under); straw(20, int(70*W), H_, g.straw)
    r = (L/2+ov)*(1-hip); a = (cx-r, cy, z0+h+.04) if axis == 'x' else (cx, cy-r, z0+h+.04); b = (cx+r, cy, z0+h+.04) if axis == 'x' else (cx, cy+r, z0+h+.04)
    pole(a, b, .05, g.tile if kind != 'straw' else g.wood)

def person(g, x, y, cloth, a=0, s=1, step=0, prop=None, z=0):
    """a: hacia dónde mira, en radianes sobre la grilla (0 = +x)"""
    f = (math.cos(a), math.sin(a)); l = (-f[1], f[0]); P = lambda F, L, Z: (x+(f[0]*F+l[0]*L)*s, y+(f[1]*F+l[1]*L)*s, z+Z*s)
    k = math.sin(step*math.pi/2)*.075
    for sd in (1, -1):
        pole(P(0, .035*sd, .17), P(k*sd, .035*sd, .01), .026*s, g.skin, .02*s)
        pole(P(0, .075*sd, .33), P(-k*sd*.9+.02, .10*sd, .19), .02*s, g.skin, .017*s)
    pole(P(0,0,.12), P(0,0,.24), .072*s, cloth, .058*s, 10); pole(P(0,0,.24), P(0,0,.35), .055*s, cloth if R.random() < .5 else g.skin, .07*s, 10)
    ball(P(0,0,.42), .058*s, g.skin); ball(P(-.012,0,.435), .062*s, g.hair)
    pole(P(-.03,0,.46), P(-.05,0,.55), .014*s, g.red, .002)
    if prop == 'lanza': pole(P(.04,.13,0), P(.04,.13,.72), .012*s, g.wood)
    if prop == 'arco':
        pts = [P(.12, .02, .27+.2*math.sin(t)) for t in (-1.4,-.7,0,.7,1.4)]
        pts = [(q[0]+f[0]*.06*math.cos(t), q[1]+f[1]*.06*math.cos(t), q[2]) for q, t in zip(pts, (-1.4,-.7,0,.7,1.4))]
        for u, v in zip(pts, pts[1:]): pole(u, v, .009, g.wood)
    if prop == 'cesto': pole(P(0,0,.47), P(0,0,.56), .06*s, g.straw, .09*s, 12)

def fire(g, x, y, s=1):
    for k in range(9):
        t = k/9*2*math.pi; ball((x+.2*s*math.cos(t), y+.2*s*math.sin(t), .03), .055*s, g.stone, 1, .4, k)
    for k in range(4): pole((x+.14*s*math.cos(k*1.6), y+.14*s*math.sin(k*1.6), .02), (x, y, .16*s), .025*s, g.wood)
    pole((x, y, .05), (x, y, .34*s), .085*s, g.fire, .004); pole((x+.05*s, y+.03, .05), (x+.07*s, y+.02, .22*s), .05*s, g.fire, .003)

def flag(g, x, y, h, m):
    pole((x, y, 0), (x, y, h), .022, g.wood); box((x+.17, y, h-.24), (.32, .015, .2), m); box((x+.17, y, h-.16), (.322, .018, .045), g.gold)

def pot(g, x, y, s=.1): ball((x, y, s*.8), (s, s, s*.9), g.clay); pole((x, y, s*1.5), (x, y, s*1.9), s*.45, g.clay, s*.6)

# ---- cámara, luz y render ----
def camera(w, h, tile=(0,0), scale=2, dx=0, dy=0):
    """cuadro de w x h píxeles 1x; la baldosa dada cae en el centro, corrida dx,dy"""
    cd = bpy.data.cameras.new('iso'); cam = bpy.data.objects.new('iso', cd); sc.collection.objects.link(cam); sc.camera = cam
    cd.type = 'ORTHO'; cd.ortho_scale = max(w, h)/PPU; cd.clip_end = 400
    e = math.radians(30); back = Vector((math.cos(e)/math.sqrt(2), -math.cos(e)/math.sqrt(2), math.sin(e)))
    cam.rotation_euler = back.to_track_quat('Z', 'Y').to_euler(); q = back.to_track_quat('Z', 'Y')
    cam.location = B(*tile) + back*120 + q @ Vector((-dx/PPU, dy/PPU, 0))
    sc.render.resolution_x = int(w*scale); sc.render.resolution_y = int(h*scale); sc.render.resolution_percentage = 100

def light():
    # sol desde arriba a la izquierda de la pantalla: sombra corta hacia la derecha
    s = bpy.data.lights.new('sol', 'SUN'); s.energy = 4.6; s.angle = math.radians(2.2); s.color = (1, .90, .74)
    o = bpy.data.objects.new('sol', s); sc.collection.objects.link(o)
    o.rotation_euler = Vector((-.62, -.95, 1.35)).to_track_quat('Z', 'Y').to_euler()
    w = bpy.data.worlds.new('cielo'); sc.world = w; w.use_nodes = True
    w.node_tree.nodes['Background'].inputs[0].default_value = (.55, .70, 1, 1); w.node_tree.nodes['Background'].inputs[1].default_value = .75

def render(path, samples=64, transp=True):
    sc.render.engine = 'CYCLES'; c = sc.cycles; c.device = 'CPU'; c.samples = samples; c.use_adaptive_sampling = True; c.adaptive_threshold = .04
    c.max_bounces = 4; c.diffuse_bounces = 2; c.glossy_bounces = 1; c.transmission_bounces = 2; c.sample_clamp_indirect = 3
    c.use_denoising = True; c.denoiser = 'OPENIMAGEDENOISE'
    sc.render.film_transparent = transp; sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Medium High Contrast'; sc.view_settings.exposure = .18
    sc.render.image_settings.file_format = 'PNG'; sc.render.image_settings.color_mode = 'RGBA' if transp else 'RGB'; sc.render.image_settings.compression = 15
    sc.render.filepath = path; bpy.ops.render.render(write_still=True)

def catcher():
    o = mesh('piso', [(-30,-30,0),(30,-30,0),(30,30,0),(-30,30,0)], [(0,1,2,3)], mat('piso', (.2,.25,.08))); o.is_shadow_catcher = True
