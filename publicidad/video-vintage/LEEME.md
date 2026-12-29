# Video vintage: "Eran las 8:30"

Vertical 1080x1920, 32.5 s, 24 fps. Teléfono, dirección y horario están al inicio de `film.py`.

```bash
apt-get install -y libegl1 libgl1 ffmpeg
pip install numpy scipy opencv-python-headless skia-python
python3 film.py cuadros 2.5 7.6 13 16.8 24.5 32   # prueba rápida: hoja.png
python3 film.py video                             # mudo.mp4
python3 film.py post post.png                     # imagen 4:5
python3 audio.py                                  # mezcla.wav
ffmpeg -i mudo.mp4 -i mezcla.wav -c:v copy -c:a aac -b:a 256k -shortest -movflags +faststart final.mp4
```

- Voz: ElevenLabs, voz "Marisol". Música y efectos: originales, hechos por `audio.py`.
- Es una historia animada, no el testimonio de un cliente real.
