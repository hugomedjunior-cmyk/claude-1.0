"""Prepara las tomas del anuncio "toma satélite": bajada del dron, seguimiento del piso y acercamientos nítidos. No hay IA generativa.
Usa las funciones de ../rp-autos-eleccion/tomas.py.

  python3 preparar.py [toma ...]     prepara todo o solo las tomas que se nombren"""
import json, subprocess, sys
from concurrent.futures import ProcessPoolExecutor, ThreadPoolExecutor
from pathlib import Path
AQUI = Path(__file__).resolve().parent; sys.path.append(str(AQUI.parent / 'rp-autos-eleccion'))
import tomas as T

TRAB = AQUI / 'trabajo'; T.AQUI, T.TRAB = AQUI, TRAB
BAJA = (9.5, 44.0)                                                          # segundos del vuelo "avenida" que se ven en la bajada
# vuelo, segundos, segundo de referencia, contorno, recorte (ancho, alto), centro del recorte en la referencia, ampliación
T.TOMAS = {
    'lote': ('avenida', 38.0, 48.7, 46.5, 'piso', (580, 720), (940, 360), 2.5),
    'fila': ('avenida', 55.0, 58.0, 57.5, 'piso', (1280, 720), (640, 360), 1.85),
    'pickups': ('frente', 41.0, 43.6, 42.3, [(365, 200), (560, 200), (720, 230), (735, 330), (640, 400), (420, 330)], (500, 440), (545, 405), 2.7),
    'vans': ('avenida', 78.9, 81.6, 80.3, [(610, 300), (700, 285), (845, 320), (840, 440), (715, 440)], (500, 440), (790, 352), 2.7),
    'cajas': ('avenida', 69.4, 71.7, 70.6, [(870, 225), (1240, 235), (1235, 470), (870, 450)], (470, 620), (1045, 340), 2.8),
}
NITIDO = {'lote': 42.6}                                                     # antes de este segundo solo hace falta el seguimiento


def bajada():
    d = TRAB / 'bajada'; d.mkdir(parents=True, exist_ok=True); a, b = T.n(BAJA[0]), T.n(BAJA[1])
    if len(list(d.glob('*.jpg'))) < b - a: subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', f'{a / 30 - .001:.4f}', '-i', str(AQUI / 'tomas' / 'avenida.mp4'), '-frames:v', str(b - a), '-start_number', str(a), '-q:v', '2', str(d / '%05d.jpg')], check=True)


def main():
    ks = sys.argv[1:] or list(T.TOMAS); (TRAB / 'hd').mkdir(parents=True, exist_ok=True); f = TRAB / 'plan.json'
    with ThreadPoolExecutor(3) as ex: b = ex.submit(bajada); list(ex.map(T.saca, ks)); b.result()
    with ProcessPoolExecutor(4) as ex:
        p = json.loads(f.read_text()) if f.exists() else {}; p.update(dict(zip(ks, ex.map(T.plan, ks)))); f.write_text(json.dumps(p)); print('seguimiento listo', flush=True); t = []
        for k in ks:
            e = p[k]; (TRAB / 'hd' / k).mkdir(exist_ok=True); w, h, z = e['w'], e['h'], e['z']; t += [(k, i, x - w / 2, y - h / 2, w, h, z) for i, (x, y) in ((int(i), c) for i, c in e['centro'].items()) if i >= T.n(NITIDO.get(k, 0)) and not (TRAB / 'hd' / k / f'{i:05d}.jpg').exists()]
        list(ex.map(T._uno, t, chunksize=4))
    print('listas:', ' '.join(ks))


if __name__ == '__main__': main()
