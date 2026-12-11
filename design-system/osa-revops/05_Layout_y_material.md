# 05 · Layout y material

## Grilla de slides (1920×1080)

- **Márgenes:** superior = lateral = inferior = 64.
- **Header P7:** pill y sello con top en y=64 y alto 48, en la misma línea. El sello Ø48 toca el margen derecho (x = 1808).
- **Titular:** empieza en y=160, 48 debajo del header. Zona útil de 160 a 1016.
- 12 columnas de ≈127, con gutter de 24 y ancho útil de 1792.
- Divisiones habituales: 5/7, 4×3 y 6/6.
- **Composición 5/7:** titular arriba, a todo el ancho; debajo, a 48, descriptor en 5 columnas a la izquierda y bloque en 7 a la derecha, alineados arriba.
- **Llenado:** el contenido llena la zona útil. Las tarjetas se estiran hasta 1016 con el texto anclado abajo, o se ajustan a su contenido. Los diagramas se centran en el alto libre debajo del titular. Reglas en `01_Sistema.md` (Composición).
- El titular va siempre alineado a la izquierda, en su lugar fijo.

Otros medios: A4 en `14_Documentos_A4.md`, posts en `16_Marketing.md`, mailing en `15_Mailing.md`.

## Web

Lienzo de 1440 con contenedor de 1200 (padding lateral de 120).

## Espaciado

Base 8 (en A4, base 4). Gutter 24, padding de tarjeta 40 y margen de slide 64 (en 1920).

## Radios (dependen del tamaño, no del tipo de elemento)

| | Panel | Bloque o tarjeta | Interno | Pill | Círculo |
|---|---|---|---|---|---|
| Slides 1920 | 32 | 24 (lado corto ≥96) | 8 (<96) | 999 | 50% |
| A4 | 16 | 12 (lado corto ≥48) | 4 (<48) | 999 | 50% |
| Web 1440 | 24 | 16 | 6 | 999 | 50% |

- **Anidado:** se usa el radio inmediato menor, con una separación igual a la diferencia. Ejemplo web: tarjeta 16, margen 10 → imagen interna con radio 6.
- **Barras de gráfico:** radio solo arriba, con la base recta sobre el eje.

## Líneas

- 1 px #B9C4CE: contornos, divisores, grilla de gráfico.
- 1 px #1E2B35: pill de sección, contenedor de tabla, conector activo.
- 2 px #1E2B35: la línea de dato en gráficos de línea.
- 3 px: la línea del conector con pills y los conectores de diagramas (`09_Iconos_y_diagramas.md`).
- Punteadas solo en diagramas y en la proyección de un gráfico de tendencia.

## Elevación

`0 1px 2px rgba(30,43,53,.06), 0 6px 16px rgba(30,43,53,.10)`. **Solo en la nav web con scroll.** Ningún otro elemento lleva sombra.

## Botones (planos en todos los medios, sin brillo)

| Medio | Principal | Secundario |
|---|---|---|
| Slides | #1E2B35, pill, texto #FFFFFF | Contorno 1 px #1E2B35 |
| Web | #1E2B35, alto 48, texto 17, hover #2C3D4A | Contorno 1 px #1E2B35; hover con relleno #FFFFFF |
| Email | Celda #1E2B35, pill, texto #FFFFFF (13 en firmas, 15 en mailing) | — |
