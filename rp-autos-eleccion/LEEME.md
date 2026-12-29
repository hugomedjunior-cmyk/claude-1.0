# El poder de una buena elección

Comercial vertical de 30 s para RP Autos y Camiones, en negro, blanco y rojo, hecho con las tomas reales del lote.

## Qué hay aquí

| Archivo | Para qué |
|---|---|
| `GUION.md` | Escenas, frases con su segundo y decisiones |
| `tomas.py` | Saca los cuadros, sigue cada vehículo y sube la nitidez juntando cuadros vecinos (sin IA generativa) |
| `eleccion.py` | El montaje: textos, selector rojo, gráficos técnicos, tarjetas y firma |
| `pista.py` | Música, efectos y mezcla. Usa los instrumentos de `../rp-autos-comercial/sonido.py` |
| `fuentes/` | Archivo (letra variable) y su licencia libre |

Los videos, la voz y el logotipo no se guardan en el repositorio.

## Cómo se vuelve a hacer

Necesita Python con `numpy`, `scipy`, `opencv-python-headless` y `pillow`, además de `ffmpeg`.

1. Pon los vuelos en `tomas/avenida.mp4`, `tomas/frente.mp4` y `tomas/lona.mp4`, la voz en `tomas/voz.mp3` y el logotipo en `marca/escudo.png`.
2. `python3 tomas.py` prepara las tomas (unos 3 minutos, una sola vez).
3. `python3 eleccion.py --revisar trabajo/hoja.jpg --tiempos 1 5 14 23.8 28` enseña cuadros sueltos en segundos.
4. `python3 eleccion.py --salida listos/RP.mp4` hace el video (unos 2 minutos). Con `--partes 3 4` rehace solo esos tramos de 2.5 s.

## Qué cambiar y dónde

- Textos: en la función de cada escena (`escena1` a `escena5`) de `eleccion.py`.
- Teléfono y lema: al final de `escena5`.
- Momento en que entra cada frase: la tabla `VOZ`. Los textos se mueven solos con ella.
- Tomas y encuadres: la tabla `TOMAS` de `tomas.py`.
