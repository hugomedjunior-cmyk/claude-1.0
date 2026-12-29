"""Convierte foto + máscara en productos sin fondo y arregla lo que la foto no dejó ver completo."""
import sys, numpy as np, cv2
FOTOS, MASC, SALE = sys.argv[1:4]; K = 1.106   # medidas tomadas a 1500x2000
FOTO = dict(costena='elote', delmonte='elote', maggi='maggi', act='act', tortilla='tortilla', coca='coca', papel='casa', fibras='casa', panos='casa', ganchos='casa')
P = lambda *q: (np.array(q, np.float32) * K)


def curva(q, n):   # polilínea suavizada
    q = np.array(q, np.float64) * K; t = np.linspace(0, 1, len(q)); u = np.linspace(0, 1, n); g = min(3, len(q) - 1)
    return np.stack([np.polyval(np.polyfit(t, q[:, i], g), u) for i in (0, 1)], 1)


def tapa(im, m):
    """La repisa del refri tapaba la tapa: se completa con las estrías de la tapa de la botella de al lado (misma marca)."""
    B = lambda x, y: (1170 + x / 3.5, 310 + y / 3.5); A = lambda x, y: (600 + x / 3.182, 230 + y / 3.182); w, h = 300, 110
    arr = curva([B(*q) for q in ((128, 200), (210, 236), (330, 252), (460, 242), (545, 218), (606, 188))], w); aba = curva([B(*q) for q in ((108, 322), (205, 376), (330, 402), (460, 398), (550, 380), (596, 356))], w)
    v = np.linspace(0, 1, h)[:, None, None]; mp = (arr[None] * (1 - v) + aba[None] * v).astype(np.float32); te = cv2.remap(im, mp[..., 0], mp[..., 1], cv2.INTER_CUBIC).astype(np.float32)
    x0, x1 = [int(A(x, 0)[0] * K) for x in (121, 578)]; yb = int(A(0, 186)[1] * K); yt = int(A(0, 30)[1] * K); W, H = x1 - x0, yb - yt; te = cv2.resize(te, (W, H), interpolation=cv2.INTER_AREA)
    ref = im[yb + 4:yb + 14, x0 + 12:x1 - 12].reshape(-1, 3).astype(np.float32).mean(0); te *= ref / te.reshape(-1, 3).mean(0)
    u = np.linspace(-1, 1, W); som = 1 - .42 * np.abs(u) ** 5; ve = np.linspace(0, 1, H)[:, None]; te *= (som[None] * (1 - .16 * np.exp(-ve / .06)))[..., None]
    sale = im.copy(); mm = m.copy(); r = 9
    for i in range(W):
        s = int(round(5 * u[i] ** 2)); d = min(i, W - 1 - i); q = int(r - np.sqrt(max(r * r - (r - d) ** 2, 0))) if d < r else 0; a = yt + s + q; b = yb + 3
        col = cv2.resize(te[:, i:i + 1], (1, b - yt - s), interpolation=cv2.INTER_LINEAR)[q:, 0]; f = np.clip((np.arange(a, b) - (b - 5)) / 5., 0, 1)[:, None]
        sale[a:b, x0 + i] = np.clip(col * (1 - f) + im[a:b, x0 + i] * f, 0, 255); mm[a:b, x0 + i] = 255
        mm[b:int(A(0, 262 + 24 * u[i] ** 2)[1] * K), x0 + i] = 255
    return sale, mm


def telefono(im):
    """La etiqueta de las tortillas trae el teléfono del proveedor: se borra para que el único contacto sea el de la tienda."""
    a, b = P((326, 1012), (580, 1180)); d = (b - a) / np.linalg.norm(b - a); n = np.array([-d[1], d[0]]); alto = 11 * K; q = np.array([a - n * alto - d * 4, b - n * alto + d * 4, b + n * alto + d * 4, a + n * alto - d * 4])
    z = np.zeros(im.shape[:2], np.uint8); cv2.fillConvexPoly(z, q.round().astype(np.int32), 255); g = cv2.cvtColor(im, cv2.COLOR_BGR2GRAY); fondo = cv2.medianBlur(g, 31).astype(int)
    t = ((fondo - g > 12) & (z > 0)).astype(np.uint8) * 255; return cv2.inpaint(im, cv2.dilate(t, np.ones((5, 5), np.uint8)), 5, cv2.INPAINT_TELEA)


def luz(im, m, gan=1., gama=1., tibio=0., sat=1.):
    f = np.clip(im.astype(np.float32) / 255 * gan, 0, 1) ** gama; f *= np.array([1 - tibio, 1, 1 + tibio], np.float32); g = f.mean(2, keepdims=True); f = g + (f - g) * sat
    return np.clip(f * 255, 0, 255).astype(np.uint8)


LUZ = dict(costena=dict(gan=1.1), delmonte=dict(gan=1.18, gama=.94), maggi=dict(gan=1.1, gama=.95), act=dict(gan=1.13), tortilla=dict(gan=1.22, gama=.92, tibio=.055, sat=1.12), coca=dict(gan=1.2, gama=.9), papel=dict(gan=1.17, tibio=-.01), fibras=dict(gan=1.2), panos=dict(gan=1.08), ganchos=dict(gan=1.15))
if __name__ == '__main__':
    for n, f in FOTO.items():
        im = cv2.imread(f'{FOTOS}/{f}.jpg'); m = cv2.imread(f'{MASC}/{n}_masc.png', 0); k = 5 if n in ('fibras',) else 9
        m = cv2.morphologyEx(m, cv2.MORPH_OPEN, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (k, k)))
        if n in ('costena', 'delmonte'):   # las latas son convexas
            ex = P((516, 748), (512, 772), (560, 788), (750, 794), (930, 792), (975, 782), (985, 770), (985, 740)) if n == 'costena' else P((36, 985), (36, 1000), (70, 1016), (200, 1026), (330, 1024), (460, 1012), (500, 1000))
            c = np.concatenate([np.argwhere(m > 0)[:, ::-1].astype(np.float32), ex]); z = np.zeros_like(m); cv2.fillConvexPoly(z, cv2.convexHull(c).round().astype(np.int32), 255); m = z
        if n == 'tortilla':
            m = cv2.copyMakeBorder(m, 200, 200, 200, 200, cv2.BORDER_REPLICATE); e = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (121, 121)); m = cv2.morphologyEx(m, cv2.MORPH_OPEN, e); m = m[200:-200, 200:-200]
            z = np.zeros_like(m); cv2.rectangle(z, (6, 6), (m.shape[1] - 7, m.shape[0] - 7), 255, -1); m = cv2.min(m, z); im = telefono(im)
        if n == 'coca': im, m = tapa(im, m)
        if n == 'papel': e = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (71, 71)); m = cv2.copyMakeBorder(m, 99, 99, 99, 99, cv2.BORDER_CONSTANT); m = cv2.morphologyEx(cv2.morphologyEx(m, cv2.MORPH_CLOSE, e), cv2.MORPH_OPEN, e)[99:-99, 99:-99]
        if n == 'ganchos': z = np.zeros_like(m); q0, q1 = P((494, 1452), (521, 1472)).round().astype(int); cv2.rectangle(z, tuple(q0.tolist()), tuple(q1.tolist()), 255, -1); im = cv2.inpaint(im, z, 5, cv2.INPAINT_TELEA)   # precio escrito a mano
        im = luz(im, m, **LUZ[n]); m = (cv2.GaussianBlur(m, (0, 0), 3) > 127).astype(np.uint8) * 255; al = cv2.GaussianBlur(cv2.erode(m, np.ones((5, 5), np.uint8)), (0, 0), 1.2)
        dentro = cv2.erode(m, np.ones((9, 9), np.uint8)); im = np.where((dentro > 0)[..., None], im, cv2.inpaint(im, cv2.bitwise_and(cv2.dilate(m, np.ones((9, 9), np.uint8)), cv2.bitwise_not(dentro)), 3, cv2.INPAINT_TELEA) if n in ('maggi', 'panos') else im)
        ys, xs = np.where(al > 8); y0, y1, x0, x1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1; q = np.dstack([im, al])[y0:y1, x0:x1]
        if n == 'papel': q = q[::-1, ::-1]   # estaba de cabeza en la repisa
        q = cv2.resize(q, None, fx=2, fy=2, interpolation=cv2.INTER_CUBIC); c = q[..., :3].astype(np.float32); c += .55 * (c - cv2.GaussianBlur(c, (0, 0), 2.2)); q[..., :3] = np.clip(c, 0, 255)
        cv2.imwrite(f'{SALE}/{n}.png', q); print(n, q.shape[1::-1])
