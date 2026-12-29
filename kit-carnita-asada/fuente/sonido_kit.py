"""Música y efectos del Kit Carnita Asada, hechos por código (100 BPM, cumbia ligera). sonido_kit.py salida.wav"""
import sys, wave
import numpy as np
from scipy.signal import butter, sosfilt
SR, DUR, B = 48000, 22.8, .6
N = int(SR * DUR); mus, efe = np.zeros((N, 2)), np.zeros((N, 2)); rng = np.random.default_rng(11)
T = lambda d: np.arange(int(d * SR)) / SR; R = lambda d: rng.standard_normal(int(d * SR))
def F(x, lo=None, hi=None): return sosfilt(butter(2, [lo, hi] if lo and hi else lo or hi, 'band' if lo and hi else 'high' if lo else 'low', fs=SR, output='sos'), x)
def pon(bus, t, x, g=1., pan=0.):
    i = int(t * SR); a = max(0, -i); x = x[a:N - max(i, 0) + a]; i = max(i, 0); bus[i:i + len(x), 0] += x * g * np.cos((pan + 1) * np.pi / 4) * 1.414; bus[i:i + len(x), 1] += x * g * np.sin((pan + 1) * np.pi / 4) * 1.414
nota = lambda m: 440 * 2 ** ((m - 69) / 12)
# ---- instrumentos ----
def bombo(): t = T(.30); return np.sin(2 * np.pi * (52 * t + 34 * (1 - np.exp(-t * 34)) / 17)) * np.exp(-t * 14) * np.minimum(t / .002, 1)
def guiro(d): t = T(d); return F(R(d), 2600, 7500) * (.35 + .65 * (np.sin(2 * np.pi * 62 * t) > .2)) * np.sin(np.pi * np.minimum(t / d, 1)) ** .6
def campana(): t = T(.16); return (np.sin(2 * np.pi * 812 * t) + .7 * np.sin(2 * np.pi * 1217 * t)) * np.exp(-t * 32) * np.minimum(t / .001, 1)
def bajo(m, d): t = T(d); f = nota(m); return F(sum(np.sin(2 * np.pi * f * k * t) / k for k in (1, 2, 3, 4)), None, 700) * np.exp(-t * 3.2) * np.minimum(t / .006, 1) * np.minimum((d - t) / .03, 1)
def acorde(ms, d, brillo=3200):
    t = T(d); x = sum(sum(np.sin(2 * np.pi * nota(m) * (1 + c) * k * t + m + k) / k ** .9 for k in range(1, 9)) for m in ms for c in (-.0022, .0022)); return F(x, 180, brillo) * np.minimum(t / .012, 1) * np.minimum((d - t) / .04, 1) / len(ms) * .5
def cuerda(m, d=.9):
    n = int(SR / nota(m)); y = np.zeros(int(d * SR)); y[:n] = F(rng.uniform(-1, 1, n), None, 5200)
    for i in range(n, len(y), n): p = y[i - n:i]; q = .497 * (p + np.roll(p, 1)); y[i:i + n] = q[:len(y) - i]
    return y * np.minimum((d - T(d)) / .05, 1)
G, C, D = (55, 59, 62, 67), (60, 64, 67, 72), (57, 62, 66, 69); bajos = {G: (43, 50), C: (48, 43), D: (50, 45)}
arm = [G] * 4 + [C] * 4 + [D] * 3 + [G] * 3 + [C] * 3 + [G] * 2 + [D] * 2 + [G] * 3 + [C] * 2 + [D] * 3 + [G] * 2 + [C] * 2 + [D] * 2 + [G] * 3
for b, ac in enumerate(arm):
    t = b * B; lleno = b >= 11; alto = b in (10,)
    if alto: continue   # silencio de un tiempo: la troca se frena
    if b < 37: pon(mus, t, bombo(), .80 if lleno else .5); pon(mus, t, guiro(.20), .13, .3); pon(mus, t + .30, guiro(.09), .10, .3); pon(mus, t + .45, guiro(.09), .12, .3)
    pon(mus, t, bajo(bajos[ac][b % 2], .5), .30); b % 2 and b < 37 and pon(mus, t + .45, bajo(bajos[ac][0], .16), .20)
    if lleno and b < 37: pon(mus, t, campana(), .055, -.4); pon(mus, t + .3, acorde([m + 12 for m in ac[:3]], .16), .20, -.25)
    for j, m in enumerate(ac): pon(mus, t + .30 + .008 * j, cuerda(m, .5), .16, .35)
mel = [(11, 79, .5), (11.5, 78, .5), (12, 79, .5), (12.5, 83, 1), (14, 84, .5), (14.5, 83, .5), (15, 81, .5), (15.5, 79, 1), (29, 84, .5), (29.5, 83, .5), (30, 81, .5), (30.5, 84, .5), (31, 81, .5), (31.5, 78, .5), (32, 81, 1), (33.5, 83, .5), (34, 86, .5), (34.5, 83, .5), (35, 79, .5)]
for b, m, d in mel: pon(mus, b * B, acorde([m], d * B * .92, 4200), .17, -.15)
pon(mus, 36 * B, acorde([67, 71, 74, 79], 1.1), .34); pon(mus, 36 * B, bajo(43, 1.1), .42); pon(mus, 36 * B, bombo(), .9)
# ---- efectos ----
def barrido(d, lo=260, hi=2800):
    t = T(d); n = R(d); o = np.zeros_like(n)
    for k in range(7): fc = lo * (hi / lo) ** (k / 6); o += F(n, fc * .7, fc * 1.4) * np.exp(-((t / d - (.2 + .6 * k / 6)) / .17) ** 2)
    return o * np.sin(np.pi * t / d) ** 1.3
def pop(a=330, b=900, d=.10): t = T(d); return np.sin(2 * np.pi * np.cumsum(a + (b - a) * np.minimum(t / .05, 1)) / SR) * np.exp(-t * 38) * np.minimum(t / .002, 1)
def golpe(f=90, d=.30): t = T(d); return (np.sin(2 * np.pi * (f * t + 18 * (1 - np.exp(-t * 30)) / 30)) * np.exp(-t * 17) + .3 * F(R(d), None, 900) * np.exp(-t * 45)) * np.minimum(t / .002, 1)
def cristal(f, d=.35): t = T(d); return sum(a * np.sin(2 * np.pi * f * m * t + p) * np.exp(-t * k) for m, a, k, p in ((1, 1, 15, 0), (2.32, .55, 22, 1), (4.1, .3, 36, 2))) * np.minimum(t / .001, 1)
def filo(d=.5): t = T(d); return (sum(np.sin(2 * np.pi * f * t + f) for f in (3150, 4270, 5630, 7350)) * .25 + .5 * F(R(d), 5000)) * np.exp(-t * 9) * np.minimum(t / .03, 1)
def lapiz(d): t = T(d); return F(R(d), 1800, 5200) * (.5 + .5 * np.sin(2 * np.pi * 17 * t)) * np.minimum(t / .03, 1) * np.minimum((d - t) / .03, 1)
def giro(d): t = T(d); f = 180 + 700 * (t / d) ** 1.6; return (np.sin(2 * np.pi * np.cumsum(f) / SR) * .5 + F(R(d), 700, 3200) * .8) * (.5 + .5 * np.sin(2 * np.pi * np.cumsum(6 + 14 * t / d) / SR)) * np.minimum(t / .05, 1) * np.minimum((d - t) / .04, 1)
def chispas(d, p=.9975): t = T(d); return F((rng.random(len(t)) > p) * rng.standard_normal(len(t)) * 7, 1500, 9000)
e = lambda *a, **k: pon(efe, *a, **k)
e(0, giro(.36), .30); e(.32, golpe(80), .55); t = T(1.75); e(.35, (F(R(1.75), 3800) * .35 + chispas(1.75) * .8) * np.exp(-t * .8) * np.minimum((1.75 - t) / .3, 1), .13)
e(2.02, barrido(.30), .5); e(2.28, golpe(95), .5)
for j in range(6): e(2.30 + .07 * j, chispas(.12, .985) * np.exp(-T(.12) * 22), .22, (-1) ** j * .4)
e(3.24, barrido(.22), .35)
for j in range(5): t = T(.34); a = 3.42 + .13 * j; e(a, pop(900 - 60 * j, 420), .34, (-.5, -.6, .4, .3, 0)[j]); e(a + .05, np.sin(2 * np.pi * np.cumsum(900 * np.exp(-t * 4)) / SR) * np.exp(-t * 6) * np.minimum(t / .01, 1), .07, (-.5, -.6, .4, .3, 0)[j])
e(3.84, golpe(75), .55)
t = T(1.35); e(4.80, F(sum(((np.cumsum(52 + 46 * np.sin(np.pi * np.minimum(t / 1.35, 1)))) / SR * k) % 1 - .5 for k in (1, 2)), 60, 900) * np.minimum(t / .1, 1) * np.minimum((1.35 - t) / .12, 1), .20, -.2)
t = T(.30); e(6.02, (np.sin(2 * np.pi * np.cumsum(1500 - 900 * t) / SR) * .3 + F(R(.30), 900, 3600)) * np.sin(np.pi * t / .30), .20, .2); e(5.86, golpe(80), .55)
e(6.55, barrido(.42, 200, 3600), .6); e(6.92, golpe(85), .5); e(7.2, barrido(1.1, 180, 1200), .30); e(8.05, lapiz(.58), .16, -.3); e(8.68, barrido(.24), .35); e(8.74, filo(), .30); e(9.02, golpe(85), .5); e(9.32, filo(.4), .20, -.5); e(9.40, filo(.4), .20, .5)
e(10.16, barrido(.32), .55); e(10.30, lapiz(.25), .16); e(10.56, pop(), .40); e(10.70, golpe(90), .4); e(11.10, golpe(62, .4), .7)
for j in range(10): t = T(.105); e(11.36 + .086 * j, F(R(.105), (1700, 2500)[j % 2], 7200) * np.sin(np.pi * t / .105) ** .7, .42, -.6 + 1.2 * j / 9)
for j, f in enumerate((1980, 2640, 3520)): e(12.24 + .06 * j, cristal(f), .07, -.2 + .2 * j)
e(12.56, barrido(.30), .5); e(12.86, giro(.68), .26, -.4); e(13.00, giro(.68), .26, .4); e(13.54, pop(), .42, -.4); e(13.68, pop(420, 1100), .42, .4); e(13.86, golpe(90), .35)
e(14.38, barrido(.55, 1800, 220), .5); e(14.82, lapiz(.24), .16); e(15.06, golpe(78), .6)
for n in range(27): e(15.40 + .035 * n + .33, cristal(2100 + 260 * (n * 5 % 9), .28), .062, np.sin(n * 2.4) * .7); e(15.40 + .035 * n + .33, golpe(150, .1), .10, np.sin(n * 2.4) * .7)
t = T(1.3); e(15.75, F(R(1.3), 5200) * np.exp(-t * 2) * np.minimum(t / .15, 1), .07)
e(17.36, barrido(.42), .55); e(17.60, golpe(85), .5); e(17.62, pop(520, 1300), .22)
for j in range(5): e(17.4 + .30 + .17 * j + .06, pop(300 + 50 * j, 820 + 70 * j), .32, (-.5, .5, -.2, .2, 0)[j]); e(17.4 + .30 + .17 * j + .26, golpe(110 - 8 * j), .32, (-.5, .5, -.2, .2, 0)[j])
for j, f in enumerate((1568, 1976, 2349)): e(21.62 + .05 * j, cristal(f, .5), .06, -.3 + .3 * j)
m = np.tanh((mus * .62 + efe * .95) * 1.15); m *= .84 / np.abs(m).max(); q = int(.25 * SR); m[-q:] *= np.linspace(1, 0, q)[:, None]
w = wave.open(sys.argv[1], 'wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((m * 32767).astype('<i2').tobytes()); w.close()
f = lambda x: round(20 * np.log10(np.sqrt((x ** 2).mean()) + 1e-9), 1); print('RMS por segundo dB:', [f(m[int(i * SR):int((i + 1) * SR)]) for i in range(23)])
