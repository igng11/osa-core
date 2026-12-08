# 10 · Estructura de la presentación

**Secuencia:** portada → agenda (solo al inicio) → por cada sección, divisor + slides de contenido → (slide M10 de contacto, solo con 3 o 4 contactos) → cierre.

Medidas en px sobre 1920×1080.

## Geometría común

- **Márgenes:** superior = lateral = inferior = 64.
- **Header (P7) en las slides de contenido:** pill de sección a la izquierda en (64, 64) y sello navy Ø48 a la derecha en (1808, 64). Los dos tienen top en y=64 y alto 48, en la misma línea, y el sello toca el margen derecho. La pill lleva contorno 1 px #1E2B35 y label 22.
- **Titular:** empieza en y=160, 48 debajo del header.
- **Zona útil:** de 160 a 1016.
- **Portada y cierre (sin pill):** el sello no va en la esquina derecha. Va arriba a la izquierda en (64, 64), Ø96, como primer elemento del bloque y alineado con el borde izquierdo del título. En el cierre sobre navy, va la versión blanca.

## Peso visual

- **Escala:** frase fuerte Display 160, H1 120, H2 80, título de tarjeta 44, cuerpo 36 y label 22. Máximo ≈25 palabras de cuerpo por tarjeta.
- **Tarjetas (base v3, decisión 39):**
  - **Secuencias** (método, etapas, proceso): P4b en progresión #FFFFFF con borde → #D9DFE6 → #A9C6DA → #1E2B35. Una sola por presentación.
  - **Listas paralelas** (problemas, alcance, modalidades): P4a, todas #FFFFFF con borde. Como máximo una #1E2B35 si es la destacada (decisión 48).
  - Número en label 22 arriba a la izquierda; título 44 y descripción 36 (#3E5262) abajo, alineados en toda la fila.
- **Como máximo un elemento navy por slide,** siempre con contenido: cifra P6, paso final, CTA, conclusión o modalidad destacada. Nunca decorativo. Si no hay nada que destacar, no lleva. La portada no lleva.
- **Altura de tarjetas:** la tarjeta se ajusta a su contenido, o se estira hasta el margen inferior con el número o ícono arriba y el texto anclado abajo. Nada de mitades vacías.
- **Sin números ancla gigantes** (la decisión 23 queda sin efecto): el número de tarjeta va en label.
- **Slides de afirmación:** 1 o 2 por presentación, sobre #1E2B35 a sangre. Frase en Display 160 en #FFFFFF + #A9C6DA y sello blanco. El cierre puede ser una de ellas.
- **Variedad:** no más de dos slides seguidas con la misma estructura.
- **Grillas de tarjetas:** no más de dos slides seguidas con grilla de tarjetas. Si hay una tercera, cambia el formato (lista en filas con ícono, como la agenda, o texto + dato), nunca el color.

## Composiciones de referencia

Base v3. R1 y R2 se rehicieron con la paleta y las tarjetas nuevas sobre la estructura aprobada en la presentación comercial.

### R1 · Modalidades en lista de filas ("Cuatro formas de empezar")

- Va como lista y no como grilla, porque en la presentación comercial es la tercera slide seguida con tarjetas (regla de grillas de este documento).
- **Arriba:** header P7. Titular H1 120 en dos tonos, en una línea si entra.
- **Encabezado de columna:** a 48 del titular, el label "Conviene cuando" (22, Medium, +8%, #3E5262), alineado al borde izquierdo de la columna de descripciones. Lo que se repite en todas las filas va una sola vez ahí (P4 de `06_Primitivos.md`).
- **Filas:** 16 debajo del encabezado, cuatro filas de alto igual hasta 1016, con separadores de 1 px #B9C4CE a todo el ancho útil.
- **Contenido de cada fila,** todo centrado en el alto de la fila:
  - el número en una caja de 80 #FFFFFF con borde #B9C4CE y radio 12 (label 22), en x=64, el mismo borde izquierdo que el titular;
  - a 32, el nombre (44), en las columnas 1–4;
  - la descripción (36, #3E5262), en las columnas 5–12, empezando con mayúscula.
- **Color:** un solo tono y sin navy. No hay modalidad recomendada.

### R2 · Proceso en columnas con progresión ("Cómo trabajamos")

- Header P7. Titular H1 120 en una línea. Debajo, a 48, cuatro columnas de 3 (430), radio 24, estiradas hasta 1016.
- Secuencia: #FFFFFF con borde → #D9DFE6 → #A9C6DA → #1E2B35. El paso final es el destino.
- Número en label 22 arriba. Nombre del paso (44) y cuerpo (36) anclados abajo, alineados en toda la fila.
- Si cada etapa tiene entregable, se usa P8 · Proceso (`06_Primitivos.md`) en lugar de las columnas.

### R3 · Cierre de afirmación sobre navy (con cristal)

- Fondo #1E2B35 a sangre. Sin pill ni línea del eje.
- Arriba: sello blanco Ø96 en (64, 64) y, 64 debajo, la frase en H1 120 en dos tonos (#FFFFFF + #A9C6DA), cada tono en su línea. Con cristal, Display 160 no deja lugar: la frase baja a H1 120.
- **Cristal:** un solo cristal celeste en versión navy (`uno-celeste-34der-navy`), completo y sin ampliar. Va abajo a la derecha: 64 debajo de la frase, apoyado en el margen inferior y tocando el margen derecho, al costado del texto y los contactos. Mantiene al menos 64 de aire con todo el texto.
- Abajo, anclados al margen inferior: el texto (36, #FFFFFF, 8 columnas) y, a 48, la fila de contactos. Los contactos llevan chips #FFFFFF de Ø56 con ícono #1E2B35 y texto 36 #FFFFFF. El web va una sola vez.
- Hasta 2 contactos personales. Con 3 o 4, se agrega antes una slide M10 de contacto y el cierre queda solo con la frase, el texto y el sello.
- **No usar:** "Gracias" ni "¿Preguntas?" como frase, número ni línea de posición, ni logos de co-branding.

### R4 · Afirmación sobre navy (con cristal)

- Fondo #1E2B35 a sangre. Sello blanco Ø96 en (64, 64). Sin pill ni línea del eje.
- **Grupo centrado verticalmente en la zona útil:** frase a la izquierda y cristal a la derecha, a la altura de la frase. No queda ninguna mitad vacía.
- **Frase:** H2 80 en dos tonos (#FFFFFF + #A9C6DA), en una columna de ≈1100. Cada tono empieza en su propia línea; si un tono necesita dos líneas, los cortes se eligen a mano para que no queden palabras sueltas (por ejemplo: "Cada uno de estos problemas / tiene un proceso / detrás que se puede / revisar y mejorar.").
- **Cristal:** celeste suelto en versión navy (`uno-celeste-34der-navy`), desde 64 después de la columna de la frase hasta el margen derecho (≈1/3 del ancho), completo y sin ampliar. Sobre navy nunca va una composición con placa navy protagonista (regla 10 de `18_Cristales.md`).
- Como máximo 1 o 2 afirmaciones por presentación, contando el cierre.

## 01 · Portada

- Sobre base clara, sin header ni bloque plano. No lleva elemento navy.
- **Arriba:** sello navy Ø96 en (64, 64); 64 debajo, el título en Display 160; a 32, la bajada en H2 80 en dos tonos, cada tono en su línea.
- **Abajo,** anclado al margen inferior: el texto de presentación suelto, en 44, sin contenedor. En una portada para cliente, ahí van "Preparado para" + cliente y la fecha completa ("21 de septiembre de 2026").
- La línea del eje va a todo el ancho, al pie: #1E2B35 40% · #6A8DA4 30% · #A9C6DA 30%, alto 8.
- **Co-branding:** hasta 3 logos en celdas M9, en el orden OSA → partner → cliente. Con fila de co-branding, el sello va solo ahí, primero, y no se repite arriba.

## 02 · Agenda

- Slide de contenido con P7.
- Titular H1 arriba. Debajo, las filas con el número en label dentro de un bloque #FFFFFF con borde, el mismo en todas (la agenda no es una secuencia: la única progresión de la presentación es la del método), estiradas hasta el margen inferior.
- Hasta 7 secciones. Se muestra una sola vez.

## 03 · Divisor de sección

- Sin pill. Línea de posición P5 en la línea del header (y=64 a 112): la sección actual en #1E2B35 y el resto en #A9C6DA. Sello navy Ø48 a la derecha, en (1808, 64).
- El número va en Display 160 #1E2B35 y el nombre de la sección en H1 120, como grupo centrado en la zona útil. Sin bloque plano.

## Slide de conjunto con ícono ("Qué podemos mejorar")

- Desde el 25/11/2026 reemplaza al panel y a la banda navy con el titular adentro.
- **Titular:** H1 120 normal, arriba, en el lugar de siempre (y=160).
- **Tarjetas:** debajo, a 48, cuatro tarjetas de 3 columnas estiradas hasta 1016, con la estructura única de P4 (ícono arriba; título y texto abajo; regla del 60%).
- **Tonos:** lista paralela, las cuatro #FFFFFF con borde (decisión 48). Si una fuera la destacada, esa sola va en #1E2B35, con ícono y número en #A9C6DA.

## Formatos de entrega

- **A clientes se envía PDF, siempre.** Las fuentes van embebidas y se ve igual en cualquier equipo.
- **PPTX, solo para edición interna.** Lleva embebidas Inter Light, Inter e Inter Medium, convertidas a TrueType: PowerPoint las trata como tres familias, porque solo maneja regular, negrita y cursiva por familia. Display, H1, H2, cuerpo y títulos de tarjeta usan "Inter" (Regular, decisión 38); cifras, "Inter Light"; labels, "Inter Medium". Nunca se usa negrita.
- **Para editar el PPTX, instalar Inter estática de rsms.me/inter; a clientes se envía PDF.**
