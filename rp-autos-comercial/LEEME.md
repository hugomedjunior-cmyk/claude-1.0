# Comercial de RP Autos & Camiones

Arma un comercial vertical de 30 s (1080×1920, 30 cuadros por segundo) con el vuelo real del lote, textos animados, contornos que siguen a los vehículos, subtítulos, música y voz.

El guion, la escaleta y las tomas que faltan están en [GUION.md](GUION.md).

## Qué necesita

Python con `opencv-python-headless`, `numpy`, `pillow` y `scipy`, además de `ffmpeg`. Estos archivos no se suben al repositorio:

| Archivo | Qué es |
|---|---|
| `tomas/avenida.mp4`, `tomas/frente.mp4`, `tomas/lona.mp4` | Los tres vuelos originales |
| `tomas/voz.mp3` | La locución |
| `marca/escudo.png` | El escudo dorado, con fondo transparente |

## Cómo se usa

```bash
python3 comercial.py --revisar hoja.jpg --tiempos 0 5 10   # cuadros sueltos, en segundos
python3 comercial.py --salida listos/RP.mp4                # video completo con sonido
```

Los textos de cada escena están en su función (`escena1` a `escena6`). Las tomas, los vehículos y los tiempos de la voz están en las tablas del principio de `comercial.py`. La música y los efectos salen de `sonido.py`.

Si cambias un contorno o una toma, borra `trabajo/pistas.json` para que se vuelva a calcular el seguimiento.

## Licencias

Las letras Anton y Barlow Condensed usan la licencia SIL OFL (en `fuentes/`). La música y los efectos se generan por código.
