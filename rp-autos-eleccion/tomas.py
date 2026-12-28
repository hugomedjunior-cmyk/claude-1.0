"""Prepara las tomas: saca los cuadros, sigue cada vehículo y sube la nitidez juntando cuadros reales vecinos (no hay IA generativa).

  python3 tomas.py [toma ...]     prepara todas las tomas o solo las que se nombren"""
import json, subprocess, sys
from concurrent.futures import ProcessPoolExecutor, ThreadPoolExecutor
from functools import lru_cache
from pathlib import Path
import cv2
import numpy as np
from scipy.interpolate import PchipInterpolator
from scipy.signal import savgol_filter

AQUI = Path(__file__).resolve().parent; TRAB = AQUI / 'trabajo'; FPS = 30
cv2.setNumThreads(1)
# vuelo, segundos que se usan, segundo de referencia, contorno en la referencia, recorte (ancho, alto), centro del recorte en la referencia, ampliación
TOMAS = {
    'gancho': ('frente', 6.35, 8.55, 7.0, [(898, 222), (1135, 230), (1110, 500), (905, 480)], (380, 600), (1008, 372), 3.6),
    'banda_van': ('lona', 77.5, 79.6, 78.4, [(345, 190), (505, 190), (528, 420), (376, 432)], (300, 170), (444, 338), 4.4),
    'banda_panel': ('frente', 69.3, 71.4, 70.4, [(452, 210), (683, 172), (676, 277), (588, 380), (450, 340)], (300, 170), (562, 292), 4.4),
    'banda_caja': ('avenida', 69.9, 72.0, 71.5, [(1058, 245), (1232, 250), (1222, 470), (1058, 460)], (270, 170), (1142, 385), 4.4),
    'vans': ('avenida', 78.9, 81.6, 80.3, [(610, 300), (700, 285), (845, 320), (840, 440), (715, 440)], (500, 440), (790, 352), 2.7),
    'caja_seca': ('avenida', 62.5, 65.2, 64.0, None, (300, 420), (1118, 330), 3.6),
    'reparto': ('avenida', 69.4, 71.7, 70.6, [(870, 225), (1240, 235), (1235, 470), (870, 450)], (470, 620), (1045, 340), 2.8),
    'mov': ('lona', 77.25, 80.0, 78.4, [(337, 206), (457, 184), (511, 294), (528, 378), (468, 433), (380, 430), (344, 309)], (470, 600), (446, 420), 3.0),
    'volumen': ('lona', 50.8, 53.95, 52.33, [(988, 161), (1163, 130), (1258, 166), (1233, 261), (1070, 300), (985, 230)], (430, 380), (1110, 215), 3.1),
    'calle': ('lona', 48.25, 51.0, 48.67, 'piso', (520, 720), (752, 360), 2.2),
}
# esquinas de la caja de carga leídas a ojo: segundo → frente arriba izq, frente arriba der, fondo arriba der, fondo arriba izq, frente abajo der, fondo abajo der
CAJA = {51.5: [(889, 166), (969, 202), (1130, 172), (1054, 141), (947, 293), (1104, 260)], 52.33: [(988, 161), (1094, 201), (1260, 166), (1163, 130), (1069, 308), (1233, 261)],
        53.0: [(983, 147), (1115, 185), (1267, 143), (1148, 111), (1083, 305), (1233, 248)], 53.6: [(987, 115), (1139, 155), (1272, 111), (1133, 81), (1099, 291), (1233, 228)]}


TIERRA = [(300, 325), (338, 325), (372, 445), (470, 440), (545, 420), (560, 385), (640, 470), (640, 505), (300, 520)]      # tierra libre frente a la van


def n(s): return int(round(s * FPS))
def saca(k):
    v, a, b, *_ = TOMAS[k]; d = TRAB / 'cuadros' / k; d.mkdir(parents=True, exist_ok=True); i0 = n(a) - 6; N = n(b) + 6 - i0
    if len(list(d.glob('*.png'))) >= N: return
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', f'{max(i0 / FPS - .001, 0):.4f}', '-i', str(AQUI / 'tomas' / f'{v}.mp4'), '-frames:v', str(N), '-start_number', str(i0), str(d / '%05d.png')], check=True)
@lru_cache(40)
def lee(k, i): return cv2.imread(str(TRAB / 'cuadros' / k / f'{i:05d}.png'))
def gris(k, i): return cv2.cvtColor(lee(k, i), cv2.COLOR_BGR2GRAY)


LK = dict(winSize=(25, 25), maxLevel=4, criteria=(3, 40, .01))
def sigue(k, ref, a, b, pol, plano=False):
    """Transformación de la referencia a cada cuadro: afín para un vehículo, homografía para el piso."""
    piso = pol == 'piso'; plano = plano or piso; g0 = gris(k, ref); pol = np.array([(0, 0), (1280, 0), (1280, 720), (0, 720)] if piso else pol, float); sal = {ref: np.eye(3)}
    def puntos(g, M): m = np.zeros_like(g); q = cv2.perspectiveTransform(pol[None].astype(np.float32), M)[0]; cv2.fillPoly(m, [np.int32(q)], 255); return cv2.goodFeaturesToTrack(g, 500 if plano else 160, .003 if plano and not piso else .01, 12 if piso else 5, mask=m)
    for paso in (1, -1):
        g, i = g0, ref
        while (i < b if paso > 0 else i > a):
            p = puntos(g, sal[i]); i += paso; h = gris(k, i); q, o1, _ = cv2.calcOpticalFlowPyrLK(g, h, p, None, **LK); v, o2, _ = cv2.calcOpticalFlowPyrLK(h, g, q, None, **LK); bien = (o1 & o2).ravel().astype(bool) & (np.abs(v - p).max((1, 2)) < .7)
            if plano: M = cv2.findHomography(p[bien], q[bien], cv2.RANSAC, 1.5)[0]
            else: M = np.vstack([cv2.estimateAffine2D(p[bien], q[bien], ransacReprojThreshold=1.5)[0], [0, 0, 1]])
            sal[i] = M @ sal[i - paso]; sal[i] /= sal[i][2, 2]; g = h
    ks = sorted(sal); T = np.array([sal[i].ravel() for i in ks]); T = savgol_filter(T, min(11, (len(ks) - 1) // 2 * 2 + 1), 2, axis=0); return {i: t.reshape(3, 3) for i, t in zip(ks, T)}
def mueve(M, p): return cv2.perspectiveTransform(np.asarray(p, np.float64).reshape(1, -1, 2), np.asarray(M, np.float64))[0]


def fusion(k, i, x0, y0, w, h, z, N=4, sig=16.):
    """Alinea los 2N cuadros vecinos con flujo óptico, los promedia ya ampliados y recupera filo."""
    m = 24; X0, Y0 = max(int(x0) - m, 0), max(int(y0) - m, 0); X1, Y1 = min(int(x0 + w) + m, 1280), min(int(y0 + h) + m, 720); W, H = round(w * z), round(h * z)
    gx, gy = [a.astype(np.float32) for a in np.meshgrid((np.arange(W) + .5) / z - .5 + x0, (np.arange(H) + .5) / z - .5 + y0)]; ref = lee(k, i)[Y0:Y1, X0:X1]; g0 = cv2.cvtColor(ref, cv2.COLOR_BGR2GRAY)
    base = cv2.remap(ref, gx - X0, gy - Y0, cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE).astype(np.float32); ac, pe = base.copy(), np.ones((H, W, 1), np.float32); dis = cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM)
    for d in [d for d in range(-N, N + 1) if d]:
        im = lee(k, i + d); f = cv2.GaussianBlur(dis.calc(g0, cv2.cvtColor(im[Y0:Y1, X0:X1], cv2.COLOR_BGR2GRAY), None), (0, 0), 1.5); F = cv2.remap(f, gx - X0, gy - Y0, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
        r = cv2.remap(im, gx + F[..., 0], gy + F[..., 1], cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE).astype(np.float32); c = cv2.resize(np.abs(r - base).mean(2), None, fx=.25, fy=.25, interpolation=cv2.INTER_AREA)
        p = cv2.resize(np.exp(-(cv2.GaussianBlur(c, (0, 0), z * .2) / sig) ** 2), (W, H))[..., None]; ac += r * p; pe += p
    o = ac / pe
    for s, a in ((z * .55, 1.15), (z * 1.3, .45)): o = o + a * (o - cv2.GaussianBlur(o, (0, 0), s))
    return np.clip(o, 0, 255).astype(np.uint8)


def _uno(a): k, i, x, y, w, h, z = a; cv2.imwrite(str(TRAB / 'hd' / k / f'{i:05d}.jpg'), fusion(k, i, x, y, w, h, z), [1, 95])
def plan(k):
    """Recorrido de cámara (sigue al vehículo) y seguimiento de cada cuadro."""
    v, a, b, r, pol, (w, h), c, z = TOMAS[k]; i0, i1, ref = n(a), n(b), n(r)
    if pol is None: pol = [(c[0] - 90, c[1] - 90), (c[0] + 90, c[1] - 90), (c[0] + 90, c[1] + 110), (c[0] - 90, c[1] + 110)]
    T = sigue(k, ref, i0, i1, pol); ks = list(range(i0, i1 + 1)); C = np.array([mueve(T[i], [c])[0] for i in ks]); C = savgol_filter(C, 15, 2, axis=0); C[:, 0] = np.clip(C[:, 0], w / 2, 1280 - w / 2); C[:, 1] = np.clip(C[:, 1], h / 2, 720 - h / 2)
    e = dict(i0=i0, i1=i1, ref=ref, w=w, h=h, z=z, centro={i: c_.tolist() for i, c_ in zip(ks, C)}, T={i: T[i].ravel().tolist() for i in ks})
    if k == 'mov': G = sigue(k, ref, i0, i1, TIERRA, True); e['G'] = {i: G[i].ravel().tolist() for i in ks}      # el piso se mueve distinto que la van: se sigue aparte
    if k == 'volumen':                                                     # esquinas: seguimiento más la corrección leída a ojo en cuatro cuadros
        kk = [n(s) for s in CAJA]; ref_ = np.array(CAJA[52.33], float); res = np.array([np.array(q, float) - mueve(T[i], ref_) for i, q in zip(kk, CAJA.values())]).reshape(len(kk), -1); f = PchipInterpolator(kk, res)
        e['esq'] = {i: (mueve(T[i], ref_) + f(np.clip(i, kk[0], kk[-1])).reshape(-1, 2)).tolist() for i in ks}
    return e


def main():
    ks = sys.argv[1:] or list(TOMAS); (TRAB / 'hd').mkdir(parents=True, exist_ok=True); f = TRAB / 'plan.json'
    with ThreadPoolExecutor(3) as ex: list(ex.map(saca, ks))
    with ProcessPoolExecutor(4) as ex:
        p = json.loads(f.read_text()) if f.exists() else {}; p.update(dict(zip(ks, ex.map(plan, ks)))); f.write_text(json.dumps(p)); t = []
        for k in ks:
            e = p[k]; (TRAB / 'hd' / k).mkdir(exist_ok=True); w, h, z = e['w'], e['h'], e['z']; t += [(k, i, x - w / 2, y - h / 2, w, h, z) for i, (x, y) in ((int(i), c) for i, c in e['centro'].items())]
        list(ex.map(_uno, t, chunksize=4))
    print('listas:', ' '.join(ks))


if __name__ == '__main__': main()
