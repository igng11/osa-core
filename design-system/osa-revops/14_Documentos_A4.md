# 14 · Documentos A4

Guías, informes, one-pagers y casos de éxito, en A4 vertical, para pantalla y para PDF. Se derivan del sistema de slides: misma grilla de 12 columnas, misma escala tipográfica a la mitad, los mismos primitivos P1–P7, el bloque plano #1E2B35 y los chips de ícono.

## Lienzo

- **794×1123 px** (A4 a 96 dpi). En CSS: `@page{size:A4;margin:0}` y cada página como un bloque fijo de 794×1123. Imprime a A4 exacto.
- **Fondo de página #FFFFFF.** Confirmado: pensado para imprimir y dentro de lo que permite el principio 1 (#F3F5F9 o #FFFFFF).
- Exportable completo: tipografía Inter **estática en TrueType** (TTF de Light, Regular y Medium, en base64; nunca la variable ni woff2 CFF), para que el PDF embeba TrueType y no Type 3 (se verifica con `pdffonts`), sello y gráficos embebidos, nada que dependa de rutas relativas.

## Escala (slides × 0,5, con pisos)

| Estilo | A4 | Slides | Nota |
|---|---|---|---|
| Display | 72 / 1.0 / Regular / −5% | 144 | Solo portada |
| H1 | 48 / 1.05 / Regular / −4% | 96 | Titular de página, en dos tonos |
| H2 | 32 / 1.1 / Regular / −3% | 64 | Si el contenido no entra con H1 |
| H3 | 24 / 1.15 / Regular / −1,5% | 44 | Piso del segundo tono #6A8DA4 |
| Título de tarjeta | 18 / 1.25 / Regular / −1% | 32 | Redondeado hacia arriba para despegarse del cuerpo |
| Cuerpo | 14 / 1.5 / Regular | 28 | ≈10,5 pt impreso |
| Label | 10 / 1.2 / Medium / +8%, MAYÚS | 20 | **Siempre #1E2B35**, nunca en gris |
| Dato de eje | 12 / 1.3 / Regular | 18 | Piso de 12, validado en pantalla |
| Cifra | 80 / 1.0 / Light / −4%, tabular | 160 | Serie 48; en gráficos 16 |

- Énfasis solo con Medium, como máximo uno por párrafo.
- El descriptor de una cifra va en cuerpo 14: nada más chico que el cuerpo, salvo labels y datos de eje.

## Grilla y espaciado

- **Margen lateral e inferior de 56** (≈15 mm). Es la excepción validada a la proporción, que daría 32.
- **12 columnas de ≈45,8 con gutter de 12**, sobre un ancho útil de 682.
- **Texto corrido en 8 columnas** (≈450 px, unos 65 caracteres por línea).
- Composiciones: 12 (tablas, gráficos anchos, diagramas), 5/7 (gráfico con su explicación), 6/6 y 4×3.
- Base 4: padding de tarjeta 20, aire de titular 80, separación entre bloques 40 a 56.
- **Radios:** panel 16, bloque o tarjeta 12 (lado corto ≥48), interno 4, pill 999, círculo 50%.

## Header y pie

- **Header (P7 de documento):** margen superior = lateral = 56. En y=56: el sello navy Ø40 tocando el margen derecho (x = 698) y la pill de sección (alto 24, contorno 1 px #1E2B35, label 10) a la izquierda, centrada en la misma línea. El titular empieza en y=120.
- El sello va **una vez por página**, porque cada página cuenta como pieza.
- **Pie:** número de página "n de N" en label 10 #1E2B35, alineado al margen derecho y centrado en el margen inferior. El one-pager y las portadas van sin número.

## Tipos de página

**Portada**

- Sobre #FFFFFF, con el mismo criterio que la portada de slides. Va sin header ni bloque plano.
- Arriba: sello navy Ø48 en (56, 56) como primer elemento del bloque y, 32 debajo, el título en Display 72 en dos tonos, cada tono en su línea. Si hay fila de co-branding, el sello va solo ahí (OSA → partner → cliente).
- Abajo, anclados al margen inferior: "Preparado para" + cliente (18) y la fecha completa (14).
- **Cristal (25/11/2026):** lleva cristal, como el resto de las portadas A4 (regla 2 de `18_Cristales.md`). Va centrado en el alto libre entre el título y el pie, con al menos 32 de aire, y puede salir por el borde derecho con el corte del lado del inicio. La composición se elige por el contenido. En la muestra del informe ("Plan de ingresos listo para escalar") va la diagonal que sube de izquierda a derecha (`diagonal-izquierda-claro` espejada, regla 6 de `18_Cristales.md`): el arranque claro sale por el borde izquierdo y el navy queda arriba (decisión 49).
- **Línea del eje** a todo el ancho, al pie. #1E2B35 40% · #6A8DA4 30% · #A9C6DA 30%, de alto 4 (8 × 0,5).

**Índice**

- Equivale a la agenda: filas de 56 separadas por 1 px #B9C4CE (con el bloque de 32 no entra en 36). A la derecha va el número de página, en dato 12.
- Números en label 12 dentro de bloques de 32 con radio 4, todos #FFFFFF con borde (el índice no es una secuencia).

**Contenido**

- Un solo titular en dos tonos por página (H1 48; H2 32 si no entra). Cada tono va en su línea. Los subtítulos van en H3 24, de un solo tono.
- El contenido corre desde 120, a 32 del titular. Nada se ancla al margen inferior: en el one-pager, el bloque de contacto sigue al contenido.
- Como máximo un bloque plano #1E2B35 por página, de hasta 1/3.

**Divisor**

- Solo en documentos de 12 páginas o más. Mismo criterio que en slides: sin bloque, con el número en Display 72 #1E2B35 y, a 32, el nombre de la sección en H1. El grupo va centrado.

**Cierre**

- Mismo criterio que el cierre de slides: frase final en H1 en dos tonos y, a 32, hasta 2 contactos en fila, con chips. Sin bloque.
- El web va una sola vez en todo el documento, debajo de los contactos. Línea del eje al pie (alto 4).

## Informe largo (25/11/2026)

Muestra: `exports/informe-diagnostico.html` y su PDF, 7 páginas para Grupo Andino Logística (cliente de ejemplo). Recorre portada, índice, resumen, divisor, diagnóstico, propuesta (proceso y próximos pasos) y cierre.

- **Ninguna página interna con más del 40% vacío** (medido en la zona útil, de 120 a 1067), salvo la portada, el índice, el divisor y el cierre. Si una página pasa ese límite, se une con la siguiente de la misma sección. Por ejemplo, el proceso y los próximos pasos van juntos en la página de propuesta.

- **Header y pie fijos** en las páginas internas (2 a N), en las mismas coordenadas, medidas en todas:
  - Pill de sección en (56, 64), de alto 24.
  - Sello Ø40 en y=56, tocando el margen derecho.
  - "n de N" alineado al margen derecho, con el centro en y=1095.
- **Texto corrido:**
  - Va en 8 columnas (450), en cuerpo 14/21 (≈10,5 pt, interlineado 1,5), con 14 entre párrafos.
  - Medida verificada: 62 caracteres por línea en promedio y 69 como máximo.
  - El destacado va en las 4 columnas restantes, alineado arriba con el primer párrafo: es una cifra P6 en bloque #1E2B35, con la cifra en #A9C6DA y el descriptor en cuerpo blanco. Es el único navy de la página.
  - Las cifras van sin espacio antes del % ("23%"), como en el resto de las muestras.
- **Gráfico:** G2 en 7 columnas y su explicación en 5 (5/7). El título del gráfico, con la unidad una sola vez, va en label suelto alineado a la izquierda del gráfico, sin pill. La serie va en #A9C6DA y la caída en #1E2B35, que es el único navy de la página.
- **Tabla:**
  - A 12 columnas, con las columnas en límites de grilla (3 / 5 / 4).
  - El encabezado va en label 10 #1E2B35 y las celdas en cuerpo 14, con padding vertical de 10.
  - Lleva separadores de 1 px #B9C4CE debajo del encabezado y de cada fila. Sin rellenos ni color.
- **Dato pendiente:** "[dato]" va marcado con fondo #D9DFE6 y radio 4. Nunca se reemplaza por una cifra inventada.
- **Proceso (P8) en A4:**
  - Cuatro tarjetas de 3 columnas con la progresión de tonos, la única del documento, sobre una línea de 2 px con degradé y pills de 24.
  - **Padding de 16:** el pie va en label "Entregable" y debajo el valor, en 12 (P8 en `06_Primitivos.md`). Arranca a la misma altura en todas las tarjetas (subgrid).
- **Cristales en A4:** van solo en la portada, el divisor y el cierre, con al menos 32 de aire con el texto.
  - **Divisor:** dispersos (diagnóstico), espejado y saliendo por la derecha, con al menos 64 de aire con el texto.
  - **Cierre:** con la misma escala que la portada: titular en Display 72 en dos tonos, con cada tono empezando en su línea. Si el segundo tono no entra en una línea, ocupa dos, cortando entre palabras y sin acortar el texto ("Empecemos / por un proceso / concreto"), párrafo en cuerpo grande 18 #3E5262 en 6 columnas y botón de tamaño normal (alto 44). Va con la placa celeste suelta grande, saliendo por el borde derecho, con al menos 64 de aire con el titular y con el texto. Lleva la línea del eje al pie.
- **Navy:** como máximo uno por página. Las listas y las tablas van en un solo tono.

## Formatos

| Formato | Estructura | Notas |
|---|---|---|
| Guía | Portada → índice → contenido por sección → cierre | Divisor solo a partir de 12 páginas |
| Informe | Portada → resumen con cifras P6 → contenido con G1–G8 → cierre | La unidad va una vez, en el título del gráfico (label suelto) |
| One-pager | Una página: header P7, H1 en dos tonos, cuerpo, un módulo (D2, M1 o M2) y un bloque #1E2B35 con el contacto | Sin número de página. Web una sola vez |
| Caso de éxito | 1 o 2 páginas: Contexto → Desafío → Solución → Resultado | El Resultado va en un bloque #1E2B35 (como M7). El apoyo visual son cifras P6 o un gráfico G, nunca fotos. El nombre del cliente aparece una sola vez |

## Primitivos y módulos en A4

Se usan P1–P7, M1–M10, G1–G8 y D1–D6 con sus reglas, a escala 0,5:

- **Nodos:** Ø10 en P5 y Ø6 como marcador de lista (a 12 del texto).
- **Íconos:** 24 sobre el título de un bloque y 16 junto al texto. El trazo se mantiene siempre en 2 px.
- **Chips:** Ø32 a Ø56.
- **Pills:** P3a y P3b de alto 24. Los gráficos no llevan pill: su título va en label suelto (`07_Datos.md`).
- **Barras G2:** ocupan el 56% de la columna; radio solo arriba, 12 si el lado corto mide 48 o más y 4 si no.

## Muestras

`components/PortadaA4`, `components/ContenidoA4` y `components/OnePagerA4`. Las exportaciones completas están en `exports/`.

## Base v3 en A4 (25/11/2026)

- **Paleta y texto:** paleta v3 (`03_Color.md`). Texto principal #1E2B35 y texto secundario (bajadas, descripciones, pies) #3E5262.
- **Titulares:** Display, H1 y H2 en Regular 400, con tracking −0,05 / −0,04 / −0,03em.
- **Tarjetas:**
  - **Listas paralelas:** todas #D9DFE6 sobre la página #FFFFFF. Como máximo una #1E2B35, si es la destacada (decisión 48).
  - **Secuencias:** #FFFFFF con borde → #D9DFE6 → #A9C6DA → #1E2B35. Una sola por documento.
  - **Número:** en label 12, arriba a la izquierda (decisión 50).
- **Proceso con entregables:** P8 a escala 0,5, con línea de 2 px y pills de 24.
- **Sin fotos,** tampoco del equipo.
