# Texto y dibujos animados sobre un video de la tienda

Toma un video grabado con el celular y le escribe encima: títulos que entran palabra por palabra, círculos de plumón que siguen a cada producto, una mancha de salsa que se limpia con un trapo y el cierre de Minisúper AM.

```bash
pip install opencv-python-headless numpy pillow scipy
python3 animar.py video.mp4 --revisar hoja.jpg            # cuadros clave
python3 animar.py video.mp4 --salida listos/final.mp4     # video completo, 1080 x 1920
```

- `PUNTOS` dice dónde está cada producto; el programa lo sigue cuando se mueve la cámara. Si lo cambias, borra `trabajo/pistas.json`.
- Los textos están en `Sobre.__init__` y los tiempos en `cuadro()`. Son de un video en particular (18.2 s): para otro hay que ajustarlos.
- La música es la del video original; los efectos se suman encima.
- Usa el motor de `../comercial-residencia` y la skill `disenador-miniam`.
- El video original y los exportados no se suben al repositorio.
