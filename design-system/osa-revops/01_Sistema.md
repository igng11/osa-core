# 01 · Sistema · fuente única de verdad

OSA RevOps, Guía v2. Lo que dice este archivo manda sobre los archivos 02 a 13.

## Principios

1. **Base clara por defecto.** El fondo es #F3F5F9 o #FFFFFF. El oscuro a sangre se permite solo en 1 o 2 slides de afirmación por presentación (decisión 25) y en la Reserva (R-16 a R-21), si se pide por código.
2. **Color plano en superficies.** Todo relleno es plano, de la paleta v3 (#1E2B35, #6A8DA4, #A9C6DA, #D9DFE6, #FFFFFF y base #F3F5F9). Los degradados se permiten solo en líneas (decisión 41); en superficies, tarjetas, botones y fondos siguen prohibidos. Sin brillos.
3. **Nada reiterado.** Cada dato aparece una sola vez por pieza: el logo, el web, la unidad de una cifra, el nombre de una sección.
4. **El logo es el sello circular, siempre con el círculo.** Va en el header de cada slide. Detalle en `02_Logo.md`.
5. **El contraste se arma con tamaño y tono, no con peso.** Nunca bold. Regular en titulares (Display, H1 y H2, decisión 38) y en cuerpo; Light solo en cifras; Medium solo en labels y en el término destacado.
6. **El titular va en dos tonos.** La idea en #1E2B35 y el matiz en #6A8DA4, solo a 24 px o más. El matiz es siempre una frase completa, nunca una palabra suelta. Si el titular corta línea, corta en el cambio de tono.
7. **Primitivos y cristales. Nunca fotos, tampoco del equipo** (decisión 42). Todo se arma con los primitivos del sistema, más los **cristales** como único elemento 3D (decisión 35, `18_Cristales.md`). Sin fotos, avatares, otro raster u otro 3D, dispositivos ni librerías de íconos externas.
8. **Todo visible.** Sin anexos ni slides ocultas, y sin letra chica más chica que el cuerpo.
9. **Accesible.** 4,5:1 para texto normal y 3:1 para texto de 24 px o más, nodos y líneas, medido en la posición real.

## Paleta y roles (v3)

| Color | Rol | Nunca |
|---|---|---|
| #1E2B35 | Texto, botón, tarjeta o bloque oscuro, fondo navy a sangre (afirmaciones), destino de las secuencias | — |
| #3E5262 | Texto secundario: bajadas, descripciones, pies | En titulares |
| #6A8DA4 | Segundo tono del titular (solo ≥24 px) y nivel intermedio en series; texto #FFFFFF encima solo ≥32 px | Como texto chico |
| #A9C6DA | Tarjetas de secuencias, estados chicos; segundo tono del titular sobre navy | Más de una por fila en conjuntos sin orden; como texto sobre claro |
| #D9DFE6 | Superficie y tarjeta gris azulada | Segundo tono encima |
| #FFFFFF | Superficie, tarjeta, página A4 | — |
| #F3F5F9 | Base | — |
| #B9C4CE | Líneas y contornos de 1 px | Como relleno |

Contrastes y reglas de uso en `03_Color.md`.

## Decisiones cerradas en esta revisión

1. **Radio de las barras de gráfico:** solo arriba, con la base recta sobre el eje.
2. **#B9C4CE como relleno** (D2, D3, D6 y M5): se reemplaza por #A9C6DA.
3. *(Ajustada por la 41: se permiten degradados solo en líneas.)* **Degradados:** eliminados todos. Desaparecen la luz de marca, el panel teñido y la "Atmósfera". Los bloques de acento de M6 y M7 pasan a ser un **bloque plano #1E2B35** de hasta 1/3 de la slide. Portada, divisor y cierre ya no llevan bloque (ver decisión 16 de la ampliación).
4. **Brillos:** eliminados. El botón principal es #1E2B35 plano en todos los medios.
5. **Celeste:** una sola regla para slides, web y email (ver `03_Color.md`).
6. **Segundo tono #6A8DA4** (paleta v3): da 3,5:1 sobre #FFFFFF y 3,2:1 sobre #F3F5F9. Solo en titulares de 24 px o más. El texto secundario va en #3E5262.
7. **Logo:** el sello navy es el canónico y nunca aparece sin círculo. Reemplaza al lockup de texto en el header. Sobre navy va la versión blanca.
8. **Elevación (sombra sutil):** solo en la nav web con scroll. Ningún otro elemento lleva sombra.
9. **Placeholders en formularios web:** no se usan; la etiqueta de arriba nombra el campo.

## Por medio

**Slides (1920×1080)**

- Grilla de 12 columnas con margen 64 (también arriba), gutter 24 y header P7 en y=64 de alto 48 (pill de sección a la izquierda, sello Ø48 a la derecha). El titular empieza en 160.
- H1 120 en todas las slides de contenido; H2 80 solo si el contenido no entra. Frase fuerte en Display 160.
- Titular y contenido forman un grupo, separados 64 px, centrado verticalmente en la zona útil (128 a 1016). Nada se ancla al margen inferior.
- Como máximo un bloque plano #1E2B35 por slide, de hasta 1/3.
- Secuencia: portada → agenda → divisor + contenido por sección → cierre.
- Portada, divisor y cierre: tipográficos, sobre base clara, sin bloque plano.

**Web (1440, contenedor 1200)**

- Botones planos y radios 24 / 16 / 6 / 999.
- La sombra va solo en la nav con scroll; la nav lleva el sello.

**Email · firmas** (el mailing de 600 px está en `15_Mailing.md`)

- Tablas con estilos en línea, 480 px de ancho máximo.
- Sello, nombre en dos tonos, pill de cargo, datos con chips (mail, teléfono, web) y la línea del eje en planos.

## Señas de identidad

1. El **sello circular**.
2. El **titular en dos tonos**.
3. La **pill** de sección o metadatos, con contorno 1 px #1E2B35.
4. La **escala tonal** en secuencia: #FFFFFF con borde → #D9DFE6 → #A9C6DA → #1E2B35 (decisión 39).
5. El **conector P5:** siempre horizontal, nunca vertical. Es una línea de 1 px con nodos Ø18, sin flechas. En el proceso (P8) y con pills, es una línea de 3 px con degradado #A9C6DA → #6A8DA4 → #1E2B35 de izquierda a derecha, con las pills encima.
6. Los **chips de ícono:** círculo plano con ícono de línea.
7. La **línea del eje:** tres planos #1E2B35 · #6A8DA4 · #A9C6DA.

## Prohibido en todo el sistema

- Degradados en superficies, tarjetas, botones o fondos (en líneas sí, decisión 41); brillos y sombras (salvo la nav web con scroll).
- Logo sin círculo, recoloreado fuera de sus dos versiones, deformado o con efectos.
- Datos reiterados en una misma pieza.
- Bold, cursiva, justificado, emoji.
- Fotos, avatares y retratos, tampoco del equipo.
- Líneas punteadas, flechas, tortas llenas, áreas rellenas.
- 3D o raster que no sean los cristales del set aprobado. Celulares, tablets y dispositivos.
- #A9C6DA como texto sobre claro. #6A8DA4 como texto por debajo de 24 px o sobre #D9DFE6. #B9C4CE como relleno. #304A5B, #687E8D, #A5D1ED y #B7C8D4 (paleta anterior; solo quedan en los cristales navy y en los chips de email, pendientes).
- Unidad dentro de la cifra ("US$ 1,2 M"): va una vez, en el encabezado.
- Formato de cifras: coma decimal, punto de miles, y % y × pegados.

## Ampliación v2.1 · documentos, mailing y marketing (24/11/2026)

Decisiones validadas por Nacho (OSA RevOps). Se suman a las anteriores. Cuando una cambia algo previo, lo dice.

1. **Ancho de email:** 480 px solo para firmas; los mailings y newsletters van a 600 px. Detalle en `15_Mailing.md`.
2. **Imágenes en email:** dos salidas por pieza. Un preview con las imágenes embebidas, para revisar y exportar, y una versión de envío con URLs absolutas a `https://osarevops.com/assets/`. Lista de PNG en `17_Publicacion_email.md`.
3. **Fuente en email:** solo Arial/Helvetica, igual que las firmas. Nada de Inter en email.
4. **Margen A4 de 56 px (≈15 mm):** es la única excepción a la escala proporcional de los documentos.
5. **Número de página en documentos:** en el pie, en label 10, con el formato "n de N". El one-pager y las portadas van sin número.
6. **Mailing en celular:** una sola media query que apila las columnas por debajo de 600 px.
7. **Banners:** portada de empresa en LinkedIn (1128×191) y perfil personal (1584×396). Eventos queda pendiente.
8. **Label 10 de documentos:** siempre en #1E2B35, nunca en gris.
9. **Caso de éxito:** el apoyo visual son cifras P6 o un gráfico G. No hay fotos.
10. **Escala A4 validada en pantalla:** cuerpo 14 y label 10 (en mayúsculas) se leen bien a 100%. El dato de eje, que va en minúsculas, quedaba chico a 10 y sube a 12.

11. **Fondo A4 #FFFFFF:** confirmado.
12. **Chips unificados:** firmas y mailing usan el mismo set `chip-celeste-*` / `chip-blanco-*` (PNG de 80 px). Las firmas muestran `chip-celeste-mail`, `-telefono` y `-web` a 20 px. Los `chip-eje-*` se eliminaron: quedan 53 PNG para publicar.

13. **Tamaño mínimo del sello: 40 px** (antes 24). La "s" fina es el diseño original y por debajo de 40 deja de leerse. Header A4 Ø40, mailing 48, firma F2c 48.
14. *(Reemplazada por la 16.)* **Portada con co-branding:** el sello va solo en la fila de logos y el bloque plano queda sin sello. Sin co-branding, va en blanco dentro del bloque.
15. **Cierre con máximo 2 contactos.** Con 3 o 4, se agrega antes una slide M10 de contacto y el cierre queda solo con la frase (ver `10_Estructura_presentacion.md`).
16. **Portada, divisor y cierre tipográficos, sobre base clara y sin bloque plano.**
    - Portada y cierre llevan como único elemento de marca la línea del eje a todo el ancho, al pie: #1E2B35 40% · #6A8DA4 30% · #A9C6DA 30%, alto 8 (4 en A4).
    - El sello va en navy, una vez, arriba a la derecha (o en la fila de co-branding, si la hay).
    - El divisor muestra el número en Display Light #1E2B35. Esta decisión reemplaza a la 14: ya no hay sello blanco en bloque.
17. *(Sin efecto por la 38.)* **Titulares en Light:** Display, H1 y H2 pasan a Light 300 en slides, documentos A4 y posts, como el titular web. Hay dos excepciones: la web publicada no se toca (la "Sección" de 48 sigue en Regular) y los titulares de mailing van en Regular, porque Arial no tiene Light.
18. **Dos tonos:** la parte en #6A8DA4 es siempre una frase completa, nunca una palabra suelta. Si el titular corta línea, corta en el cambio de tono: cada tono empieza en su propia línea. Si una parte no entra en una línea, se acorta el texto o se baja un nivel (H1 → H2).
19. *(Ajustada por la 24.)* **Composición:** no se ancla el contenido al margen inferior. Titular y contenido van como un grupo, separados 64 px (32 en A4), centrado verticalmente en la zona útil. En 5/7, el titular va arriba a todo el ancho y debajo van las dos columnas, alineadas arriba. Reemplaza "se apoyan en la misma línea inferior" (05) y "anclados al margen inferior" (09). La Reserva R-06 pasa a ser el estándar.

20. **Escala de slides (1920):** frase fuerte Display 160, titular H1 120, H2 80 (para lo que no entra en H1), título de tarjeta 44, cuerpo 36 y label 22. Máximo ≈25 palabras de cuerpo por tarjeta. Reemplaza la escala anterior de `04_Tipografia.md` (144 / 96 / 64 / 32 / 28 / 20).
21. *(Colores ajustados por la 39.)* **Color con intención:** en secuencias y conjuntos, la tarjeta por defecto es la rellena en la escala del eje (P4b): #A9C6DA, #6A8DA4 o #1E2B35, con texto #FFFFFF sobre #6A8DA4 (solo a 32 px o más) y sobre #1E2B35.
    - **Secuencias** (pasos, etapas): progresión #A9C6DA → #A9C6DA → #6A8DA4 → #1E2B35; el último paso va en navy.
    - **Conjuntos sin orden:** modo destacado, con todas en #A9C6DA y como máximo una en #1E2B35 si hay una que destacar.
    - La tarjeta blanca con contorno (P4a) queda solo para texto largo.
22. **Como máximo un elemento navy por slide,** siempre con contenido: cifra P6, paso final, CTA, conclusión o modalidad destacada. Nunca decorativo. Si no hay nada que destacar, la slide no lleva navy (ajustada por la 48).
23. *(Sin efecto por la 39.)* **Números ancla:** pasos, modalidades y agenda llevan su número 01–04 en Display Light grande (96 a 160).
24. **Ocupación:** el contenido llena la zona útil (128 a 1016). Las tarjetas se estiran hasta el margen inferior: nada de huecos. El titular va arriba, a 40–48 del contenido. Reemplaza el "grupo centrado" de la 19 en slides con tarjetas; las slides de texto solo (afirmación, divisor) siguen centradas.
25. **Ritmo:** se permiten 1 o 2 slides de afirmación por presentación sobre #1E2B35 a sangre. Llevan la frase en Display, en #FFFFFF + #A9C6DA, y el sello blanco. Puede serlo el cierre.
26. **Header:** vuelve la pill de sección a la izquierda en todas las slides de contenido (P7 completo).
27. **Variedad:** no más de dos slides seguidas con la misma estructura.
28. *(Ajustada por la 39.)* **Celeste solo en secuencias con orden** (pasos, etapas, modalidades numeradas). Los conjuntos sin orden van en tarjetas #FFFFFF sobre la base #F3F5F9, con contorno 1 px #B9C4CE o sin él, con la misma escala grande y como máximo una tarjeta navy de destacado. Ajusta la 21.
29. **Portada sin bloque:** la bajada y el texto van sueltos, sin contenedor (el texto de presentación en 44). La portada no lleva elemento navy y mantiene la línea del eje al pie. Excepción a la 22.
30. **Altura de tarjetas:** la tarjeta se ajusta a su contenido, o se estira con el número o ícono arriba y el texto anclado abajo. Nada de mitades vacías.
31. **Titular en panel navy:** va en H1 120 #FFFFFF y ocupa el bloque.
32. **Header y márgenes:**
    - **Slides:** margen superior = lateral = 64. Pill y sello con top en y=64 y alto 48, en la misma línea; el sello Ø48 toca el margen derecho (x = 1808). El titular empieza en y=160 y la zona útil va de 160 a 1016.
    - **Portada y cierre:** el sello va arriba a la izquierda en (64, 64), Ø96, como primer elemento del bloque (blanco sobre navy).
    - **A4:** margen 56, header en y=56 (sello Ø40), titular en y=120.
    - **Posts:** margen 64, header en y=64 (pill y sello de 56), titular en y=168.
33. **Composiciones de referencia:** modalidades en 2×2 con número ancla, proceso en columnas con progresión y cierre de afirmación sobre navy. Detalle en `10_Estructura_presentacion.md`.
34. **Alineación en filas de tarjetas:** títulos y descripciones alineados entre sí en toda la fila. Con texto arriba, las descripciones empiezan a la misma altura; con texto anclado abajo, los títulos comparten línea de base (ver P4 en `06_Primitivos.md`).

35. **Cristales como elemento distintivo** (25/11/2026). Las placas de vidrio en los colores del eje son el elemento gráfico propio de la marca y reemplazan a los filamentos de la referencia original. Son renders PNG con fondo transparente del grupo de assets Cristales. Un cristal por pieza, como protagonista: en slides solo en portada, afirmación, divisor y cierre; en A4, en portada y one-pager; en mailing, en el hero. La versión `-claro` va sobre fondo claro, con sombra opcional, y la `-navy` sobre #1E2B35. Nunca detrás de texto, gráficos o tarjetas. Se pueden combinar con una forma plana grande del eje detrás. Sin dispositivos (celulares, tablets): OSA es un servicio tech, no una revista. Detalle en `18_Cristales.md`.

## Base visual v3 (25/11/2026)

Cambio de base visual. La web es inspiración, no molde: se aplica a slides, documentos, posts y mails, adaptado a cada medio.

36. **Paleta v3** (reemplazo en todo el sistema, tokens y docs):
    - #304A5B → **#1E2B35** (texto, botón, tarjeta o bloque oscuro, fondo navy a sangre). #304A5B se elimina.
    - #687E8D → **#6A8DA4** como segundo tono del titular (solo ≥24 px). Sobre navy, el segundo tono es **#A9C6DA**.
    - #A5D1ED → **#A9C6DA**. #A5D1ED se elimina.
    - Nuevo **#D9DFE6** (gris azulado, superficie y tarjeta).
    - Nuevo **#3E5262** para texto secundario (bajadas, descripciones, pies).
    - #B7C8D4 → **#B9C4CE** para líneas.
    - #6A8DA4 sigue como nivel intermedio (texto blanco encima solo ≥32 px). Base #F3F5F9 y #FFFFFF, igual.
    - Contrastes recalculados en `03_Color.md`.
37. **Logo:** el sello navy pasa a #1E2B35, que es el color del archivo original. Solo cambia el color: la "s" fina es parte del diseño y no se toca. La versión blanca queda igual. El mínimo sigue en 40 px.
38. **Titulares en Regular:** Display, H1 y H2 van en Inter Regular 400, ya no Light. Deja sin efecto la 17. Tracking: Display −0,05em, H1 −0,04em, H2 −0,03em. Los tamaños por medio no cambian.
39. **Tarjetas:**
    - **Número:** va como label chico ("01", tamaño de label del medio), arriba a la izquierda y alineado al padding. Título y texto, abajo. Se eliminan los números ancla gigantes (deja sin efecto la 23).
    - **Conjuntos sin orden:** ~~tonos distribuidos~~ (reemplazado por la 48: todas del mismo tono).
    - **Secuencias:** progresión #FFFFFF con borde → #D9DFE6 → #A9C6DA → #1E2B35 (la última es el destino).
    - **Alineación:** títulos y descripciones alineados en toda la fila (la 34 sigue).
40. **Proceso:** pills de etapa sobre una línea de 3 px y, debajo, una tarjeta por etapa con borde 1 px #1E2B35. Cada tarjeta lleva título, divisor (opacidad 0,3), texto y un pie en label ("Entregable: …"). La etapa actual lleva pill y tarjeta rellenas en #1E2B35. Detalle en `06_Primitivos.md` (P8).
41. **Degradados solo en líneas:** por ejemplo, la línea del proceso #A9C6DA → #6A8DA4 → #1E2B35. En superficies, tarjetas, botones y fondos siguen prohibidos. Ajusta el principio 2 y la decisión 3 de esta revisión.
42. **Fotos: nunca,** tampoco del equipo.

### Ajustes de alineación y composición (25/11/2026)

43. **Estructura única de tarjeta:**
    - Todas las tarjetas de una fila, y de una misma slide o página, llevan la misma estructura y el mismo alto: número (o ícono) arriba a la izquierda, y título + texto anclados abajo.
    - Los slots de título y de texto se miden con el más largo de toda la slide, así la distancia número–título es la misma en todas.
    - El bloque título + texto nunca supera el 60% del alto de la tarjeta; si no entra, se acorta el texto.
    - Detalle en `06_Primitivos.md` (P4).
44. **Número de tarjeta:** label del medio. Va en 22 en slides 1920, 10 en A4 y 24 en posts, con el mismo borde izquierdo que el título.
45. **Pie "Entregable" (P8):** va siempre en una sola línea, con el mismo arranque en todas las tarjetas.
46. **"Qué podemos mejorar"** deja la banda navy:
    - Titular normal arriba y cuatro tarjetas debajo (los tonos, según la 48: todas iguales).
47. **Portadas A4:** todas llevan cristal, incluida la del informe.

### El color significa algo (25/11/2026)

48. **El color de las tarjetas comunica, no decora.** La escalera blanco → gris → azul → navy no es una fórmula para cualquier grilla.
    - **Secuencia** (método, etapas, proceso): progresión de claro a navy, terminando en navy. **Una sola progresión por documento** (presentación, guía, mail o post). La agenda y el índice no son secuencia: van en un solo tono.
    - **Lista paralela** (problemas, alcance, modalidades): todas las tarjetas del mismo tono, #FFFFFF con borde sobre #F3F5F9, o #D9DFE6 sobre #FFFFFF. Como máximo una en #1E2B35, si es la destacada. Si no hay destacada, todas iguales.
    - **#A9C6DA** queda para datos, chips y progreso. No se usa como relleno de tarjeta en listas.
49. **Cristales recortados por el arranque:** si un cristal sale del borde, el corte cae siempre del lado claro (el arranque de la progresión) y el extremo navy queda entero (refuerza la regla 9 de `18_Cristales.md`). Una idea de crecimiento ("escalar") usa una diagonal que sube de izquierda a derecha.
50. **Número de tarjeta en A4:** 12 (antes 10). Ajusta la 44.
51. **Cristales:** el espejado horizontal está permitido; rotar y deformar, no (regla 6 de `18_Cristales.md`). La portada del informe y el divisor de muestra usan `diagonal-izquierda` espejada.
52. **Grillas de tarjetas:** no más de dos slides seguidas con grilla de tarjetas. A la tercera cambia el formato (lista en filas con ícono o texto + dato), nunca el color (`10_Estructura_presentacion.md`).
53. **Listas en filas:** lo que se repite en todas las filas va una sola vez, como encabezado de columna (label #3E5262), y cada fila arranca en mayúscula. Detalle en `06_Primitivos.md` (P4) y R1 de `10_Estructura_presentacion.md`.

Con la 53 se cierran la base v3 y la presentación comercial.

### Documentos y datos (25/11/2026)

54. **Páginas internas sin vacío:** ninguna página interna de un documento tiene más del 40% vacío, salvo la portada, el índice, el divisor y el cierre. Si lo pasa, se une con la siguiente de la misma sección (`14_Documentos_A4.md`).
55. **Título de gráfico:** va en label suelto alineado a la izquierda del gráfico, sin pill. La unidad va ahí una sola vez (`07_Datos.md`).
56. **Exportación con Inter estática en TrueType** (Light, Regular y Medium), para que los PDF embeban TrueType y no Type 3. Se verifica con `pdffonts`.
57. **Cifras con porcentaje sin espacio** ("23%"), en todo el sistema: piezas, gráficos y documentación.
58. **Pie "Entregable" de P8:** va en dos líneas, con el label "Entregable" y debajo el valor, cada una en una sola línea (`06_Primitivos.md`).

## Pendientes (no hacer ahora)

- **Cristales navy y chips de email** siguen con la paleta anterior (#304A5B, #A5D1ED). Los cristales claros se renovaron el 05/12/2026 (`18_Cristales.md`).

Especificaciones derivadas: `14_Documentos_A4.md`, `15_Mailing.md`, `16_Marketing.md`, `18_Cristales.md`.
