# 04 · Tipografía

Familia: **Inter** (Google Fonts), con pesos 300, 400 y 500. Nunca 600 o más ni bold. En email cae a Arial o Helvetica.

## Slides (px sobre 1920×1080)

Escala v2.1 (decisión 20 de `01_Sistema.md`). La anterior (144 / 96 / 64 / 44 / 32 / 28 / 20) queda reemplazada.

| Estilo | Tamaño / interlineado / peso / tracking | Notas |
|---|---|---|
| Display | 160 / 1.0 / Regular / −5% | Frase fuerte, slides de afirmación |
| H1 | 120 / 1.05 / Regular / −4% | Estándar de toda slide de contenido (≈30 caracteres por línea) |
| H2 | 80 / 1.1 / Regular / −3% | Solo si el contenido no entra con H1 (por ejemplo, titular dentro de un panel) |
| Título de tarjeta | 44 / 1.2 / Regular / −1% | También el mínimo del segundo tono en slides |
| Cuerpo | 36 / 1.4 / Regular / 0 | Máximo ≈25 palabras por tarjeta |
| Label | 22 / 1.2 / Medium / +8%, MAYÚS | Pill de sección |
| Dato de eje | 18 / Regular, sin mayúsculas | Ejes, leyendas, descriptores de tabla |
| Cifra | 160 / 1.0 / Light / −4%, tabular | Serie 96; en gráficos 64, 32 o 96 |

## Web (1440)

| Estilo | Valores |
|---|---|
| Titular | 72 Light · −0,025em · 1,05 |
| Sección | 48 Regular · −0,025em · 1,1 |
| Frase destacada | 32 Light · −0,021em · 1,2 |
| Título de tarjeta | 20 Medium · −0,02em · 1,3 |
| Bajada | 17 Regular · −0,013em · 1,5 |
| Cuerpo en tarjeta | 15 Regular · −0,01em · 1,5 |
| Etiqueta | 12 Medium · 0,08em · 1,4 · MAYÚS |

Todo el texto va en #1E2B35; #6A8DA4 solo en la segunda parte de titulares. **La web publicada no se toca:** la regla de titulares de las decisiones 17 y 38 de `01_Sistema.md` no se le aplica, y la sección de 48 sigue en Regular. La medida de línea del cuerpo va de 45 a 75 caracteres.

## Email

| Elemento | Valores |
|---|---|
| Nombre | 24 Light, en dos tonos (nombre y apellido: es un nombre, no un titular) |
| Cargo | Pill de 10 Medium, MAYÚS, tracking 0,08em |
| Datos | 13 Regular, #1E2B35 |

## Titular en dos tonos (P1)

- **Color (paleta v3):** idea en #1E2B35 y matiz en #6A8DA4 sobre claro; sobre #1E2B35, #FFFFFF + #A9C6DA. Nunca sobre #D9DFE6 ni #A9C6DA. El texto secundario (bajadas, descripciones, pies) va en #3E5262.

- Primera parte en #1E2B35 (la idea) y segunda en #6A8DA4 (el matiz).
- **El matiz es una frase completa, nunca una palabra suelta.**
- **Si el titular corta línea, corta en el cambio de tono:** cada tono empieza en su propia línea, sin compartir renglón. Si una parte no entra en una línea, se acorta el texto o se baja un nivel (H1 → H2).
- **Mínimo de 24 px en cualquier medio**; en slides, desde H3 44.
- **Titulares en Regular 400** (decisión 38, base v3) en slides, A4 y posts: Display con tracking −0,05em, H1 con −0,04em y H2 con −0,03em. Los tamaños por medio no cambian. Las cifras siguen en Light.
- **Número de tarjeta:** label del medio ("01"): 22 en slides 1920, 24 en posts, 12 en A4 (11 en mail). Mismo borde izquierdo que el título. No va como número ancla gigante.
- **Excepciones:** en la web publicada no cambia nada (titular 72 Light, sección 48 Regular). En email (Arial) los titulares van en Regular, porque Arial no tiene Light.
- Un titular por slide o página.
- El separador "·" nunca queda al principio ni al final de una línea.
- Sobre #1E2B35: primera parte #FFFFFF y segunda #A9C6DA.
- No usar en cuerpo, tarjetas ni labels; nunca con tres tonos ni cortando una palabra.

## Énfasis

Solo con Medium, como máximo uno por párrafo. Sin bold, cursiva, justificado ni emoji.
