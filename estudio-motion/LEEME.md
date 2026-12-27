# Estudio de motion

Títulos con rebote, gráficos en movimiento y fondos animados para montar en CapCut. Todo corre en el navegador, sin instalar nada y sin subir tus archivos a ningún lado.

## Usarlo

Abre `index.html` en Chrome, Edge o Safari. Elige plantilla, cambia textos y colores, y toca **Exportar MP4**.

- **Encima de otro video:** en Fondo elige *Sin fondo (croma)*. En CapCut: Superposición, agrega el clip y aplica Croma sobre el color liso.
- **Fondos:** cierran en bucle exacto. Duplica el clip para alargarlo.
- **PNG:** guarda el cuadro que se ve. En modo croma sale transparente de verdad.
- **Acento:** pon *asteriscos* alrededor de una palabra para pintarla.

## Pedirle clips a Claude Code

`render.mjs` hace muchos clips de una vez a partir de una lista:

```
node render.mjs clips.json              # MP4 en listos/
node render.mjs clips.json --alfa       # además MOV ProRes 4444 transparente para los clips en croma
```

Cada clip lleva `tpl` y lo que quieras cambiar:

```json
{ "nombre": "promo-martes", "tpl": "rebote", "paleta": "mercado", "fondo": "croma", "dur": 4,
  "p": { "texto": "Martes de\n*frutas*" } }
```

- `tpl`: `palabras`, `rebote`, `letras`, `serie`, `pastilla`, `rotulo`, `ruleta`, `celular`, `pantallas`, `pago`, `chat`, `comenta`, `confeti`, `fondo-luz`, `fondo-mezcla`, `fondo-ondas`, `fondo-rayos`, `fondo-puntos`, `fondo-formas`, `fondo-codigo`
- `fondo`: `croma`, `liso`, `luz`, `mezcla`, `ondas`, `rayos`, `puntos`, `formas`, `codigo`
- `formato`: `vertical`, `post`, `cuadrado`, `horizontal`. `fps`: 30 o 60. `paleta`: `naranja`, `noche`, `fiesta`, `mercado`, `cielo`, `uva`, o `pal` con tus colores.
- `imagenes`: `{ "img": "captura.png" }` en `celular`, `pc` y `cel` en `pantallas`, `logo` en `rotulo` y `comenta`.
- `p`: los campos de cada plantilla están en `js/titulos.js` y `js/graficos.js`, en `campos`.

## Agregar una plantilla

Agrega una entrada en `js/titulos.js` o `js/graficos.js` con `n`, `dur`, `pose`, `fondo`, `campos` y `pinta(e, c, p, t, T)`. Todo se calcula a partir de `t` en segundos, así la vista previa y el archivo salen iguales.

## Créditos

Letras: Inter, Anton, Fredoka, Space Grotesk, Instrument Serif y JetBrains Mono (licencia SIL OFL 1.1). Empaquetado MP4: mp4-muxer (MIT, ver `js/mp4-muxer.LICENSE.txt`).
