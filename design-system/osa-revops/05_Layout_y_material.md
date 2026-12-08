# 05 · Layout y material

## Grilla de slides (1920×1080)

- Márgenes laterales de 64 e inferior de 64.
- **Márgenes:** superior = lateral = inferior = 64.
- **Header P7:** pill y sello con top en y=64 y alto 48, en la misma línea. El sello Ø48 toca el margen derecho (x = 1808).
- **Titular:** empieza en y=160, 48 debajo del header. Zona útil de 160 a 1016.
- **A4:** margen 56, header en y=56 (sello Ø40, pill de 24 centrada en la misma línea), titular en y=120.
- **Posts:** margen 64, header en y=64 (pill y sello de 56), titular en y=168.
- 12 columnas de ≈127, con gutter de 24 y ancho útil de 1792.
- Divisiones habituales: 5/7, 4×3 y 6/6.
- **Composición 5/7:** titular arriba, a todo el ancho; debajo, a 64 px, descriptor en 5 columnas a la izquierda y bloque en 7 a la derecha, alineados arriba. El contenido llena la zona útil (160 a 1016): las tarjetas se estiran hasta el margen inferior con el texto anclado abajo, o se ajustan a su contenido (decisiones 24 y 30 de `01_Sistema.md`).
- **Composición centrada:** titular centrado y contenido a todo el ancho. Se usa en M2 de 3 o 4 columnas, M8, D2, D3, G6 y G7.

## Web

Lienzo de 1440 con contenedor de 1200 (padding lateral de 120).

## Espaciado

Base 8. Gutter 24, padding de tarjeta 40, margen de slide 64 y aire de titular 160 (en 1920).

## Radios (dependen del tamaño, no del tipo de elemento)

| | Panel | Bloque o tarjeta (lado corto ≥96) | Interno (<96) | Pill | Círculo |
|---|---|---|---|---|---|
| Slides 1920 | 32 | 24 | 8 | 999 | 50% |
| Web 1440 | 24 | 16 | 6 | 999 | 50% |

- **Anidado:** se usa el radio inmediato menor, con una separación igual a la diferencia. Ejemplo web: tarjeta 16, margen 10 → imagen interna con radio 6.
- **Barras de gráfico:** radio solo arriba, con la base recta sobre el eje.

## Líneas

- 1 px #B9C4CE: contornos, divisores, grilla de gráfico.
- 1 px #1E2B35: pill de sección, contenedor de tabla, conector activo, ejes de la matriz 2×2.
- 2 px #1E2B35: solo la línea de dato en gráficos de línea.
- Sin líneas punteadas.

## Elevación

`0 1px 2px rgba(48,74,91,.06), 0 6px 16px rgba(48,74,91,.10)`. **Solo en la nav web con scroll.** Ningún otro elemento lleva sombra.

## Botones (planos en todos los medios, sin brillo)

| Medio | Principal | Secundario |
|---|---|---|
| Slides | #1E2B35, pill, texto #FFFFFF | Contorno 1 px #1E2B35 |
| Web | #1E2B35, alto 48, texto 17, hover #2C3D4A | Contorno 1 px #1E2B35; hover con relleno #FFFFFF |
| Email | Celda #1E2B35, pill, texto 13 #FFFFFF | — |
