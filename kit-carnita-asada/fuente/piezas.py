"""Piezas 3D del Kit Carnita Asada. Todo lo redondo se genera como sólido de revolución:
un perfil (r, z) que gira sobre su eje. Unidades libres; Z hacia arriba, la cámara mira hacia +Y."""
import math, random
import bpy, bmesh
import numpy as np
from mathutils import Vector, Matrix, Euler

TAU = 2 * math.pi
ROJO, NEGRO, CREMA = '#D92323', '#1C1C1C', '#F7F1E8'


# ---------- materiales ----------
def lin(h):
    if not isinstance(h, str): return tuple(h)
    c = [int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    return tuple(x / 12.92 if x <= .04045 else ((x + .055) / 1.055) ** 2.4 for x in c)


def mat(nombre, color, rug=.4, metal=0., coat=0., trans=0., emi=0., sub=0., ior=1.5, alfa=1.):
    m = bpy.data.materials.get(nombre)
    if m: return m
    m = bpy.data.materials.new(nombre); m.use_nodes = True
    b = next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'); c = lin(color) + (1,)
    for k, v in {'Base Color': c, 'Roughness': rug, 'Metallic': metal, 'Coat Weight': coat, 'Coat Roughness': .06, 'Transmission Weight': trans,
                 'IOR': ior, 'Emission Color': c, 'Emission Strength': emi, 'Subsurface Weight': sub, 'Alpha': alfa}.items(): b.inputs[k].default_value = v
    if sub: b.inputs['Subsurface Radius'].default_value = (.12, .05, .03)
    return m


def nodos(m):
    t = m.node_tree; return t, next(n for n in t.nodes if n.type == 'BSDF_PRINCIPLED')


def ruido(m, c1, c2, escala=6., detalle=5., contraste=(.35, .65), relieve=0., coord='Object'):
    """Mezcla dos colores con ruido y, si se pide, le da relieve."""
    t, b = nodos(m); N = t.nodes.new; L = t.links.new
    co, no, ra = N('ShaderNodeTexCoord'), N('ShaderNodeTexNoise'), N('ShaderNodeValToRGB')
    no.inputs['Scale'].default_value = escala; no.inputs['Detail'].default_value = detalle
    ra.color_ramp.elements[0].position, ra.color_ramp.elements[1].position = contraste
    ra.color_ramp.elements[0].color, ra.color_ramp.elements[1].color = lin(c1) + (1,), lin(c2) + (1,)
    L(co.outputs[coord], no.inputs['Vector']); L(no.outputs['Fac'] if 'Fac' in no.outputs else no.outputs[0], ra.inputs[0]); L(ra.outputs[0], b.inputs['Base Color'])
    if relieve:
        bu = N('ShaderNodeBump'); bu.inputs['Strength'].default_value = relieve; bu.inputs['Distance'].default_value = .05
        L(no.outputs[0], bu.inputs['Height']); L(bu.outputs[0], b.inputs['Normal'])
    return ra


# ---------- perfiles ----------
def perfil(pts, pasos=7):
    """Polilínea (r, z[, radio]) con esquinas redondeadas."""
    P = [np.array(p[:2], float) for p in pts]; R = [p[2] if len(p) > 2 else 0 for p in pts]; out = [P[0]]
    for i in range(1, len(P) - 1):
        a, b, c = P[i - 1], P[i], P[i + 1]; u, v = a - b, c - b; lu, lv = np.linalg.norm(u), np.linalg.norm(v)
        r = min(R[i], lu * .47, lv * .47)
        if r <= 1e-5: out += [b]; continue
        p, q = b + u / lu * r, b + v / lv * r; out += [p + u / lu * r * .04]
        out += [(1 - s) ** 2 * p + 2 * s * (1 - s) * b + s * s * q for s in np.linspace(0, 1, pasos)]; out += [q + v / lv * r * .04]
    out += [P[-1]]; return np.array(out)


def remuestrea(p, n):
    d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]; s = np.linspace(0, d[-1], n)
    return np.c_[np.interp(s, d, p[:, 0]), np.interp(s, d, p[:, 1])]


# ---------- sólido de revolución ----------
def _malla(nombre, v, caras, mats, idx=None, uv=None, liso=True, angulo=.7):
    me = bpy.data.meshes.new(nombre); me.from_pydata([tuple(map(float, x)) for x in v], [], [tuple(map(int, c)) for c in caras])
    for m in mats: me.materials.append(m)
    if idx is not None: me.polygons.foreach_set('material_index', np.asarray(idx, np.int32))
    if uv is not None:
        capa = me.uv_layers.new(name='UV'); lo = np.zeros(len(me.loops), np.int32); me.loops.foreach_get('vertex_index', lo)
        capa.data.foreach_set('uv', np.asarray(uv, np.float32)[lo].ravel())
    me.polygons.foreach_set('use_smooth', np.full(len(me.polygons), liso)); me.update()
    if liso: me.set_sharp_from_angle(angle=angulo)
    o = bpy.data.objects.new(nombre, me); bpy.context.scene.collection.objects.link(o); return o


def revoluciona(nombre, p, m, ang=TAU, seg=144, corte=None, ini=-math.pi / 2, aplasta=1.):
    """Gira el perfil p (n,2) un ángulo 'ang'. Si no cierra la vuelta, tapa los dos cortes con el material 'corte'."""
    p = np.asarray(p, float); cerrado = ang >= TAU - 1e-4; k = max(int(seg * ang / TAU), 2); n = len(p)
    a = ini + np.linspace(0, ang, k + 1); v = np.stack([np.outer(np.cos(a), p[:, 0]), np.outer(np.sin(a), p[:, 0]) * aplasta, np.tile(p[:, 1], (k + 1, 1))], 2).reshape(-1, 3)
    z0, z1 = p[:, 1].min(), p[:, 1].max(); uv = np.stack([np.repeat(np.linspace(0, ang / TAU, k + 1), n), np.tile((p[:, 1] - z0) / max(z1 - z0, 1e-6), k + 1)], 1)
    c, idx = [], []
    for i in range(k):
        for j in range(n - 1): c.append((i * n + j, (i + 1) * n + j, (i + 1) * n + j + 1, i * n + j + 1)); idx.append(0)
    mats = [m]
    if not cerrado:
        mats.append(corte or mat('corte', '#D81818', .6, emi=.25))
        c.append(tuple(range(n))); idx.append(1); c.append(tuple(k * n + j for j in range(n))[::-1]); idx.append(1)
    return _malla(nombre, v, c, mats, idx, uv)


def tubo(nombre, pts, r, m, res=3, conico=None, ciclo=False):
    cu = bpy.data.curves.new(nombre, 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = r; cu.bevel_resolution = res; cu.use_fill_caps = True
    s = cu.splines.new('POLY'); s.points.add(len(pts) - 1); s.use_cyclic_u = ciclo; s.use_smooth = True
    for i, q in enumerate(pts): s.points[i].co = (*map(float, q), 1); s.points[i].radius = 1 if conico is None else float(conico[i])
    cu.materials.append(m); o = bpy.data.objects.new(nombre, cu); bpy.context.scene.collection.objects.link(o); return o


def linea_generatriz(p, ang, hasta=1., r=.024, ini=-math.pi / 2, aplasta=1.):
    """La línea roja: el perfil, dibujado hasta la fracción 'hasta' y parado en el ángulo 'ang'."""
    q = remuestrea(p, 90); q = q[:max(int(90 * hasta), 2)]; a = ini + ang
    m = mat('linea', '#D81818', 1., emi=.55)
    return tubo('generatriz', [(r_ * math.cos(a), r_ * math.sin(a) * aplasta, z) for r_, z in q], r, m, 2)


def eje(z0, z1, r=.008, paso=.13):
    m = mat('eje', '#8A8078', .8, emi=.1); os = []; z = z0
    while z < z1: os.append(tubo('eje', [(0, 0, z), (0, 0, min(z + paso * .55, z1))], r, m, 1)); z += paso
    return os


def barrido(nombre, p, m, u, aplasta=1., grosor=.02, seg=144):
    """Animación completa del sólido: u de 0 a .3 dibuja el perfil, de .3 a 1 lo gira hasta cerrar. Regresa los objetos."""
    if u >= 1: return [revoluciona(nombre, p, m, aplasta=aplasta, seg=seg)]
    if u < .3: return [linea_generatriz(p, 0, max(u / .3, .04), grosor, aplasta=aplasta)]
    g = (u - .3) / .7; g = g * g * (3 - 2 * g); a = max(g * TAU, .02)
    return [revoluciona(nombre, p, m, a, aplasta=aplasta, seg=seg), linea_generatriz(p, a, 1, grosor, aplasta=aplasta)]


# ---------- utilidades ----------
def caja(nombre, dim, m, bisel=.05, seg=4):
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1); bmesh.ops.scale(bm, vec=dim, verts=bm.verts)
    if bisel: bmesh.ops.bevel(bm, geom=bm.edges[:], offset=bisel, segments=seg, profile=.5, affect='EDGES')
    me = bpy.data.meshes.new(nombre); bm.to_mesh(me); bm.free(); me.materials.append(m); me.polygons.foreach_set('use_smooth', [True] * len(me.polygons)); me.set_sharp_from_angle(angle=.9)
    o = bpy.data.objects.new(nombre, me); bpy.context.scene.collection.objects.link(o); return o


def cilindro(nombre, a, b, r, m, res=5): return tubo(nombre, [a, b], r, m, res)


def grupo(nombre, objs, loc=(0, 0, 0), rot=(0, 0, 0), esc=1.):
    g = bpy.data.objects.new(nombre, None); bpy.context.scene.collection.objects.link(g)
    for o in objs:
        if o.parent is None: o.parent = g
    g.location = loc; g.rotation_euler = rot; g.scale = (esc,) * 3 if not hasattr(esc, '__len__') else esc; return g


def limpia():
    for o in list(bpy.data.objects): bpy.data.objects.remove(o, do_unlink=True)
    for col in (bpy.data.meshes, bpy.data.curves, bpy.data.lights, bpy.data.cameras):
        for x in list(col):
            if x.users == 0: col.remove(x)


# ---------- ASADOR ----------
def _arco(R, h, z0, n=22, hacia=1):
    a = np.linspace(0, math.pi / 2, n)[::hacia]; return [(R * math.sin(t), z0 + h * (1 - math.cos(t))) for t in a]


def perfil_asador():
    fuera = _arco(1.3, .92, .9); borde = [(1.3, 1.86), (1.37, 1.875), (1.37, 1.93), (1.25, 1.93)]
    return np.array(fuera + borde + _arco(1.24, .86, .97, hacia=-1))


def esmalte(): return mat('esmalte_rojo', '#C81414', .22, coat=.8)
def cromo(): return mat('cromo', '#D9DADC', .18, metal=1.)
def negro_plastico(): return mat('plastico_negro', '#161617', .38, coat=.25)


def parrilla(R=1.23, z=1.9, m=None, paso=.105):
    m = m or cromo(); os = [tubo('aro', [(R * math.cos(a), R * math.sin(a), z) for a in np.linspace(0, TAU, 73)[:-1]], .02, m, 3, ciclo=True)]
    for x in np.arange(-R + paso * .8, R - .03, paso):
        y = math.sqrt(R * R - x * x); os.append(tubo('varilla', [(x, -y, z), (x, y, z)], .0125, m, 2))
    for y in (-.55, .55): x = math.sqrt(R * R - y * y); os.append(tubo('travesano', [(-x, y, z - .025), (x, y, z - .025)], .018, m, 2))
    return os


def parrilla_sucia(frente):
    """Material de la parrilla: a la izquierda de 'frente' (en X) ya está limpia."""
    m = bpy.data.materials.get('parrilla_sucia')
    if not m:
        m = mat('parrilla_sucia', '#D9DADC', .18, metal=1.); t, b = nodos(m); N, L = t.nodes.new, t.links.new
        g, se, no, su, mr, va = N('ShaderNodeNewGeometry'), N('ShaderNodeSeparateXYZ'), N('ShaderNodeTexNoise'), N('ShaderNodeMath'), N('ShaderNodeMapRange'), N('ShaderNodeValue'); va.name = 'frente'
        no.inputs['Scale'].default_value = 9; L(g.outputs['Position'], se.inputs[0]); L(g.outputs['Position'], no.inputs[0]); r = N('ShaderNodeMath'); r.operation = 'MULTIPLY_ADD'; r.inputs[1].default_value = .30; r.inputs[2].default_value = -.15
        L(no.outputs[0], r.inputs[0]); su.operation = 'ADD'; L(se.outputs['X'], su.inputs[0]); L(r.outputs[0], su.inputs[1]); re = N('ShaderNodeMath'); re.operation = 'SUBTRACT'; L(su.outputs[0], re.inputs[0]); L(va.outputs[0], re.inputs[1])
        mr.inputs[1].default_value = -.03; mr.inputs[2].default_value = .03; L(re.outputs[0], mr.inputs[0])
        c = N('ShaderNodeMix'); c.data_type = 'RGBA'; R = [x for x in c.inputs if x.type == 'RGBA']; R[0].default_value = lin('#E8E9EB') + (1,); R[1].default_value = lin('#1B120D') + (1,); L(mr.outputs[0], c.inputs[0]); L([x for x in c.outputs if x.type == 'RGBA'][0], b.inputs['Base Color'])
        for ent, a0, a1 in (('Metallic', 1, 0), ('Roughness', .16, .9)): q = N('ShaderNodeMapRange'); q.inputs[3].default_value, q.inputs[4].default_value = a0, a1; L(mr.outputs[0], q.inputs[0]); L(q.outputs[0], b.inputs[ent])
    m.node_tree.nodes['frente'].outputs[0].default_value = frente; return m


def carbon():
    rnd = random.Random(5); os = []; m = bpy.data.materials.get('carbon')
    if not m:
        m = mat('carbon', '#1A1413', .9); t, b = nodos(m); N, L = t.nodes.new, t.links.new
        co, no, ra = N('ShaderNodeTexCoord'), N('ShaderNodeTexNoise'), N('ShaderNodeValToRGB'); no.inputs['Scale'].default_value = 3.2; no.inputs['Detail'].default_value = 4
        e = ra.color_ramp.elements; e[0].position, e[1].position = .46, .66; e[0].color, e[1].color = (0, 0, 0, 1), lin('#FF3A00') + (1,)
        L(co.outputs['Object'], no.inputs[0]); L(no.outputs[0], ra.inputs[0]); L(ra.outputs[0], b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value = 3.4
    me = bpy.data.meshes.new('carbon'); bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=2, radius=.15)
    for v in bm.verts: v.co *= .8 + .4 * rnd.random()
    bm.to_mesh(me); bm.free(); me.materials.append(m)
    for i in range(95):
        r, a = 1.02 * math.sqrt(rnd.random()), rnd.random() * TAU; o = bpy.data.objects.new('carbon', me); bpy.context.scene.collection.objects.link(o)
        o.location = (r * math.cos(a), r * math.sin(a), 1.5 + .1 * rnd.random()); o.rotation_euler = [rnd.random() * 6 for _ in range(3)]; o.scale = [.7 + .6 * rnd.random()] * 3; os.append(o)
    return os


def _carne_mat():
    m = bpy.data.materials.get('carne')
    if m: return m
    m = mat('carne', '#7A3A22', .42, coat=.35); t, b = nodos(m); N, L = t.nodes.new, t.links.new
    ra = ruido(m, '#5A2413', '#A65A34', 4.5, 6, (.3, .72), .55)
    co, mp, wv, r2, mx = N('ShaderNodeTexCoord'), N('ShaderNodeMapping'), N('ShaderNodeTexWave'), N('ShaderNodeValToRGB'), N('ShaderNodeMix')
    mp.inputs['Rotation'].default_value = (0, 0, .75); wv.inputs['Scale'].default_value = 1.75; wv.inputs['Distortion'].default_value = .7; wv.inputs['Detail'].default_value = 1
    r2.color_ramp.elements[0].position, r2.color_ramp.elements[1].position = .10, .24
    r2.color_ramp.elements[0].color, r2.color_ramp.elements[1].color = (.012, .006, .004, 1), (1, 1, 1, 1)
    mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'; mx.inputs[0].default_value = .92
    L(co.outputs['Object'], mp.inputs[0]); L(mp.outputs[0], wv.inputs[0]); L(wv.outputs[0], r2.inputs[0])
    A = [s for s in mx.inputs if s.type == 'RGBA']; L(ra.outputs[0], A[0]); L(r2.outputs[0], A[1]); L([s for s in mx.outputs if s.type == 'RGBA'][0], b.inputs['Base Color']); return m


def carne(contorno, alto=.11, semilla=1):
    """Corte de carne: contorno polar deformado, con orilla redonda."""
    rnd = np.random.default_rng(semilla); na, nr = 72, 12; v, c = [], []; f = rnd.uniform(0, 6, 4)
    def R(a): return np.interp(a % TAU, np.linspace(0, TAU, len(contorno) + 1), contorno + [contorno[0]]) * (1 + .025 * math.sin(5 * a + f[0]) + .015 * math.sin(11 * a + f[1]))
    for s in range(nr * 2):
        t = s / (nr * 2 - 1) * math.pi; e = math.sin(t) ** .32 if 0 < t < math.pi else 0; z = alto * math.copysign(abs(math.cos(t)) ** .6, -math.cos(t))
        for i in range(na):
            a = i / na * TAU; r = R(a) * e; x, y = r * math.cos(a), r * math.sin(a); v.append((x, y, z + alto * (1 + .22 * math.sin(4 * x + f[2]) * math.cos(5 * y + f[3]))))
    for s in range(nr * 2 - 1):
        for i in range(na): j = (i + 1) % na; c.append((s * na + i, s * na + j, (s + 1) * na + j, (s + 1) * na + i))
    return _malla('carne', v, c, [_carne_mat()], angulo=3.)


def cebollita(largo=.95):
    m1 = mat('cebolla', '#F4EFDD', .3, coat=.4); ruido(m1, '#F6F1E2', '#D8C08E', 7, 3, (.45, .8)) if not m1.get('ok') else 0; m1['ok'] = 1
    p = perfil([(0, 0), (.05, .0, .02), (.12, .10, .09), (.115, .2, .09), (.045, .33, .08), (.04, .45, .02), (0, .45)]); os = [revoluciona('bulbo', p, m1, seg=40)]
    v = mat('rabo', '#3F8F2B', .4, coat=.2)
    for k, (dx, dy) in enumerate(((.05, .02), (-.06, .03), (.01, -.04))):
        s = np.linspace(0, 1, 14); os.append(tubo('rabo', [(dx * 3 * t * t, dy * 2 * t, .40 + largo * t) for t in s], .034, v, 3, 1 - .75 * s ** 2))
    return os


def chile(largo=.62):
    s = np.linspace(0, 1, 26); m = mat('chile', '#2E7D1E', .22, coat=.8)
    if not m.get('ok'): ruido(m, '#2F8420', '#173B0E', 5, 4, (.52, .7)); m['ok'] = 1
    r = np.interp(s, [0, .06, .2, .6, .9, 1], [.55, .9, 1, .85, .4, .08]); c = tubo('chile', [(.10 * math.sin(2.2 * t), 0, largo * t) for t in s], .085, m, 6, r)
    return [c, tubo('rabito', [(0, 0, .01), (-.02, 0, -.08), (-.05, 0, -.14)], .018, mat('rabito', '#6C8A3A', .6), 3)]


def asador(u=1., lleno=1., comida=True, brasa=1., reja=None):
    """u anima el barrido del cuerpo; 'lleno' hace aparecer parrilla, patas y comida."""
    p = perfil_asador(); os = barrido('cuerpo', p, esmalte(), u, grosor=.028)
    if lleno <= 0: return os
    k = lleno
    pata = mat('pata', '#2A2A2C', .35, metal=.6)
    for i, a in enumerate((-.62, math.pi + .62, math.pi / 2)):
        x0, y0, x1, y1 = .82 * math.cos(a), .82 * math.sin(a), 1.12 * math.cos(a), 1.12 * math.sin(a); z = 1.14 * (1 - k); os.append(cilindro('pata', (x0, y0, 1.14), (x0 + (x1 - x0) * k, y0 + (y1 - y0) * k, max(z, .04)), .045, pata))
        if k > .95: os.append(revoluciona('pie', perfil([(0, 0), (.075, 0, .03), (.075, .09, .03), (0, .09)]), negro_plastico(), seg=24)); os[-1].location = (x1, y1, 0)
    os += [tubo('mango', [(-.34, -1.36, 1.62), (-.34, -1.52, 1.62), (.34, -1.52, 1.62), (.34, -1.36, 1.62)], .04, negro_plastico(), 5)] if k > .95 else []
    os += parrilla(m=reja) + carbon()
    if comida:
        def pone(objs, x, y, z, rot, e=1.): os.append(grupo('comida', objs, (x, y, z + (1 - min(k * 1.0, 1)) * 1.6), rot, e)); return os
        pone([carne([.56, .5, .4, .36, .5, .58, .47, .40], .085, 1)], -.42, .30, 1.92, (0, 0, .35)); pone([carne([.50, .42, .36, .46, .53, .40, .36, .44], .08, 7)], .46, -.36, 1.92, (0, 0, -.5))
        for i, (x, y, r) in enumerate(((.18, .58, -.95), (.30, .78, -1.05), (.10, .38, -.85))): pone(cebollita(.5), x, y, 1.99, (0, math.pi / 2, r + .75))
        for i, (x, y, r) in enumerate(((-.82, -.30, .4), (-.62, -.55, .7), (-.42, -.78, .55))): pone(chile(.56), x, y, 1.99, (0, math.pi / 2, r - 1.0))
    l = bpy.data.lights.new('brasa', 'POINT'); l.energy = 55 * brasa * k; l.color = (1, .32, .06); l.shadow_soft_size = .5; lo = bpy.data.objects.new('brasa', l); lo.location = (0, 0, 1.72); bpy.context.scene.collection.objects.link(lo); os.append(lo)
    return os


# ---------- TAZÓN DE BOTANA ----------
def tazon(u=1., papas=1.):
    m = mat('barro', '#FBF6EC', .25, coat=.6)
    p = perfil([(0, 0), (.34, 0, .03), (.36, .06, .04), (.52, .14, .2), (.80, .52, .1), (.83, .60, .03), (.78, .60, .02), (.50, .20, .2), (0, .12)])
    os = barrido('tazon', p, m, u)
    if u >= 1: f = perfil([(.715, .385), (.78, .475)]); f[:, 0] += .012; os.append(revoluciona('franja', f, mat('franja', ROJO, .3, coat=.5)))
    if papas <= 0: return os
    pm = mat('papa', '#FFC94A', .45, coat=.2)
    if not pm.get('ok'): ruido(pm, '#FFD062', '#DB8A2A', 5, 6, (.42, .85), .3); pm['ok'] = 1
    me = bpy.data.meshes.get('papa')
    if not me:
        v, c = [], []; nr, na = 7, 32
        for s in range(nr + 1):
            for i in range(na): a = i / na * TAU; r = s / nr; x, y = .27 * r * math.cos(a), .21 * r * math.sin(a); v.append((x, y, 1.9 * (x * x - 1.2 * y * y) + .006 * math.sin(9 * a + 4 * r)))
        for s in range(nr):
            for i in range(na): j = (i + 1) % na; c.append((s * na + i, s * na + j, (s + 1) * na + j, (s + 1) * na + i))
        o = _malla('papa', v, c, [pm], angulo=3.); me = o.data; me.name = 'papa'; me.use_fake_user = True; bpy.data.objects.remove(o)
    rnd = random.Random(11)
    for i in range(60):
        q = i / 60; r = np.interp(q, [0, .45, 1], [.36, .46, .08]) * math.sqrt(rnd.random()); a = rnd.random() * TAU; o = bpy.data.objects.new('papa', me); bpy.context.scene.collection.objects.link(o)
        so = o.modifiers.new('g', 'SOLIDIFY'); so.thickness = .012
        o.location = (r * math.cos(a), r * math.sin(a), .36 + .56 * q + (1 - min(max(papas * 1.6 - q * .6, 0), 1)) * 1.8); o.rotation_euler = (rnd.uniform(-.8, .8), rnd.uniform(-.8, .8), rnd.random() * 6); o.scale = [rnd.uniform(.85, 1.1)] * 3; os.append(o)
    return os


# ---------- CUCHILLO DE SIERRA ----------
def perfil_mango(): return perfil([(0, 0), (.125, 0, .09), (.155, .16, .14), (.112, .55, .3), (.135, .90, .2), (.105, 1.16, .05), (.105, 1.20, .01), (0, 1.20)])


def hoja(largo=1.62, fuera=1.):
    """Hoja con filo de sierra real: cada diente es geometría. 'fuera' la saca del mango."""
    n = 460; X = np.linspace(0, 1, n); lomo = .135 - .02 * X - .155 * np.clip((X - .70) / .30, 0, 1) ** 2.3; filo = -.125 - .015 * np.sin(X * 3.1) + .02 * X; filo += np.clip((X - .84) / .16, 0, 1) ** 2 * .055
    paso = 30; d = np.abs(np.sin(X * math.pi * paso)); dientes = np.where((X > .10) & (X < .965), d * .030, .012); filo = np.minimum(filo + dientes, lomo - .002); med = np.maximum(filo * 0 + (-.07 + .05 * np.clip((X - .84) / .16, 0, 1)), filo + .002); med = np.minimum(med, lomo - .001)
    v, c, idx = [], [], []; g = .015
    for i in range(n): z = X[i] * largo; e = g * (1 - .6 * X[i]); v += [(lomo[i], e, z), (med[i], e * .9, z), (filo[i], 0, z), (med[i], -e * .9, z), (lomo[i], -e, z)]
    for i in range(n - 1):
        for j in range(5): a, b = i * 5 + j, i * 5 + (j + 1) % 5; c.append((a, b, b + 5, a + 5)); idx.append(1 if j in (1, 2) else 0)
    c += [(0, 1, 2, 3, 4), tuple((n - 1) * 5 + j for j in (4, 3, 2, 1, 0))]; idx += [0, 0]
    o = _malla('hoja', v, c, [mat('acero', '#C9CCD0', .2, metal=1.), mat('acero_filo', '#F0F2F5', .12, metal=1.)], idx, angulo=.35); o.location = (0, 0, 1.19 - (1 - fuera) * largo * .97); return o


def cuchillo(u=1., fuera=1.):
    os = barrido('mango', perfil_mango(), negro_plastico(), u, .62, .014, 72)
    if u >= 1:
        os.append(revoluciona('virola', perfil([(.108, 1.10), (.118, 1.11, .005), (.118, 1.21, .01), (0, 1.215)]), cromo(), seg=72, aplasta=.62))
        for z in (.34, .82): os.append(revoluciona('remache', perfil([(0, 0), (.03, 0), (.03, .012, .008), (0, .016)]), cromo(), seg=24)); os[-1].rotation_euler = (math.pi / 2, 0, 0); os[-1].location = (0, -.075 if z < .5 else -.07, z)
        if fuera > 0: os.append(hoja(fuera=fuera))
    return os


# ---------- CEPILLO ----------
def perfil_mango_cepillo(): return perfil([(0, 0), (.09, 0, .07), (.15, .12, .1), (.125, .5, .3), (.15, .95, .2), (.10, 1.35, .15), (.085, 1.62, .02), (0, 1.62)])


def cepillo(u=1., cabeza=1.):
    """Mango sobre Z (0 a 1.6), cabeza arriba, cerdas hacia -Y."""
    os = barrido('mango_c', perfil_mango_cepillo(), negro_plastico(), u, .8, .016, 72)
    if u < 1: return os
    os.append(revoluciona('anillo', perfil([(.128, .40), (.142, .41, .01), (.142, .56, .01), (.128, .57)]), mat('anillo', ROJO, .3, coat=.5), seg=72, aplasta=.84))
    if cabeza <= 0: return os
    k = cabeza; z = 1.62 + .47; ca = caja('cabeza', (.46, .15, .98), negro_plastico(), .05); ca.location = (0, 0, z); os.append(ca)
    laton = mat('laton', '#D9A23A', .28, metal=1.); me = bpy.data.meshes.get('mechon')
    if not me:
        bm = bmesh.new(); rnd = random.Random(2)
        for i in range(13):
            a, r = rnd.random() * TAU, .024 * math.sqrt(rnd.random()); dx, dz = rnd.uniform(-.02, .02), rnd.uniform(-.02, .02)
            geo = bmesh.ops.create_cone(bm, segments=5, radius1=.0052, radius2=.0045, depth=1, cap_ends=True)['verts']
            for q in geo: t = .5 + q.co.z; q.co = Vector((q.co.x + r * math.cos(a) + dx * t, -t * .30, q.co.y + r * math.sin(a) + dz * t))
        me = bpy.data.meshes.new('mechon'); bm.to_mesh(me); bm.free(); me.materials.append(laton); me.use_fake_user = True
    for i in range(6):
        for j in range(13): o = bpy.data.objects.new('mechon', me); bpy.context.scene.collection.objects.link(o); o.location = (-.17 + .068 * i, -.06, z - .42 + .07 * j); o.scale = (1, k, 1); os.append(o)
    r = caja('raspador', (.50, .022, .30), mat('acero', '#C9CCD0', .2, metal=1.), .008, 2); r.location = (0, -.03, z + .57); r.rotation_euler = (.45, 0, 0); os.append(r); return os


# ---------- SALSERAS ----------
def perfil_salsera():
    return perfil([(0, 0), (.36, 0, .06), (.375, .10, .05), (.375, .34, .05), (.345, .42, .06), (.345, .92, .06), (.375, 1.0, .05), (.375, 1.18, .12), (.24, 1.36, .06), (.24, 1.38), (.265, 1.385, .01), (.265, 1.53, .03), (.17, 1.57, .05), (.075, 1.95, .05), (.040, 2.22, .01), (.040, 2.23), (0, 2.23)])


def salsera(color, u=1., nombre='salsera'):
    m = mat(nombre + color, color, .28, coat=.45); os = barrido(nombre, perfil_salsera(), m, u)
    if u >= 1:
        os.append(revoluciona('tapita', perfil([(.045, 2.12), (.066, 2.125, .01), (.066, 2.27, .03), (0, 2.29)]), m, seg=48))
        for z in np.linspace(1.42, 1.50, 3): os.append(tubo('estria', [(.267 * math.cos(a), .267 * math.sin(a), z) for a in np.linspace(0, TAU, 61)[:-1]], .007, m, 2, ciclo=True))
    return os


# ---------- KERMATO ----------
def perfil_kermato():
    return perfil([(0, 0), (.40, 0, .07), (.44, .10, .06), (.44, 1.28, .2), (.40, 1.50, .2), (.185, 1.86, .16), (.165, 2.10, .04), (.185, 2.13, .01), (.185, 2.16), (.215, 2.165, .01), (.215, 2.36, .03), (0, 2.37)])


def etiqueta_mat(ruta):
    m = bpy.data.materials.get('etiqueta')
    if m: return m
    m = mat('etiqueta', '#FFFFFF', .42, coat=.25); t, b = nodos(m); i = t.nodes.new('ShaderNodeTexImage'); i.image = bpy.data.images.load(ruta); i.extension = 'REPEAT'; t.links.new(i.outputs[0], b.inputs['Base Color']); return m


def kermato(u=1., etiqueta=1., gotas=1., ruta=None, giro=0.):
    jugo = mat('jugo', '#B3170D', .07, coat=1.); p = perfil_kermato()
    cuerpo = p[p[:, 1] <= 2.13]; os = barrido('botella', p if u < 1 else np.vstack([cuerpo, [0, 2.13]]), jugo, u)
    if u < 1: return os
    os.append(revoluciona('tapa', perfil([(.195, 2.14), (.215, 2.15, .01), (.215, 2.36, .035), (0, 2.37)]), mat('tapa', '#F3F1EC', .35, coat=.4), seg=96))
    for a in np.linspace(0, TAU, 49)[:-1]: os.append(cilindro('moleteado', (.215 * math.cos(a), .215 * math.sin(a), 2.17), (.215 * math.cos(a), .215 * math.sin(a), 2.31), .006, mat('tapa', '#F3F1EC'), 1))
    if etiqueta > 0:
        pe = np.array([(.446, z) for z in np.linspace(.30, 1.22, 12)]); a = etiqueta * TAU
        e = revoluciona('etiqueta', pe, etiqueta_mat(ruta), a if a < TAU - .01 else TAU, ini=-math.pi, seg=160)
        if len(e.data.materials) > 1:   # lámina: sin tapas en los cortes
            bm = bmesh.new(); bm.from_mesh(e.data); bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.material_index == 1], context='FACES_ONLY'); bm.to_mesh(e.data); bm.free()
        os.append(e)
    if gotas > 0:
        me = bpy.data.meshes.get('gota')
        if not me: bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=14, v_segments=8, radius=1); me = bpy.data.meshes.new('gota'); bm.to_mesh(me); bm.free(); me.materials.append(mat('gota_roja', '#D8372A', .04, coat=1.)); me.polygons.foreach_set('use_smooth', [True] * len(me.polygons)); me.use_fake_user = True
        rnd = random.Random(8); q = remuestrea(p[p[:, 1] < 2.0], 200)
        for i in range(230):
            if i / 230 > gotas: break
            r, z = q[rnd.randrange(25, 198)]; a = rnd.random() * TAU; s = rnd.choice((.008, .010, .012, .016, .022, .027)); en_eti = .28 < z < 1.24; esc_z = rnd.uniform(1, 1.5)
            if en_eti and (i % 5 > 2 or .40 < z < 1.02): continue
            o = bpy.data.objects.new('gota', me); bpy.context.scene.collection.objects.link(o)
            R = r + (.006 if en_eti else 0)
            if en_eti: o.material_slots[0].link = 'OBJECT'; o.material_slots[0].material = mat('gota_clara', '#EFE4D2', .04, coat=1.)
            o['g'] = 1; o.location = (R * math.cos(a), R * math.sin(a), z); o.rotation_euler = (0, 0, a); o.scale = (s * .55, s, s * esc_z); os.append(o)
    return os


def hielo(n=16, radio=.95, semilla=3, sube=1.):
    m = mat('hielo', '#D6E8F1', .12, coat=1.); rnd = random.Random(semilla); os = []
    for i in range(n):
        a = i / n * TAU + rnd.uniform(-.15, .15); r = radio * rnd.uniform(.68, 1.12); s = rnd.uniform(.26, .40); o = caja('hielo', (s, s * rnd.uniform(.85, 1.1), s * rnd.uniform(.8, 1)), m, s * .14, 4)
        o.location = (r * math.cos(a), r * math.sin(a) * .8, s * .45 - (1 - sube) * 1.); o.rotation_euler = (rnd.uniform(-.35, .35), rnd.uniform(-.35, .35), rnd.random() * 3); o.scale = (max(sube, .01),) * 3; os.append(o)
    return os


# ---------- TROCA ----------
def troca(giro_llanta=0.):
    """Pickup de juguete, mirando hacia +X."""
    b, n, v = mat('troca', '#FFFFFF', .25, coat=.8), negro_plastico(), mat('vidrio', '#22282E', .08, coat=1.); os = []
    def c(dim, loc, m, bi=.05): o = caja('troca', dim, m, bi); o.location = loc; os.append(o)
    c((1.9, .78, .30), (0, 0, .42), b, .07); c((.62, .76, .20), (.62, 0, .62), b, .07); c((.66, .72, .42), (.06, 0, .76), b, .10); c((.60, .735, .24), (.06, 0, .80), v, .05); c((.672, .60, .24), (.06, 0, .80), v, .05)
    for y in (-.35, .35): c((.68, .07, .20), (-.60, y, .64), b, .025)
    c((.07, .76, .20), (-.92, 0, .64), b, .025); c((.62, .62, .03), (-.60, 0, .57), n, .01); c((.05, .80, .12), (.97, 0, .33), n, .02); c((.05, .80, .12), (-.97, 0, .33), n, .02)
    for y in (-.27, .27): c((.03, .15, .09), (.935, y, .58), mat('faro', '#FFF3C8', .2, emi=1.6), .012); c((.03, .09, .12), (-.955, y * 1.2, .62), mat('calavera', '#E01212', .2, emi=.8), .012)
    llanta = perfil([(0, -.08), (.11, -.08, .01), (.13, -.06), (.20, -.075, .03), (.215, 0, .06), (.20, .075, .03), (.13, .06), (.11, .08, .01), (0, .08)])
    for x in (-.60, .62):
        for y in (-.37, .37):
            o = revoluciona('llanta', llanta, n, seg=40); r = revoluciona('rin', perfil([(0, -.09), (.10, -.085, .02), (.10, .085, .02), (0, .09)]), cromo(), seg=6); g = grupo('rueda', [o, r], (x, y, .215), (math.pi / 2, giro_llanta, 0)); os.append(g)
    return os
