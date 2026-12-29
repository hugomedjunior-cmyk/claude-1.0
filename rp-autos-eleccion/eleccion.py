#!/usr/bin/env python3
"""RP Autos y Camiones: "El poder de una buena elección". Comercial vertical de 30 s en negro, blanco y rojo con tomas reales del lote.

  python3 tomas.py                                               una sola vez: prepara las tomas
  python3 eleccion.py --revisar hoja.jpg [--tiempos 0 1.2 2.4]   cuadros sueltos, en segundos
  python3 eleccion.py --salida listos/RP.mp4 [--partes 3 4]      video completo con sonido (o rehace solo unos tramos)

La idea visual es un selector rojo: recorre los vehículos, mide, compara y al final se cierra sobre la elección correcta."""
import argparse, functools, json, math, subprocess, sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from tomas import AQUI, TOMAS, TRAB, mueve

W, H, FPS, DUR, M = 1080, 1920, 30, 30.0, 64
NEGRO, ROJO, BLANCO, GRIS = (11, 10, 10), (34, 22, 228), (255, 255, 255), (165, 160, 158)      # BGR
cv2.setNumThreads(1)
# voz: (desde, hasta) en voz.mp3 y segundo del comercial en que entra. El lema final va escrito, no hablado.
VOZ = [(0.00, 2.86, 0.62), (3.28, 4.66, 4.08), (4.88, 6.52, 6.54), (6.64, 8.24, 9.04), (8.34, 10.32, 11.14), (10.34, 12.40, 13.64), (12.42, 14.68, 16.60), (14.70, 17.20, 19.21), (17.21, 19.48, 22.24), (19.52, 21.84, 24.84), (21.85, 23.70, 27.23)]
def voz(s): a, _, en = next(v for v in VOZ if v[0] <= s < v[1]); return s - a + en                 # segundo de la voz → segundo del comercial
LATIGO = [(6.5, 1), (9.0, -1), (13.5, 1), (16.5, -1), (25.0, 1)]             # cortes en que la cámara "azota": segundo y sentido


# ---------------------------------------------------------------- movimiento
def lim(x, a=0., b=1.): return max(a, min(b, x))
def tramo(t, a, b): return lim((t - a) / (b - a))
def sale(p, k=4): return 1 - (1 - p) ** k
def suave(p): return p * p * (3 - 2 * p)
def rebote(p, s=1.5): p -= 1; return 1 + (s + 1) * p ** 3 + s * p ** 2
def mezcla(a, b, p): return a + (b - a) * p


# ---------------------------------------------------------------- letra
@functools.lru_cache(None)
def letra(tam, peso, ancho): f = ImageFont.truetype(str(AQUI / 'fuentes' / 'Archivo.ttf'), int(tam)); f.set_variation_by_axes([peso, ancho]); return f


@functools.lru_cache(None)
def rotulo(txt, tam, col=BLANCO, peso=900, ancho=100, sep=0):
    """Texto recortado a su tinta, color premultiplicado (BGRA 0-1)."""
    f = letra(tam * 2, peso, ancho); im = Image.new('L', (int(f.getlength(txt) + 2 * sep * len(txt)) + tam * 2, int(tam * 4)), 0); d = ImageDraw.Draw(im); x = tam
    if sep:
        for c in txt: d.text((x, tam * .7), c, font=f, fill=255); x += f.getlength(c) + sep * 2
    else: d.text((x, tam * .7), txt, font=f, fill=255)
    a = cv2.resize(np.asarray(im), None, fx=.5, fy=.5, interpolation=cv2.INTER_AREA); ys, xs = np.where(a > 6); a = a[ys.min():ys.max() + 1, xs.min():xs.max() + 1].astype(np.float32) / 255; a = cv2.copyMakeBorder(a, 2, 2, 2, 2, cv2.BORDER_CONSTANT)
    return np.dstack([a * c / 255 for c in col] + [a])


@functools.lru_cache(None)
def cabe(txt, an, col=BLANCO, ancho=100, peso=900, tope=400): t = 200; t = min(int(t * an / rotulo(txt, t, col, peso, ancho).shape[1]), tope); return rotulo(txt, t, col, peso, ancho)


# ---------------------------------------------------------------- pincel
def pega(cv, sp, x, y, kx=1., op=1., ky=None, corte=None, borron=(0, 0), n=7):
    """Pega sp (premultiplicado) con su esquina en x, y; escala desde el centro."""
    ky = kx if ky is None else ky
    if op <= .004 or kx <= .01 or ky <= .004: return
    h, w = sp.shape[:2]; cx, cy = x + w / 2, y + h / 2; bx, by = abs(borron[0]) / 2, abs(borron[1]) / 2; x0, y0, x1, y1 = max(int(cx - w * kx / 2 - bx) - 1, 0), max(int(cy - h * ky / 2 - by) - 1, 0), min(int(cx + w * kx / 2 + bx) + 2, W), min(int(cy + h * ky / 2 + by) + 2, H)
    if corte: x0, y0, x1, y1 = max(x0, int(corte[0])), max(y0, int(corte[1])), min(x1, int(corte[2])), min(y1, int(corte[3]))
    if x1 <= x0 or y1 <= y0: return
    qs = np.linspace(-.5, .5, n) if bx + by > 1 else [0.]; ac = 0
    for q in qs: ac = ac + cv2.warpAffine(sp, np.float32([[kx, 0, cx + q * borron[0] - x0 - kx * w / 2], [0, ky, cy + q * borron[1] - y0 - ky * h / 2]]), (x1 - x0, y1 - y0), flags=cv2.INTER_AREA if min(kx, ky) < .6 else cv2.INTER_LINEAR)
    ac = ac * (op / len(qs)); z = cv[y0:y1, x0:x1]; z *= 1 - ac[..., 3:]; z += ac[..., :3] * 255


def caja(cv, x0, y0, x1, y1, col, op=1.):
    x0, y0, x1, y1 = [int(round(v)) for v in (max(x0, 0), max(y0, 0), min(x1, W), min(y1, H))]
    if x1 > x0 and y1 > y0 and op > 0: cv[y0:y1, x0:x1] = cv[y0:y1, x0:x1] * (1 - op) + np.float32(col) * op


def mascara(pts, linea=0, cerrado=True, holgura=0):
    """Máscara suave de un polígono o de una línea, solo en su recuadro."""
    p = np.asarray(pts, float); g = linea + 3 + holgura; x0, y0 = np.maximum(p.min(0) - g, 0).astype(int); x1, y1 = np.minimum(p.max(0) + g + 1, (W, H)).astype(int)
    if x1 <= x0 or y1 <= y0: return None
    a = np.zeros((y1 - y0, x1 - x0), np.uint8); q = [np.int32(np.round((p - (x0, y0)) * 16))]
    if linea: cv2.polylines(a, q, cerrado, 255, max(int(round(linea)), 1), cv2.LINE_AA, 4)
    else: cv2.fillPoly(a, q, 255, cv2.LINE_AA, 4)
    return a.astype(np.float32) / 255, x0, y0, x1, y1


def pinta(cv, pts, col, op=1., linea=0, cerrado=True, brillo=0.):
    if op <= .004: return
    m = mascara(pts, linea, cerrado, 40 if brillo else 0)
    if m is None: return
    a, x0, y0, x1, y1 = m; z = cv[y0:y1, x0:x1]
    if brillo:
        s = cv2.resize(a, None, fx=.25, fy=.25, interpolation=cv2.INTER_AREA) if min(a.shape) > 8 else a; s = cv2.resize(cv2.GaussianBlur(s, (0, 0), 4.5), (x1 - x0, y1 - y0)); z += (s * brillo * op * 1.6)[..., None] * np.float32(col)
    a = a[..., None] * op; z *= 1 - a; z += a * np.float32(col)


def recorre(pts, p, q=0.):
    """Parte del recorrido entre q y p (0-1)."""
    pts = np.asarray(pts, float); d = np.r_[0, np.cumsum(np.hypot(*np.diff(pts, axis=0).T))]; a, b = q * d[-1], p * d[-1]; f = lambda s: [np.interp(s, d, pts[:, 0]), np.interp(s, d, pts[:, 1])]; return np.array([f(a)] + [x.tolist() for x, s in zip(pts, d) if a < s < b] + [f(b)])


def marco(cv, x0, y0, x1, y1, p, g=8, col=ROJO, largo=.22, op=1.):
    """El selector: cuatro esquinas que llegan desde afuera y se cierran."""
    if p <= 0: return
    k = rebote(min(p, 1), 1.7); ex = (1 - k) * 90; x0, y0, x1, y1 = x0 - ex, y0 - ex, x1 + ex, y1 + ex; L = max(min(x1 - x0, y1 - y0) * largo, 26); o = op * min(p * 3, 1)
    for x, y, sx, sy in ((x0, y0, 1, 1), (x1, y0, -1, 1), (x1, y1, -1, -1), (x0, y1, 1, -1)): e = [(x + sx * L, y), (x, y), (x, y + sy * L)]; pinta(cv, e, (0, 0, 0), .45 * o, g + 6, False); pinta(cv, e, col, o, g, False, .5)


# ---------------------------------------------------------------- fotografía
CURVA = np.interp(np.arange(256), [0, 24, 90, 165, 225, 255], [0, 8, 68, 166, 236, 255]).astype(np.uint8)
@functools.lru_cache(1)
def PLAN(): return json.loads((TRAB / 'plan.json').read_text())
@functools.lru_cache(24)
def hd(k, i): return cv2.imread(str(TRAB / 'hd' / k / f'{i:05d}.jpg'))


def foto(k, u, cam, w, h, luz=1., sat=.5, borron=(0, 0)):
    """Toma k a los u segundos de su inicio, en un lienzo w × h. cam = desplazamiento x, y y ancho, en px del original.
    Devuelve imagen, función original → lienzo y transformación de la referencia a este cuadro."""
    e = PLAN()[k]; i = int(lim(round(e['i0'] + u * FPS), e['i0'], e['i1'])); c = np.array(e['centro'][str(i)]); an = min(cam[2], e['w'], e['h'] * w / h); al = an * h / w
    cx, cy = [lim(cam[j], -(r - v) / 2, (r - v) / 2) for j, r, v in ((0, e['w'], an), (1, e['h'], al))]; s = w / (an * e['z']); im = hd(k, i); A = np.float32([[s, 0, w / 2 - s * (cx + e['w'] / 2) * e['z']], [0, s, h / 2 - s * (cy + e['h'] / 2) * e['z']]])
    r = cv2.warpAffine(im, A, (int(w), int(h)), flags=cv2.INTER_AREA if s < .75 else cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
    if borron[0] > 2: r = cv2.blur(r, (int(borron[0]), 1))
    if borron[1] > 2: r = cv2.blur(r, (1, int(borron[1])))
    r = cv2.LUT(r, CURVA).astype(np.float32); y = r @ np.float32([.114, .587, .299]); r = (r * sat + y[..., None] * (1 - sat)) * luz; z = w / an
    return r, (lambda p: (np.asarray(p, float) - c - (cx, cy)) * z + (w / 2, h / 2)), np.array(e['T'][str(i)]).reshape(3, 3)


def panel(cv, pol, k, u, cam, filo=None, dx=0, dy=0, v=(0, 0), **kw):
    """Toma dentro de un polígono. filo = índices de los lados que llevan línea roja; dx, dy = de dónde viene."""
    q = np.asarray(pol, float); x0, y0 = np.floor(q.min(0)).astype(int); x1, y1 = np.ceil(q.max(0)).astype(int); q = q + (dx, dy); m = mascara(q)
    if m is None: return None
    im, f, T = foto(k, u, cam, x1 - x0, y1 - y0, borron=(abs(v[0]) * .8, abs(v[1]) * .8), **kw); a, X0, Y0, X1, Y1 = m; ox, oy = int(round(x0 + dx)), int(round(y0 + dy)); im = cv2.warpAffine(im, np.float32([[1, 0, ox - X0], [0, 1, oy - Y0]]), (X1 - X0, Y1 - Y0), borderMode=cv2.BORDER_REPLICATE)
    a = a[..., None]; z = cv[Y0:Y1, X0:X1]; z *= 1 - a; z += im * a
    for i in filo or (): pinta(cv, [q[i], q[(i + 1) % len(q)]], ROJO, 1, 8, False, .35)
    return lambda p: f(p) + (ox, oy), T


def degrada(cv, y0, y1, op=1.):
    """Funde a negro: de y0 (nada) a y1 (todo), y sigue negro hasta la orilla."""
    a = np.zeros(H, np.float32); r = np.arange(H); p = np.clip((r - y0) / (y1 - y0), 0, 1); a = (p * p * (3 - 2 * p) * op).astype(np.float32)[:, None, None]; cv *= 1 - a; cv += a * np.float32(NEGRO)


@functools.lru_cache(1)
def malla(): yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); return xx, yy
def luz_roja(cv, p, ancho=190, fuerza=1.):
    """Barrido de luz roja en diagonal: pega más donde la carrocería es clara."""
    if not 0 < p < 1: return
    xx, yy = malla(); d = (xx + yy * .42 - mezcla(-500, W + H * .42 + 500, p)) / ancho; b = np.exp(-d * d) * fuerza; f = np.exp(-(d * 9) ** 2) * fuerza; y = cv @ np.float32([.114, .587, .299]) / 255; cv += (b * (y * 1.5 + .10))[..., None] * np.float32([40, 26, 255]) + (f * (.25 + y))[..., None] * np.float32([150, 140, 255])


@functools.lru_cache(1)
def fondo(): xx, yy = malla(); r = np.hypot((xx - W / 2) / W, (yy - H * .45) / H); return np.float32(NEGRO) + np.clip(1 - r * 1.5, 0, 1)[..., None] * np.float32([17, 15, 16])
@functools.lru_cache(1)
def grano(): return np.random.default_rng(3).normal(0, 2.4, (H + 64, W + 64, 1)).astype(np.float32)
@functools.lru_cache(1)
def vineta(): xx, yy = malla(); r = np.hypot((xx - W / 2) / W * 1.1, (yy - H / 2) / H * 1.05); return (1 - .42 * np.clip(r - .28, 0, 1) ** 1.3)[..., None].astype(np.float32)
@functools.lru_cache(4)
def escudo(al): e = cv2.imread(str(AQUI / 'marca' / 'escudo.png'), -1); ys, xs = np.where(e[..., 3] > 8); e = e[ys.min():ys.max() + 1, xs.min():xs.max() + 1].astype(np.float32) / 255; e[..., :3] *= e[..., 3:]; return cv2.resize(e, (int(e.shape[1] * al / e.shape[0]), al), interpolation=cv2.INTER_AREA)


# ---------------------------------------------------------------- textos en movimiento
def entra(cv, t, sp, x, y, t0, modo='golpe', t1=99.):
    """golpe: cae desde grande · sube: sale de su renglón · izq / der: barrido con borrón. Se va subiendo por su renglón."""
    if t < t0 or t >= t1: return
    h, w = sp.shape[:2]; q = tramo(t, t1 - .12, t1) if t1 < 90 else 0
    if q: return pega(cv, sp, x, y - (h + 10) * q ** 2, corte=(0, y - 4, W, y + h + 4), borron=(0, 60 * q))
    if modo == 'golpe': p = tramo(t, t0, t0 + .18); pega(cv, sp, x, y, 1 + .38 * (1 - sale(p)), min(1, .5 + 3 * p))
    elif modo == 'sube': p = sale(tramo(t, t0, t0 + .28)); v = (1 - tramo(t, t0, t0 + .28)) ** 3 * h * .5; pega(cv, sp, x, y + (1 - p) * (h + 10), corte=(0, y - 4, W, y + h + 4), borron=(0, v))
    else: s = -1 if modo == 'izq' else 1; r = tramo(t, t0, t0 + .28); pega(cv, sp, x + s * (1 - sale(r)) * W, y, borron=((1 - r) ** 3 * W * .45, 0))


def chapa(cv, txt, x, y, p, tam=34, fdo=BLANCO, tinta=(16, 14, 14), ancla=0.):
    """Etiqueta chica que se abre de lado a lado. ancla: 0 izquierda, .5 centro, 1 derecha."""
    if p <= 0: return
    r = rotulo(txt, tam, tinta, 800, 92, 1); an, al = r.shape[1] + 32, tam + 24; x -= an * ancla; g = sale(min(p, 1)); caja(cv, x, y, x + an * g, y + al, fdo); pega(cv, r, x + 16, y + (al - r.shape[0]) / 2, op=tramo(p, .5, .9), corte=(x, y, x + an * g, y + al))


def cabeza(cv, t):
    o = sale(tramo(t, .25, .6)); a = rotulo('RP AUTOS Y CAMIONES', 30, BLANCO, 800, 96, 1); b = rotulo('EL PODER DE UNA BUENA ELECCIÓN', 25, GRIS, 700, 88, 1); caja(cv, M, 138, M + 20, 160, ROJO, o); pega(cv, a, M + 34, 149 - a.shape[0] / 2, op=o); pega(cv, b, W - M - b.shape[1], 149 - b.shape[0] / 2, op=o)
    caja(cv, M, 186, W - M, 188, BLANCO, .22 * o); caja(cv, M, 185, M + (W - 2 * M) * t / DUR, 189, ROJO, o)


# ---------------------------------------------------------------- escenas
AN = W - 2 * M
def escena1(cv, t):
    """Gancho: el frente sale de lo negro con un barrido de luz; luego tres vehículos distintos, uno sobre otro."""
    cv[:] = NEGRO
    if t < 2.0:
        if t < .2: return
        p = tramo(t, .2, 2.0); z = mezcla(330, 226, sale(p, 5)) - 8 * p; im, _, _ = foto('gancho', t - .2, (-6, mezcla(-10, -36, sale(p, 3)), z), W, H, sat=.45, borron=(0, (1 - sale(tramo(t, .2, .55), 2)) * 46)); q = tramo(t, .2, 1.0)
        xx, yy = malla(); b = np.clip((mezcla(-500, W + H * .42 + 500, q) - xx - yy * .42) / 420, 0, 1)[..., None]; cv[:] = im * (.05 + .75 * b); luz_roja(cv, q, 210, 1.15); degrada(cv, 980, 300, .93); degrada(cv, 1500, 1920, .8)
        a, b1 = cabe('NO TODOS', AN, ancho=112), cabe('LOS', 214, ancho=84); b2 = cabe('VEHÍCULOS', AN - 214 - 34, ancho=92); y = 250; entra(cv, t, a, M, y, voz(.08), 'golpe'); y += a.shape[0] + 34; g = b1.shape[0]; entra(cv, t, b1, M, y + b2.shape[0] - g, voz(.64), 'golpe'); entra(cv, t, b2, W - M - b2.shape[1], y, voz(.80), 'golpe')
    else:
        a, b = cabe('ESTÁN HECHOS', AN, ancho=92), cabe('PARA LO MISMO.', AN, ROJO, ancho=88); y2 = 246 + a.shape[0] + 26; y0 = y2 + b.shape[0] + 40; al = (H - y0) / 3
        for j, (k, n, cx, cy, an) in enumerate((('banda_van', 'VAN', 0, 0, 262), ('banda_panel', 'PANEL', 6, 0, 270), ('banda_caja', 'CAJA SECA', -4, 0, 248))):
            ti = 2.0 + .25 * j; q = tramo(t, ti, ti + .3); s = -1 if j % 2 else 1; ya, yb = y0 + j * al, y0 + (j + 1) * al - (10 if j < 2 else -40); d = 34
            if q <= 0: continue
            panel(cv, [(0, ya + d), (W, ya - d + 20), (W, yb - d + 20), (0, yb + d)], k, t - 2.0, (cx - s * 10 * (t - ti), cy, an - 12 * tramo(t, ti, 4)), filo=(0,), dx=s * (1 - sale(q)) * W, v=((1 - q) ** 3 * 420, 0), luz=.92, sat=.45); chapa(cv, n, M if s > 0 else W - M, ya + 64, tramo(t, ti + .3, ti + .5), 40, ancla=0 if s > 0 else 1)
        entra(cv, t, a, M, 246, 2.0, 'golpe'); entra(cv, t, b, M, y2, voz(2.0), 'sube')
        luz_roja(cv, tramo(t, 3.35, 4.05), 150, .8)


def nombre(cv, t, num, a, b, y, t0, t1=99., tb=None):
    """Número de categoría y nombre en dos renglones."""
    n = rotulo(num, 58, ROJO, 900, 110); c = rotulo('/ 03', 34, GRIS, 700, 100); entra(cv, t, n, M, y, t0 + .02, 'sube', t1); entra(cv, t, c, M + n.shape[1] + 14, y + n.shape[0] - c.shape[0], t0 + .08, 'sube', t1); y += n.shape[0] + 24
    A = cabe(a, AN, ancho=100, tope=250); B = cabe(b, AN, ancho=100, tope=250); entra(cv, t, A, M, y, t0 + .06, 'izq', t1); entra(cv, t, B, M, y + A.shape[0] + 22, tb or t0 + .3, 'sube', t1); return y + A.shape[0] + B.shape[0] + 22


def sigue_marco(cv, f, T, pol, t, t0, h=18, **k): q = f(mueve(T, pol)); a, b = q.min(0) - h, q.max(0) + h; marco(cv, *a, *b, tramo(t, t0, t0 + .3), **k); return a, b


def escena2(cv, t):
    cv[:] = fondo()
    if t < 6.5:
        u = t - 4; e = sale(tramo(u, 0, .4)); r = panel(cv, [(0, 214), (W, 214), (W, 1080), (0, 1176)], 'vans', u, (mezcla(-34, -64, suave(tramo(u, 0, 2.5))) + (1 - e) * 60, 24, mezcla(362, 346, u / 2.5)), filo=(2,), v=((1 - e) * 120, 0), sat=.5); f, T = r
        sigue_marco(cv, f, T, [(606, 282), (856, 282), (856, 446), (606, 446)], t, 4.55)
        nombre(cv, t, '01', 'CAMIONETAS', 'DE CARGA', 1216, 4.0, tb=voz(4.0)); q = tramo(u, .5, .85); panel(cv, [(0, 1716), (W, 1626), (W, H), (0, H)], 'mov', u * .9, (14 - 10 * u, -36, 286), filo=(0,), dx=(1 - sale(q)) * W, v=((1 - q) ** 3 * 400, 0), sat=.5, luz=.8) if q > 0 else None
    elif t < 9.0:
        u = t - 6.5; f, T = panel(cv, [(0, 700), (W, 610), (W, H), (0, H)], 'caja_seca', u, (0, mezcla(28, 40, u / 2.5), mezcla(262, 236, suave(u / 2.5))), filo=(0,), sat=.5); degrada(cv, 1560, 1900, .85)
        nombre(cv, t, '02', 'CAMIONES', 'DE CAJA SECA', 244, 6.5, tb=voz(5.48)); q = tramo(u, .6, .92)
        if q > 0:
            f, T = panel(cv, [(0, 700), (W, 610), (W, 1142), (0, 1232)], 'volumen', .10 + u, (-10, 0, mezcla(416, 392, u / 2.5)), filo=(0, 2), dx=(1 - sale(q)) * W, v=((1 - q) ** 3 * 420, 0), sat=.5); e = PLAN()['volumen']; p = f(e['esq'][str(int(lim(round(e['i0'] + (.10 + u) * FPS), e['i0'], e['i1'])))]); a, b = p.min(0) - 16, p.max(0) + 16; marco(cv, max(a[0], 30), max(a[1], 640), min(b[0], W - 30), min(b[1], 1112), tramo(u, .95, 1.25))
    else:
        u = t - 9; q = tramo(u, 0, .42); e = 1 - sale(q); cam = (mezcla(22, -6, u / 2), 4, mezcla(462, 430, suave(u / 2))); y0, y1 = 214, 1176; v = (0, (1 - q) ** 3 * 380)
        for pol, s in (([(0, y0), (640, y0), (500, y1), (0, y1)], -1), ([(640, y0), (W, y0), (W, y1), (500, y1)], 1)): r = panel(cv, [(0, y0), (W, y0), (W, y1), (0, y1)], 'reparto', u, cam, sat=.5) if q >= 1 and s < 0 else mitad(cv, pol, (0, y0, W, y1), 'reparto', u, cam, s * e * 1100, v) if q < 1 else r
        if q >= 1: f, T = r; sigue_marco(cv, f, T, [(868, 222), (1244, 222), (1244, 474), (868, 474)], t, 9.5, 14); pinta(cv, [(640, y0), (500, y1)], ROJO, 1 - tramo(u, .42, .75), 9, False, .5)
        pinta(cv, [(0, y1), (W, y1)], ROJO, 1, 8, False, .35); nombre(cv, t, '03', 'CAMIONES', 'DE REPARTO', 1222, 9.0, tb=voz(7.28)); q = tramo(u, .5, .85); panel(cv, [(0, 1716), (W, 1626), (W, H), (0, H)], 'calle', u, (20, -190 + 20 * u, 440), filo=(0,), dx=-(1 - sale(q)) * W, v=((1 - q) ** 3 * 400, 0), sat=.5, luz=.85) if q > 0 else None


def mitad(cv, pol, marco_, k, u, cam, dy, v):
    x0, y0, x1, y1 = marco_; im, f, T = foto(k, u, cam, x1 - x0, y1 - y0, sat=.5, borron=(0, v[1])); m = mascara(np.asarray(pol, float) + (0, dy))
    if m is not None: a, X0, Y0, X1, Y1 = m; im = cv2.warpAffine(im, np.float32([[1, 0, x0 - X0], [0, 1, y0 + dy - Y0]]), (X1 - X0, Y1 - Y0), borderMode=cv2.BORDER_REPLICATE); a = a[..., None]; z = cv[Y0:Y1, X0:X1]; z *= 1 - a; z += im * a
    return (lambda p: f(p) + (x0, y0)), T


def tecnica(cv, t, k, u, cam, luz=.62, y0=430, y1=H, sat=.28):
    """Base de la parte técnica: toma casi en blanco y negro que se funde a negro en sus orillas."""
    h = y1 - y0; im, f, T = foto(k, u, cam, W, h, luz=luz, sat=sat); r = np.arange(h, dtype=np.float32); g = np.minimum(np.clip(r / 170, 0, 1), np.clip((h - r) / 260, 0, 1)); cv[:] = NEGRO; cv[y0:y1] = im * (g * g * (3 - 2 * g))[:, None, None] + np.float32(NEGRO); return (lambda p: f(p) + (0, y0)), T
def concepto(cv, t, a, b, t0, tb, ancho=100):
    A, B = cabe(a, AN, ancho=ancho, tope=260), cabe(b, AN * .74, ROJO, ancho=100, tope=130); entra(cv, t, A, M, 246, t0, 'izq'); entra(cv, t, B, M, 246 + A.shape[0] + 24, tb, 'sube'); return 246 + A.shape[0] + B.shape[0] + 24


def cota(cv, a, b, p, txt, lado=(0, 0), g=5):
    """Línea de medida con topes, sin número: solo nombra la dimensión."""
    if p <= 0: return
    a, b = np.array(a, float) + lado, np.array(b, float) + lado; d = (b - a) / (np.hypot(*(b - a)) + 1e-6); nrm = np.array([-d[1], d[0]]) * 17; c = (a + b) / 2; e = sale(min(p, 1)); A, B = c + (a - c) * e, c + (b - c) * e
    pinta(cv, [A, B], BLANCO, 1, g, False, .25); [pinta(cv, [q - nrm, q + nrm], BLANCO, 1, g, False) for q in (A, B)]; chapa(cv, txt, c[0], c[1] - 27, tramo(p, .6, 1.5), 30, ancla=.5)


SUELO = cv2.getPerspectiveTransform(np.float32([(0, 0), (1, 0), (1, 1), (0, 1)]), np.float32([(341, 322), (476, 300), (528, 408), (383, 428)]))     # huella de la van en el piso
RUTAS = [[(734, 137), (728, 176), (738, 214), (712, 254)], [(760, 157), (752, 190), (746, 222), (712, 254)], [(787, 183), (770, 208), (748, 232), (712, 254)], [(822, 227), (790, 236), (752, 246), (712, 254)], [(852, 259), (806, 258), (760, 258), (712, 254)]]
CALLE = [[(712, 254), (672, 270), (628, 286), (584, 284), (546, 250), (512, 190), (478, 110), (440, 20), (424, -30)], [(712, 254), (672, 270), (628, 290), (610, 322), (628, 380), (672, 470), (724, 566), (784, 680), (812, 740)]]
def curvo(p, n=60): p = np.asarray(p, float); s = np.r_[0, np.cumsum(np.hypot(*np.diff(p, axis=0).T))]; from scipy.interpolate import PchipInterpolator as I; q = np.linspace(0, s[-1], n); return np.c_[I(s, p[:, 0])(q), I(s, p[:, 1])(q)]


def escena3(cv, t):
    if t < 13.5:                                                             # MOVILIDAD: el camino sale de las ruedas de la van
        u = t - 11; f, T = tecnica(cv, t, 'mov', u, (mezcla(4, -8, u / 2.5), -14, mezcla(416, 384, suave(u / 2.5))), .80); e = PLAN()['mov']; T = np.array(e['G'][str(int(lim(round(e['i0'] + u * FPS), e['i0'], e['i1'])))]).reshape(3, 3); G = lambda q: f(mueve(T, mueve(SUELO, q)))
        p = sale(tramo(t, 11.35, 12.0), 3)
        for x in (0, 1): pinta(cv, recorre(G([(x, y) for y in np.linspace(1.02, 3.1, 14)]), max(p, .01)), ROJO, .95, 8, False, .5)
        for j in range(6):
            y = 1.10 + ((j * .36 + max(t - 11.6, 0) * 1.25) % 2.16); o = tramo(t, 11.6, 11.9) * lim((y - 1.08) / .25) * lim((3.1 - y) / .7)
            pinta(cv, G([(.14, y), (.5, y + .18), (.86, y), (.86, y + .13), (.5, y + .31), (.14, y + .13)]), ROJO, .9 * o, brillo=.35)
        for x, y, d in ((0, .97, 0), (1, .97, .1)):
            q = tramo(t, 11.3 + d, 11.6 + d)
            if q > 0: a = np.linspace(0, 2 * math.pi, 40); pinta(cv, G([(x + .17 * rebote(q) * math.cos(v), y + .10 * rebote(q) * math.sin(v)) for v in a]), BLANCO, 1, 6, True, .3)
        cota(cv, G([(-.27, .0)])[0], G([(-.27, .94)])[0], tramo(t, 11.75, 12.15) * 1.5, 'LARGO'); concepto(cv, t, 'MOVILIDAD', 'PARA LLEGAR.', 11.0, voz(9.36))
    elif t < 16.5:                                                           # ESPACIO: la caja de carga se vuelve volumen
        u = t - 13.5; e = PLAN()['volumen']; i = str(int(lim(round(e['i0'] + u * FPS), e['i0'], e['i1']))); C = np.array(e['esq'][i]); f, T = tecnica(cv, t, 'volumen', u, ((C[:, 0].min() + C[:, 0].max()) / 2 - e['centro'][i][0], 0, mezcla(372, 352, suave(u / 3))), .66, 540, 1660); g = f; FAI, FAD, TAD, TAI, FBD, TBD = C; FBI, TBI = FAI + (FBD - FAD) * .97, TAI + (TBD - TAD) * .97; F, B = np.array([FAI, FAD, FBD, FBI]), np.array([TAI, TAD, TBD, TBI]); corte = lambda s: g(F + (B - F) * s)
        lleno = suave(tramo(t, 14.35, 15.55)); s = 1 - lleno; a, b = corte(s), corte(1.0)
        if lleno > 0: pinta(cv, [a[0], b[0], b[1], a[1]], ROJO, .50); pinta(cv, [a[1], b[1], b[2], a[2]], ROJO, .38); pinta(cv, a, ROJO, .30 if s > .01 else .30 - .20 * tramo(t, 15.55, 15.8))
        for r in np.arange(.2, 1, .2):
            if r > s + .01: q = corte(r); pinta(cv, [q[0], q[1], q[2]], BLANCO, .35 * tramo(r - s, 0, .1), 3, False)
        p = tramo(t, 13.75, 14.35); a, b = corte(0), corte(1)
        for x, y, d, o in ((a[2], a[1], 0, 1), (a[1], a[0], .1, 1), (a[1], b[1], .1, 1), (a[2], b[2], .2, 1), (a[0], b[0], .25, 1), (b[0], b[1], .35, 1), (b[1], b[2], .4, 1), (a[0], a[3], .3, .35), (a[3], a[2], .35, .35), (b[0], b[3], .5, .35), (b[3], b[2], .5, .35), (a[3], b[3], .5, .35)):
            q = sale(tramo(p, d * .6, d * .6 + .5), 3)
            if q > 0: pinta(cv, recorre([x, y], q), ROJO if o == 1 else BLANCO, o, 7 if o == 1 else 3, False, .5 * o)
        if 0 < lleno < 1: pinta(cv, corte(s), BLANCO, .9, 5, True, .5)
        cota(cv, a[1], b[1], tramo(t, 14.0, 14.4) * 1.5, 'LARGO', (18, -74)); cota(cv, a[0], a[1], tramo(t, 14.15, 14.55) * 1.5, 'ANCHO', (-30, -66)); cota(cv, a[1], a[2], tramo(t, 14.3, 14.7) * 1.5, 'ALTO', (-86, 20)); concepto(cv, t, 'ESPACIO', 'PARA CARGAR.', 13.5, voz(11.47), 112)
    else:                                                                    # DISTRIBUCIÓN: del lote a la calle
        u = t - 16.5; f, T = tecnica(cv, t, 'calle', u, (mezcla(18, -14, u / 2.5), -10, mezcla(484, 468, u / 2.5)), .66); G = lambda q: f(mueve(T, q))
        for j, r in enumerate(RUTAS): p = suave(tramo(t, 16.75 + .06 * j, 17.35 + .06 * j)); (pinta(cv, recorre(G(curvo(r)), p), ROJO, 1, 7, False, .5), pinta(cv, [G([r[0]])[0] + (9 * math.cos(v), 9 * math.sin(v)) for v in np.linspace(0, 6.28, 16)], BLANCO, 1)) if p > 0 else None
        for r in CALLE:
            p = suave(tramo(t, 17.3, 18.2)); q = G(curvo(r, 90))
            if p > 0: pinta(cv, recorre(q, p), ROJO, 1, 14, False, .7)
            for j in range(5):
                s = ((t - 17.5) * .55 + j * .2) % 1
                if t > 17.5 and s < p: a = recorre(q, min(s + .035, p), s); pinta(cv, a, BLANCO, 1, 7, False, .3)
        p = tramo(t, 17.1, 17.4)
        if p > 0: c = G([(699, 282)])[0]; k = rebote(p); chapa(cv, 'LOTE RP', c[0], c[1] - 34 * k, p * 1.5, 38, ROJO, BLANCO, .5)
        concepto(cv, t, 'DISTRIBUCIÓN', 'PARA CUMPLIR.', 16.5, voz(13.52), 90)


def escena4(cv, t):
    cv[:] = fondo()
    if t < 20.5:                                                             # tres cortes: el selector pasa por cada categoría
        j = int((t - 19) / .5 + 1e-6); u = t - 19 - j * .5; k, ini, dx, dy, an, txt, pol = (('mov', .9, 0, -60, 330, 'CAMIONETA', TOMAS['mov'][4]), ('gancho', 1.3, 2, -14, 344, 'CAJA SECA', TOMAS['gancho'][4]), ('reparto', .8, 6, 0, 446, 'REPARTO', [(868, 222), (1244, 222), (1244, 474), (868, 474)]))[j]; e = sale(tramo(u, 0, .2)); im, f, T = foto(k, ini + u, (dx + (1 - e) * 50 * (-1) ** j, dy, an * (1.06 - .1 * u / .5)), W, 1300, luz=.9, sat=.45, borron=((1 - e) * 170, 0)); cv[:1300] = im; degrada(cv, 1000, 1290, 1.); degrada(cv, 330, 60, .75)
        q = f(mueve(T, pol)); p0, p1 = np.maximum(q.min(0) - 18, (34, 216)), np.minimum(q.max(0) + 18, (W - 34, 1240)); marco(cv, *p0, *p1, tramo(u, .05, .3), 10); chapa(cv, txt, M, 1290, tramo(u, .08, .25), 44, ROJO, BLANCO)
        a, b = cabe('LA MEJOR', AN * .8, ancho=100), cabe('ELECCIÓN', AN, ancho=104); entra(cv, t, a, M, 1392, voz(14.80), 'sube'); entra(cv, t, b, M, 1392 + a.shape[0] + 24, voz(15.12), 'golpe')
    elif t < 22.0:                                                           # GRANDE se infla hasta no caber y se aplasta
        a = cabe('NO ES LA MÁS', AN, ancho=88); y = 640; entra(cv, t, a, M, y, 20.5, 'izq', 21.86); t0 = voz(16.56) - .04
        if t >= t0:
            p = suave(tramo(t, t0 + .30, t0 + .62)); an = 92 + int(round(33 * p / 3)) * 3; q = tramo(t, 21.74, 21.96); g = rotulo('GRANDE.', 300, BLANCO, 900, an); k = AN / rotulo('GRANDE.', 300, BLANCO, 900, 92).shape[1] * (1 + .35 * (1 - sale(tramo(t, t0, t0 + .16)))) * mezcla(1, 1.75, p) * (1 + .03 * tramo(t, t0 + .1, 21.7)); y2 = 1130
            pega(cv, g, W / 2 - g.shape[1] / 2, y2 - g.shape[0] / 2, k, ky=k * (1 - q) ** 2 + .02 if q else k); r = sale(tramo(t, 21.62, 21.78), 3)
            if r > 0: caja(cv, 0, y2 - 11, W * r, y2 + 11, ROJO, 1)
    else:                                                                    # la correcta entra exacta en el marco
        u = t - 22; t3 = voz(18.52); x = lim(u - .3, 0, 2.69); q = tramo(u, .3, .68); luz = mezcla(.30, 1., sale(tramo(t, t3 + .1, t3 + .4)))
        if q > 0:                                                            # la flotilla espera a oscuras y se enciende con "tu negocio"
            f, T = panel(cv, [(0, 1010), (W, 910), (W, H), (0, H)], 'vans', x, (mezcla(-48, -66, x / 2.7), 36, mezcla(388, 350, suave(x / 2.7))), filo=(0,), dy=(1 - sale(q)) * 900, v=(0, (1 - q) ** 3 * 380), sat=.5, luz=luz); sigue_marco(cv, f, T, [(606, 282), (856, 282), (856, 446), (606, 446)], t, t3 + .22, g=10); degrada(cv, 1620, 1960, .8)
        caja(cv, 0, 1130 - 11 * (1 - tramo(u, 0, .2)), W, 1130 + 11 * (1 - tramo(u, 0, .2)), ROJO, 1 - tramo(u, .1, .25))
        a, b, c = cabe('ES LA QUE', AN * .72, ancho=100), cabe('NECESITA', AN, ancho=106), cabe('TU NEGOCIO.', AN - 84, ancho=92); y1 = 262; y2 = y1 + a.shape[0] + 34; y3 = y2 + b.shape[0] + 74
        entra(cv, t, a, M, y1, voz(17.28), 'sube'); entra(cv, t, b, M, y2, voz(17.88), 'golpe'); p = tramo(t, t3, t3 + .22); x0, y0, x1, yf = M, y3 - 42, W - M, y3 + c.shape[0] + 42
        if p > 0: g = sale(p); caja(cv, x0, y0, x0 + (x1 - x0) * g, yf, ROJO); entra(cv, t, c, W / 2 - c.shape[1] / 2, y3, t3 + .04, 'golpe')
        luz_roja(cv, tramo(t, t3 + .1, t3 + .75), 180, .9)


def tarjeta(k, u, cam, w=520, h=760): im, _, _ = foto(k, u, cam, w, h, luz=.98, sat=.5); return im
def en3d(cv, im, cx, cy, ang, esc, op=1., foco=1700.):
    """Tarjeta girada sobre su eje vertical, con reflejo en el piso. Devuelve su recuadro."""
    h, w = im.shape[:2]; c, s = math.cos(ang), math.sin(ang); q = [(cx + x * c * esc * foco / (foco + x * s * esc), cy + y * esc * foco / (foco + x * s * esc)) for x, y in ((-w / 2, -h / 2), (w / 2, -h / 2), (w / 2, h / 2), (-w / 2, h / 2))]; q = np.float32(q)
    for ref in (1, 0):
        d = q.copy(); fu = im
        if ref: d = np.float32([q[3] + (0, 10), q[2] + (0, 10), q[2] + (0, 10) + (q[2] - q[1]) * .5, q[3] + (0, 10) + (q[3] - q[0]) * .5]); fu = im[::-1][:h // 2]
        m = mascara(d)
        if m is None: continue
        a, x0, y0, x1, y1 = m; A = cv2.getPerspectiveTransform(np.float32([(0, 0), (fu.shape[1], 0), (fu.shape[1], fu.shape[0]), (0, fu.shape[0])]), d - np.float32([x0, y0])); r = cv2.warpPerspective(fu, A, (x1 - x0, y1 - y0), flags=cv2.INTER_AREA, borderMode=cv2.BORDER_REPLICATE)
        o = a[..., None] * op * (1 if not ref else (.26 * np.clip(1 - np.linspace(0, 1.25, y1 - y0), 0, 1))[:, None, None].astype(np.float32)); z = cv[y0:y1, x0:x1]; z *= 1 - o; z += r * o
    return q


@functools.lru_cache(1)
def halo(): xx, yy = malla(); r = np.hypot(xx - W / 2, (yy - 560) * .9) / 620; return (np.exp(-r ** 2 * 2.4)[..., None] * np.float32([20, 14, 92])).astype(np.float32)
def escena5(cv, t):
    if t < 27.0:                                                             # selección final: tres tarjetas y el selector que escoge
        cv[:] = fondo(); u = t - 25; a, b, c = cabe('ENCUENTRA EL QUE', AN, ancho=88), cabe('SE ADAPTA', AN, ROJO, ancho=106), cabe('A TU NEGOCIO.', AN, ancho=90); y = 246; entra(cv, t, a, M, y, 25.0, 'sube'); y += a.shape[0] + 26; entra(cv, t, b, M, y, voz(20.24), 'golpe'); y += b.shape[0] + 26; entra(cv, t, c, M, y, voz(20.76), 'sube')
        g = suave(tramo(u, 0, 2)); TJ = (('mov', .5, (26, -34, 262)), ('caja_seca', .3, (0, 34, 258)), ('reparto', .3, (8, 0, 418))); foco_ = 0 if u < .75 else 2 if u < 1.2 else 1; rec = {}
        for j in sorted((0, 2, 1), key=lambda j: (j == foco_, j == 1)): e = sale(tramo(u, .08 * j, .5 + .08 * j)); lado = j - 1; act = j == foco_; rec[j] = en3d(cv, tarjeta(TJ[j][0], TJ[j][1] + u, TJ[j][2]) * (1 if act else .50), W / 2 + lado * mezcla(700, 322, e), 1210 + (1 - e) * 160, lado * mezcla(1.25, .62 - .10 * g, e), (1.06 if j == 1 else .92) * (1 + .03 * g) * (1.05 if act and j != 1 else 1), min(1, e * 1.5))
        ts = (.42, .78, 1.22)[(0, 2, 1).index(foco_)]; q = rec[foco_]; marco(cv, q[:, 0].min() - 16, q[:, 1].min() - 16, q[:, 0].max() + 16, q[:, 1].max() + 16, tramo(u, ts, ts + .22), 10)
        q = tramo(t, 26.82, 27.0); cv *= 1 - q ** 2
    else:                                                                    # firma
        u = t - 27; cv[:] = np.float32(NEGRO) * .7; cv += halo() * (.9 * sale(tramo(u, .05, .7))); e = escudo(440); h, w = e.shape[:2]; x, y = (W - w) / 2, 330; k = 1 + .5 * (1 - sale(tramo(u, .06, .34))); pega(cv, e, x, y, k, tramo(u, .06, .14)); marco(cv, x - 46, y - 46, x + w + 46, y + h + 46, tramo(u, .3, .62), 9, op=1 - .0 * u)
        q = tramo(u, .36, 1.0)
        if 0 < q < 1: xx, yy = np.meshgrid(np.arange(w), np.arange(h)); b = np.exp(-(((xx + yy * .42) - mezcla(-120, w + h * .42 + 120, q)) / 46) ** 2).astype(np.float32) * e[..., 3]; X, Y = int(x), int(y); cv[Y:Y + h, X:X + w] += (b * 150)[..., None] * np.float32([.7, .75, 1.])
        a = cabe('RP AUTOS Y CAMIONES', AN, ancho=84); y1 = y + h + 104; entra(cv, t, a, M, y1, voz(21.92), 'sube'); l = cabe('MOVEMOS TUS PROYECTOS HACIA ADELANTE.', AN, ancho=84, peso=600); y2 = y1 + a.shape[0] + 26; entra(cv, t, l, M, y2, 28.25, 'sube')
        d = cabe('AV. PROGRESO NACIONAL 2101', AN - 90, ancho=92, peso=800); entra(cv, t, d, (W - d.shape[1]) / 2, 1492, 28.1, 'sube'); d2 = rotulo('CHIHUAHUA, CHIH.', 36, GRIS, 700, 96, 3); entra(cv, t, d2, (W - d2.shape[1]) / 2, 1492 + d.shape[0] + 24, 28.2, 'sube'); q = sale(tramo(t, 28.1, 28.45)); caja(cv, W / 2 - 60 * q, 1452, W / 2 + 60 * q, 1458, ROJO)
        c = rotulo('ESCRÍBENOS POR WHATSAPP', 44, BLANCO, 700, 96, 2); y3 = y2 + l.shape[0] + 72; entra(cv, t, c, (W - c.shape[1]) / 2, y3, 27.75, 'sube'); n = cabe('614-483-7217', AN - 90, ancho=92); y4 = y3 + c.shape[0] + 28; al = n.shape[0] + 84; p = tramo(t, 27.8, 28.05)
        if p > 0: g = sale(p); lat = 1 + .012 * max(0, math.sin((t - 28.5) * 2 * math.pi)) if t > 28.5 else 1; caja(cv, W / 2 - AN / 2 * g * lat, y4 + al / 2 * (1 - lat), W / 2 + AN / 2 * g * lat, y4 + al / 2 * (1 + lat), ROJO); entra(cv, t, n, (W - n.shape[1]) / 2, y4 + 42, 27.92, 'golpe') if lat == 1 else pega(cv, n, (W - n.shape[1]) / 2, y4 + 42, lat)


ESC = ((0, escena1), (4, escena2), (11, escena3), (19, escena4), (25, escena5))
def pinta_escena(t): cv = np.zeros((H, W, 3), np.float32); next(f for a, f in reversed(ESC) if t >= a)(cv, t); return cv


def cuadro(i):
    t = i / FPS + 1e-4; z = next(((c, s) for c, s in LATIGO if abs(t - c) < .117), None)
    if z:                                                                    # latigazo: las dos tomas pasan juntas frente a la cámara
        c, s = z; p = (t - c + .1167) / .2334; q = suave(p); v = 6 * p * (1 - p) * W * .14; A, B = pinta_escena(min(t, c - .002)), pinta_escena(max(t, c + .002)); d = int(round(q * W)); cv = np.hstack([A, B])[:, d:d + W] if s > 0 else np.hstack([B, A])[:, W - d:2 * W - d]; cv = cv2.blur(np.ascontiguousarray(cv), (max(int(v) | 1, 1), 1))
    else: cv = pinta_escena(t)
    for c, g in ((.2, .25), (2.0, .16), (11.0, .25), (19.0, .4), (19.5, .22), (20.0, .22)):                # golpe de luz en los acentos
        if c <= t < c + .1: cv += (255 - cv) * g * (1 - (t - c) / .1)
    cv *= vineta()
    if .2 < t < 26.9: cabeza(cv, t)
    a, b = np.random.default_rng(i).integers(0, 64, 2); cv += grano()[a:a + H, b:b + W]; return np.clip(cv, 0, 255).round().astype(np.uint8)


# ---------------------------------------------------------------- salida
BT = ['-color_primaries', 'bt709', '-color_trc', 'bt709', '-colorspace', 'bt709', '-color_range', 'tv']
def _tramo(a):
    i0, i1, sal = a; p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-vf', 'scale=out_color_matrix=bt709:out_range=tv,format=yuv420p', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '13', *BT, str(sal)], stdin=subprocess.PIPE)
    for i in range(i0, i1): p.stdin.write(cuadro(i).tobytes())
    p.stdin.close()
    if p.wait(): raise SystemExit(f'ffmpeg falló en el tramo {i0}-{i1}')
def _mini(t): return cv2.resize(cuadro(int(round(t * FPS))), (432, 768), interpolation=cv2.INTER_AREA)


def main():
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); a.add_argument('--revisar'); a.add_argument('--tiempos', nargs='*', type=float); a.add_argument('--salida'); a.add_argument('--partes', nargs='*', type=int, help='rehace solo estos tramos de 2.5 s (0 a 11)'); o = a.parse_args()
    if not (TRAB / 'plan.json').exists(): sys.exit('Primero corre: python3 tomas.py')
    if o.revisar:
        ts = o.tiempos or list(np.arange(.5, 30, 1.2))
        with ProcessPoolExecutor(4) as ex: ims = list(ex.map(_mini, ts))
        for im, t in zip(ims, ts): cv2.putText(im, f'{t:.2f}', (8, 762), 0, .6, (0, 0, 0), 4); cv2.putText(im, f'{t:.2f}', (8, 762), 0, .6, (255, 255, 255), 1)
        c = 6; ims += [np.zeros_like(ims[0])] * (-len(ims) % c); cv2.imwrite(o.revisar, np.vstack([np.hstack(ims[i:i + c]) for i in range(0, len(ims), c)]), [1, 88])
    if o.salida:
        import pista
        N = int(DUR * FPS); k = 12; c = np.linspace(0, N, k + 1).astype(int); partes = [(c[i], c[i + 1], TRAB / f'p{i:02d}.mp4') for i in range(k)]
        with ProcessPoolExecutor(4) as ex: pz = ex.submit(pista.pista, TRAB / 'audio.wav'); list(ex.map(_tramo, [p for i, p in enumerate(partes) if o.partes is None or i in o.partes])); pz.result()
        (TRAB / 'lista.txt').write_text(''.join(f"file '{p[2]}'\n" for p in partes)); Path(o.salida).parent.mkdir(parents=True, exist_ok=True)
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', str(TRAB / 'lista.txt'), '-i', str(TRAB / 'audio.wav'), '-c:v', 'libx264', '-preset', 'medium', '-crf', '19', '-maxrate', '14M', '-bufsize', '28M', '-profile:v', 'high', '-g', '60', *BT, '-c:a', 'aac', '-b:a', '256k', '-ar', '48000', '-t', str(DUR), '-movflags', '+faststart', o.salida], check=True); print(o.salida)


if __name__ == '__main__': main()
