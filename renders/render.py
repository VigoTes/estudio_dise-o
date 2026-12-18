"""Cuarto en 3D con los 9 paneles. Uso:
blender -b --factory-startup -P render.py -- geo.json carpeta_salida vista[,vista] ancho muestras [madera]
Vistas: escritorio, fondo, techo. Con "madera" el marco queda a la vista; sin ella, la tela lo forra."""
import bpy, bmesh, json, math, sys, random
from mathutils import Vector, Matrix

A = sys.argv[sys.argv.index('--') + 1:]
G = json.load(open(A[0], encoding='utf8')); SAL = A[1]; VISTAS = A[2].split(',')
ANCHO, MUESTRAS = int(A[3]), int(A[4]); MADERA = 'madera' in A[5:]
H = G['ALTURA']; SALA = [Vector(p) for p in G['SALA']]
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
random.seed(3)

# ---------- materiales ----------
def mat(nombre, color, rug=.6, metal=0, **k):
    m = bpy.data.materials.new(nombre); m.use_nodes = True
    b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (*color, 1); b.inputs['Roughness'].default_value = rug; b.inputs['Metallic'].default_value = metal
    for n, v in k.items(): b.inputs[n.replace('_', ' ')].default_value = v
    return m

def con_ruido(m, c1, c2, escala, bump=0, detalle=4, pos=(.35, .65)):
    t = m.node_tree; N, L = t.nodes, t.links; b = N['Principled BSDF']
    co = N.new('ShaderNodeTexCoord'); mp = N.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = escala
    n = N.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = 1; n.inputs['Detail'].default_value = detalle
    r = N.new('ShaderNodeValToRGB'); r.color_ramp.elements[0].color = (*c1, 1); r.color_ramp.elements[1].color = (*c2, 1)
    r.color_ramp.elements[0].position, r.color_ramp.elements[1].position = pos
    L.new(co.outputs['Object'], mp.inputs[0]); L.new(mp.outputs[0], n.inputs['Vector']); L.new(n.outputs[0], r.inputs[0]); L.new(r.outputs[0], b.inputs['Base Color'])
    if bump:
        u = N.new('ShaderNodeBump'); u.inputs['Strength'].default_value = bump; u.inputs['Distance'].default_value = .002
        L.new(n.outputs[0], u.inputs['Height']); L.new(u.outputs[0], b.inputs['Normal'])
    return m

pared = con_ruido(mat('pared', (.6, .6, .61), .85), (.60, .60, .61), (.64, .64, .65), (3, 3, 3))
azul = mat('azul', (.045, .058, .125), .85); carbon = con_ruido(mat('carbon', (.03, .03, .03), .8), (.022, .022, .023), (.04, .04, .042), (5, 5, 5))
blanco = mat('techo', (.78, .78, .77), .9)
roble = con_ruido(mat('roble', (.5, .3, .15), .5), (.30, .165, .075), (.50, .31, .16), (28, 28, 1.6), .15)
nogal = con_ruido(mat('nogal', (.2, .1, .05), .45), (.085, .042, .022), (.20, .105, .055), (1.6, 28, 28), .15)
nogal_v = con_ruido(mat('nogal_v', (.2, .1, .05), .45), (.085, .042, .022), (.20, .105, .055), (28, 28, 1.6), .15)
pino = con_ruido(mat('pino', (.6, .4, .2), .55), (.50, .31, .15), (.66, .46, .26), (30, 30, 2.5), .1)
zocalo = mat('zocalo', (.58, .42, .26), .5)
negro = mat('negro', (.012, .012, .013), .4); goma = mat('goma', (.02, .02, .021), .75)
metal = mat('metal', (.55, .56, .58), .3, 1); blancoP = mat('blancoP', (.8, .8, .8), .35)
laton = mat('laton', (.7, .7, .72), .25, 1)
tela = con_ruido(mat('tela', (.012, .012, .012), 1, Specular_IOR_Level=.12), (.007, .007, .0075), (.016, .016, .017), (420, 420, 420), .5, 2)
malla = con_ruido(mat('malla', (.02, .02, .02), .9), (.012, .012, .013), (.03, .03, .032), (300, 300, 300), .4, 2)
jean = con_ruido(mat('jean', (.03, .06, .13), .95, Specular_IOR_Level=.2), (.010, .018, .038), (.022, .036, .070), (90, 90, 90), .4, 5)
alfombra = con_ruido(mat('alfombra', (.1, .1, .1), 1), (.05, .05, .052), (.30, .29, .28), (2.6, 7, 5), .6, 6, (.38, .62))
pantalla = mat('pantalla', (.01, .01, .012), .15, Emission_Color=(.06, .09, .16, 1), Emission_Strength=.35)
vidrio = mat('vidrio', (1, 1, 1), 0, Transmission_Weight=1, IOR=1.01)

piso = mat('piso', (.3, .18, .1), .42)
t = piso.node_tree; N, L = t.nodes, t.links
co = N.new('ShaderNodeTexCoord'); br = N.new('ShaderNodeTexBrick'); br.inputs['Scale'].default_value = 1
for k, v in {'Brick Width': 1.2, 'Row Height': .14, 'Mortar Size': .0015, 'Color1': (.27, .155, .085, 1), 'Color2': (.37, .225, .13, 1), 'Mortar': (.09, .05, .03, 1)}.items(): br.inputs[k].default_value = v
mp = N.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (2, 35, 1); no = N.new('ShaderNodeTexNoise'); no.inputs['Scale'].default_value = 1
mx = N.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'; mx.inputs[0].default_value = .5
L.new(co.outputs['Object'], br.inputs[0]); L.new(co.outputs['Object'], mp.inputs[0]); L.new(mp.outputs[0], no.inputs['Vector'])
L.new(br.outputs[0], mx.inputs[6]); L.new(no.outputs[1], mx.inputs[7]); L.new(mx.outputs[2], N['Principled BSDF'].inputs['Base Color'])

# ---------- formas ----------
def objeto(nombre, me, m, bisel=0, suave=False):
    o = bpy.data.objects.new(nombre, me); sc.collection.objects.link(o); me.materials.append(m)
    if bisel:
        b = o.modifiers.new('b', 'BEVEL'); b.width = bisel; b.segments = 3; b.limit_method = 'ANGLE'
    if suave:
        for p in me.polygons: p.use_smooth = True
    return o

def prisma(nombre, pts, z0, z1, m, bisel=0, matriz=None):
    """Extruye un polígono plano entre z0 y z1"""
    bm = bmesh.new(); f = bm.faces.new([bm.verts.new((p[0], p[1], z0)) for p in pts])
    r = bmesh.ops.extrude_face_region(bm, geom=[f]); bmesh.ops.translate(bm, vec=(0, 0, z1 - z0), verts=[v for v in r['geom'] if isinstance(v, bmesh.types.BMVert)])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); me = bpy.data.meshes.new(nombre); bm.to_mesh(me); bm.free()
    o = objeto(nombre, me, m, bisel)
    if matriz: o.matrix_world = matriz
    return o

def caja(nombre, x0, x1, y0, y1, z0, z1, m, bisel=.003, matriz=None):
    c = Vector(((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2)); a, b, d = (x1 - x0) / 2, (y1 - y0) / 2, (z1 - z0) / 2
    o = prisma(nombre, [(-a, -b), (a, -b), (a, b), (-a, b)], -d, d, m, bisel)
    o.matrix_world = (matriz or Matrix()) @ Matrix.Translation(c); return o

def cilindro(nombre, a, b, r, m, r2=None, seg=28, matriz=None):
    a, b = Vector(a), Vector(b); bm = bmesh.new(); d = b - a
    bmesh.ops.create_cone(bm, cap_ends=True, segments=seg, radius1=r, radius2=r if r2 is None else r2, depth=d.length)
    me = bpy.data.meshes.new(nombre); bm.to_mesh(me); bm.free(); o = objeto(nombre, me, m, 0, True)
    o.modifiers.new('e', 'EDGE_SPLIT').split_angle = math.radians(40)
    o.matrix_world = (matriz or Matrix()) @ Matrix.Translation((a + b) / 2) @ d.to_track_quat('Z', 'Y').to_matrix().to_4x4(); return o

def marco_pared(w):
    """Ejes de una pared: X a lo largo desde su esquina "a", Y hacia adentro del cuarto, Z arriba"""
    a, b = Vector((*w['a'], 0)), Vector((*w['b'], 0)); u = (b - a).normalized(); n = Vector((-u.y, u.x, 0))
    if n.dot(Vector((1.8, 1.6, 0)) - a) < 0: n = -n
    M = Matrix.Identity(4); M.col[0][:3], M.col[1][:3], M.col[2][:3], M.col[3][:3] = u, n, (0, 0, 1), a
    return M, (b - a).length
W = {w['id']: (w, *marco_pared(w)) for w in G['PAREDES']}
grupo = {k: [] for k in W}  # para ocultar a la cámara la pared que queda a su espalda
def en(k, *a, **q):
    o = caja(*a, matriz=W[k][1], **q); grupo[k].append(o); return o

# ---------- cuarto ----------
fuera = [(-.3, -.3), (4.8, -.3), (4.8, 3.8), (-.3, 3.8)]
prisma('piso', G['SALA'], -.05, 0, piso); prisma('umbral', [(-.15, -.15), (3.1, -.15), (3.1, .01), (-.15, .01)], -.05, -.0005, piso); prisma('umbral', [(-.15, -.15), (3.1, -.15), (3.1, 0), (-.15, 0)], H, H + .05, blanco); cielo = prisma('techo', G['SALA'], H, H + .05, blanco)
g = .10
for k, m in (('3.44', pared), ('3.36', pared)): en(k, 'pared', -.01, W[k][2] + .01, -g, 0, 0, H, m, bisel=0)
en('2.11', 'centro', .35, 1.76, -g, 0, 0, H, azul, bisel=0); en('2.11', 'franja', -.01, .35, -g, .012, 0, H, carbon, bisel=0); en('2.11', 'franja', 1.76, 2.12, -g, .012, 0, H, carbon, bisel=0)
L12 = W['3.12'][2]; cosas = W['3.12'][0]['cosas']; p87, p75 = [c for c in cosas if c['t'] == 'Puerta']

def puerta(k, d0, d1, alto, m, manija):
    e = .045; en(k, 'hoja', d0 + e, d1 - e, -.05, -.015, 0, alto - e, m)
    for a, b, z0, z1 in ((d0, d0 + e, 0, alto), (d1 - e, d1, 0, alto), (d0 + e, d1 - e, alto - e, alto)): en(k, 'jamba', a, b, -.06, .012, z0, z1, pino)
    x = d0 + e + .06 if manija == 0 else d1 - e - .06; s = 1 if manija == 0 else -1
    grupo[k].append(cilindro('manija', (x, -.015, 1), (x, .035, 1), .011, metal, matriz=W[k][1])); grupo[k].append(cilindro('manija', (x - .008 * s, .035, 1), (x + .11 * s, .035, 1), .008, metal, matriz=W[k][1]))
# pared del fondo: tramo liso, puerta de 87, y la zona de listones con la puerta de 75 disimulada
en('3.12', 'liso', -.01, p87['de'], -g, 0, 0, H, pared, bisel=0); en('3.12', 'dintel', p87['de'], p87['a'], -g, 0, p87['alto'], H, pared, bisel=0)
puerta('3.12', p87['de'], p87['a'], p87['alto'], roble, 0)
en('3.12', 'fondo listones', p87['a'], L12 + .01, -g, -.02, 0, H, nogal_v, bisel=0)
x = p87['a'] + .008
while x < L12 - .02:
    junta = any(x - .004 < b < x + .034 for b in (p75['de'], p75['a']))
    dentro = p75['de'] < x < p75['a'] - .02
    if dentro: en('3.12', 'listón', x, x + .03, -.02, .008, .01, p75['alto'] - .003, roble, bisel=.002); en('3.12', 'listón', x, x + .03, -.02, .008, p75['alto'] + .003, H, roble, bisel=.002)
    else: en('3.12', 'listón', x, x + .03, -.02, .008, 0, H, roble, bisel=.002)
    x += .0449
for b in (p75['de'], p75['a']): en('3.12', 'junta', b - .004, b + .004, -.03, -.016, 0, p75['alto'], negro, bisel=0)
xm = p75['de'] + .07; grupo['3.12'] += [cilindro('manija', (xm, 0, 1), (xm, .045, 1), .011, metal, matriz=W['3.12'][1]), cilindro('manija', (xm - .008, .045, 1), (xm + .11, .045, 1), .008, metal, matriz=W['3.12'][1])]
i = cosas[0]; en('3.12', 'interruptor', i['de'], i['a'], 0, .009, 1.12, 1.20, blancoP); en('3.12', 'tecla', i['de'] + .035, i['a'] - .035, .009, .013, 1.135, 1.185, blancoP)
# puerta de 76 en la pared de 3.44: se apoya sobre el plano de la pared
p76 = W['3.44'][0]['cosas'][1]; M44 = W['3.44'][1]
en('3.44', 'hoja', p76['de'] + .045, p76['a'] - .045, 0, .008, 0, p76['alto'] - .045, roble)
for a, b, z0, z1 in ((p76['de'], p76['de'] + .045, 0, p76['alto']), (p76['a'] - .045, p76['a'], 0, p76['alto']), (p76['de'] + .045, p76['a'] - .045, p76['alto'] - .045, p76['alto'])): en('3.44', 'jamba', a, b, 0, .02, z0, z1, pino)
xm = p76['de'] + .11; grupo['3.44'] += [cilindro('manija', (xm, 0, 1), (xm, .05, 1), .011, metal, matriz=M44), cilindro('manija', (xm - .008, .05, 1), (xm + .11, .05, 1), .008, metal, matriz=M44)]
# ventana
v = W['1.48'][0]['cosas'][0]; LV = W['1.48'][2]; zv = v['alto']
for a, b, z0, z1 in ((-.01, v['de'], 0, H), (v['a'], LV + .01, 0, H), (v['de'], v['a'], zv, H)): en('1.48', 'muro', a, b, -g, 0, z0, z1, pared, bisel=0)
mv = (v['de'] + v['a']) / 2; en('1.48', 'umbral', 0, LV, -g, .003, -.05, .004, negro, bisel=0)
for a, b, z0, z1 in ((v['de'], v['de'] + .04, 0, zv), (v['a'] - .04, v['a'], 0, zv), (mv - .025, mv + .025, 0, zv), (v['de'], v['a'], 0, .05), (v['de'], v['a'], zv - .04, zv)): en('1.48', 'perfil', a, b, -.06, -.02, z0, z1, negro)
en('1.48', 'vidrio', v['de'] + .03, v['a'] - .03, -.043, -.037, .03, zv - .03, vidrio, bisel=0)
# zócalos
for k, a, b in (('3.44', 0, p76['de']), ('3.36', 0, W['3.36'][2]), ('2.11', 0, 2.11), ('3.12', 0, p87['de'])): en(k, 'zócalo', a, b, 0, .025 if k == '2.11' else .013, 0, .08, zocalo)

# ---------- paneles ----------
def panel(nombre, marco, lana, z0, z1, matriz=None):
    """z0 es la cara de atrás y z1 la que se ve"""
    if not MADERA: return prisma(nombre, marco, min(z0, z1), max(z0, z1), tela, .007, matriz)
    s = 1 if z1 > z0 else -1; a = z1 - s * .004
    prisma(nombre, lana, min(z0, a), max(z0, a), tela, .003, matriz); n = len(marco)
    for q in range(n): prisma(nombre + ' marco', [marco[q], marco[(q + 1) % n], lana[(q + 1) % n], lana[q]], min(z0, z1), max(z0, z1), pino_p, .0015, matriz)
pino_p = con_ruido(mat('pino_p', (.6, .4, .2), .55), (.46, .28, .13), (.62, .42, .23), (9, 9, 9), .08)
zt = H - .04  # cuelgan 4 cm: entran los travesaños
for q, p in enumerate(G['techo']): panel(f'P{q+1}', p['marco'], p['lana'], zt, zt - G['FONDO'])
for p in G['trav']: prisma('travesaño', p, zt, zt + .019, pino)
an, al, mc = G['ANCHO_P'] / 2, G['ALTO_P'] / 2, G['MARCO']; rect = lambda a, b: [(-a, -b), (a, -b), (a, b), (-a, b)]
for p in G['MUROS']:
    M = W[G['PAREDES'][p['pared']]['id']][1] @ Matrix.Translation((p['centro'], .03, p['abajo'] + al)) @ Matrix(((1, 0, 0, 0), (0, 0, 1, 0), (0, 1, 0, 0), (0, 0, 0, 1)))
    k = G['PAREDES'][p['pared']]['id']; antes = set(sc.objects)
    panel(p['n'], rect(an, al), rect(an - mc, al - mc), 0, G['FONDO'], M); grupo[k] += [o for o in sc.objects if o not in antes]

# ---------- muebles (a ojo, según la imagen de guía) ----------
prisma('alfombra', [(.45, .55), (2.75, .55), (2.75, 2.45), (.45, 2.45)], 0, .012, alfombra, .004)
caja('tablero', .30, 1.80, 2.80, 3.41, .715, .75, nogal); caja('costado', 1.765, 1.80, 2.82, 3.41, 0, .715, nogal_v); caja('faldón', .30, 1.765, 3.36, 3.38, .60, .715, nogal)
caja('mueble', .02, .42, 2.86, 3.41, 0, .70, nogal_v)
for q in range(3): caja('cajón', .42, .432, 2.875, 3.395, .03 + q * .222, .24 + q * .222, blancoP)
caja('mueble arriba', .02, .30, 2.84, 3.41, .70, .735, nogal)
caja('pc', .05, .24, 2.93, 3.33, .735, 1.14, blancoP, .008); caja('pc frente', .07, .22, 2.925, 2.931, .78, 1.10, negro)
cx = 1.055
caja('pantalla', cx - .41, cx + .41, 3.20, 3.225, .90, 1.26, negro, .006); caja('imagen', cx - .40, cx + .40, 3.197, 3.201, .91, 1.25, pantalla, 0)
cilindro('pie', (cx, 3.25, .75), (cx, 3.25, 1.05), .02, negro); caja('base', cx - .13, cx + .13, 3.14, 3.34, .75, .758, negro)
caja('teclado', cx - .22, cx + .22, 2.92, 3.05, .75, .768, goma, .005); caja('mouse', cx + .30, cx + .355, 2.93, 3.03, .75, .78, goma, .012)
for s in (.55, 1.55):
    R = Matrix.Translation((s, 3.10, 0)) @ Matrix.Rotation(math.radians(-20 if s < 1 else 20) * -1, 4, 'Z')
    R = Matrix.Translation((s, 3.10, 0)) @ Matrix.Rotation(math.radians(24 if s < 1 else -24), 4, 'Z')
    caja('parlante', -.085, .085, -.10, .10, .80, 1.08, negro, .008, matriz=R); caja('soporte', -.07, .07, -.08, .08, .75, .80, goma, .004, matriz=R)
    cilindro('woofer', (0, -.100, .895), (0, -.104, .895), .062, malla, matriz=R); cilindro('aro', (0, -.099, .895), (0, -.102, .895), .068, metal, matriz=R); cilindro('tweeter', (0, -.100, 1.02), (0, -.104, 1.02), .022, metal, matriz=R)
# silla
S = Matrix.Translation((cx, 2.33, 0)) @ Matrix.Rotation(math.radians(-14), 4, 'Z')
for q in range(5):
    a = math.radians(90 + 72 * q); d = Vector((math.cos(a), math.sin(a), 0)); cilindro('pata', d * .03 + Vector((0, 0, .12)), d * .31 + Vector((0, 0, .075)), .022, metal, .014, matriz=S)
    lado = Vector((-d.y, d.x, 0)); c = d * .31 + Vector((0, 0, .03)); cilindro('rueda', c - lado * .022, c + lado * .022, .03, goma, matriz=S)
cilindro('columna', (0, 0, .10), (0, 0, .42), .025, metal, matriz=S); caja('mecanismo', -.09, .09, -.12, .10, .40, .44, negro, matriz=S)
caja('asiento', -.25, .25, -.24, .25, .44, .52, malla, .035, matriz=S)
R = S @ Matrix.Translation((0, -.25, .50)) @ Matrix.Rotation(math.radians(10), 4, 'X')
o = caja('respaldo', -.22, .22, -.025, .025, .06, .66, malla, .024, matriz=R)
caja('alma', -.03, .03, -.06, -.02, -.10, .40, metal, .008, matriz=R)
for s in (-1, 1):
    cilindro('brazo', (s * .24, -.05, .44), (s * .30, -.03, .68), .013, metal, matriz=S); caja('apoyo', s * .30 - .035, s * .30 + .035, -.16, .12, .68, .705, goma, .012, matriz=S)
# puff
bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=5, radius=1)
for q in bm.verts:
    c = q.co; a = math.atan2(c.y, c.x); ab = max(0, c.z + .2); cost = 1 - .05 * (1 - abs(math.sin(a * 3.5))) ** 4  # costuras
    z = max(c.z, -.55) + .55; h = .40 + .22 * max(0, min(1, (c.y + .1) * 1.6))  # asiento bajo, respaldo alto
    q.co = Vector((c.x * .45 * cost, c.y * .43 * cost + .05 * ab, z / 1.55 * h * cost))
me = bpy.data.meshes.new('puff'); bm.to_mesh(me); bm.free(); o = objeto('puff', me, jean, 0, True)
pp = W['3.36'][1] @ Vector((1.50, .60, .012)); n = (W['3.36'][1].to_3x3() @ Vector((0, 1, 0))); o.matrix_world = Matrix.Translation(pp) @ Matrix.Rotation(math.atan2(-n.y, -n.x) - math.pi / 2, 4, 'Z')
tx = bpy.data.textures.new('arrugas', 'CLOUDS'); tx.noise_scale = .14; d = o.modifiers.new('d', 'DISPLACE'); d.texture = tx; d.strength = .018; d.texture_coords = 'GLOBAL'
# guitarra colgada, mástil hacia el techo
gt = W['3.36'][0]['cosas'][1]; MG = W['3.36'][1] @ Matrix.Translation(((gt['de'] + gt['a']) / 2, .045, 1.0)) @ Matrix(((1, 0, 0, 0), (0, 0, 1, 0), (0, 1, 0, 0), (0, 0, 0, 1)))
def curva(p, pasos=8):
    r = []; k = len(p)
    for q in range(k):
        a, b, c, d = (Vector(p[(q + j) % k]) for j in (-1, 0, 1, 2))
        for s in range(pasos): u = s / pasos; r.append(.5 * (2 * b + (c - a) * u + (2 * a - 5 * b + 4 * c - d) * u * u + (3 * b - a - 3 * c + d) * u ** 3))
    return r
cuerpo = [(0, .0), (.11, .02), (.16, .10), (.14, .18), (.115, .24), (.135, .32), (.125, .385), (.095, .37), (.06, .32), (0, .305), (-.055, .33), (-.085, .41), (-.125, .43), (-.145, .35), (-.12, .25), (-.145, .17), (-.16, .09), (-.10, .015)]
golpe = [(.02, .05), (.10, .07), (.115, .15), (.085, .23), (.10, .30), (.06, .30), (0, .29), (-.06, .31), (-.095, .33), (-.085, .24), (-.05, .16), (-.04, .10)]
prisma('guitarra', curva(cuerpo), 0, .042, negro, .008, MG); prisma('golpeador', curva(golpe), .042, .045, blancoP, .001, MG)
prisma('mástil', [(-.028, .27), (.028, .27), (.021, .80), (-.021, .80)], .030, .056, roble, .004, MG)
prisma('pala', curva([(-.021, .80), (.021, .80), (.045, .845), (.035, .93), (.03, .985), (-.005, .995), (-.03, .95), (-.028, .86)]), .030, .046, pino, .003, MG)
for q in range(14): prisma('traste', [(-.026, .33 + q * .033), (.026, .33 + q * .033), (.026, .332 + q * .033), (-.026, .332 + q * .033)], .056, .0575, laton, 0, MG)
for y in (.12, .185, .25): prisma('pastilla', [(-.04, y), (.04, y), (.04, y + .02), (-.04, y + .02)], .045, .053, blancoP, .003, MG)
prisma('puente', [(-.035, .065), (.035, .065), (.035, .10), (-.035, .10)], .045, .056, metal, .002, MG)
for q in range(6): x = -.017 + q * .0068; cilindro('cuerda', (x, .08, .0625), (x * .8, .81, .060), .0006, metal, seg=6, matriz=MG); cilindro('clavija', (-.025, .845 + q * .024, .038), (-.055, .845 + q * .024, .038), .006, metal, seg=10, matriz=MG)

# ---------- luz ----------
wd = bpy.data.worlds.new('w'); sc.world = wd; wd.use_nodes = True; wd.node_tree.nodes['Background'].inputs[0].default_value = (.72, .84, 1, 1); wd.node_tree.nodes['Background'].inputs[1].default_value = 1.4
def luz(tipo, pos, w, color, **k):
    l = bpy.data.lights.new('luz', tipo); l.energy = w; l.color = color
    for a, b in k.items(): setattr(l, a, b)
    o = bpy.data.objects.new('luz', l); sc.collection.objects.link(o); o.location = pos; o.visible_camera = False; o.visible_glossy = False; return o
# luz de día por la ventana y relleno suave en el centro del cuarto
Mv = W['1.48'][1]; c = Mv @ Vector((mv, -.35, 1.25)); o = luz('AREA', c, 70, (.88, .94, 1), shape='RECTANGLE', size=1.4, size_y=2.1); o.rotation_euler = (Mv.to_3x3() @ Vector((0, 1, -.1))).to_track_quat('-Z', 'Y').to_euler()
luz('POINT', (1.55, 1.45, 1.50), 42, (1, .93, .84), shadow_soft_size=.35)

# ---------- cámaras ----------
CAM = {  # posición, punto al que mira, lente en mm, pared que no tapa la vista
  'escritorio': ((1.55, -1.45, 1.45), (1.85, 2.8, 1.28), 20, '3.12'),
  'fondo': ((.85, 4.15, 1.62), (1.85, 0, 1.22), 21, '2.11'),
  'guitarra': ((-.75, .75, 1.45), (3.0, 2.15, 1.22), 20, '3.44'),
  'techo': ((1.75, -.95, .42), (1.72, 2.6, 1.72), 18, '3.12')}
r = sc.render; r.engine = 'CYCLES'; cy = sc.cycles; cy.samples = MUESTRAS; cy.use_denoising = True; cy.max_bounces = 8; cy.diffuse_bounces = 5; cy.adaptive_threshold = .02; cy.sample_clamp_indirect = 4
pr = bpy.context.preferences.addons['cycles'].preferences
for tipo in ('OPTIX', 'CUDA'):
    try:
        pr.compute_device_type = tipo; pr.get_devices(); ds = [d for d in pr.devices if d.type == tipo]
        if ds:
            for d in pr.devices: d.use = d.type == tipo
            cy.device = 'GPU'; print('Render con', tipo, ds[0].name); break
    except Exception as e: print(tipo, e)
r.resolution_x = ANCHO; r.resolution_y = int(ANCHO * .625); r.image_settings.file_format = 'JPEG'; r.image_settings.quality = 93
sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Medium High Contrast'; sc.view_settings.exposure = .55
muebles = [o for o in sc.objects if o.name.split('.')[0] in ('tablero', 'faldón', 'pantalla', 'imagen', 'pie', 'base', 'teclado', 'mouse', 'parlante', 'soporte', 'woofer', 'aro', 'tweeter', 'pc', 'pc frente', 'mueble', 'mueble arriba', 'costado', 'cajón')]
for vista in VISTAS:
    pos, mira, lente, oculta = CAM[vista]; cd = bpy.data.cameras.new(vista); cd.lens = lente; cd.clip_start = .02; co = bpy.data.objects.new(vista, cd); sc.collection.objects.link(co)
    co.location = pos; co.rotation_euler = (Vector(mira) - Vector(pos)).to_track_quat('-Z', 'Y').to_euler(); sc.camera = co
    for k, os_ in grupo.items():
        for o in os_: o.visible_camera = k != oculta
    for o in muebles: o.visible_camera = vista != 'fondo'
    r.filepath = f"{SAL}/{vista}{'_madera' if MADERA else ''}.jpg"; bpy.ops.render.render(write_still=True)
