# Paneles acústicos del estudio

Diseño de los paneles acústicos para el techo y las paredes de un estudio-oficina.

## Archivos

- `paneles_estudio.html`: la única página. Reúne los 9 paneles, la compra y los cortes de lana y madera en un solo cálculo. Es un solo archivo, sin dependencias ni compilación; se abre con doble clic.
  - P1 a P3, techo: diseño elegido por el usuario, a 24 cm de las paredes. Contornos en `TECHO`.
  - P4 a P6, pared de 3.44, y P7 a P9, pared de 3.36: verticales e iguales, en `MUROS`. El usuario no quiere panel en la pared del escritorio.
- Las páginas anteriores (`paneles_techo.html`, `techo_3_paneles.html` y `paneles_pared.html`) están en el historial de git, en el commit `0573d76`.
- `renders/`: cuatro imágenes 3D del cuarto (`escritorio`, `fondo`, `guitarra`, `techo`) y lo necesario para rehacerlas. Ver "Cómo rehacer los renders".
- `guia.jpeg`: cómo planea amoblar el cuarto, mirando hacia el escritorio (pared de 2.11 m).
- `medidas_estudio.jpeg`: medidas de la sala. Está vista desde abajo, mirando al techo (el mástil de la guitarra apunta hacia él), igual que `propuesta1.jpeg`.
- `propuesta1.jpeg`: idea inicial de distribución. Está girada 180° respecto a la anterior; la página usa esta orientación.

## Datos fijos

- Rollos de lana de vidrio de 10 × 0.60 m y 5 cm de grosor. Cada panel lleva siempre doble plancha (10 cm); no ofrecer la opción de una sola.
- Hay 2 rollos comprados y se pueden comprar más.
- Los marcos son de tablas de 19 × 90 × 3200 mm (1.9 cm de grosor) y van por fuera de la lana. P1 y P2 llevan además un travesaño cada uno, por detrás. Para los 9 paneles hacen falta 5 rollos y 17 tablas.
- El techo es de concreto, plano, sin vigas. Tiene un foco más o menos en el centro del cuarto; falta medir su posición exacta. Los paneles del techo van colgados a 10 cm, no pegados.
- Prioridad: pocos cortes, porque la lana suelta fibras irritantes. Después, cubrir casi todo el techo.
- Uso del estudio: mezclar, grabar, tocar guitarra y llamadas.
- Precios: S/ 40 por rollo y S/ 22 por tabla.
- Usa parlantes para mezclar y producir, y audífonos para grabar.
- El cuarto mide 2.40 m de altura. La pared de 1.48 m tiene muro de concreto hasta 104 cm del piso y encima una ventana de vidrio. En el tramo libre de la pared de 3.12 m, junto a la puerta, está el interruptor de la luz: ahí no va ningún panel.
- La puerta de la pared de 3.44 m mide 76 cm en total; se supone pegada a la esquina con la de 3.12 m.
- La pared de 3.12 m tiene dos puertas. Desde la esquina con la de 3.44 m: 9 cm, puerta de 75 (entre los listones), 44 cm, puerta de 87 y 97 cm hasta la ventana.
- Estimado de las imágenes, sin confirmar: borde de arriba y ancho de la ventana, alto de las puertas, interruptor, guitarra y muebles.
- Acabado: marco de madera a la vista y tela negra, engrapada por dentro del marco. En el techo va lana / tela / lana / tela, para que cada tela cargue una plancha. El usuario prefirió esto a una cuerda o una malla, para no complicar el armado.

## Decisiones y lo aprendido

- El usuario prefiere el armado simple: descartó la cuerda con armellas y la malla por ser mucho trabajo. Si la tela baja más de 1 o 2 cm en la prueba con P1, el arreglo es una o dos cuerdas.
- Para explicar el armado funcionan mejor los dibujos sencillos, con el panel cortado de costado y un paso por dibujo, que el texto.
- El panel se arma boca abajo y se cuelga tal cual: no se voltea.
- La lana sobresale 1 cm por detrás del marco. No hay que apretarla, porque empuja la tela y hace panza.
- Colgado del techo: 4 puntos por panel, con tacos metálicos de expansión para concreto y cadena o cable de acero. Peso estimado por panel: 10 a 17 kg, sin confirmar.
- El borde de abajo de los paneles del techo queda a 2.21 m del piso.
- Pendiente de definir: la iluminación, porque los paneles cubren el 70 % del techo. Propuesto, sin confirmar: bajar el foco con cable por el cruce de los espacios entre P1, P2 y P3, a 2.12 m de la pared de 3.44 y 1.72 m de la de 3.12. Tampoco están en el presupuesto la tela, las grapas, el barniz, las fijaciones ni la cortina.

## Cómo rehacer los renders

1. `node renders/geometria.cjs` saca las medidas de la página y crea `renders/geo.json`.
2. `blender -b --factory-startup -P renders/render.py -- renders/geo.json CARPETA escritorio,fondo,guitarra,techo 1920 110`. Con `forrado` al final, la tela cubre el marco.

- Blender no está instalado: se usó la versión portátil 4.5 LTS de download.blender.org, en una carpeta temporal.
- Usa la GPU del equipo (GTX 1050 Ti, con OptiX). Cada imagen de 1920 tarda unos 2 minutos; para probar, usar 720 de ancho y 16 muestras.
- Los muebles, los colores y la luz son aproximados y están en `render.py`; no salen de la página.

## Cómo está hecha la página

- El primer `<script>` (`id="motor"`) calcula y no toca el DOM, así que se puede probar con Node. El segundo dibuja.
- Unidades del motor: metros. Origen en la esquina superior izquierda del plano.
- `TECHO` guarda el contorno de la **lana**. `contorno(p, MARCO)` da el contorno exterior, con la madera.
- En la propuesta original, las medidas de la imagen son exteriores: la lana se obtiene restando el marco.
- `calcular()` elige cómo dividir los paneles del techo; `unirLana()` y `unirMadera()` reparten las piezas de los 9 paneles en rollos y tablas.
- Para ahorrar cortes, un lado de la lana debe ser múltiplo de 60 cm.
- El plano muestra medidas exteriores el espacio libre entre marcos (`espacios()`, en rojo) y entre marco y pared (`espaciosPared()`, en azul).
- Las piezas se pueden girar 180° en el rollo, pero no voltear.
- El gráfico no es interactivo: no se arrastran paneles ni esquinas (decisión del usuario). Solo cambia la vista: desde arriba o desde abajo, y giros de 90°.
- Vista por defecto (pedida por el usuario): pared de 2.11 m arriba y la de 3.44 m a la izquierda. Corresponde a ver la sala desde arriba, como un plano de piso (`espejo:true, giro:2`). Mirando al escritorio, la pared de 3.44 queda a la izquierda y la de la guitarra a la derecha.

## Forma de trabajo

- Responder y escribir todo en español.
- Hacer un commit por cada pedido del usuario, al terminarlo y comprobarlo.
- Mensajes de commit en español, solo con la descripción del cambio, sin atribución a Claude.
- Tras cambiar medidas, comprobar que los paneles no se superpongan ni se salgan de la sala, y revisar el dibujo en el navegador.
