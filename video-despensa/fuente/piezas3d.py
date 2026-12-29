"""Piezas 3D del video de la reata: palomitas, granos de elote, carne y la tortilla que se enrolla sola.
Uso: python piezas3d.py CARPETA palomita|grano|carne|rollo [desde hasta]   (necesita bpy; comparte materiales con kit-carnita-asada)"""
import math, os, random, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'kit-carnita-asada/fuente'))
import bpy, numpy as np
from piezas import mat, nodos, lin, limpia
from estudio import ajustes, mundo, luces, camara, foto

SALE, QUE = sys.argv[1:3]; RANGO = [int(v) for v in sys.argv[3:5]]; HILOS = int(os.environ.get('HILOS', 0))


def listo(w, h, muestras):
    ajustes(w, h, muestras)
    if HILOS: bpy.context.scene.render.threads_mode = 'FIXED'; bpy.context.scene.render.threads = HILOS


def mezcla_punta(m, hondo, claro, a=.46, b=.56, ruido_=0.):
    """Color según qué tan salida está la superficie: lo hondo guarda la mantequilla."""
    t, bs = nodos(m); N, L = t.nodes.new, t.links.new; g, r = N('ShaderNodeNewGeometry'), N('ShaderNodeValToRGB'); e = r.color_ramp.elements
    e[0].position, e[0].color = a, lin(hondo) + (1,); e[1].position, e[1].color = b, lin(claro) + (1,); L(g.outputs['Pointiness'], r.inputs[0]); L(r.outputs[0], bs.inputs['Base Color'])


def palomita(i):
    rnd = random.Random(40 + i); n = 7 + i % 3; bolas = [((0, 0, 0), .42)]
    for k in range(n):
        a = k * 2.399 + rnd.random() * .5; z = 1 - 2 * (k + .5) / n; q = math.sqrt(1 - z * z); d = .36 + rnd.random() * .26; bolas.append(((q * math.cos(a) * d, q * math.sin(a) * d, z * d), .20 + rnd.random() * .22))
    os_ = []
    for p, r in bolas: bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=4, radius=r, location=p); os_.append(bpy.context.object)
    bpy.ops.object.select_all(action='DESELECT'); [o.select_set(True) for o in os_]; bpy.context.view_layer.objects.active = os_[0]; bpy.ops.object.join(); o = bpy.context.object
    r = o.modifiers.new('r', 'REMESH'); r.mode = 'VOXEL'; r.voxel_size = .028; r.use_smooth_shade = True; s = o.modifiers.new('s', 'SMOOTH'); s.factor = .6; s.iterations = 5
    for esc, f in ((.55, .30), (.22, .05)): tx = bpy.data.textures.new('n', 'CLOUDS'); tx.noise_scale = esc; d = o.modifiers.new('d', 'DISPLACE'); d.texture = tx; d.strength = f; d.mid_level = .5
    m = mat('palomita', '#FFF6E4', .75, sub=.35); mezcla_punta(m, '#E9B347', '#FFF6E2', .41, .505); o.data.materials.clear(); o.data.materials.append(m); o.rotation_euler = (rnd.random() * 6, rnd.random() * 6, rnd.random() * 6); return o


def grano(i):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=48, ring_count=32, radius=1); o = bpy.context.object
    for v in o.data.vertices: x, y, z = v.co; f = 1 - .42 * max(0, -z) ** 1.2; v.co = (x * .78 * f, y * .52 * f, (z if z < .55 else .55 + (z - .55) * .35) * 1.0)
    for p in o.data.polygons: p.use_smooth = True
    m = mat('grano', '#FFC21A', .22, coat=.7, sub=.3); o.data.materials.append(m); o.rotation_euler = ((.5, .2, .3), (1.5, .4, 2.), (2.5, .9, .8), (.9, 2.2, 1.4))[i % 4]; o.scale = (.82,) * 3; return o


def piel():
    """Tortilla de harina: crema con las manchas doradas y tostadas del comal."""
    rng = np.random.default_rng(5); n = 1024; import cv2
    def nube(s): a = cv2.GaussianBlur(rng.standard_normal((n, n)).astype(np.float32), (0, 0), s); return (a - a.mean()) / a.std()
    f = np.full((n, n, 3), (.93, .845, .70), np.float32) * (1 + .018 * nube(9)[..., None] + .012 * nube(2)[..., None]); man = np.clip((nube(15) + .45 * nube(5) - 1.15) / .7, 0, 1); q = np.clip((nube(24) + .5 * nube(7) - 1.9) / .7, 0, 1)
    f = f * (1 - .72 * man[..., None]) + np.array([.70, .47, .24], np.float32) * .72 * man[..., None]; f = f * (1 - .8 * q[..., None]) + np.array([.33, .18, .09], np.float32) * .8 * q[..., None]
    im = bpy.data.images.new('piel', n, n); im.colorspace_settings.name = 'sRGB'; im.pixels = np.dstack([np.clip(f, 0, 1), np.ones((n, n), np.float32)]).ravel(); im.pack(); m = mat('tortilla', '#F0DDB8', .72, sub=.12); t, b = nodos(m); x = t.nodes.new('ShaderNodeTexImage'); x.image = im; t.links.new(x.outputs[0], b.inputs['Base Color']); return m


def asada():
    """Bistec asado: fibra a lo largo, marcas de parrilla irregulares y orilla de grasa."""
    import cv2
    rng = np.random.default_rng(8); n = 1400; u = np.linspace(-1, 1, n); X, Y = np.meshgrid(u, u); a = np.arctan2(Y, X)
    def nube(sx, sy=None): q = cv2.GaussianBlur(rng.standard_normal((n, n)).astype(np.float32), (0, 0), sx, sigmaY=sy or sx); return (q - q.mean()) / q.std()
    pr = np.array([.80, .84, .74, .62, .60, .72, .86, .90, .80, .66, .60, .70]); R = np.interp((a % math.tau), np.linspace(0, math.tau, 13), np.r_[pr, pr[0]]); R = cv2.GaussianBlur(R.astype(np.float32), (0, 0), 25) + .012 * nube(28); d = R - np.hypot(X, Y)   # >0 adentro
    f = nube(26, 2.2) * .6 + nube(9, 1.3) * .4; g = nube(16); base = np.array([.35, .185, .115], np.float32); c = base * (1 + .20 * f[..., None] + .16 * g[..., None]); c = np.clip(c, .03, 1); cl = np.clip((nube(7, 3) - 1.0) / 1.2, 0, 1)[..., None]; c = c * (1 - .5 * cl) + np.array([.55, .33, .20], np.float32) * .5 * cl
    k = (X * .80 + Y * .60) + .012 * nube(30); m = np.clip(1 - np.abs(((k / .27) % 1) - .5) / (.13 + .02 * nube(8)), 0, 1) ** .6 * np.clip(.80 + .20 * nube(14), 0, 1); c = c * (1 - .86 * m[..., None]) + np.array([.09, .04, .025], np.float32) * .86 * m[..., None]
    gr = np.clip((.10 - d) / .05, 0, 1) * np.clip((np.cos(a - 2.2) - .05) * 2.4, 0, 1); c = c * (1 - .88 * gr[..., None]) + np.array([.84, .62, .36], np.float32) * (1 + .08 * g[..., None]) * .88 * gr[..., None]; sal = (cv2.GaussianBlur((rng.random((n, n)) > .99955).astype(np.float32), (0, 0), 2.0) > .012)[..., None]; c = np.where(sal, np.array([.10, .07, .05], np.float32), c)
    t_ = np.clip(d / .16, 0, 1); alto = .17 * np.sqrt(t_ * (2 - t_)) * (1 + .05 * nube(70)) + .0016 * f + .0035 * g - .010 * m
    im = bpy.data.images.new('carne', n, n); im.colorspace_settings.name = 'sRGB'; im.pixels = np.dstack([np.clip(c, 0, 1), np.ones((n, n), np.float32)]).ravel(); im.pack(); ma = mat('asada', '#6B3520', .46, coat=.18, sub=.04); t, b = nodos(ma); x = t.nodes.new('ShaderNodeTexImage'); x.image = im; t.links.new(x.outputs[0], b.inputs['Base Color'])
    q, w = np.meshgrid(np.linspace(0, 1, 170) ** .8, np.linspace(0, math.tau, 481)); Rb = cv2.remap(R, ((np.cos(w) * .7 + 1) * (n - 1) / 2).astype(np.float32), ((np.sin(w) * .7 + 1) * (n - 1) / 2).astype(np.float32), 1); XX, YY = q * Rb * np.cos(w), q * Rb * np.sin(w)   # malla en abanico: orilla lisa
    Z = cv2.remap(alto.astype(np.float32), ((XX + 1) * (n - 1) / 2).astype(np.float32), ((YY + 1) * (n - 1) / 2).astype(np.float32), 1); Z[:, -1] = -.02; ny, nx = Z.shape; v = np.stack([XX, YY, Z], -1).reshape(-1, 3); idx = np.arange(ny * nx).reshape(ny, nx); ca = np.stack([idx[:-1, :-1], idx[:-1, 1:], idx[1:, 1:], idx[1:, :-1]], -1).reshape(-1, 4)
    me = bpy.data.meshes.new('c'); me.from_pydata(v.tolist(), [], ca.tolist()); uv = me.uv_layers.new(); li = np.zeros(len(me.loops), np.int32); me.loops.foreach_get('vertex_index', li); uv.data.foreach_set('uv', np.stack([(XX.ravel() + 1) / 2, (YY.ravel() + 1) / 2], 1)[li].astype(np.float32).ravel()); me.materials.append(ma); [setattr(w, 'use_smooth', True) for w in me.polygons]
    o = bpy.data.objects.new('c', me); bpy.context.scene.collection.objects.link(o); return o


def rollo(p):
    """p de 0 (plana) a 1 (burrito). Cada punto de la tortilla se envuelve en una espiral que avanza."""
    R, h, rc = 1., .024, .19; L = 2 * R * p; r0 = math.sqrt(rc * rc + L * h / math.pi * 1.6); yc = L - R; H = h * 1.6
    x, y = np.meshgrid(np.linspace(-1, 1, 161), np.linspace(-1, 1, 321)); d = np.hypot(x, y); s = np.maximum(d, 1e-6); lado = np.maximum(np.abs(x), np.abs(y)); X, Y = x * lado / s * R, y * lado / s * R   # cuadrícula llevada a disco
    S_ = Y + R; dd = np.maximum(L - S_, 0); raiz = np.sqrt(np.maximum(r0 * r0 - H * dd / math.pi, rc * rc * .6)); th = (r0 - raiz) * 2 * math.pi / H; r = r0 - H * th / (2 * math.pi)
    dentro = S_ < L; YY = np.where(dentro, yc - r * np.sin(th), Y); Z = np.where(dentro, r0 - r * np.cos(th), .012 * np.sin(6 * X + 1) * np.sin(5 * Y) * (1 - p) + .004) + .006; YY = YY - L / 2; XX = X * np.where(dentro, .97, 1.)
    ny, nx = X.shape; v = np.stack([XX, YY, Z], -1).reshape(-1, 3); idx = np.arange(ny * nx).reshape(ny, nx); c = np.stack([idx[:-1, :-1], idx[:-1, 1:], idx[1:, 1:], idx[1:, :-1]], -1).reshape(-1, 4)
    me = bpy.data.meshes.new('t'); me.from_pydata(v.tolist(), [], c.tolist()); uv = me.uv_layers.new(); li = np.zeros(len(me.loops), np.int32); me.loops.foreach_get('vertex_index', li); U = np.stack([(X.ravel() + 1) / 2, (Y.ravel() + 1) / 2], 1)[li]; uv.data.foreach_set('uv', U.astype(np.float32).ravel())
    o = bpy.data.objects.new('t', me); bpy.context.scene.collection.objects.link(o); me.materials.append(piel()); [setattr(q, 'use_smooth', True) for q in me.polygons]; g = o.modifiers.new('g', 'SOLIDIFY'); g.thickness = .02; g.offset = 0
    # relleno: frijol, carne, queso y chile, en una tira que la tortilla va tapando
    rnd = random.Random(3); col = [('#4A2415', .7), ('#6E3820', .75), ('#5A2A17', .7), ('#7B4226', .8), ('#D9A441', .6), ('#6E3820', .75), ('#4A2415', .7), ('#8E3B22', .7), ('#5F7A38', .7)]
    for k in range(210):
        a = rnd.uniform(-.74, .74); u = rnd.random() * 6.28; q = rc * .72 * math.sqrt(rnd.random()); cc, ru = col[k % 9]
        bpy.ops.mesh.primitive_uv_sphere_add(segments=14, ring_count=9, radius=rnd.uniform(.026, .05)); b = bpy.context.object; b.scale = (rnd.uniform(1, 2.6), 1, .8); b.rotation_euler = (u, u * 2, a * 9); [setattr(w, 'use_smooth', True) for w in b.data.polygons]
        plano = max(0, 1 - L / .5); b.location = (a, (yc if L > rc * 2 else -R + rc * 2) - L / 2 + q * math.cos(u) * (1 + .9 * plano), max((r0 if L > rc * 2 else rc * .55) + q * math.sin(u) * (1 - .45 * plano), .04)); b.data.materials.append(mat('rell' + str(k % 9), cc, ru, coat=.04))


if QUE == 'palomita':
    for i in range(6): limpia(); listo(420, 420, 40); mundo(.95); luces((0, 0, 0), 1.); palomita(i); camara((0, 0, 0), 9, 18, 0, 118); foto(f'{SALE}/palomita_{i}.png')
if QUE == 'grano':
    for i in range(4): limpia(); listo(240, 240, 40); mundo(.95); luces((0, 0, 0), 1.); grano(i); camara((0, 0, 0), 9, 20, 0, 118); foto(f'{SALE}/grano_{i}.png')
if QUE == 'carne':
    limpia(); listo(1100, 760, 48); mundo(.8); luces((0, 0, .3), 1.05); asada(); camara((0, 0, .05), 9, 42, 0, 165); foto(f'{SALE}/carne.png')
if QUE == 'rollo':
    N = 30
    for i in range(*(RANGO or (0, N))):
        q = i / (N - 1); limpia(); listo(1000, 760, 28); mundo(.95); luces((0, 0, .3), 1.); rollo(q); camara((0, 0, .08), 9, 36, 14, 176); foto(f'{SALE}/rollo_{i:02d}.png')
