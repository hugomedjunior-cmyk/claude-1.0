// Contenido de la carpeta de producción. La página (index.html) solo lo acomoda.

const COLS = ['Escena', 'Duración', 'Objetivo psicológico', 'Descripción visual', 'Acción del personaje', 'Diálogo o voz en off', 'Texto en pantalla', 'Movimiento de cámara', 'Efectos de sonido', 'Música', 'Transición', 'Prompt cinematográfico'];

const ESCENAS = [
 { t: '1. El gancho', d: '0:00.0 a 0:03.0 (3 s)',
   psi: 'Curiosidad y alerta. Dos cosas iguales y una amenaza sin explicar. Pregunta abierta: ¿cuál de los dos?',
   vis: 'Mostrador de madera gastada. Dos fajos idénticos con liga, vistos de canto, uno en luz ámbar y otro en luz roja. Al fondo, la tienda desenfocada.',
   acc: 'Las manos de Don Chuy sueltan los dos fajos al mismo tiempo. El de la derecha tiembla y le empieza a salir un ticket por debajo.',
   dia: 'Don Chuy (off): «Los dos son diez mil. Uno te va a salir carísimo.»',
   txt: '$10,000 = $10,000',
   cam: 'Macro a ras del mostrador. Empuje rápido de 40 cm que frena en seco entre los dos fajos.',
   sfx: 'Doble golpe seco de los fajos en el primer cuadro. Campanita de la puerta. Impresora de tickets que arranca.',
   mus: 'Nada, solo el cuarto. Entra un contrabajo en la última palabra.',
   tra: 'Corte directo sobre el golpe de la caja registradora.',
   pro: 'Macro a ras de mostrador de madera, dos fajos de papel con liga vistos de canto caen al mismo tiempo, luz ámbar a la izquierda y roja a la derecha, del fajo derecho empieza a salir un ticket en blanco, empuje rápido de cámara, 35 mm, sin texto.' },
 { t: '2. El dinero', d: '0:03.0 a 0:10.2 (7.2 s)',
   psi: 'Identificación. Todos sabemos lo que cuesta juntar $10,000. Pregunta abierta: ¿qué haría yo?',
   vis: 'Abarrotes al amanecer, cortina metálica a medio subir. Letrero «Hoy no se fía, mañana sí» junto a la caja.',
   acc: 'Don Chuy cuenta con el pulgar mojado, empareja el fajo a golpecitos y lo deja sobre su cuaderno. Levanta la vista hacia ti.',
   dia: 'Don Chuy (a cámara): «Diez mil pesos. Aquí eso es mucha madrugada y mucho refresco vendido. ¿Tú qué harías con ellos?»',
   txt: '¿Qué harías con $10,000?',
   cam: 'Paneo del pulgar a los ojos y acercamiento lento hasta plano medio corto. La cámara queda a la altura de un cliente.',
   sfx: 'Billetes pasando, monedas en la charola, cajón de la registradora, refri zumbando.',
   mus: 'Contrabajo y güiro a 100 BPM, muy abajo. Guitarra en la pregunta.',
   tra: 'La campanita suena. Don Chuy voltea a la puerta y su mirada lleva el corte.',
   pro: 'Tendero mexicano de 62 años con mandil de mezclilla cuenta un fajo en su mostrador al amanecer, empareja el papel, levanta la vista y le habla a cámara con calidez, acercamiento lento de detalle a plano medio, luz de ventana contrastada, 50 mm.' },
 { t: '3. Dos decisiones', d: '0:10.2 a 0:21.0 (10.8 s)',
   psi: 'Contraste. La misma cara elimina las excusas: lo único distinto es la decisión. Pregunta abierta: ¿se va a notar?',
   vis: 'La pantalla se parte por el marco de la puerta. Izquierda, Toño en ámbar. Derecha, Beto en rojo. Mismo encuadre, mismos gestos.',
   acc: 'Los dos entran con el mismo paso. Toño guarda su fajo en un sobre y lo cierra. Beto pasa su tarjeta y abraza una pantalla nueva en su caja.',
   dia: 'Don Chuy (off): «Estos dos son cuates. Misma cara, mismos diez mil.» Toño: «Yo los dejo trabajando.» Beto: «Yo estreno pantalla. Luego la pago.» Don Chuy (off): «Toño invirtió. Beto firmó… y no abonó ni un peso.»',
   txt: 'Toño invierte | Beto debe',
   cam: 'Dos travelling laterales en espejo, a la misma velocidad. Terminan simétricos.',
   sfx: 'Pasos sincronizados. A la izquierda, sobre que se cierra. A la derecha, bip de terminal y cinta de empaque.',
   mus: 'La guitarra se va al canal izquierdo. A la derecha entra un pulso grave.',
   tra: 'Toño y Beto salen de cuadro hacia lados opuestos y dejan ver la campanita.',
   pro: 'Dos tomas en espejo con el mismo actor de 34 años. Toma ámbar: camisa mostaza, guarda papel en un sobre con calma. Toma roja: camisa roja, pasa una tarjeta sin marca y abraza una caja grande, eufórico. Travelling lateral idéntico, sujeto centrado para recortar a media pantalla.' },
 { t: '4. El tiempo', d: '0:21.0 a 0:34.8 (13.8 s)',
   psi: 'Anticipación. Primero casi empatan, luego se rompe la proporción. Pregunta abierta: si así va en cinco, ¿cómo acaba?',
   vis: '3 s de campanita y calendario. Después entra MG-1: la pila de monedas y el ticket crecen a la misma escala, año por año.',
   acc: 'La mano de Don Chuy arranca una hoja del calendario. Con cada campanazo, los cuates cruzan la puerta un año más grandes.',
   dia: 'Don Chuy (off): «En mi tienda, cada campanazo es un año. Uno: Toño, once mil; Beto, dieciséis mil. Cinco: Toño, dieciséis mil. Beto… más de ciento quince mil.»',
   txt: 'Solo las cifras de MG-1 y el aviso «Ejemplo hipotético».',
   cam: 'Contrapicado a la campanita. En MG-1 la cámara no se mueve: lo que se sale de cuadro es la deuda.',
   sfx: 'Campanazo por año (24.0 + 1.2, 4.8, 5.4, 6.0 y 6.6 s). Moneda a la izquierda, impresora a la derecha.',
   mus: 'La impresora se vuelve percusión. El contrabajo sube medio tono en el año 5.',
   tra: 'El ticket topa con el borde superior y el golpe corta a un copo de escarcha.',
   pro: 'Contrapicado a una campanita de bronce sobre la puerta de una tienda, una mano arranca hojas de un calendario de pared en blanco, la luz pasa de verano a invierno en un solo plano, siluetas entran a contraluz, 35 mm.' },
 { t: '5. El efecto bola de nieve', d: '0:34.8 a 0:45.0 (10.2 s)',
   psi: 'Recompensa intelectual: «¡ah, por eso!». Pregunta abierta: ¿y dónde para?',
   vis: 'Una bolita de escarcha cae del congelador de paletas y rueda por el pasillo. Del lado ámbar se le pegan monedas; del rojo, recibos. La roja ya no cabe entre los anaqueles.',
   acc: 'Don Chuy la ve pasar desde el mostrador. Quita su café justo a tiempo.',
   dia: 'Don Chuy (off): «¿Qué pasó? Que el interés se pega al saldo… y al mes siguiente te cobran interés sobre el interés. A Toño la bola le junta monedas. A Beto, recibos.»',
   txt: 'Interés sobre interés',
   cam: 'Travelling a ras de piso, delante de la bola, retrocediendo cada vez más rápido.',
   sfx: 'Escarcha que cruje, rodar que se hace grave, frascos que vibran, papel que se arruga.',
   mus: 'Acelera por capas, sin cambiar los 100 BPM: güiro al doble y tambor grave.',
   tra: 'La bola roja tapa el lente. Negro de 2 cuadros.',
   pro: 'Una bolita de escarcha cae de un congelador de paletas y rueda por el pasillo de una tienda mexicana, crece pegándosele tickets de papel en blanco hasta rozar los dos anaqueles, cámara a ras de piso retrocediendo, frascos vibrando, realismo comercial.' },
 { t: '6. El resultado', d: '0:45.0 a 0:59.4 (14.4 s)',
   psi: 'Sorpresa. Se enseña primero el resultado bueno y se retiene el malo tres segundos. Pregunta abierta: ¿y esto cómo se evita?',
   vis: 'MG-2 completo (11.4 s): la cámara sube por el ticket de Beto, llega a la punta y se aleja hasta que caben los dos. Cierra con 3 s de los cuates.',
   acc: 'Toño acomoda sus monedas con calma. Beto, con el ticket enredado al cuello, busca el final del papel.',
   dia: 'Don Chuy (off): «Décimo año. Toño juntó casi veintiséis mil. ¿Y Beto?» Silencio de 3 s. «Debe… un millón trescientos cuarenta y un mil.»',
   txt: '$25,937 | $1,341,072. Diferencia: $1.3 millones',
   cam: 'Subida vertical: cada año recorre 63 % más que el anterior. Freno en seco en 51.6 s y alejamiento en 53.4 s.',
   sfx: 'Impresora que acelera, tono que sube, 70 ms de silencio y golpe grave en 51.6 s.',
   mus: 'Se corta en «¿Y Beto?». No regresa hasta la escena 7.',
   tra: 'Beto jala el ticket y el papel barre el cuadro hacia el mostrador.',
   pro: 'Plano medio simétrico, el mismo actor dos veces detrás de un mostrador: a la izquierda tranquilo junto a una pila corta de monedas, a la derecha envuelto en metros de ticket en blanco buscando la punta, humor seco, luz ámbar y roja.' },
 { t: '7. La enseñanza', d: '0:59.4 a 1:12.0 (12.6 s)',
   psi: 'Alivio y confianza. Quita la culpa y deja una regla. Pregunta abierta: ¿de qué lado estoy yo?',
   vis: 'Cierre del día. Don Chuy recarga los codos en el mostrador, luz de un solo foco. Atrás, Beto enrolla su ticket y Toño le ayuda.',
   acc: 'Habla como con un cliente de años. En «chambea pa’ ti» empuja una moneda hacia la cámara. En «pa’ cobrarte» la jala de regreso.',
   dia: 'Don Chuy (a cámara): «La tarjeta no es mala, ¿eh? Y un diez por ciento nadie te lo garantiza. Pero el tiempo chambea diario, igual que yo. Si inviertes, chambea pa’ ti. Si debes… chambea pa’ cobrarte.»',
   txt: 'Si inviertes: pa’ ti. Si debes: pa’ cobrarte.',
   cam: 'Plano medio fijo. A la mitad, corte a primer plano con acercamiento casi imperceptible.',
   sfx: 'Refri, un grillo, la moneda que raspa la madera de ida y de vuelta.',
   mus: 'Vuelve la guitarra sola, tibia, sin percusión.',
   tra: 'La moneda llega a su mano y se apaga el foco.',
   pro: 'Tendero de 62 años recargado en su mostrador de noche, un solo foco cálido, habla a cámara como con un amigo, empuja una moneda hacia el lente y luego la jala de regreso, plano medio y después primer plano, 85 mm, fondo con dos hombres enrollando papel.' },
 { t: '8. El cierre', d: '1:12.0 a 1:18.0 (6 s)',
   psi: 'Conversación. La última pregunta es personal y se contesta mandando el video a alguien.',
   vis: 'Don Chuy baja la cortina metálica. Por la rendija se ven los dos fajos en el mostrador, igual que en el primer cuadro.',
   acc: 'Antes de bajarla del todo, se agacha y te mira por la rendija. La campanita suena sola.',
   dia: 'Don Chuy: «El tiempo no cierra ni en domingo. Tú dime: ¿pa’ quién está trabajando el tuyo?»',
   txt: '¿Pa’ quién trabaja tu tiempo? / Mándaselo al cuate del «luego la pago».',
   cam: 'Retroceso lento desde la calle. En el último segundo, corte al macro de los fajos.',
   sfx: 'Cortina metálica, golpe del candado, campanita.',
   mus: 'Un acorde final de guitarra que se corta con la campanita.',
   tra: 'El último cuadro es igual al primero: el reel se repite sin costura.',
   pro: 'Exterior de abarrotes al anochecer, el tendero baja la cortina metálica, se agacha y mira a cámara por la rendija iluminada, retroceso lento desde la banqueta mojada, letrero sin texto legible, luz cálida adentro y azul afuera.' }
];

const HOOKS = [
 { k: 'Provocador', f: '«Con diez mil pesos se llega a un millón… debiéndolos.»', v: 'Fajo que cae en el mostrador. En la palabra «debiéndolos», del fajo sale disparado un ticket.', x: '$10,000 → $1,000,000 … de deuda', w: 'Promete riqueza y voltea la promesa. Es el más fuerte, pero adelanta el final: úsalo solo si el anuncio dura menos de 30 s.' },
 { k: 'Psicológico', f: '«Tú ya estás de un lado de este mostrador. ¿Sabes de cuál?»', v: 'La cámara cruza el mostrador; la luz pasa de ámbar a roja en un solo movimiento.', x: '¿De qué lado estás?', w: 'Mete al espectador en la historia antes de hablar de dinero. Bueno para quien ya te sigue.' },
 { k: 'Financiero', f: '«Cincuenta por ciento anual no es cincuenta. Es sesenta y tres.»', v: 'Un «50 %» escrito con gis. Una mano borra y corrige: «63.21 %».', x: '50 % ≠ 50 %', w: 'Dato que contradice lo que crees saber. Es exacto con capitalización mensual. Bueno para Facebook.' },
 { k: 'Visual', f: 'Sin voz. Solo la campanita y la impresora.', v: 'Un ticket sale de la caja, cruza el mostrador, cae al piso, da la vuelta al pasillo y no termina. Don Chuy lo ve pasar.', x: '¿Dónde termina?', w: 'Funciona sin sonido y en cualquier idioma. Bueno para TikTok.' },
 { k: 'Miedo a equivocarse', f: '«El error no fue sacar la tarjeta. Fue decir “luego la pago”.»', v: 'Beto se congela a media sonrisa, con la caja de la pantalla en brazos. El fondo se apaga.', x: '«Luego la pago»', w: 'Toca una frase que todos hemos dicho y se conecta con el llamado final. Es la prueba A/B que yo haría primero.' }
];

// q: quién habla ('' = acotación)
const GUION = [
 ['1. Mostrador. Madrugada', [['', 'Negro. Dos golpes secos a la vez. Dos fajos con liga sobre madera vieja. Iguales. La campanita de la puerta suena sola.'], ['Don Chuy (off)', 'Los dos son diez mil. Uno te va a salir carísimo.'], ['', 'Por debajo del fajo derecho asoma la lengua de un ticket. Trrrt.']]],
 ['2. Abarrotes. Amanece', [['', 'La cortina va a la mitad. Don Chuy, 62 años, mandil de mezclilla, lentes colgados, cuenta con el pulgar mojado. Junto a la caja, un letrero descolorido: «Hoy no se fía, mañana sí».'], ['Don Chuy', 'Diez mil pesos. (Los empareja a golpecitos.) Aquí eso es mucha madrugada… y mucho refresco vendido.'], ['', 'Los deja sobre el cuaderno. Te mira como a un cliente que no se decide.'], ['Don Chuy', '¿Tú qué harías con ellos?']]],
 ['3. La puerta. Pantalla partida', [['', 'Campanita. Entran dos hombres con el mismo paso y la misma cara. El marco de la puerta parte la pantalla: izquierda ámbar, derecha roja.'], ['Don Chuy (off)', 'Estos dos son cuates. Misma cara, mismos diez mil.'], ['Toño', '(cierra un sobre) Yo los dejo trabajando.'], ['Beto', '(abraza una caja más grande que él) Yo estreno pantalla. Luego la pago.'], ['Don Chuy (off)', 'Toño invirtió. Beto firmó… y no abonó ni un peso.']]],
 ['4. El tiempo pasa', [['', 'La campanita, desde abajo. Una mano arranca una hoja del calendario. La luz de la calle cambia de verano a invierno.'], ['Don Chuy (off)', 'En mi tienda, cada campanazo es un año.'], ['', 'Entra MG-1. Campanazo.'], ['Don Chuy (off)', 'Uno. Toño, once mil. Beto, dieciséis mil.'], ['', 'Cuatro campanazos al ritmo de la música. El ticket de Beto topa con el techo de la pantalla.'], ['Don Chuy (off)', 'Cinco. Toño, dieciséis mil. Beto… más de ciento quince mil.']]],
 ['5. El pasillo. La bola', [['', 'Un pedacito de escarcha cae del congelador de paletas. Rueda.'], ['Don Chuy (off)', '¿Qué pasó? Que el interés se pega al saldo… y al mes siguiente te cobran interés sobre el interés.'], ['', 'La bola se parte en dos caminos. A una se le pegan monedas y avanza tranquila. A la otra, recibos, y ya raspa los anaqueles. Don Chuy quita su café del paso.'], ['Don Chuy (off)', 'A Toño la bola le junta monedas. A Beto, recibos.'], ['', 'La bola roja se traga la cámara.']]],
 ['6. Diez años', [['', 'Entra MG-2. Cinco campanazos.'], ['Don Chuy (off)', 'Décimo año. Toño juntó casi veintiséis mil. (Pausa.) ¿Y Beto?'], ['', 'La música se corta. La cámara sube por el ticket: año seis, siete, ocho. No acaba. Nueve. Golpe. La punta.'], ['Don Chuy (off)', 'Debe… un millón trescientos cuarenta y un mil.'], ['', 'La cámara se aleja. La torre cabe completa. Las monedas de Toño, al lado, son una rayita. Corte: Toño acomoda su pila. Beto, envuelto en papel, le busca la punta.']]],
 ['7. Noche. Un solo foco', [['', 'Don Chuy recarga los codos. Atrás, Toño le ayuda a Beto a enrollar el ticket.'], ['Don Chuy', 'La tarjeta no es mala, ¿eh? Y un diez por ciento nadie te lo garantiza.'], ['', 'Pone una moneda en la madera.'], ['Don Chuy', 'Pero el tiempo chambea diario, igual que yo. Si inviertes… (te acerca la moneda) chambea pa’ ti. Si debes… (la jala de regreso) chambea pa’ cobrarte.']]],
 ['8. La cortina', [['', 'Desde la banqueta. La cortina baja. A una rendija del piso se detiene. Don Chuy se agacha y te encuentra.'], ['Don Chuy', 'El tiempo no cierra ni en domingo. Tú dime: ¿pa’ quién está trabajando el tuyo?'], ['', 'Baja la cortina. Campanita. Dos golpes secos a la vez: dos fajos sobre madera vieja. Iguales. El video vuelve a empezar.']]]
];

const NEG = {
 es: 'Vertical 9:16. Sin texto, sin números, sin subtítulos, sin logotipos ni marcas, sin billetes con diseño legible (solo fajos de papel vistos de canto), sin gráficas, sin manos deformes, sin caras duplicadas, sin estética corporativa, sin apariencia de caricatura.',
 en: 'Vertical 9:16. No text, no numbers, no subtitles, no logos or brands, no legible banknote designs (only paper bundles seen edge-on), no charts, no deformed hands, no duplicated faces, no corporate look, no cartoon look.'
};

const PROMPTS = [
 { g: 'Primero: imágenes de referencia', t: 'Referencia 1. Don Chuy', d: 'Imagen',
   es: 'Retrato cinematográfico de un tendero mexicano de 62 años, piel morena curtida, bigote canoso, cejas gruesas, mirada cálida y pícara, lentes de lectura colgados de un cordón, camisa a cuadros azul deslavada y mandil de mezclilla gastado. Está detrás de un mostrador de madera en una tienda de abarrotes de barrio. Luz lateral de ventana al amanecer, sombras marcadas, fondo desenfocado con frascos y latas sin marca. Fotografía publicitaria realista, 85 mm, f/2, textura de piel natural.',
   en: 'Cinematic portrait of a 62-year-old Mexican shopkeeper, weathered brown skin, graying mustache, thick eyebrows, warm mischievous eyes, reading glasses hanging from a cord, faded blue plaid shirt and worn denim apron. He stands behind a wooden counter in a neighborhood grocery store. Side window light at dawn, strong shadows, blurred background with unbranded jars and cans. Realistic advertising photography, 85mm, f/2, natural skin texture.' },
 { t: 'Referencia 2. Los cuates (Toño y Beto)', d: 'Imagen',
   es: 'El mismo hombre mexicano de 34 años en dos versiones, lado a lado, idéntica cara, complexión y corte de pelo. Izquierda, Toño: camisa color mostaza, postura tranquila, media sonrisa, luz ámbar cálida. Derecha, Beto: camisa roja, postura inquieta, sonrisa enorme, luz roja intensa. Mismo encuadre de cintura hacia arriba, mismo fondo de tienda de abarrotes. Realismo comercial, 50 mm, contraste alto.',
   en: 'The same 34-year-old Mexican man in two versions, side by side, identical face, build and haircut. Left, Toño: mustard shirt, calm posture, half smile, warm amber light. Right, Beto: red shirt, restless posture, huge grin, intense red light. Same waist-up framing, same grocery store background. Commercial realism, 50mm, high contrast.' },
 { t: 'Referencia 3. La tienda', d: 'Imagen',
   es: 'Interior de una tienda de abarrotes mexicana de barrio, pasillo angosto al centro, anaqueles de madera llenos de frascos, latas y costales sin marca, mostrador gastado con báscula y caja registradora vieja, congelador de paletas a la derecha, campanita de bronce sobre la puerta, calendario de pared en blanco, cortina metálica a medio subir. Amanecer, haz de luz con polvo en el aire. Encuadre vertical simétrico, 24 mm, realista.',
   en: 'Interior of a Mexican neighborhood grocery store, narrow central aisle, wooden shelves packed with unbranded jars, cans and sacks, worn counter with a scale and an old cash register, popsicle freezer on the right, bronze bell above the door, blank wall calendar, metal shutter half raised. Dawn, a shaft of light with floating dust. Symmetrical vertical framing, 24mm, realistic.' },
 { g: 'Después: un prompt por clip', t: 'Escena 1. Los dos fajos', d: '3 s',
   es: 'Macro a ras de un mostrador de madera gastada. Dos fajos idénticos de papel sujetos con liga, vistos de canto, caen al mismo tiempo y levantan polvo. La mitad izquierda está bañada en luz ámbar; la derecha, en luz roja. Del fajo derecho empieza a salir una tira de ticket en blanco que avanza hacia el lente. La cámara empuja 40 cm muy rápido y frena en seco entre los dos. Profundidad de campo mínima, 100 mm macro, contraste alto, realismo de comercial. Sonido: doble golpe seco, campanita, impresora de tickets.',
   en: 'Macro shot at the level of a worn wooden counter. Two identical paper bundles held by rubber bands, seen edge-on, drop at the same time and kick up dust. The left half is bathed in amber light, the right half in red light. A blank receipt strip starts feeding out from under the right bundle toward the lens. The camera pushes in 40 cm very fast and stops dead between them. Razor-thin depth of field, 100mm macro, high contrast, commercial realism. Sound: double dry thud, small bell, receipt printer.' },
 { t: 'Escena 2. Don Chuy cuenta', d: '7.2 s',
   es: 'Usa la referencia de Don Chuy. Empieza en detalle de su pulgar húmedo pasando el canto de un fajo de papel; la cámara sube despacio a sus ojos y termina en plano medio corto, a la altura de un cliente. Empareja el fajo a golpecitos en el mostrador, lo deja sobre un cuaderno, levanta la vista y le habla a cámara, tranquilo y con cariño. Amanecer, luz de ventana lateral, polvo en el aire. Dice en español mexicano: «Diez mil pesos. Aquí eso es mucha madrugada y mucho refresco vendido. ¿Tú qué harías con ellos?»',
   en: 'Use the Don Chuy reference. Start on a close detail of his damp thumb running along the edge of a paper bundle; the camera rises slowly to his eyes and ends in a medium close-up at customer height. He taps the bundle even on the counter, sets it on a notebook, looks up and speaks to camera, calm and affectionate. Dawn, side window light, dust in the air. He says in Mexican Spanish: “Diez mil pesos. Aquí eso es mucha madrugada y mucho refresco vendido. ¿Tú qué harías con ellos?”' },
 { t: 'Escena 3, lado izquierdo. Toño', d: '10.8 s o dos clips de 5.4 s',
   es: 'Usa la referencia de Toño. Entra por la puerta de la tienda con paso tranquilo, camisa mostaza, luz ámbar. Se detiene frente al mostrador, mete un fajo de papel en un sobre café, lo cierra con la palma y sonríe apenas. Travelling lateral de izquierda a derecha, velocidad constante. Sujeto siempre en el centro del cuadro, porque se recorta a media pantalla. 35 mm, realismo comercial. Dice en español mexicano: «Yo los dejo trabajando.»',
   en: 'Use the Toño reference. He walks into the store at a calm pace, mustard shirt, amber light. He stops at the counter, slides a paper bundle into a brown envelope, seals it with his palm and barely smiles. Lateral tracking shot from left to right, constant speed. Keep the subject in the center of frame because it will be cropped to half the screen. 35mm, commercial realism. He says in Mexican Spanish: “Yo los dejo trabajando.”' },
 { t: 'Escena 3, lado derecho. Beto', d: '10.8 s o dos clips de 5.4 s',
   es: 'Usa la referencia de Beto. Entra por la misma puerta con el mismo paso, camisa roja, luz roja. Se detiene frente al mostrador, pasa una tarjeta lisa sin marca por una terminal y abraza una caja de cartón enorme sin letras, feliz, casi sin poder verla por encima. Travelling lateral de derecha a izquierda, en espejo exacto de la toma de Toño. Sujeto siempre en el centro. 35 mm, realismo comercial. Dice en español mexicano: «Yo estreno pantalla. Luego la pago.»',
   en: 'Use the Beto reference. He walks through the same door at the same pace, red shirt, red light. He stops at the counter, taps a plain unbranded card on a terminal and hugs a huge blank cardboard box, thrilled, barely able to see over it. Lateral tracking shot from right to left, an exact mirror of Toño’s shot. Keep the subject centered. 35mm, commercial realism. He says in Mexican Spanish: “Yo estreno pantalla. Luego la pago.”' },
 { t: 'Escena 4. La campanita', d: '3 s (después entra MG-1)',
   es: 'Contrapicado a una campanita de bronce sobre la puerta de una tienda. La puerta la golpea y vibra. En primer plano, la mano de un hombre mayor arranca hojas de un calendario de pared en blanco. En un solo plano, la luz de la calle pasa de verano dorado a invierno azul y de regreso, mientras siluetas entran a contraluz. Cámara fija con ligera vibración en cada campanazo. 35 mm, paso del tiempo elegante, realista.',
   en: 'Low angle on a bronze bell above a shop door. The door strikes it and it vibrates. In the foreground, an older man’s hand tears sheets off a blank wall calendar. In a single shot, the street light shifts from golden summer to blue winter and back while silhouettes enter against the light. Locked camera with a slight shake on each ring. 35mm, elegant passage of time, realistic.' },
 { t: 'Escena 5, toma A. Nace la bola', d: '4.2 s',
   es: 'Detalle macro del borde de un congelador de paletas con escarcha gruesa. Un pedacito de hielo se desprende, cae al piso de mosaico y empieza a rodar. La cámara baja con él hasta quedar a ras de piso y retrocede delante de la bolita, que recoge escarcha y crece al tamaño de una naranja. Vapor frío, luz de neón del congelador mezclada con ámbar. 24 mm, realismo comercial. Sonido: crujido de hielo.',
   en: 'Macro detail of the edge of a popsicle freezer thick with frost. A small chunk of ice breaks off, drops onto the tiled floor and starts rolling. The camera drops with it to floor level and moves backward ahead of the ball, which picks up frost and grows to the size of an orange. Cold vapor, freezer neon mixed with amber light. 24mm, commercial realism. Sound: cracking ice.' },
 { t: 'Escena 5, toma B. La bola de recibos', d: '6 s',
   es: 'Cámara a ras de piso, retrocediendo cada vez más rápido por el pasillo de la tienda. Una bola de nieve sucia rueda hacia el lente y crece porque se le pegan tickets de papel en blanco; pasa del tamaño de un balón a rozar los dos anaqueles. Los frascos vibran, vuela papel, luz roja. Al fondo, Don Chuy quita su taza de café del mostrador justo antes del golpe. La bola tapa por completo el lente. 24 mm, energía de comercial, humor físico.',
   en: 'Floor-level camera moving backward faster and faster down the store aisle. A dirty snowball rolls toward the lens and grows as blank paper receipts stick to it, going from the size of a soccer ball to scraping both shelves. Jars rattle, paper flies, red light. In the background, Don Chuy lifts his coffee mug off the counter just before impact. The ball completely covers the lens. 24mm, commercial energy, physical humor.' },
 { t: 'Escena 6. Los cuates, diez años después', d: '3 s (antes va MG-2)',
   es: 'Usa la referencia de los cuates, ahora con 44 años y algunas canas. Plano medio simétrico detrás del mostrador. Izquierda, luz ámbar: Toño acomoda una pila corta de monedas sin emblemas, satisfecho y sereno. Derecha, luz roja: Beto, envuelto en metros de ticket en blanco, jala el papel buscando la punta y voltea a ver a Toño. Cámara fija. Humor seco, nada de burla. 35 mm, realismo comercial.',
   en: 'Use the twins reference, now 44 years old with some gray hair. Symmetrical medium shot behind the counter. Left, amber light: Toño straightens a short stack of blank coins, content and calm. Right, red light: Beto, wrapped in yards of blank receipt paper, pulls it looking for the end and glances at Toño. Locked camera. Dry humor, never mocking. 35mm, commercial realism.' },
 { t: 'Escena 7, toma A. Los codos en el mostrador', d: '5.4 s',
   es: 'Usa la referencia de Don Chuy. Noche, tienda cerrada, un solo foco cálido sobre el mostrador. Está recargado en los codos y le habla a cámara como a un amigo de años, sin prisa. Atrás, fuera de foco, dos hombres enrollan juntos una tira larga de papel. Plano medio fijo, 50 mm, sombras profundas, realista. Dice en español mexicano: «La tarjeta no es mala, ¿eh? Y un diez por ciento nadie te lo garantiza.»',
   en: 'Use the Don Chuy reference. Night, closed store, a single warm bulb over the counter. He leans on his elbows and talks to camera like an old friend, unhurried. Behind him, out of focus, two men roll up a long strip of paper together. Locked medium shot, 50mm, deep shadows, realistic. He says in Mexican Spanish: “La tarjeta no es mala, ¿eh? Y un diez por ciento nadie te lo garantiza.”' },
 { t: 'Escena 7, toma B. La moneda', d: '7.2 s',
   es: 'Usa la referencia de Don Chuy. Primer plano, misma luz de un solo foco. Pone una moneda sin emblema en la madera, la empuja con un dedo hacia el lente hasta que casi lo toca, hace una pausa y la jala de regreso hacia él. Acercamiento casi imperceptible. 85 mm, f/2, mirada directa y amable. Dice en español mexicano: «Pero el tiempo chambea diario, igual que yo. Si inviertes, chambea pa’ ti. Si debes… chambea pa’ cobrarte.»',
   en: 'Use the Don Chuy reference. Close-up, same single-bulb light. He places a blank coin on the wood, pushes it with one finger toward the lens until it almost touches, pauses, then pulls it back toward himself. Barely perceptible push-in. 85mm, f/2, direct and kind gaze. He says in Mexican Spanish: “Pero el tiempo chambea diario, igual que yo. Si inviertes, chambea pa’ ti. Si debes… chambea pa’ cobrarte.”' },
 { t: 'Escena 8. La cortina', d: '6 s',
   es: 'Usa la referencia de Don Chuy. Exterior, anochecer, banqueta mojada que refleja la luz cálida de la tienda. Baja la cortina metálica, la detiene a medio metro del piso, se agacha y mira a cámara por la rendija iluminada. Habla, sonríe de lado y la baja completa. Retroceso lento desde la calle. Azul afuera, ámbar adentro. 35 mm, realista. Dice en español mexicano: «El tiempo no cierra ni en domingo. Tú dime: ¿pa’ quién está trabajando el tuyo?»',
   en: 'Use the Don Chuy reference. Exterior, dusk, wet sidewalk reflecting the warm light of the store. He lowers the metal shutter, stops it half a meter from the ground, crouches and looks at camera through the glowing gap. He speaks, gives a sideways smile and closes it all the way. Slow pull-back from the street. Blue outside, amber inside. 35mm, realistic. He says in Mexican Spanish: “El tiempo no cierra ni en domingo. Tú dime: ¿pa’ quién está trabajando el tuyo?”' }
];

const CORTES = [
 ['0:00.0', '0', 'Clip 1', 'Doble golpe en el cuadro 0. Voz desde 0.2 s.'],
 ['0:03.0', '90', 'Clip 2', 'Caja registradora. Texto en 7.8 s, con la pregunta.'],
 ['0:10.2', '306', 'Clips 3 izquierda y 3 derecha', 'Pantalla partida: cada clip al 100 %, recortado a 540 px y movido 270 px.'],
 ['0:21.0', '630', 'Clip 4', 'Primer campanazo.'],
 ['0:24.0', '720', 'MG-1', 'Campanazos en 25.2, 28.8, 29.4, 30.0 y 30.6 s. Voz «Uno» en 25.4 y «Cinco» en 31.0 s.'],
 ['0:34.8', '1044', 'Clip 5A', 'Corta con el crujido del hielo.'],
 ['0:39.0', '1170', 'Clip 5B', 'Los últimos 2 cuadros, en negro.'],
 ['0:45.0', '1350', 'MG-2', 'Voz «¿Y Beto?» en 48.0 s. Música fuera en 48.6 s. Golpe en 51.6 s. Voz «Debe…» en 51.9 s.'],
 ['0:56.4', '1692', 'Clip 6', 'Sin voz. Deja respirar el chiste.'],
 ['0:59.4', '1782', 'Clip 7A', 'Regresa la guitarra.'],
 ['1:04.8', '1944', 'Clip 7B', 'Texto en dos partes, cada una con su frase.'],
 ['1:12.0', '2160', 'Clip 8', 'Llamado a compartir en 1:15.6.'],
 ['1:18.0', '2340', 'Fin', 'Empalma con el cuadro 0.']
];

const CIERRES = [
 { t: 'El letrero', q: '«Este letrero lleva veinte años ahí. Y mañana nunca llega. Los intereses… esos sí llegan.»', a: 'Don Chuy apaga la luz. Un último foco queda sobre «Hoy no se fía, mañana sí». Él lo endereza y sale.', w: 'Emoción: risa y luego golpe. Es el más mexicano y el más fácil de citar. El letrero ya aparece en la escena 2, así que solo cambia un clip.' },
 { t: 'La mano en el hombro', q: '«Nadie se endeuda por tonto. Uno se endeuda calladito. Por eso, platícalo.»', a: 'Beto pone su estado de cuenta en el mostrador. Toño jala un banco y se sienta a su lado. Don Chuy les acerca una pluma y dos cafés.', w: 'Emoción: alivio. Quita la vergüenza y da motivo para mandarlo a alguien cercano. El mejor para Facebook y WhatsApp.' },
 { t: 'El frasco de la nieta', q: '«Yo nomás puse la primera moneda. Lo demás lo puso el tiempo.»', a: 'Una niña de 8 años echa una moneda en un frasco. Campanazo. La misma mano, ahora de 18 años, toma el frasco lleno. Don Chuy, más canoso, sonríe.', w: 'Emoción: ternura y legado. Cierra del lado de la inversión. El mejor para el Día del Niño o fin de año.' }
];

const COPYS = [
 { r: 'Facebook', c: `Toño y Beto son cuates. Misma cara, mismos $10,000.

Uno los invirtió. El otro los debió en la tarjeta y dijo: «luego la pago».

Diez años después, Toño tiene $25,937. Beto debe $1,341,072.

No fue suerte ni fue flojera. Fue el tiempo, trabajando para uno y cobrándole al otro.

Si traes un saldo en la tarjeta, busca en tu estado de cuenta la línea «Pago para no generar intereses». Ese es el número que importa.

¿A quién le hubiera servido ver esto hace diez años? Mándaselo hoy.

Ejemplo hipotético con fines educativos. Inversión: 10 % anual, reinvertida, no garantizada. Deuda: 50 % nominal anual con capitalización mensual (63.21 % efectiva), sin pagos ni cargos. Una deuda real cambia según pagos, comisiones, fechas de corte, tasas y contrato.` },
 { r: 'Instagram', c: `Misma cara. Mismos $10,000. Diez años.

Toño: $25,937 a favor.
Beto: $1,341,072 en contra.

El tiempo no cierra ni en domingo. ¿Pa’ quién está trabajando el tuyo?

Guárdalo para cuando digas «luego la pago» y mándaselo a ese cuate que ya lo dijo.

Ejemplo hipotético: inversión al 10 % anual reinvertida, no garantizada. Deuda al 50 % nominal anual, capitalización mensual, sin pagos. Tu tarjeta puede ser distinta: revisa tu contrato.

#InterésCompuesto #EducaciónFinanciera #TarjetaDeCrédito #FinanzasPersonales #Abarrotes` },
 { r: 'TikTok', c: `«Luego la pago» y otras frases que salen carísimas 🧾 ¿Eres Toño o eres Beto? Ejemplo hipotético, sin pagos, 50 % nominal anual. #InterésCompuesto #TarjetaDeCrédito #EducaciónFinanciera #AprendeEnTikTok` }
];

const CTAS = [
 { r: 'En el video (1:15.6)', c: 'Mándaselo al cuate del «luego la pago».' },
 { r: 'Comentario fijado', c: 'Las cuentas, para quien quiera revisarlas: a Toño le tomó 5 años llegar a $16,105. A Beto le tomó 1 año deber $16,321. Toño: 10,000 × 1.10^10 = $25,937. Beto: 10,000 × (1 + 0.50/12)^120 = $1,341,072, sin hacer un solo pago. ¿Qué otra cuenta quieres que haga Don Chuy?' },
 { r: 'Mensaje para WhatsApp', c: 'Mira este video, dura poquito más de un minuto. Me acordé de cuando decimos «luego la pago». Si quieres, nos sentamos a revisar los estados de cuenta juntos.' }
];
