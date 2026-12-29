# Mi reto: vender en 20 segundos

Comercial vertical (1080 × 1920, 30 cuadros, 24 s) para Minisúper AM, contado por un residente que corrige a una IA hasta que el anuncio funciona.

## Problema y solución

| Segundo | Lo que falló | La regla que se le dio a la IA | Lo que cambia en pantalla |
|---|---|---|---|
| 3.5 – 6 | Anuncio genérico, ruidoso | — | Sello "No vende." |
| 6 – 7.5 | Colores de otra marca | Azul no. Rojo AM. | El rojo barre al azul |
| 7.5 – 9 | Precio que nadie dio | Sin precios inventados. | El precio se tacha y se cae |
| 9 – 10.5 | Todo compite por la atención | Un producto a la vez. | Salen volando los que sobran |
| 10.5 – 11.5 | No hay estudio | Fondo verde. | El fondo cambia por la tienda |
| 11.5 – 24 | — | — | El anuncio corregido llena la pantalla y se vuelve el comercial |

"Entrenar" aquí significa dar reglas, ejemplos y correcciones. No se reentrenó ningún modelo.

## Cómo se hace

```bash
pip install opencv-python-headless numpy pillow scipy
python3 comercial.py --revisar hoja.jpg                  # cuadros clave
python3 comercial.py --salida listos/comercial.mp4       # con fondo, lista para publicar
python3 comercial.py --croma --salida listos/croma.mp4   # sobre verde, para CapCut
```

- Los textos están en `GUION` y `TITULOS`, al inicio de `comercial.py`.
- El logo, la canasta, los productos, las letras y los datos de contacto salen de la skill `disenador-miniam`. Si no la encuentra, pon su carpeta en la variable `DISENADOR_MINIAM`.
- `musica.py` genera la música y los efectos por código: 120 golpes por minuto, cada corte cae en un golpe.
- La versión croma no lleva sombras ni transparencias, y cada elemento tiene borde blanco para que el recorte salga limpio.
