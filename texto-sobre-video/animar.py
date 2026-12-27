#!/usr/bin/env python3
"""Escribe textos y dibujos animados sobre un video de la tienda. Los rótulos se pegan a los productos y los siguen.

  python3 animar.py video.mp4 --revisar hoja.jpg [--tiempos 0,1.5,3]
  python3 animar.py video.mp4 --salida listos/final.mp4

Los tiempos y los puntos de este guion son de un video en particular (18.2 s, 720x1280, 30 cuadros).
"""
import argparse, json, multiprocessing as mp, os, subprocess, sys, tempfile
from pathlib import Path
AQUI = Path(__file__).resolve().parent; sys.path.insert(0, str(AQUI.parent / 'comercial-residencia'))
import comercial as co
from comercial import *          # motor de marca + pinta(), opaca(), caja()...
import musica as mu

W, H, FPS, N = 1080, 1920, 30, 546
G0, B = 8.30, .515               # la música cae en 8.30 y lleva un golpe cada .515 s
gol = lambda n: G0 + B * n
CORTES = (2.833, 5.567, 8.30, 11.033, 13.80)
TRABAJO = AQUI / 'trabajo'
# producto: (cuadro de referencia, x, y en el video de 720x1280, primer y último cuadro)
PUNTOS = dict(tomatillo=(6, 520, 500, 0, 48), limon=(20, 250, 790, 0, 84), ajo=(6, 440, 1150, 0, 50), cebolla=(78, 215, 212, 62, 84),
              chiltepin=(95, 465, 700, 85, 150), canela=(95, 455, 1015, 85, 158), molida=(120, 270, 705, 88, 166),
              oreo=(200, 566, 672, 167, 248), galleta=(200, 530, 900, 167, 248), botella=(300, 0, 0, 249, 330))


# ---------- preparación: cuadros y seguimiento ----------
def prepara(video):
    TRABAJO.mkdir(exist_ok=True); f = TRABAJO / 'f'; f.mkdir(exist_ok=True)
    if len(list(f.glob('*.jpg'))) != N: subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', video, '-fps_mode', 'passthrough', '-q:v', '1', str(f / '%04d.jpg')], check=True)
    if not (TRABAJO / 'pistas.json').exists(): (TRABAJO / 'pistas.json').write_text(json.dumps({k: sigue(*v) for k, v in PUNTOS.items() if k != 'botella'}))


def lee(i): return cv2.imread(str(TRABAJO / 'f' / f'{i + 1:04d}.jpg'))


def sigue(ref, x, y, a, b, r=120):
    """Sigue un punto con los detalles que lo rodean. Regresa {cuadro: [x, y, escala]}."""
    from scipy.signal import savgol_filter
    gris = {i: cv2.cvtColor(lee(i), cv2.COLOR_BGR2GRAY) for i in range(a, b + 1)}; P = {ref: (x, y, 1.)}
    for paso in (1, -1):
        p, k, i = np.array([x, y], float), 1., ref
        while a <= i + paso <= b:
            m = np.zeros_like(gris[i]); cv2.circle(m, (int(p[0]), int(p[1])), r, 255, -1); q = cv2.goodFeaturesToTrack(gris[i], 160, .01, 6, mask=m); M = None
            if q is not None and len(q) > 8:
                z, s1, _ = cv2.calcOpticalFlowPyrLK(gris[i], gris[i + paso], q, None, winSize=(27, 27), maxLevel=4); w, s2, _ = cv2.calcOpticalFlowPyrLK(gris[i + paso], gris[i], z, None, winSize=(27, 27), maxLevel=4)
                ok = (s1 & s2).ravel().astype(bool) & (np.abs(w - q).reshape(-1, 2).max(1) < 1.); M = cv2.estimateAffinePartial2D(q[ok], z[ok], ransacReprojThreshold=2.)[0] if ok.sum() > 6 else None
            if M is not None: v = M[:, :2] @ p + M[:, 2] - p; dk = np.hypot(M[0, 0], M[1, 0])
            p = p + v; k *= dk; i += paso; P[i] = (*p, k)
    c = sorted(P); A = np.array([P[i] for i in c]); A = savgol_filter(A, min(9, len(c) // 2 * 2 - 1), 2, axis=0); return {str(i): [round(float(u), 2) for u in v] for i, v in zip(c, A)}


# ---------- dibujo ----------
def pega(base, cv, borde=10.):
    """Pone la capa sobre el video con borde blanco de calcomanía y sombra suave."""
    al = cv[..., 3]; ys = np.where(al.max(1) > 0)[0]
    if not len(ys): return
    y0, y1 = max(ys[0] - 50, 0), min(ys[-1] + 60, H); al = al[y0:y1]; d = cv2.distanceTransform((al < 128).astype(np.uint8), cv2.DIST_L2, 5); o = (np.clip(borde + .5 - d, 0, 1) * 255).astype(np.uint8)
    p = cv2.resize(o, (W // 4, (y1 - y0) // 4), interpolation=cv2.INTER_AREA); p = cv2.GaussianBlur(p, (0, 0), 4.5); so = cv2.resize(p, (W, y1 - y0)); so = np.vstack([np.zeros((9, W), np.uint8), so[:-9]]); R = base[y0:y1]
    R[:] = cv2.multiply(R, cv2.merge([cv2.bitwise_not(cv2.convertScaleAbs(so, alpha=.5))] * 3), scale=1 / 255)
    R[:] = cv2.add(cv2.multiply(R, cv2.merge([cv2.bitwise_not(o)] * 3), scale=1 / 255), cv2.merge([o] * 3)); R[:] = cv2.add(cv2.multiply(R, cv2.merge([cv2.bitwise_not(al)] * 3), scale=1 / 255), cv[y0:y1, :, :3])


def trazo(cv, pts, p, t, ancho=15, col=ROJO):
    """Línea de plumón que se va dibujando. Tiembla un poco, ocho veces por segundo, como hecha a mano."""
    n = len(pts); m = int(np.ceil(lim(p) * (n - 1))) + 1
    if m < 2: return
    r = np.random.default_rng(int(t * 8) % 5 + 3); fase, am = r.random(4) * 6.28, 2.6; s = np.linspace(0, 1, n); q = np.array(pts, float); q[:, 0] += am * np.sin(s * 19 + fase[0]) + am * np.sin(s * 7 + fase[1]); q[:, 1] += am * np.sin(s * 17 + fase[2]) + am * np.sin(s * 9 + fase[3]); q = q[:m]
    cv2.polylines(cv, [np.round(q * 16).astype(np.int32)], False, col[::-1] + (255,), ancho, cv2.LINE_AA, 4)
    for e in (q[0], q[-1]): cv2.circle(cv, tuple(int(v * 16) for v in e), int(ancho / 2 * 16), col[::-1] + (255,), -1, cv2.LINE_AA, 4)


def ovalo(x, y, rx, ry, giro=-12, ini=-130, vueltas=1.12):
    a = np.radians(ini + np.linspace(0, 360 * vueltas, 90)); k = 1 + .07 * np.linspace(-1, 1, 90); g = np.radians(giro); X, Y = rx * k * np.cos(a), ry * k * np.sin(a)
    return np.stack([x + X * np.cos(g) - Y * np.sin(g), y + X * np.sin(g) + Y * np.cos(g)], 1)


def palomita(x, y, k=1.): return np.concatenate([np.linspace((x - 34 * k, y + 2 * k), (x - 8 * k, y + 30 * k), 10), np.linspace((x - 8 * k, y + 30 * k), (x + 40 * k, y - 34 * k), 16)[1:]])


class Titulo:
    """Dos renglones, negro y rojo, que entran palabra por palabra."""
    def __init__(s, n, r, maximo=190, arriba=252):
        A = renglon(n, NEGRO, arriba, maximo=maximo); tb = ajusta(r, 930, maximo); s.p = []; y = arriba
        for txt, col, tam in ((n, NEGRO, A['tam']), (r, ROJO, tb)):
            if col == ROJO: y = A['base'] + max(30, acento_extra(r, tb) + 14)
            f = fuente('titular', tam); x = 540 - f.getlength(txt) / 2
            for w in txt.split(' '):
                R = renglon(w, col, y, tam=tam); ini = 1 if w[0] in '¿¡' else 0; bx = f.getbbox(w[ini:], anchor='ls'); g = f.getlength(w[0]) if ini else 0
                s.p.append((R['capa'], x + ((g + bx[2]) / 2 if ini else (bx[0] + bx[2]) / 2), R['y'])); x += f.getlength(w + ' ')
            s.fin = R['base']


def salpicadura():
    """Mancha de salsa verde: forma al azar con brillo, semillas y cilantro."""
    r = np.random.default_rng(11); m = np.zeros((H, W), np.uint8); cx, cy = 540, 1180; a = np.linspace(0, 2 * np.pi, 361)[:-1]; R = 372 + sum(r.uniform(10, 34) * np.sin(k * a + r.uniform(0, 6.28)) for k in (2, 3, 5, 7, 9))
    for c in r.uniform(0, 2 * np.pi, 15): R += r.uniform(60, 250) * np.exp(-(((a - c + np.pi) % (2 * np.pi) - np.pi) / r.uniform(.05, .10)) ** 2)
    cv2.fillPoly(m, [np.stack([cx + R * np.cos(a), cy + R * .98 * np.sin(a)], 1).astype(np.int32)], 255)
    for _ in range(26): g, d, q = r.uniform(0, 6.28), r.uniform(470, 760), int(r.uniform(9, 40)); cv2.circle(m, (int(cx + d * np.cos(g)), int(cy + d * np.sin(g))), q, 255, -1)
    for x, l, q in ((330, 1720, 24), (520, 1800, 30), (690, 1690, 20), (820, 1610, 17)): cv2.line(m, (x, 1300), (x, l), 255, q); cv2.circle(m, (x, l), int(q * .95), 255, -1)
    m = (cv2.GaussianBlur(m, (0, 0), 7) > 128).astype(np.uint8); al = np.clip(cv2.GaussianBlur(m.astype(np.float32), (0, 0), 1.3) * 1.5 - .25, 0, 1); d = cv2.distanceTransform(m, cv2.DIST_L2, 5); h = np.sqrt(np.clip(d / 46, 0, 1)) * 46; h += 7 * cv2.GaussianBlur(r.standard_normal((H, W)).astype(np.float32), (0, 0), 16) * 16; h = cv2.GaussianBlur(h, (0, 0), 5)
    nx, ny = -cv2.Sobel(h, cv2.CV_32F, 1, 0) / 8, -cv2.Sobel(h, cv2.CV_32F, 0, 1) / 8; nz = 1 / np.sqrt(nx ** 2 + ny ** 2 + 1); luz = np.clip((-.45 * nx - .62 * ny + .64) * nz, 0, 1); br = np.clip((-.40 * nx - .55 * ny + .73) * nz, 0, 1) ** 38
    c = np.array([38, 150, 112], np.float32) * (.42 + .82 * luz[..., None]) + 255 * .85 * br[..., None]; c = u8(c)
    for _ in range(130):
        x, y = int(r.uniform(120, 960)), int(r.uniform(780, 1620))
        if d[y, x] > 16:
            if r.random() < .6: cv2.ellipse(c, (x, y), (9, 6), r.uniform(0, 180), 0, 360, (150, 226, 220), -1, cv2.LINE_AA)
            else: cv2.ellipse(c, (x, y), (int(r.uniform(9, 20)), 6), r.uniform(0, 180), 0, 360, (24, 84, 40), -1, cv2.LINE_AA)
    c = cv2.GaussianBlur(c, (0, 0), .8); return Capa(u8(np.dstack([c * al[..., None], al * 255])), cx, cy)


def trapo(L=430):
    k = 2; im = Image.new('RGBA', (L * k, L * k), ROJO + (255,)); d = ImageDraw.Draw(im, 'RGBA')
    for i in range(0, L * k, 108 * k // 1): d.rectangle((i + 40, 0, i + 40 + 54, L * k), fill=(255, 255, 255, 120)); d.rectangle((0, i + 40, L * k, i + 40 + 54), fill=(255, 255, 255, 120))
    a = np.array(im).astype(np.float32); y, x = np.mgrid[0:L * k, 0:L * k] / (L * k) * 6.28; a[..., :3] *= (1 + .10 * np.sin(x * 1.5 + 1.2 * np.sin(y)) + .06 * np.sin(y * 2.3 + x))[..., None]; m = np.array(caja(L * k, L * k, 90, BLANCO))[..., 3]; t = np.linspace(0, 6.28, 200)
    a[..., 3] = m; a = np.clip(a, 0, 255).astype(np.uint8); return Capa(de_pil(Image.fromarray(a).resize((L, L), Image.LANCZOS)))


CIERRE = dict(tipo='cierre', dur=4.2, lineas=[['SIEMPRE', 'negro'], ['FALTA ALGO.', 'negro'], ['AQUÍ ESTÁ.', 'rojo']], boton='Manda tu lista',
              en_canasta=[dict(imagen=f'carta{i}.png', giro=g, peso=1, sube=s) for i, g, s in ((0, -8, 55), (1, 4, 85), (2, -4, 65), (3, 9, 50))])
CARTAS = [('Salsa', 8, 300, 0), ('Sazón', 90, 420, 85), ('Antojo', 172, 420, 167), ('Limpieza', 260, 470, 249)]      # nombre, cuadro fijo, recorte y, inicio
CW, CH = 430, 480


class Sobre(vb.Video):
    def __init__(s):
        s.pistas = json.loads((TRABAJO / 'pistas.json').read_text())
        for i, (_, q, y, _) in enumerate(CARTAS):
            f = TRABAJO / f'carta{i}.png'
            if not f.exists(): im = caja(CW, CH, 34, BLANCO); im.paste(Image.fromarray(s.foto(q, y)[..., ::-1]).resize((CW - 28, CH - 28)), (14, 14), caja(CW - 28, CH - 28, 24, BLANCO)); im.save(f)
        co.CROMA = True; vb.ROJO = ROJO; super().__init__(dict(escenas=[CIERRE]), TRABAJO); s.avisos = []; e = s.fin_e = s.esc[0]; e['ent'], e['sal'], e['ini'] = (13.42, 13.95), (98., 99.), 1; e['piso'].sombra = True; vb.ROJO = (255,) + ROJO
        T = Titulo; s.tit = [('fijo', 0, 1.88, T('HOY SALE', 'SALSA VERDE.')), ('cuelga', 2.86, 5.46, T('EL SAZÓN', 'CUELGA AQUÍ.')), ('antojo', 5.69, 8.18, T('EL ANTOJO', 'NO AVISA.')), ('cae', 8.32, 9.52, T('¿SE CAYÓ', 'LA SALSA?')),
                             ('limpio', 9.66, 11.26, T('AQUÍ HAY', 'CON QUÉ LIMPIAR.')), ('vuelta', gol(6), 13.42, T('TODO EN', 'UNA VUELTA.'))]
        P = lambda t, c=NEGRO: pildora(t, 46, c, px=34, alto=88); s.et = {k: P(v, c) for k, v, c in (('tomatillo', 'Tomatillo', NEGRO), ('limon', 'Limón', NEGRO), ('ajo', 'Ajo', NEGRO), ('cebolla', 'Y cebolla', NEGRO), ('chiltepin', 'Chiltepín: pica en serio', ROJO), ('canela', 'Canela', NEGRO),
                                                                                ('molida', 'Cebolla molida', NEGRO), ('oreo', 'Nomás una.', NEGRO), ('galleta', 'Bueno, dos.', ROJO))}
        s.nom = [pildora(n, 44, NEGRO, px=30, alto=80) for n, *_ in CARTAS]; s.salsa, s.trapo = salpicadura(), trapo(); s.logo4 = s.logo; s.crema_f = s.crema

    def foto(s, q, y): f = lee(q)[y:y + int(720 * CH / CW)]; return cv2.resize(f, (CW, CH), interpolation=cv2.INTER_AREA)

    # ---------- cámara: empujón en cada corte y sacudida cuando cae la salsa ----------
    def camara(s, t):
        z = 1.; dx = dy = 0
        for c in CORTES:
            if t >= c - .001: z = 1 + (.12 if c == 8.30 else .06) * np.exp(-10 * (t - c))
        if t >= G0: v = t - G0; dx, dy = 20 * np.exp(-9 * v) * np.sin(70 * v), 26 * np.exp(-9 * v) * np.cos(62 * v)
        return z, dx, dy

    def base(s, i, t):
        if i >= 530: i = 249 + (i - 496)                     # el final del video original son destellos dorados y negro: sigue la misma toma
        z, dx, dy = s.camara(t); k = 1.5 * z; f = cv2.warpAffine(lee(i), np.array([[k, 0, 540 * (1 - z) + dx], [0, k, 960 * (1 - z) + dy]], np.float32), (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT)
        return cv2.addWeighted(f, 1.35, cv2.GaussianBlur(f, (0, 0), 2.2), -.35, 0)

    def punto(s, n, t):
        p = s.pistas[n]; q = t * FPS; a, b = min(map(int, p)), max(map(int, p)); q = min(max(q, a), b); i = int(q); j = min(i + 1, b); u = q - i; x, y, k = (np.array(p[str(i)]) * (1 - u) + np.array(p[str(j)]) * u); z, dx, dy = s.camara(t)
        return 540 + (x * 1.5 - 540) * z + dx, 960 + (y * 1.5 - 960) * z + dy, k * z

    # ---------- textos ----------
    def titulo(s, cv, modo, t0, t1, T, t):
        if not t0 <= t < t1 + .12: return
        u = t - t0; sal = lim((t - t1) / .12); n = len(T.p)
        for j, (c, x, y) in enumerate(T.p):
            v = u - .10 * j; k = rebote(v / .26, 2.6) if v > 0 else 0; g = 0
            if modo == 'fijo': k = 1 + .05 * np.exp(-7 * u) * np.cos(16 * u); x, y = 540 + (x - 540) * k, 430 + (y - 430) * k
            elif modo == 'cuelga':                           # se mece como bolsita en su gancho
                a = 11 * np.exp(-1.5 * u) * np.cos(6.6 * u); k = min(k, 1.08); r = np.radians(a); X, Y = x - 540, y - 120; x, y, g = 540 + X * np.cos(r) - Y * np.sin(r), 120 + X * np.sin(r) + Y * np.cos(r), a
            elif modo == 'antojo': g = 13 * np.exp(-4 * max(v, 0)) * np.sin(34 * max(v, 0) + j)
            elif modo == 'cae':                              # la segunda línea se ladea, como lo que se cayó
                k = 1 if v > 0 else 0; w = max(v, 0); y += -330 * max(1 - w / .16, 0) ** 1.0 + (26 * np.exp(-9 * (w - .16)) * abs(np.sin(20 * (w - .16))) * -1 if w > .16 else 0)
                if j >= n - 2: p = rebote((u - .52) / .3, 2.4) if u > .52 else 0; a = 6 * p; r = np.radians(a); X, Y = x - 120, y - 480; x, y, g = 120 + X * np.cos(r) - Y * np.sin(r), 480 + X * np.sin(r) + Y * np.cos(r), a
            elif modo == 'vuelta':                           # da una vuelta completa
                p = frena(u / .5); a = -360 * (1 - p); r = np.radians(a); e = .25 + .75 * p; X, Y = (x - 540) * e, (y - 430) * e; x, y, g, k = 540 + X * np.cos(r) - Y * np.sin(r), 430 + X * np.sin(r) + Y * np.cos(r), a, e
            pinta(cv, c, x, y - 900 * sal ** 2 * 0, k * (1 - .75 * sal ** 1.5) if sal < 1 else 0, g)

    def marca(s, cv, n, t, t0, t1, rx, ry, dx, dy, giro=-12, ini=-130):
        """Encierra el producto con plumón y le pone su nombre."""
        if not t0 <= t < t1: return
        x, y, k = s.punto(n, t); u = t - t0; f = 1 - lim((t - t1 + .12) / .12)
        trazo(cv, ovalo(x, y, rx * k, ry * k, giro, ini), frena(u / .34) if f == 1 else f, t); e = s.et[n]; z = rebote((u - .16) / .24, 2.4) if u > .16 else 0
        X = min(max(x + dx, e.w / 2 + 34), W - e.w / 2 - 34); pinta(cv, e, X, y + dy, z * f, -3 + 2 * np.sin(t * 3 + dx))

    def cartas(s, cv, t):
        i0 = gol(6)
        for j, (n, q, y0, a) in enumerate(CARTAS):
            u = t - (gol(6 + j) - .10)
            if u < 0 or t > 13.86: continue
            x, y = (296, 784)[j % 2], (936, 1470)[j // 2]; r = rebote(u / .30, 1.5); sal = lim((t - 13.40 - .03 * j) / .34); g = (-4, 3, 3, -3)[j] + 16 * (1 - r) * (-1) ** j; Y = y - 1500 * (1 - r) - 1900 * sal ** 2 + 60 * np.sin(np.pi * lim(sal * 2.2)) * (sal < .46)
            k = 1 - .45 * sal; X = x + (540 - x) * sal; im = caja(CW, CH, 34, BLANCO); fr = s.foto(a + int((t * FPS * .8) % 78), y0); c = Capa(de_pil(Image.merge('RGBA', [*Image.fromarray(fr[..., ::-1]).split(), caja(CW, CH, 34, BLANCO).split()[3]])))
            pinta(cv, c, X, Y, k, g); rd = np.radians(g); L = lambda a, b: (X + (a * np.cos(rd) - b * np.sin(rd)) * k, Y + (a * np.sin(rd) + b * np.cos(rd)) * k)
            pinta(cv, s.nom[j], *L(-CW / 2 + s.nom[j].w / 2 + 4, CH / 2 - 26), k, g); p = (u - .20) / .18
            if p > 0 and sal == 0: x, y = L(CW / 2 - 52, -CH / 2 + 56); cv2.circle(cv, (int(x * 16), int(y * 16)), int(50 * 16 * rebote(p / .8, 2.2)), ROJO[::-1] + (255,), -1, cv2.LINE_AA, 4); trazo(cv, palomita(x - 2, y + 2, .72), (p - .3) / .7, t, 13, BLANCO)

    RUTA = np.array([(-260, 860), (1250, 760), (1330, 1130), (-190, 1240), (-260, 1560), (1400, 1640)], float)

    def limpia(s, q, cv, t):
        """Salsa que revienta en el golpe y trapo que la limpia en tres pasadas."""
        u = t - G0
        if u < 0 or t > 10.3: return
        z = rebote(u / .20, 1.4); esc = .12 + .88 * z; c = s.salsa; im = c.i; v = t - 9.30; L = np.concatenate([np.linspace(a, b, 40) for a, b in zip(s.RUTA[:-1], s.RUTA[1:])]); d = np.r_[0, np.cumsum(np.hypot(*np.diff(L, axis=0).T))]; p = lim(v / .80); p = p + .035 * np.sin(p * 6 * np.pi) / 3 if 0 < p < 1 else p
        if v > 0:
            m = np.full((H, W), 255, np.uint8); n = np.searchsorted(d, p * d[-1]) + 1; r = np.random.default_rng(2)
            for o, g in ((0, 400), (-190, 50), (195, 44), (-215, 16)): cv2.polylines(m, [np.int32(L[:n] + (0, o))], False, 0, g, cv2.LINE_AA)
            im = cv2.multiply(im, cv2.merge([m] * 4), scale=1 / 255)
        co.CROMA = False; pinta(q, Capa(im, c.ax, c.ay), 540, 1180 + 26 * lim(u / 1.2), esc, 0, .97); co.CROMA = True
        if 0 < v < .84: x, y = [np.interp(p * d[-1], d, L[:, a]) for a in (0, 1)]; pinta(cv, s.trapo, x, y, 1, 18 * np.sin(v * 15) - 8)

    def brillos(s, cv, t):
        for j, (x, y, t0) in enumerate(((300, 1010, 9.98), (820, 1120, 10.08), (520, 1330, 10.19), (900, 760, 10.31), (190, 1500, 10.42), (700, 1560, 10.52))):
            for rep in (0, .52): u = (t - t0 - rep) / .42; u = u if 0 < u < 1 and t < 11.0 else 0; r = 64 * np.sin(np.pi * u) * (1 if j % 2 else .72); a = np.arange(8) * np.pi / 4 + .5 * u; R = np.where(np.arange(8) % 2, .20, 1.) * r; u and cv2.fillPoly(cv, [np.int32(np.stack([x + R * np.cos(a), y + R * np.sin(a)], 1) * 16)], (255, 255, 255, 255), cv2.LINE_AA, 4)

    # ---------- cuadro ----------
    def cuadro(s, t, q):
        q = q.copy(); cv = np.zeros((H, W, 4), np.uint8)
        s.limpia(q, cv, t)
        if t >= 11.2:                                        # la toma se va al fondo para que manden las tarjetas y luego el cierre
            a = suave(lim((t - 11.2) / .2)); c = suave(lim((t - 13.45) / .35)); b = cv2.GaussianBlur(cv2.resize(q, (270, 480), interpolation=cv2.INTER_AREA), (0, 0), 5); b = cv2.resize(b, (W, H), interpolation=cv2.INTER_CUBIC).astype(np.float32); o = b * (.62 + .38 * c); o = o * (1 - .94 * c) + s.crema * .94 * c; q = u8(q * (1 - a) + o * a)
        s.marca(cv, 'tomatillo', t, .51, 1.52, 235, 175, -20, 205); s.marca(cv, 'limon', t, .78, 2.76, 255, 225, 10, 262, 10); s.marca(cv, 'ajo', t, 1.04, 1.62, 175, 135, 40, -178); s.marca(cv, 'cebolla', t, 2.10, 2.80, 200, 104, 70, 160, 4)
        s.marca(cv, 'molida', t, 4.40, 5.46, 175, 130, 20, 185); s.marca(cv, 'canela', t, 3.88, 5.20, 185, 140, -60, 195); s.marca(cv, 'chiltepin', t, 3.37, 4.86, 200, 120, -170, -168)
        s.marca(cv, 'oreo', t, 6.47, 8.2, 78, 200, -10, -262, -24); s.marca(cv, 'galleta', t, 7.24, 8.2, 190, 160, 60, 210, 8)
        s.brillos(cv, t); s.cartas(cv, t)
        for m, a, b, T in s.tit: s.titulo(cv, m, a, b, T, t)
        if t > 13.42: s.pinta_cierre(cv, s.fin_e, t)
        pinta(cv, s.logo, 80, 100); pega(q, cv); return q

    def final(s, i):
        t = i / FPS; q = s.base(i, t); n = max([m for a, b, m in ((8.3, 8.55, 5), (9.3, 10.14, 7), (11.27, 11.9, 12), (12.3, 12.6, 9), (12.8, 13.1, 9), (13.36, 13.8, 18), (13.8, 14.4, 9)) if a <= t <= b] + [1])
        if n == 1: return s.cuadro(t, q)
        ac = np.zeros((H, W, 3), np.float32)
        for j in range(n): cv2.accumulate(s.cuadro(t + ((j + .5) / n - .5) * .5 / FPS, q), ac)
        return u8(ac / n)


# ---------- sonido: la música original, con efectos encima ----------
def sonido(video, salida):
    SR = mu.SR; crudo = subprocess.run(['ffmpeg', '-v', 'error', '-i', video, '-f', 'f32le', '-ac', '2', '-ar', str(SR), '-'], capture_output=True, check=True).stdout; m = np.frombuffer(crudo, np.float32).reshape(-1, 2)[:int(N / FPS * SR)].copy(); e = np.zeros((len(m) + SR, 2))
    def P(t, x, g, pan=0.): i = int(t * SR); x = x[:max(len(e) - i, 0)]; e[i:i + len(x), 0] += x * g * np.cos((pan + 1) * np.pi / 4) * 1.414; e[i:i + len(x), 1] += x * g * np.sin((pan + 1) * np.pi / 4) * 1.414
    def plumon(d=.34): t = mu.T(d); return mu.F(mu.R(d), 1500, 5200) * (.55 + .45 * np.sin(2 * np.pi * 11 * t)) * np.sin(np.pi * t / d) ** .6
    def splat(): t = mu.T(.6); return mu.orilla(mu.F(mu.R(.6), 160, 1500) * np.exp(-t * 9) * 1.5 + mu.F(mu.R(.6), 1800, 5000) * np.exp(-t * 26) + .7 * np.sin(2 * np.pi * (70 * t + 5 * np.exp(-t * 20))) * np.exp(-t * 10))
    def froto(d): t = mu.T(d); return mu.F(mu.R(d), 700, 3600) * np.sin(np.pi * t / d) + .16 * np.sin(2 * np.pi * np.cumsum(900 + 500 * np.sin(np.pi * t / d)) / SR) * np.sin(np.pi * t / d) ** 2
    def campana(f): t = mu.T(.5); return mu.orilla((np.sin(2 * np.pi * f * t) + .4 * np.sin(2 * np.pi * f * 2.01 * t)) * np.exp(-t * 9))
    P(0, mu.pop(260, 700), .5)
    for t, p in ((.51, .3), (.78, -.4), (1.04, .1), (2.10, -.4), (3.37, .2), (3.88, .1), (4.40, -.3), (6.47, .1), (7.24, .2)): P(t, plumon(), .34, p); P(t + .18, mu.pop(), .42, p)
    for t in CORTES[:2] + (11.03,): P(t - .12, mu.barrido(.30, 500, 3600), .34)
    for t in (2.96, 3.06, 5.79, 5.89): P(t, mu.pop(280, 760), .24)
    P(7.70, mu.barrido(.62, 260, 6000), .42); P(8.30, splat(), 1.0); P(8.84, mu.pop(500, 240, .12), .4)
    for t, p in ((9.30, -.4), (9.56, .4), (9.82, -.2)): P(t, froto(.27), .50, p)
    for i, t in enumerate((9.98, 10.19, 10.42)): P(t, campana(1568 * (1, 1.26, 1.5)[i]), .14, (-.4, .2, .5)[i])
    P(11.36, mu.barrido(.45, 400, 3400), .36)
    for j in range(4): P(gol(6 + j) + .02, mu.golpe(110 - 6 * j, .25), .40, (-.4, .4)[j % 2]); P(gol(6 + j) + .26, campana((784, 988, 1175, 1568)[j]), .20, (-.4, .4)[j % 2])
    P(13.36, mu.barrido(.6, 300, 4200), .50)
    for i in range(4): P(14.02 + .11 * i, mu.golpe(110 - 9 * i, .26), .46, (-.4, -.1, .2, .4)[i])
    ref = np.sqrt((m[int(8.3 * SR):] ** 2).mean()); x = m + e[:len(m)] * min(ref * 1.5, .5); z = int(.45 * SR); x[-z:] *= (np.linspace(1, 0, z) ** 1.4)[:, None]; pico = np.abs(x).max(); x = np.where(np.abs(x) > .8, np.sign(x) * (.8 + .15 * np.tanh((np.abs(x) - .8) / .15)), x) if pico > .8 else x
    import wave; w = wave.open(salida, 'wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((x * 32767).astype('<i2').tobytes()); w.close(); print(f'música rms {ref:.3f}, pico final {np.abs(x).max():.2f}')


def _tramo(a):
    i0, i1, sal = a; v = Sobre(); p = subprocess.Popen(['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-vf', 'scale=out_color_matrix=bt709:out_range=tv,format=yuv420p', '-c:v', 'libx264', '-crf', '20', '-preset', 'medium', '-g', '30',
                                                        '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-video_track_timescale', '15360', sal], stdin=subprocess.PIPE)
    for i in range(i0, i1): p.stdin.write(v.final(i).tobytes())
    p.stdin.close(); assert p.wait() == 0; return sal


def _hoja(a): v = Sobre(); return [cv2.resize(v.final(int(round(t * FPS))), (432, 768), interpolation=cv2.INTER_AREA) for t in a]


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); p.add_argument('video'); p.add_argument('--salida'); p.add_argument('--revisar'); p.add_argument('--tiempos'); a = p.parse_args(); prepara(a.video); nc = os.cpu_count() or 1; Sobre()
    if a.revisar:
        ts = [float(x) for x in a.tiempos.split(',')] if a.tiempos else [0, .7, 1.2, 1.5, 2.5, 3.0, 3.6, 4.2, 4.8, 5.9, 6.8, 7.6, 8.33, 8.6, 9.1, 9.45, 9.75, 10.0, 10.5, 11.5, 12.1, 13.2, 13.6, 14.0, 14.2, 15, 17.8]
        with mp.get_context('spawn').Pool(nc) as pool: fs = [f for g in zip(*[iter(pool.map(_hoja, [[t] for t in ts], chunksize=max(len(ts) // nc, 1)))]) for f in g[0]]
        while len(fs) % 5: fs.append(np.full_like(fs[0], 255))
        cv2.imwrite(a.revisar, np.vstack([np.hstack(fs[i:i + 5]) for i in range(0, len(fs), 5)]), [1, 90])
    if a.salida:
        Path(a.salida).parent.mkdir(exist_ok=True); m = nc * 3; c = [round(N * i / m) for i in range(m + 1)]
        with tempfile.TemporaryDirectory() as tmp:
            with mp.get_context('spawn').Pool(nc) as pool: ps = pool.map(_tramo, [(c[i], c[i + 1], f'{tmp}/{i:02d}.mp4') for i in range(m)], chunksize=1)
            Path(tmp, 'l.txt').write_text(''.join(f"file '{x}'\n" for x in ps)); sonido(a.video, f'{tmp}/a.wav')
            subprocess.run(['ffmpeg', '-y', '-v', 'error', '-f', 'concat', '-safe', '0', '-i', f'{tmp}/l.txt', '-i', f'{tmp}/a.wav', '-map', '0:v', '-map', '1:a', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '256k', '-movflags', '+faststart', a.salida], check=True)
        print('Video:', a.salida)


if __name__ == '__main__': main()
