"""Música, efectos y mezcla del anuncio "toma satélite". Todo se genera por código; la voz entra de tomas/voz.mp3.
Usa los instrumentos de ../rp-autos-eleccion/pista.py. 120 golpes por minuto: los cortes de 5, 9.5, 11.5, 13.5, 15.5 y 18 s caen en golpe."""
import re, subprocess, sys, wave
from pathlib import Path
import numpy as np
from scipy.ndimage import maximum_filter1d, uniform_filter1d
from scipy.signal import fftconvolve
import preparar
from pista import F, R, SR, T, bajo_d, barrido, bombo, bronce, caja, chasca, clic, colchon, cuarto, dato, golpe, grave, hz, lee_voz, martillo, metal, metalico, motor, orilla, pasa, pestillo, prensa, pulso, servo, sube
AQUI = Path(__file__).resolve().parent


def sonar(f=1180, d=.9): t = T(d); return orilla(np.sin(2 * np.pi * f * t + 1.5 * np.exp(-t * 30)) * np.exp(-t * 5.5), .002, .05)
def viento(d, a, b):                                                         # aire de la caída: abre y cierra
    x = barrido(d, a, b, .9); t = np.linspace(0, 1, len(x)); return x * np.sin(np.pi * t ** 1.6) ** .8


def pista(salida):
    from satelite import DUR, VOZ
    N = int(DUR * SR); mus, efe, col, voz = (np.zeros((N + 3 * SR, 2)) for _ in range(4)); bomba = np.ones(N + 3 * SR)
    def pon(p, t, x, g=1., pan=0.):
        i = max(int(t * SR), 0); x = x[:len(p) - i]; pan = np.clip(pan[:len(x)] if np.ndim(pan) else pan, -1, 1); a = (pan + 1) * np.pi / 4; p[i:i + len(x), 0] += x * g * np.cos(a) * 1.414; p[i:i + len(x), 1] += x * g * np.sin(a) * 1.414
    def bom(t, g=.95): pon(mus, t, bombo(), g); i = int(t * SR); n = int(.28 * SR); bomba[i:i + n] = np.minimum(bomba[i:i + n], .3 + .7 * np.arange(n) / n)
    P = lambda t, x, g, pan=0.: pon(efe, t, x, g, pan); va = lambda a, b, d: np.linspace(a, b, int(d * SR))

    # la menor mientras busca; cae en fa al llegar y sube por do y sol hasta la firma
    la, fa, do, sol = (33, (57, 60, 64)), (29, (57, 60, 65)), (24, (60, 64, 67)), (31, (59, 62, 67))
    pon(mus, 0, grave(33, 4.9), .24); pon(col, 0, colchon(la[1], 5.), .22)
    for i, t in enumerate(np.arange(0, 2.25, .25)): pon(mus, t, pulso(la[1][i % 3] + 12, .16), .10, .5 * (-1) ** i); pon(mus, t, chasca(), .09, -.4 * (-1) ** i)
    for t in (.5, 1.5): bom(t, .6)
    for i, t in enumerate(np.r_[np.arange(2.5, 3.5, .25), np.arange(3.5, 4.75, .125)]): bom(t, .35 + .04 * i) if i < 4 or i % 2 == 0 else None; pon(mus, t, caja(), .10 + .022 * i)
    ac = {5: fa, 7: do, 8.5: sol, 9.5: la, 11.5: fa, 13.5: do, 14.5: sol, 15.5: fa, 16.5: do, 17: sol}; ks = sorted(ac); riff = (1, 0, 1, 1, 0, 1, 0, 1, 1, 0, 0, 1, 0, 1, 1, 0); oct_ = (0, 0, 12, 0, 0, 0, 0, 12, 0, 0, 0, 3, 0, 0, 12, 0)
    for a, b in zip(ks, ks[1:] + [18]):
        m, tr = ac[a]; m1 = m + 12 if m < 30 else m; alto = a >= 15.5; lleno = a >= 9.5
        pon(col, a, colchon(tr, b - a + .25), .20 if not alto else .36); pon(mus, a, bronce((m1, m1 + 7, m1 + 12) + (tr if alto else ()), 1.4), .30 if a in (5, 9.5, 11.5, 13.5, 15.5) else .16)
        for t in np.arange(a, b - .01, .125):
            k = int(round(t / .125)) % 16; fin = t >= 17.62
            if fin: continue
            if k in ((0, 6, 10) if not alto else (0, 4, 8, 12)): bom(t, .95 if k in (0, 8) else .75)
            if lleno and (k in (4, 12)): pon(mus, t, caja(), .44); pon(mus, t, martillo(240, .4), .11, .2)
            if riff[k]: pon(mus, t, bajo_d(m1 + oct_[k]), .28 if lleno else .20)
            pon(mus, t, chasca(), (.15 if k % 4 == 2 else .07) * (1.2 if alto else 1), .45 * (-1) ** k)
            if lleno: pon(mus, t, pulso(tr[(k * 2 + k // 3) % 3] + (12 if alto or k % 5 == 0 else 0), .16), .08, .6 * (-1) ** k)
    for i, (t, m) in enumerate([(15.5, 77), (16, 81), (16.5, 79), (16.75, 84), (17, 83), (17.25, 86)]): pon(col, t, metal((m, m - 12), .5), .13, .3 * (-1) ** i)
    pon(mus, 18, bronce((36, 43, 48, 55, 60, 64, 67), 3.6), .60); pon(col, 18, colchon((55, 60, 64, 67, 72), 4.2) * np.exp(-T(4.2) * .15), .95); bom(18, 1.); pon(mus, 18, grave(36, 3.9) * np.exp(-T(3.9) * .5), .42)
    for t in np.arange(19, 21.4, .5): bom(t, .45); pon(mus, t + .25, chasca(), .12, .3)

    # 1. búsqueda: mosaicos que cargan, teclas, botón y caída
    for i in range(12): P(.08 + .035 * i, dato(700 + 130 * (i * 5 % 7)), .06, -.7 + .12 * i)
    for i in range(22): P(.32 + 1.13 * i / 22, clic(1700 + 160 * (i * 3 % 5)), .13, .25 * (-1) ** i)
    for t, p in ((.6, -.4), (1.5, .4)): P(t, sonar(), .16, p)
    P(1.9, pestillo(), .42, .5); P(1.92, sonar(1560, .7), .20, .3)
    P(2.1, viento(2.9, 260, 7200), .78, va(-.7, .5, 2.9)); P(2.2, motor(2.7, 700, 2600) * np.linspace(.2, 1, int(2.7 * SR)), .14); P(3.6, sube(1.35), .46)
    for i in range(12): P(2.45 + .17 * i, dato(800 + 90 * i), .055, .5 * (-1) ** i)
    # 2. llegada: el marcador se clava, se dibuja la orilla y cae el número
    P(4.98, golpe(33, 1.7), 1.2); P(5.0, martillo(140, 1.2), .34); P(5.14, golpe(62, .3), .5); P(5.16, sonar(980, 1.3), .30); P(5.2, servo(.95, 260, 820), .08, va(-.6, .6, .95))
    P(5.9, barrido(1., 600, 5200, .8), .22, va(-.8, .2, 1.)); P(7.74, golpe(44, .8), .85); P(7.76, martillo(220, .8), .30); P(8.8, sube(.7), .34)
    # 3. grupos: latigazo, seguro del selector, marcadores y foto
    for i, t in enumerate((9.5, 11.5, 13.5)):
        x, p = pasa(1.0, 1500 + 200 * i); P(t - .2, barrido(.42, 400, 6200, .5), .60, va(.9, -.9, .42) * (-1) ** i); P(t, x, .20, p * (-1) ** i); P(t, golpe(46, .7), .7); P(t + .24, barrido(.3, 700, 4600, .5), .30, va(.8, 0, .3)); P(t + .34, pestillo(), .34, .3); P(t + .42, golpe(60, .35), .38)
        for n in range((3, 3, 2)[i]): P(t + .38 + .10 * n, sonar(1000 + 170 * n, .35), .13, -.3 + .3 * n)
    # 4. pásale: un marcador por unidad
    P(15.0, sube(.5), .34); P(15.5, golpe(38, 1.), 1.); P(15.5, martillo(180, .9), .28); P(15.55, viento(2.2, 500, 5200), .22, va(-.8, .8, 2.2))
    for n in range(10): P(15.8 + .165 * n + .14, sonar(880 + 90 * n, .3), .14, -.6 + .13 * n); P(15.8 + .165 * n + .14, golpe(70, .15), .20)
    P(17.1, sube(.88), .42)
    # 5. firma
    P(18, golpe(31, 1.9), 1.2); P(18.02, martillo(120, 1.4), .32); P(18.3, metalico(), .10, va(-.5, .5, 1.6)); P(19.0, barrido(.3, 700, 4200, .5), .24, va(-.8, .2, .3)); P(19.12, golpe(58, .3), .34); P(20.4, barrido(.3, 700, 4200, .5), .26, va(.8, 0, .3)); P(20.5, golpe(52, .5), .52); P(20.52, pestillo(), .3)

    # voz en su lugar y todo lo demás se agacha
    v = lee_voz(AQUI / 'tomas' / 'voz.mp3')
    for a, b, en in VOZ: pon(voz, en, orilla(v[int(a * SR):int(b * SR)].copy(), .008, .03), 1.)
    env = uniform_filter1d(maximum_filter1d(uniform_filter1d(np.abs(voz[:, 0]), int(.03 * SR)), int(.24 * SR)), int(.12 * SR)); duck = 1 - .62 * np.clip(env / .05, 0, 1)
    musica = mus * np.maximum(bomba, .75)[:, None] + col * bomba[:, None]; musica = musica + .26 * fftconvolve(musica, cuarto(.9, 7), axes=0)[:len(musica)]; efe = efe + .5 * fftconvolve(efe, cuarto(1.7, 3.4, 2), axes=0)[:len(efe)]
    def rms(x): return np.sqrt((x[:N] ** 2).mean() + 1e-12)
    musica *= .098 / rms(musica); efe *= .062 / rms(efe); vv = voz[np.abs(voz[:, 0]) > .01]; voz *= .155 / np.sqrt((vv ** 2).mean()); voz = voz + .045 * fftconvolve(voz, cuarto(.6, 10, 5), axes=0)[:len(voz)]
    fondo = musica * duck[:, None] + efe * (1 - .50 * (1 - duck) / .62)[:, None]; m = (fondo + voz)[:N]; f = np.ones(N); z = int(.4 * SR); f[-z:] = np.linspace(1, 0, z) ** 1.3; m *= f[:, None]
    lv, lf = [20 * np.log10(np.sqrt((x[:N][env[:N] > .05] ** 2).mean())) for x in (voz, fondo)]; print(f'voz sobre el fondo: {lv - lf:.1f} dB')
    crudo = str(salida) + '.crudo.wav'; w = wave.open(crudo, 'wb'); w.setnchannels(2); w.setsampwidth(4); w.setframerate(SR); w.writeframes((np.clip(m / max(1, np.abs(m).max() / .98), -1, 1) * 2147483000).astype('<i4').tobytes()); w.close()
    e = subprocess.run(['ffmpeg', '-hide_banner', '-nostats', '-i', crudo, '-af', 'ebur128', '-f', 'null', '-'], capture_output=True, text=True).stderr; i = float(re.findall(r'I:\s+(-?[\d.]+) LUFS', e)[-1])
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', crudo, '-af', f'volume={-13.6 - i:.2f}dB,aresample=192000,alimiter=limit=0.80:attack=4:release=60:level=false,aresample={SR}', '-c:a', 'pcm_s24le', str(salida)], check=True); Path(crudo).unlink()


if __name__ == '__main__': pista(sys.argv[1])
