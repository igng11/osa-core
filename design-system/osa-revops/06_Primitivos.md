# 06 · Elementos primitivos (P1–P7)

Medidas en 1920.

## P1 · Titular en dos tonos

Tiene tres variantes: izquierda H1, centrado H1 y derecha Display. Reglas completas en `04_Tipografia.md`.

## P2 · Escala tonal

Admite 4, 3 o 2 niveles. Con 5 o más ítems, los intermedios repiten #A9C6DA. Con label: 3 niveles.

- **Usar:** progresión real o jerarquía explícita.
- **No usar:** categorías sin orden; invertir la dirección.

## P3 · Pills

- **a · Sección:** contorno 1 px #1E2B35, alto 48. Una por slide, en el header.
- **b · Rellenas:** escala de 3 niveles, alto 48. Nombran pasos o metadatos.
- **c · Barra de encabezado:** ancho del bloque que titula, alto 56. Va sobre un gráfico o tabla.
- **No usar:** como botón o CTA; con más de 3 palabras; dos pills de sección en una slide.

## P4 · Tarjetas

Base v3 (decisión 39 de `01_Sistema.md`).

- **Estructura única (25/11/2026):** todas las tarjetas de una fila, y de una misma slide o página, tienen la misma estructura y el mismo alto:
  - **Arriba a la izquierda:** el número (o el ícono, en los conjuntos que lo llevan), en el padding.
  - **Abajo:** título + texto, anclados al padding inferior.
  - **Mismo borde izquierdo:** número, título y texto empiezan en la misma x. En el ícono cuenta el trazo, no la caja.
  - **Slots comunes:** el alto del título y el del texto se miden con el más largo de **toda la slide o página**, no de cada fila. Así la distancia número–título es la misma en todas las tarjetas, aunque estén en filas distintas.
- **Regla del 60%:** el bloque título + texto nunca supera el 60% del alto de la tarjeta. Si no entra, se acorta el texto; no se achica la letra ni el padding.
- **Listas en filas:** lo que se repite en todas las filas (por ejemplo, "Conviene cuando") va una sola vez, como encabezado de columna en label #3E5262, alineado al borde izquierdo de esa columna. Cada fila arranca con su propio contenido, en mayúscula.
- **Número:** label del medio, Medium +8%: **22 en slides 1920, 24 en posts, 10 en A4**. En mail sigue en 11 (el label del mail). Sin números ancla gigantes.
- **b · Secuencia (con orden):** método, etapas, proceso. Una sola por documento. Progresión #FFFFFF con borde 1 px #B9C4CE → #D9DFE6 → #A9C6DA → #1E2B35; la última es el destino. Con 5 o más pasos, los intermedios repiten #D9DFE6 / #A9C6DA.
- **a · Lista paralela (sin orden):** problemas, alcance, modalidades. Todas las tarjetas del mismo tono: #FFFFFF con contorno 1 px #B9C4CE sobre #F3F5F9, o #D9DFE6 sobre #FFFFFF. Como máximo una en #1E2B35, si es la destacada; si no hay destacada, todas iguales. #A9C6DA no se usa como relleno de lista (decisión 48).
- **Texto:** sobre #FFFFFF, #D9DFE6 y #A9C6DA, título #1E2B35 y descripción #3E5262; sobre #1E2B35, título #FFFFFF, descripción #B9C4CE y número #A9C6DA. Escala grande en slides (44 / 36).
- **Altura:** la tarjeta se ajusta a su contenido, o se estira con ícono o número arriba y texto anclado abajo. Nunca mitades vacías.
- **Alineación en una fila de tarjetas:** títulos y descripciones van alineados entre sí en todas las tarjetas de la fila.
  - **Texto arriba:** todas las descripciones empiezan a la misma altura. El espacio del título se mide con el título más largo de la fila, aunque otro ocupe una sola línea.
  - **Texto anclado abajo:** los títulos comparten línea de base. El bloque de texto se mide con la descripción más larga de la fila y todos los títulos se ubican sobre esa misma altura.
  - Ninguna tarjeta acomoda su texto por separado.
- Radio 24, padding 40 en slides (20 en A4). En una fila, todos los títulos comparten línea de base.
- **No usar:** más de 4 por fila; mezclar a y b en una fila; tarjetas dentro de tarjetas; sombra; degradados.

## P5 · Conector

- Línea 1 px #B9C4CE con un nodo Ø18 por columna, en la escala del eje. El nodo #FFFFFF lleva contorno 1 px #B9C4CE.
- **Siempre horizontal.** Nunca vertical.
- **Pills sobre conector** (como en la web y en P8): una línea horizontal de 3 px con degradé de izquierda a derecha, #A9C6DA → #6A8DA4 → #1E2B35 (sobre navy, #6A8DA4 → #A9C6DA → #FFFFFF). Las pills van apoyadas encima, centradas en la línea, que pasa por detrás. Sin líneas verticales.
- **Usar:** pasos secuenciales de 3 a 5.
- **No usar:** flechas; como divisor decorativo; nodos sin paso.

## P6 · Cifra con descriptor

- Cifra 160 Light (serie 96), descriptor de 24 con 2 líneas como máximo, separación 16.
- **Destacada:** tarjeta #1E2B35 con la cifra en #A9C6DA.
- **Usar:** de 1 a 5 datos con fuente verificable; un solo destacado por slide.

## P7 · Header fijo

- Banda de 96 con margen lateral de 64.
- **Pill de sección P3a a la izquierda y sello OSA a la derecha.** Los dos con top en y=64 y alto 48, en la misma línea. El sello Ø48 toca el margen derecho (x = 1808). El titular empieza en y=160.
- Misma posición en todas las slides. La versión con línea base es solo para slides de datos densos.
- **No usar:** en portada ni cierre (ahí el sello va arriba a la izquierda, Ø96, como primer elemento del bloque); en el divisor, la pill se reemplaza por la línea de posición; moverlo o escalarlo; agregar número de página; volver al lockup de texto.

## P8 · Proceso (base v3)

Etapas de un proyecto con su entregable. Inspirado en la web, adaptado a cada medio (decisión 40 de `01_Sistema.md`).

- **Línea de etapas:** pills de etapa (P3, alto 48 en slides) sobre una línea horizontal de 3 px que las une. La línea puede llevar degradado en la dirección de la secuencia, #A9C6DA → #6A8DA4 → #1E2B35 (decisión 41: degradados solo en líneas).
- **Pill:** contorno 1 px #1E2B35, label en #1E2B35. **Etapa actual:** pill rellena #1E2B35 con label #FFFFFF.
- **Tarjeta por etapa,** debajo de su pill: fondo #FFFFFF, borde 1 px #1E2B35, radio de bloque. Lleva, de arriba abajo:
  - número en label ("01");
  - título (título de tarjeta del medio);
  - divisor 1 px #1E2B35 con opacidad 0,3;
  - texto (cuerpo, #3E5262);
  - pie: label "Entregable" y debajo el valor (24 en slides, 12 en A4), con el mismo arranque en todas las tarjetas. Cada una de las dos líneas va en una sola línea: si el valor no entra, se acorta.
- **Etapa actual:** tarjeta rellena #1E2B35, con título #FFFFFF, texto #B9C4CE, divisor #FFFFFF al 0,3 y pie #A9C6DA.
- Títulos, divisores, textos y pies alineados en toda la fila (regla de P4).
- **Usar:** procesos de 3 a 5 etapas con entregable. Sin entregable, va una secuencia P4b.
- **No usar:** flechas; más de una etapa actual; degradado en pills o tarjetas.
