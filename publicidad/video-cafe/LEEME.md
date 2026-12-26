# Video: Café de cafetería, en tu casa

Vertical 1080x1920, 12 s, 60 fps, en bucle. Precios, teléfono, dirección y horario están al inicio de `film.py`.

```bash
apt-get install -y libegl1 libgl1 ffmpeg
pip install numpy scipy opencv-python-headless skia-python
python3 sim.py 11                      # café cayendo en leche (cafe11.npy, unos 15 s)
python3 film.py cuadros 0 3.6 5.9 8.9  # prueba rápida: hoja.png
python3 film.py video                  # mudo.mp4
python3 audio.py                       # mezcla.wav
ffmpeg -i mudo.mp4 -i mezcla.wav -c:v copy -c:a aac -b:a 256k -shortest -movflags +faststart final.mp4
```

Música y efectos: originales, generados por `audio.py`. Fuentes: Anton e Instrument Sans (licencia OFL).
El vaso y el café son una ilustración animada, no una foto del producto servido.
