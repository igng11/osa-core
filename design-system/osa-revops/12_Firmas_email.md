# 12 · Firmas de email

Se arman con tablas y estilos en línea para que se vean igual en Gmail, Outlook y Apple Mail. La familia es Arial o Helvetica. El ancho máximo es 480 px.

**Nada se repite:** un sello, y el web una sola vez como dato.

## Piezas del sistema en la firma

| Pieza | Especificación |
|---|---|
| Sello | `osa-sello-navy-340.png` mostrado a 56 o 48 px (nunca menos de 40) |
| Nombre en dos tonos | Nombre #1E2B35 y apellido #6A8DA4, 24 px Light |
| Pill de cargo | Contorno 1 px #1E2B35, radio 999, 10 px Medium MAYÚS, padding 2×9. En Outlook de escritorio queda rectangular: se acepta |
| Datos con chips | Mail, teléfono y web, 13 px #1E2B35, cada uno con su chip (`chip-celeste-mail.png`, `chip-celeste-telefono.png`, `chip-celeste-web.png`: PNG de 80 px, círculo #A9C6DA con ícono #1E2B35) mostrado a 20 px; en F2c, a 16. Son los mismos chips del mailing |
| Línea del eje | Tres celdas planas: #1E2B35 40% · #6A8DA4 30% · #A9C6DA 30%, alto 3–4 px |
| Botón | Celda #1E2B35, texto #FFFFFF "Agendar una reunión", link a `https://meetings.hubspot.com/osa-consulting`. Solo en F2b |

## Variantes

| Var. | Nombre | Contenido | Usar | No usar |
|---|---|---|---|---|
| F2a | Completa | Sello 56 · nombre · pill · mail, teléfono y web · línea del eje | Primer contacto, propuestas, clientes nuevos | Respuestas dentro de un hilo |
| F2b | Apilada | Sello 48 · nombre · pill · línea del eje · mail, teléfono y web · botón | Comercial; lectura en celular | En la misma persona que usa F2a |
| F2c | Compacta | Sello 48 · línea del eje vertical · nombre y cargo en una línea (15 px, nombre en Medium) · mail y teléfono con chips de 16 · web | Internos y seguimientos | Primer contacto |
| F2d | Respuesta | Línea del eje corta (48×3) · nombre · cargo · web | Del segundo correo en adelante dentro de un hilo | Como firma principal |

**Estructura de F2a:** a la izquierda, el sello. A la derecha, separada por un borde de 1 px #B9C4CE y con 16 px de aire: nombre en dos tonos, pill de cargo, las tres filas de datos con chip y, al pie, la línea del eje.

## Imágenes a publicar

Las firmas enlazan sus imágenes desde una URL pública; no van adjuntas. Hay que subir a `osarevops.com/assets/` estos archivos:

- `osa-sello-navy-340.png`
- `chip-celeste-mail.png`, `chip-celeste-telefono.png`, `chip-celeste-web.png`

La lista completa de imágenes de email (firmas y mailings) está en `17_Publicacion_email.md`.

Sin esos archivos online, el sello y los chips se ven rotos en el correo.

## No usar

- Negrita, cursiva o mayúsculas en el nombre.
- Banners, fotos, avatares, íconos de redes o frases inspiracionales.
- Degradados o brillos: el eje va siempre en planos.
- Firma armada como una sola imagen.
- Datos repetidos.
- Avisos legales largos.

## Base v3

Nombre #1E2B35 y apellido #6A8DA4, datos #1E2B35, línea del eje #1E2B35 · #6A8DA4 · #A9C6DA y sello navy #1E2B35 (decisiones 36 y 37). **Pendiente:** los chips PNG siguen en la paleta anterior (#A5D1ED con ícono #304A5B) hasta que se rehagan junto con los cristales.
