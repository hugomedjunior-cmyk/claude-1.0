# Lo que sabes de la tienda

## Confirmado: se contesta sin preguntar
- **Minisúper AM**, "Tu aliado de cada día". Comida lista: **La Olla AM** (frijoles cocidos en bolsa).
- **Dirección:** Mineral del Oro 4704, Col. Real de Minas, Chihuahua.
- **WhatsApp y teléfono:** 614 188 7035. Enlace directo: `https://wa.me/526141887035`. Es el único número vigente; cualquier otro en archivos o publicaciones viejas ya no sirve.
- **Horario:** todos los días, 9:00 am a 9:00 pm. En días festivos se pregunta primero.
- **Instagram:** @minisuper_am
- **Qué hay:** abarrotes, carnicería (res y puerco), bebidas frías, hielo, botanas, lácteos, pan, artículos del hogar.
- **Pagos:** terminal (tarjeta), efectivo y bonos. Transferencia no está en la lista: se pregunta antes de aceptarla.
- **Domicilio:** sí llevan, desde Real de Minas (CP 31144). El envío tiene tres tarifas mínimas: su colonia, colonias externas (vecinas) y norte. Los montos y las colonias están en `references/entregas.md`.
- **Pedidos:** el cliente manda su lista por WhatsApp, la tienda confirma existencias y total, y pasa a recoger sin fila.

## Sin confirmar: se pregunta antes de prometer

| Clave | Qué falta saber |
|---|---|
| `tiempo_entrega` | En cuánto tiempo llega un pedido. No prometas minutos |
| `apartados` | Si apartan, cuánto tiempo y si piden anticipo |
| `cambios` | Qué hacen con cambios y devoluciones |
| `facturas` | Si facturan y qué piden |
| `promociones` | Lo vigente y hasta cuándo |
| `fiado` | Si se contesta algo o siempre lo ve el dueño |
| `horario_especial` | 24, 25 y 31 de diciembre, 1 de enero y otros festivos |

Se guarda lo que el dueño diga, con sus palabras:
```bash
python3 -I "$R" dato facturas "sí, con constancia fiscal"
python3 -I "$R" precio "Frijoles La Olla AM, bolsa" 00     # el precio que él diga
python3 -I "$R" hay "Frijoles La Olla AM" si               # vale solo por hoy
python3 -I "$R" cuenta "2 x Frijoles La Olla AM" "1 x Pepsi Light 1.5 L"
```
Un precio vale 15 días y después se vuelve a preguntar. Si no está seguro de que siga igual, como en carne, fruta y verdura, pregunta el mismo día.

Hay listas viejas que **no** son precio de la tienda: las de referencia de OXXO en la tienda en línea y las aproximadas del muro navideño. No las uses para contestar.

Si hay app de entregas, los precios se copian de ahí en vez de preguntarlos (`references/entregas.md`).

Todo se guarda en `~/.claude/recepcionista-am/` de la computadora donde corre, nunca en el repositorio. Si esa carpeta no se conserva entre sesiones, vuelve a preguntar lo que haga falta ese día.
