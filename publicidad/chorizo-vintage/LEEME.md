# El Chorizo contra La Cobija

Historia animada de lucha libre, vertical 1080x1920, 35.5 s, 24 fps. Usa el motor, las fuentes y los materiales de `../video-vintage`.

**Precios:** se escriben en `precios.json`. Mientras algún renglón diga `[PRECIO]`, el video sale sin precios. Con los datos completos se agrega sola la escena "Cartelera de chorizos" (4.5 s) y la música se alarga.

```bash
python3 film.py cuadros 3 7.4 12.1 15.8 20.6 35   # prueba rápida: hoja.png
python3 film.py video                             # mudo.mp4
python3 audio.py                                  # mezcla.wav
ffmpeg -i mudo.mp4 -i mezcla.wav -c:v copy -af volume=-1.4dB -c:a aac -b:a 192k -shortest -movflags +faststart final.mp4
python3 film.py portada portada.png               # portada del reel
python3 film.py cartel cartel45.png               # cartelera 4:5
python3 film.py cartel916 cartel916.png           # cartelera 9:16
```

- `pagina/`: la cartelera editable desde el celular (se abre con un servidor web, no con doble clic).
- Voz: ElevenLabs, voz "Juan Pablo". Música y efectos: originales, hechos por `audio.py`.
- Es una historia animada, no el testimonio de un cliente real.
