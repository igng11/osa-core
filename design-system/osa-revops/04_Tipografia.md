# 04 · Tipografía

Familia: **Inter**, en pesos 300 (Light), 400 (Regular) y 500 (Medium). Nunca 600 o más ni bold. En email va Arial o Helvetica.

- **Regular:** Display, H1, H2, títulos y cuerpo.
- **Light:** solo cifras.
- **Medium:** labels y el término destacado de un párrafo.

Escalas de otros medios: A4 en `14_Documentos_A4.md`, mailing en `15_Mailing.md`, posts en `16_Marketing.md`. Todas están en `tokens.json`.

## Slides (px sobre 1920×1080)

| Estilo | Tamaño / interlineado / peso / tracking | Notas |
|---|---|---|
| Display | 160 / 1.0 / Regular / −3% | Frase fuerte, slides de afirmación, título de portada, número del divisor |
| H1 | 120 / 1.05 / Regular / −2,5% | Estándar de toda slide de contenido (≈30 caracteres por línea) |
| H2 | 80 / 1.1 / Regular / −2,2% | Solo si el contenido no entra con H1 |
| Título de tarjeta (H3) | 44 / 1.2 / Regular / −1% | También el mínimo del segundo tono en slides |
| Cuerpo | 36 / 1.4 / Regular / 0 | Máximo ≈25 palabras por tarjeta; ≈12 en filas de 4 tarjetas |
| Label | 22 / 1.2 / Medium / +8%, MAYÚS | Pills, número de tarjeta, encabezados de columna, título de gráfico |
| Dato de eje | 18 / Regular, sin mayúsculas | Ejes, leyendas, descriptores de tabla |
| Cifra | 160 / 1.0 / Light / −4%, tabular | Serie 96; en gráficos 64, 32 o 96 |

## Web (1440)

La web publicada no se toca: conserva su propia escala.

| Estilo | Valores |
|---|---|
| Titular | 72 Light · −0,025em · 1,05 |
| Sección | 48 Regular · −0,025em · 1,1 |
| Frase destacada | 32 Light · −0,021em · 1,2 |
| Título de tarjeta | 20 Medium · −0,02em · 1,3 |
| Bajada | 17 Regular · −0,013em · 1,5 |
| Cuerpo en tarjeta | 15 Regular · −0,01em · 1,5 |
| Etiqueta | 12 Medium · 0,08em · 1,4 · MAYÚS |

Todo el texto va en #1E2B35; #6A8DA4 solo en la segunda parte de titulares. La medida de línea del cuerpo va de 45 a 75 caracteres.

## Firmas de email

| Elemento | Valores |
|---|---|
| Nombre | 24 Light, en dos tonos (nombre y apellido: es un nombre, no un titular) |
| Cargo | Pill de 10 Medium, MAYÚS, tracking 0,08em |
| Datos | 13 Regular, #1E2B35 |

## Titular en dos tonos (P1)

- **Color:** idea en #1E2B35 y matiz en #6A8DA4 sobre claro; sobre #1E2B35, #FFFFFF + #A9C6DA. Nunca sobre #D9DFE6 ni #A9C6DA.
- **El matiz es una frase completa, nunca una palabra suelta.**
- **Si el titular entra en una línea, los dos tonos van juntos. Si corta línea, corta en el cambio de tono:** cada tono empieza en su propia línea, sin compartir renglón. Si una parte no entra en una línea, se acorta el texto o se baja un nivel (H1 → H2). Si aun así un tono necesita dos líneas, los cortes se eligen a mano para que no queden palabras sueltas.
- **Mínimo de 24 px en cualquier medio**; en slides, desde el título de tarjeta (44).
- **Tracking:** Display −0,03em, H1 −0,025em y H2 −0,022em, en slides, A4 y posts. Es el rango óptico de Inter Regular en tamaños grandes; más apretado se ve comprimido.
- Un titular por slide o página.
- El separador "·" nunca queda al principio ni al final de una línea.
- No se usa en cuerpo, tarjetas ni labels; nunca con tres tonos ni cortando una palabra.
- **Excepciones:** la web publicada conserva su escala (titular 72 Light). En email (Arial), los titulares van en Regular, porque Arial no tiene Light.

## Número de tarjeta

Va en el label del medio ("01"): 22 en slides, 24 en posts, 12 en A4 y 11 en mail. Arriba a la izquierda, con el mismo borde izquierdo que el título. Nunca como número gigante.

## Énfasis

Solo con Medium, como máximo uno por párrafo. Sin bold, cursiva, justificado ni emoji.

## Exportación

Para PDF, Inter **estática en TrueType** (Light, Regular y Medium), nunca la variable ni woff2 CFF, para que el PDF embeba TrueType y no Type 3. Se verifica con `pdffonts`. El PPTX sigue las reglas de `10_Estructura_presentacion.md`.
