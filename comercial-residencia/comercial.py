#!/usr/bin/env python3
"""Comercial "Mi reto: vender en 20 segundos" para Minisúper AM.

  python3 comercial.py --revisar                       hoja de cuadros clave (rápido)
  python3 comercial.py --salida comercial.mp4          versión lista para publicar
  python3 comercial.py --croma --salida croma.mp4      misma edición sobre verde, para CapCut

Usa el motor de la skill disenador-miniam (logo, canasta, letras, productos).
Si no la encuentra sola, indica su carpeta con la variable DISENADOR_MINIAM.
"""
import argparse, glob, multiprocessing as mp, os, subprocess, sys, tempfile
from pathlib import Path


def carpeta_skill():
    r = os.environ.get('DISENADOR_MINIAM')
    if r: return Path(r)
    for p in glob.glob(str(Path.home() / '.claude/**/skills/disenador-miniam'), recursive=True):
        if (Path(p) / 'scripts/motor.py').exists(): return Path(p)
    raise SystemExit('No encuentro la skill disenador-miniam. Pon su carpeta en DISENADOR_MINIAM.')


SKILL = carpeta_skill(); sys.path.insert(0, str(SKILL / 'scripts'))
import cv2, numpy as np
from PIL import Image, ImageDraw
import video_bucle as vb
from motor import *

W, H, FPS, DUR = 1080, 1920, 30, 24.0
VERDE = (0, 255, 0)                  # fondo de la versión croma (RGB)
VERDE_FORO = (0, 184, 74)            # tela verde que se ve dentro del comercial
AMBAR = (224, 150, 30)
K0 = 585 / W                         # tamaño de la tarjeta respecto a la pantalla
CX, CY = 540, 1272                   # centro de la tarjeta
RELOJ = (2.0, 22.0)                  # la cuenta de 20 segundos
CROMA = False


# ---------- dibujo: igual que el motor, pero también sobre lienzo transparente ----------
def pinta(lienzo, c, x, y, k=1., rot=0., op=1.):
    if CROMA:
        if getattr(c, 'sombra', False): return      # sin sombras ni transparencias: ensucian el recorte
        op = 1. if op > .4 else 0.
    r = np.radians(rot); co, se = np.cos(r) * k, np.sin(r) * k
    M = np.array([[co, -se, 0], [se, co, 0]], np.float64); M[:, 2] = [x, y] - M[:, :2] @ [c.ax, c.ay]
    q = M[:, :2] @ np.array([[0, c.w, c.w, 0], [0, 0, c.h, c.h]], float) + M[:, 2:]
    x0, y0 = max(int(np.floor(q[0].min())) - 1, 0), max(int(np.floor(q[1].min())) - 1, 0)
    x1, y1 = min(int(np.ceil(q[0].max())) + 2, lienzo.shape[1]), min(int(np.ceil(q[1].max())) + 2, lienzo.shape[0])
    if x1 <= x0 or y1 <= y0 or op <= .004 or k <= .004: return
    M[:, 2] -= [x0, y0]
    d = cv2.warpAffine(c.i, M, (x1 - x0, y1 - y0), flags=cv2.INTER_AREA if k < .5 else cv2.INTER_LINEAR)
    if op < 1: d = cv2.convertScaleAbs(d, alpha=float(op))
    n = lienzo.shape[2]; ia = cv2.merge([cv2.bitwise_not(d[..., 3])] * n); R = lienzo[y0:y1, x0:x1]
    lienzo[y0:y1, x0:x1] = cv2.add(cv2.multiply(R, ia, scale=1 / 255), d[..., :n])


vb.pinta = pinta


def opaca(img, umbral=30, relleno=(232, 236, 240), minimo=0):
    """Quita la transparencia interior (bolsas, líquidos) para que el croma no se meta en el producto."""
    a = img[..., 3]; m = (a > umbral).astype(np.uint8); red = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (13, 13)) if minimo else np.ones((9, 9), np.uint8)
    m = cv2.morphologyEx(m, cv2.MORPH_OPEN if minimo else cv2.MORPH_CLOSE, red)
    cs, _ = cv2.findContours(m, cv2.RETR_CCOMP, cv2.CHAIN_APPROX_NONE)
    for c in cs:
        if cv2.contourArea(c) < 500: cv2.drawContours(m, [c], -1, 1, -1)
    if minimo:                                       # fuera motas: con borde blanco se ven como suciedad
        n, lab, st, _ = cv2.connectedComponentsWithStats(m, connectivity=8); m[np.isin(lab, [i for i in range(1, n) if st[i, 4] < minimo])] = 0
    al = cv2.GaussianBlur(m.astype(np.float32) * 255, (0, 0), 1.); al = np.maximum(np.clip((al - 90) * 1.6, 0, 255), 0)
    f = img.astype(np.float32); falta = np.clip(al - f[..., 3], 0, 255); f[..., :3] += falta[..., None] / 255 * np.array(relleno, np.float32)
    f[..., :3] = np.minimum(f[..., :3], al[..., None]); f[..., 3] = al; return u8(f)


def texto_borde(t, tam, tinta, borde, grueso, nombre='texto', peso=900):
    f = fuente(nombre, tam, peso) if nombre == 'texto' else fuente(nombre, tam); x0, y0, x1, y1 = f.getbbox(t, stroke_width=grueso); p = 10
    im = Image.new('RGBA', (int(x1 - x0) + 2 * p, int(y1 - y0) + 2 * p), borde + (0,))
    ImageDraw.Draw(im).text((p - x0, p - y0), t, font=f, fill=tinta + (255,), stroke_width=grueso, stroke_fill=borde + (255,)); return Capa(de_pil(im))


def caja(w, h, r, fondo, borde=None, g=0):
    k = 3; im = Image.new('RGBA', (w * k, h * k), (fondo or borde) + (0,))
    ImageDraw.Draw(im).rounded_rectangle((1, 1, w * k - 2, h * k - 2), r * k, fill=fondo + (255,) if fondo else None, outline=borde + (255,) if borde else None, width=g * k)
    return im.resize((w, h), Image.LANCZOS)


def tramo(t, a, b): return lim((t - a) / (b - a))


GUION = dict(nombre='Mi reto de residencia', escenas=[
    dict(tipo='reto', dur=12.0),
    dict(tipo='producto', dur=2.0, linea1='PAPAS', linea2='CASERAS.', producto='productos/papas-sr-papa.webp', adorno='adornos/papas-chile.webp', acento='#E0961E', giro=-3),
    dict(tipo='producto', dur=2.0, linea1='REFRESCO', linea2='BIEN FRÍO.', producto='productos/pepsi-light.webp', adorno='adornos/refresco-hielo.webp', acento='#BE6E2D', giro=5),
    dict(tipo='producto', dur=2.0, linea1='FRIJOLES', linea2='YA COCIDOS.', producto='productos/frijoles-la-olla-am.webp', adorno='adornos/frijoles-caldo.webp', escala_adorno=.92, acento='#A84A28'),
    dict(tipo='cierre', dur=6.0, lineas=[['SIEMPRE', 'negro'], ['FALTA ALGO.', 'negro'], ['AQUÍ ESTÁ.', 'rojo']], boton='Manda tu lista',
         en_canasta=[dict(imagen='productos/papas-sr-papa.webp', giro=-5), dict(imagen='productos/pepsi-light.webp', giro=3, peso=.6), dict(imagen='productos/frijoles-la-olla-am.webp', peso=1.35)]),
])
# entra, sale, renglón negro, renglón rojo, retraso del rojo
TITULOS = [(2.26, 4.36, 'LE PEDÍ', 'A LA IA:', .12), (4.5, 5.94, 'LA IA FALLÓ.', 'LA ENTRENÉ.', .55), (6.0, 7.44, 'AZUL NO.', 'ROJO AM.', .22),
           (7.5, 8.94, 'SIN PRECIOS', 'INVENTADOS.', .22), (9.0, 10.44, 'UN PRODUCTO', 'A LA VEZ.', .22), (10.5, 11.6, '¿SIN ESTUDIO?', 'FONDO VERDE.', .22)]
PEDIDO = ['Haz un comercial', 'del minisúper']
BLUR = [(2.0, 2.6), (3.42, 3.9), (4.42, 4.7), (6.0, 6.5), (7.5, 8.3), (9.0, 9.6), (10.48, 10.7), (10.98, 11.2), (11.48, 12.15)]


class Comercial(vb.Video):
    def __init__(s, croma=False):
        global CROMA; CROMA = croma; s.croma = croma; vb.ROJO = ROJO
        super().__init__(GUION, '.'); s.dur = DUR; pa, re, fr, ci = s.esc[1:]
        pa['ent'] = (11.30, 11.31); ci['sal'] = (98., 99.); s.pa = pa          # las papas nacen dentro de la tarjeta; el cierre se queda
        for e in s.esc[1:]:
            for n in ('cs', 'sp', 'piso', 'ses'):
                if e.get(n) is not None and not (n == 'cs' and e['tipo'] == 'cierre'): e[n].sombra = True
        if croma:
            for e in (pa, re, fr):
                e['cp'] = Capa(opaca(e['cp'].i)); e['aro'] = Capa(opaca(e['aro'].i, 110, (60, 110, 170), 2600)); e['sueltas'] = [(Capa(opaca(c.i, 70, (200, 215, 225))), x, y) for c, x, y in e['sueltas'] if (c.i[..., 3] > 70).sum() > 2600]
            ci['items'] = [(Capa(opaca(c.i), c.ax, 0), *r) for c, *r in ci['items']]
            vb.ROJO = (255,) + ROJO                                            # la franja se pinta directo en el lienzo: aquí lleva alfa

    def arma_reto(s, e, i):
        m = 250 if not CROMA else 205; a = renglon('MI RETO:', NEGRO, 300, maximo=m); b = renglon('VENDER EN', ROJO if not CROMA else NEGRO, a['base'] + 30, maximo=m)
        s.gancho = [a, b] + ([renglon('20 SEGUNDOS.', ROJO, b['base'] + 30, maximo=m)] if CROMA else []); s.fin_gancho = s.gancho[-1]['base']
        s.tit = []
        for t0, t1, n, r, d in TITULOS:
            A = renglon(n, NEGRO, 300, maximo=205); tb = ajusta(r, 930, 205); B = renglon(r, ROJO, A['base'] + max(28, acento_extra(r, tb) + 12), tam=tb); s.tit.append((t0, t1, A, B, d))
        # reloj
        R = 430; im = Image.new('RGBA', (R * 2 + 8, R * 2 + 8), ROJO + (0,)); im2 = Image.new('RGBA', (im.width * 2,) * 2, ROJO + (0,)); ImageDraw.Draw(im2).ellipse((8, 8, im2.width - 9, im2.width - 9), fill=ROJO + (255,))
        s.disco = Capa(de_pil(im2.resize(im.size, Image.LANCZOS))); s.R = R; f = fuente('titular', 470); s.num = {n: capa_texto(str(n), f, BLANCO, 8) for n in range(21)}
        s.seg = capa_texto('segundos', fuente('texto', 74, 800), BLANCO, 8); s.eti = pildora('Residencia profesional', 27, NEGRO, px=26, alto=60); s.listo = pildora('Reto cumplido', 32, ROJO, px=30, alto=74)
        s.hecho = Capa(capa_texto('Comercial hecho con IA', fuente('texto', 29, 700), NEGRO, 6).i, 6)
        s.pasos = [pildora(f'Corrección {n} de 4', 32, NEGRO, px=30, alto=68) for n in (1, 2, 3, 4)]
        # pedido a la IA
        s.f_ped = fuente('texto', 70, 700); s.boton = Capa(de_pil(caja(116, 116, 58, ROJO))); s.fl = flecha(54, 40); so, _ = sombra_silueta(de_pil(caja(900, 370, 44, BLANCO)), 30, .24); s.som_ped = Capa(so); s.som_ped.sombra = True
        # anuncio malo
        y, x = np.mgrid[0:H, 0:W].astype(np.float32); an = np.arctan2(y - 1000, x - 540); ray = (np.sin(an * 14) > 0).astype(np.float32); ray = cv2.GaussianBlur(ray, (0, 0), 1.2)
        d = np.clip(np.hypot(x - 540, y - 1000) / 1150, 0, 1)[..., None]; az = (1 - d) * np.array([255, 150, 60], np.float32) + d * np.array([150, 40, 10], np.float32); s.azul = u8(az * (1 - .13 * ray[..., None]))
        AM, AZ = (255, 226, 0), (10, 20, 110); s.mal = [texto_borde('¡¡GRAN', 225, AM, AZ, 16), texto_borde('OFERTA!!', 184, AM, AZ, 16)]; s.llame = texto_borde('¡¡LLAME YA!!', 132, BLANCO, (220, 0, 160), 14)
        s.bien = [capa_texto('GRAN', fuente('titular', 330), NEGRO), capa_texto('OFERTA', fuente('titular', 330), ROJO)]; s.llame2 = capa_texto('LLAME YA', fuente('titular', 150), BLANCO)
        k = 2; D = 520; im = Image.new('RGBA', (D * k, D * k), (255, 226, 0, 0)); an = np.linspace(0, 2 * np.pi, 41)[:-1]; rr = np.where(np.arange(40) % 2, .40, .49) * D * k
        ImageDraw.Draw(im).polygon([(D * k / 2 + r * np.cos(a), D * k / 2 + r * np.sin(a)) for a, r in zip(an, rr)], fill=(255, 226, 0, 255), outline=(220, 0, 60, 255), width=16); im = im.resize((D, D), Image.LANCZOS)
        fb = fuente('texto', 190, 900); ImageDraw.Draw(im).text((D / 2, D / 2), '$??', font=fb, fill=(220, 0, 60, 255), anchor='mm'); s.estrella = Capa(de_pil(im))
        pr = lambda n: (lambda q: Capa(opaca(q) if CROMA else q))(s._prod(f'productos/{n}.webp', 900)); pe, fr = pr('pepsi-light'), pr('frijoles-la-olla-am'); s.papas = Capa(pr('papas-sr-papa').i)
        # capa, x, y, escala, giro y hacia dónde sale volando (en el espacio de la tarjeta)
        s.monton = [(pe, 170, 1360, 640 / pe.h, -18, (-1.3, .1)), (fr, 730, 1480, 700 / fr.w, 9, (1.2, .5)), (pe, 860, 1060, 760 / pe.h, 15, (1.3, -.35))]; s.papas0 = (420, 1130, 700 / s.papas.h, -10)
        # sello de rechazo
        f = fuente('titular', 168); w = int(f.getlength('NO VENDE.')) + 96; im = caja(w, 250, 26, BLANCO, ROJO, 14); ImageDraw.Draw(im).text((w / 2, 125 + alto_mayus(f) / 2), 'NO VENDE.', font=f, fill=ROJO + (255,), anchor='ms'); s.sello = Capa(de_pil(im))
        F = abre(s.ruta('fotos/refrigerador-ejemplo.webp'))[..., :3]; F = cv2.resize(F, (W, H), interpolation=cv2.INTER_AREA); s.foto = cv2.GaussianBlur(F, (0, 0), 9)
        som, o = sombra_silueta(de_pil(caja(585, 1040, 34, BLANCO)), 34, .30); s.som = Capa(som); s.som.sombra = True; q, o = sombra_silueta(s.papas.i); s.papas_s = Capa(q); s.papas_s.sombra = True

    # ---------- fondos ----------
    def _lleno(s, img): return cv2.cvtColor(img, cv2.COLOR_BGR2BGRA) if s.croma else img.copy()
    def _crema(s, t, col, fuerza=1.):
        z = 1 + .07 * (t / DUR); g = cv2.warpAffine(s.brillo, np.array([[z, 0, 540 * (1 - z)], [0, z, 1170 * (1 - z)]], np.float32), (W, H))[..., None] * .19 * fuerza
        return u8(s.crema * (1 - g) + np.array(col[::-1], np.float32) * g + s.grano)
    def _verde(s):
        if s.croma: return np.zeros((H, W, 4), np.uint8)
        q = np.full((H, W, 3), VERDE_FORO[::-1], np.uint8)
        for x in (150, 930):
            for y in (300, 1660): cv2.line(q, (x - 40, y), (x + 40, y), (235, 255, 240), 12); cv2.line(q, (x, y - 40), (x, y + 40), (235, 255, 240), 12)
        return q

    # ---------- lo que se ve dentro de la tarjeta (en tamaño de pantalla completa) ----------
    def _malo(s, t):
        q = s._lleno(s.azul); z = 1 + .05 * np.sin(t * 16)
        for c, x, y, k, g, _ in s.monton: pinta(q, c, x, y + 8 * np.sin(t * 9 + x), k, g + 2.5 * np.sin(t * 8 + y))
        x, y, k, g = s.papas0; pinta(q, s.papas, x, y, k, g + 2.5 * np.sin(t * 8))
        pinta(q, s.mal[0], 540, 235, z, -5); pinta(q, s.mal[1], 540, 470, z, -5); pinta(q, s.llame, 540, 1790, 1 + .05 * np.sin(t * 16 + 2), 3); return q

    def _marca(s, t):
        q = s._lleno(s._crema(t, ROJO)); q[1570:, :, :3] = ROJO[::-1]
        for c, x, y, k, g, _ in s.monton if t < 9.0 else (): pinta(q, c, x, y, k, g)
        x, y, k, g = s.papas0; pinta(q, s.papas, x, y, k, g); pinta(q, s.bien[0], 540, 260); pinta(q, s.bien[1], 540, 600); pinta(q, s.llame2, 540, 1700); return q

    def contenido(s, t):
        if t < 6.0: return s._malo(t)
        if t < 6.45:                                         # el rojo barre al azul
            a, b = s._malo(6.0), s._marca(t); p = flujo(tramo(t, 6.0, 6.45)); x = -300 + (W + 600) * p; yy, xx = np.mgrid[0:H, 0:W]; d = xx - (yy - H / 2) * .28 - x
            q = np.where((d < 0)[..., None], b, a); q[np.abs(d) < 46] = ROJO[::-1] + ((255,) if s.croma else ()); return q
        if t < 9.0: return s._marca(t)
        if t >= 11.5: q = s._lleno(s._crema(t, AMBAR)); s.papas_final(q, t); return q
        fondos = [(9.0, lambda: s._lleno(s._crema(t, AMBAR))), (10.5, s._verde), (11.0, lambda: s._lleno(s.foto))]; j = max(i for i, f in enumerate(fondos) if t >= f[0]); q = fondos[j][1]()
        if j and t < fondos[j][0] + .17: y = int(H * (1 - flujo((t - fondos[j][0]) / .17))); q[:y] = fondos[j - 1][1]()[:y]
        p = rebote(tramo(t, 9.06, 9.5), 1.6); x0, y0, k0, g0 = s.papas0; k1 = 1130 / s.papas.h; x, y, k, g = x0 + (540 - x0) * p, y0 + (985 - y0) * p, k0 + (k1 - k0) * p, g0 + (-3 - g0) * p
        k *= 1 + .05 * np.exp(-9 * ((t - 9) % .5)) * (t > 10.5); pinta(q, s.papas_s, x + 14, y + 26, k, g); pinta(q, s.papas, x, y, k, g); return q

    def papas_final(s, cv, t):
        """Escena de papas: el producto ya está en cuadro; revienta el aro y entran las letras."""
        e = s.pa; u = t - 11.5; ou = W * 1.15 * s.P(e['sal'], t); vida = lim(u / 2.9); q = lim(u / .32); p = flujo(tramo(t, 11.5, 11.95)); hh = e['cp'].h * e['k']; k0 = 1130 / hh
        if q > 0: s.aro(cv, e, 540 - ou * 1.2, e['ya'], e['ka'] * (.25 + .75 * rebote(q, 1.9)) * (1 + .05 * vida), -12 + 7 * u, u, lim(q * 3), 1.02 + .05 * vida)
        a = (u - .10) / .25; b = (u - .25) / .30
        if a > 0: pinta(cv, e['a']['capa'], 540 - ou, e['a']['y'] + 90 * (1 - frena(a)), 1, 0, lim(a * 2.5))
        if b > 0: pinta(cv, e['b']['capa'], 540 - ou * 1.03, e['b']['y'], .5 + .5 * rebote(b, 2.4), 0, lim(b * 4))
        k = e['k'] * (k0 + (1 - k0) * p); y = 985 + (e['py'] - 985) * p - 6 * np.sin(2 * np.pi * (u - .5) / 2.2) * lim((u - .6) / .3); g = -3 - 6 * s.P(e['sal'], t); x = 540 - ou * 1.08
        pinta(cv, e['sp'], x, e['spy'], 1, 0, p * .95); pinta(cv, e['cs'], x + 9, y + 20, k, g); pinta(cv, e['cp'], x, y, k, g)

    # ---------- tarjeta ----------
    def tarjeta(s, cv, q, cx, cy, w, h, r, borde, fondo=BLANCO):
        w, h = int(round(w)), int(round(h)); k = max(w / W, h / H)
        if q is None: pq = np.full((h, w, 4), 255, np.uint8)
        else:
            M = np.array([[k, 0, w / 2 - 540 * k], [0, k, h / 2 - 960 * k]], np.float32); pq = cv2.warpAffine(q, M, (w, h), flags=cv2.INTER_AREA)
            if pq.shape[2] == 3: pq = cv2.cvtColor(pq, cv2.COLOR_BGR2BGRA)
        if r > 0 or borde > 0:
            m = np.array(caja(w, h, int(r), BLANCO))[..., 3:].astype(np.float32) / 255; pq = u8(pq * m)
            if borde >= 1: b = np.array(caja(w, h, int(r), None, BLANCO, int(borde)))[..., 3:].astype(np.float32) / 255; pq = u8(pq * (1 - b) + 255 * b)
        pinta(cv, Capa(pq), cx, cy)

    def _pedido(s, cv, t):
        y0 = 1180 if not s.croma else 1430; w, h = 900, 370; e = .6 + .4 * rebote(tramo(t, 2.12, 2.42), 1.8)
        if t < 2.12: return
        im = caja(w, h, 44, BLANCO); d = ImageDraw.Draw(im); n = int(lim((t - 2.35) / .72) * sum(map(len, PEDIDO))); y = 122
        for j, l in enumerate(PEDIDO):
            v = l[:max(n, 0)]; n -= len(l); d.text((62, y), v, font=s.f_ped, fill=NEGRO + (255,), anchor='ls')
            if (n < 0 or j == len(PEDIDO) - 1) and (t < 3.1 or int(t * 4) % 2 == 0): x = 70 + s.f_ped.getlength(v); d.rectangle((x, y - 62, x + 6, y + 12), fill=ROJO + (255,)); break
            y += 92
        c = Capa(de_pil(im)); pinta(cv, s.som_ped, 540, y0 + 20, e); pinta(cv, c, 540, y0, e)
        z = 1 - .16 * np.sin(np.pi * tramo(t, 3.14, 3.36)); pinta(cv, s.boton, 540 + 364 * e, y0 + 100 * e, e * z); pinta(cv, s.fl, 540 + 364 * e, y0 + 100 * e, e * z, -90)

    def _reto(s, cv, t):
        # gancho
        if t < 2.2:
            sale = flujo(tramo(t, 1.95, 2.2))
            for j, r in enumerate(s.gancho): z = 1 + .06 * (1 - frena(t / .22)); pinta(cv, r['capa'], 540 - W * 1.1 * sale, r['y'], z)
        # tarjeta
        if t < 3.45: s._pedido(cv, t)
        else:
            y0 = 1180 if not s.croma else 1430; p = rebote(tramo(t, 3.45, 3.82), 1.1); g = flujo(tramo(t, 11.66, 12.06)); tiembla = 26 * np.exp(-11 * (t - 4.55)) * np.sin(60 * (t - 4.55)) if t > 4.55 else 0
            w, h, cy = 900 + (585 - 900) * p, 370 + (1040 - 370) * p, y0 + (CY - y0) * p; w, h, cy = w + (W - w) * g, h + (H - h) * g, cy + (960 - cy) * g
            pinta(cv, s.som, 540 + tiembla, cy + 26, h / 1040, 0, lim(p) * (1 - g)); s.tarjeta(cv, s.contenido(t), 540 + tiembla, cy, w, h, 34 * (1 - g), 12 * (1 - g))
            G = lambda x, y: (540 + (x - 540) * K0 + tiembla, CY + (y - 960) * K0)
            # precio inventado: pegado, tachado y fuera
            if 3.6 < t < 8.5:
                v = max(t - 7.78, 0); x, y = G(830, 770); k = K0 * rebote(tramo(t, 3.6, 3.95), 2.2) * (1 + .05 * np.sin(t * 12) * (t < 6)); g2 = 12 + 5 * np.sin(t * 5) * (t < 6) + 150 * v; X, Y = x + 210 * v, y - 420 * v + 3900 * v * v
                pinta(cv, s.estrella, X, Y, k * 1.1, g2)
                z = frena(tramo(t, 7.5, 7.66))
                if z > 0:
                    c, sn = np.cos(np.radians(g2 - 20)), np.sin(np.radians(g2 - 20)); L = 150; pa, pb = (X - c * L, Y - sn * L), (X - c * L + 2 * L * c * z, Y - sn * L + 2 * L * sn * z); neg = NEGRO[::-1] + ((255,) if s.croma else ())
                    cv2.line(cv, tuple(int(v * 16) for v in pa), tuple(int(v * 16) for v in pb), neg, 22, cv2.LINE_AA, 4)
            # sobran productos
            if 9.0 <= t < 9.7:
                v = t - 9.0
                for c, x, y, k, g3, (dx, dy) in s.monton: X, Y = G(x, y); z = (v / .5) ** 1.7; pinta(cv, c, X + dx * 900 * z, Y + dy * 900 * z - 60 * v, k * K0, g3 + dx * 240 * v)
            # sello
            if 4.42 < t < 6.3: z = tramo(t, 4.42, 4.56); f = tramo(t, 5.98, 6.28); pinta(cv, s.sello, 540 + tiembla + 1100 * f * f, 1330 - 120 * f, (2.4 - 1.4 * z ** 2) * 1.0, -11 + 30 * f, lim(z * 2.5))
            for j, (a, b) in enumerate(((6.0, 7.5), (7.5, 9.0), (9.0, 10.5), (10.5, 11.7))):
                if a + .1 < t < b: pinta(cv, s.pasos[j], 540, CY + 520, rebote(tramo(t, a + .1, a + .36), 2.4))
        for t0, t1, A, B, d in s.tit:
            if t0 <= t < t1 + .1:
                f = 1 - lim((t - t1) / .1); a = (t - t0) / .2; b = (t - t0 - d) / .26; up = -70 * (1 - f)
                pinta(cv, A['capa'], 540, A['y'] + 60 * (1 - frena(a)) + up, 1, 0, lim(a * 3) * f)
                if b > 0: pinta(cv, B['capa'], 540, B['y'] + up, .55 + .45 * rebote(b, 2.4), 0, lim(b * 4) * f)

    # ---------- reloj ----------
    def reloj(s, cv, t):
        x1, y1, r1 = 922, 146, 70
        if t >= RELOJ[1]:
            z = rebote(tramo(t, 22.0, 22.3), 2.6); pinta(cv, s.listo, 1000 - s.listo.w / 2, y1, .55 + .45 * z); return
        queda = RELOJ[1] - max(t, RELOJ[0]); n = int(np.ceil(queda - 1e-6)); fr = 1 - (queda % 1 or 1)
        p = 1. if s.croma else flujo(tramo(t, 1.95, 2.5)); r = s.R + (r1 - s.R) * p; x, y = 540 + (x1 - 540) * p, 1290 + (y1 - 1290) * p - 190 * np.sin(np.pi * p)
        if not s.croma and t < 1.95: r *= 1 + .025 * np.sin(np.pi * 2 * t) ** 2
        lat = .07 * np.exp(-8 * fr) if t > 2.5 else 0
        if n <= 3 and t > 2.5: lat *= 2.4
        k = r / s.R * (1 + lat); pinta(cv, s.disco, x, y, k); q = (1 - p) ; pinta(cv, s.num[n], x, y - 46 * q, k * (1.13 if p > .5 else 1.), 0, 1)
        if q > .3: pinta(cv, s.seg, x, y + 268 * k, k, 0, q)
        # aro que se vacía
        R = r * 1.0 + 9 + 14 * q; g = 7 + 9 * q; m = int(R + 1.5 * g + 6); a = np.zeros((m * 2, m * 2), np.uint8); cv2.ellipse(a, (m * 16, m * 16), (int(R * 16 + g * 16),) * 2, -90, 0, 360 * queda / 20, 255, int(g), cv2.LINE_AA, 4)
        pinta(cv, Capa(cv2.merge([cv2.multiply(a, c / 255.) for c in NEGRO[::-1]] + [a])), x, y)

    # ---------- cuadro ----------
    def cuadro(s, t, con_logo=True):
        esc = [e for e in s.esc[1:] if e['ent'][0] < t < e['sal'][1]] if t >= 12.06 else []; col, tot = np.zeros(3, np.float32), 0
        for e in esc: p = max((1 if e is s.pa else s.P(e['ent'], t)) - s.P(e['sal'], t), 0); col += e.get('ac', np.array(ROJO[::-1], np.float32)) * p; tot += p
        cv = np.zeros((H, W, 4), np.uint8) if s.croma else s._crema(t, tuple((col / tot)[::-1]) if tot else ROJO, min(tot, 1) if esc else 1)
        if t < 12.06: s._reto(cv, t)
        for e in esc: s.papas_final(cv, t) if e is s.pa else getattr(s, 'pinta_' + e['tipo'])(cv, e, t)
        if con_logo: s.fijo(cv, t)
        return cv

    def fijo(s, cv, t):
        """Logo, reloj y rótulos: van al final y sin desenfoque."""
        pinta(cv, s.logo, 80, 100)
        if t < 1.95: pinta(cv, s.eti, 1000 - s.eti.w / 2, 146) if not s.croma else pinta(cv, s.eti, 540, s.fin_gancho + 74)
        if t > 19.2: pinta(cv, s.hecho, 80, 226, 1, 0, tramo(t, 19.2, 19.5))
        s.reloj(cv, t)

    def final(s, t):
        n = 1
        if not s.croma:
            if any(a <= t <= b for a, b in BLUR): n = 7
            if 11.64 < t < 12.1 or 1.95 < t < 2.5: n = 16
            for e in s.esc[1:]:
                if e is not s.pa and e['ent'][0] - .03 < t < e['ent'][1] + .34: n = max(n, 12)
                if e['sal'][0] - .03 < t < e['sal'][1]: n = max(n, 9)
        if n == 1: q = s.cuadro(t)
        else:
            ac = np.zeros((H, W, 3), np.float32)
            for j in range(n): cv2.accumulate(s.cuadro(max(t + ((j + .5) / n - .5) * .5 / FPS, 0), False), ac)
            ac /= n; v = max(abs(s.P(T, t + .25 / FPS) - s.P(T, t - .25 / FPS)) * W * 1.1 for e in s.esc[1:] for T in (e['ent'], e['sal'])) if t > 12.1 else 0; k = int(round(v / n))
            if k > 1: ac = cv2.blur(cv2.blur(ac, (k, 1)), (max(k // 2, 1), 1))
            q = u8(ac); s.fijo(q, t)
        if not s.croma: return q
        # croma: borde blanco tipo calcomanía alrededor de todo y verde plano atrás
        al = q[..., 3]; d = cv2.distanceTransform((al < 128).astype(np.uint8), cv2.DIST_L2, 5); o = np.maximum(np.clip(11.5 - d, 0, 1) * 255, 0).astype(np.uint8)
        base = np.full((H, W, 3), VERDE[::-1], np.uint8); m = cv2.merge([o] * 3); base = cv2.add(cv2.multiply(base, cv2.bitwise_not(m), scale=1 / 255), m)
        return cv2.add(cv2.multiply(base, cv2.merge([cv2.bitwise_not(al)] * 3), scale=1 / 255), q[..., :3])


def _tramo(a):
    croma, i0, i1, salida = a; v = Comercial(croma)
    p = subprocess.Popen(['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-vf', 'scale=out_color_matrix=bt709:out_range=tv,format=yuv420p', '-c:v', 'libx264', '-crf', '15', '-preset', 'medium', '-g', '30',
                          '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-video_track_timescale', '15360', salida], stdin=subprocess.PIPE)
    for i in range(i0, i1): p.stdin.write(v.final(i / FPS).tobytes())
    p.stdin.close(); assert p.wait() == 0; return salida


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); p.add_argument('--croma', action='store_true'); p.add_argument('--salida'); p.add_argument('--revisar', metavar='HOJA.jpg'); p.add_argument('--tiempos'); a = p.parse_args()
    if a.revisar:
        v = Comercial(a.croma); [print('AVISO:', x) for x in v.avisos]
        ts = [float(x) for x in a.tiempos.split(',')] if a.tiempos else [0, 1, 2.2, 2.9, 3.6, 4.2, 4.8, 5.6, 6.2, 7, 7.7, 8, 8.6, 9.2, 9.9, 10.8, 11.3, 11.7, 11.85, 12.6, 13.9, 14.8, 16.9, 18.5, 20, 23]
        fs = [cv2.resize(v.final(t), (360, 640), interpolation=cv2.INTER_AREA) for t in ts]
        while len(fs) % 6: fs.append(np.full_like(fs[0], 255))
        cv2.imwrite(a.revisar, np.vstack([np.hstack(fs[i:i + 6]) for i in range(0, len(fs), 6)]), [1, 90])
    if a.salida:
        import musica
        N = int(DUR * FPS); nc = os.cpu_count() or 1; m = nc * 3; c = [round(N * i / m) for i in range(m + 1)]
        with tempfile.TemporaryDirectory() as tmp:
            with mp.get_context('spawn').Pool(nc) as pool: ps = pool.map(_tramo, [(a.croma, c[i], c[i + 1], f'{tmp}/{i:02d}.mp4') for i in range(m)], chunksize=1)
            Path(tmp, 'l.txt').write_text(''.join(f"file '{x}'\n" for x in ps)); musica.pista(f'{tmp}/a.wav')
            subprocess.run(['ffmpeg', '-y', '-v', 'error', '-f', 'concat', '-safe', '0', '-i', f'{tmp}/l.txt', '-i', f'{tmp}/a.wav', '-map', '0:v', '-map', '1:a', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '256k', '-movflags', '+faststart', a.salida], check=True)
        print('Video:', a.salida)


if __name__ == '__main__': main()
