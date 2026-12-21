# Sprites de los edificios de la aldea: cada uno se modela en 3D y se renderiza con la misma cámara
# que el terreno (ortográfica a 50°), con fondo transparente y su sombra. El punto (0,0,0) del modelo
# cae en el centro de la imagen: ahí va la base del edificio en el juego.
import sys, math, random
sys.path.insert(0, __file__.rsplit('/', 1)[0])
import bpy
from mathutils import Vector
from comun import *

which, SIZE, SAMPLES, OUTDIR = sys.argv[-4], int(sys.argv[-3]), int(sys.argv[-2]), sys.argv[-1]
CANVAS = 24   # unidades de ancho = 240 px en el juego

def casa_comunal(mm):
    oga(-3.2, 2.2, .18, 10, 5.2, 4.4, mm['thatch2'], mm)
    oga(3.6, 2.8, -.25, 10.5, 5.4, 4.6, mm['thatch'], mm)
    oga(.2, -1.2, .04, 13, 6.2, 5.4, mm['thatch'], mm)
    for k in range(5): person(-5 + k * 2.2, -5.2 + (k % 2) * .6, k, mm, .9)
    # ollas y fogón
    cyl((5.5, -3.4, .3), .45, .6, mm['wood2'], v=12); cyl((6.4, -3.0, .25), .35, .5, mm['ocre'], v=12)
def torre(mm):
    for x, y in [(-1.3, -1.3), (1.3, -1.3), (-1.3, 1.3), (1.3, 1.3)]:
        cyl((x * .8, y * .8, 4.5), .2, 9, mm['wood'], v=8)
    for z in (3, 6):
        for a in range(4):
            box((0, 0, z), (2.4, .12, .12), mm['wood'], rot=(0, 0, a * math.pi / 2 + math.pi / 4))
    box((0, 0, 9.05), (3.4, 3.4, .25), mm['wood2'])
    for x in (-1.6, 1.6):
        box((x, 0, 9.6), (.12, 3.4, .9), mm['wood'])
    c = cone((0, 0, 12.2), 2.6, 0, 5.0, mm['thatch'], v=24); shaggy(c, .08)
    for k in range(9): box((1.9, -1.0 + 0, .5 + k * 1), (.6, .08, .08), mm['wood'], rot=(0, 0, .1))
    cyl((1.9, -.7, 4.6), .07, 9.2, mm['wood'], v=6); cyl((1.9, .7, 4.6), .07, 9.2, mm['wood'], v=6)
    person(0, 0, 1, mm, .9)
    bpy.context.object.location.z += 9.1
def barracas(mm):
    oga(-1, 1.5, .05, 14, 5.6, 4.6, mm['thatch2'], mm)
    # patio de entrenamiento con cerco
    for k in range(13):
        x = -6 + k * 1.2; cyl((x, -3.8, .7), .1, 1.4, mm['wood'], v=6)
    cyl((1.2, -3.8, 1.1), .06, 14.4, mm['wood'], rot=(0, math.pi / 2, 0), v=6)
    # armero de lanzas y macanas
    for k in range(7):
        cyl((7.2 + k * .25, -.5, 1.8), .05, 3.6, mm['wood2'], rot=(.18, 0, 0), v=6); cone((7.2 + k * .25, -.18, 3.75), .12, 0, .5, mm['rock'], v=6)
    cyl((7.9, -.9, 1.1), .06, 2.2, mm['wood'], rot=(0, math.pi / 2, 0), v=6)
    cyl((-7.6, -1.5, 3), .1, 6, mm['wood'], v=6); box((-7.0, -1.5, 5.5), (1.2, .05, .8), mm['red'])
    for k in range(4): person(-4 + k * 2.4, -5.2, 1 if k % 2 else 3, mm)
def arqueros(mm):
    box((0, -1, .02), (15, 7, .04), mm['dirt'])
    for k in range(3):
        x = -4.5 + k * 4.5; cyl((x, 2, .9), .9, 1.6, mm['straw'], rot=(math.pi / 2, 0, 0), v=20)
        cyl((x, 1.18, .95), .55, .05, mm['cloth'][0], rot=(math.pi / 2, 0, 0), v=20); cyl((x, 1.15, .95), .32, .05, mm['red'], rot=(math.pi / 2, 0, 0), v=20)
        cyl((x, 1.12, .95), .1, .05, mm['dark'], rot=(math.pi / 2, 0, 0), v=12)
    for k in range(3): person(-4.5 + k * 4.5, -4.5, 2, mm)
    cone((6.8, 3, 1.7), 1.9, 0, 2.6, mm['thatch'], v=20); cyl((6.8, 3, .3), 1.5, .6, mm['wattle'], v=20)
def curacion(mm):
    cone_hut(0, 1, 3.2, 4.2, 1.6, mm, mm['thatch'])
    for k in range(10):  # huerta de hierbas
        a = -2.5 + (k % 5) * 1.2; b = -3 - (k // 5) * 1.1
        bumpy((a + 3.5, b, .35), (.45, .45, .4), mm['leaf3'] if k % 2 else mm['leaf2'], amt=.12, sc=.4, sub=2)
    cyl((-4.2, -1, 1), .08, 2, mm['wood'], v=6); cyl((-2.6, -1, 1), .08, 2, mm['wood'], v=6); cyl((-3.4, -1, 1.95), .05, 1.8, mm['wood'], rot=(0, math.pi / 2, 0), v=6)
    for k in range(4): bumpy((-4 + k * .5, -1, 1.6), (.12, .12, .3), mm['leaf2'], amt=.05, sc=.4, sub=1)
    cyl((2.6, -2.2, .3), .5, .6, mm['ocre'], v=14); person(1.3, -2.8, 0, mm)
def puerto(mm):
    for k in range(6):
        y = -k * 1.6; cyl((-1, y, -.3), .12, 2.4, mm['wood'], v=6); cyl((1, y, -.3), .12, 2.4, mm['wood'], v=6)
    box((0, -4, .55), (2.6, 9.4, .2), mm['wood2'])
    for k in range(4): canoe(3 + (k % 2) * 2.2, -1.5 - k * 2.2, .3 + k * .05, mm, z=.05)
    for k in range(5): cyl((-3.5 + k * .35, 1.5, 1.2), .03, 2.4, mm['wood'], v=5)  # palos con redes
    box((-2.8, 1.5, 1.6), (2, .03, 1.4), mm['straw'])
    person(.2, -6.5, 0, mm); person(-.4, -2, 3, mm)
def universidad(mm):
    teja = mat('teja', (.42,.14,.07), tex='wave', tex2=(.62,.26,.12), scale=40, bump=.5)
    ocre = mat('adobe_ocre', (.78,.60,.38), tex='noise', tex2=(.88,.74,.52), scale=6, bump=.2)
    gable(0, 1, 0, 11, 5.5, 3, 3.0, ocre, teja, mm, porch=True, posts=7)
    box((5.2, -1.6, 4.2), (1.4, .8, 2.6), ocre); box((5.2, -1.6, 5.6), (1.6, 1.0, .25), teja)   # espadaña con campana
    cyl((5.2, -2.05, 4.3), .32, .5, mm['ocre'], rot=(math.pi/2, 0, 0), v=12)
    box((-6.8, -2.5, .5), (1.4, 1.4, 1), mm['wood2']); person(-3, -4.6, 0, mm); person(-1.6, -4.8, 3, mm); person(2.5, -4.6, 1, mm)
def templo(mm):
    oga(0, 1.5, math.pi / 2 - .05, 10, 6.5, 7, mm['thatch'], mm)
    cols = [mm['red'], mm['ocre'], mm['blue'], mm['ocre'], mm['red']]
    for k in range(5):
        x = -3 + k * 1.5; cyl((x, -3.6, 1.4), .08, 2.8, mm['wood'], v=6)
        cone((x, -3.6, 3.0), .22, 0, .9, cols[k], v=8)
    cyl((0, -6.2, .2), .8, .4, mm['rock'], v=14); cone((0, -6.2, .9), .55, 0, 1.3, mm['fire'], v=10)
    bpy.ops.object.light_add(type='POINT', location=(0, -6.2, 1.6)); bpy.context.object.data.energy = 300; bpy.context.object.data.color = (1, .55, .2)
    for k in range(6): a = k / 6 * math.pi * 2; person(math.cos(a) * 2.2, -6.2 + math.sin(a) * 1.6, k, mm, .9)
def cabildo(mm):
    gable(0, 1.5, 0, 12, 6, 3.4, 3.6, mm['adobe'], mm['thatch2'], mm, porch=True, posts=7)
    box((0, -2.6, 3.4), (12.4, .1, .35), mm['red'])
    cyl((-7.6, -2.5, 3.5), .09, 7, mm['wood'], v=6); box((-6.9, -2.5, 6.4), (1.4, .05, .9), mm['red']); box((-6.9, -2.48, 6.65), (1.4, .05, .25), mm['ocre'])
    for k in range(5): person(-4 + k * 2, -5 + (k % 2) * .5, k, mm)
def aldea_vecina(mm):
    oga(-2.6, 1.2, .3, 7, 3.6, 3.2, mm['thatch'], mm); oga(2.8, 1.8, -.3, 7.4, 3.8, 3.4, mm['thatch2'], mm); oga(.2, -1.8, 0, 8, 4, 3.6, mm['thatch'], mm)
    cyl((5.2, -1.8, 2.5), .08, 5, mm['wood'], v=6)

B = dict(casa_comunal=casa_comunal, torre=torre, barracas=barracas, arqueros=arqueros, curacion=curacion,
         puerto=puerto, universidad=universidad, templo=templo, cabildo=cabildo, aldea_vecina=aldea_vecina)
for name in (B if which == 'todos' else which.split(',')):
    sc = reset(3); mm = M()
    B[name](mm)
    shadow_catcher(80)
    light(sc, strength=3.0, sky=(.62, .66, .74), sky_s=.55, az=-140, el=38)
    ortho_cam(sc, (0, 0, 0), CANVAS)
    render_setup(sc, SIZE, int(SIZE * 200 / 240), SAMPLES, OUTDIR + '/' + name + '.png', transparent=True, line=SIZE / 480 * 1.1)
    bpy.ops.render.render(write_still=True)
    print('OK', name)
