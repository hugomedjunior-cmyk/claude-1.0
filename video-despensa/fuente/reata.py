"""Video "La reata": un lazo rojo va atrapando los 5 productos de la despensa hasta meterlos a la canasta.
  reata.py cuadros hoja.jpg 0 1.5 4 ...    hoja con esos tiempos de compás (beats)
  reata.py tramo salida.mp4 desde hasta    cuadros [desde, hasta) sin sonido
Variables: PROD (recortes del carrusel), P3D (piezas3d.py), HIELO (cubos del kit), MINIAM (skill disenador-miniam).
Todo va medido en beats: 112.5 por minuto a 60 cuadros por segundo son 32 cuadros exactos por beat."""
import functools, glob, math, os, subprocess, sys
import numpy as np, skia
sys.path.insert(0, os.environ['MINIAM'] + '/scripts')
from motor import MARCA, FUENTES, TELEFONO, DIRECCION, HORARIO

W, H, FPS, BEAT, TOTAL = 1080, 1920, 60, 32, 34 * 32
ROJO, NEGRO, CREMA, CLARO = 0xFFD92323, 0xFF1C1C1C, 0xFFF7F1E8, 0xFFFF5A52
cache = functools.lru_cache(None); TAU = 2 * math.pi
MIP = skia.SamplingOptions(skia.FilterMode.kLinear, skia.MipmapMode.kLinear)


# ---------- curvas ----------
def lim(x): return 0. if x < 0 else 1. if x > 1 else float(x)
def tr(b, a, z): return lim((b - a) / (z - a))
def sua(p): p = lim(p); return p * p * (3 - 2 * p)
def sale(p, n=3): return 1 - (1 - lim(p)) ** n
def entra(p, n=3): return lim(p) ** n
def expo(p): p = lim(p); return 16 * p ** 5 if p < .5 else 1 - 16 * (1 - p) ** 5
def rebota(p, s=1.6): p = lim(p) - 1; return p * p * ((s + 1) * p + s) + 1
def mez(a, z, p): return a + (z - a) * p
def golpe(b, b0, amp=1., dur=.55, osc=2.): p = (b - b0) / dur; return 0. if p < 0 or p > 1 else amp * math.exp(-4.2 * p) * math.cos(TAU * osc * p) * (1 - p)
def claves(b, K):
    """Interpola [(beat, valores...)] con curva suave entre claves."""
    if b <= K[0][0]: return K[0][1:]
    for p, q in zip(K, K[1:]):
        if b < q[0]: u = sua((b - p[0]) / (q[0] - p[0])); return tuple(mez(x, y, u) for x, y in zip(p[1:], q[1:]))
    return K[-1][1:]
def azar(i, j=0): return (math.sin(i * 127.1 + j * 311.7) * 43758.5453) % 1


# ---------- imágenes ----------
class Pieza:
    def __init__(s, ruta, alto=None, ancho=None, sombra=True, recorta=True):
        a = skia.Image.open(str(ruta)); im = a.toarray(colorType=skia.kRGBA_8888_ColorType, alphaType=skia.kPremul_AlphaType) if hasattr(a, 'toarray') else None
        if recorta: ys, xs = np.where(im[..., 3] > 12); im = im[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
        im = np.ascontiguousarray(im); k = (alto / im.shape[0]) if alto else (ancho / im.shape[1]) if ancho else 1.; s.w, s.h = im.shape[1] * k, im.shape[0] * k
        base = skia.Image.fromarray(im, colorType=skia.kRGBA_8888_ColorType, copy=True) if False else skia.Image.MakeRasterCopy(skia.Pixmap(skia.ImageInfo.Make(im.shape[1], im.shape[0], skia.kRGBA_8888_ColorType, skia.kPremul_AlphaType), im, im.strides[0]))
        W2, H2 = max(int(s.w * 1.25), 1), max(int(s.h * 1.25), 1); q = skia.Surface(W2, H2); q.getCanvas().drawImageRect(base.withDefaultMipmaps(), skia.Rect(0, 0, W2, H2), MIP); s.im = q.makeImageSnapshot().withDefaultMipmaps(); s.k = s.w / W2; s.sm = None
        if sombra:
            m = 60; q = skia.Surface(int(s.w / 4) + 2 * m, int(s.h / 4) + 2 * m); pt = skia.Paint(ImageFilter=skia.ImageFilters.DropShadowOnly(0, 0, 7, 7, 0xFF2A160C)); c = q.getCanvas(); c.translate(m, m); c.scale(s.k / 4, s.k / 4); c.drawImage(s.im, 0, 0, MIP, pt); s.sm, s.m = q.makeImageSnapshot(), m


def pinta(c, p, x, y, k=1., rot=0., sx=1., sy=1., ax=.5, ay=1., op=1., sombra=.30, piso=None):
    """Dibuja con el ancla (ax, ay) en (x, y). 'piso' pone la mancha de contacto a esa altura."""
    if piso is not None:
        d = max(piso - y, 0); f = 1 / (1 + d / 160); w = p.w * k * sx * (.46 + d * .0002); c.drawOval(skia.Rect.MakeXYWH(x + (.5 - ax) * p.w * k - w, piso - 20 * f - 6, 2 * w, 44 * f + 8), skia.Paint(Color=skia.ColorSetARGB(int(105 * f), 60, 34, 18), AntiAlias=True, MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 16)))
    c.save(); c.translate(x, y); c.rotate(rot); c.scale(k * sx, k * sy)
    if p.sm and sombra: c.save(); c.translate(-ax * p.w + 12, -ay * p.h + 20); c.scale(4, 4); c.drawImage(p.sm, -p.m, -p.m, MIP, skia.Paint(Alphaf=sombra * op)); c.restore()
    c.translate(-ax * p.w, -ay * p.h); c.scale(p.k, p.k); c.drawImage(p.im, 0, 0, MIP, skia.Paint(Alphaf=op, AntiAlias=True)); c.restore()


@cache
def prod(n, alto): return Pieza(f"{os.environ['PROD']}/{n}.png", alto=alto)
@cache
def p3d(n, ancho): return Pieza(f"{os.environ['P3D']}/{n}.png", ancho=ancho)
@cache
def rollos(ancho): return [Pieza(f, ancho=ancho, recorta=False, sombra=False) for f in sorted(glob.glob(os.environ['P3D'] + '/rollo_*.png'))]
@cache
def hielos(ancho): return [Pieza(f, ancho=ancho) for f in sorted(glob.glob(os.environ['HIELO'] + '/*.png'))]
@cache
def marca(n): return Pieza(MARCA / n, sombra=False, recorta=False)
@cache
def logo(claro): 
    p = Pieza(MARCA / 'logo-minisuper-am.png', ancho=470, sombra=False, recorta=False); p.filtro = skia.ColorFilters.Blend(0xFFFFFFFF, skia.BlendMode.kSrcIn) if claro else None; return p


# ---------- letras ----------
@cache
def letra(n, tam): return skia.Font(skia.Typeface.MakeFromFile(str(FUENTES / n)), tam)
@cache
def mont(tam, peso):
    t = skia.Typeface.MakeFromFile(str(FUENTES / 'Montserrat-wght.ttf')); V = skia.FontArguments.VariationPosition
    ejes = V.Coordinates([V.Coordinate(int.from_bytes(b'wght', 'big'), float(peso))]); pos = V(ejes); a = skia.FontArguments(); a.setVariationDesignPosition(pos); return skia.Font(t.makeClone(a), tam)   # ejes y pos deben seguir vivos aquí
@cache
def cabe(t, ancho, maximo): s = letra('Anton-Regular.ttf', 100).measureText(t); return min(maximo, 100 * ancho / s)


def escribe(c, t, f, col, x, y, sig=0., op=1.):
    pt = skia.Paint(Color=col, AntiAlias=True, Alphaf=op)
    if sig > .3: pt.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, sig))
    if t[0] in '¿¡': r = skia.Rect(); w = f.measureText(t[0], skia.TextEncoding.kUTF8, r); c.drawString(t[0], x, y - r.bottom(), f, pt); x += w; t = t[1:]
    c.drawString(t, x, y, f, pt)


def frase(c, b, b0, t, y, col, tam=None, maximo=200, ancho=930, x=None, paso=.11, al='c'):
    """Renglón en Anton. Las palabras llegan en fila y enfocan en el lugar donde se quedan."""
    if b < b0: return y
    tam = tam or cabe(t, ancho, maximo); f = letra('Anton-Regular.ttf', tam); r = skia.Rect(); f.measureText('H', skia.TextEncoding.kUTF8, r); cap = -r.top(); esp = f.measureText(' '); P = t.split(); an = [f.measureText(p) for p in P]
    X = (W - sum(an) - esp * (len(P) - 1)) / 2 if al == 'c' else x
    for i, (p, w) in enumerate(zip(P, an)):
        q = (b - b0 - i * paso) / .30
        if q >= 0: e = sale(q, 4); escribe(c, p, f, col, X, y + cap + 46 * (1 - e), 12 * (1 - e) ** 1.5, min(1, .25 + q * 2))
        X += w + esp
    return y + cap


# ---------- la reata ----------
def camino(P):
    q = skia.Path(); q.moveTo(float(P[0][0]), float(P[0][1])); q.addPoly([skia.Point(float(x), float(y)) for x, y in P], False); return q


def cuerda(c, P, w=24., sombra=True):
    """Trazo rojo con torcido de reata. P va de la mano a la punta."""
    P = np.asarray(P, float)
    if len(P) < 2: return
    q = camino(P); base = dict(Style=skia.Paint.kStroke_Style, StrokeCap=skia.Paint.kRound_Cap, StrokeJoin=skia.Paint.kRound_Join, AntiAlias=True)
    if sombra: c.save(); c.translate(9, 16); c.drawPath(q, skia.Paint(Color=0x38301408, StrokeWidth=w, MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 7), **base)); c.restore()
    c.drawPath(q, skia.Paint(Color=0xFFA91616, StrokeWidth=w, **base)); c.drawPath(q, skia.Paint(Color=ROJO, StrokeWidth=w * .80, **base))
    d = np.hypot(*np.diff(P, axis=0).T); L = np.r_[0, np.cumsum(d)]; paso = w * .86; s = L[-1] - np.arange(paso * .7, L[-1], paso)
    if len(s) < 2: return
    m = np.stack([np.interp(s, L, P[:, i]) for i in (0, 1)], 1); m2 = np.stack([np.interp(s - 2, L, P[:, i]) for i in (0, 1)], 1); t = m - m2; t /= np.maximum(np.hypot(*t.T), 1e-6)[:, None]; n = np.stack([-t[:, 1], t[:, 0]], 1); a, z = m + n * w * .33 - t * w * .24, m - n * w * .33 + t * w * .24
    Q = [skia.Point(float(x), float(y)) for par in zip(a, z) for x, y in par]; c.drawPoints(skia.Canvas.PointMode.kLines_PointMode, Q, skia.Paint(Color=0xFFF4766F, StrokeWidth=w * .13, StrokeCap=skia.Paint.kRound_Cap, AntiAlias=True))


def lazada(cx, cy, rx, ry, rot=0., a0=0., n=160):
    a = a0 + np.linspace(0, TAU, n); r = math.radians(rot); x, y = rx * np.cos(a), ry * np.sin(a); return np.stack([cx + x * math.cos(r) - y * math.sin(r), cy + x * math.sin(r) + y * math.cos(r)], 1), np.sin(a)


def cola(o, h, comba=0., onda=0., fase=0., n=70):
    """De la mano (o) a la honda (h), con comba y una onda que viaja."""
    o, h = np.array(o, float), np.array(h, float); u = np.linspace(0, 1, n)[:, None]; d = h - o; nn = np.array([-d[1], d[0]]) / max(np.hypot(*d), 1); return o + d * u + nn * (comba * 4 * u * (1 - u) + onda * np.sin(TAU * (1.6 * u - fase)) * np.sin(np.pi * u))


def honda(c, x, y, w=24.):
    c.drawCircle(x, y, w * .86, skia.Paint(Color=0xFF8E1111, AntiAlias=True)); c.drawCircle(x, y, w * .60, skia.Paint(Color=0xFFE23A34, AntiAlias=True))


def lazo(c, dibuja, cx, cy, rx, ry, rot=0., a0=0., o=(0, 0), comba=0., onda=0., fase=0., w=24., n=160):
    """El lazo rodea lo que pinte 'dibuja': la mitad de atrás va antes y la de adelante después."""
    P, s = lazada(cx, cy, rx, ry, rot, a0, n)
    def media(delante):
        k = (s >= -1e-9) if delante else (s <= 1e-9); i = 0
        while i < len(P):
            if k[i]:
                j = i
                while j + 1 < len(P) and k[j + 1]: j += 1
                if j > i: cuerda(c, P[max(i - 0, 0):j + 1], w)
                i = j + 1
            else: i += 1
    media(False); dibuja and dibuja(); media(True); cuerda(c, cola(o, P[0], comba, onda, fase), w); honda(c, *P[0], w)


# ---------- fondo ----------
def fondo(c, col, tinte=None, b=0., cy=1130, r=520):
    c.drawColor(col)
    if tinte: k = 1 + .035 * math.exp(-5 * (b % 1)); c.drawCircle(W / 2, cy, r * k, skia.Paint(Color=tinte, AntiAlias=True))


# ---------- escenas (b en beats absolutos) ----------
def _cinco():
    from scipy.interpolate import splev, splprep
    q = np.array([(455, 262), (330, 268), (214, 262), (200, 340), (186, 446), (262, 408), (372, 420), (448, 520), (432, 650), (330, 736), (214, 730), (128, 676)], float)[::-1]; t, _ = splprep(q.T, s=0, k=3); P = np.stack(splev(np.linspace(0, 1, 160), t), 1); return (P - [128, 262]) * 1.16 + [92, 318]
CINCO = _cinco()
MONTON = (('tortilla', 560, 700, -30, 4, 2.95, -1), ('coca', 780, 930, -8, 0, 3.02, 1), ('delmonte', 470, 318, -14, 0, 3.10, -1), ('maggi', 560, 505, -4, 0, 2.90, -.2), ('costena', 330, 168, 0, 0, 3.16, -1), ('act', 330, 736, 6, -4, 3.06, .8))


def escena0(c, b):
    fondo(c, CREMA, 0xFFFFE9B0, b, 1180, 500); y = 318
    for t, b0, col in (('PRODUCTOS', .30, NEGRO), ('QUE NO PUEDEN', .60, NEGRO), ('FALTAR EN TU', 1.0, ROJO), ('DESPENSA', 1.3, ROJO)): frase(c, b, b0, t, y, col, tam=cabe('QUE NO PUEDEN', 476, 200), x=530, al='i'); y += 130
    for i, (n, al, x, dy, rot, b0, lado) in enumerate(MONTON):   # el montón baila y luego se escapa
        p = prod(n, al); q = (b - b0) / .75; sq = .05 * math.exp(-6 * ((b + i * .5) % 1)) * (b < b0 - .2) + .16 * math.sin(math.pi * tr(b, b0 - .22, b0)) * (b < b0); Y = 1640 + dy
        if q > 0: Y += -2050 * q + 700 * q * q; x += lado * 520 * q; rot += lado * 210 * q
        if q < 1.05: pinta(c, p, x, Y, 1, rot, 1 + sq * .7, 1 - sq, piso=1640 + dy if q < .3 else None)
    # la reata: floreo -> 5 -> floreo
    f = min(b, 3.42) * TAU * 1.15; giro, _ = lazada(560, 860 + 26 * math.sin(f), 330 + 40 * math.sin(f * .5), 120 + 36 * math.cos(f * .5), -10 * math.cos(f), math.pi - f, 160); u = np.linspace(0, 1, 160)
    def q(b0, d): return np.array([sua((b - b0 - .28 * v) / d) for v in u])[:, None]
    m = q(.42, .5) * (1 - q(2.72, .42)); P = giro * (1 - m) + CINCO * m; w = 26 + 34 * float(m.mean()) ** 2; o = (-90, 1240)
    return dict(P=P, o=o, w=w)


def reata0(c, b, d):
    P = d['P']; cuerda(c, np.r_[cola(d['o'], P[0], 60 + 30 * math.sin(b * 6), 26, b * 1.7), P], d['w']) if d['w'] > 34 else (cuerda(c, cola(d['o'], P[0], 60 + 30 * math.sin(b * 6), 26, b * 1.7), d['w']), cuerda(c, P, d['w']), honda(c, *P[0], d['w']))


def escena1(c, b):
    fondo(c, 0xFFFFE08A, 0xFFFFD25C, b)
    def dice(): y = frase(c, b, 3.85, 'ELOTE DORADO', 285, NEGRO); frase(c, b, 5.0, 'ABRES Y YA HAY ENSALADA.', y + 34, ROJO, ancho=900)
    ap = sale((b - 6.98) / .16, 3); jal = entra((b - 7.45) / .55, 3); dx = -900 * jal; s1 = golpe(b, 5.0, .10); s2 = golpe(b, 3.95, .07); an = .10 * math.sin(math.pi * tr(b, 4.62, 4.85)); h = 190 * math.sin(math.pi * tr(b, 4.8, 5.0 + .0)) if 4.8 <= b < 5 else 0
    def granos(delante):
        for i in range(34):
            if (i % 3 == 0) != delante: continue
            t = b - 4.98 - .035 * (i % 9); x0 = 380 + (azar(i) - .5) * 200
            if t < 0: continue
            vx, vy = (azar(i, 1) - .42) * 900, -1500 - 900 * azar(i, 2); X, Y = x0 + vx * t, 930 + vy * t + 1650 * t * t
            if Y < 2050: pinta(c, p3d(f'grano_{i % 4}', 92), X, Y, .7 + .75 * azar(i, 3), 260 * t * (azar(i, 4) - .5) * 4 + i * 40, ay=.5, sombra=.22)
    def latas():
        pinta(c, prod('delmonte', 850), 712 - 34 * ap + dx, 1590, 1, 5 * jal - 1.5 * ap, 1 + s2, 1 - s2, piso=1590)
        granos(False); pinta(c, prod('costena', 640), 372 + 40 * ap + dx, 1622 - h, 1, 6 * jal + 2 * ap, 1 + s1 + an * .8, 1 - s1 - an, piso=1622); granos(True)
    if b < 6.0: latas(); return dice()
    cx, cy, rx, ry, rot = claves(b, [(6.0, -260, 900, 90, 60, -30), (6.45, 520, 600, 430, 130, -12), (6.62, 540, 640, 540, 120, 0), (6.9, 548, 1300, 520, 92, 0), (7.08, 548, 1318, 388, 58, 0)]); lazo(c, latas, cx + dx, cy, rx, ry, rot, math.pi, (-120, mez(1000, 1330, ap)), -110 * (1 - ap), 40 * (1 - ap), b * 2); dice()


ULTIMA = {}
def gota(c, x, y, r, col=0xFF2B1009, brillo=True):
    q = skia.Path(); q.moveTo(x, y - 2.1 * r); q.cubicTo(x + .25 * r, y - 1.2 * r, x + r, y - .55 * r, x + r, y); q.arcTo(skia.Rect.MakeXYWH(x - r, y - r, 2 * r, 2 * r), 0, 180, False); q.cubicTo(x - r, y - .55 * r, x - .25 * r, y - 1.2 * r, x, y - 2.1 * r); ULTIMA['g'] = q; c.drawPath(q, skia.Paint(Shader=skia.GradientShader.MakeRadial(skia.Point(x + .35 * r, y + .45 * r), 1.5 * r, [0xFF6B2A12, 0xFF2B120A, col], [0, .45, 1]), AntiAlias=True) if brillo else skia.Paint(Color=col, AntiAlias=True))
    if brillo: c.drawOval(skia.Rect.MakeXYWH(x - .60 * r, y - .38 * r, .22 * r, .70 * r), skia.Paint(Color=skia.ColorSetARGB(int(205 * brillo), 255, 232, 208), AntiAlias=True, MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, max(.05 * r, .5))))


def escena2(c, b):
    fondo(c, 0xFFFBEFD6, 0xFFFFDD7E, b)
    pinta(c, p3d('carne', 800), 470, 1690, 1, 0, 1 + sum(golpe(b, k, .03) for k in (9.5, 10, 10.5)), 1 - sum(golpe(b, k, .05) for k in (9.5, 10, 10.5)), piso=1668)
    CAE = ((9.5, 440), (10.0, 560), (10.5, 360), (11.0, 470))
    for k, x in CAE:   # la carne se va barnizando
        q = sale((b - k) / .5)
        if q > 0: c.drawOval(skia.Rect.MakeXYWH(x - 88 * q, 1530 - 24 * q, 176 * q, 52 * q), skia.Paint(Color=0xA0240A04, AntiAlias=True, MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 6))); c.drawOval(skia.Rect.MakeXYWH(x - 62 * q, 1514 - 4 * q, 74 * q, 9 * q), skia.Paint(Color=0xB0FFE9D2, AntiAlias=True, MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 3)))
    ap = sale((b - 10.98) / .14); jal = entra((b - 11.42) / .55, 2.4)
    X, Y, rot = claves(b, [(8.45, 540, 1230, 0), (8.62, 540, 1262, 5), (9.1, 652, 940, -150), (12, 652, 940, -150)]); lat = sum(golpe(b, k - .30, 22, .4, 1) for k, _ in CAE); s = golpe(b, 8.05, .06); X += 760 * jal; Y += -900 * jal + 10 * golpe(b, 10.98, 2)
    X += -.6 * lat; Y += lat
    def botella(): pinta(c, prod('maggi', 740), 0, 0, 1, 0, 1 + s, 1 - s, ay=.5)
    if b < 8.7: c.drawOval(skia.Rect.MakeXYWH(330, 1580, 420, 50), skia.Paint(Color=skia.ColorSetARGB(int(90 * (1 - tr(b, 8.5, 8.7))), 60, 34, 18), MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 16)))
    c.save(); c.translate(X, Y); c.rotate(rot); r = math.radians(-rot); ox, oy = 1240 - X, 700 - Y; o = (ox * math.cos(r) - oy * math.sin(r), ox * math.sin(r) + oy * math.cos(r))
    if b < 10.35: botella()
    else: cx, cy, rx, ry, g = claves(b, [(10.35, -500, 760, 80, 50, 20), (10.7, 0, 560, 270, 90, 6), (10.92, 0, 215, 200, 52, 0), (11.06, 0, 178, 116, 28, 0)]); lazo(c, botella, cx, cy, rx, ry, g, math.pi if o[0] < 0 else 0, o, 60 * (1 - ap), 30 * (1 - ap), b * 2)
    c.restore(); bx, by = 470, 1258   # punta de la tapa
    y = frase(c, b, 7.95, 'JUGO MAGGI', 285, NEGRO); frase(c, b, 9.0, 'LA CARNE PIDE UNAS GOTAS.', y + 34, ROJO, ancho=900)
    for k, x in CAE[:3]:
        t = b - (k - .34)
        if 0 <= t < .34: q = t / .34; gota(c, mez(bx, x, q * .8), by + (1524 - by) * q ** 1.8, 32 * min(1, .3 + q * 3))
        if 0 <= b - k < .45:
            t = b - k
            for j in range(9): a = -math.pi * (.12 + .76 * j / 8); v = 420 + 260 * azar(j, k); c.drawCircle(x + math.cos(a) * v * t * .9, 1526 + math.sin(a) * v * t + 1500 * t * t, (9 * (1 - t / .45) + 3) * min(1, t / .07), skia.Paint(Color=0xFF7A3216, AntiAlias=True))
    t = tr(b, 11.12, 11.98)   # la última gota se viene a la cámara y apaga la luz
    if t > 0: r = 24 * math.exp(4.95 * t ** 1.35); gota(c, mez(bx, 540, sua(t)), by + 160 * math.sin(math.pi * min(t * 1.2, 1)) - 60 * t + r * .12, r, 0xFF1B0F0B, max(1 - t / .82, 0) ** .7)


def escena3(c, b):
    c.drawColor(0xFF1B0F0B); fl = .80 + .10 * math.sin(b * 41) + .06 * math.sin(b * 67); on = sale((b - 12.1) / .12)
    q = skia.Path(); q.moveTo(470, -60); q.lineTo(610, -60); q.lineTo(1190, 1700); q.lineTo(-110, 1700); q.close(); c.drawPath(q, skia.Paint(Shader=skia.GradientShader.MakeLinear([skia.Point(0, 0), skia.Point(0, 1700)], [skia.ColorSetARGB(int(120 * fl * on), 255, 236, 190), skia.ColorSetARGB(int(34 * fl * on), 255, 214, 140)]), AntiAlias=True, MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 26)))
    c.drawOval(skia.Rect.MakeXYWH(-40, 1440, 1160, 280), skia.Paint(Color=skia.ColorSetARGB(int(120 * fl * on), 255, 205, 120), MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 60)))
    for i in range(40): x, yy = 540 + (azar(i) - .5) * (200 + .6 * ((azar(i, 1) * 1700 + b * 30) % 1700)), (azar(i, 1) * 1700 + b * 30) % 1700; c.drawCircle(x, yy, 1.5 + 2.5 * azar(i, 2), skia.Paint(Color=skia.ColorSetARGB(int(110 * on), 255, 240, 210), AntiAlias=True))
    cae = tr(b, 12.05, 12.35); Y = 1540 - 1500 * (1 - cae) ** 1 * (cae < 1); inf = sua(tr(b, 12.5, 14.9)); ap = sale((b - 14.72) / .22); am = (1.2 + 7 * inf) * (b > 12.45); s = golpe(b, 12.35, .10) + .02 * math.sin(b * 50) * inf
    if b < 15.35:
        for i, k in enumerate((12.75, 13.25, 13.5, 13.75, 14.0, 14.25, 14.5, 14.62, 14.75, 14.87)):   # truenan una por una
            t = b - k
            if t > 0: v = (azar(i, 7) - .5) * 1000; pinta(c, p3d(f'palomita_{i % 6}', 150), 540 + v * .4 + v * t, 1010 - (1650 + 500 * azar(i, 8)) * t + 1500 * t * t, .75 + .4 * azar(i, 9), 400 * t * (azar(i, 5) - .5) * 3, ay=.5, sombra=0)
        def bolsa(): pinta(c, prod('act', 560), 540 + am * math.sin(b * 63), Y + am * .6 * math.sin(b * 81), 1 + .05 * inf + .25 * entra((b - 15.0) / .3), -5 + 1.4 * math.sin(b * 47) * inf, (1 + s) * (1 - .13 * ap), (1 - s) * (1 + .13 * inf + .10 * ap), sombra=.5)
        if b < 14.0: bolsa()
        else: cx, cy, rx, ry, g = claves(b, [(14.0, -240, 1300, 80, 60, 20), (14.35, 540, 720, 480, 130, 6), (14.68, 540, 1230, 520, 96, 0), (14.9, 540, 1246, 405, 60, -3)]); lazo(c, bolsa, cx, cy, rx, ry, g, math.pi, (-120, 1640), -120 * (1 - ap), 40 * (1 - ap), b * 2)
    y = frase(c, b, 12.2, 'PALOMITAS', 285, CREMA); frase(c, b, 13.0, 'YA EMPEZÓ LA PELÍCULA.', y + 34, CLARO, ancho=900)


@cache
def lluvia():
    L = []
    for j in range(15):
        for i in range(9): n = j * 9 + i; L.append((i * 135 + (j % 2) * 67 - 34 + 50 * (azar(n) - .5), j * 142 - 40 + 50 * (azar(n, 1) - .5), 330 + 130 * azar(n, 2), n))
    return sorted(L, key=lambda v: azar(v[3], 3))


def truena(c, b):
    """Las palomitas llenan la pantalla y al caer dejan ver las tortillas."""
    if not 14.98 < b < 17.0: return
    if 15.72 < b < 16.12: c.drawColor(skia.ColorSetARGB(int(255 * sua(tr(b, 15.72, 15.88)) * (1 - sua(tr(b, 16.0, 16.12)))), 246, 226, 184))
    for x, y, k, n in lluvia():
        q = sale((b - 14.98 - .42 * azar(n, 4)) / .50, 2.2); t = max(b - 16.02 - .26 * (1 - y / 1950) - .1 * azar(n, 6), 0)
        if q <= 0: continue
        X, Y = mez(540, x, q) + (azar(n, 5) - .5) * 300 * t, mez(1150, y, q) - 220 * t + 5200 * t * t
        if Y < 2200: pinta(c, p3d(f'palomita_{n % 6}', 330), X, Y, k / 330 * mez(.18, 1, q), n * 77 + 160 * (1 - q) + 220 * t * (azar(n, 8) - .5), ay=.5, sombra=.28 * q)


def escena4(c, b):
    fondo(c, 0xFFD3E3C4, 0xFFB3D09C, b); y = frase(c, b, 16.35, 'TORTILLAS DE HARINA', 285, NEGRO); frase(c, b, 17.3, 'LO QUE SOBRÓ YA ES BURRITO.', y + 34, ROJO, ancho=930)
    sube = sua(tr(b, 16.95, 17.35)); s = golpe(b, 16.12, .05) + .07 * math.sin(math.pi * tr(b, 16.78, 16.98)); pinta(c, prod('tortilla', 930), 540, mez(1640, 1235, sube) - 90 * math.sin(math.pi * sube), mez(1, .62, sube), mez(3, -4, sube), 1 + s, 1 - s, piso=mez(1640, 1240, sube))
    if b < 17.02: return
    R = rollos(1000); v = tr(b, 17.02, 17.5); i = int(round(sua(tr(b, 17.62, 18.42)) * (len(R) - 1))); jal = entra((b - 19.45) / .55, 3); ap = sale((b - 19.1) / .16); br = 70 * math.sin(math.pi * tr(b, 18.45, 18.7)); s = golpe(b, 17.5, .10) + golpe(b, 18.7, .08) + .10 * math.sin(math.pi * tr(b, 18.3, 18.45)); X, Y = 540 + 1000 * jal, mez(1180, 1500, v) - 330 * math.sin(math.pi * v) - br; rr = 360 * v if v < 1 else 0
    c.drawOval(skia.Rect.MakeXYWH(X - 430, 1500, 860, 96), skia.Paint(Color=skia.ColorSetARGB(int(95 * v), 44, 60, 28), MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 20)))
    def burro(): pinta(c, R[i], X, Y, mez(.45, 1.02, v), rr - 5 * jal, (1 + s) * (1 - .0 * ap), (1 - s), ay=.5, sombra=0)
    if b < 18.5: return burro()
    cx, cy, rx, ry, g = claves(b, [(18.5, 1300, 1000, 80, 60, 40), (18.8, 560, 1420, 400, 170, 70), (19.0, 545, 1505, 270, 90, 86), (19.18, 545, 1494, 108, 30, 96)]); lazo(c, burro, cx + 1000 * jal, cy, rx, ry, g, math.pi, (1210, mez(700, 1230, ap)), 120 * (1 - ap), 36 * (1 - ap), b * 2)


CUBOS = [(170, 1650, 1.0), (310, 1700, .9), (900, 1640, 1.05), (780, 1705, .92), (70, 1720, .95), (1010, 1715, .9), (450, 1735, .8), (640, 1740, .85), (235, 1560, .8), (860, 1545, .8), (120, 1500, .7), (960, 1480, .7)]


def escena5(c, b):
    fondo(c, 0xFFE9EFEE, 0xFFD3E2E3, b)
    cae = tr(b, 19.85, 20.12); jal = entra((b - 23.38) / .5, 2.4); ap = sale((b - 23.0) / .16); tem = 6 * math.sin(b * 95) * math.sin(math.pi * tr(b, 21.4, 22.2)); s = golpe(b, 20.12, .07); Y = 1650 - 1300 * (1 - cae) - 1900 * jal
    def cubo(i):
        x, yy, k = CUBOS[i]; b0 = 20.35 + .125 * i; t = b - b0
        if t < 0: return
        q = lim(t / .34); X = x + (0 if q < 1 else 0); Y2 = yy - 1500 * (1 - q * q) - 70 * abs(math.sin(math.pi * lim((t - .34) / .22))) * (t > .34); pinta(c, hielos(300)[i % len(hielos(300))], X, Y2, k * .92, (1 - q) * 120 * (1 if i % 2 else -1) + i * 31 % 40 - 20, ay=.5, op=.95, sombra=.22)
    for i in (8, 9, 10, 11): cubo(i)
    def botella():
        P = prod('coca', 1010); pinta(c, P, 540 + tem, Y, 1, 2.5 * jal, 1 + s, 1 - s, piso=1650 if jal < .1 else None)
        for i in range(26):   # gotitas de frío que escurren
            u, v0 = azar(i) - .5, azar(i, 1); v = (v0 + max(b - 20.5, 0) * .035 * azar(i, 2)) % 1; an = .5 * P.w * (.42 if v < .18 else .80); r = (3 + 5 * azar(i, 3)) * sale((b - 20.5 - azar(i, 4)) / .5)
            if r > .5: x, yy = 540 + tem + u * 2 * an, Y - P.h * (1 - v) * .96; c.drawOval(skia.Rect.MakeXYWH(x - r, yy - r * 1.25, 2 * r, 2.5 * r), skia.Paint(Color=0x70FFFFFF, AntiAlias=True)); c.drawCircle(x - r * .3, yy - r * .5, r * .34, skia.Paint(Color=0xE0FFFFFF, AntiAlias=True))
    if b < 22.2: botella()
    else: cx, cy, rx, ry, g = claves(b, [(22.2, 900, -160, 80, 50, -30), (22.55, 540, 560, 330, 100, -6), (22.85, 540, 925, 250, 66, 0), (23.12, 540, 898, 112, 28, 0)]); lazo(c, botella, cx, cy - 1900 * jal, rx, ry, g, 0, (mez(1150, 700, ap), -140 - 1900 * jal), -90 * (1 - ap), 34 * (1 - ap), b * 2)
    for i in range(8): cubo(i)
    for i in range(7): x = (azar(i) * 1300 + b * 46 * (1 if i % 2 else -1)) % 1400 - 160; c.drawOval(skia.Rect.MakeXYWH(x - 260, 1650 + 60 * azar(i, 1), 520, 170), skia.Paint(Color=skia.ColorSetARGB(int(120 * sale((b - 20.2) / 1)), 255, 255, 255), MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 40)))
    y = frase(c, b, 19.95, 'COCA-COLA', 285, NEGRO); frase(c, b, 21.0, 'FRÍA, COMO DEBE SER.', y + 34, ROJO, ancho=900)


CARGA = (('tortilla', 620, -128, 455, -7, 24.25), ('coca', 1000, 188, 455, 5, 24.5), ('maggi', 760, 26, 400, -3, 24.75), ('delmonte', 520, -222, 285, -5, 25.0), ('act', 350, 128, 200, 8, 25.25), ('costena', 400, -78, 205, 3, 25.5))


def escena6(c, b):
    fondo(c, CREMA, 0xFFFFE3A6, min(b, 30), 1190, 480)
    ate = sum(golpe(b, x[5] + .0, .035) for x in CARGA) + golpe(b, 24.05, .08); bx, by = 540, 1622; c.save(); c.translate(bx, by); c.scale(1 + ate, 1 - ate); F, S, Bk, Sil = marca('canasta-frente.png'), marca('canasta-sombra.png'), marca('canasta-fondo.png'), marca('canasta-silueta.png')
    c.drawOval(skia.Rect.MakeXYWH(-360, -34, 720, 64), skia.Paint(Color=0x70402010, MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 18)))
    def capa_(p, pt=None): c.save(); c.translate(-568, -672); c.scale(p.k, p.k); c.drawImage(p.im, 0, 0, MIP, pt); c.restore()
    c.saveLayer(); capa_(Bk); c.save(); c.clipRect(skia.Rect.MakeLTRB(-900, -3000, 900, -24))
    for n, al, x, asoma, rot, b0 in CARGA:
        q = (b - b0 + .42) / .42
        if q <= 0: continue
        Y = -375 - asoma - 1500 * (1 - min(q, 1) ** 2) + golpe(b, b0, 26, .5, 1.5); pinta(c, prod(n, al), x, Y, 1, rot * (1 if q >= 1 else 1 + 3 * (1 - q)), ay=0)
    c.restore(); capa_(S); r = skia.Path(); r.addRect(-900, -375, 900, 200); c.save(); c.clipPath(r); capa_(silueta(), skia.Paint(BlendMode=skia.BlendMode.kDstIn)); c.restore(); c.restore(); capa_(F); c.restore()
    fr = sale((b - 27.45) / .4, 4)
    if fr > 0:
        c.save(); c.translate(0, 230 * (1 - fr)); c.drawRect(skia.Rect.MakeXYWH(0, 1690, W, 230), skia.Paint(Color=ROJO))
        for t, tam, yy, p in ((TELEFONO, 62, 1757, 800), (DIRECCION, 34, 1811, 600), (HORARIO, 34, 1862, 600)): f = mont(tam, p); escribe(c, t, f, 0xFFFFFFFF, (W - f.measureText(t)) / 2, yy)
        c.restore()
    bt = rebota((b - 26.95) / .32)
    if b > 26.95:
        def boton(): f = mont(42, 800); c.save(); c.translate(540, 690); c.scale(bt, bt); g = 1 + golpe(b, 28.5, .05); c.scale(g, 1 / g); c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(-215, -50, 430, 100), 50, 50), skia.Paint(Color=ROJO, AntiAlias=True)); t = 'Manda tu lista'; escribe(c, t, f, 0xFFFFFFFF, -f.measureText(t) / 2, 15); c.restore()
        if b < 27.7: boton()
        else: cx, cy, rx, ry, g = claves(b, [(27.7, -260, 900, 90, 60, -20), (28.05, 540, 640, 480, 130, -8), (28.3, 540, 690, 420, 110, -3), (28.5, 540, 690, 262, 78, -3)]); ap = sale((b - 28.4) / .3); lazo(c, boton, cx, cy, rx, ry, g, math.pi, (-120, 800), mez(-130, -46, ap), 40 * (1 - ap), b * 2, 20)
    y = frase(c, b, 24.25, '¿CUÁL TE FALTA?', 250, NEGRO, maximo=164); frase(c, b, 26.0, 'AQUÍ ESTÁ.', y + 62, ROJO, maximo=164)


@cache
def silueta():
    """La silueta tapa lo que se sale de la canasta por debajo del borde."""
    p = Pieza.__new__(Pieza); a = skia.Image.open(str(MARCA / 'canasta-silueta.png')).toarray(colorType=skia.kRGBA_8888_ColorType)[..., 0].copy(); a[649:] = 0; q = np.dstack([a] * 4).astype(np.uint8); q = np.ascontiguousarray(q); p.im = skia.Image.MakeRasterCopy(skia.Pixmap(skia.ImageInfo.Make(q.shape[1], q.shape[0], skia.kRGBA_8888_ColorType, skia.kPremul_AlphaType), q, q.strides[0])).withDefaultMipmaps(); p.k = 1.; return p


# ---------- montaje ----------
def cuadro(c, b):
    def en(dx, dy, f): c.save(); c.translate(dx, dy); c.clipRect(skia.Rect.MakeWH(W, H)); f(c, b); c.restore()
    if b < 4.15:
        d = escena0(c, b); ab = tr(b, 3.42, 4.1)
        if ab > 0:   # el lazo se abre y por dentro ya está la siguiente escena
            cc = d['P'].mean(0) * (1 - ab) + np.array([540, 1000]) * ab; P = cc + (d['P'] - d['P'].mean(0)) * np.array([1 + 5.2 * ab ** 2.2, 1 + 22 * ab ** 1.6]); c.save(); c.clipPath(camino(P), skia.ClipOp.kIntersect, True); escena1(c, b); c.restore(); d['P'] = P; d['w'] = 26 + 26 * ab
        if ab < 1: reata0(c, b, d)
    elif b < 7.5: escena1(c, b)
    elif b < 8.12: p = expo(tr(b, 7.5, 8.12)); en(-W * p, 0, escena1); en(W * (1 - p), 0, escena2)
    elif b < 11.98: escena2(c, b)
    elif b < 15.86: escena3(c, b)
    elif b < 19.5: escena4(c, b)
    elif b < 20.12: p = expo(tr(b, 19.5, 20.12)); en(W * p, 0, escena4); en(-W * (1 - p), 0, escena5)
    elif b < 23.55: escena5(c, b)
    elif b < 24.15: p = expo(tr(b, 23.55, 24.15)); en(0, -H * p, escena5); en(0, H * (1 - p), escena6)
    else: escena6(c, b)
    truena(c, b)
    def marca_(claro): l = logo(claro); c.save(); c.translate(80, 100); c.scale(l.k, l.k); c.drawImage(l.im, 0, 0, MIP, skia.Paint(ColorFilter=l.filtro) if l.filtro else None); c.restore()
    if 11.12 < b < 11.98: c.save(); c.clipPath(ULTIMA['g'], skia.ClipOp.kDifference, True); marca_(False); c.restore(); c.save(); c.clipPath(ULTIMA['g'], skia.ClipOp.kIntersect, True); marca_(True); c.restore()
    else: marca_(11.9 < b < 15.45)


def muestras(b):
    if b > 29.2: return 1
    return 6 if any(x <= b <= z for x, z in ((2.7, 4.2), (5.9, 8.2), (10.3, 12), (13.9, 17), (18.4, 20.2), (22.1, 25.6), (27.6, 28.6))) else 3


SUP = skia.Surface(W, H)
def imagen(f, n=None):
    c = SUP.getCanvas(); b = f / BEAT; n = n or muestras(b); ac = None
    for i in range(n):
        c.resetMatrix(); c.clear(CREMA); cuadro(c, max(b + (i / n - .5 + .5 / n) * .55 / BEAT, 0)); a = SUP.toarray(colorType=skia.kRGBA_8888_ColorType)[..., :3]
        if n == 1: return a.copy()
        ac = a.astype(np.uint16) if ac is None else ac + a
    return ((ac + n // 2) // n).astype(np.uint8)


if __name__ == '__main__':
    if sys.argv[1] == 'cuadros':
        from PIL import Image
        T = [float(v) for v in sys.argv[3:]]; k = float(os.environ.get('ESC', .33)); w, h = int(W * k), int(H * k); col = int(os.environ.get('COL', 6)); hoja = Image.new('RGB', (col * w, -(-len(T) // col) * h))
        for i, b in enumerate(T): hoja.paste(Image.fromarray(imagen(round(b * BEAT), 2)).resize((w, h), Image.LANCZOS), (i % col * w, i // col * h))
        hoja.save(sys.argv[2], quality=90)
    else:
        a, z = int(sys.argv[3]), min(int(sys.argv[4]), TOTAL)
        p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-vf', 'scale=out_color_matrix=bt709:out_range=tv,format=yuv420p', '-c:v', 'libx264', '-preset', 'medium', '-crf', '16', '-g', '60', '-threads', '1', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-color_range', 'tv', sys.argv[2]], stdin=subprocess.PIPE)
        for f in range(a, z): p.stdin.write(imagen(f).tobytes())
        p.stdin.close(); sys.exit(p.wait())
