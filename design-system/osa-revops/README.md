# OSA RevOps

Sistema visual de OSA RevOps. Sirve para generar, en este orden de prioridad:

1. Presentaciones y propuestas comerciales (slides de 1920×1080).
2. Documentos A4.
3. Firmas de email y mailings.
4. Piezas de marketing (posts, banners, imagen para compartir).

La web ya está hecha y es secundaria.

## Cómo usar este sistema

- **Primero `01_Sistema.md`.** Tiene las reglas que mandan sobre todo lo demás. Después, la sección del medio:

  | Medio | Secciones |
  |---|---|
  | Slides | 04 a 10 y 13 |
  | A4 | 14 |
  | Mailing | 15 y 17 |
  | Firmas | 12 |
  | Posts, banners e imagen para compartir | 16 |
  | Cristales | 18 |

- **Valores:** salen de `tokens.json`. Colores: `navy`, `texto-secundario`, `eje-2`, `celeste`, `superficie`, `blanco`, `base`, `linea`. Estilos de texto por medio: `slides-*`, `a4-*`, `post-*`, `web-*`, `mail-*`, `firma-*`. Medidas en `lienzo-*`, `sello-*` y las familias de espaciado y radio.
- **Assets:** el sello en **Logo**, los 26 íconos en **Iconos**, los cristales en **Cristales**, los chips de email en **Email**, la imagen para compartir en **Web** y los renders de referencia en **Muestras**. Nunca se redibujan ni se usan íconos de librerías.
- **Muestras de referencia,** una por formato:
  - Slides: `components/SlidePortada`, `SlideAgenda`, `SlideDivisor`, `SlideContenido`, `SlideCierre` y `SlideProceso`.
  - Documentos: `PortadaA4`, `ContenidoA4` y `OnePagerA4`.
  - Email: `Firmas` (con botón de copiar) y `Newsletter`.
  - Marketing: `PostCuadrado` y `PostVertical`.
  - Sus exportaciones completas (ancho y alto fijos, tipografía e imágenes embebidas) están en `exports/`, junto con el informe largo, el mail y el post de seguimiento, los banners y los diagramas.
- **Si algo falta o choca,** se pregunta antes de inventar. Los datos que falten van como "[dato]".
- `archived/` guarda el historial y versiones anteriores. No es parte de las reglas: no se lee para armar piezas.
- **Rutas:** las de este paquete son relativas a la carpeta `project/` del sistema. En una copia exportada, esa carpeta es la raíz.

## Lo esencial

- **Base clara** (#F3F5F9 o #FFFFFF); navy a sangre solo en afirmaciones, piezas navy de marketing y la Reserva.
- **Color plano en superficies;** degradados solo en líneas.
- **Nada reiterado:** cada dato una vez por pieza, sello incluido.
- **Inter** Regular en titulares y cuerpo, Light en cifras, Medium en labels. Nunca bold.
- **Titular en dos tonos:** #1E2B35 + #6A8DA4 (sobre navy, #FFFFFF + #A9C6DA). Si corta línea, corta en el cambio de tono.
- **El color significa algo:** una sola progresión por documento, listas paralelas en un tono, como máximo un navy por pieza y siempre con contenido.
- **Sin fotos.** Solo primitivos y cristales.

## Color

| Token | Valor | Rol |
|---|---|---|
| `navy` | #1E2B35 | Texto, botón, tarjeta o bloque oscuro, fondo navy a sangre, destino de las secuencias |
| `texto-secundario` | #3E5262 | Bajadas, descripciones, pies |
| `eje-2` | #6A8DA4 | Segundo tono del titular (≥24 px) y nivel intermedio en series |
| `celeste` | #A9C6DA | Datos, chips, progreso y estados; segundo tono sobre navy |
| `superficie` | #D9DFE6 | Superficie y tarjeta gris azulada |
| `blanco` | #FFFFFF | Superficies y tarjetas |
| `base` | #F3F5F9 | Fondo |
| `linea` | #B9C4CE | Líneas y contornos de 1 px |

Reglas de uso y contrastes en `03_Color.md`.

## Tipografía por medio

| Medio | Display | Titular | Cuerpo | Label | Familia |
|---|---|---|---|---|---|
| Slides 1920 | 160 | H1 120 | 36 | 22 | Inter |
| A4 794×1123 | 72 | H1 48 | 14 | 10 (#1E2B35) | Inter |
| Posts | 144 | H1 96 | 32 | 24 | Inter |
| Web 1440 | — | 72 Light | 15 | 12 | Inter |
| Mailing 600 | 40 | 32 | 16 | 11 | Arial/Helvetica |
| Firma 480 | — | Nombre 24 Light | Datos 13 | Pill 10 | Arial/Helvetica |

Detalle en `04_Tipografia.md` y en la sección de cada medio.

## Layout

| Medio | Lienzo | Margen | Grilla | Header |
|---|---|---|---|---|
| Slides | 1920×1080 | 64 | 12 col, gutter 24 | Pill y sello Ø48 con top en 64; titular en 160 |
| A4 | 794×1123 | 56 | 12 col de ≈45,8, gutter 12 | Pill de 24 y sello Ø40 en 56; titular en 120 |
| Posts | 1200×1200, 1200×1500 (y 1080) | 64 | 12 col, gutter 24 | Pill de 56 y sello Ø56 con top en 64; zona útil desde 168 |
| Mailing | 600 | 40 (24 en celular) | 520 útil | Pill y sello a 48 |

## Logo

El sello navy va sobre claro y el blanco sobre navy. Mínimo 40 px, con resguardo de 1/4 del diámetro, una vez por pieza. Tamaños por medio en `02_Logo.md`.

## Pendientes

Los cristales se van a re-renderizar a 2000–2400 px, y la versión navy del celeste suelto es un render anterior (`18_Cristales.md`).

## Datos de ejemplo

Los nombres, mails, teléfonos, clientes y cifras de las muestras son ficticios: solo muestran el formato.
