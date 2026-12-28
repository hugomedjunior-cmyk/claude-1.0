"""Montaje del Kit Carnita Asada con las fotos reales del estante.
  montaje.py cuadros salida.jpg 0.0 1.2 3.9 ...      hoja con esos segundos
  montaje.py tramo salida.mp4 desde hasta            cuadros [desde, hasta) sin sonido
Variables: FOTOS, REC (recortes), R3D (cuadros 3D), MINIAM (skill disenador-miniam)."""
import functools, glob, json, math, os, subprocess, sys
import cv2, numpy as np
sys.path.insert(0, os.environ['MINIAM'] + '/scripts')
from motor import *

FOTOS, REC, R3D = os.environ['FOTOS'], os.environ['REC'], os.environ['R3D']
W, H, FPS = 1080, 1920, 30
CORTES = [0, 4.8, 6.6, 10.2, 12.6, 14.4, 17.4, 22.8]
VT, FRANJA = 700, 1690          # borde de arriba de la foto y franja roja del cierre
RB, CB = ROJO[::-1], CREMA[::-1]
cache = functools.lru_cache(None)


def tr(t, a, b): return lim((t - a) / (b - a))
def mez(a, b, p): return tuple(x + (y - x) * p for x, y in zip(a, b)) if isinstance(a, tuple) else a + (b - a) * p
def sua(t, a, b): return suave(tr(t, a, b))


# ---------- fotos ----------
@cache
def piramide(f):
    im = cv2.imread(f'{FOTOS}/{f}.jpg'); L = [im]
    for _ in range(3): L.append(cv2.pyrDown(L[-1]))
    return L


def pared(f, cx, cy, an, blur=0., osc=0., dx=0.):
    """Ventana con la foto: (cx, cy) al centro y 'an' pixeles de la foto a lo ancho. dx corre la foto (barrido)."""
    alto = H - VT; s = W / an; an_y = alto / s; cx = min(max(cx, an / 2), 3000 - an / 2); cy = min(max(cy, an_y / 2), 4000 - an_y / 2)
    n = min(3, max(0, int(math.floor(math.log2(max(1 / s, 1)))))); im = piramide(f)[n]; q = s * 2 ** n; e = 4 if blur > 5 else 1
    M = np.array([[q / e, 0, (W / 2 - cx * s + dx) / e], [0, q / e, (alto / 2 - cy * s) / e]], np.float64)
    v = cv2.warpAffine(im, M, (W // e, alto // e), flags=cv2.INTER_AREA if e > 1 else cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT_101)
    if e > 1: v = cv2.resize(cv2.GaussianBlur(v, (0, 0), blur / e), (W, alto), interpolation=cv2.INTER_CUBIC)
    elif blur > .4: v = cv2.GaussianBlur(v, (0, 0), blur)
    if osc: v = cv2.convertScaleAbs(v, alpha=1 - osc)
    return v, (lambda x, y: (W / 2 + (x - cx) * s + dx, VT + alto / 2 + (y - cy) * s)), s


@cache
def _marco():
    m = np.zeros((H - VT, W), np.uint8); cv2.rectangle(m, (0, 70), (W, H), 255, -1); cv2.rectangle(m, (70, 0), (W - 70, H), 255, -1)
    for x in (70, W - 71): cv2.circle(m, (x, 70), 70, 255, -1, cv2.LINE_AA)
    return m


def pega(cv, v, sube=0.):
    y = int(VT + sube)
    if y >= H: return
    m = cv2.merge([_marco()[:H - y]] * 3).astype(np.float32) / 255; cv[y:] = u8(cv[y:] * (1 - m) + v[:H - y] * m)


def barrido(v, px):
    px = int(abs(px)); return cv2.blur(v, (px | 1, 1)) if px > 3 else v


# ---------- recortes ----------
@cache
def recorte(n, lado=1500):
    m = cv2.imread(f'{REC}/{n}_masc.png', 0); f = FOTO_DE[n]
    if n == 'roja':   # fuera la salsera amarilla que asoma por detrás
        I = piramide(f)[0].astype(np.int16); am = ((I[..., 1] > .5 * I[..., 2]) & (I[..., 0] < .42 * I[..., 2]) & (I[..., 2] > 90) & (np.arange(4000)[:, None] > 1150)).astype(np.uint8) * 255; m = np.where(cv2.dilate(am, np.ones((9, 9), np.uint8)) > 0, 0, m).astype(np.uint8)
        q, lb, st, _ = cv2.connectedComponentsWithStats(m); m = np.where(lb == 1 + np.argmax(st[1:, 4]), 255, 0).astype(np.uint8); m = cv2.morphologyEx(m, cv2.MORPH_OPEN, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (21, 21))); q, _ = cv2.findContours(m, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE); cv2.drawContours(m, [max(q, key=len)], -1, 255, -1)
    ys, xs = np.where(m > 0); a = 14
    x0, y0, x1, y1 = max(xs.min() - a, 0), max(ys.min() - a, 0), min(xs.max() + a, 2999), min(ys.max() + a, 3999)
    m = m[y0:y1 + 1, x0:x1 + 1]; borde = cv2.copyMakeBorder(m, 1, 1, 1, 1, cv2.BORDER_REPLICATE)
    al = cv2.GaussianBlur(cv2.erode(borde, np.ones((5, 5), np.uint8)), (0, 0), 1.8)[1:-1, 1:-1]
    im = piramide(f)[0][y0:y1 + 1, x0:x1 + 1].astype(np.float32); im = np.clip((im - 128) * 1.07 + 134, 0, 255); c = u8(premult(np.dstack([im, al])))
    k = min(lado / max(c.shape[:2]), 1.); c = cv2.resize(c, None, fx=k, fy=k, interpolation=cv2.INTER_AREA) if k < 1 else c
    cs, _ = cv2.findContours(m, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE); con = max(cs, key=len)[:, 0].astype(np.float32)
    con = np.stack([np.convolve(np.pad(con[:, i], 9, 'wrap'), np.ones(19) / 19, 'valid') for i in (0, 1)], 1)
    cp = Capa(c); cp.k0 = k; cp.centro = ((x0 + x1) / 2, (y0 + y1) / 2); cp.contorno = con + [x0, y0]; return cp


FOTO_DE = dict(roja='163232', blanca='163232', amarilla='163232', cuchillos='163232', pinzas='163232', cepillo='163237', palillos='163235', encendedor='163235', kermato='163235', colador='163235')


def pinta3(cv, c, x, y, k=1., rot=0., yaw=0., pit=0., grueso=0, op=1.):
    """La capa como lámina con grosor, girada en 3D (yaw y pit en grados)."""
    r, a, b = np.radians([rot, yaw, pit]); F = 2400.
    P = np.array([[0, 0], [c.w, 0], [c.w, c.h], [0, c.h]], np.float64); q = (P - [c.ax, c.ay]) * k; q = q @ np.array([[np.cos(r), np.sin(r)], [-np.sin(r), np.cos(r)]])
    def pr(d):
        X, Y, Z = q[:, 0] * np.cos(a) + d * np.sin(a), q[:, 1] * np.cos(b) + d * np.sin(b), q[:, 0] * np.sin(a) * -1 + q[:, 1] * np.sin(b) + d * np.cos(a); f = F / (F + Z); return np.stack([x + X * f, y + Y * f], 1)
    pasos = max(1, int(abs(grueso) * max(abs(np.sin(a)), abs(np.sin(b)), .05) / 2.2)) if grueso else 0
    for j in range(pasos, -1, -1):
        p = pr(grueso * j / max(pasos, 1)) if grueso else pr(0); x0, y0 = np.floor(p.min(0)).astype(int) - 1; x1, y1 = np.ceil(p.max(0)).astype(int) + 2
        x0, y0, x1, y1 = max(x0, 0), max(y0, 0), min(x1, cv.shape[1]), min(y1, cv.shape[0])
        if x1 <= x0 or y1 <= y0: continue
        M = cv2.getPerspectiveTransform(P.astype(np.float32), (p - [x0, y0]).astype(np.float32)); d = cv2.warpPerspective(c.i, M, (x1 - x0, y1 - y0), flags=cv2.INTER_AREA if k < .5 else cv2.INTER_LINEAR)
        if j: d[..., :3] = cv2.convertScaleAbs(d[..., :3], alpha=.42)
        if op < 1: d = cv2.convertScaleAbs(d, alpha=op)
        R = cv[y0:y1, x0:x1]; cv[y0:y1, x0:x1] = cv2.add(cv2.multiply(R, cv2.merge([255 - d[..., 3]] * 3), scale=1 / 255), d[..., :3])


@cache
def _sombra(n, a=.5, bl=30):
    c = recorte(n, 700) if n in FOTO_DE else CAPAS[n](); q, _ = sombra_silueta(c.i, bl, a); s = Capa(q); s.k0 = c.k0; return s


def sale(cv, n, de, a, p, yaw=0., pit=0., grueso=30, sombra=1., arco=90):
    """Lleva el producto de su lugar en la foto (x, y, escala, giro) a su pose de héroe."""
    c = recorte(n); q = rebote(p, 1.3) if p < 1 else 1.; x, y, k, r = mez(de, a, q); y -= arco * math.sin(math.pi * lim(p)); s = _sombra(n); z = lim(p)
    pinta(cv, s, x + 26 * z + yaw * .5, y + 46 * z, k * c.k0 ** -1 * c.k0 / s.k0 * 1., r, sombra * z)
    pinta3(cv, c, x, y, k / c.k0, r, yaw * z, pit * z, grueso)


def trazo(cv, pts, p, g=9, color=RB, orilla=True, cierra=False):
    n = max(2, int(len(pts) * lim(p)))
    if p <= 0: return
    P = [np.round(np.asarray(pts[:n]) * 8).astype(np.int32)]
    if orilla: cv2.polylines(cv, P, cierra and p >= 1, (255, 255, 255), g + 8, cv2.LINE_AA, 3)
    cv2.polylines(cv, P, cierra and p >= 1, color, g, cv2.LINE_AA, 3)


def contorno(cv, n, a, p):
    c = recorte(n).contorno; i = np.argmin(c[:, 1] + c[:, 0] * .3); c = np.roll(c, -i, 0)[::3]; trazo(cv, np.stack(a(c[:, 0], c[:, 1]), 1), p, 10, cierra=True)


# ---------- texto ----------
@cache
def titular(a, b, maxb=300, maxa=165, arriba=288):
    r1 = renglon(a, NEGRO, arriba, 930, maxa); tm = ajusta(b, 930, maxb); f = lambda: renglon(b, ROJO, r1['base'] + 34 + max(acento_extra(b, tm) - 8, 0), tam=tm); r2 = f()
    while r2['base'] > 668: tm -= 4; r2 = f()
    return r1, r2


def escribe(cv, a, b, ta, tb, t, sal=99., **k):
    r1, r2 = titular(a, b, **k); o = 1 - tr(t, sal, sal + .10); dy = -70 * tr(t, sal, sal + .12) ** 2
    p = tr(t, ta, ta + .22)
    if p > 0: pinta(cv, r1['capa'], W / 2, r1['y'] + 80 * (1 - frena(p)) + dy, 1, 0, lim(p * 2.5) * o)
    p = tr(t, tb, tb + .30)
    if p > 0: pinta(cv, r2['capa'], W / 2, r2['y'] + dy, .45 + .55 * rebote(p, 2.4), 0, lim(p * 4) * o)


# ---------- escenografía ----------
@cache
def _mesa(y0):
    h = H - y0; g = np.linspace(0, 1, h)[:, None, None] ** .7; m = np.array([206, 222, 234], np.float32) * (1 - g) + np.array(CB, np.float32) * g; m = np.repeat(m, W, 1)
    m[:7] = RB; m[7:60] *= 1 - .10 * np.linspace(1, 0, 53)[:, None, None]; return u8(m)


def mesa(cv, y0=1500, p=1.):
    y = int(round(H + (y0 - H) * (rebote(p, .9) if p < 1 else 1)))
    if y < H: s = cv[max(y - 40, 0):y]; s[:] = u8(s * (1 - .35 * np.linspace(0, 1, len(s))[:, None, None] ** 2)); cv[y:] = _mesa(y0)[:H - y] if H - y <= H - y0 else cv2.resize(_mesa(y0), (W, H - y))


def piso_s(cv, x, y, w, op=.5, h=None):
    pinta(cv, _ps(int(w) // 20 * 20, int(h or w * .16) // 6 * 6), x, y, 1, 0, op)


@cache
def _ps(w, h): return sombra_piso(max(w, 20), max(h, 6), .8, 18)


def sombras3d(cv, ruta, dx, dy, k=1.):
    for s in json.load(open(ruta)):
        p = (np.array(s['p']) - [W / 2, H / 2]) * k + [W / 2 + dx, H / 2 + dy]; b = int(s['bl'] * 2.2); x0, y0 = np.floor(p.min(0)).astype(int) - 3 * b; x1, y1 = np.ceil(p.max(0)).astype(int) + 3 * b
        m = np.zeros((y1 - y0, x1 - x0), np.uint8); cv2.fillPoly(m, [np.round(p - [x0, y0]).astype(np.int32)], 255, cv2.LINE_AA); m = cv2.GaussianBlur(m, (0, 0), s['bl']).astype(np.float32) / 255 * s['op']
        a0, b0, a1, b1 = max(x0, 0), max(y0, 0), min(x1, W), min(y1, H)
        if a1 > a0 and b1 > b0: R = cv[b0:b1, a0:a1]; M = m[b0 - y0:b1 - y0, a0 - x0:a1 - x0, None]; R[:] = u8(R * (1 - M) + np.array([44, 26, 18]) * M)


@functools.lru_cache(4)
def _c3(e, i, k=1.):
    a = abre(f'{R3D}/{e}/{e}_{i:03d}.png'); a = u8(premult(a)); return Capa(cv2.resize(a, (int(W * k), int(H * k)), interpolation=cv2.INTER_CUBIC if a.shape[1] < W * k else cv2.INTER_AREA))


def cuadro3d(cv, e, i, dx, dy, k=1.):
    n = len(glob.glob(f'{R3D}/{e}/{e}_*.json')); i = min(max(i, 0), n - 1); sombras3d(cv, f'{R3D}/{e}/{e}_{i:03d}.json', dx, dy, k); pinta(cv, _c3(e, i), W / 2 + dx, H / 2 + dy, k)


# ---------- salseras: sólido de revolución con la foto como piel ----------
@cache
def botella(n, alto=1060, incl=.3):
    c = recorte(n, 1800); a = c.i; ang = 0.
    for _ in range(4):   # endereza el eje
        L = int(math.hypot(*a.shape[:2])) + 20; M = cv2.getRotationMatrix2D((c.w / 2, c.h / 2), ang, 1); M[:, 2] += [L / 2 - c.w / 2, L / 2 - c.h / 2]; b = cv2.warpAffine(c.i, M, (L, L), flags=cv2.INTER_AREA)
        m = cv2.morphologyEx((b[..., 3] > 128).astype(np.uint8), cv2.MORPH_OPEN, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (45, 45))); ys = np.where(m.any(1))[0]; y0, y1 = ys[0], ys[-1]
        iz = m.argmax(1).astype(float); de = L - 1 - m[:, ::-1].argmax(1).astype(float); f = np.arange(int(y0 + .22 * (y1 - y0)), int(y0 + .82 * (y1 - y0))); pend = np.polyfit(f, (iz + de)[f] / 2, 1)[0]; ang -= math.degrees(math.atan(pend))
    al = b[..., 3]; yy = np.where(al.max(1) > 20)[0]; xx = np.where(al.max(0) > 20)[0]; b = b[yy[0]:yy[-1] + 1, xx[0]:xx[-1] + 1]; k = alto / b.shape[0]; b = cv2.resize(b, None, fx=k, fy=k, interpolation=cv2.INTER_AREA)
    m = cv2.morphologyEx((b[..., 3] > 128).astype(np.uint8), cv2.MORPH_OPEN, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (25, 25))); h, w = m.shape; ys = np.where(m.any(1))[0]
    iz, de = m.argmax(1).astype(float), w - 1 - m[:, ::-1].argmax(1).astype(float); v = np.arange(h); iz, de = np.interp(v, ys, iz[ys]), np.interp(v, ys, de[ys]); ce, ra = (iz + de) / 2, np.maximum((de - iz) / 2, 3)
    g = np.hanning(63); g /= g.sum(); z = np.clip((v - .24 * h) / 40, 0, 1); ce, ra = (x * (1 - z) + np.convolve(np.pad(x, 31, 'edge'), g, 'valid') * z for x in (ce, ra)); rb = ra[int(h * .55):].max(); fin = int(ys[-1] - incl * rb); ce[fin:], ra[fin:] = ce[fin - 1], np.minimum(ra[fin:], rb)
    X, Y = np.meshgrid(np.arange(w, dtype=np.float32), np.arange(h, dtype=np.float32)); N = (X - ce[:, None]) / ra[:, None]
    f = b[..., :3].astype(np.int16); et = cv2.dilate(((f[..., 1] > .5 * f[..., 2]) & (f[..., 0] < .55 * f[..., 2]) & (f[..., 2] > 110)).astype(np.uint8) * 255, np.ones((15, 15), np.uint8)); et = cv2.bitwise_and(et, cv2.erode((b[..., 3] > 250).astype(np.uint8) * 255, np.ones((41, 41), np.uint8), borderValue=0)); liso = b.copy(); liso[..., :3] = cv2.inpaint(b[..., :3], et, 5, cv2.INPAINT_TELEA)   # sin etiqueta, para las orillas
    return dict(i=b, liso=liso, w=w, h=h, c=ce, r=ra, ini=int(ys[0]), fin=fin, e=np.interp(v, [ys[0], fin], [.10, incl]), X=X, Y=Y, N=N.astype(np.float32), rb=rb, ang=ang, cap=c, inclina=incl)


def P(b, s, th): return np.stack([b['c'][s] + b['r'][s] * np.sin(th), s - b['e'][s] * b['r'][s] * np.cos(th)], -1)


def gira(b, phi):
    """La piel (la foto) camina alrededor del eje; la silueta no cambia porque es un cuerpo de revolución."""
    th = np.arcsin(np.clip(b['N'], -1, 1)); sx = b['c'][:, None].astype(np.float32) + b['r'][:, None].astype(np.float32) * np.sin(np.clip(th - phi, -1.36, 1.36)); fuera = np.abs(b['N']) > 1; sx = np.where(fuera, b['X'], sx).astype(np.float32)
    im = cv2.remap(b['i'], sx, b['Y'], cv2.INTER_LINEAR); al = b['i'][..., 3:].astype(np.float32); ia = np.maximum(im[..., 3:].astype(np.float32), 1); w = np.clip((np.abs(th - phi) - .95) / .38, 0, 1); w = np.where(fuera, 1, w * w * (3 - 2 * w))[..., None]; q = np.dstack([im[..., :3] * (al / ia) * (1 - w) + b['liso'][..., :3] * w, al]); return Capa(u8(np.minimum(q, 255)), b['w'] / 2, b['h'] / 2)


def barre(b, u, M=70):
    """La mitad del perfil gira 360 grados y va dejando la botella."""
    h, w = b['h'], b['w']; out = np.zeros((h + 2 * M, w + 2 * M, 4), np.uint8); S = np.arange(b['ini'], b['fin'], 4); fi = math.pi / 2 + 2 * math.pi * lim(u); O = np.array([M, M]); f = b['i'].astype(np.float32)
    def masc(p): m = np.zeros((h, w), np.uint8); cv2.fillPoly(m, [np.round(p * 8).astype(np.int32)], 255, cv2.LINE_AA, 3); return m[..., None].astype(np.float32) / 255
    def tira(a0, a1): A = np.linspace(a0, a1, 40); return np.concatenate([P(b, S, a0), P(b, np.full(40, S[-1]), A), P(b, S[::-1], a1), P(b, np.full(40, S[0]), A[::-1])])
    q = np.zeros((h, w, 4), np.float32)
    def sobre(g, m): nonlocal q; g = g * m; q = q * (1 - g[..., 3:] / 255) + g
    adentro = f.copy(); adentro[..., :3] = adentro[..., :3] * .45 + np.array(RB) * .12 * f[..., 3:] / 255
    if u > 0: sobre(adentro, masc(tira(math.pi / 2, min(fi, 1.5 * math.pi))))
    A = np.linspace(math.pi / 2, fi, 60); cen = np.array([[b['c'][S[-1]], S[-1]]]); u > 0 and sobre(f, masc(np.concatenate([cen, P(b, np.full(60, S[-1]), A)])))
    if fi > 1.5 * math.pi: sobre(f, masc(tira(1.5 * math.pi, fi)))
    if u > .93: z = (u - .93) / .07; q = q * (1 - z) + f * z
    out[M:M + h, M:M + w] = u8(q); L = P(b, S, fi) + O; v = np.zeros((*out.shape[:2], 3), np.uint8); a = v.copy()
    eje = [(b['c'][S[0]] + M, S[0] - 60 + M), (b['c'][S[-1]] + M, S[-1] + 40 + M)]
    def raya(p, g, c): p = [np.round(np.asarray(p) * 8).astype(np.int32)]; cv2.polylines(v, p, False, c, g, cv2.LINE_AA, 3); cv2.polylines(a, p, False, (255,) * 3, g, cv2.LINE_AA, 3)
    if u < 1:
        for j in np.arange(0, 1, .06): p0, p1 = np.array(eje[0]), np.array(eje[1]); raya([p0 + (p1 - p0) * j, p0 + (p1 - p0) * (j + .034)], 5, (255, 255, 255))
        cie = np.concatenate([[[b['c'][S[0]] + M, S[0] + M]], L, [[b['c'][S[-1]] + M, S[-1] + M]]]); raya(cie, 17, (255, 255, 255)); raya(cie, 9, RB)
    k = a[..., :1].astype(np.float32) / 255 * (1 - lim((u - .9) / .1)); o = out.astype(np.float32); out = u8(o * (1 - k) + np.dstack([v, a[..., :1]]).astype(np.float32) * k); return Capa(out, w / 2 + M, h / 2 + M)


# ---------- hielo y frío ----------
@cache
def cubo(i, lado):
    a = abre(f'{R3D}/cubos/cubos_{i:03d}.png').astype(np.float32); ys, xs = np.where(a[..., 3] > 8); a = a[ys.min():ys.max() + 1, xs.min():xs.max() + 1]; k = lado / max(a.shape[:2]); a = cv2.resize(a, None, fx=k, fy=k, interpolation=cv2.INTER_AREA)
    l = a[..., :3].mean(2) / 255; n = np.clip((l - .72) / .27, 0, 1); h, w = l.shape; r = np.random.default_rng(i); g = cv2.GaussianBlur(r.random((h, w)).astype(np.float32), (0, 0), lado / 11); g = (g - g.min()) / max(np.ptp(g), 1e-6)
    y, x = np.mgrid[0:h, 0:w]; cen = np.clip(1.15 - 2.1 * np.hypot(x / w - .5, y / h - .5), 0, 1); c = np.array([214, 186, 150]) * (1 - n[..., None]) + np.array([255, 252, 246]) * n[..., None]; c = c * (.90 + .20 * g[..., None]) + 34 * (cen * g)[..., None]
    al = a[..., 3] * np.clip(.62 + .5 * n ** 2 + .12 * g, 0, .97); return Capa(u8(premult(np.dstack([np.clip(c, 0, 255), al]))))


CUBOS = [(i % 7, x, y, l, ro) for i, (x, y, l, ro) in enumerate([(70, 1600, 210, 8), (235, 1590, 190, -20), (415, 1605, 180, 30), (600, 1590, 200, -8), (790, 1600, 190, 24), (960, 1592, 215, -14), (1070, 1620, 190, 10),
          (10, 1636, 225, -26), (160, 1652, 205, 15), (325, 1640, 215, -9), (495, 1656, 200, 33), (665, 1642, 215, -18), (840, 1652, 210, 12), (1010, 1640, 225, -30), (85, 1782, 250, 20), (280, 1790, 250, -12), (475, 1780, 255, 8), (670, 1792, 250, -25), (865, 1784, 250, 18), (1050, 1790, 245, -6),
          (0, 1908, 250, 14), (190, 1915, 255, -16), (390, 1908, 250, 26), (585, 1916, 255, -4), (780, 1910, 250, -28), (975, 1914, 255, 9)])]


@cache
def _ruido():
    r = np.random.default_rng(7); n = np.tile(r.random((512, 256)).astype(np.float32), (3, 3)); T = lambda g: (lambda z: (z - z.min()) / np.ptp(z))(cv2.GaussianBlur(n, (0, 0), g)[512:1024, 256:512]); return T(16) * .64 + T(8) * .36, T(23)


def vaho(cv, t, cy, ry, a):
    n1, n2 = _ruido(); gx, gy = np.meshgrid(np.arange(270, dtype=np.float32), np.arange(480, dtype=np.float32)); f = np.float32; K = dict(interpolation=cv2.INTER_LINEAR, borderMode=cv2.BORDER_WRAP); wx = 9 * np.sin(gy / 33 + t * 1.6)
    z = np.clip((cv2.remap(n1, f((gx * .8 + wx + t * 20) % 256), f((gy * .9 - t * 30) % 512), **K) * .6 + cv2.remap(n2, f((gx * .7 - wx - t * 14) % 256), f((gy * .6 - t * 20) % 512), **K) * .5 - .42) / .36, 0, 1)
    m = np.clip(1 - np.abs(gy * 4 - cy) / ry, 0, 1); q = u8(cv2.resize(z * suave(m) * a * 255, (W, H))); cv[:] = cv2.add(cv2.multiply(cv, cv2.merge([255 - q] * 3), scale=1 / 255), cv2.merge([q] * 3))


def _papas():
    c = Capa(producto(RAIZ / 'assets/productos/papas-sr-papa.webp', dict(desde=0, hasta=.32), 1100)); c.k0 = 1.; return c
CAPAS = dict(papas=cache(_papas))


# ---------- escenas (t local) ----------
def e1(cv, t):
    if t < 2.1:      # carne asada: asador 3D frente a tu estante
        v, _, _ = pared('163235', 1500, 1900, 2500 - 160 * t, 15, .10); pega(cv, v); mesa(cv, 1500); cuadro3d(cv, 'g1', int(t * FPS) + 15, 0, 330, .90 + .03 * t); z = 1 + .05 * math.sin(math.pi * tr(t, 1.05, 1.35))
        r1, r2 = titular('¿VAS A ARMAR', 'LA CARNE ASADA?'); pinta(cv, r1['capa'], W / 2, r1['y']); pinta(cv, r2['capa'], W / 2, r2['y'], z)
    elif t < 3.3:    # botanas
        u = t - 2.1; v, _, _ = pared('163248', 1350 - 60 * u, 1300, 2300 - 200 * u, 13 * tr(u, 0, .35), .12); pega(cv, v); mesa(cv, 1500); p = tr(u, -.05, .33); r = rebote(p, 1.5); c = CAPAS['papas'](); y = 1235 + 900 * (1 - r)
        piso_s(cv, 540, 1672, 640, .85); pinta(cv, _sombra('papas'), 570, y + 36, .84, -5, .8); pinta3(cv, c, 540, y, .84, -5 + 9 * (1 - r), 15 * math.sin(2.6 * u + .4), 0, 34); escribe(cv, '¿O LAS', 'BOTANAS?', .0, .06, u)
    else:            # faltan los accesorios: se caen del estante y dejan el hueco
        u = t - 3.3; v, a, s = pared('163232', 1500, 1690, 2990 - 60 * u); base = cv.copy(); pega(cv, v); caen = []
        for j, n in enumerate(('roja', 'cuchillos', 'blanca', 'amarilla', 'pinzas')):
            d = u - .12 - .13 * j; c = recorte(n); q = np.stack(a(*c.contorno.T), 1)
            if d > 0:
                I = [np.round(q * 8).astype(np.int32)]; cv2.fillPoly(cv, I, CB, cv2.LINE_AA, 3); L = np.linalg.norm(np.diff(q, axis=0), axis=1).cumsum(); fase = 26 * u
                for x in np.arange(-(fase % 34), L[-1], 34): i, k = np.searchsorted(L, [max(x, 0), max(x + 20, 0)]); k > i + 1 and cv2.polylines(cv, [I[0][i:k]], False, RB, 6, cv2.LINE_AA, 3)
                w = q[:, 0].max() - max(q[:, 0].min(), 0)
                if n != 'pinzas': f = capa_texto('?', fuente('titular', int(min(w * .95, 230))), ROJO); pinta(cv, f, (max(q[:, 0].min(), 0) + q[:, 0].max()) / 2, min(q[:, 1].mean(), 1800), rebote(tr(d, .05, .35), 2.2), 8 * math.sin(7 * u + j))
            if d < .9: caen.append((n, c, a(*c.centro), max(d, 0), j))
        for n, c, (x, y), d, j in caen:
            if d > 0: pinta(cv, _sombra(n), x + 20, y + 30 + 1900 * d * d, s / _sombra(n).k0, 0, .8)
            pinta3(cv, c, x + (-1) ** j * 60 * d, y - 60 * math.sin(math.pi * min(d * 4, 1)) + 1900 * d * d, s / c.k0 * (1 + .3 * d), (-1) ** j * 50 * d, 0, 0, 0)
        escribe(cv, '¿Y TE FALTAN', 'LOS ACCESORIOS?', .0, .50, u)


def e2(cv, t):
    k = tr(t, 1.62, 1.8); cuadro3d(cv, 's2', int(t * FPS), 0, 250, 1.0 + .03 * t); escribe(cv, 'NO DES VUELTAS', 'HASTA EL SÚPER', .30, 1.02, t, maxa=215)


def e3(cv, t):
    """Aquí en la tienda: la cámara recorre el estante real y salen los cuchillos."""
    ab = frena(tr(t, -.02, .34)); p = sua(t, .55, 1.75); cx, cy, an = mez((1650, 1700, 2700), (560, 3180, 1180), p); h = tr(t, 2.10, 2.55); an *= 1 + .16 * suave(h)
    v, a, s = pared('163232', cx, cy, an, 15 * h, .22 * h); pega(cv, v, 1220 * (1 - ab))
    if t < 2.12: contorno(cv, 'cuchillos', a, tr(t, 1.45, 2.05)); escribe(cv, 'AQUÍ EN', 'LA TIENDA', .12, .30, t, 2.02)
    if h > 0:
        q = tr(t, 2.10, 2.52); ab = rebote(tr(t, 2.72, 3.08), 1.5); c = recorte('cuchillos'); x, y = a(*c.centro); f = 6 * math.sin(2.4 * (t - 2.1)); K = .80
        for sg in (-1, 1):
            if ab > 0: r = math.radians(15 * sg * ab); R = 690; pinta(cv, _sombra('cuchillos'), 550 + (150 * sg * ab + R * math.sin(r) * .55), 1270 + R * (1 - math.cos(r)) + 40, K * .92 / _sombra('cuchillos').k0, 15 * sg * ab, .8 * lim(ab)); pinta3(cv, c, 540 + (150 * sg * ab + R * math.sin(r) * .55), 1255 + R * (1 - math.cos(r)), K * .92 / c.k0, 15 * sg * ab, f + 10 * sg, 0, 30)
        sale(cv, 'cuchillos', (x, y, s, 0.), (540., 1190., K, 0.), q, 14 * math.sin(2.4 * (t - 2.1)), 0, 34); mesa(cv, 1600, tr(t, 1.98, 2.24)); escribe(cv, 'CUCHILLOS', 'DE SIERRA', 2.22, 2.70, t, maxa=210)


def e4(cv, t):
    """El cepillo real talla la parrilla 3D."""
    b = 1 - frena(tr(t, 0, .26)); h = tr(t, .34, .72)
    if b > .02:
        v2, _, _ = pared('163232', 560, 3180, 1370, 15, .22, -1080 * (1 - b)); v, a, s = pared('163237', 1850, 2150, 1500, 0, 0, 1080 * b); x = int(W * b); v = v.copy(); v[:, :x] = v2[:, :x]; v = barrido(v, 170 * b)
    else: v, a, s = pared('163237', 1850, 2150, 1500 + 200 * h, 15 * h, .22 * h)
    pega(cv, v); t < .40 and contorno(cv, 'cepillo', a, tr(t, .10, .36))
    if h <= 0: return escribe(cv, 'CUCHILLOS', 'DE SIERRA', -1, -1, t, .0, maxa=210)
    g = rebote(tr(t, .78, 1.12), 1.1); q = tr(t, 1.16, 2.02); lado = mez(150., 960., q); K = 1.12
    if g > 0:
        dy = 590 + 900 * (1 - g); suc, lim_ = _c3('par', 0), _c3('par', 1); sombras3d(cv, f'{R3D}/par/par_000.json', 0, dy, K); pinta(cv, suc, W / 2, H / 2 + dy, K)
        if q > 0:
            x = lado + 40; m = np.clip((x + 26 * np.sin(np.arange(H) / 41.) [:, None] - np.arange(W)[None]) / 26, 0, 1).astype(np.float32)
            if q >= 1: m[:] = 1
            z = cv.copy(); pinta(z, lim_, W / 2, H / 2 + dy, K); cv[:] = u8(cv * (1 - m[..., None]) + z * m[..., None])
    c = recorte('cepillo'); x, y = a(*c.centro); de = (x, y, s, 0.); baja = sua(t, 1.0, 1.18); sube = sua(t, 2.04, 2.28); tal = math.sin(q * 5 * 2 * math.pi)
    hero = (560., 1240., .86, 8.); tall = (lado + 10., 1395. + 105 * tal, .74, 22. + 5 * tal); fin = (600., 1210., .84, 12.)
    pos = mez(mez(hero, tall, baja), fin, sube); sale(cv, 'cepillo', de, pos, tr(t, .34, .70), 16 * math.sin(2.8 * t) * (1 - baja * (1 - sube)), 0, 38, .9)
    if 0 < q < 1:   # tizne que salta
        r = np.random.default_rng(5)
        for j in range(46):
            n0 = r.random(); d = q - n0; a0, v0 = r.uniform(-2.7, -.4), r.uniform(260, 700)
            if 0 < d < .4: T = d * .86; cv2.circle(cv, (int(mez(150., 960., n0) + 40 + math.cos(a0) * v0 * T), int(1560 + math.sin(a0) * v0 * T + 1500 * T * T)), int(r.integers(3, 9)), (24, 24, 26), -1, cv2.LINE_AA)
    escribe(cv, 'CEPILLO', 'PARA LA PARRILLA', .14, 1.0, t, maxa=215)


def e5(cv, t):
    """Las salseras: el perfil gira 360 grados y la foto se vuelve su piel."""
    b0 = 1 - frena(tr(t, 0, .24)); h = tr(t, .16, .5)
    if b0 > .02:
        v2, _, _ = pared('163237', 1850, 2150, 1700, 15, .22, -1080 * (1 - b0)); v, a, s = pared('163232', 1500, 1900, 2500, 0, 0, 1080 * b0); x = int(W * b0); v = v.copy(); v[:, :x] = v2[:, :x]; v = barrido(v, 170 * b0)
    else: v, a, s = pared('163232', 1500, 1900, 2500 + 160 * h, 16 * h, .24 * h)
    pega(cv, v); mesa(cv, 1600, tr(t, .10, .42))
    for n, x, y, t0, fase, alto, inc in (('blanca', 770, 1185, .30, -1, 1000, .20), ('roja', 300, 1180, .16, 1, 960, .34)):
        b = botella(n, 1060, inc); u = tr(t, t0 + .10, t0 + .78); K = alto / 1060
        if t < t0: continue
        j = math.sin(math.pi * tr(t, t0 + .80, t0 + 1.10)); y -= 70 * j; piso_s(cv, x, 1690, 330 - 80 * j, .8 * lim(u * 2))
        if u < 1: e = barre(b, u); pinta(cv, e, x, y, K * (.9 + .1 * lim((t - t0) / .1)), 5 * fase, lim((t - t0) / .08))
        else: z = t - t0 - .78; e = gira(b, fase * (.48 * math.sin(3.2 * z))); pinta(cv, e, x, y, K, 5 * fase)
    escribe(cv, 'LAS', 'SALSERAS', .12, .38, t)


def e6(cv, t):
    """Y abajo, los Kermato: la cámara baja, salen y les cae el hielo."""
    p = sua(t, .02, .60); b0 = 1 - frena(tr(t, 0, .2)); h = tr(t, .66, 1.05); v, a, s = pared('163235', *mez((1800, 1500), (1980, 3200), p), mez(2100, 1400, p) * (1 + .12 * h), 15 * h, .2 * h)
    if .02 < p < .98: d = int(34 * math.sin(math.pi * p)); v = cv2.blur(v, (1, d | 1))
    pega(cv, v); .4 < t < .7 and contorno(cv, 'kermato', a, tr(t, .42, .66)); f = tr(t, 1.30, 1.55)
    if h > 0:
        c = recorte('kermato'); x, y = a(*c.centro); fl = 6 * math.sin(2.1 * (t - .66))
        if f > 0: cv[VT:] = u8(cv[VT:] * (1 - .16 * f) + np.array([240, 214, 176]) * .16 * f)
        for n, (i, X, Y, l, ro) in enumerate(CUBOS[:7]): hielo_cae(cv, t, n, i, X, Y - 70, l, ro)
        sale(cv, 'kermato', (x, y, s, 0.), (540., 1318., .93, 0.), tr(t, .66, 1.05), fl, 0, 26, .9, 0); mesa(cv, 1552, tr(t, .60, .86))
        for n, (i, X, Y, l, ro) in enumerate(CUBOS[7:]): hielo_cae(cv, t, n + 3, i, X, Y, l, ro)
        if f > 0: vaho(cv, t, 1560, 420, .42 * f)
    escribe(cv, 'Y HASTA EL', 'KERMATO', .10, .64, t, 1.13); escribe(cv, 'KERMATO', 'BIEN FRÍO', 1.24, 1.34, t, maxa=215)


def hielo_cae(cv, t, n, i, X, Y, l, ro):
    d = t - 1.02 - .035 * n; p = tr(d, 0, .34)
    if p > 0: bo = 16 * math.exp(-9 * max(d - .34, 0)) * abs(math.sin(16 * max(d - .34, 0))); pinta(cv, cubo(i, l), X, Y - 1250 * (1 - p * p) - bo, 1, ro + 60 * (1 - p), 1)


@cache
def _cierre():
    L = [('TU CARNE ASADA', NEGRO), ('EN 1 SOLA VUELTA', ROJO)]; tm = min(ajusta(t, 930, 262) for t, _ in L); y0 = 300; R = []
    for t, c in L: r = renglon(t, c, y0, tam=tm); R.append(r); y0 = r['base'] + 26
    C = lambda n: Capa(cv2.imread(str(MARCA / n), -1), 0, 0); cf, cb, cs = C('canasta-frente.png'), C('canasta-fondo.png'), C('canasta-sombra.png'); A = 1150; sil = np.zeros((cf.h + A, cf.w, 4), np.uint8); sil[:A + 297] = 255; sil[A + 297:] = cv2.imread(str(MARCA / 'canasta-silueta.png'), 0)[297:, :, None]; sil[A + 649:] = 0
    pie = [(capa_texto(TELEFONO, fuente('texto', 62), BLANCO, 8), 72), (capa_texto(DIRECCION, fuente('texto', 37, 700), BLANCO, 8), 136), (capa_texto(HORARIO, fuente('texto', 37, 700), BLANCO, 8), 185)]
    return dict(R=R, by=R[-1]['base'] + 100, bo=pildora('Manda tu lista      ', 50, ROJO, px=48, alto=106), fl=flecha(), pie=pie, cf=cf, cb=cb, cs=cs, A=A, sil=sil, piso=sombra_piso(760, 40, .5, 14))


# (recorte, x en la canasta, y de arriba, ancho, giro) de atrás hacia adelante; la canasta mide 1136 de ancho
KIT = [('cuchillos', 300, -150, 205, -9, 0.), ('cepillo', 862, -165, 150, 11, 180.), ('roja', 455, -192, 235, -3, 0.), ('blanca', 690, -188, 225, 4, 0.), ('kermato', 572, 74, 690, 0, 0.)]


def e7(cv, t):
    e = _cierre(); u = t; esc = rebote(tr(t, -.05, .25), 1.1)
    for j, r in enumerate(e['R']): p = tr(u, .06 + .24 * j, .06 + .24 * j + .28); p > 0 and pinta(cv, r['capa'], W / 2, r['y'], .5 + .5 * rebote(p, 2.2), 0, lim(p * 4))
    b = tr(u, .10, .38)
    if b > 0: o = math.sin(2 * math.pi * max(u - .5, 0) / .6); k = (.5 + .5 * rebote(b, 2)) * (1 + .035 * o); pinta(cv, e['bo'], W / 2, e['by'], k); pinta(cv, e['fl'], W / 2 + (e['bo'].w / 2 - 76 + 6 * o) * k, e['by'], k)
    y = int(FRANJA + (H - FRANJA + 20) * (1 - flujo(tr(u, .0, .5))))
    if y < H:
        cv[y:] = RB
        for c, dy in e['pie']: pinta(cv, c, W / 2, y + dy)
    A = e['A']; c = np.zeros((e['cf'].h + A, e['cf'].w, 4), np.uint8); encima(c, e['cb'], 0, A)
    for j, (n, x, y, an, g, vol) in enumerate(KIT):
        z = tr(u, .30 + .17 * j, .74 + .17 * j); d = u - (.74 + .17 * j); q = recorte(n, 900); bot = botella(n, 1060, .2 if n == 'blanca' else .34) if n in ('roja', 'blanca') else None; bal = 1.6 * math.exp(-5 * max(d, 0)) * math.sin(14 * max(d, 0)) + 1.3 * math.sin(1.9 * u + 1.3 * j) * lim(d); cae = 640 * (1 - rebote(z, 1.3)) - 30 * abs(math.sin(math.pi * tr(u, 3.20 + .07 * j, 3.55 + .07 * j)))
        if z <= 0: continue
        if bot: m = gira(bot, .40 * math.sin(1.7 * u + j)); encima(c, Capa(m.i, m.w / 2, 0), x, A + y + cae, an / m.w, g + bal)
        elif vol: encima(c, Capa(q.i, q.w / 2, q.h), x, A + y + cae, an / q.w, g + bal + 180)
        else: encima(c, Capa(q.i, q.w / 2, 0), x, A + y + cae, an / q.w, g + bal)
    encima(c, e['cs'], 0, A); c[:] = cv2.multiply(c, e['sil'], scale=1 / 255); encima(c, e['cf'], 0, A); k = min(1.08, (FRANJA + 14 - (e['by'] + 53) - 22) / 705)
    ent = 1 - frena(tr(u, 0, .32)); pinta(cv, e['piso'], W / 2 + 1100 * ent, FRANJA + 10); pinta(cv, Capa(c, 0, 0), W / 2 - 568 * k + 1100 * ent, FRANJA + 14 - (672 + A) * k, k)


ESC = [e1, e2, e3, e4, e5, e6, e7]


@cache
def _base():
    g = np.random.default_rng(1).normal(0, 1.1, (H, W, 1)); y, x = np.mgrid[0:H, 0:W]; r = np.clip(1 - np.hypot((x - 540) / 900, (y - 1100) / 1100), 0, 1)[..., None]; return u8(np.array(CB, np.float32) + g + 6 * r)


@cache
def _logo(): return logo()


def cuadro(t):
    i = max(j for j in range(7) if CORTES[j] <= t + 1e-6); cv = _base().copy(); ESC[i](cv, t - CORTES[i]); pinta(cv, _logo(), 80, 100); return cv


if __name__ == '__main__':
    if sys.argv[1] == 'cuadros':
        T = [float(x) for x in sys.argv[3:]]; r = []
        for t in T: c = cv2.resize(cuadro(t), (432, 768), interpolation=cv2.INTER_AREA); cv2.putText(c, f'{t:.2f}', (6, 760), 0, .7, (0, 0, 0), 4); cv2.putText(c, f'{t:.2f}', (6, 760), 0, .7, (255, 255, 255), 2); r.append(c)
        n = 6; f = [np.hstack(r[i:i + n] + [np.full((768, 432, 3), 255, np.uint8)] * (n - len(r[i:i + n]))) for i in range(0, len(r), n)]; cv2.imwrite(sys.argv[2], np.vstack(f), [1, 88])
    else:
        a, b = int(sys.argv[3]), int(sys.argv[4]); p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-preset', 'medium', '-crf', '19', '-pix_fmt', 'yuv420p', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-vf', 'scale=out_color_matrix=bt709:out_range=tv', sys.argv[2]], stdin=subprocess.PIPE)
        for i in range(a, b): p.stdin.write(cuadro(i / FPS).tobytes())
        p.stdin.close(); sys.exit(p.wait())
