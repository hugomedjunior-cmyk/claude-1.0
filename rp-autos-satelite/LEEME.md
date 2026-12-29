# RP Autos y Camiones: anuncio "toma satélite" (22 s)

1. Pon en `tomas/` los vuelos `avenida.mp4` y `frente.mp4`, y la locución `voz.mp3`. Pon en `marca/` el archivo `escudo.png`. No van en el repositorio.
2. `python3 preparar.py` saca los cuadros, sigue el piso y mejora la nitidez (unos 6 minutos).
3. Escribe los modelos en `modelos.json`.
4. `python3 satelite.py --revisar hoja.jpg` enseña cuadros sueltos.
5. `python3 satelite.py --salida listos/anuncio.mp4` hace el video. Si solo cambiaron los modelos: agrega `--partes 4 5 6 7`.

Necesita `ffmpeg` y Python con `numpy`, `scipy`, `pillow` y `opencv-python-headless`. Usa código de `../rp-autos-eleccion` y `../rp-autos-comercial`.
