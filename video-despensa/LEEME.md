# Video: La reata (5 productos de la despensa)

Vertical 1080x1920, 60 cuadros por segundo, 18.1 segundos, con música y efectos. Archivo: `La_Reata_5_de_despensa_MinisuperAM.mp4`. La portada está en `portada.jpg` y los textos para publicar en `descripcion.txt`.

## La idea

Una reata roja dibuja el 5, se abre como ventana y va lazando cada producto hasta llegar al botón "Manda tu lista". Cada producto hace lo suyo: el elote salta, la gota de Maggi apaga la luz, las palomitas llenan la pantalla, la tortilla se enrolla en burrito y a la Coca le cae hielo.

| Segundo | Producto | Texto |
|---|---|---|
| 0.0 | Los cinco | 5 productos que no pueden faltar en tu despensa |
| 2.2 | Elote | Elote dorado / Abres y ya hay ensalada. |
| 4.3 | Maggi | Jugo Maggi / La carne pide unas gotas. |
| 6.4 | ACT II | Palomitas / Ya empezó la película. |
| 8.6 | Tortillas Emma | Tortillas de harina / Lo que sobró ya es burrito. |
| 10.7 | Coca-Cola | Coca-Cola / Fría, como debe ser. |
| 12.9 | Canasta | ¿Cuál te falta? / Aquí está. |

## Decisiones

- Los productos son las fotos de la tienda ya recortadas para el carrusel. La carne, el burrito, los granos, las palomitas y el hielo son modelos 3D de ambientación, no productos fotografiados.
- No lleva precios ni voz.
- La música es original, hecha por código: no usa grabaciones de nadie.
- El último tramo se queda quieto unos 3 segundos a propósito, para que se alcance a leer el teléfono y la dirección.
- Se dirigió con la skill `cinetic-studio` de este repositorio.

## Cómo rehacerlo

En `fuente/`: `piezas3d.py` (modelos 3D; necesita `requirements-3d.txt`), `reata.py` (imagen), `sonido.py` (audio) y `armar.sh` (junta todo). Variables que pide:

- `PROD`: recortes que deja `carrusel-despensa/fuente/productos.py`
- `P3D`: carpeta con lo que genera `piezas3d.py` (palomita, grano, carne y rollo)
- `HIELO`: los cubos `cubos_*.png` que genera `kit-carnita-asada/fuente/escenas.py`
- `MINIAM`: carpeta de la skill disenador-miniam
- `TRAMOS` (opcional): guarda los tramos para no rehacer todo; el video completo tarda unos 6 minutos en 4 núcleos

`python3 reata.py cuadros hoja.jpg 2 6 11 30` saca cuadros sueltos en segundos. Los tiempos van en compases: 1 beat = 0.533 s.
