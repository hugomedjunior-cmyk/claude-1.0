# Guion: toma satélite

**Idea.** Alguien busca camioneta. La vista baja desde la avenida, cae en el lote y va enseñando lo que hay, como un mapa que se acerca.
**Formato.** Vertical 1080 × 1920, 30 cuadros por segundo, 22 segundos.

| Segundos | Escena | Imagen real | Voz | Texto en pantalla |
|---|---|---|---|---|
| 0 – 5 | Búsqueda | Dron sobre la avenida; acelera, da vuelta y baja | ¿Andas buscando camioneta? | Buscador "camioneta en Chihuahua" / ¿ANDAS BUSCANDO CAMIONETA? |
| 5 – 9.5 | Llegada | La fila completa del lote vista desde arriba | Aquí está. Avenida Progreso Nacional, dos mil ciento uno. | AQUÍ ESTÁ. / AV. PROGRESO NACIONAL 2101 |
| 9.5 – 11.5 | Pickups | Mapa con tres pickups señaladas y foto de cerca | Pickups. | PICKUPS + modelos |
| 11.5 – 13.5 | Vans | Mapa con tres vans y foto de cerca | Vans de carga. | VANS DE CARGA + modelos |
| 13.5 – 15.5 | Caja seca | Mapa con dos camiones y foto de cerca | Camiones de caja seca. | CAMIONES DE CAJA SECA + modelos |
| 15.5 – 18 | Invitación | Recorrido por la fila, un marcador por unidad | Pásale a ver los modelos disponibles. | PÁSALE A VER LOS MODELOS DISPONIBLES |
| 18 – 22 | Firma | Escudo sobre el lote desenfocado | RP Autos y Camiones. Mándanos WhatsApp. | Dirección y 614-483-7217 |

## Decisiones

- **La toma es del dron, no de un satélite.** Es un solo vuelo real, acelerado. No se usó Google Earth ni imagen generada.
- **Los marcadores solo van en unidades con banderita de venta** en el lote.
- **Los modelos van escritos, no hablados.** Así la lista se cambia sin volver a grabar la voz.
- **Falta la lista de modelos.** Se llena en `modelos.json` con lo que diga el documento MARKETPLACE; mientras esté vacía, el anuncio dice solo la categoría.
