#!/usr/bin/env python3
"""RP Autos y Camiones: anuncio "toma satélite". Vertical de 22 s: la vista baja desde la avenida, cae en el lote y enseña qué hay.

  python3 preparar.py                                             una sola vez: prepara las tomas
  python3 satelite.py --revisar hoja.jpg [--tiempos 0 1.2 2.4]    cuadros sueltos, en segundos
  python3 satelite.py --salida listos/RP.mp4 [--partes 3 4]       video completo con sonido (o rehace solo unos tramos)

Los modelos salen de modelos.json. Usa el pincel y la letra de ../rp-autos-eleccion/eleccion.py."""
import argparse, functools, json, math, subprocess, sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import cv2
import numpy as np
from scipy.interpolate import PchipInterpolator
from preparar import AQUI, TRAB
import eleccion as E
from eleccion import AN, BLANCO, BT, CURVA, FPS, GRIS, H, M, NEGRO, ROJO, W, cabe, caja, chapa, degrada, entra, foto, lim, luz_roja, marco, mascara, mezcla, mueve, panel, pega, pinta, rebote, recorre, rotulo, sale, suave, tramo
E.AQUI, E.TRAB = AQUI, TRAB; E.letra.cache_clear()
_letra = E.ImageFont.truetype
def _fuente(ruta, tam): return _letra(str(AQUI.parent / 'rp-autos-eleccion' / 'fuentes' / Path(ruta).name), tam)
E.ImageFont.truetype = _fuente

DUR = 22.0
# voz: (desde, hasta) en voz.mp3 y segundo del anuncio en que entra
VOZ = [(0.00, 1.52, 0.50), (1.60, 2.42, 5.00), (2.43, 5.58, 5.92), (5.67, 6.50, 9.62), (6.51, 7.65, 11.62), (7.69, 9.14, 13.56), (9.20, 11.20, 15.62), (11.27, 13.31, 18.15), (13.33, 14.48, 20.38)]
MODELOS = json.loads((AQUI / 'modelos.json').read_text())
PISO, SAT = 38.0, .78                                                        # desde qué segundo del vuelo hay seguimiento; color
# contorno de cada unidad vista desde arriba (segundo 46.5 del vuelo): solo las que traen banderita de venta
UNIDADES = {'pickups': [(872, 245, 972, 282), (880, 276, 986, 312), (890, 308, 993, 348)], 'vans': [(914, 366, 1028, 418), (928, 407, 1053, 455), (943, 449, 1063, 505)], 'cajas': [(952, 482, 1127, 557), (964, 536, 1168, 622)]}
FILA = [(866, 238), (980, 240), (1000, 300), (1036, 366), (1070, 440), (1132, 484), (1176, 545), (1172, 622), (962, 624), (940, 512), (858, 498), (858, 412), (902, 400), (884, 330)]
TECHOS = [(190, 200), (272, 232), (342, 258), (420, 296), (532, 292), (622, 322), (718, 362), (572, 500), (852, 362), (985, 405)]      # dónde se clava cada marcador (segundo 57.5)
AVENIDA = np.float32([(672, 640), (672, 130), (742, 130), (768, 640)])       # tramo de calle donde va escrito el nombre: abajo izq, arriba izq, arriba der, abajo der


# ---------------------------------------------------------------- bajada
_T = PchipInterpolator([0, 1.2, 2.2, 2.7, 3.6, 4.4, 5.0, 5.6], [10, 11.3, 12.8, 15.5, 29, 40.6, 43.0, 43.6])
def vuelo(t): return float(_T(t)) if t < 5.6 else 43.6 + (t - 5.6)
_CX = PchipInterpolator([12.5, 24, 27, 30, 34, 38], [566, 650, 700, 760, 890, 900])
@functools.lru_cache(16)
def cruda(i): return cv2.imread(str(TRAB / 'bajada' / f'{i:05d}.jpg'))
def plan(k): return E.PLAN()[k]


def aerea(cv, t, cam=(0, 0, 405), luz=1.):
    """Vista desde el aire. Muy rápida: junta varios cuadros del vuelo como lo haría el obturador. Despacio: usa la toma nítida."""
    s = vuelo(t); i = int(round(s * FPS)); e = plan('lote')
    if s >= 42.7: im, f, T = foto('lote', s - 38.0, cam, W, H, luz=luz, sat=SAT); cv[:] = im; return f, T
    v = (vuelo(t + 1 / FPS) - s) * FPS; n = int(lim(round(v * .8), 1, 10)); ac = 0
    for q in np.linspace(0, v * .7, n) if n > 1 else [0.]:
        j = s * FPS + q; a = cruda(int(round(j))); k = j / FPS; cx = float(_CX(max(k, 12.5))) if k < 38 else mezcla(900, e['centro'][str(int(round(j)))][0] + cam[0], suave(tramo(k, 38, 42.7))); an = cam[2]; z = W / an; ac = ac + cv2.warpAffine(a, np.float32([[z, 0, W / 2 - z * cx], [0, z, H / 2 - z * 360]]), (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE).astype(np.float32)
    r = cv2.LUT(np.clip(ac / n, 0, 255).astype(np.uint8), CURVA).astype(np.float32); y = r @ np.float32([.114, .587, .299]); cv[:] = (r * SAT + y[..., None] * (1 - SAT)) * luz
    if s < PISO: return None, None
    cx = mezcla(900, e['centro'][str(i)][0] + cam[0], suave(tramo(s, 38, 42.7))); z = W / cam[2]; return (lambda p: (np.asarray(p, float) - (cx, 360)) * z + (W / 2, H / 2)), np.array(e['T'][str(i)]).reshape(3, 3)


# ---------------------------------------------------------------- piezas
def cabeza(cv, t):
    o = sale(tramo(t, .1, .4)); a = rotulo('RP AUTOS Y CAMIONES', 30, BLANCO, 800, 96, 1); b = rotulo('CHIHUAHUA, CHIH.', 25, BLANCO, 700, 88, 1); caja(cv, M, 138, M + 20, 160, ROJO, o); pega(cv, a, M + 34, 149 - a.shape[0] / 2, op=o); pega(cv, b, W - M - b.shape[1], 149 - b.shape[0] / 2, op=o * .8); caja(cv, M, 186, W - M, 188, BLANCO, .30 * o); caja(cv, M, 185, M + (W - 2 * M) * t / DUR, 189, ROJO, o)


def sombra(cv, y0, y1, fuerza):
    """Oscurece una franja con orillas suaves para que la letra se lea."""
    r = np.arange(H, dtype=np.float32); a = np.clip((r - y0 + 120) / 120, 0, 1) * np.clip((y1 + 200 - r) / 200, 0, 1); cv *= (1 - fuerza * a * a * (3 - 2 * a))[:, None, None]


def marca(cv, x, y, p, k=1., col=ROJO):
    """Marcador de mapa: cae, se clava y suelta una onda."""
    if p <= 0: return
    c = rebote(min(p * 1.4, 1), 1.6); al = (1 - sale(min(p * 2.2, 1), 3)) * 420 * k; r = 40 * k * c; cy = y - 74 * k * c - al; a = np.linspace(math.radians(152), math.radians(388), 34); pts = [(x + r * math.cos(v), cy + r * math.sin(v)) for v in a] + [(x, y - al)]
    if p > .42: q = tramo(p, .42, 1); w = np.linspace(0, 6.283, 40); pinta(cv, [(x + (24 + 74 * q) * k * math.cos(v), y + (10 + 32 * q) * k * math.sin(v)) for v in w], BLANCO, .9 * (1 - q), 5 * k)
    pinta(cv, [(px + 5, py + 7) for px, py in pts], (0, 0, 0), .42); pinta(cv, pts, col, 1); pinta(cv, pts, BLANCO, 1, max(4 * k, 3)); pinta(cv, [(x + 15 * k * c * math.cos(v), cy + 15 * k * c * math.sin(v)) for v in np.linspace(0, 6.283, 24)], BLANCO, 1)


def redonda(cv, x0, y0, x1, y1, r, col, op=1.):
    a = np.linspace(0, math.pi / 2, 9); p = [(cx + r * math.cos(v + g), cy + r * math.sin(v + g)) for cx, cy, g in ((x1 - r, y1 - r, 0), (x0 + r, y1 - r, math.pi / 2), (x0 + r, y0 + r, math.pi), (x1 - r, y0 + r, 1.5 * math.pi)) for v in a]; pinta(cv, p, col, op)


BUSCA = 'camioneta en Chihuahua'
@functools.lru_cache(None)
def tecla(n): return cv2.resize(_txt(BUSCA[:n]), None, fx=1, fy=1)
def _txt(s):
    f = E.letra(54, 600, 100); w = int(f.getlength(BUSCA)) + 20; im = E.Image.new('L', (w, 90), 0); E.ImageDraw.Draw(im).text((4, 8), s, font=f, fill=255); a = np.asarray(im).astype(np.float32) / 255; return np.dstack([a * c / 255 for c in (26, 22, 22)] + [a])
def buscador(cv, t, y):
    """Barra de búsqueda que se escribe sola y al final se oprime."""
    q = sale(tramo(t, -.12, .25)); s = tramo(t, 2.2, 2.5); op = (1 - s)
    if op <= 0: return
    y -= (1 - q) * 160 + s * 90; g = 1 - .03 * math.sin(math.pi * tramo(t, 1.85, 2.1)); x0, x1 = W / 2 - AN / 2 * g, W / 2 + AN / 2 * g; redonda(cv, x0 + 4, y + 10, x1 + 4, y + 142, 62, (0, 0, 0), .35 * op); redonda(cv, x0, y, x1, y + 132, 62, BLANCO, op)
    n = int(tramo(t, .3, 1.45) * len(BUSCA)); tx = tecla(n) if n else None
    if n: pega(cv, tx, x0 + 52, y + 26, op=op)
    if t < 1.75 and int(t * 4) % 2 == 0: cx = x0 + 58 + E.letra(54, 600, 100).getlength(BUSCA[:n]); caja(cv, cx, y + 34, cx + 5, y + 98, ROJO, op)
    r = 48 * (1 + .12 * math.sin(math.pi * tramo(t, 1.85, 2.1))); cx, cy = x1 - 66, y + 66; w = np.linspace(0, 6.283, 40); pinta(cv, [(cx + r * math.cos(v), cy + r * math.sin(v)) for v in w], ROJO, op); pinta(cv, [(cx - 5 + 16 * math.cos(v), cy - 5 + 16 * math.sin(v)) for v in w], BLANCO, op, 6); pinta(cv, [(cx + 8, cy + 8), (cx + 22, cy + 22)], BLANCO, op, 7, False)


def mira(cv, x, y, r, op, giro):
    """Retícula que busca desde el aire."""
    if op <= 0: return
    for j in range(4): a = np.linspace(giro + j * math.pi / 2 + .25, giro + (j + 1) * math.pi / 2 - .25, 16); p = [(x + r * math.cos(v), y + r * math.sin(v)) for v in a]; pinta(cv, p, (0, 0, 0), .35 * op, 11, False); pinta(cv, p, BLANCO, op, 6, False)
    for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)): pinta(cv, [(x + dx * r * .25, y + dy * r * .25), (x + dx * r * .55, y + dy * r * .55)], ROJO, op, 6, False)


@functools.lru_cache(1)
def orden(): return np.random.default_rng(7).random((8, 5))
def mosaico(cv, t):
    """El mapa carga por cuadros: cada uno pasa de manchón a nítido."""
    if t > .62: return
    b = cv2.resize(cv2.resize(cv, (15, 27), interpolation=cv2.INTER_AREA), (W, H), interpolation=cv2.INTER_NEAREST) * .85; o = orden()
    for f in range(8):
        for c in range(5):
            y0, y1, x0, x1 = f * 240, (f + 1) * 240, c * 216, (c + 1) * 216; q = tramo(t, .08 + .38 * o[f, c], .20 + .38 * o[f, c])
            if q < 1: cv[y0:y1, x0:x1] = cv[y0:y1, x0:x1] * q + b[y0:y1, x0:x1] * (1 - q); caja(cv, x0, y0, x1, y0 + 2, BLANCO, .12 * (1 - q)); caja(cv, x0, y0, x0 + 2, y1, BLANCO, .12 * (1 - q))


def apaga(cv, pols, f, T, fuerza):
    """Oscurece todo menos lo que se señala."""
    a = np.zeros((H, W), np.uint8)
    for p in pols: q = f(mueve(T, p)); cv2.fillPoly(a, [np.int32(np.round(q * 16))], 255, cv2.LINE_AA, 4)
    a = cv2.GaussianBlur(cv2.resize(a, (W // 4, H // 4), interpolation=cv2.INTER_AREA), (0, 0), 5); a = cv2.resize(a, (W, H)).astype(np.float32) / 255; cv *= (1 - fuerza * (1 - a))[..., None]


@functools.lru_cache(1)
def calle_txt(): t = rotulo('AV. PROGRESO NACIONAL', 150, BLANCO, 800, 100, 6); return cv2.copyMakeBorder(t, 30, 30, 30, 30, cv2.BORDER_CONSTANT)
def en_calle(cv, f, T, p, op):
    """Nombre de la avenida pintado sobre el pavimento, con la perspectiva de la toma."""
    if p <= 0 or op <= 0: return
    s = calle_txt(); h, w = s.shape[:2]; q = np.float32(f(mueve(T, AVENIDA))); A = cv2.getPerspectiveTransform(np.float32([(0, 0), (w, 0), (w, h), (0, h)]), q); m = s.copy(); m[:, int(w * p):] = 0; r = cv2.warpPerspective(m, A, (W, H), flags=cv2.INTER_AREA); cv *= 1 - r[..., 3:] * .92 * op; cv += r[..., :3] * 255 * .92 * op


# ---------------------------------------------------------------- escenas
def esc_busca(cv, t):
    z = 405 - 60 * math.sin(math.pi * tramo(t, 2.2, 4.8)); f, T = aerea(cv, t, (mezcla(0, -50, suave(tramo(t, 4, 5))), 0, z)); v = abs(vuelo(t + .03) - vuelo(t)) / .03
    mosaico(cv, t); o = 1 - tramo(t, 2.3, 2.6); sombra(cv, -300, 150, .45); sombra(cv, 0, 960, .66 * o); buscador(cv, t, 246)
    a, b = cabe('¿ANDAS BUSCANDO', AN, ancho=88), cabe('CAMIONETA?', AN, ancho=100); entra(cv, t, a, M, 452, .5, 'sube', 2.45); entra(cv, t, b, M, 452 + a.shape[0] + 26, 1.26, 'golpe', 2.5)
    y = mezcla(1240, 960, suave(tramo(t, 2.2, 3))); x = W / 2 + 90 * math.sin(t * 1.9) * (1 - tramo(t, 2, 2.6))
    if f is not None: k = suave(tramo(t, 4.2, 4.6)); x2, y2 = f(mueve(T, [(985, 400)]))[0]; x, y = mezcla(x, x2, k), mezcla(y, y2, k)
    mira(cv, x, y, mezcla(190, 150, tramo(t, 2.2, 4.4)), tramo(t, .5, .8) * (1 - tramo(t, 4.55, 4.9)), t * (.6 + 2 * tramo(t, 2.2, 3)))
    if 2.6 < t < 4.7: chapa(cv, 'ACERCANDO', W / 2, 1200, tramo(t, 2.6, 2.85) * (1 if t < 4.6 else 0), 38, ROJO, BLANCO, .5); caja(cv, W / 2 - 220, 1296, W / 2 + 220, 1304, BLANCO, .35); caja(cv, W / 2 - 220, 1296, W / 2 - 220 + 440 * suave(tramo(t, 2.6, 4.6)), 1304, ROJO)


def esc_lote(cv, t):
    p = suave(tramo(t, 7.4, 9.4)); f, T = aerea(cv, t, (mezcla(mezcla(-50, -84, suave(tramo(t, 5.2, 6.4))), 62, p), 0, mezcla(405, 396, p))); d = sale(tramo(t, 5.1, 5.6)); apaga(cv, [FILA], f, T, .52 * d); q = f(mueve(T, FILA)); en_calle(cv, f, T, suave(tramo(t, 5.9, 6.9)), 1 - tramo(t, 7.4, 7.7))
    c = np.vstack([q, q[:1]]); e = suave(tramo(t, 5.2, 6.2)); pinta(cv, recorre(c, max(e, .002)), ROJO, 1 if e > 0 else 0, 9, False, .5); x, y = f(mueve(T, [(985, 400)]))[0]
    sombra(cv, -300, 150, .45); sombra(cv, 0, 470, .45 * d); a = cabe('AQUÍ ESTÁ.', AN, ancho=110); entra(cv, t, a, M, 250, 5.0, 'golpe', 5.98)
    marca(cv, x, y, tramo(t, 4.98, 5.62), 1.7)
    n1, n2 = cabe('AV. PROGRESO NACIONAL', AN, ancho=84), rotulo('2101', 236, BLANCO, 900, 100); g = sale(tramo(t, 5.98, 6.25)); entra(cv, t, n1, M, 250, 6.0, 'sube')
    if t > 7.72: k = sale(tramo(t, 7.72, 7.95)); y2 = 250 + n1.shape[0] + 34; caja(cv, M, y2, M + (n2.shape[1] + 80) * k, y2 + n2.shape[0] + 64, ROJO); entra(cv, t, n2, M + 40, y2 + 32, 7.78, 'golpe')


GRUPOS = (('pickups', 'PICKUPS', None, 9.5, 44.6), ('vans', 'VANS', 'DE CARGA', 11.5, 45.6), ('cajas', 'CAMIONES', 'DE CAJA SECA', 13.5, 46.5))
FOTOS = {'pickups': (0, 0, 416, 392), 'vans': (-46, 40, 352, 330), 'cajas': (2, 84, 436, 402)}
def esc_grupos(cv, t):
    """Arriba el mapa con el grupo señalado; abajo la foto de cerca."""
    k, a, b, t0, s0 = next(g for g in reversed(GRUPOS) if t >= g[3]); j = [g[0] for g in GRUPOS].index(k); u = t - t0; U = np.array(UNIDADES[k], float); x0, y0, x1, y1 = *U[:, :2].min(0), *U[:, 2:].max(0); cx, cy = (x0 + x1) / 2, (y0 + y1) / 2; cv[:] = NEGRO
    e = plan('lote'); i = int(round((s0 + u) * FPS)); c = e['centro'][str(i)]; T = np.array(e['T'][str(i)]).reshape(3, 3); m = mueve(T, [(cx, cy)])[0]; z = mezcla(480, 400 if k == 'cajas' else 340, sale(tramo(u, 0, .55), 3)) - 6 * u
    im, f, T = foto('lote', s0 + u - 38.0, (m[0] - c[0], m[1] - c[1] - 24, z), W, 840, sat=SAT); cv[:840] = im; caras = [[(q[0], q[1]), (q[2], q[1]), (q[2], q[3]), (q[0], q[3])] for q in U]; apaga(cv, caras, f, T, .5 * sale(tramo(u, .1, .4))); sombra(cv, -300, 150, .5)
    q = np.vstack([f(mueve(T, r)) for r in caras]); p0, p1 = q.min(0) - 14, q.max(0) + 14; marco(cv, *p0, *p1, tramo(u, .12, .42), 9); [marca(cv, *f(mueve(T, [((r[0] + r[2]) / 2, (r[1] + r[3]) / 2)]))[0], tramo(u, .25 + .10 * n, .75 + .10 * n), .95) for n, r in enumerate(U)]
    w = tramo(u, -.08, .24); en = (1 - sale(w)) * W * (-1) ** j; dx, dy, z0, z1 = FOTOS[k]; o = {'pickups': .1, 'vans': .2, 'cajas': .1}[k]
    if w > 0: panel(cv, [(0, 820), (W, 740), (W, H + 4), (0, H + 4)], k, o + u, (dx + 6 * u, dy, mezcla(z0, z1, suave(u / 2))), filo=(0,), dx=en, v=((1 - w) ** 3 * 420, 0), sat=SAT); degrada(cv, 1190, 1560, .94 * w)
    y = 1320; n = E.voz_a(t0); A = cabe(a, AN, ancho=104, tope=230 if not b else 176); entra(cv, t, A, M, y, n, 'golpe'); y += A.shape[0] + 24
    if b: B = cabe(b, AN, ancho=100, tope=132); entra(cv, t, B, M, y, n + .28, 'sube'); y += B.shape[0] + 30
    x = M
    for h, m_ in enumerate(MODELOS.get(k, [])[:4]):                          # modelos del documento, en etiquetas
        an = rotulo(m_.upper(), 34, (16, 14, 14), 800, 92, 1).shape[1] + 32
        if x + an > W - M: x = M; y += 74
        chapa(cv, m_.upper(), x, y, tramo(u, .7 + .1 * h, .95 + .1 * h), 34); x += an + 14


def esc_pasale(cv, t):
    """Recorrido por toda la fila: un marcador por unidad en venta."""
    u = t - 15.5; cv[:] = NEGRO; p = suave(tramo(u, .1, 2.35)); y0 = 772; r = panel(cv, [(0, y0 + 60), (W, y0), (W, H + 4), (0, H + 4)], 'fila', .25 + u, (mezcla(-318, 205, p), 0, 640 - 14 * u), filo=(0,), sat=SAT, dy=(1 - sale(tramo(u, 0, .3))) * 700, v=(0, 200 * (1 - tramo(u, 0, .3)) ** 3))
    if r and u > .3:
        f, T = r; q = f(mueve(T, TECHOS))
        for n in np.argsort([a[1] for a in TECHOS]): x, y = q[n]; s = .30 + .165 * list(np.argsort([a[0] for a in TECHOS])).index(n); -80 < x < W + 80 and marca(cv, x, y, tramo(u, s, s + .42), 1.05)
    degrada(cv, 1560, 1960, .8); a, b, c = cabe('PÁSALE A VER', AN, ancho=100), cabe('LOS MODELOS', AN, ancho=104), cabe('DISPONIBLES', AN, ROJO, ancho=104); y = 240
    for sp, s, m in ((a, 15.62, 'golpe'), (b, 16.14, 'sube'), (c, 16.60, 'golpe')): entra(cv, t, sp, M, y, s, m); y += sp.shape[0] + 26
    chapa(cv, 'AV. PROGRESO NACIONAL 2101', M, 656, tramo(u, 1.35, 1.65), 50, ROJO, BLANCO)


def esc_firma(cv, t):
    u = t - 18; im, _, _ = foto('lote', 44.4 - 38 + u, (-30, 0, 400), W, H, sat=.35); im = cv2.resize(cv2.GaussianBlur(cv2.resize(im, (270, 480), interpolation=cv2.INTER_AREA), (0, 0), 2.2), (W, H)); cv[:] = np.float32(NEGRO) * .8 + im * .15; cv += E.halo() * .8 * sale(tramo(u, .05, .6))
    e = E.escudo(400); h, w = e.shape[:2]; x, y = (W - w) / 2, 330; pega(cv, e, x, y, 1 + .5 * (1 - sale(tramo(u, .04, .32))), tramo(u, .04, .12)); a = cabe('RP AUTOS Y CAMIONES', AN, ancho=84); y1 = y + h + 62; entra(cv, t, a, M, y1, 18.2, 'sube')
    b = rotulo('VEN A CONOCERLAS EN PERSONA', 44, BLANCO, 700, 96, 2); y2 = y1 + a.shape[0] + 66; entra(cv, t, b, (W - b.shape[1]) / 2, y2, 18.9, 'sube'); d = cabe('AV. PROGRESO NACIONAL 2101', AN - 80, NEGRO, ancho=88); y3 = y2 + b.shape[0] + 28; p = tramo(t, 19.0, 19.25)
    if p > 0: g = sale(p); caja(cv, W / 2 - AN / 2 * g, y3, W / 2 + AN / 2 * g, y3 + d.shape[0] + 72, BLANCO); entra(cv, t, d, (W - d.shape[1]) / 2, y3 + 36, 19.1, 'sube')
    c = rotulo('MÁNDANOS WHATSAPP', 44, BLANCO, 700, 96, 2); y4 = y3 + d.shape[0] + 72 + 56; entra(cv, t, c, (W - c.shape[1]) / 2, y4, 20.3, 'sube'); n = cabe('614-483-7217', AN - 90, ancho=92); y5 = y4 + c.shape[0] + 28; al = n.shape[0] + 84; p = tramo(t, 20.4, 20.65)
    if p > 0: g = sale(p); caja(cv, W / 2 - AN / 2 * g, y5, W / 2 + AN / 2 * g, y5 + al, ROJO); entra(cv, t, n, (W - n.shape[1]) / 2, y5 + 42, 20.5, 'golpe')


def _voz_a(t0): return next(en for _, _, en in VOZ if en >= t0)
E.voz_a = _voz_a
ESC = ((0, esc_busca), (5, esc_lote), (9.5, esc_grupos), (15.5, esc_pasale), (18, esc_firma)); LATIGO = [(9.5, 1), (11.5, -1), (13.5, 1)]
def escena(t): cv = np.zeros((H, W, 3), np.float32); next(f for a, f in reversed(ESC) if t >= a)(cv, t); return cv


def cuadro(i):
    t = i / FPS + 1e-4; z = next(((c, s) for c, s in LATIGO if abs(t - c) < .1), None)
    if z: c, s = z; p = (t - c + .1) / .2; q = suave(p); v = 6 * p * (1 - p) * W * .14; A, B = escena(min(t, c - .002)), escena(max(t, c + .002)); d = int(round(q * W)); cv = np.hstack([A, B])[:, d:d + W] if s > 0 else np.hstack([B, A])[:, W - d:2 * W - d]; cv = cv2.blur(np.ascontiguousarray(cv), (max(int(v) | 1, 1), 1))
    else: cv = escena(t)
    for c, g in ((5.0, .30), (15.5, .30), (18.0, .45)):
        if c <= t < c + .1: cv += (255 - cv) * g * (1 - (t - c) / .1)
    cv *= E.vineta()
    if t < 17.98: cabeza(cv, t)
    a, b = np.random.default_rng(i).integers(0, 64, 2); cv += E.grano()[a:a + H, b:b + W]; return np.clip(cv, 0, 255).round().astype(np.uint8)


# ---------------------------------------------------------------- salida
def _tramo(a):
    i0, i1, sal = a; p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-vf', 'scale=out_color_matrix=bt709:out_range=tv,format=yuv420p', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '13', *BT, str(sal)], stdin=subprocess.PIPE)
    for i in range(i0, i1): p.stdin.write(cuadro(i).tobytes())
    p.stdin.close()
    if p.wait(): raise SystemExit(f'ffmpeg falló en el tramo {i0}-{i1}')
def _mini(t): return cv2.resize(cuadro(int(round(t * FPS))), (432, 768), interpolation=cv2.INTER_AREA)


def main():
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); a.add_argument('--revisar'); a.add_argument('--tiempos', nargs='*', type=float); a.add_argument('--salida'); a.add_argument('--partes', nargs='*', type=int, help='rehace solo estos tramos de 2 s (0 a 10)'); o = a.parse_args()
    if o.revisar:
        ts = o.tiempos or list(np.arange(.3, DUR, .9))
        with ProcessPoolExecutor(4) as ex: ims = list(ex.map(_mini, ts))
        for im, t in zip(ims, ts): cv2.putText(im, f'{t:.2f}', (8, 762), 0, .6, (0, 0, 0), 4); cv2.putText(im, f'{t:.2f}', (8, 762), 0, .6, (255, 255, 255), 1)
        c = 6; ims += [np.zeros_like(ims[0])] * (-len(ims) % c); cv2.imwrite(o.revisar, np.vstack([np.hstack(ims[i:i + c]) for i in range(0, len(ims), c)]), [1, 88])
    if o.salida:
        import pista_sat
        N, k = int(DUR * FPS), 11; c = np.linspace(0, N, k + 1).astype(int); partes = [(c[i], c[i + 1], TRAB / f'p{i:02d}.mp4') for i in range(k)]
        with ProcessPoolExecutor(4) as ex: pz = ex.submit(pista_sat.pista, TRAB / 'audio.wav'); list(ex.map(_tramo, [p for i, p in enumerate(partes) if o.partes is None or i in o.partes])); pz.result()
        (TRAB / 'lista.txt').write_text(''.join(f"file '{p[2]}'\n" for p in partes)); Path(o.salida).parent.mkdir(parents=True, exist_ok=True)
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', str(TRAB / 'lista.txt'), '-i', str(TRAB / 'audio.wav'), '-c:v', 'libx264', '-preset', 'medium', '-crf', '19', '-maxrate', '14M', '-bufsize', '28M', '-profile:v', 'high', '-g', '60', *BT, '-c:a', 'aac', '-b:a', '256k', '-ar', '48000', '-t', str(DUR), '-movflags', '+faststart', o.salida], check=True); print(o.salida)


if __name__ == '__main__': main()
