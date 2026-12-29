"""Música, efectos y mezcla de RP Autos & Camiones. Todo el sonido se hace por código (sin derechos de terceros); la voz entra de tomas/voz.mp3.
120 golpes por minuto: los cortes de 2, 4, 9, 16, 19, 22 y 27 s caen en golpe."""
import re, subprocess, sys, wave
from pathlib import Path
import numpy as np
from scipy.ndimage import maximum_filter1d, uniform_filter1d
from scipy.signal import butter, fftconvolve, sosfilt

SR, DUR, B = 48000, 30.0, .5
AQUI = Path(__file__).resolve().parent
rng = np.random.default_rng(27)
def T(d): return np.arange(int(d * SR)) / SR
def R(d): return rng.standard_normal(int(d * SR))
def F(x, lo=None, hi=None): return sosfilt(butter(2, [lo, hi] if lo and hi else lo or hi, 'band' if lo and hi else 'high' if lo else 'low', fs=SR, output='sos'), x, axis=0)
def hz(m): return 440 * 2 ** ((m - 69) / 12)
def orilla(x, a=.002, z=.01): t = np.arange(len(x)) / SR; return x * np.minimum(t / a, 1) * np.minimum((len(x) / SR - t) / z, 1)
def sierra(f, t, ds=(-.004, 0, .005)): return sum((t * f * (1 + d) + i * .37) % 1 * 2 - 1 for i, d in enumerate(ds)) / len(ds)


# ---- instrumentos
def bombo(): t = T(.36); return orilla(np.tanh(1.5 * np.sin(2 * np.pi * (46 * t + 6 * (1 - np.exp(-t * 32))))) * np.exp(-t * 9) + .3 * F(R(.36), 1800) * np.exp(-t * 240))
def caja(): t = T(.28); return orilla(F(R(.28), 1100, 7000) * np.exp(-t * 19) + .5 * np.sin(2 * np.pi * 186 * t) * np.exp(-t * 26))
def plato(d=.05): t = T(d); return orilla(F(R(d), 7800) * np.exp(-t * 3.4 / d))
def bajo(m, d): t = T(d); return orilla(np.tanh(2.2 * F(sierra(hz(m), t), None, 520)) * np.exp(-t * 3.2) * .8 + .7 * np.sin(2 * np.pi * hz(m) * t) * np.exp(-t * 2), .004, .03)
def pulso(m, d=.2): t = T(d); return orilla(F(sierra(hz(m), t), 260, 2400) * np.exp(-t * 14), .002, .03)
def metal(ms, d=.5): t = T(d); return orilla(np.tanh(1.7 * F(sum(sierra(hz(m), t) for m in ms) / len(ms), 90, 2100)) * np.exp(-t * 3.6), .006, .08)
def colchon(ms, d): t = T(d); return orilla(F(sum(sierra(hz(m), t, (-.006, .001, .007)) for m in ms) / len(ms), 180, 1300), .25, .35)
def grave(m, d): t = T(d); return orilla((np.sin(2 * np.pi * hz(m) * t) + .3 * F(sierra(hz(m), t), None, 300)) * (.8 + .2 * np.sin(2 * np.pi * 4 * t)), .2, .3)
# ---- efectos
def golpe(f=44, d=.9): t = T(d); return orilla(np.tanh(1.8 * np.sin(2 * np.pi * (f * t + 9 * (1 - np.exp(-t * 20)) / 2))) * np.exp(-t * 5) + .5 * F(R(d), None, 1300) * np.exp(-t * 26) + .16 * F(R(d), 3000) * np.exp(-t * 9))
def barrido(d, a=300, b=4200, pico=.7):
    t = T(d); n = R(d); o = np.zeros_like(n)
    for k in range(8): fc = a * (b / a) ** (k / 7); o += F(n, fc * .7, min(fc * 1.4, 20000)) * np.exp(-((t / d - (.12 + .76 * k / 7)) / .17) ** 2)
    e = np.where(t / d < pico, t / d / pico, (1 - t / d) / (1 - pico)); return o * e ** 1.6
def sube(d): t = T(d); return (F(R(d), 900) * .5 + .35 * np.sin(2 * np.pi * np.cumsum(180 * 2 ** (2.2 * (t / d) ** 1.5)) / SR)) * (t / d) ** 2.4
def clic(f=2300): t = T(.06); return orilla(np.sin(2 * np.pi * f * t) * np.exp(-t * 120) + .7 * F(R(.06), 2600) * np.exp(-t * 260), .0005)
def pestillo(): return np.concatenate([clic(1500), clic(980) * 1.2])                    # seguro de puerta: dos golpes secos
def servo(d, a=500, b=1400): t = T(d); f = a + (b - a) * np.sin(np.pi * t / d / 2) ** 2; return orilla(F(np.sign(np.sin(2 * np.pi * np.cumsum(f) / SR)), 500, 3800) * (.6 + .4 * np.sin(2 * np.pi * 38 * t)), .01, .05)
def motor(d, r0, r1, ruido=.35):
    """Motor V8: cuatro explosiones por vuelta, con el soplido del escape."""
    t = T(d); rpm = r0 + (r1 - r0) * (t / d) ** .8 * (1 + .012 * np.sin(2 * np.pi * 3.1 * t)); fase = np.cumsum(rpm / 60 * 4) / SR; x = np.zeros_like(t)
    for h, g in ((.5, .55), (1, 1), (1.5, .3), (2, .5), (3, .25), (4, .14)): x += g * np.sin(2 * np.pi * h * fase + h)
    e = np.exp(-((fase % 1)) * 3.4); return F(np.tanh(1.4 * x * (.5 + e)) + ruido * R(d) * e, 45, 1500)
def pasa(d, r=1900): t = T(d); u = (t / d - .5) * 7; m = motor(d, r * 1.12, r * .86, .8); return m / (1 + u * u), np.tanh(u)
def metalico(d=1.6): t = T(d); return sum(np.sin(2 * np.pi * f * t + f) * np.exp(-t * k) * g for f, k, g in ((1244, 3, .5), (1865, 3.6, .35), (2793, 4.6, .28), (3951, 6, .2), (5274, 8, .12)))
def cuarto(d=1.5, k=4.2, s=0): r = np.random.default_rng(s); t = T(d); return np.stack([F(r.standard_normal(len(t)), 220, 5200) * np.exp(-t * k) for _ in (0, 1)], 1) / 60


def lee_voz(f):
    x = subprocess.run(['ffmpeg', '-v', 'error', '-i', str(f), '-af', 'highpass=f=85,equalizer=f=240:t=q:w=1:g=-2,equalizer=f=3400:t=q:w=1.1:g=2.5,acompressor=threshold=-20dB:ratio=2.6:attack=6:release=120:makeup=1.6', '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'], check=True, capture_output=True).stdout
    return np.frombuffer(x, np.float32).astype(float)


def pista(salida):
    from comercial import VOZ
    N = int(DUR * SR); mus, efe, col, voz = (np.zeros((N + 3 * SR, 2)) for _ in range(4)); bomba = np.ones(N + 3 * SR)
    def pon(p, t, x, g=1., pan=0.):
        i = max(int(t * SR), 0); x = x[:len(p) - i]; pan = np.clip(pan[:len(x)] if np.ndim(pan) else pan, -1, 1); a = (pan + 1) * np.pi / 4; p[i:i + len(x), 0] += x * g * np.cos(a) * 1.414; p[i:i + len(x), 1] += x * g * np.sin(a) * 1.414
    def bom(t, g=.9): pon(mus, t, bombo(), g); i = int(t * SR); n = int(.26 * SR); bomba[i:i + n] = np.minimum(bomba[i:i + n], .35 + .65 * np.arange(n) / n)

    # re menor en la duda y la búsqueda; se abre a mayor cuando el negocio avanza
    rem, sib, fa, do = (38, (62, 65, 69)), (34, (58, 65, 70)), (41, (60, 65, 69)), (36, (60, 64, 67))
    ac = {4: rem, 6: sib, 8: do, 9: rem, 11: sib, 13: fa, 15: do, 16: sib, 18: do, 19: fa, 20.5: do, 22: rem, 23.5: sib, 25: fa, 26: do}
    # 0-2 tensión · 2 golpe y hueco · 4-9 arranca · 9-16 ritmo completo · 16-22 se abre · 22-27 todo · 27 firma
    pon(mus, 0, grave(26, 2.0), .34); pon(mus, 2, grave(26, 2.0), .22)
    for t in np.arange(0, 2, B): bom(t, .62)
    for t in np.arange(0, 1.95, .125): pon(mus, t, plato(.03), .05 + .07 * t, .3)
    for t in np.arange(0, 4, .25): pon(mus, t, pulso(62 if t % 1 < .5 else 65), .10 if t < 2 else .13, -.3 if t % .5 else .3)
    pon(mus, 2, metal((38, 45, 50, 53), 1.2), .42)
    for t in (3., 3.5, 3.75): bom(t, .7)
    ks = sorted(ac)
    for a, b in zip(ks, ks[1:] + [27]):
        m, tr = ac[a]; lleno, alto = a >= 9, a >= 16
        pon(col, a, colchon(tr, b - a + .3), .20 if not alto else .34)
        for t in np.arange(a, b - .01, .25):
            f = (t - int(t / 2) * 2); ult = t >= 26.5
            if t % .5 == 0 and not ult: bom(t, .92 if t % 1 == 0 or lleno else .55)
            if t % 1 == .5 and t >= 5 and not ult: pon(mus, t, caja(), .40 if lleno else .28)
            pon(mus, t, plato(.05 if t % .5 == 0 else .10), .10 if t % .5 == 0 else .17, .35)
            if lleno: pon(mus, t + .125, plato(.03), .06, -.35)
            if f % .75 in (0, .25) or f in (1.5, 1.75): pon(mus, t, bajo(m if t % 1 else m - 0, .24), .40)
            for k, h in ((0, 0), (.125, 1)): pon(mus, t + k, pulso(tr[int((t * 4 + h) % 3)] + (12 if alto and h else 0), .18), .10 if lleno else .07, -.5 if h else .5)
        pon(mus, a, metal((m, m + 12) + tr, .8), .26 if lleno else .2)
    # melodía corta que contesta al titular en la parte abierta y en la conversión
    for i, (t, m) in enumerate([(16, 70), (16.75, 74), (17.5, 77), (18, 76), (18.75, 72), (19, 77), (19.75, 81), (20.5, 79), (21, 76), (21.5, 72), (22, 74), (22.75, 77), (23.5, 77), (24.25, 81), (25, 81), (25.5, 77), (26, 79)]): pon(col, t, metal((m, m - 12), .55), .11, .25 * (-1) ** i)
    pon(mus, 27, metal((29, 41, 48, 53, 57, 60, 65), 2.6) * np.exp(-T(2.6) * .5), .62); pon(col, 27, colchon((53, 57, 60, 65, 72), 2.9) * np.exp(-T(2.9) * .7), .5); bom(27, 1.); pon(mus, 27, grave(29, 2.4) * np.exp(-T(2.4) * 1.1), .4)

    # efectos pegados a la imagen
    P = lambda t, x, g, pan=0.: pon(efe, t, x, g, pan)
    P(0, golpe(40, .8), .55); P(0, barrido(1.3, 4200, 260, .1), .32, np.linspace(.6, -.3, int(1.3 * SR)))
    P(.3, clic(1700), .16); P(.95, sube(1.05), .30); P(1.05, motor(1.0, 700, 2900), .20); P(2.0, golpe(38, 1.3), 1.0); P(2.0, motor(1.7, 2400, 780) * np.exp(-T(1.7) * 1.1), .24); P(2.12, clic(1300), .3)
    P(3.72, barrido(.45), .4, np.linspace(.8, -.6, int(.45 * SR)))
    for i, t in enumerate((4., 4.5, 5., 5.5, 6.)): x, p = pasa(.55, 1700 + 160 * i); P(t - .16, x, .17, p * (1 if i % 2 else -1)); P(t - .13, barrido(.26, 700, 5200), .36, .5 * (-1) ** i); P(t, golpe(62, .3), .34)
    P(8.72, barrido(.42, 260, 5600), .55, np.linspace(-.8, .8, int(.42 * SR))); P(9, golpe(42, .8), .72)
    for t, k in ((9, 1), (11, -1), (13, 1)):                               # contorno que se dibuja, seguro y rótulo
        t != 9 and (P(t - .16, barrido(.3, 500, 5200), .42, -.5 * k), P(t, golpe(56, .4), .5)); P(t + .22, servo(.6), .055, np.linspace(-.6, .6, int(.6 * SR)) * k); P(t + .82, pestillo(), .34, .4 * k); P(t + .25, clic(2600), .15)
    P(15.35, sube(.65), .34); P(16, golpe(38, 1.1), .95); P(16.4, pestillo(), .26, .2)
    n = int(3.0 * SR); P(16, motor(3., 1150, 1500) * np.linspace(.35, 1, n) * np.minimum((3 - T(3.)) / .15, 1), .12); P(17.5, golpe(52, .4), .5); P(17.52, clic(2100), .2, .3); P(18.72, barrido(.4), .46)
    P(19, golpe(40, 1.0), .85); x, p = pasa(1.5, 2300); P(19, x, .24, p); P(19.5, clic(2100), .2, -.3); P(20.36, barrido(.28, 700, 5200), .42, .5); P(20.5, golpe(60, .3), .4); P(20.52, clic(2300), .2, .3)
    P(21.72, barrido(.42, 260, 5600), .55, np.linspace(-.8, .8, int(.42 * SR))); P(22, golpe(42, .8), .7); P(22.5, golpe(56, .35), .4)
    for j in range(5): P(22.75 + .125 * j, clic(1500 + 170 * j), .24, -.6 + .3 * j)
    P(24.32, barrido(.3, 3800, 400, .4), .34); P(24.5, golpe(58, .4), .5); P(24.6, pestillo(), .34); P(24.92, clic(2400), .18)
    P(25.9, sube(1.05), .36); P(26.8, barrido(.2, 3000, 300, .5), .4); P(27, golpe(33, 1.7), 1.15); P(27.36, metalico(), .12, np.linspace(-.5, .5, int(1.6 * SR))); P(27.34, barrido(.6, 2400, 9000, .5), .16, np.linspace(-.7, .7, int(.6 * SR))); P(27.6, golpe(60, .35), .4)

    # voz en su lugar y música que se agacha
    v = lee_voz(AQUI / 'tomas' / 'voz.mp3')
    for a, b, en in VOZ: x = orilla(v[int(a * SR):int(b * SR)].copy(), .008, .03); pon(voz, en, x, 1.)
    env = uniform_filter1d(maximum_filter1d(uniform_filter1d(np.abs(voz[:, 0]), int(.03 * SR)), int(.26 * SR)), int(.12 * SR)); duck = 1 - .60 * np.clip(env / .05, 0, 1)
    musica = mus * np.maximum(bomba, .8)[:, None] + col * bomba[:, None]; musica = musica + .30 * fftconvolve(musica, cuarto(1.1, 6), axes=0)[:len(musica)]; efe = efe + .5 * fftconvolve(efe, cuarto(1.6, 3.6, 2), axes=0)[:len(efe)]
    def rms(x): return np.sqrt((x[:N] ** 2).mean() + 1e-12)
    musica *= .105 / rms(musica); efe *= .060 / rms(efe); vv = voz[np.abs(voz[:, 0]) > .01]; voz *= .150 / np.sqrt((vv ** 2).mean()); voz = voz + .05 * fftconvolve(voz, cuarto(.7, 9, 5), axes=0)[:len(voz)]
    fondo_ = musica * duck[:, None] + efe * (1 - .45 * (1 - duck) / .60)[:, None]; m = (fondo_ + voz)[:N]; f = np.ones(N); z = int(.35 * SR); f[-z:] = np.linspace(1, 0, z) ** 1.3; m *= f[:, None]
    con = voz[:N, 0] ** 2 > 0; lv, lf = [20 * np.log10(np.sqrt((x[:N][env[:N] > .05] ** 2).mean())) for x in (voz, fondo_)]; print(f'voz sobre el fondo: {lv - lf:.1f} dB')
    crudo = str(salida) + '.crudo.wav'; w = wave.open(crudo, 'wb'); w.setnchannels(2); w.setsampwidth(4); w.setframerate(SR); w.writeframes((np.clip(m / max(1, np.abs(m).max() / .98), -1, 1) * 2147483000).astype('<i4').tobytes()); w.close()
    e = subprocess.run(['ffmpeg', '-hide_banner', '-nostats', '-i', crudo, '-af', 'ebur128', '-f', 'null', '-'], capture_output=True, text=True).stderr; i = float(re.findall(r'I:\s+(-?[\d.]+) LUFS', e)[-1])
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', crudo, '-af', f'volume={-13.6 - i:.2f}dB,aresample=192000,alimiter=limit=0.80:attack=4:release=60:level=false,aresample={SR}', '-c:a', 'pcm_s24le', str(salida)], check=True); Path(crudo).unlink()


if __name__ == '__main__': pista(sys.argv[1])
