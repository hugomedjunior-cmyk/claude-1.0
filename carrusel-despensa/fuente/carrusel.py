"""Carrusel "5 productos que no pueden faltar en tu despensa". Las 8 láminas son un solo lienzo corrido:
un trazo de plumón rojo dibuja el 5, rodea cada producto y termina en el botón.
Uso: MINIAM=<carpeta de la skill publicista-am> carrusel.py PRODUCTOS SALIDA"""
import os, sys
PROD, SALE = sys.argv[1:3]; sys.path.insert(0, os.environ['MINIAM'] + '/scripts')
from lienzo import *
from scipy.interpolate import splprep, splev

N, AL = 8, 1350
h = Hoja(dict(boton='Manda tu lista'), 'feed', '.'); h.cv = np.zeros((AL * S, N * W * S, 3), np.uint8); h.cv[:] = CREMA_POST[::-1]
X = lambda i, x: i * W + x
FICHAS = [   # nombre, remate, dato de la etiqueta, tinte
    ('Elote dorado', 'Abres y ya hay ensalada.', 'La Costeña 220 g  ·  Del Monte 400 g', '#FFE7A3'),
    ('Jugo Maggi', 'La carne pide unas gotas.', 'Sazonador líquido, 100 ml', '#FFE9B8'),
    ('Palomitas', 'Ya empezó la película.', 'ACT II sabor mantequilla, 80 g', '#FFEDB0'),
    ('Tortillas de harina', 'Lo que sobró ya es burrito.', 'Tortilla Casera Emma, paquete con 10', '#F3DEC0'),
    ('Coca-Cola', 'Fría, como debe ser.', 'Sabor original, directo del refri', '#FBD9D2')]


def capa(n, ancho=None, alto=None):
    a = cv2.imread(f'{PROD}/{n}.png', -1); k = (ancho * S / a.shape[1]) if ancho else alto * S / a.shape[0]
    return u8(cv2.resize(premult(a), None, fx=k, fy=k, interpolation=cv2.INTER_AREA if k < 1 else cv2.INTER_CUBIC))


def pon(q, cx, piso, giro=0., suelo=True, somb=.34):
    """Producto parado en 'piso' (medidas de 1080) con sombra de contacto y sombra suave."""
    H_, W_ = q.shape[0] / S, q.shape[1] / S; sm, _ = sombra_silueta(q, 26, somb)
    if suelo: h.M(sombra_piso(int(W_ * .86 * S), 38 * S, .5, 15 * S), cx, piso - 6)
    h.M(Capa(sm), cx + 8, piso - H_ / 2 + 16, 1, giro); h.M(Capa(q), cx, piso - H_ / 2, 1, giro)


def espiral(q, n=900, suave_=0):
    q = np.array(q, float); tck, _ = splprep(q.T, s=suave_, k=3); return np.stack(splev(np.linspace(0, 1, n), tck), 1)


def plumon(pts, g, c=ROJO):
    """Trazo de grosor variable, con la leve irregularidad de un plumón."""
    p = np.asarray(pts, float); g = np.broadcast_to(np.asarray(g, float), len(p)).copy(); L = np.r_[0, np.cumsum(np.hypot(*np.diff(p, axis=0).T))]; g *= 1 + .07 * np.sin(L / 63) + .05 * np.sin(L / 23 + 1)
    x0, x1 = int(max((p[:, 0].min() - 90) * S, 0)), int(min((p[:, 0].max() + 90) * S, h.cv.shape[1])); m = np.zeros((AL * S, x1 - x0), np.uint8); q = p * S - [x0, 0]
    for i in range(len(q) - 1):
        cv2.line(m, tuple((q[i] * 16).round().astype(int).tolist()), tuple((q[i + 1] * 16).round().astype(int).tolist()), 255, max(int(round(g[i] * S)), 1), cv2.LINE_AA, 4)
    a = m[..., None].astype(np.float32) / 255; r = h.cv[:, x0:x1]; r[:] = u8(r * (1 - a) + np.array(c[::-1], np.float32) * a)


def mancha(i, cx, cy, rx, ry, c, giro=0.):
    t = np.linspace(0, 2 * np.pi, 400); r = 1 + .025 * np.sin(3 * t + i) + .018 * np.sin(5 * t + 2 * i); x, y = rx * r * np.cos(t), ry * r * np.sin(t); g = np.radians(giro)
    p = np.stack([X(i, cx) + x * np.cos(g) - y * np.sin(g), cy + x * np.sin(g) + y * np.cos(g)], 1); cv2.fillPoly(h.cv, [(p * S * 16).round().astype(np.int32)], color(c)[::-1], cv2.LINE_AA, 4)


def lazo(i, cx, cy, rx, ry, ya, yb):
    """Entra por la izquierda, rodea el producto y sale por la derecha."""
    t = np.radians(np.linspace(62, -262, 13)); r = 1 + .02 * np.sin(np.arange(13) * 1.7 + i); arco = [(X(i, cx) + rx * k * np.cos(a), cy + ry * k * np.sin(a)) for a, k in zip(t, r)]
    return [(X(i, 0), ya), (X(i, cx - rx * .55), cy + ry * 1.05)] + arco + [(X(i, cx + rx * .72), cy + ry * 1.09)]


# ---------- fondo: manchas de color ----------
G = [(560, 900, 400, 372), (600, 885, 345, 392), (560, 915, 440, 322), (565, 900, 420, 385), (600, 885, 345, 392), (560, 905, 430, 350)]
TINTES = [f[3] for f in FICHAS] + ['#DDE9E4']
for i, ((cx, cy, rx, ry), c) in enumerate(zip(G, TINTES), 1): mancha(i, cx + 14, cy + 12, rx * .97, ry * .97, c)

# ---------- un solo trazo, de la portada al botón ----------
cinco = [(x - 22, y) for x, y in ((455, 262), (330, 268), (214, 262), (200, 340), (186, 446), (262, 408), (372, 420), (448, 520), (432, 650), (330, 736), (214, 730), (128, 676))]
cola = [(66, 760), (44, 930), (70, 1130), (180, 1246), (420, 1272), (760, 1262)]
costuras = [1238, 1262, 1236, 1258, 1240, 1262, 1226]; ruta = cinco + cola
for i, (g, ya) in enumerate(zip(G, costuras), 1): ruta += lazo(i, *g, ya, None)
ruta += [(X(7, 0), costuras[6]), (X(7, 150), 1190), (X(7, 520), 1120), (X(7, 900), 980), (X(7, 1010), 760), (X(7, 950), 590), (X(7, 760), 516), (X(7, 470), 528)]
P = espiral(ruta, 9000); d = np.hypot(P[:, 0] - 106, P[:, 1] - 676); fin = int(np.argmin(np.where(np.arange(len(P)) < 1200, d, 9e9))); s_ = np.arange(len(P))
gr = np.where(s_ <= fin, 78, 78 + (13 - 78) * np.array([suave(lim((v - fin) / 75)) for v in s_]))
plumon(P, gr)
pf = P[-1]; plumon(np.array([pf + [36, -32], pf, pf + [36, 32]]), 13)

# ---------- portada ----------
LT = (('productos', NEGRO), ('que no', NEGRO), ('pueden', NEGRO), ('faltar en', ROJO), ('tu despensa', ROJO)); tam = h.cabe('tu despensa', 1000 - 512, 110); f = letra(tam); y = 226 + alto_mayus(f) / S
for j, (t, c) in enumerate(LT): h.txt(t, f, c, 512, y + j * tam * .95)
piso = 1262
pon(capa('tortilla', alto=470), 706, piso - 24, 5); pon(capa('coca', alto=540), 946, piso - 8); pon(capa('delmonte', alto=372), 306, piso - 14); pon(capa('maggi', alto=452), 480, piso - 4)
pon(capa('costena', alto=262), 168, piso); pon(capa('act', ancho=400), 726, piso + 6, -4)

# ---------- láminas de producto ----------
for i, (nom, rem, dato, _) in enumerate(FICHAS, 1):
    b = 232 + alto_mayus(letra(112)) / S; h.txt(nom + '.', letra(112), NEGRO, X(i, IZQ), b); h.txt(rem, letra(72), ROJO, X(i, IZQ), b + 84); h.txt(dato, letra(35, 500), NEGRO, X(i, IZQ), b + 142)
    h.nota(str(i), X(i, IZQ), 660 if i != 3 else 640, ROJO, 250, -5, 'izq')
pon(capa('delmonte', alto=650), X(1, 708), 1226); pon(capa('costena', alto=500), X(1, 420), 1244)
pon(capa('maggi', alto=776), X(2, 606), 1246, 3)
pon(capa('act', ancho=800), X(3, 566), 1150, -7, False)
pon(capa('tortilla', alto=760), X(4, 580), 1262, 4, False)
pon(capa('coca', alto=764), X(5, 622), 1250)

# ---------- lo de la casa ----------
b = 232 + alto_mayus(letra(104)) / S; h.txt('¿Y lo de la casa?', letra(104), NEGRO, X(6, IZQ), b); h.txt('También hay.', letra(104), ROJO, X(6, IZQ), b + 108); h.txt('Papel higiénico, fibras y pinzas para ropa', letra(35, 500), NEGRO, X(6, IZQ), b + 167)
pon(capa('ganchos', alto=530), X(6, 792), 1176); pon(capa('fibras', alto=470), X(6, 298), 1184); pon(capa('papel', alto=440), X(6, 552), 1232)

# ---------- cierre ----------
b = 232 + alto_mayus(letra(118)) / S; h.txt('¿Cuál te falta?', letra(118), NEGRO, X(7, IZQ), b); h.txt('Aquí está.', letra(118), ROJO, X(7, IZQ), b + 122)
bt = pildora('Manda tu lista', 40 * S, ROJO, BLANCO, 40 * S, 88 * S, nombre='post'); h.M(bt, X(7, IZQ) + bt.w / S / 2, 528)
Lm = lambda n: Capa(cv2.imread(str(MARCA / n), -1), 0, 0); F, B, O = Lm('canasta-frente.png'), Lm('canasta-fondo.png'), Lm('canasta-sombra.png'); A = 900; k = 1.72; e = k / 1.42; HC, WC = int((F.h + A) * k), int(F.w * k)
sil = np.zeros((F.h + A, F.w), np.uint8); sil[:A + 297] = 255; sil[A + 297:] = cv2.imread(str(MARCA / 'canasta-silueta.png'), 0)[297:]; sil[A + 649:] = 0
c = np.zeros((HC, WC, 4), np.uint8); encima(c, B, 0, A * k, k); borde = (A + 297) * k
for n, x, arriba, al, gi in (('tortilla', 640, 520, 760, -6), ('coca', 1120, 680, 1100, 5), ('maggi', 850, 560, 900, -3), ('delmonte', 470, 330, 620, -5), ('act', 960, 235, 390, 8), ('costena', 660, 215, 450, 3)):
    x, arriba, al = x * e, arriba * e, al * e; q = capa(n, alto=al / S); sm, _ = sombra_silueta(q, 20, .4); encima(c, Capa(sm), x + 8, borde - arriba + al / 2 + 12, 1, gi); encima(c, Capa(q), x, borde - arriba + al / 2, 1, gi)
encima(c, O, 0, A * k, k); c[:] = cv2.multiply(c, cv2.merge([cv2.resize(sil, (WC, HC))] * 4), scale=1 / 255); encima(c, F, 0, A * k, k)
h.M(sombra_piso(int(640 * S), 44 * S, .5, 16 * S), X(7, 520), 1212); h.M(Capa(c, 568 * k, (672 + A) * k), X(7, 520), 1226)
h.cv[1243 * S:, X(7, 0) * S:] = ROJO[::-1]; t = f'{TELEFONO}  |  {DIRECCION}  |  {HORARIO}'; tam = h.cabe(t, 932, 30, lambda z: letra(z, 600)); h.txt(t, letra(tam, 600), BLANCO, X(7, 540), 1243 + 53 + tam * .35, 'cen')

# ---------- logo al final, siempre en el mismo lugar ----------
lg = logo(400 * S)
for i in range(N): h.M(lg, X(i, IZQ), 72)
os.makedirs(SALE, exist_ok=True)
for i in range(N): cv2.imwrite(f'{SALE}/{i + 1}.jpg', h.cv[:, i * W * S:(i + 1) * W * S], [cv2.IMWRITE_JPEG_QUALITY, 93, cv2.IMWRITE_JPEG_SAMPLING_FACTOR, cv2.IMWRITE_JPEG_SAMPLING_FACTOR_444])
m = cv2.resize(h.cv, None, fx=.25, fy=.25, interpolation=cv2.INTER_AREA); u = 4 * W * S // 4; cv2.imwrite(f'{SALE}/hoja.jpg', np.vstack([m[:, :u], np.full((30, u, 3), 90, np.uint8), m[:, u:]]), [cv2.IMWRITE_JPEG_QUALITY, 90])
