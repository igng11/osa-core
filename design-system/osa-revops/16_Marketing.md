# 16 · Piezas de marketing

Posts de LinkedIn, banners y portadas de documento.

## Posts de LinkedIn · 1200×1200 y 1200×1500

En el feed se ven a un 30% de su tamaño, así que usan la **escala de slides 1:1** y suben el cuerpo y el label.

| Estilo | Valores |
|---|---|
| Display | 144 / Regular / −5% (portada de carrusel) |
| H1 | 96 / 1.05 / Regular / −4%, en dos tonos, cada tono en su línea. Uno por post |
| H3 | 44 / 1.15 (títulos de fila o de tarjeta) |
| Cuerpo | **32** / 1.4. Máximo ≈40 palabras por post |
| Label | **24**, Medium, MAYÚS, +8% |
| Cifra | 160 Light (serie 96) |

- **Fondo #F3F5F9.** Margen de 64; ancho útil de 1072 en 12 columnas de ≈67 con gutter de 24.
- **Header P7:** margen superior = lateral = 64. Pill de sección de alto 56 (label 24) a la izquierda y sello navy Ø56 a la derecha, tocando el margen (x = 1080), ambos con top en y=64. El titular empieza en y=168.
- **Sin label de sección cuando hay pills:** si el contenido del post usa pills, el header lleva solo el logo, sin pill de sección.
- **Pills sobre conector (problemas, etapas):** es el conector de P5 en `06_Primitivos.md`, siempre horizontal.
  - **Línea:** una sola línea de 3 px, desde el margen izquierdo hasta el borde derecho (sale por el borde), con el degradé de izquierda a derecha.
  - **Pills:** las tres en secuencia, en una fila, centradas en la línea. La primera va en el margen izquierdo, la última termina en el margen derecho y el aire entre ellas es igual.
  - **Texto de las pills:** en alta y baja, en 28 Regular (más grande que el label), con alto 56. Si no entran en una fila, se acortan los textos.
  - **Última pill:** es la destacada y va en el extremo oscuro del degradé: #1E2B35 sobre claro, #FFFFFF sobre navy. Es el único elemento navy de la pieza clara.
- **Titular de post:** puede crecer hasta ocupar el ancho útil, en dos líneas (124 en 1080). La frase de cierre va en H3 44 y en el color de texto principal (#1E2B35, o #FFFFFF sobre navy): es el mensaje, no una nota.
- **Vertical (1080×1350):** arriba es igual a la cuadrada: header, titular y fila de pills a la misma altura.
  - **Frase:** en 8 columnas (3 líneas), abajo a la izquierda, con la última línea en el margen inferior de 64.
  - **Cristal:** entra desde la esquina inferior derecha y sale por abajo y por la derecha. Arranca debajo de la fila de pills, con 64 de aire como mínimo. Se escala de forma uniforme, sin estirar, hasta salir por el borde inferior (aunque así salga más por la derecha), sin pasar la escala 1× del archivo. Deja al menos 64 de aire con la frase.
  - **Huecos:** nunca queda un hueco de más de 2 veces el espacio entre titular y pills (128).
- **Cristal con pill navy:** si la pill final es navy, el cristal no lleva placa navy protagonista: va el celeste suelto. Se ubica debajo de la línea, a la derecha de la frase de cierre, sin tocar la línea y con al menos 64 de aire. La diagonal de progresión queda para portadas.
- **Bloque plano #1E2B35:** como máximo uno, de hasta 1/3, con radio 32. Hasta 400 de alto en el 1200×1200 y hasta 500 en el 1200×1500.
- Titular y contenido van como un grupo, separados 64 px, centrado verticalmente en la zona útil (de 168 al margen inferior). Nada se ancla abajo.

| Tipo | Construcción |
|---|---|
| Cifra | H1 en dos tonos + cuerpo + bloque #1E2B35 con la cifra 160 en #A9C6DA y el descriptor 32 en #FFFFFF |
| Afirmación | H1 en dos tonos + bloque #1E2B35 con chips #FFFFFF unidos por P5 blanco |
| Pasos | H1 + tarjetas en secuencia #FFFFFF con borde → #D9DFE6 → #A9C6DA → #1E2B35, número en label 24, título 44 y cuerpo 32 (#3E5262) |
| Gráfico | G2 o G3 con la unidad en el título del gráfico, en label suelto |
| Carrusel | Serie de 1200×1500 exportada a PDF: portada (Display) → contenido → cierre. El web va solo en el cierre, sin "Gracias" |

## Banners de LinkedIn (cerrados, 25/11/2026)

Dos banners, solo en navy (#1E2B35): perfil personal (1584×396, genérico para todo el equipo) y página de empresa (1128×191). Muestras: `exports/banner-perfil-navy-final.html` y `exports/banner-empresa-navy-final.html`.

- **Línea estructural:** una línea horizontal de 3 px, de borde a borde, con el degradé sobre navy (#6A8DA4 → #A9C6DA → #FFFFFF, de izquierda a derecha). Va 12 debajo del texto. Une el lado izquierdo, que tapa la foto o el logo, con el resto, para que el banner no se vea vacío ni corrido.
- **Texto:** el titular existente en dos tonos (#FFFFFF + #A9C6DA), Regular, tracking −0,03em, interlineado 1,1, apoyado sobre la línea. Va dentro de la zona segura y a 64 o más de la zona tapada. El grupo de texto y línea va centrado en vertical.
- **Sin logo, sin sello y sin bloque:** LinkedIn ya muestra la foto o el logo al lado.
- **Cristal:** solo si entra dentro del recorte móvil, completo (sin cortarse contra los bordes) y con 64 de aire con el texto. En estos dos formatos no entra, así que van sin cristal: texto y línea alcanzan.

| Banner | Lienzo | Titular | Zona tapada (escritorio) | Recorte móvil | Texto |
|---|---|---|---|---|---|
| Perfil personal | 1584×396 | 56 | Foto: círculo ≈ x 56–360, y 212 al pie | Centro de 1128 (x 228–1356) | Desde x = 424, a 90 de la foto. Termina a 14 del recorte |
| Página de empresa | 1128×191 | 40 | Logo: ≈ x 34–213, y 100 al pie | Centro ≈80% (x 114–1014) | Desde x = 277, a 64 del logo. Termina a 81 del recorte |

- **Medida de empresa:** LinkedIn hoy recomienda 1512×256 para la portada de página, con la misma proporción. El 1128×191 se sube igual, pero puede verse algo más blando. Si hace falta, se exporta la misma pieza ×1,34.
- **Zonas seguras:** LinkedIn no publica zonas en píxeles. Las zonas son medidas sobre páginas reales y se confirman con la vista previa antes de publicar.

## Imagen para compartir · share J2 y J1 (07/12/2026)

Es la imagen que aparece cuando se comparte el link de la web (WhatsApp, redes, mensajería): la `og:image` del sitio. Hay dos versiones, en el grupo de assets **Web**, con el mismo texto y la misma composición; cambia solo el cristal:

- **J2 (principal):** `OSA-share-J2-1200x630.png`. Es la que se usa y también la portada del sistema.
- **J1 (segunda opción):** `OSA-share-J1-1200x630.png`.

- **Lienzo:** 1200×630, fondo #1E2B35.
- **Mitad izquierda, texto:** margen de 64 a la izquierda, 56 arriba y 64 abajo.
  - **Arriba:** sello circular de 72 (versión con círculo blanco) y, a su derecha y centrado con él, el label "REVENUE OPERATIONS" en mayúsculas, #FFFFFF.
  - **Titular:** en dos tonos y en tres líneas, cada tono en su línea: "Toda tu operación / comercial." en #FFFFFF y "Un solo sistema." en #A9C6DA. Con el peso de los titulares del sistema, ≈56 y un paso de línea de 60, apoyado en la parte baja del lienzo.
  - **Pie:** label en mayúsculas, #FFFFFF, con los cuatro frentes separados por punto medio: "CRM · PROCESOS · DATOS · AUTOMATIZACIÓN".
- **Mitad derecha, cristal:** primer plano de un cristal del set nuevo, ampliado y recortado por los bordes derecho, superior e inferior. En J2 es el `abanico`; en J1, el `2x2`. Se funde hacia la izquierda con el fondo navy: detrás del texto queda solo como un velo apenas más claro que el fondo, sin bordes ni brillos que compitan con las letras.
- **Zona segura:** WhatsApp y algunas redes muestran la imagen recortada al centro o en cuadrado. Lo esencial (sello, titular y pie) queda en la mitad izquierda, y nada importante se apoya contra los bordes.
- **Sin repetir datos:** no lleva URL, mail ni botón; el link ya va junto a la vista previa.
- **Exportación:** PNG o JPG de 1200×630, menos de 1 MB para que lo levanten todas las plataformas.

## Portada de documento

Es la misma pieza que la portada A4 de `14_Documentos_A4.md`: una sola definición para documentos y marketing.

Muestras: `components/PostCuadrado` y `components/PostVertical`. Post de pills sobre conector ("¿Dónde se pierde el seguimiento?", 1080×1080 y 1080×1350, en claro y sobre navy): `exports/post-seguimiento-*.html` y las imágenes en el grupo Muestras.

## Base v3

Paleta v3, titulares en Regular, tarjetas con número en label y sin fotos (decisiones 36 a 42 de `01_Sistema.md`). Los cristales siguen con la paleta anterior hasta que se rehagan (pendiente).
