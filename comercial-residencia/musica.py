"""Música y efectos del comercial, hechos por código (sin derechos de terceros). 120 golpes por minuto: cada corte cae en un golpe.
La música se va armando con cada corrección, igual que el anuncio en pantalla."""
import wave
import numpy as np
from scipy.signal import butter, sosfilt

SR, DUR, B = 48000, 24.0, .5
rng = np.random.default_rng(5)
T = lambda d: np.arange(int(d * SR)) / SR
R = lambda d: rng.standard_normal(int(d * SR))


def F(x, lo=None, hi=None): return sosfilt(butter(2, [lo, hi] if lo and hi else lo or hi, 'band' if lo and hi else 'high' if lo else 'low', fs=SR, output='sos'), x)
def nota(m): return 440 * 2 ** ((m - 69) / 12)
def orilla(x, a=.002, z=.01): t = np.arange(len(x)) / SR; return x * np.minimum(t / a, 1) * np.minimum((len(x) / SR - t) / z, 1)


# instrumentos
def bombo(g=1): t = T(.32); return orilla(np.sin(2 * np.pi * (48 * t + 5.2 * (1 - np.exp(-t * 34)))) * np.exp(-t * 11) + .25 * F(R(.32), 1500) * np.exp(-t * 260)) * g
def palma(): t = T(.22); e = sum(np.where(t >= o, np.exp(-np.maximum(t - o, 0) * k), 0) * v for o, k, v in ((0, 260, .6), (.011, 260, .7), (.023, 24, 1))); return orilla(F(R(.22), 900, 5200) * e)
def platillo(d=.06): t = T(d); return orilla(F(R(d), 7500) * np.exp(-t * 3.2 / d))
def bajo(m, d): t = T(d); f = nota(m); return orilla(np.tanh(1.8 * (np.sin(2 * np.pi * f * t) + .35 * np.sin(4 * np.pi * f * t) + .12 * np.sin(6 * np.pi * f * t))) * np.exp(-t * 2.2), .004, .03)
def marimba(m, d=.6): t = T(d); f = nota(m); return orilla(np.sin(2 * np.pi * f * t) * np.exp(-t * 7) + .32 * np.sin(2 * np.pi * f * 3.93 * t) * np.exp(-t * 22) + .10 * np.sin(2 * np.pi * f * 9.2 * t) * np.exp(-t * 48), .001, .05)
def cuerda(m, d):
    t = T(d); x = sum(((t * nota(m) * (1 + c)) % 1 * 2 - 1) for c in (-.003, 0, .004)); return orilla(F(x, 220, 2600) * np.exp(-t * 3.4), .004, .04)
def colchon(ms, d): t = T(d); return orilla(sum(np.sin(2 * np.pi * nota(m) * t + i) + .4 * np.sin(4 * np.pi * nota(m) * t) for i, m in enumerate(ms)) / len(ms), .12, .25)
# efectos
def barrido(d, a=300, b=3200):
    t = T(d); n = R(d); o = np.zeros_like(n)
    for k in range(8): fc = a * (b / a) ** (k / 7); o += F(n, fc * .7, fc * 1.4) * np.exp(-((t / d - (.15 + .7 * k / 7)) / .16) ** 2)
    return o * np.sin(np.pi * t / d) ** 1.2
def golpe(f=62, d=.45): t = T(d); return orilla(np.sin(2 * np.pi * (f * t + 6 * (1 - np.exp(-t * 26)) / 2)) * np.exp(-t * 9) + .4 * F(R(d), None, 1400) * np.exp(-t * 40))
def pop(a=330, b=900, d=.09): t = T(d); return np.sin(2 * np.pi * np.cumsum(a + (b - a) * np.minimum(t / .05, 1)) / SR) * np.exp(-t * 42) * np.minimum(t / .002, 1)
def tecla(): t = T(.03); return orilla(F(R(.03), 1800, 6500) * np.exp(-t * 190))
def tic(f=2100): t = T(.05); return orilla(np.sin(2 * np.pi * f * t) * np.exp(-t * 130) + .4 * F(R(.05), 3000) * np.exp(-t * 300), .0005)
def error(): t = T(.46); f = np.where(t < .2, 196, 147); p = 2 * np.pi * np.cumsum(f) / SR; return orilla(F(np.sign(np.sin(p)) * .6, 120, 1700) * np.where(t < .2, np.exp(-t * 5), np.exp(-(t - .2) * 6)), .004, .05)
def gas(d=1.1): t = T(d); return F(R(d), 4500) * np.exp(-t * 3) * np.minimum(t / .03, 1)
def cruje(d=.45): t = T(d); return F((rng.random(len(t)) > .996) * rng.standard_normal(len(t)) * 5, 1500, 7000) * np.exp(-t * 5)
def hervor(d=1.2): t = T(d); return F(R(d), 200, 900) * (.5 + .5 * np.sin(2 * np.pi * 6.1 * t) ** 2) * np.sin(np.pi * t / d)


def pista(salida):
    N = int(DUR * SR); mus, efe = np.zeros((N + SR, 2)), np.zeros((N + SR, 2)); duck = np.ones(N + SR)
    def pon(p, t, x, g=1., pan=0.):
        i = int(t * SR); x = x[:max(len(p) - i, 0)]; p[i:i + len(x), 0] += x * g * np.cos((pan + 1) * np.pi / 4) * 1.414; p[i:i + len(x), 1] += x * g * np.sin((pan + 1) * np.pi / 4) * 1.414
    def bom(t, g=.85):
        pon(mus, t, bombo(), g); i = int(t * SR); n = int(.24 * SR); duck[i:i + n] = np.minimum(duck[i:i + n], .45 + .55 * np.arange(n) / n)
    do, sol, lam, fa = (48, [60, 64, 67]), (43, [59, 62, 67]), (45, [60, 64, 69]), (41, [60, 65, 69]); colch = np.zeros((N + SR, 2))
    # 0-2 gancho · 2-4.5 pedido · 4.5-6 se cae todo · 6-12 se arma por capas · 12-22 completo · 22 remate
    for t in np.arange(0, 2, B): bom(t, .8)
    for t in np.arange(.25, 2, B): pon(mus, t, platillo(), .10, .3)
    for i, m in enumerate((36, 36, 39, 43)): pon(mus, i * B, bajo(m, .4), .34)
    for t in np.arange(2, 4.4, B): pon(mus, t, bajo(36 + 12 * (int(t * 2) % 2), .2), .20)
    for t in np.arange(2, 4.4, .25): pon(mus, t, platillo(.04), .06, .3)
    acordes = {6: lam, 8: fa, 10: sol, 12: do, 14: sol, 16: lam, 18: fa, 20: sol}
    for t0, (b, ac) in acordes.items():
        lleno = t0 >= 12
        for k in range(4):
            t = t0 + k * B
            if t < 11.5 or lleno: bom(t, .80 if not lleno else .95)
            if t >= 7.5 and k % 2 and t < 11.5 or lleno and k % 2: pon(mus, t, palma(), .50)
            for h in (0, .25): (t + h >= 7.5) and pon(mus, t + h, platillo(.05 if h == 0 else .11), .15 if h == 0 else .22, .35)
        ritmo = ((0, .22), (.375, .11), (.75, .22), (1., .22), (1.375, .11), (1.75, .2)) if t0 >= 9 or t0 == 8 else ((0, .3), (1, .3))
        for o, d in ritmo: (t0 + o >= 6) and pon(mus, t0 + o, bajo(b - 12 if b > 47 else b, d + .1), .28)
        if t0 >= 8:
            for o in (.25, .75, 1.25, 1.75):
                if t0 + o >= 9: [pon(mus, t0 + o, cuerda(m, .22), .075, (-.5, 0, .5)[i]) for i, m in enumerate(ac)]
        if lleno: pon(colch, t0, colchon(ac, 2.1), .11, -.2)
    # melodía: pregunta y respuesta; cierra en do
    mel = [(10.5, 67), (10.75, 71), (11, 74), (11.25, 79), (12, 76), (12.375, 79), (12.75, 76), (13, 72), (13.5, 74), (14, 74), (14.375, 79), (14.75, 74), (15, 71), (15.5, 72), (16, 72), (16.375, 76), (16.75, 81), (17, 79), (17.5, 76),
           (18, 77), (18.375, 81), (18.75, 77), (19, 72), (19.5, 74), (20, 74), (20.375, 79), (20.75, 83), (21, 81), (21.25, 79), (21.5, 74), (21.75, 71)]
    for i, (t, m) in enumerate(mel): pon(mus, t, marimba(m), .36, .25 * (-1) ** i); pon(mus, t + .1875, marimba(m, .4), .05, -.6 * (-1) ** i)
    for i, m in enumerate((48, 60, 64, 67, 72, 76, 84)): pon(mus, 22 + .018 * i, marimba(m, 1.9), .24, (i - 3) / 5)
    pon(colch, 22, colchon((48, 60, 64, 67), 1.9) * np.exp(-T(1.9) * 1.6), .22); bom(22, 1.); pon(mus, 22, bajo(36, 1.2), .42)
    mus[:, :] = mus * np.maximum(duck, .72)[:, None] + colch * duck[:, None]
    # efectos pegados a la imagen
    P = lambda t, x, g, pan=0.: pon(efe, t, x, g, pan)
    P(0, golpe(58), .7)
    for t in (.5, 1., 1.5): P(t, tic(), .20, .2)
    P(1.88, barrido(.55), .5, .3); P(2.45, tic(2600), .28, .5); P(2.2, pop(), .22)
    for i in range(24): P(2.37 + i * .0305 + rng.random() * .006, tecla(), .15 + .08 * rng.random(), -.2)
    P(3.18, pop(420, 1100, .07), .42); P(3.38, barrido(.42, 300, 2400), .45); P(3.62, pop(300, 700), .3)
    P(4.54, golpe(52, .6), 1.15); P(4.62, error(), .30); P(5.05, pop(300, 980), .34); P(5.45, barrido(.6, 250, 5200), .34)
    P(6.0, barrido(.5, 500, 3800), .45, -.3); P(6.2, pop(), .22)
    P(7.5, barrido(.18, 1200, 5200), .55, .2); P(7.8, barrido(.45, 3000, 350), .42, .4); P(7.72, pop(), .2)
    P(9.0, barrido(.5, 350, 2600), .5); P(9.28, golpe(80, .3), .5); P(9.22, pop(), .2)
    for t in (10.5, 11.0): P(t - .02, barrido(.2, 700, 4200), .5); P(t, tic(1700), .3)
    P(11.45, barrido(.6, 220, 5600), .7); P(12.0, golpe(50, .7), 1.0); P(11.6, cruje(), .42); P(12.15, cruje(.35), .25, .3)
    for t, k in ((14, gas(1.1) * .30), (16, hervor(1.2) * .9)): P(t - .22, barrido(.55), .42, .25 * (1 if t == 14 else -1)); P(t + .33, golpe(80, .3), .45); P(t + .26, k, .5)
    P(17.78, barrido(.55), .45)
    for i in range(3): P(18.54 + .11 * i, golpe(105 - 9 * i, .28), .55, (-.3, .2, .4)[i])
    for t in (19, 20, 21): P(t, tic(2100 + 200 * (t - 19)), .30, .4)
    P(22.0, pop(420, 1300, .1), .42, .4)
    mus += .55 * np.stack([F(mus[:, c], 900) for c in (0, 1)], 1); m = mus[:N] * .82 + efe[:N] * .62; f = np.ones(N); z = int(.5 * SR); f[-z:] = np.linspace(1, 0, z) ** 1.5; m = np.tanh(m * 1.15 * f[:, None]); m *= .80 / np.abs(m).max()
    w = wave.open(salida, 'wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((m * 32767).astype('<i2').tobytes()); w.close()


if __name__ == '__main__':
    import sys; pista(sys.argv[1])
