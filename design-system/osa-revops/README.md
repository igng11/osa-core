# OSA RevOps

Sistema visual de OSA RevOps, guía v2 con la ampliación v2.1 (24/11/2026). Sirve para generar, en este orden de prioridad:

1. Presentaciones y propuestas comerciales (slides de 1920×1080).
2. Documentos A4.
3. Firmas de email y mailings.
4. Piezas de marketing.

La web ya está hecha y es secundaria.

**Fuente de verdad:** `01_Sistema.md` manda sobre todo lo demás. Los archivos 02 a 13 detallan cada parte del sistema de slides, web y firmas; 14 a 17 especifican documentos, mailing, marketing y la publicación de imágenes de email. No se reinterpretan decisiones cerradas: si algo falta o choca, se pregunta antes de inventar.

## Cómo usar este sistema

- **Antes de armar una pieza,** leé `01_Sistema.md` y la sección de su medio:

  | Medio | Secciones |
  |---|---|
  | Slides | 06 a 10 y 13 |
  | A4 | 14 |
  | Mailing | 15 y 17 |
  | Firmas | 12 |
  | Posts y banners | 16 |

- **Valores:** los tomás de `tokens.json`. Colores: `navy`, `eje-2`, `celeste`, `blanco`, `base`, `texto-2`, `linea`. Estilos de texto por medio: `slides-*`, `a4-*`, `post-*`, `web-*`, `mail-*`, `firma-*`. Medidas en `lienzo-*`.
- **Sello e íconos:** salen de los assets **Logo** e **Iconos**. Nunca se redibujan ni se usan íconos de librerías.
- **Muestras de referencia,** una por formato:
  - Slides: `components/SlidePortada`, `SlideAgenda`, `SlideDivisor`, `SlideContenido`, `SlideCierre` y `SlideProceso` (P8).
  - Documentos: `PortadaA4`, `ContenidoA4` y `OnePagerA4`.
  - Email: `Firmas` (con botón de copiar) y `Newsletter`.
  - Marketing: `PostCuadrado` y `PostVertical`.

  Sus exportaciones completas (ancho y alto fijos, tipografía e imágenes embebidas) están en `exports/`.

## Principios

1. **Base siempre clara:** `base` (#F3F5F9) o `blanco` (#FFFFFF). Nunca oscuro a sangre, salvo la Reserva pedida por código.
2. **Color plano, siempre.** Todo relleno es un punto del eje #1E2B35 → #6A8DA4 → #A9C6DA → #FFFFFF. Sin degradados ni brillos.
3. **Nada reiterado:** cada dato aparece una sola vez por pieza (logo, web, unidad, nombre de sección).
4. **El logo es el sello circular,** siempre con el círculo y una vez por pieza. Una slide, una página A4, un post o un mail cuentan como pieza.
5. **Contraste con tamaño y tono, no con peso.** Inter 300/400/500, nunca bold. Medium solo en labels y en el término destacado.
6. **Titular en dos tonos:** la idea en `navy` y el matiz en `texto-2`, solo a 24 px o más. Sobre navy: #FFFFFF + #A9C6DA.
   - El matiz es una frase completa, nunca una palabra suelta, y empieza en su propia línea.
   - Display, H1 y H2 van en Regular, con tracking −0,05 / −0,04 / −0,03em.
7. **Solo primitivos:** sin fotos, avatares, raster decorativo, 3D ni librerías de íconos.
8. **Todo visible,** sin letra chica más chica que el cuerpo (salvo labels y datos de eje).
9. **Accesible:** 4,5:1 para texto normal; 3:1 para texto de 24 px o más, nodos y líneas.
10. **Composición:** titular y contenido forman un grupo, separados 64 px (32 en A4), centrado verticalmente en la zona útil. Nada se ancla al margen inferior.
11. **Portada, divisor y cierre** son tipográficos, sobre base clara, sin bloque plano. Portada y cierre llevan la línea del eje al pie.

## Color (paleta v3)

| Token | Valor | Rol |
|---|---|---|
| `navy` | #1E2B35 | Texto, botón, tarjeta o bloque oscuro, fondo navy a sangre, destino de las secuencias |
| `texto-secundario` | #3E5262 | Bajadas, descripciones, pies |
| `eje-2` | #6A8DA4 | Segundo tono del titular (≥24 px) y nivel intermedio en series; #FFFFFF encima solo a ≥32 px |
| `celeste` | #A9C6DA | Tarjetas de secuencias, estados chicos; segundo tono del titular sobre navy |
| `superficie` | #D9DFE6 | Superficie y tarjeta gris azulada |
| `blanco` | #FFFFFF | Superficies; en tarjetas, con borde `linea` |
| `base` | #F3F5F9 | Fondo |
| `linea` | #B9C4CE | Líneas y contornos de 1 px |

- **Secuencias:** #FFFFFF con borde → #D9DFE6 → #A9C6DA → #1E2B35.
- **Listas paralelas:** todas del mismo tono; como máximo una navy si es la destacada. #A9C6DA no rellena listas (decisión 48).
- **Una sola progresión por documento.**
- **Degradados:** solo en líneas.
- **Contrastes:** en `03_Color.md`.
- **Pendiente:** los chips de email y los cristales navy siguen en la paleta anterior (los cristales claros se renovaron el 05/12/2026).

## Logo

El sello navy es el canónico: va sobre `blanco` y `base`. El blanco va solo sobre `navy`. Mínimo 40 px, con resguardo de 1/4 del diámetro.

| Medio | Tamaño |
|---|---|
| Slides | Header P7 |
| A4 | Ø40 en el header y en la portada |
| Posts | Ø64 |
| Mailing | 48 |
| Firmas | 56 o 48 |

Nunca sin círculo, recoloreado ni con efectos. Detalle en `02_Logo.md`.

## Tipografía por medio

| Medio | Titular | Cuerpo | Label | Familia |
|---|---|---|---|---|
| Slides 1920 | H1 96 | 28 | 20 | Inter |
| A4 794×1123 | H1 48 | 14 | 10 (#1E2B35) | Inter |
| Posts 1200 | H1 96 | 32 | 24 | Inter |
| Web 1440 | 72 Light | 15 | 12 | Inter |
| Mailing 600 | 32 | 16 | 11 | Arial/Helvetica |
| Firma 480 | Nombre 24 | Datos 13 | Pill 10 | Arial/Helvetica |

## Layout y material

| Medio | Lienzo | Margen | Grilla | Header |
|---|---|---|---|---|
| Slides | 1920×1080 | 64 | 12 col, gutter 24 | P7 de 96, contenido desde 128 |
| A4 | 794×1123 | 56 (excepción validada) | 12 col de ≈45,8, gutter 12 | P7 de 96 |
| Posts | 1200×1200 o 1200×1500 | 64 | 12 col, gutter 24 | P7 de 96 |
| Mailing | 600 | 40 | 520 útil | Pill + sello |

- **Radios:** dependen del tamaño, no del tipo de elemento (tokens `slides-*`, `web-*`, `a4-*`, `pill`, `circulo`).
- **Líneas:** 1 px `linea` en contornos; 1 px `navy` en lo activo. Sin punteadas.
- **Sombra:** solo en la nav web con scroll.

## Iconografía

26 íconos propios en el asset **Iconos**:

- Construcción: área de 48 con zona viva de 40 y trazo de 2 px fijo a cualquier tamaño (en el viewBox de 48, el stroke es 96 ÷ tamaño), con terminaciones redondeadas. Sin rellenos ni flechas.
- Color: `navy` sobre claro y #FFFFFF sobre navy.
- Uso: solo en M2, M4 y M10 (y en sus equivalentes de A4 y mail). Uno por bloque; todos o ninguno en una fila.
- Chips: círculo plano `celeste` o `blanco` con el ícono a la mitad del diámetro.

## Prohibido en todo el sistema

- Degradados, brillos y sombras (salvo la nav web).
- Logo sin círculo, recoloreado o repetido.
- Datos reiterados.
- Bold, cursiva, justificado y emoji.
- Fotos, avatares y retratos.
- Punteadas, flechas, tortas llenas, 3D y áreas rellenas.
- `celeste` como texto sobre claro; `texto-2` por debajo de 24 px; `texto-2` o `linea` como relleno.
- Unidad dentro de la cifra.
- Formato de cifras: coma decimal, punto de miles, y % y × pegados.

## Datos de ejemplo

Los nombres, mails, teléfonos, clientes y cifras de las muestras son ficticios: solo muestran el formato.
