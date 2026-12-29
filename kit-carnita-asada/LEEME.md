# Kit Carnita Asada / Domingo de Botana

Video vertical de 22.8 s (1080x1920, 30 fps) hecho con las fotos del estante de Minisúper AM.

- `Kit_Carnita_Asada_MinisuperAM.mp4`: el video con voz.
- `plan.json`: las frases de la voz y el segundo donde entra cada una (formato de la skill Locutora).
- `descripcion.txt`: texto para publicar.
- `hoja_de_cuadros.jpg`: 72 cuadros con su segundo.
- `voz/`: la toma original de ElevenLabs y la misma con 0.2 s de silencio al inicio, que es la que se usa.
- `fuente/`: el código.

## Volver a armarlo

1. `recortar.py FOTOS SALIDA MODELOS`: saca las máscaras de los productos (las usadas están en `mascaras/`).
2. `escenas.py g1|s2|par|cubos CARPETA/<escena>`: asador, troca, parrilla y hielos en 3D (Blender como módulo de Python).
3. `montaje.py tramo salida.mp4 0 684`: la imagen. Pide las variables `FOTOS`, `REC`, `R3D` y `MINIAM`.
4. `sonido_kit.py fondo.wav`: música y efectos.
5. `locutora.py poner plan.json --voz voz/marisol_con_colchon.mp3 --salida final.mp4 sin_voz.mp4`.

La primera frase de `plan.json` va en 0.0 a propósito: `locutora.py` adelanta toda la voz lo que valga el primer `en`.
