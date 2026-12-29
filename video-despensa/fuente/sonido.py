"""Música norteña ligera (112.5 por minuto) y efectos del video de la reata, todo hecho por código. sonido.py salida.wav"""
import sys, wave
import numpy as np
from scipy.signal import butter, fftconvolve, sosfilt
SR, B = 48000, 60 / 112.5; DUR = 34 * B; N = int(round(SR * DUR)); mus, efe, eco = (np.zeros((N, 2)) for _ in range(3)); rng = np.random.default_rng(21)
T = lambda d: np.arange(int(d * SR)) / SR; R = lambda d: rng.standard_normal(int(d * SR)); nota = lambda m: 440 * 2 ** ((m - 69) / 12)
def F(x, lo=None, hi=None): return sosfilt(butter(2, [lo, hi] if lo and hi else lo or hi, 'band' if lo and hi else 'high' if lo else 'low', fs=SR, output='sos'), x)
def orilla(x, a=.004, z=.03): t = np.arange(len(x)) / SR; return x * np.minimum(t / a, 1) * np.clip((len(x) / SR - t) / z, 0, 1)
def pon(bus, b, x, g=1., pan=0., mueve=None):
    """Pone x en el beat b. mueve=(de, a) lo pasea de un lado al otro."""
    i = int(round(b * B * SR)); a = max(0, -i); i = max(i, 0); x = x[a:N - i + a]; p = np.linspace(*mueve, len(x)) if mueve else pan; bus[i:i + len(x), 0] += x * g * np.cos((p + 1) * np.pi / 4) * 1.414; bus[i:i + len(x), 1] += x * g * np.sin((p + 1) * np.pi / 4) * 1.414
# ---- instrumentos ----
def tuba(m, d): t = T(d); f = nota(m) * (1 + .010 * np.exp(-t * 40)); ph = 2 * np.pi * np.cumsum(f) / SR; return orilla(F(sum(np.sin(k * ph + .3 * k) / k ** 1.15 * np.exp(-t * (1.2 + .8 * k)) for k in range(1, 8)), 35, 900), .012, .05)
def cuerda(m, d=.5, brillo=5600):
    n = int(SR / nota(m)); y = np.zeros(int(d * SR)); y[:n] = F(rng.uniform(-1, 1, n), None, brillo)
    for i in range(n, len(y), n): p = y[i - n:i]; q = .497 * (p + np.roll(p, 1)); y[i:i + n] = q[:len(y) - i]
    return orilla(y, .001, .05)
def acordeon(m, d, fuerza=1.):
    t = T(d); vib = 1 + .0025 * np.sin(2 * np.pi * 5.6 * t) * np.minimum(t / .25, 1); x = 0
    for c, a in ((-.0045, .8), (0, 1.), (.0048, .8)):   # tres lengüetas apenas desafinadas
        ph = 2 * np.pi * np.cumsum(nota(m) * (1 + c) * vib) / SR; x = x + a * sum(np.sin(k * ph + m * k + c * 900) * (1 if k % 2 else .62) / k ** .95 for k in range(1, 13) if nota(m) * k < 9000)
    return orilla(F(x, 220, 5200) * (.82 + .18 * np.exp(-t * 7)), .014, .035) * fuerza * .22
def bombo(): t = T(.26); return np.sin(2 * np.pi * (54 * t + 40 * (1 - np.exp(-t * 36)) / 18)) * np.exp(-t * 15) * np.minimum(t / .002, 1)
def tarola(d=.13): t = T(d); return (F(R(d), 1500, 8500) * .8 + np.sin(2 * np.pi * 205 * t) * .5) * np.exp(-t * 30) * np.minimum(t / .001, 1)
def platillo(d=.05): t = T(d); return F(R(d), 7000) * np.exp(-t * 75)
def palma(): t = T(.16); return sum(np.where(t > k, F(R(.16), 900, 3800) * np.exp(-np.maximum(t - k, 0) * 60), 0) for k in (0, .011, .022))
G, C, D, D7 = (55, 59, 62, 67), (60, 64, 67, 72), (57, 62, 66, 69), (57, 60, 62, 66); BA = {G: (43, 38), C: (48, 43), D: (50, 45), D7: (50, 45)}
arm = [G] * 2 + [D7] * 2 + [G] * 4 + [C] * 4 + [None] * 4 + [G] * 2 + [C] * 2 + [C] * 2 + [D7] * 2 + [G] * 2 + [C] + [D7] + [G] + [D7] * 2 + [G] * 7
for b, ac in enumerate(arm):
    if ac is None or b > 28: continue
    lleno = b >= 4; i, q = BA[ac]
    pon(mus, b, tuba(i if b % 2 == 0 else q, .44), .62 if lleno else .48); pon(mus, b, bombo(), .55 if lleno else .30)
    if b == 28: continue
    for k in ((.5,) if b % 2 == 0 else (.5, .75)):
        for j, m in enumerate(ac): pon(mus, b + k + .012 * j, cuerda(m + 12 * (j == 0), .34), .20, .32)
        pon(mus, b + k, tarola(), .16 if lleno else .09, .12)
    pon(mus, b + .5, platillo(), .09, -.3); lleno and pon(mus, b + .25, platillo(), .045, -.3); lleno and pon(mus, b + .75, platillo(), .045, -.3)
    if b < 4: pon(mus, b + .5, palma(), .20, -.2); pon(eco, b + .5, palma(), .08, -.2)
# sala de cine: un latido grave y una cuerda que sube la tensión
for b, m in ((12, 38), (13, 38), (14, 38), (14.5, 40), (15, 42), (15.5, 45)): pon(mus, b, tuba(m, .40), .42); pon(mus, b, bombo(), .28)
for k in range(12): pon(mus, 14 + k / 6, cuerda(62 + (k % 3) * 4, .20), .05 + .012 * k, .3)
mel = [(0, 74, .5), (.5, 71, .5), (1, 74, .5), (1.5, 79, 1), (2.5, 78, .5), (3, 76, .5), (3.5, 74, .5),
       (4, 79, 1), (5, 83, .5), (5.5, 81, .5), (6, 79, .5), (6.5, 78, .5), (7, 79, 1), (8, 76, .5), (8.5, 79, .5), (9, 84, 1), (10, 83, .5), (10.5, 81, .5), (11, 79, 1),
       (16, 79, .5), (16.5, 83, .5), (17, 86, 1), (18, 84, .5), (18.5, 83, .5), (19, 81, 1), (20, 84, .5), (20.5, 83, .5), (21, 84, .5), (21.5, 79, .5), (22, 81, .5), (22.5, 78, .5), (23, 81, 1),
       (24, 83, .5), (24.5, 83, .5), (25, 84, .5), (25.5, 84, .5), (26, 86, 1), (27, 84, .5), (27.5, 81, .5), (28, 78, .5)]
ter = {74: 71, 71: 67, 79: 76, 78: 74, 76: 72, 83: 79, 81: 78, 84: 81, 86: 83}
for b, m, d in mel: h = {8 <= b < 12: {79: 76, 76: 72, 84: 79, 83: 79, 81: 77}}.get(True, ter).get(m, m - 3); v = 1 if b >= 4 else .8; pon(mus, b, acordeon(m, d * B * .90, v), .44, -.22); pon(mus, b, acordeon(h, d * B * .90, v), .30, -.10); pon(eco, b, acordeon(m, d * B * .9, v), .10, .4)
# remate norteño: tan, tan
for b, ms, ba in ((28.5, (67, 71, 74, 79), 43), (30, (66, 69, 72, 74), 38), (30.5, (67, 71, 74, 79), 43)):
    d = .20 if b == 30 else .30 if b == 28.5 else 1.15; pon(mus, b, tuba(ba, d + .1), .75); pon(mus, b, bombo(), .7); pon(mus, b, tarola(), .22)
    for m in ms: pon(mus, b, acordeon(m, d), .28, -.15); pon(mus, b, cuerda(m, min(d + .5, 1.3)), .24, .3); pon(eco, b, acordeon(m, d), .10)
# ---- efectos ----
def barrido(d, lo=260, hi=2800, pico=.55):
    t = T(d); n = R(d); o = np.zeros_like(n)
    for k in range(7): fc = lo * (hi / lo) ** (k / 6); o += F(n, fc * .7, fc * 1.4) * np.exp(-((t / d - (.15 + .7 * k / 6)) / .17) ** 2)
    e = np.where(t / d < pico, (t / d / pico) ** 1.6, np.clip((1 - t / d) / (1 - pico), 0, 1) ** 1.3); return o * e
def pop(a=330, b=900, d=.10): t = T(d); return np.sin(2 * np.pi * np.cumsum(a + (b - a) * np.minimum(t / .05, 1)) / SR) * np.exp(-t * 38) * np.minimum(t / .002, 1)
def golpe(f=90, d=.30): t = T(d); return (np.sin(2 * np.pi * (f * t + 18 * (1 - np.exp(-t * 30)) / 30)) * np.exp(-t * 17) + .3 * F(R(d), None, 900) * np.exp(-t * 45)) * np.minimum(t / .002, 1)
def cristal(f, d=.35): t = T(d); return sum(a * np.sin(2 * np.pi * f * m * t + p) * np.exp(-t * k) for m, a, k, p in ((1, 1, 15, 0), (2.32, .55, 22, 1), (4.1, .3, 36, 2))) * np.minimum(t / .001, 1)
def lata(f=620, d=.35): t = T(d); return (sum(a * np.sin(2 * np.pi * f * m * t) * np.exp(-t * k) for m, a, k in ((1, 1, 20), (1.51, .7, 26), (2.63, .5, 34), (3.9, .3, 48))) + .5 * F(R(d), 1200, 6000) * np.exp(-t * 80)) * np.minimum(t / .001, 1)
def gotita(f=900): t = T(.16); return np.sin(2 * np.pi * np.cumsum(f * (1 + 1.4 * np.minimum(t / .06, 1) ** 2)) / SR) * np.exp(-t * 34) * np.minimum(t / .002, 1)
def cruje(d, n=30, lo=900, hi=6500):
    x = np.zeros(int(d * SR))
    for _ in range(n): i = int(rng.random() * (len(x) - 900)); x[i:i + 700] += rng.uniform(.3, 1) * R(700 / SR)[:700] * np.exp(-np.arange(700) / rng.uniform(40, 170))
    return F(x, lo, hi)
def aprieta(d=.10):   # la reata corriendo por la honda
    t = T(d); return F(R(d), 1400, 6000) * (.4 + .6 * (np.sin(2 * np.pi * np.cumsum(70 + 190 * t / d) / SR) > 0)) * (t / d) ** 1.2 * np.minimum((d - t) / .008, 1)
def truena_(): t = T(.09); return (F(R(.09), 500, 5200) * np.exp(-t * 85) * 1.4 + np.sin(2 * np.pi * 420 * t) * np.exp(-t * 60) * .5) * np.minimum(t / .0008, 1)
def e(b, x, g=1., pan=0., mueve=None, sala=0.): pon(efe, b, x, g, pan, mueve); sala and pon(eco, b, x, g * sala, pan)
def lazo(b0, b1, de=-.8): e(b0, barrido((b1 - b0) * B, 300, 2400, .7), .50, mueve=(de, 0)); e(b1 - .10 / B, aprieta(), .34); e(b1, golpe(105, .22), .42); e(b1, F(R(.05), 1500, 7000) * np.exp(-T(.05) * 90), .30)
for k in range(4): e(k * .87 - .12, barrido(.87 * B * .9, 240, 1500, .5), .34, mueve=((-.6, .6), (.6, -.6))[k % 2])   # floreo
e(.42, barrido(.40, 400, 3400), .42, mueve=(.4, -.6)); e(1.18, golpe(88), .50); e(1.18, F(R(.05), 1500, 7000) * np.exp(-T(.05) * 90), .30)
for j, b in enumerate((2.90, 2.95, 3.02, 3.06, 3.10, 3.16)): e(b, pop(260 + 55 * j, 760 + 90 * j), .26, (0, -.5, .5, .3, -.4, -.6)[j])
e(3.05, barrido(1.05 * B, 180, 3000, .8), .62); e(4.08, golpe(76), .55)
e(5.0, lata(560), .26, -.3); e(5.0, golpe(95), .5, -.2); e(5.02, cruje(.75, 70, 1400, 7000), .16, -.1)
for j in range(12): e(5.05 + .055 * j, pop(700 + 90 * (j * 5 % 7), 1300), .07, np.sin(j * 2.1) * .6)
lazo(6.0, 7.0); e(7.0, lata(700, .25), .13, .2); e(7.45, barrido(.66 * B, 350, 3200), .60, mueve=(.4, -.9))
e(8.05, cristal(1150, .3), .12); e(8.05, golpe(100), .40); e(8.62, barrido(.48 * B, 300, 1600), .28)
for b, f in ((9.5, 720), (10, 860), (10.5, 960)): e(b, gotita(f), .40, sala=.5); t = T(.5); e(b + .06, F(R(.5), 3600, 11000) * np.exp(-t * 7) * np.minimum(t / .02, 1), .050)
lazo(10.35, 11.0, .8); t = T(.86 * B); e(11.12, orilla(np.sin(2 * np.pi * np.cumsum(420 * (.16 ** (t / t[-1]))) / SR) * (t / t[-1]) ** .8, .02, .02), .36); e(11.45, barrido(.55 * B, 1800, 140, .9), .40); e(11.98, golpe(52, .55), .85, sala=.5)
t = T(3.7 * B); e(12.05, F(np.sign(np.sin(2 * np.pi * 21 * t)) * .5 + R(3.7 * B) * .5, 1500, 4200) * (.5 + .5 * np.sin(2 * np.pi * 21 * t)) * np.minimum(t / .1, 1) * np.clip((t[-1] - t) / .3, 0, 1), .030, .3)   # proyector
e(12.35, cruje(.16, 26), .34); e(12.35, golpe(92), .42)
for j, b in enumerate((12.75, 13.25, 13.5, 13.75, 14.0, 14.25, 14.5, 14.62, 14.75, 14.87)): e(b, truena_(), .40, np.sin(j * 2.3) * .6, sala=.35)
lazo(14.0, 14.9)
for j in range(46): q = (j / 46) ** .8; e(15.0 + .72 * q, truena_(), .34 * (1 - .4 * q), np.sin(j * 1.9) * .8, sala=.2)
e(15.0, golpe(62, .5), .75); e(14.95, barrido(.6 * B, 250, 3000), .45); e(16.0, barrido(.75 * B, 2200, 220, .3), .46); e(16.0, cruje(.42, 60, 700, 4500), .26)
e(16.14, golpe(84), .45); e(16.14, cruje(.12, 20), .22); e(17.02, barrido(.46 * B, 300, 1800), .34, mueve=(-.2, .1)); e(17.5, golpe(108, .22), .46); e(17.62, cruje(.80 * B, 44, 500, 3000), .22, mueve=(-.3, .3)); e(17.62, barrido(.80 * B, 220, 1000), .24); e(18.42, pop(300, 700), .24)
lazo(18.45, 19.15, .8); e(19.45, barrido(.66 * B, 350, 3200), .60, mueve=(-.2, .9))
e(20.12, golpe(82), .55); e(20.12, cristal(980, .4), .13)
for i in range(12): e(20.35 + .125 * i + .34, cristal(1900 + 230 * (i * 5 % 8), .26), .085, np.sin(i * 2.4) * .7, sala=.25); e(20.35 + .125 * i + .34, golpe(160, .1), .13, np.sin(i * 2.4) * .7)
t = T(.72 * B); e(21.42, sum(np.sin(2 * np.pi * f * t) for f in (2300, 3150)) * (np.sin(2 * np.pi * 27 * t) > .3) * np.sin(np.pi * t / t[-1]), .045)   # titiritar
lazo(22.2, 23.05, .6); e(23.4, barrido(.72 * B, 260, 3800, .6), .62); e(24.06, golpe(74), .60)
for j, (b, p) in enumerate(((24.25, -.35), (24.5, .45), (24.75, .05), (25.0, -.45), (25.25, .3), (25.5, -.1))): e(b - .28, barrido(.28 * B, 900, 300), .20, p); e(b, golpe(112 - 5 * j, .22), .46, p); (e(b, lata(600 + 90 * (j == 5), .25), .16, p) if j in (3, 5) else e(b, cristal(1250, .2), .07, p) if j in (1, 2) else e(b, cruje(.09, 14), .22, p))
e(26.97, pop(420, 1250), .36); e(27.45, barrido(.4 * B, 250, 1400), .30); lazo(27.7, 28.45)
for j, f in enumerate((1568, 1976, 2349)): e(28.55 + .10 * j, cristal(f, .5), .05, -.3 + .3 * j, sala=.6)
# ---- mezcla: la música se agacha en los golpes, cuarto pequeño y tope suave ----
ir = np.stack([F(R(.55), 400, 6000) * np.exp(-T(.55) * 9) for _ in (0, 1)], 1); ir /= np.sqrt((ir ** 2).sum(0)); cuarto = np.stack([fftconvolve(eco[:, k], ir[:, k])[:N] for k in (0, 1)], 1)
nivel = np.sqrt(np.maximum(sosfilt(butter(1, 9, fs=SR, output='sos'), (efe ** 2).mean(1)), 0)); baja = 1 - .34 * np.clip(nivel / .16, 0, 1)
np.savez_compressed(sys.argv[1] + '.npz', mus=mus[::8].astype(np.float32), efe=efe[::8].astype(np.float32)) if len(sys.argv) > 2 else None
m = mus * .40 * baja[:, None] + efe * 1.0 + cuarto * .55; m = np.stack([F(m[:, k], 32) for k in (0, 1)], 1); m = np.tanh(m * 1.25); m *= .80 / np.abs(m).max(); q = int(.3 * SR); m[-q:] *= np.linspace(1, 0, q)[:, None]
w = wave.open(sys.argv[1], 'wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(m, -1, 1) * 32767).astype('<i2').tobytes()); w.close()
f = lambda x: round(20 * np.log10(np.sqrt((x ** 2).mean()) + 1e-9), 1); print('segundos', N / SR, '| música', f(mus), '| efectos', f(efe), '\nRMS por 2 beats:', [f(m[int(i * B * SR):int((i + 2) * B * SR)]) for i in range(0, 34, 2)])
