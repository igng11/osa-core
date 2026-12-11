# 06 · Elementos primitivos (P1–P8)

Medidas en 1920. En A4 se usan a escala 0,5 (`14_Documentos_A4.md`).

## P1 · Titular en dos tonos

Tiene dos variantes: izquierda H1 (estándar) y derecha Display. El titular va siempre en su lugar fijo, nunca centrado. Reglas completas en `04_Tipografia.md`.

## P2 · Escala tonal

La progresión de las secuencias: #FFFFFF con borde → #D9DFE6 → #A9C6DA → #1E2B35. Admite 4, 3 o 2 niveles; con 5 o más ítems, los intermedios repiten #D9DFE6 / #A9C6DA.

- **Usar:** progresión real o jerarquía explícita. Una sola por documento.
- **No usar:** categorías sin orden; invertir la dirección.

## P3 · Pills

- **a · Sección:** contorno 1 px #1E2B35, alto 48, label 22. Una por slide, en el header.
- **b · Rellenas:** escala de 3 niveles, alto 48. Nombran pasos o metadatos.
- **c · Encabezado de tabla:** alto 48, sobre las columnas de una tabla G6 (`07_Datos.md`).
- **No usar:** como botón o CTA; con más de 3 palabras; dos pills de sección en una slide; como título de gráfico (el título va en label suelto, `07_Datos.md`).

## P4 · Tarjetas

- **Estructura única:** todas las tarjetas de una fila, y de una misma slide o página, tienen la misma estructura y el mismo alto:
  - **Arriba a la izquierda:** el número (o el ícono, en los conjuntos que lo llevan), en el padding.
  - **Abajo:** título + texto, anclados al padding inferior.
  - **Mismo borde izquierdo:** número, título y texto empiezan en la misma x. En el ícono cuenta el trazo, no la caja.
  - **Slots comunes:** el alto del título y el del texto se miden con el más largo de **toda la slide o página**, no de cada fila. Así la distancia número–título es la misma en todas las tarjetas, aunque estén en filas distintas, y los títulos comparten línea de base.
- **Regla del 60%** (vale para toda tarjeta P4, con número o con ícono; no para P6, P8, M10 ni las tarjetas de entidad de diagramas, que tienen su propia estructura): el bloque título + texto nunca supera el 60% del alto de la tarjeta. Si no entra, se acorta el texto; no se achica la letra ni el padding.
- **Largo del texto en slides:** hasta ≈25 palabras por tarjeta en filas de 2 o 3, y ≈12 en filas de 4 (con cuerpo 36 quedan ≈19 caracteres por línea). Si el texto es más largo, la fila de 4 pasa a 2×2 o a lista en filas. El cuerpo no baja de 36.
- **Altura:** la tarjeta se ajusta a su contenido, o se estira con el número o ícono arriba y el texto anclado abajo. Nunca mitades vacías.
- **Número:** label del medio, Medium +8%: 22 en slides, 24 en posts, 12 en A4 y 11 en mail.
- **a · Lista paralela (sin orden):** problemas, alcance, modalidades. Todas del mismo tono (`03_Color.md`); como máximo una #1E2B35, si es la destacada.
- **b · Secuencia (con orden):** método, etapas, proceso. Progresión P2; la última es el destino. Una sola por documento.
- **Texto:** sobre #FFFFFF, #D9DFE6 y #A9C6DA, título #1E2B35 y descripción #3E5262; sobre #1E2B35, título #FFFFFF, descripción #B9C4CE y número #A9C6DA. En slides, título 44 y cuerpo 36.
- Radio 24, padding 40 en slides (12 y 20 en A4).
- **No usar:** más de 4 por fila; mezclar a y b en una fila; tarjetas dentro de tarjetas; sombra; degradados.

### Listas en filas

Cuando una grilla de tarjetas no conviene (por ejemplo, la tercera slide seguida con tarjetas), el contenido va en filas:

- Lo que se repite en todas las filas (por ejemplo, "Conviene cuando") va una sola vez, como encabezado de columna en label #3E5262, alineado al borde izquierdo de esa columna.
- Cada fila arranca con su propio contenido, en mayúscula.
- Filas de alto igual, con separadores de 1 px #B9C4CE. Un solo tono.

## P5 · Conector

- **Siempre horizontal.** Nunca vertical. Sin flechas.
- **Conector de pasos:** línea 1 px #B9C4CE con un nodo Ø18 por paso, en la escala del eje. El nodo #FFFFFF lleva contorno 1 px #B9C4CE.
- **Pills sobre conector** (P8, posts, línea de posición del divisor): una línea horizontal de 3 px con degradado en la dirección de la secuencia, #A9C6DA → #6A8DA4 → #1E2B35 (sobre navy, #6A8DA4 → #A9C6DA → #FFFFFF). Las pills van apoyadas encima y la línea pasa por detrás.
- **Usar:** pasos secuenciales de 3 a 5.
- **No usar:** como divisor decorativo; nodos sin paso.
- Los conectores de diagramas siguen su propio kit (`09_Iconos_y_diagramas.md`).

## P6 · Cifra con descriptor

- Cifra 160 Light (serie 96), descriptor de 24 con 2 líneas como máximo, separación 16.
- **Destacada:** tarjeta #1E2B35 con la cifra en #A9C6DA.
- **Usar:** de 1 a 5 datos con fuente verificable; un solo destacado por slide.
- **Sin cifra confirmada:** se omite el bloque. Nunca va "[dato]" en lugar de la cifra.

## P7 · Header fijo

- **Pill de sección P3a a la izquierda y sello OSA a la derecha,** los dos con top en y=64 y alto 48, en la misma línea. El sello Ø48 toca el margen derecho (x = 1808). El titular empieza en y=160.
- Misma posición en todas las slides de contenido.
- **No usar:** en portada, cierre ni afirmaciones (ahí el sello va arriba a la izquierda, Ø96); en el divisor, la pill se reemplaza por la línea de posición; moverlo o escalarlo; agregar número de página.

## P8 · Proceso

Etapas de un proyecto con su entregable.

- **Línea de etapas:** pills de etapa (contorno 1 px #1E2B35, alto 48 en slides) sobre una línea horizontal de 3 px que las une, con degradado en la dirección de la secuencia.
- **Tarjeta por etapa,** debajo de su pill, radio de bloque. Lleva, de arriba abajo:
  - número en label ("01");
  - título (título de tarjeta del medio);
  - divisor 1 px con opacidad 0,3;
  - texto (cuerpo, #3E5262);
  - pie en dos líneas: el label "Entregable" y debajo el valor (24 en slides, 12 en A4). Cada línea va en una sola línea, con el mismo arranque en todas las tarjetas; si el valor no entra, se acorta.
- **Color, en uno de dos modos:**
  - **Etapa actual:** todas las tarjetas #FFFFFF con borde 1 px #1E2B35; la etapa actual lleva la pill y la tarjeta rellenas en #1E2B35 (título #FFFFFF, texto #B9C4CE, divisor #FFFFFF al 0,3 y pie #A9C6DA). Muestra: `components/SlideProceso`.
  - **Secuencia:** las tarjetas siguen la progresión P2 y la última es el destino. La blanca lleva borde 1 px #B9C4CE; las rellenas, sin borde. Cuenta como la única progresión del documento. Muestra: la página de propuesta de `exports/informe-diagnostico.html`.
- Títulos, divisores, textos y pies alineados en toda la fila (regla de P4).
- **Usar:** procesos de 3 a 5 etapas con entregable. Sin entregable, va una secuencia P4b.
- **No usar:** flechas; más de una etapa actual; degradado en pills o tarjetas.
