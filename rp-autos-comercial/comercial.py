#!/usr/bin/env python3
"""RP Autos & Camiones: "Tu negocio empieza aquí". Comercial vertical de 30 s con tomas reales del lote.

  python3 comercial.py --revisar hoja.jpg [--tiempos 0 1.2 2.4]   cuadros sueltos, en segundos
  python3 comercial.py --salida listos/RP.mp4                     video completo con sonido

Pide tomas/avenida.mp4, tomas/frente.mp4, tomas/lona.mp4, tomas/voz.mp3 y marca/escudo.png (ver LEEME.md).
Los textos, los cortes y las tomas están en las tablas de abajo: cambia ahí, no en las funciones."""
import argparse, functools, json, math, subprocess, sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy.interpolate import PchipInterpolator
from scipy.signal import savgol_filter

AQUI = Path(__file__).resolve().parent
TRAB = AQUI / 'trabajo'
W, H, FPS, DUR = 1080, 1920, 30, 30.0
M = 64                                                                     # margen
NEGRO, GRAFITO, AMARILLO, BLANCO, GRIS = (12, 11, 10), (36, 32, 29), (5, 200, 255), (255, 255, 255), (178, 172, 168)   # BGR
cv2.setNumThreads(1)

# ---------------------------------------------------------------- tablas
# tramo de cada vuelo que se usa (segundos del video original)
TRAMOS = {'avenida': (13.0, 67.0), 'frente': (53.0, 73.0), 'lona': (55.0, 86.0)}
# voz: (desde, hasta) dentro de voz.mp3 y segundo del comercial en que entra
VOZ = [(0.00, 3.28, 0.50), (3.42, 7.18, 4.42), (7.14, 12.10, 16.30), (12.14, 15.80, 22.30), (15.86, 18.24, 27.28)]
# subtítulos: palabra, inicio y fin dentro de voz.mp3; "|" corta la línea
SUBS = """Todo .08 .24 negocio .36 .64 que .72 .80 crece .88 1.28 | necesita 1.36 2.0 cómo 2.08 2.4 moverse. 2.44 3.2 |
Descubre 3.55 3.84 vehículos 3.92 4.32 | de 4.36 4.40 trabajo 4.48 4.96 en 5.04 5.2 | RP 5.28 5.76 Autos 5.84 6.16 y 6.187 6.213 Camiones. 6.24 7.21 |
Vayas 7.28 7.52 empezando 7.6 8.16 | o 8.2 8.24 creciendo, 8.32 9.08 | tu 9.12 9.2 siguiente 9.28 9.68 paso 9.72 10.0 | arranca 10.16 10.56 con 10.64 10.72 | el 10.76 10.8 vehículo 10.88 11.28 correcto. 11.36 12.04 |
Ven 12.35 12.4 a 12.48 12.53 conocer 12.587 12.8 | el 12.88 12.92 inventario, 12.96 13.64 | y 13.68 13.72 encuentra 13.76 14.16 | el 14.2 14.24 vehículo 14.32 14.72 | para 14.8 14.88 tu 14.96 15.0 negocio. 15.04 15.8 |"""
LEMA = [('Movemos', 16.133, 16.4), ('tus', 16.453, 16.56), ('proyectos', 16.64, 17.12), ('hacia', 17.2, 17.44), ('adelante.', 17.52, 18.24)]
# vehículos del producto: vuelo, segundo de referencia, contorno (x, y del cuadro original) y rótulos (solo lo que se ve en la toma)
VEH = {
    'v1': dict(toma='lona', ref=78.4, nombre='VAN DE CARGA', dato='FORD', aire=2.0, nota='RACK EN EL TECHO', punto=(402, 187), lado=1,
               pts=[(337, 206), (386, 185), (457, 184), (475, 214), (488, 236), (501, 260), (511, 294), (519, 320), (525, 350), (528, 378), (524, 400), (509, 418), (468, 433), (412, 437), (380, 430), (367, 398), (356, 357), (344, 309), (337, 257)]),
    'v2': dict(toma='frente', ref=70.4, nombre='CAMIONETA PANEL', dato='CHEVROLET', aire=1.8, nota='COSTADO CERRADO', punto=(662, 200), lado=1,
               pts=[(445, 313), (452, 281), (480, 253), (512, 209), (540, 190), (577, 175), (622, 167), (683, 172), (681, 231), (676, 277), (652, 305), (618, 329), (609, 363), (588, 379), (562, 382), (521, 372), (473, 354), (448, 339)]),
    'v3': dict(toma='frente', ref=67.2, nombre='CAMIÓN CAJA SECA', dato='FORD', aire=2.16, nota='CAJA SOBRE CABINA', punto=(1085, 222), lado=-1,
               pts=[(996, 146), (1068, 152), (1139, 159), (1172, 180), (1200, 199), (1196, 240), (1188, 279), (1176, 329), (1170, 384), (1163, 437), (1133, 464), (1048, 457), (1003, 446), (979, 441), (969, 424), (978, 392), (985, 353), (967, 334), (974, 289), (985, 239), (993, 178)]),
}
# alfileres de la conversión: techos de las cinco unidades de carga, en avenida.mp4 al segundo 64
# camión blanco de caja seca que circula por la avenida: segundo, centro x, centro y, ancho, alto
CAMION = [(14.6, 573, 147, 16, 36), (15.4, 573, 165, 18, 42), (16.2, 573, 219, 21, 52), (17.0, 576, 277, 25, 64), (17.8, 568, 347, 27, 74), (18.6, 557, 435, 31, 86), (19.4, 547, 565, 34, 100)]
PINES = [(501, 200), (623, 212), (764, 232), (923, 215), (1107, 240)]


# ---------------------------------------------------------------- utilidades
def lim(x, a=0., b=1.): return max(a, min(b, x))
def tramo(t, a, b): return lim((t - a) / (b - a))
def sale(p): return 1 - (1 - p) ** 4                                        # frena al final
def suave(p): return p * p * (3 - 2 * p)
def rebote(p, s=1.4): p -= 1; return 1 + (s + 1) * p ** 3 + s * p ** 2


def curva(claves):
    x, *ys = zip(*claves); fs = [PchipInterpolator(x, y) for y in ys]
    return lambda t: [float(f(lim(t, x[0], x[-1]))) for f in fs]


@functools.lru_cache(None)
def letra(n, tam): return ImageFont.truetype(str(AQUI / 'fuentes' / n), int(tam))


ANTON, BARLOW, BARLOWI = 'Anton-Regular.ttf', 'BarlowCondensed-Bold.ttf', 'BarlowCondensed-ExtraBoldItalic.ttf'
INCLINA = .12                                                              # misma inclinación que la lona del lote


@functools.lru_cache(None)
def rotulo(txt, tam, col=BLANCO, fuente=ANTON, inclina=INCLINA, sep=0, hueco=0):
    """Texto recortado a su tinta, con color premultiplicado (float32 0-1, BGRA)."""
    f = letra(fuente, tam * 2); an = sum(f.getlength(c) for c in txt) + sep * 2 * len(txt) if sep else f.getlength(txt)
    im = Image.new('L', (int(an) + tam * 2, int(tam * 4)), 0); d = ImageDraw.Draw(im); x = tam
    kw = dict(fill=255) if not hueco else dict(fill=0, stroke_width=hueco * 2, stroke_fill=255)
    if sep:
        for c in txt: d.text((x, tam * .8), c, font=f, **kw); x += f.getlength(c) + sep * 2
    else: d.text((x, tam * .8), txt, font=f, **kw)
    a = np.asarray(im)
    if hueco: b = Image.new('L', im.size, 0); ImageDraw.Draw(b).text((tam, tam * .8), txt, font=f, fill=255); a = np.where(np.asarray(b) > 128, 0, a)
    if inclina:
        h = a.shape[0]; a = cv2.warpAffine(a, np.float32([[1, -inclina, inclina * h], [0, 1, 0]]), (a.shape[1] + int(inclina * h), h), flags=cv2.INTER_CUBIC)
    a = cv2.resize(a, None, fx=.5, fy=.5, interpolation=cv2.INTER_AREA); ys, xs = np.where(a > 6)
    a = a[ys.min():ys.max() + 1, xs.min():xs.max() + 1].astype(np.float32) / 255
    a = cv2.copyMakeBorder(a, 2, 2, 2, 2, cv2.BORDER_CONSTANT)
    return np.dstack([a * c / 255 for c in col] + [a])


@functools.lru_cache(None)
def a_lo_ancho(txt, ancho, col=BLANCO, tope=420, **k):
    t = 200; s = rotulo(txt, t, col, **k); t = min(int(t * ancho / s.shape[1]), tope); return rotulo(txt, t, col, **k)


def pinta(cv, sp, x, y, k=1., op=1., corte=None, borron=(0, 0), n=7, giro=0.):
    """Pega sp con su esquina superior izquierda en x, y (escala desde el centro). corte = (x0, y0, x1, y1)."""
    if op <= .003 or k <= .01: return
    h, w = sp.shape[:2]; c, s = k * math.cos(giro), k * math.sin(giro); cx, cy = x + w / 2, y + h / 2
    r = (abs(c) * w + abs(s) * h) / 2 + abs(borron[0]) + 2, (abs(c) * h + abs(s) * w) / 2 + abs(borron[1]) + 2
    x0, y0, x1, y1 = (max(int(cx - r[0]), 0), max(int(cy - r[1]), 0), min(int(cx + r[0]) + 1, W), min(int(cy + r[1]) + 1, H))
    if corte: x0, y0, x1, y1 = max(x0, int(corte[0])), max(y0, int(corte[1])), min(x1, int(corte[2])), min(y1, int(corte[3]))
    if x1 <= x0 or y1 <= y0: return
    pasos = np.linspace(-.5, .5, n) if abs(borron[0]) + abs(borron[1]) > 1.5 else [0.]; acum = 0
    for q in pasos:
        A = np.float32([[c, -s, cx + q * borron[0] - x0 - c * w / 2 + s * h / 2], [s, c, cy + q * borron[1] - y0 - s * w / 2 - c * h / 2]])
        acum = acum + cv2.warpAffine(sp, A, (x1 - x0, y1 - y0), flags=cv2.INTER_AREA if k < .6 else cv2.INTER_LINEAR)
    acum = acum * (op / len(pasos)); z = cv[y0:y1, x0:x1]; z *= 1 - acum[..., 3:]; z += acum[..., :3] * 255


def caja(cv, x0, y0, x1, y1, col, op=1.):
    x0, y0, x1, y1 = [int(round(v)) for v in (max(x0, 0), max(y0, 0), min(x1, W), min(y1, H))]
    if x1 > x0 and y1 > y0: cv[y0:y1, x0:x1] = cv[y0:y1, x0:x1] * (1 - op) + np.float32(col) * op


def sesgada(cv, x0, y0, x1, y1, col, op=1., sesgo=INCLINA):
    """Placa con los lados inclinados como la letra."""
    d = (y1 - y0) * sesgo; a = np.zeros((int(y1 - y0) + 3, int(x1 - x0 + d) + 5), np.uint8)
    p = np.array([[d + 1, 1], [x1 - x0 + d + 1, 1], [x1 - x0 + 1, y1 - y0 + 1], [1, y1 - y0 + 1]]) * 16
    cv2.fillPoly(a, [np.int32(p)], 255, cv2.LINE_AA, 4); a = a.astype(np.float32) / 255
    pinta(cv, np.dstack([a * c / 255 for c in col] + [a]), x0 - d / 2, y0, op=op)


def linea(cv, pts, col, g, p=1., op=1.):
    """Traza p (0-1) del recorrido pts, con orilla oscura fina para que se lea sobre blanco."""
    pts = np.asarray(pts, np.float64); d = np.r_[0, np.cumsum(np.hypot(*np.diff(pts, axis=0).T))]; L = d[-1] * p
    if L < 2 or op <= 0: return
    n = np.searchsorted(d, L); q = np.vstack([pts[:n], [np.interp(L, d, pts[:, 0]), np.interp(L, d, pts[:, 1])]])
    x0, y0 = np.maximum(q.min(0) - g * 3, 0).astype(int); x1, y1 = np.minimum(q.max(0) + g * 3 + 1, (W, H)).astype(int)
    if x1 <= x0 or y1 <= y0: return
    for col_, g_, o_ in (((0, 0, 0), g + 5, .38), (col, g, 1.)):
        a = np.zeros((y1 - y0, x1 - x0), np.uint8); cv2.polylines(a, [np.int32((q - (x0, y0)) * 16)], False, 255, int(round(g_)), cv2.LINE_AA, 4)
        a = a[..., None].astype(np.float32) / 255 * o_ * op; z = cv[y0:y1, x0:x1]; z *= 1 - a; z += a * np.float32(col_)


def redonda(pts, n=2, r=.14):
    p = np.asarray(pts, float)
    for _ in range(n): q = np.roll(p, -1, 0); p = np.stack([(1 - r) * p + r * q, r * p + (1 - r) * q], 1).reshape(-1, 2)
    return np.vstack([p, p[:1]])


# ---------------------------------------------------------------- tomas
def prepara():
    """Saca los cuadros que se usan y sigue los vehículos. Se hace una vez."""
    def saca(k):
        d = TRAB / k
        if len(list(d.glob('*.jpg'))) > 100: return
        d.mkdir(parents=True, exist_ok=True); a, b = TRAMOS[k]
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', str(a), '-t', str(b - a), '-i', str(AQUI / 'tomas' / f'{k}.mp4'), '-q:v', '2', '-start_number', '0', str(d / '%05d.jpg')], check=True)
    from concurrent.futures import ThreadPoolExecutor
    with ThreadPoolExecutor(3) as ex: list(ex.map(saca, TRAMOS))
    if not (TRAB / 'pistas.json').exists(): (TRAB / 'pistas.json').write_text(json.dumps(pistas()))


@functools.lru_cache(40)
def lee(k, i):
    n = int((TRAMOS[k][1] - TRAMOS[k][0]) * FPS) - 2; return cv2.imread(str(TRAB / k / f'{int(lim(i, 0, n)):05d}.jpg'))
def indice(k, s): return int(round((s - TRAMOS[k][0]) * FPS))
def gris(k, i): return cv2.cvtColor(lee(k, i), cv2.COLOR_BGR2GRAY)


LK = dict(winSize=(25, 25), maxLevel=4, criteria=(3, 40, .01))
def sigue(k, ref, a, b, poli):
    """Afín de la referencia a cada cuadro entre a y b, siguiendo puntos dentro del contorno."""
    def puntos(g, pol): m = np.zeros_like(g); cv2.fillPoly(m, [np.int32(pol)], 255); return cv2.goodFeaturesToTrack(g, 160, .01, 5, mask=m)
    g0 = gris(k, ref); p0 = puntos(g0, poli); sal = {ref: np.eye(2, 3)}; pol0 = np.asarray(poli, float)
    for paso in (1, -1):
        g, p, q, i, base = g0, p0.copy(), p0.copy(), ref, np.eye(3)
        while (i < b if paso > 0 else i > a):
            if len(p) < 28:                                                # quedan pocos puntos: se buscan nuevos aquí y se encadena
                base = np.vstack([sal[i], [0, 0, 1]]); n = puntos(g, mueve(sal[i], pol0)); p, q = (n, n.copy()) if n is not None else (p, q)
            i += paso; h = gris(k, i); sal[i] = sal[i - paso]
            if len(p) < 5: g = h; continue
            n, ok, _ = cv2.calcOpticalFlowPyrLK(g, h, p, None, **LK); v, ok2, _ = cv2.calcOpticalFlowPyrLK(h, g, n, None, **LK)
            bien = (ok & ok2).ravel().astype(bool) & (np.abs(v - p).max((1, 2)) < .8); p, q, g = n[bien], q[bien], h
            A, d = cv2.estimateAffine2D(q, p, ransacReprojThreshold=2.) if len(p) > 6 else (None, None)
            if A is not None: sal[i] = (np.vstack([A, [0, 0, 1]]) @ base)[:2]; p, q = p[d.ravel() > 0], q[d.ravel() > 0]
    ks = sorted(sal); T = np.array([sal[i] for i in ks]).reshape(len(ks), 6); v = min(11, (len(ks) - 1) // 2 * 2 + 1)
    T = savgol_filter(T, v, 2, axis=0); return {str(i): t.tolist() for i, t in zip(ks, T)}


def pistas():
    r = {}
    for n, v in VEH.items(): i = indice(v['toma'], v['ref']); r[n] = sigue(v['toma'], i, i - 60, i + 75, v['pts'])
    i = indice('avenida', 64.0)
    for j, (x, y) in enumerate(PINES): r[f'p{j}'] = sigue('avenida', i, i - 150, i + 30, [(x - 38, y - 12), (x + 38, y - 12), (x + 38, y + 62), (x - 38, y + 62)])
    # camión en la avenida: posiciones leídas a ojo cada .8 s y afinadas con la mancha blanca; el piso se sigue aparte para dibujar su ruta
    ini, fin = indice('avenida', 14.8), indice('avenida', 19.45); c = curva(CAMION); pos = {}
    for i in range(ini, fin + 1):
        x, y, w, h = c(TRAMOS['avenida'][0] + i / FPS); a, b = int(w * 1.0), int(h * .85); X, Y = int(x), int(y); z = lee('avenida', i)[max(Y - b, 0):Y + b, X - a:X + a].astype(np.float32)
        claro = (z.min(2) > np.percentile(z.min(2), 55) + 38).astype(np.uint8); n, _, st, ce = cv2.connectedComponentsWithStats(cv2.morphologyEx(claro, cv2.MORPH_CLOSE, np.ones((5, 5), np.uint8)))
        if n > 1: k = 1 + int(np.argmax(st[1:, 4])); x0, y0, sw, sh, ar = st[k]; ok = ar > .3 * w * h; x, y, w, h = (X - a + x0 + sw / 2, max(Y - b, 0) + y0 + sh / 2, .5 * w + .5 * sw, .5 * h + .5 * sh) if ok else (x, y, w, h)
        pos[i] = [x, y, w, h]
    ks = sorted(pos); Q = savgol_filter(np.array([pos[i] for i in ks]), 31, 2, axis=0); r['camion'] = {str(i): q.tolist() for i, q in zip(ks, Q)}
    piso, g = {ini: np.eye(3)}, gris('avenida', ini)
    for i in range(ini, fin): h = gris('avenida', i + 1); f = cv2.goodFeaturesToTrack(g, 400, .01, 14); n2, ok, _ = cv2.calcOpticalFlowPyrLK(g, h, f, None, **LK); b = ok.ravel() > 0; piso[i + 1] = cv2.findHomography(f[b], n2[b], cv2.RANSAC, 1.5)[0] @ piso[i]; g = h
    r['piso'] = {str(i): x.ravel().tolist() for i, x in piso.items()}
    return r


@functools.lru_cache(1)
def P(): return json.loads((TRAB / 'pistas.json').read_text())
def afin(n, i):
    d = P()[n]; ks = [int(k) for k in d]; return np.float64(d[str(int(lim(i, min(ks), max(ks))))]).reshape(2, 3)
def mueve(A, pts): return np.asarray(pts, float) @ A[:, :2].T + A[:, 2]


CURVA = np.interp(np.arange(256), [0, 28, 96, 168, 226, 255], [0, 14, 84, 176, 236, 255]).astype(np.uint8)
def color(im):
    """Contraste de cine sin cambiar el color de las unidades: negros más profundos y un poco menos de saturación."""
    im = cv2.LUT(im, CURVA).astype(np.float32); y = im @ np.float32([.114, .587, .299]); return im * .90 + y[..., None] * .10


def toma(cv, k, s, vel, cam, caja_, blur=0, vert=False, luz=1.):
    """Pinta la toma k en el segundo s dentro de caja_ (x0, y0, x1, y1). cam = centro x, centro y, ancho en px del original. Devuelve la función original → lienzo."""
    x0, y0, x1, y1 = [int(round(v)) for v in caja_]; w, h = x1 - x0, y1 - y0; cx, cy, an = cam; an = min(an, 1280, 720 * w / max(h, 1)); al = an * h / w
    if w < 2 or h < 2: return None
    cx, cy = lim(cx, an / 2, 1280 - an / 2), lim(cy, al / 2, 720 - al / 2); z = w / an; i = (s - TRAMOS[k][0]) * FPS
    n = int(lim(round(vel * .6), 1, 6)); im = lee(k, round(i)) if n == 1 else np.mean([lee(k, round(i + d)) for d in np.linspace(-vel * .28, vel * .28, n)], 0, dtype=np.float32).round().astype(np.uint8)
    A = np.float32([[z, 0, w / 2 - z * cx], [0, z, h / 2 - z * cy]]); r = cv2.warpAffine(im, A, (w, h), flags=cv2.INTER_LANCZOS4 if z > 1 else cv2.INTER_AREA, borderMode=cv2.BORDER_REPLICATE)
    if z > 1.2 and blur < 3: b = cv2.GaussianBlur(r, (0, 0), z * .72); r = cv2.addWeighted(r, 1.55, b, -.55, 0)
    if blur >= 3: r = cv2.blur(r, (1, int(blur)) if vert else (int(blur), 1))
    cv[y0:y1, x0:x1] = color(r) * luz
    return lambda p: np.asarray(p, float) * z + (x0 + w / 2 - z * cx, y0 + h / 2 - z * cy)


# ---------------------------------------------------------------- piezas fijas
@functools.lru_cache(1)
def fondo():
    y = np.linspace(0, 1, H, dtype=np.float32)[:, None, None]; f = np.float32(NEGRO) * (1 - y) + np.float32(GRAFITO) * y; f = np.repeat(f, W, 1)
    xx, yy = np.meshgrid(np.arange(W), np.arange(H)); f += (((xx + yy * INCLINA * 2) % 54) < 1.5)[..., None] * 5.; return f.astype(np.float32)
@functools.lru_cache(1)
def grano(): return np.random.default_rng(3).normal(0, 2.6, (H + 64, W + 64, 1)).astype(np.float32)
@functools.lru_cache(4)
def escudo(alto):
    e = cv2.imread(str(AQUI / 'marca' / 'escudo.png'), -1); a = e[..., 3]; ys, xs = np.where(a > 8); e = e[ys.min():ys.max() + 1, xs.min():xs.max() + 1].astype(np.float32) / 255
    e[..., :3] *= e[..., 3:]; return cv2.resize(e, (int(e.shape[1] * alto / e.shape[0]), alto), interpolation=cv2.INTER_AREA)
@functools.lru_cache(4)
def sombra(y0, y1, op):
    a = np.zeros((H, 1, 1), np.float32); a[:y0] = op; a[y0:y1, 0, 0] = op * suave_v(np.linspace(1, 0, y1 - y0)); return a
def suave_v(p): return p * p * (3 - 2 * p)


def cabeza(cv, t):
    e = escudo(92); p = sale(tramo(t, 0, .3)); pinta(cv, e, M, 128, op=p); x = M + e.shape[1] + 20
    a = rotulo('RP AUTOS & CAMIONES', 38, BLANCO, BARLOWI, 0, 1); pinta(cv, a, x, 144, op=p); pinta(cv, rotulo('CHIHUAHUA', 30, AMARILLO, BARLOWI, 0, 4), x, 184, op=p)


def cubo():
    filas, act = [], []
    for w in SUBS.split('|'):
        x = w.split()
        if x: filas.append([(x[i], float(x[i + 1]), float(x[i + 2])) for i in range(0, len(x), 3)])
    r = []
    for f in filas:
        a, b, en = next(v for v in VOZ if v[0] - .1 <= f[0][1] < v[1]); r.append([(w, i - a + en, j - a + en) for w, i, j in f])
    for i, f in enumerate(r): act.append((f[0][1] - .05, min(f[-1][2] + .28, r[i + 1][0][1] - .05 if i + 1 < len(r) else 99), f))
    return act
CUBO = cubo()


def subtitulo(cv, t, y):
    """Placa negra sobre la costura entre el titular y la toma: siempre se lee en el mismo lugar."""
    for a, b, f in CUBO:
        if a <= t < b:
            tam, esp = 66, 17; ws = [rotulo(w, tam, AMARILLO if i - .03 <= t < (f[k + 1][1] - .03 if k + 1 < len(f) else 99) else BLANCO, BARLOW, 0) for k, (w, i, j) in enumerate(f)]
            base = letra(BARLOW, tam); an = [base.getlength(w) for w, *_ in f]; tot = sum(an) + esp * (len(f) - 1); p = sale(tramo(t, a, a + .13)); x = M + 30; y0 = y - 46 + (1 - p) * 14
            sesgada(cv, M, y0, x + tot + 26, y0 + 92, (10, 9, 8), .93 * p); sesgada(cv, M - 4, y0, M + 10, y0 + 92, AMARILLO, p)
            for (w, *_), s, n in zip(f, ws, an):
                im, mx = alto_de(w, tam); pinta(cv, s, x + mx - 2, y0 + 14 + im - 2, op=p); x += n + esp


@functools.lru_cache(None)
def alto_de(w, tam): b = letra(BARLOW, tam).getbbox(w); return b[1], b[0]


def titular(cv, t, sp, x, y, t0, t1=99., modo='golpe', dx=0):
    """Entradas: golpe (cae desde grande), sube (sale de su renglón), lado (barrido). Se quita en 4 cuadros subiendo por su renglón."""
    if t < t0 - 1e-6 or t >= t1: return
    h, w = sp.shape[:2]; q = tramo(t, t1 - .13, t1); y -= (h + 14) * q ** 2 if t1 < 90 else 0; corte = (0, y0 := int(y + (h + 14) * q ** 2 - 8) if t1 < 90 else 0, W, y0 + h + 16) if q > 0 else None
    if modo == 'golpe':
        p = tramo(t, t0, t0 + .2); pinta(cv, sp, x, y, 1 + .55 * (1 - sale(p)), min(1, .55 + p * 2.5), corte)
    elif modo == 'sube':
        p = sale(tramo(t, t0, t0 + .3)); d = (1 - p) * (h + 12); v = (sale(tramo(t + 1 / 60, t0, t0 + .3)) - sale(tramo(t - 1 / 60, t0, t0 + .3))) * (h + 12); pinta(cv, sp, x, y + d, corte=corte or (0, y - 6, W, y + h + 6), borron=(0, v))
    else:
        s = -1 if modo == 'izq' else 1; p = sale(tramo(t, t0, t0 + .3)); v = (sale(tramo(t + 1 / 60, t0, t0 + .3)) - sale(tramo(t - 1 / 60, t0, t0 + .3))) * W; pinta(cv, sp, x + s * (1 - p) * W, y, corte=corte, borron=(v, 0))


def barra(cv, t, t0, alto=(0, H)):
    """Barrido amarillo de una escena a otra: 7 cuadros."""
    p = tramo(t, t0 - .1, t0 + .14)
    if 0 < p < 1:
        x = -500 + (W + 1000) * suave(p); sesgada(cv, x - 150, alto[0], x + 60, alto[1], AMARILLO); sesgada(cv, x + 84, alto[0], x + 104, alto[1], BLANCO, .9)


# ---------------------------------------------------------------- escenas
E1 = curva([(0, 45.4), (.9, 51.0), (1.6, 54.4), (2.05, 55.6), (4.0, 58.3)])
C1 = curva([(0, 1000, 420, 400), (.6, 960, 440, 392), (1.1, 830, 440, 382), (1.6, 775, 425, 372), (2.05, 765, 420, 366)])
C1B = curva([(2.0, 800, 455, 620), (2.4, 800, 455, 585), (4.0, 790, 440, 545)])
def veloc(f, t): return abs(f(t + .02)[0] - f(t - .02)[0]) / .04


def escena1(cv, t):
    s = E1(t)[0]; v = veloc(E1, t)
    if t < 2.0:
        toma(cv, 'avenida', s, v, C1(t), (0, 0, W, H)); cv *= 1 - sombra(520, 1060, .74)
        a, b = a_lo_ancho('TU NEGOCIO', W - 2 * M), a_lo_ancho('YA ESTÁ LISTO.', W - 2 * M); titular(cv, t, a, M, 262, -.09); titular(cv, t, b, M, 262 + a.shape[0] + 26, .3, modo='sube'); costura = 262 + a.shape[0] + b.shape[0] + 118
    else:
        a, b = rotulo('¿Y TUS', 190, BLANCO), a_lo_ancho('RUEDAS?', W - 2 * M, AMARILLO); y2 = 262 + a.shape[0] + 30; fin = y2 + b.shape[0] + 74; costura = fin; q = sale(tramo(t, 2.0, 2.2))
        cv[:] = fondo(); toma(cv, 'avenida', s, v, C1B(t), (0, fin * q, W, H), blur=(1 - q) * 60, vert=True); caja(cv, 0, fin * q - 7, W, fin * q, AMARILLO)
        titular(cv, t, a, M, 262, 2.0, modo='izq'); titular(cv, t, b, M, y2, 2.12)
    return costura


# unidades del corte por parecido: toma, segundo, centro x, centro y, ancho
PAR = [('lona', 78.35, 440, 300, 470), ('frente', 70.3, 566, 272, 470), ('frente', 66.3, 1075, 300, 400), ('lona', 76.4, 118, 305, 470)]
def escena2(cv, t):
    cv[:] = fondo(); a, b, c = a_lo_ancho('CONOCE TU PRÓXIMO', W - 2 * M), a_lo_ancho('VEHÍCULO', W - 2 * M, AMARILLO), a_lo_ancho('DE TRABAJO.', 800)
    y1 = 258; y2 = y1 + a.shape[0] + 24; y3 = y2 + b.shape[0] + 26; costura = y3 + c.shape[0] + 70; m = (costura + H) // 2 + 6
    q = sale(tramo(t, 4.0, 4.24)); q2 = sale(tramo(t, 4.12, 4.4)); k = int((t - 4.0) / .5 + 1e-6)
    if k < len(PAR):
        n, s, x, y, an = PAR[k]; u = t - 4 - k * .5; e = sale(tramo(u, 0, .16)); lado = 1 if k % 2 else -1
        toma(cv, n, s + u, 1, (x + lado * (1 - e) * an * .55, y, an * (1.08 - .12 * u / .5)), (0, costura, W, m - 6), blur=(1 - e) * 150)
    else:
        u = t - 6.0; e = sale(tramo(u, 0, .2)); s = 79.95 + u * 1.35; x, y, an = CLONA(s)
        toma(cv, 'lona', s, 1.35, (x + (1 - e) * 300, y, an), (0, costura, W, m - 6), blur=(1 - e) * 150)
    s = 56.2 + (t - 4) * 1.9; toma(cv, 'frente', s, 1.9, (690 + (1 - q2) * 260, 236, 960), (0, m + 6, W, H), blur=(1 - q2) * 140)
    if q < 1: caja(cv, W * q, costura, W, m - 6, NEGRO)
    caja(cv, 0, costura - 7, W, costura, AMARILLO)
    titular(cv, t, a, M, y1, 4.0, modo='izq'); titular(cv, t, b, M, y2, 4.5); titular(cv, t, c, M, y3, 5.0, modo='sube'); return costura


CLONA = curva([(79.9, 690, 565, 700), (81.3, 677, 545, 720), (82, 665, 552, 760), (83.3, 695, 490, 860), (84.1, 693, 476, 880)])


TIEMPO3 = [('v1', 9.0, 11.0), ('v2', 11.0, 13.0), ('v3', 13.0, 16.0)]
def escena3(cv, t):
    cv[:] = fondo(); a, b = a_lo_ancho('HECHO PARA TU', 800), a_lo_ancho('SIGUIENTE PASO.', W - 2 * M, AMARILLO); y2 = 258 + a.shape[0] + 24; top = y2 + b.shape[0] + 44
    j = next(i for i, x in enumerate(TIEMPO3) if x[1] <= t < x[2]); n, t0, t1 = TIEMPO3[j]; v = VEH[n]; u = t - t0; d = t1 - t0
    s = v['ref'] - d / 2 + u; i = indice(v['toma'], s); A = afin(n, i); pol = mueve(A, redonda(v['pts'])); c = (pol.min(0) + pol.max(0)) / 2; an = np.ptp(pol[:, 0])
    e = sale(tramo(u, 0, .24)); f = tramo(t, t1 - .1, t1) ** 2; z = v['aire'] * (1.1 - .1 * suave(u / d)) - (.95 * tramo(t, 15.66, 16.0) ** 2 if n == 'v3' else 0); lado = -1 if j % 2 else 1
    m = toma(cv, v['toma'], s, 1, (c[0] + lado * ((1 - e) * 240 - (f * 120 if n != 'v3' else 0)), c[1] + 150 * an * z / W, an * z), (0, top, W, 1640), blur=(1 - e) * 170 + (f * 90 if n != 'v3' else 0))
    caja(cv, 0, top - 7, W, top, AMARILLO); g = suave_v(np.linspace(0, 1, 340, dtype=np.float32))[:, None, None]; cv[1300:1640] = cv[1300:1640] * (1 - g) + fondo()[1300:1640] * g
    # contorno que se dibuja, esquinas y llamada
    p = suave(tramo(u, .22, .82)); q = m(pol); sal = 1 - tramo(t, t1 - .16, t1 - .02); q0 = np.roll(q[:-1], -int(np.argmax(q[:-1, 1])), 0); q0 = np.vstack([q0, q0[:1]]); q0[:, 1] = np.maximum(q0[:, 1], top + 8); linea(cv, q0, AMARILLO, 7, p, sal)
    if u > .74 and sal > 0:
        w = sale(tramo(u, .74, 1.0)) * sal; o = m(mueve(A, [v['punto']]))[0]; o[1] = max(o[1], top + 54); lx = W - M if v['lado'] > 0 else M; ly = top + 54 if o[1] > top + 100 else o[1]; r = rotulo(v['nota'], 44, NEGRO, BARLOWI, 0, 1); rw = r.shape[1] + 44
        bx = lx - rw if v['lado'] > 0 else lx; anc = (bx + (0 if v['lado'] > 0 else rw), ly); linea(cv, [o, (o[0] + (ly - o[1]) * -.7 * v['lado'], ly), anc] if (anc[0] - o[0]) * v['lado'] > 60 else [o, (o[0], ly)], AMARILLO, 5, w)
        cv2.circle(cv, (int(o[0]), int(o[1])), int(13 * w), AMARILLO, -1, cv2.LINE_AA); cv2.circle(cv, (int(o[0]), int(o[1])), int(5 * w), (20, 20, 20), -1, cv2.LINE_AA)
        sesgada(cv, bx + rw * (1 - w) * (1 if v['lado'] > 0 else 0), ly - 34, bx + rw * (w if v['lado'] < 0 else 1), ly + 34, AMARILLO, w); pinta(cv, r, bx + 22, ly - r.shape[0] / 2, op=tramo(w, .6, 1))
    # ficha
    num = rotulo(f'0{j + 1}', 230, AMARILLO, ANTON, INCLINA, 0, 4); nom = a_lo_ancho(v['nombre'], 640, tope=112); dat = rotulo(v['dato'], 50, AMARILLO, BARLOWI, 0, 5); y = 1352
    titular(cv, t, num, M, y, t0 + .1, t1, 'sube'); x = M + num.shape[1] + 34; titular(cv, t, dat, x, y + 14, t0 + .25, t1, 'sube'); titular(cv, t, nom, x, y + num.shape[0] - nom.shape[0], t0 + .16, t1, 'sube')
    titular(cv, t, a, M, 258, 9.0, modo='izq'); titular(cv, t, b, M, y2, 9.5); barra(cv, t, 9.0); return None


E4 = curva([(16, 16.35), (19.0, 19.4)])
def escena4(cv, t):
    if t < 19.0:
        s = E4(t)[0]; base = 258 + sum(a_lo_ancho(x, W - 2 * M).shape[0] for x in ('ENTREGA MÁS.', 'CONSTRUYE MÁS.')) + 56; i = indice('avenida', s); d = P()['camion']; ks = [int(k) for k in d]; x, y, cw, ch = d[str(int(lim(i, min(ks), max(ks))))]; u = tramo(t, 16, 19); an = 268 + 58 * suave(u) + 60 * (1 - sale(tramo(t, 16, 16.3))); al = an * H / W
        m = toma(cv, 'avenida', s, 1.4, (x, y - al * .13, an), (0, 0, W, H)); cv *= 1 - sombra(560, 1080, .8)
        # ruta: posiciones pasadas del camión sobre el piso del cuadro actual
        Hi = np.float64(P()['piso'][str(int(lim(i, min(ks), max(ks))))]).reshape(3, 3); r = []
        for k in sorted(ks):
            if k <= i: q = Hi @ np.linalg.inv(np.float64(P()['piso'][str(k)]).reshape(3, 3)) @ np.r_[d[str(k)][:2], 1]; r.append(q[:2] / q[2])
        z = W / an; mw, mh = cw * z / 2 + 18, ch * z / 2 * 1.07 + 20; o = m([[x, y]])[0]
        if len(r) > 8: q = m(savgol_filter(np.array(r), 7, 2, axis=0)); q = q[(q[:, 1] < o[1] - mh) & (q[:, 1] > base)]; linea(cv, q[::-1], AMARILLO, 12) if len(q) > 3 else None
        p = rebote(tramo(t, 16.25, 16.55)); mw, mh = mw * (2 - p), mh * (2 - p); L = min(mw, mh) * .7
        for sx in (-1, 1):
            for sy in (-1, 1) if t > 16.25 else (): a = (o[0] + sx * mw, o[1] + sy * mh); linea(cv, [(a[0] - sx * L, a[1]), a, (a[0], a[1] - sy * L)], AMARILLO, 7)
        for txt, a, b in (('ENTREGAS LOCALES', 16.45, 17.5), ('DISTRIBUCIÓN', 17.5, 19.0)):
            if a <= t < b: g = sale(tramo(t, a, a + .16)); e = rotulo(txt, 44, NEGRO, BARLOWI, 0, 1); bx = min(o[0] + mw + 34, W - 40 - e.shape[1] - 44); by = o[1] - 40; sesgada(cv, bx, by, bx + (e.shape[1] + 44) * g, by + 72, AMARILLO); pinta(cv, e, bx + 22, by + 36 - e.shape[0] / 2, op=tramo(g, .7, 1))
        a, b = a_lo_ancho('ENTREGA MÁS.', W - 2 * M), a_lo_ancho('CONSTRUYE MÁS.', W - 2 * M, AMARILLO); titular(cv, t, a, M, 258, 16.0); titular(cv, t, b, M, 258 + a.shape[0] + 26, 17.5); return 258 + a.shape[0] + b.shape[0] + 112
    cv[:] = fondo(); a = a_lo_ancho('AVANZA.', W - 2 * M, AMARILLO); ye = 258 + a.shape[0] + 34; fin = ye + 68 + 72; q = sale(tramo(t, 19.0, 19.22)); corte = 20.5
    if t < corte: u = t - 19; toma(cv, 'frente', 59.6 + u * 1.3, 1.3, (300 + 520 * u / 1.5, 246, 345), (0, fin, W, H), blur=9 + (1 - q) * 100)
    else: u = t - corte; e = sale(tramo(u, 0, .2)); toma(cv, 'lona', 76.2 + u * 1.4, 1.4, (745 - 72 * u + (1 - e) * 260, 300, 500), (0, fin, W, H), blur=(1 - e) * 150)
    caja(cv, 0, fin - 7, W, fin, AMARILLO); titular(cv, t, a, M, 258, 19.0); x = M
    for txt, t0 in (('PEQUEÑOS NEGOCIOS', 19.5), ('TRANSPORTE COMERCIAL', 20.5)):
        e = rotulo(txt, 48, NEGRO, BARLOWI, 0, 1); an = e.shape[1] + 44; g = sale(tramo(t, t0, t0 + .2))
        if t >= t0: sesgada(cv, x, ye, x + an * g, ye + 68, AMARILLO if txt[0] == 'P' else BLANCO); pinta(cv, e, x + 22, ye + 34 - e.shape[0] / 2, op=tramo(g, .7, 1))
        x += an + 18
    return fin


E5 = curva([(22, 59.9), (22.6, 61.4), (27, 64.6)])
C5 = curva([(59.9, 770, 340, 900), (61.4, 790, 345, 880), (63, 780, 345, 860), (64.6, 752, 335, 830)])
def escena5(cv, t):
    cv[:] = fondo(); a, b = a_lo_ancho('TU PRÓXIMO VEHÍCULO', W - 2 * M), a_lo_ancho('ESTÁ AQUÍ.', W - 2 * M, AMARILLO); y2 = 258 + a.shape[0] + 26; top = y2 + b.shape[0] + 74; bot = H - (H - 1352) * sale(tramo(t, 24.3, 24.62))
    s = E5(t)[0]; e = sale(tramo(t, 22, 22.24)); c = C5(s); m = toma(cv, 'avenida', s, veloc(E5, t), (c[0] + (1 - e) * 300, c[1], c[2]), (0, top, W, bot), blur=(1 - e) * 160); caja(cv, 0, top - 7, W, top, AMARILLO); caja(cv, 0, bot, W, bot + 7, AMARILLO)
    i = indice('avenida', s)
    for j, pt in enumerate(PINES):
        t0 = 22.75 + j * .125; p = tramo(t, t0, t0 + .22)
        if p > 0:
            o = m(mueve(afin(f'p{j}', i), [pt]))[0]; y = o[1] - 6 - (1 - rebote(p, 2.2)) * 130 + 4 * math.sin((t - t0) * 7); R = 23
            if o[0] < W - 20: tri = np.array([(o[0] - R, y - 34), (o[0] + R, y - 34), (o[0], y)]); [cv2.fillPoly(cv, [np.int32((tri + (0, dy)) * 16)], col, cv2.LINE_AA, 4) for col, dy in (((15, 15, 15), 5), (AMARILLO, 0))]
    titular(cv, t, a, M, 258, 22.0, modo='izq'); titular(cv, t, b, M, y2, 22.5)
    p = tramo(t, 24.5, 24.75)
    if p > 0:
        k = rebote(p, 1.8); lat = 1 + .025 * max(0, math.sin((t - 24.75) * 2 * math.pi)) if t > 24.75 else 1; r = rotulo('VISITA EL LOTE', 104, NEGRO, ANTON); an = (r.shape[1] + 200) * k * lat; cy = 1440; al = 63 * lat; sesgada(cv, W / 2 - an / 2, cy - al, W / 2 + an / 2, cy + al, AMARILLO)
        pinta(cv, r, W / 2 - r.shape[1] / 2 + 48, cy - r.shape[0] / 2, k * lat, op=tramo(p, .2, .6)); alfiler(cv, W / 2 - (r.shape[1] / 2 + 14) * k * lat, cy + 40 * lat, .92 * k * lat)
    if t > 24.9: g = sale(tramo(t, 24.9, 25.15)); r = rotulo('WHATSAPP  614-483-7217', 62, BLANCO, BARLOWI, 0, 2); pinta(cv, r, W / 2 - r.shape[1] / 2, 1528 + (1 - g) * 20, op=g)
    barra(cv, t, 22.0); return top


def alfiler(cv, x, y, k):
    a = np.linspace(math.radians(150), math.radians(390), 40); r = 30 * k; c = (x, y - 56 * k); p = np.vstack([np.c_[c[0] + r * np.cos(a), c[1] + r * np.sin(a)], [(x, y)]]); cv2.fillPoly(cv, [np.int32(p * 16)], NEGRO, cv2.LINE_AA, 4); cv2.circle(cv, (int(c[0]), int(c[1])), int(11 * k), AMARILLO, -1, cv2.LINE_AA)


def escena6(cv, t):
    cv[:] = np.float32(NEGRO) * .6; u = t - 27; e = escudo(430); h, w = e.shape[:2]; x, y = (W - w) / 2, 316
    # resplandor dorado detrás del escudo
    g = halo(); cv += g * (.75 * sale(tramo(u, .05, .6)))
    k = 1 + .7 * (1 - sale(tramo(u, .04, .3))); pinta(cv, e, x, y, k, tramo(u, .04, .12))
    q = tramo(u, .34, .95)                                                 # brillo que cruza el metal
    if 0 < q < 1:
        xx, yy = np.meshgrid(np.arange(w), np.arange(h)); b = np.exp(-(((xx + yy * .45) - (-120 + (w + h * .45 + 240) * q)) / 44) ** 2).astype(np.float32) * e[..., 3]; X, Y = int(x), int(y); cv[Y:Y + h, X:X + w] += (b * 130)[..., None] * np.float32([.55, .85, 1.])
    a = a_lo_ancho('RP AUTOS & CAMIONES', W - 2 * M); y1 = y + h + 52; titular(cv, t, a, M, y1, 27.22, modo='golpe')
    # lema: se ilumina con la voz
    base = letra(BARLOWI, 62); ws = [w_ for w_, *_ in LEMA]; an = [base.getlength(w_) for w_ in ws]; esp = 15; tot = sum(an) + esp * 4; X = (W - tot) / 2; yl = y1 + a.shape[0] + 40
    for (w_, i, _), n in zip(LEMA, an):
        ti = i - VOZ[4][0] + VOZ[4][2]; bb = base.getbbox(w_); on = t >= ti - .04; r = rotulo(w_, 62, AMARILLO if on else GRIS, BARLOWI, 0); pinta(cv, r, X + bb[0] - 2, yl + bb[1] - 2, op=sale(tramo(u, .3, .5))); X += n + esp
    # llamado y teléfono
    r = rotulo('ESCRÍBENOS HOY POR WHATSAPP', 56, BLANCO, BARLOWI, 0, 2); yc = yl + 150; pinta(cv, r, (W - r.shape[1]) / 2, yc, op=sale(tramo(u, .5, .72)))
    f = a_lo_ancho('614-483-7217', W - 2 * M - 76, NEGRO); p = tramo(u, .55, .8); yp = yc + r.shape[0] + 34; al = f.shape[0] + 74
    if p > 0: k = sale(p); lat = 1 + .012 * max(0, math.sin((u - .8) * 2 * math.pi)) if u > .8 else 1; sesgada(cv, W / 2 - (W / 2 - M) * k * lat, yp, W / 2 + (W / 2 - M) * k * lat, yp + al, AMARILLO); pinta(cv, f, (W - f.shape[1]) / 2, yp + 37, lat, op=tramo(p, .5, .9))
    return None


@functools.lru_cache(1)
def halo():
    xx, yy = np.meshgrid(np.arange(W), np.arange(H)); r = np.hypot(xx - W / 2, (yy - 530) * .95) / 560; return (np.exp(-r ** 2 * 2.2)[..., None] * np.float32([10, 46, 66])).astype(np.float32)


def cuadro(i):
    t = i / FPS + 1e-4; cv = np.zeros((H, W, 3), np.float32); f = next(f for b, f in ((4, escena1), (9, escena2), (16, escena3), (22, escena4), (27, escena5), (99, escena6)) if t < b); y = f(cv, t)
    if t < 26.92: cabeza(cv, t)
    if y: subtitulo(cv, t, y)
    # golpe de luz en los acentos y cierre de persiana antes de la firma
    for t0, g in ((2.0, .35), (9.0, .3), (16.0, .4), (19.0, .3)):
        if t0 <= t < t0 + .12: cv += (255 - cv) * g * (1 - (t - t0) / .12)
    q = tramo(t, 26.8, 27.0)
    if q > 0 and t < 27.0: h = H / 2 * (1 - suave(q)); cv[:int(H / 2 - h)] = 0; cv[int(H / 2 + h):] = 0; caja(cv, 0, H / 2 - h - 5, W, H / 2 - h + 5, AMARILLO); caja(cv, 0, H / 2 + h - 5, W, H / 2 + h + 5, AMARILLO)
    r = np.random.default_rng(i); a, b = r.integers(0, 64, 2); cv += grano()[a:a + H, b:b + W]
    return np.clip(cv, 0, 255).round().astype(np.uint8)


# ---------------------------------------------------------------- salida
def _tramo(a):
    i0, i1, sal = a; p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-vf', 'scale=out_color_matrix=bt709:out_range=tv,format=yuv420p', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '14', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-colorspace', 'bt709', '-color_range', 'tv', str(sal)], stdin=subprocess.PIPE)
    for i in range(i0, i1): p.stdin.write(cuadro(i).tobytes())
    p.stdin.close()
    if p.wait(): raise SystemExit(f'ffmpeg falló en el tramo {i0}-{i1}')
    return sal
def _mini(t): return cv2.resize(cuadro(int(round(t * FPS))), (432, 768), interpolation=cv2.INTER_AREA)


def main():
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); a.add_argument('--revisar'); a.add_argument('--tiempos', nargs='*', type=float); a.add_argument('--salida'); a.add_argument('--partes', nargs='*', type=int, help='rehace solo estos tramos de 2.5 s (0 a 11)'); o = a.parse_args(); prepara()
    if o.revisar:
        ts = o.tiempos or list(np.arange(.5, 30, 1.25))
        with ProcessPoolExecutor(4) as ex: ims = list(ex.map(_mini, ts))
        for im, t in zip(ims, ts): cv2.putText(im, f'{t:.2f}', (8, 762), 0, .6, (0, 0, 0), 4); cv2.putText(im, f'{t:.2f}', (8, 762), 0, .6, (255, 255, 255), 1)
        n = 5; ims += [np.zeros_like(ims[0])] * (-len(ims) % n); cv2.imwrite(o.revisar, np.vstack([np.hstack(ims[i:i + n]) for i in range(0, len(ims), n)]), [1, 88])
    if o.salida:
        sys.path.insert(0, str(AQUI)); import sonido
        N = int(DUR * FPS); n = 12; c = np.linspace(0, N, n + 1).astype(int); partes = [(c[i], c[i + 1], TRAB / f'p{i:02d}.mp4') for i in range(n)]
        with ProcessPoolExecutor(4) as ex: pz = ex.submit(sonido.pista, TRAB / 'audio.wav'); list(ex.map(_tramo, [p for i, p in enumerate(partes) if o.partes is None or i in o.partes])); pz.result(); fs = [p[2] for p in partes]
        (TRAB / 'lista.txt').write_text(''.join(f"file '{f}'\n" for f in fs)); Path(o.salida).parent.mkdir(parents=True, exist_ok=True)
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', str(TRAB / 'lista.txt'), '-i', str(TRAB / 'audio.wav'), '-c:v', 'libx264', '-preset', 'medium', '-crf', '20', '-maxrate', '14M', '-bufsize', '28M', '-profile:v', 'high', '-g', '60', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-colorspace', 'bt709', '-color_range', 'tv', '-c:a', 'aac', '-b:a', '256k', '-ar', '48000', '-t', str(DUR), '-movflags', '+faststart', o.salida], check=True); print(o.salida)


if __name__ == '__main__': main()
