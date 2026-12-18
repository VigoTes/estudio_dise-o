# Paneles acústicos del techo

Diseño de los paneles acústicos para el techo de un estudio-oficina.

## Archivos

- `techo_3_paneles.html`: página en la que se trabaja ahora. Es el diseño elegido por el usuario: 3 paneles con todos los lados a 24 cm de las paredes. Los contornos están en `PANELES`.
- `paneles_pared.html`: 6 paneles de pared verticales, 3 en la de 3.44 y 3 en la de 3.36, con ubicación, cortes y costos. El usuario no quiere panel en la pared del escritorio. Usa los sobrantes del techo (3 m del rollo 3 y las tablas 5 y 6): si cambia el diseño del techo, revisar sus constantes `TECHO`, `LANAS` y `MADERAS`.
- `guia.jpeg`: cómo planea amoblar el cuarto, mirando hacia el escritorio (pared de 2.11 m).
- `paneles_techo.html`: comparación anterior de 4 distribuciones. Se conserva como referencia.
- Cada página es un solo archivo, sin dependencias ni compilación; se abre con doble clic. El motor está copiado en las dos.
- `medidas_estudio.jpeg`: medidas de la sala. Está vista desde abajo, mirando al techo (el mástil de la guitarra apunta hacia él), igual que `propuesta1.jpeg`.
- `propuesta1.jpeg`: idea inicial de distribución. Está girada 180° respecto a la anterior; la página usa esta orientación.

## Datos fijos

- Rollos de lana de vidrio de 10 × 0.60 m y 5 cm de grosor. Cada panel lleva siempre doble plancha (10 cm); no ofrecer la opción de una sola.
- Hay 2 rollos comprados y se pueden comprar más.
- Los marcos son de tablas de 19 × 90 × 3200 mm (1.9 cm de grosor) y van por fuera de la lana. Los paneles A y B llevan además un travesaño cada uno, por detrás; en total son 9 tablas.
- El techo es plano, sin lámparas ni vigas.
- Prioridad: pocos cortes, porque la lana suelta fibras irritantes. Después, cubrir casi todo el techo.
- Uso del estudio: mezclar, grabar, tocar guitarra y llamadas.
- Precios: S/ 40 por rollo y S/ 22 por tabla.
- Usa parlantes para mezclar y producir, y audífonos para grabar.
- El cuarto mide 2.40 m de altura. La pared de 1.48 m es una ventana de vidrio. En el tramo libre de la pared de 3.12 m, junto a la puerta, está el interruptor de la luz: ahí no va ningún panel.
- La puerta de la pared de 3.44 m mide 76 cm en total; se supone pegada a la esquina con la de 3.12 m.
- Estimado de las imágenes, sin confirmar: la otra puerta, listones y muebles.

## Cómo está hecha la página

- El primer `<script>` (`id="motor"`) calcula y no toca el DOM, así que se puede probar con Node. El segundo dibuja.
- Unidades del motor: metros. Origen en la esquina superior izquierda del plano.
- `VERSIONES[].paneles` (o `PANELES` en la página de 3 paneles) guarda el contorno de la **lana**. `contorno(p, MARCO)` da el contorno exterior, con la madera.
- En la propuesta original, las medidas de la imagen son exteriores: la lana se obtiene restando el marco.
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
