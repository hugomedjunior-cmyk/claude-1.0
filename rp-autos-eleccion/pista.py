"""Música industrial, efectos y mezcla de "El poder de una buena elección". Todo se genera por código; la voz entra de tomas/voz.mp3.
Usa los instrumentos y efectos de ../rp-autos-comercial/sonido.py. 120 golpes por minuto: los cortes de 2, 4, 9, 11, 19, 22, 25 y 27 s caen en golpe."""
import re, subprocess, sys, wave
from pathlib import Path
import numpy as np
from scipy.ndimage import maximum_filter1d, uniform_filter1d
from scipy.signal import fftconvolve
AQUI = Path(__file__).resolve().parent; sys.path.append(str(AQUI.parent / 'rp-autos-comercial'))
from sonido import DUR, F, R, SR, T, barrido, bombo, caja, clic, colchon, cuarto, golpe, grave, hz, lee_voz, metal, metalico, motor, orilla, pasa, pestillo, plato, pulso, servo, sierra, sube


# ---- lo nuevo: taller, prensa y metales
def martillo(f=310, d=.7): t = T(d); return orilla(np.tanh(1.6 * sum(g * np.sin(2 * np.pi * f * r * t + r) * np.exp(-t * k) for r, g, k in ((1, .6, 9), (1.51, .5, 11), (2.32, .45, 13), (3.17, .3, 17), (4.63, .25, 22)))) + .5 * F(R(d), 1500, 9000) * np.exp(-t * 60), .0008)
def prensa(d=.55): t = T(d); return orilla(F(R(d), 1800, 9000) * np.exp(-t * 6) * (1 - np.exp(-t * 60)), .004, .1)                       # aire que suelta una máquina
def bajo_d(m, d=.125): t = T(d); return orilla(np.tanh(3.4 * F(sierra(hz(m), t, (-.007, 0, .008)) + .8 * np.sin(2 * np.pi * hz(m) * t), 38, 900)) * np.exp(-t * 5), .002, .02)
def bronce(ms, d): t = T(d); a = 1 - np.exp(-t * 22); x = sum(sierra(hz(m), t, (-.006, .001, .008)) for m in ms) / len(ms); return orilla(np.tanh(2.4 * (F(x, 50, 700) + .7 * a * np.exp(-t * 2.2) * F(x, 700, 3600))) * np.exp(-t * 1.9), .008, .1)
def chasca(d=.06): t = T(d); return orilla(F(R(d) * np.sign(np.sin(2 * np.pi * 3100 * t)), 5200, 13000) * np.exp(-t * 70), .0008)
def dato(f): t = T(.045); return orilla(np.sign(np.sin(2 * np.pi * f * t)) * np.exp(-t * 55), .001, .01)


def pista(salida):
    from eleccion import VOZ, voz as s_voz
    N = int(DUR * SR); mus, efe, col, voz = (np.zeros((N + 3 * SR, 2)) for _ in range(4)); bomba = np.ones(N + 3 * SR)
    def pon(p, t, x, g=1., pan=0.):
        i = max(int(t * SR), 0); x = x[:len(p) - i]; pan = np.clip(pan[:len(x)] if np.ndim(pan) else pan, -1, 1); a = (pan + 1) * np.pi / 4; p[i:i + len(x), 0] += x * g * np.cos(a) * 1.414; p[i:i + len(x), 1] += x * g * np.sin(a) * 1.414
    def bom(t, g=.95): pon(mus, t, bombo(), g); i = int(t * SR); n = int(.28 * SR); bomba[i:i + n] = np.minimum(bomba[i:i + n], .3 + .7 * np.arange(n) / n)
    P = lambda t, x, g, pan=0.: pon(efe, t, x, g, pan)
    va = lambda a, b, d: np.linspace(a, b, int(d * SR))

    # mi menor y seco mientras compara; sube por do y re en la decisión y descansa en sol con el logotipo
    mi, do, rey = (28, (59, 64, 67)), (24, (60, 64, 67)), (26, (57, 62, 66))
    ac = {4: mi, 6.5: do, 9: rey, 11: mi, 13.5: do, 16.5: rey, 19: mi, 22: do, 23: rey, 24: mi, 25: do, 26: rey}
    pon(mus, .2, grave(28, 3.8), .30)
    for t in np.arange(.5, 2, .5): bom(t, .7)
    for i, t in enumerate(np.arange(.25, 4, .25)): pon(mus, t, chasca(), .10 + .03 * (i % 2), .4 * (-1) ** i); pon(mus, t, martillo(620, .12), .05, -.4 * (-1) ** i)
    for t in (2., 2.25, 2.5): bom(t, 1.); pon(mus, t, bronce((40, 47, 52), .5), .34)
    for t in (3., 3.25, 3.5, 3.625, 3.75, 3.875): pon(mus, t, caja(), .16 + .2 * (t - 3))
    ks = sorted(ac); riff = (1, 0, 1, 1, 0, 1, 0, 1, 1, 0, 0, 1, 0, 1, 1, 0); oct_ = (0, 0, 12, 0, 0, 0, 0, 12, 0, 0, 0, 3, 0, 0, 12, 0)
    for a, b in zip(ks, ks[1:] + [27]):
        m, tr = ac[a]; tec, alto = 11 <= a < 19, a >= 22; m1 = m + 12 if m < 30 else m
        if a == 19: b = 20.5
        pon(col, a, colchon(tr, b - a + .25), .16 if not alto else .36); pon(mus, a, bronce((m1, m1 + 7, m1 + 12) + (tr if alto else ()), 1.4), .30 if not tec else .20)
        for t in np.arange(a, b - .01, .125):
            k = int(round(t / .125)) % 16; fin = t >= 26.5
            if k in ((0, 6, 10) if not alto else (0, 4, 8, 12)) and not fin: bom(t, .95 if k in (0, 8) else .75)
            if k == 8 and not alto or alto and k in (4, 12): not fin and (pon(mus, t, caja(), .46), pon(mus, t, martillo(240, .4), .13, .2))
            if riff[k] and not fin: pon(mus, t, bajo_d(m1 + oct_[k] if not tec else m1), .30 if not tec else .22)
            pon(mus, t, chasca(), (.15 if k % 4 == 2 else .07) * (1.2 if alto else 1), .45 * (-1) ** k)
            if tec or alto: pon(mus, t, pulso(tr[(k * 2 + k // 3) % 3] + (12 if alto or k % 5 == 0 else 0), .16), .075 if tec else .09, .6 * (-1) ** k)
            if k in (3, 11) and not tec: pon(mus, t, martillo(390, .3), .09, -.5 if k == 3 else .5)
    for i, (t, m) in enumerate([(22, 76), (22.5, 79), (23, 78), (23.5, 74), (24, 76), (24.5, 83), (25, 84), (25.5, 79), (26, 81), (26.5, 78)]): pon(col, t, metal((m, m - 12), .5), .12, .3 * (-1) ** i)
    pon(mus, 27, bronce((31, 43, 50, 55, 59, 62, 67), 2.8), .62); pon(col, 27, colchon((55, 59, 62, 67, 74), 3.1) * np.exp(-T(3.1) * .18), .95); pon(col, 27, metal((55, 62, 67, 71), 3.) * np.exp(T(3.) * 2.6), .16); bom(27, 1.); pon(mus, 27, grave(31, 2.95) * np.exp(-T(2.95) * .55), .46)

    # 1. gancho: máquina que arranca, luz que cruza y tres láminas que caen
    P(.0, prensa(.3)[::-1], .18); P(.2, golpe(36, 1.4), 1.1); P(.2, martillo(130, 1.1), .30); P(.22, motor(1.9, 620, 1050) * np.minimum(T(1.9) / .5, 1), .15); P(.25, barrido(.8, 500, 6500), .34, va(-.9, .9, .8))
    P(s_voz(.70), golpe(60, .3), .3); P(1.5, sube(.5), .26)
    for i, t in enumerate((2., 2.25, 2.5)): P(t - .06, barrido(.3, 700, 5200, .5), .40, va(.8, -.4, .3) * (-1) ** i); P(t + .22, golpe(54, .4), .45); P(t + .24, martillo(260 + 60 * i, .5), .24, .4 * (-1) ** i); P(t + .32, clic(2100), .16)
    P(3.3, sube(.7), .32); P(3.35, barrido(.6, 900, 7000), .24, va(-.8, .8, .6))
    # 2. categorías: motor que pasa, latigazo de cámara y seguro del selector
    P(4, golpe(42, .9), .8)
    for i, t in enumerate((4., 6.5, 9.)): x, p = pasa(1.0, 1500 + 200 * i); P(t - .35, x, .22, p * (-1) ** i); i and P(t - .2, barrido(.42, 400, 6200, .5), .62, va(.9, -.9, .42) * (1 if i == 1 else -1)); P(t + .03, golpe(48, .6), .6); P(t + .05, martillo(180, .7), .22)
    for t in (4.75, 7.5, 9.7): P(t - .2, servo(.22), .06); P(t, pestillo(), .36, .3)
    for t in (4.52, 7.12, 9.52): P(t, barrido(.3, 700, 4200, .5), .30, va(.9, 0, .3)); P(t + .28, golpe(66, .25), .26)
    P(9.4, martillo(420, .5), .26); P(10.3, sube(.7), .32)
    # 3. técnica: trazos, topes de medida, volumen que se llena y ruta que sale
    for i, t in enumerate((11., 13.5, 16.5)): i and P(t - .2, barrido(.42, 400, 6200, .5), .55, va(.9, -.9, .42) * (-1) ** (i + 1)); P(t, golpe(40, .9), .75); P(t, prensa(), .20, .3)
    P(11.35, servo(.6, 300, 900), .07, va(-.4, .4, .6)); [P(t, clic(f), .22, p) for t, f, p in ((11.34, 2300, -.5), (11.44, 2500, .5), (11.95, 1700, -.4))]
    for j in range(5): P(11.75 + .36 * j / 1.25, dato(900 + 90 * j), .07, -.3 + .15 * j)
    for j, t in enumerate((13.75, 13.87, 13.99, 14.11, 14.23)): P(t, dato(1200 + 160 * j), .09, -.5 + .25 * j)
    for t, p in ((14.2, .4), (14.35, -.3), (14.5, -.1)): P(t, pestillo(), .22, p)
    P(14.35, servo(1.2, 220, 760), .09, va(.6, -.2, 1.2)); P(14.35, sube(1.2) * .8, .16); P(15.55, golpe(46, .6), .6); P(15.55, martillo(200, .8), .26)
    for j in range(5): P(16.75 + .06 * j, clic(1500 + 180 * j), .20, -.4 + .2 * j)
    P(17.12, pestillo(), .32); P(17.3, barrido(.95, 500, 4800, .8), .34, va(.4, -.8, .95)); x, p = pasa(1.1, 2100); P(17.45, x, .20, -p); P(18.0, sube(1.0), .40)
    # 4. decisión: tres cortes, silencio, una palabra que se infla y se aplasta, y la correcta que cierra
    for i, t in enumerate((19., 19.5, 20.)): P(t, golpe(40, .5), .85); P(t, martillo(230 + 50 * i, .6), .30, .4 * (-1) ** i); P(t + .05, barrido(.2, 900, 5200, .3), .34, .5 * (-1) ** i); P(t + .24, pestillo(), .26)
    g = s_voz(16.56); P(20.44, barrido(.2, 4000, 400, .3), .34); P(g, golpe(46, .4), .7); P(g + .28, motor(.42, 900, 4200), .30); P(g + .28, sube(.42), .42); P(21.66, barrido(.16, 6000, 900, .4), .34, va(-.9, .9, .16)); P(21.76, golpe(34, .8), 1.0); P(21.78, prensa(.4), .34); P(21.78, martillo(150, .6), .34)
    P(22, golpe(42, .8), .7); P(s_voz(17.88), golpe(56, .35), .45); P(s_voz(18.52), golpe(38, .9), .9); P(s_voz(18.52), martillo(300, .7), .28); P(s_voz(18.52) + .3, pestillo(), .40); P(22.24, barrido(.4, 300, 4200, .8), .34); P(22.66, golpe(60, .3), .3); P(s_voz(18.52) + .1, barrido(.65, 500, 7000), .34, va(-.9, .9, .65)); P(s_voz(18.52) + .22, motor(1.2, 800, 1900) * np.exp(-T(1.2) * 1.4), .20)
    # 5. selección y firma
    P(24.8, barrido(.42, 400, 6200, .5), .55, va(.9, -.9, .42)); P(25, golpe(42, .8), .7)
    for t, f, p in ((25.42, 1500, -.6), (25.78, 1800, .6), (26.24, 2300, 0)): P(t - .04, servo(.12), .05, p); P(t, pestillo(), .34, p); P(t, clic(f), .2, p)
    P(25.95, sube(1.03), .42); P(26.8, barrido(.2, 3000, 300, .5), .4); P(27.02, golpe(31, 1.9), 1.25); P(27.04, martillo(120, 1.4), .34); P(27.36, metalico(), .11, va(-.5, .5, 1.6)); P(27.36, barrido(.6, 2400, 9000, .5), .15, va(-.7, .7, .6)); P(27.55, pestillo(), .32); P(27.92, golpe(58, .4), .42)

    # voz en su lugar y todo lo demás se agacha
    v = lee_voz(AQUI / 'tomas' / 'voz.mp3')
    for a, b, en in VOZ: x = orilla(v[int(a * SR):int(b * SR)].copy(), .008, .03); pon(voz, en, x, 1.)
    env = uniform_filter1d(maximum_filter1d(uniform_filter1d(np.abs(voz[:, 0]), int(.03 * SR)), int(.24 * SR)), int(.12 * SR)); duck = 1 - .62 * np.clip(env / .05, 0, 1)
    musica = mus * np.maximum(bomba, .75)[:, None] + col * bomba[:, None]; musica = musica + .26 * fftconvolve(musica, cuarto(.9, 7), axes=0)[:len(musica)]; efe = efe + .5 * fftconvolve(efe, cuarto(1.7, 3.4, 2), axes=0)[:len(efe)]
    def rms(x): return np.sqrt((x[:N] ** 2).mean() + 1e-12)
    musica *= .100 / rms(musica); efe *= .064 / rms(efe); vv = voz[np.abs(voz[:, 0]) > .01]; voz *= .155 / np.sqrt((vv ** 2).mean()); voz = voz + .045 * fftconvolve(voz, cuarto(.6, 10, 5), axes=0)[:len(voz)]
    fondo_ = musica * duck[:, None] + efe * (1 - .50 * (1 - duck) / .62)[:, None]; h = np.ones(len(fondo_)); a, b = int(20.52 * SR), int((g - .03) * SR); h[a:b] = .30; fondo_ *= uniform_filter1d(h, int(.03 * SR))[:, None]      # respiro antes de GRANDE
    m = (fondo_ + voz)[:N]; f = np.ones(N); z = int(.35 * SR); f[-z:] = np.linspace(1, 0, z) ** 1.3; m *= f[:, None]
    lv, lf = [20 * np.log10(np.sqrt((x[:N][env[:N] > .05] ** 2).mean())) for x in (voz, fondo_)]; print(f'voz sobre el fondo: {lv - lf:.1f} dB')
    crudo = str(salida) + '.crudo.wav'; w = wave.open(crudo, 'wb'); w.setnchannels(2); w.setsampwidth(4); w.setframerate(SR); w.writeframes((np.clip(m / max(1, np.abs(m).max() / .98), -1, 1) * 2147483000).astype('<i4').tobytes()); w.close()
    e = subprocess.run(['ffmpeg', '-hide_banner', '-nostats', '-i', crudo, '-af', 'ebur128', '-f', 'null', '-'], capture_output=True, text=True).stderr; i = float(re.findall(r'I:\s+(-?[\d.]+) LUFS', e)[-1])
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', crudo, '-af', f'volume={-13.6 - i:.2f}dB,aresample=192000,alimiter=limit=0.80:attack=4:release=60:level=false,aresample={SR}', '-c:a', 'pcm_s24le', str(salida)], check=True); Path(crudo).unlink()


if __name__ == '__main__': pista(sys.argv[1])
