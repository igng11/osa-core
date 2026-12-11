# 01 · Sistema

Reglas vigentes de OSA RevOps. Este archivo manda sobre el resto: si otro doc dice algo distinto, vale lo que dice acá. Si algo falta o choca, se pregunta antes de inventar.

## Principios

1. **Base clara.** El fondo es #F3F5F9 o #FFFFFF. El navy a sangre (#1E2B35) se usa solo en las slides de afirmación (1 o 2 por presentación, contando el cierre), en las versiones navy de posts y banners, en la imagen para compartir y en la Reserva (`13_Reserva.md`).
2. **Color plano en superficies.** Todo relleno es un color plano de la paleta. Los degradados van solo en líneas (`03_Color.md`). Sin brillos.
3. **Nada reiterado.** Cada dato aparece una sola vez por pieza: el logo, el web, la unidad de una cifra, el nombre de una sección.
4. **El logo es el sello circular,** siempre con el círculo y una vez por pieza. Una slide, una página A4, un post o un mail cuentan como pieza (`02_Logo.md`).
5. **El contraste se arma con tamaño y tono, no con peso.** Inter Regular en titulares y cuerpo, Light solo en cifras, Medium solo en labels y en el término destacado. Nunca bold ni pesos de 600 o más.
6. **Titular en dos tonos** (`04_Tipografia.md`): la idea en #1E2B35 y el matiz en #6A8DA4, solo a 24 px o más; sobre navy, #FFFFFF + #A9C6DA. El matiz es una frase completa, nunca una palabra suelta. Si el titular corta línea, corta en el cambio de tono.
7. **Primitivos y cristales.** Todo se arma con los primitivos del sistema, más los cristales como único elemento 3D (`18_Cristales.md`). Nunca fotos, tampoco del equipo. Sin avatares, otro raster, otro 3D, dispositivos ni librerías de íconos externas.
8. **Todo visible.** Sin anexos ni slides ocultas, y sin letra más chica que el cuerpo, salvo labels y datos de eje.
9. **Accesible.** 4,5:1 para texto normal y 3:1 para texto de 24 px o más, nodos y líneas con información, medido en la posición real.
10. **Nunca se inventan datos.** Cifras, precios y nombres que falten van como "[dato]".

## Paleta

| Token | Color | Rol | Nunca |
|---|---|---|---|
| `navy` | #1E2B35 | Texto principal, botón, tarjeta o bloque oscuro, fondo navy a sangre, destino de las secuencias | — |
| `texto-secundario` | #3E5262 | Bajadas, descripciones, pies, nombres de campo | En titulares |
| `eje-2` | #6A8DA4 | Segundo tono del titular (≥24 px), nivel intermedio en series y gráficos, punteado de diagramas | Como texto chico; texto #FFFFFF encima por debajo de 32 px |
| `celeste` | #A9C6DA | Datos, chips, progreso, estado en proceso, tercer nivel de la secuencia; segundo tono del titular sobre navy | Como relleno de tarjetas en listas; como texto sobre claro |
| `superficie` | #D9DFE6 | Superficie y tarjeta gris azulada | Segundo tono encima |
| `blanco` | #FFFFFF | Superficie, tarjeta, página A4 | — |
| `base` | #F3F5F9 | Fondo de slides, posts, web y exterior del mail | — |
| `linea` | #B9C4CE | Líneas, contornos y divisores de 1 px; descripción sobre navy | Como relleno |

Contrastes, gráficos y degradados en `03_Color.md`.

## El color significa algo

- **Secuencia** (método, etapas, proceso): progresión #FFFFFF con borde → #D9DFE6 → #A9C6DA → #1E2B35; la última es el destino. **Una sola progresión por documento** (presentación, documento, mail o post). La agenda y el índice no son secuencias.
- **Lista paralela** (problemas, alcance, modalidades): todas las tarjetas del mismo tono. Como máximo una en #1E2B35, si es la destacada; si no hay destacada, todas iguales.
- **Navy con contenido:** como máximo un elemento #1E2B35 por slide, página o pieza, y siempre con contenido (cifra destacada, paso final, CTA, conclusión, opción destacada, resultado o decisión). Nunca decorativo. Si no hay nada que destacar, no lleva navy. La portada no lleva.

## Composición

- **Slides de contenido:** el titular va fijo en su lugar (y=160). Debajo, a 48, el contenido llena la zona útil hasta 1016: las tarjetas se estiran hasta el margen inferior con el texto anclado abajo, o se ajustan a su contenido. Nada de mitades vacías.
- **Diagramas:** el titular va fijo en su lugar y el diagrama se centra en vertical en el alto libre de abajo.
- **Slides de texto solo** (afirmación, divisor): el grupo va centrado en la zona útil.
- **Variedad:** no más de dos slides seguidas con la misma estructura, ni más de dos seguidas con grilla de tarjetas. A la tercera cambia el formato (lista en filas, texto + dato), nunca el color.
- Medidas por medio: slides en `05_Layout_y_material.md` y `10_Estructura_presentacion.md`, A4 en `14_Documentos_A4.md`, mailing en `15_Mailing.md`, posts y banners en `16_Marketing.md`.

## Señas de identidad

1. El **sello circular**.
2. El **titular en dos tonos**.
3. La **pill** de sección o de metadatos, con contorno 1 px #1E2B35.
4. La **escala tonal** de las secuencias: #FFFFFF con borde → #D9DFE6 → #A9C6DA → #1E2B35.
5. El **conector horizontal** (P5), sin flechas. Con pills encima, es una línea de 3 px con degradado en la dirección de la secuencia.
6. Los **chips de ícono:** círculo plano con ícono de línea.
7. La **línea del eje:** tres planos #1E2B35 40% · #6A8DA4 30% · #A9C6DA 30%.
8. Los **cristales:** placas de vidrio en los colores del eje (`18_Cristales.md`).

## Prohibido en todo el sistema

- Degradados en superficies, tarjetas, botones o fondos (en líneas sí). Brillos. Sombras, salvo la nav web con scroll.
- Logo sin círculo, recoloreado fuera de sus dos versiones, deformado, con efectos o repetido en una pieza.
- Datos reiterados en una misma pieza.
- Bold, cursiva, justificado y emoji.
- Fotos, avatares y retratos, tampoco del equipo.
- Flechas, tortas llenas y áreas rellenas.
- Líneas punteadas, salvo en diagramas (con el significado de `09_Iconos_y_diagramas.md`) y en la proyección de un gráfico de tendencia.
- 3D o raster que no sean los cristales del set aprobado. Celulares, tablets y dispositivos.
- #A9C6DA como texto sobre claro. #6A8DA4 como texto por debajo de 24 px o sobre #D9DFE6. #B9C4CE como relleno.
- Colores fuera de la paleta. Los cristales usan colores propios que solo valen dentro de ellos (`18_Cristales.md`).
- Unidad dentro de la cifra ("US$ 1,2 M"): va una vez, en el encabezado o en el título del gráfico.
- Cifras con otro formato que coma decimal, punto de miles, y % y × pegados ("23%").

## Pendientes

- **Cristales:** re-render de todo el set a 2000–2400 px. La versión navy de `uno-celeste` y los navy de anillos y diagonal son renders anteriores (`18_Cristales.md`).

El historial de decisiones está en `archived/CHANGELOG.md`. No forma parte de las reglas.
