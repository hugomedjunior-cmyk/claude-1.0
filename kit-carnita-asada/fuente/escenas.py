"""Escenas 3D del Kit Carnita Asada. Cada función arma el cuadro completo para su segundo local t.
Uso: python escenas.py <escena> <carpeta> [--pct 75] [--paso 1] [--desde 0] [--hasta N]
Deja PNG con transparencia y un JSON con las sombras de piso proyectadas."""
import argparse, json, math, os, sys, time
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parent))
import bpy
from bpy_extras.object_utils import world_to_camera_view as proy
from mathutils import Matrix, Vector
from piezas import *
from estudio import *

FPS = 30
DUR = dict(g1=1.3, s2=1.5, par=2/30, cubos=7/30, s1=4.8, s3=3.0, s4=2.4, s5=1.8, s6=3.0)
TEX = os.environ.get('ETIQUETA', 'etiqueta.png')
SOMBRAS = []


def lim(x): return min(max(x, 0.), 1.)
def tr(t, a, b): return lim((t - a) / (b - a))
def suave(p): return p * p * (3 - 2 * p)
def frena(p): return 1 - (1 - p) ** 3
def rebote(p, s=1.7): p -= 1; return p * p * ((s + 1) * p + s) + 1
def mez(a, b, p): return tuple(x + (y - x) * p for x, y in zip(a, b)) if hasattr(a, '__len__') else a + (b - a) * p


def sombra(cx, cy, r, op=.4, bl=20, ry=None, rot=0.):
    SOMBRAS.append((cx, cy, r, ry or r, rot, op, bl))


def s1(t):
    """Gancho: el asador nace de su perfil; luego el tazón de botana."""
    u = tr(t, -.28, .80); k = frena(tr(t, .72, 1.25)); os_ = asador(u, k)
    p = suave(tr(t, 1.55, 2.15)); az = -16 + 30 * suave(t / 4.8)
    if t > 1.72:
        b = rebote(tr(t, 1.72, 2.0)); grupo('tz', tazon(tr(t, 1.66, 2.22), tr(t, 2.15, 2.85)), (0.72, -1.85, 0), (0, 0, 0), 1.12); sombra(0.72, -1.85, .62, .5 * lim(b), 16)
    sombra(0, 0, 1.25, .34 * u, 60)
    if k > .9:
        for a in (-.62, math.pi + .62, math.pi / 2): sombra(1.12 * math.cos(a), 1.12 * math.sin(a), .16, .55, 9)
    camara(mez((0, 0, 1.28), (.05, -.70, 1.0), p), mez(10.6, 12.2, p), mez(27, 30, p), az, 72, .045)


def g1(t):
    """Solo el asador: nace de su perfil y queda quieto."""
    u = tr(t, -.34, .78); asador(u, frena(tr(t, .70, 1.2))); sombra(0, 0, 1.25, .34 * u, 60)
    if u > .9:
        for a in (-.62, math.pi + .62, math.pi / 2): sombra(1.12 * math.cos(a), 1.12 * math.sin(a), .16, .55, 9)
    camara((0, 0, 1.12), 10.2, 25, mez(-24, -10, frena(t / 1.27)), 72, .0)


def par(t):
    """Parrilla vista de arriba: cuadro 0 sucia, cuadro 1 limpia. El cepillo de la foto la limpia al componer."""
    asador(1, 1, False, .8, parrilla_sucia(-1.6 if t < .02 else 3)); sombra(0, 0, 1.3, .45, 55); camara((0, 0, 1.45), 9.6, 52, 0, 72, 0)


def cubos(t):
    """Siete hielos sueltos, uno por cuadro."""
    i = round(t * FPS); random = np.random.default_rng(i + 2); m = mat('hielo_op', '#DCEBF2', .12, coat=1.); ruido
    o = caja('cubo', (1, 1, 1), m, .16, 6); o.location = (0, 0, 1.2); o.rotation_euler = random.uniform(-.7, .7, 3) + np.array([.5, 0, .7]); camara((0, 0, 1.2), 6.2, 14, 0, 72, 0)


def s2(t):
    """La troca da vueltas al asador y frena de frente."""
    asador(1, 1); total = 1.62 * TAU; q = 1 - (1 - tr(t, -.1, 1.32)) ** 2.4; a = -math.pi / 2 - .55 - total * (1 - q); R = 1.72
    der = .30 * math.sin(math.pi * tr(t, .85, 1.45)); x, y = R * math.cos(a), R * math.sin(a)
    grupo('tr', troca(-q * 60), (x, y, .012), (0, 0, a + math.pi / 2 + der), .78); sombra(x, y, .78, .55, 12, .36, a + math.pi / 2 + der)
    largo = min(q * total + .02, TAU * .98); huella = mat('huella', ROJO, .6)
    for r0 in (R - .32, R + .23):   # la huella también es superficie de revolución
        o = revoluciona('huella', np.array([(r0, .004), (r0 + .09, .004)]), huella, largo, ini=a - largo, seg=180)
        bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.material_index == 1], context='FACES_ONLY'); bm.to_mesh(o.data); bm.free()
    sombra(0, 0, 1.25, .32, 60)
    for b in (-.62, math.pi + .62, math.pi / 2): sombra(1.12 * math.cos(b), 1.12 * math.sin(b), .16, .5, 9)
    camara((0, -.25, .95), 15.6, 34, 14 + 8 * suave(t / 1.8), 72, .05)


def s3(t):
    """Mango por revolución, sale la hoja y se abren tres cuchillos."""
    u = tr(t, -.16, .88); f = frena(tr(t, .95, 1.35)); ab = rebote(tr(t, 1.55, 2.0), 1.4); p = suave(tr(t, .85, 1.45)); g = mez(-1.1, .42, suave(tr(t, .9, 3.0)))
    def uno(ang, giro, dx, dy, uu=1., ff=1.):
        h = grupo('h', cuchillo(uu, ff), (0, 0, 0), (0, 0, giro)); grupo('c', [h], (dx, dy, .1), (0, ang, 0), 1.)
    uno(0, g if u >= 1 else 0, 0, 0, u, f)
    if t > 1.5:
        for s in (-1, 1): uno(s * .31 * ab, .42 + .25 * s, s * .12 * ab, .16, 1., 1.)
    camara(mez((0, 0, .72), (0, 0, 1.36), p), mez(4.3, 9.0, p), 5, 0, 72, .05)


def _pose_cepillo(x, y, z, yaw, tilt):
    return Matrix.Translation((x, y, z)) @ Matrix.Rotation(yaw, 4, 'Z') @ Matrix.Rotation(math.pi, 4, 'Z') @ Matrix.Rotation(math.pi / 2 + tilt, 4, 'X') @ Matrix.Translation((0, .36, -2.09))


def s4(t):
    """El cepillo talla: por donde pasa, la parrilla queda limpia."""
    u = tr(t, -.12, .52); cab = rebote(tr(t, .5, .72)); baja = suave(tr(t, .62, .85)); q = tr(t, .82, 2.05); lado = mez(-.58, .66, q)
    y = .42 * math.cos(q * 5 * TAU) * baja * (1 - .5 * tr(t, 2.0, 2.2)); frente = -1.6 if q <= 0 else lado + .27 if q < 1 else 3
    asador(1, 1, False, .8, parrilla_sucia(frente)); sale = suave(tr(t, 2.02, 2.35))
    g = grupo('cep', cepillo(u, max(cab, .02) if u >= 1 else 0)); g.matrix_world = _pose_cepillo(lado + .25 * sale, -.05 + y - .25 * sale, 1.925 + .62 * (1 - baja) + .55 * sale, -.20 + .10 * math.sin(q * 5 * TAU), .30 - .06 * baja)
    sombra(0, 0, 1.3, .45, 55); camara((0, -.55, 1.55), 10.9, 56, 0, 72, .055)


def s5(t):
    """Dos salseras: giran, cierran y brincan."""
    def b(color, x, y, t0, t1, t2):
        u = tr(t, t0, t1)
        if t < t0 - 1e-6: return
        s = math.sin(math.pi * tr(t, t2, t2 + .30)); a = math.sin(math.pi * tr(t, t2 + .28, t2 + .46)) * .09; z = .42 * s
        grupo('b', salsera(color, u), (x, y, z), (0, .10 * s * (1 if x > 0 else -1), 0), (1 + a, 1 + a, 1 - a * 1.2)); sombra(x, y, .40 * (1 - .25 * s), .55 * lim(u * 2) * (1 - .5 * s), 13)
    b('#D3170F', -.45, 0, -.14, .58, .92); b('#F7B500', .48, .12, .16, .76, 1.06)
    camara((0, 0, 1.12), mez(8.0, 7.3, suave(t / 1.8)), 9, mez(-8, 8, suave(t / 1.8)), 72, .05)


def s6(t):
    """Kermato: perfil, giro, etiqueta que se enrolla, hielo y gotas."""
    u = tr(t, -.14, .60); e = suave(tr(t, .60, 1.02)); h = rebote(tr(t, 1.02, 1.42), 1.5); g = tr(t, 1.1, 1.9)
    grupo('k', kermato(u, e, g, TEX), (0, 0, 0), (0, 0, mez(-1.5, .0, frena(tr(t, .60, 1.7))) + .10 * math.sin(tr(t, 1.7, 3.2) * math.pi) if u >= 1 else 0)); sombra(0, 0, .5, .55 * u, 16)
    if h > .02: hielo(15, 1.0, 3, h); sombra(0, 0, 1.15, .38 * lim(h), 26, .95)
    camara((0, 0, 1.12), mez(8.1, 7.1, suave(t / 3)), 9, 0, 72, .05)


ESC = dict(g1=g1, par=par, cubos=cubos, s1=s1, s2=s2, s3=s3, s4=s4, s5=s5, s6=s6)


def sprites(carpeta):
    """Piezas sueltas y quietas para el cierre."""
    def pon(n, f, alto, giro=0.):
        limpia(); mundo(.62); luces((0, 0, 1.2)); piso(); f(); s = bpy.context.scene; s.render.resolution_x, s.render.resolution_y, s.render.resolution_percentage = 900, 1300, 100; camara((0, 0, alto / 2), alto * 2.35, 6, 0, 72); foto(Path(carpeta) / f'{n}.png')
    pon('cuchillo', lambda: grupo('g', cuchillo(), rot=(0, 0, .42)), 2.95); pon('cepillo', lambda: grupo('g', cepillo(), rot=(0, 0, .62)), 2.95)
    pon('salsera_roja', lambda: salsera('#D3170F'), 2.45); pon('salsera_amarilla', lambda: salsera('#F7B500'), 2.45); pon('kermato', lambda: kermato(ruta=TEX), 2.5)


def recorta(s, cam, margen=.012):
    """Solo se renderiza el rectángulo donde hay objetos."""
    X, Y = [], []
    for o in s.objects:
        if o.type not in ('MESH', 'CURVE') or not o.visible_camera: continue
        for c in o.bound_box: v = proy(s, cam, o.matrix_world @ Vector(c)); X.append(v.x); Y.append(v.y)
    r = s.render; r.use_border = bool(X); r.use_crop_to_border = False
    if X: r.border_min_x, r.border_max_x, r.border_min_y, r.border_max_y = lim(min(X) - margen), lim(max(X) + margen), lim(min(Y) - margen), lim(max(Y) + margen)


def cuadro(esc, i, salida):
    if (salida / f'{esc}_{i:03d}.lock').exists(): return
    (salida / f'{esc}_{i:03d}.lock').touch()
    SOMBRAS.clear(); limpia(); mundo(.62); luces((0, 0, 1.2)); piso(); ESC[esc](i / FPS); s = bpy.context.scene; bpy.context.view_layer.update(); cam = s.camera; W, H = 1080, 1920; pol = []
    for cx, cy, rx, ry, rot, op, bl in SOMBRAS:
        c, d = math.cos(rot), math.sin(rot); P = []
        for a in np.linspace(0, TAU, 41)[:-1]: x, y = rx * math.cos(a), ry * math.sin(a); v = proy(s, cam, Vector((cx + x * c - y * d, cy + x * d + y * c, 0))); P.append((round(v.x * W, 1), round((1 - v.y) * H, 1)))
        pol.append(dict(p=P, op=round(float(op), 3), bl=bl))
    recorta(s, cam); foto(salida / f'{esc}_{i:03d}.png'); json.dump(pol, open(salida / f'{esc}_{i:03d}.json', 'w'))


if __name__ == '__main__':
    A = argparse.ArgumentParser(); A.add_argument('esc'); A.add_argument('carpeta'); A.add_argument('--pct', type=int, default=75); A.add_argument('--paso', type=int, default=1); A.add_argument('--desde', type=int, default=0); A.add_argument('--hasta', type=int); A.add_argument('--muestras', type=int, default=16); a = A.parse_args()
    out = Path(a.carpeta); out.mkdir(parents=True, exist_ok=True); ajustes(1080, 1920, a.muestras, a.pct)
    if a.esc == 'sprites': sprites(out); sys.exit()
    n = round(DUR[a.esc] * FPS); t0 = time.time(); hechos = 0
    for i in range(a.desde, min(a.hasta or n, n), a.paso):
        if (out / f'{a.esc}_{i:03d}.json').exists(): continue
        cuadro(a.esc, i, out); hechos += 1
    print(a.esc, hechos, 'cuadros', round(time.time() - t0, 1), 's', flush=True)
