# 15 · Mailing y newsletter

Piezas de 600 px armadas con tablas y estilos en línea, para Gmail, Outlook y Apple Mail. Las firmas siguen en `12_Firmas_email.md` (480 px).

## Base

- **Ancho de 600 px fijo.** Una sola media query (`max-width:600px`) apila las columnas, pasa la tabla al 100% y baja el padding lateral a 24.
- **Fondo exterior #F3F5F9.** El cuerpo es una tarjeta #FFFFFF con contorno 1 px #B9C4CE y radio 16.
- **Padding lateral de 40:** ancho útil de 520, en 1, 2 (250) o 3 (160) columnas, con gutter de 20.
- **Radios web:** tarjeta 16, interno 6, pill 999. En Outlook de escritorio quedan rectos, igual que la pill de la firma: se acepta.
- **Tipografía:** solo Arial, Helvetica y sans-serif. Nada de Inter. Arial no tiene Light: titulares y secciones se documentan y se escriben en Regular (400), y la jerarquía se arma con tamaño y tono.

## Escala

| Estilo | Valores |
|---|---|
| Display de mail | **40 / 46**, Regular, en dos tonos (#1E2B35 + #6A8DA4). Es el titular principal, uno solo por mail. En celular baja a 34 / 40 |
| Titular interno | 32 / 37, Regular. Para los títulos internos del mail |
| Sección | 24 / 28, Regular, un tono |
| Título de bloque | 18 / 24 |
| Cuerpo | 16 / 24 |
| Label | 11, MAYÚS, tracking 0,08em, #1E2B35 |
| Cifra | 48 (serie 32; sobre barras, 24) |
| Datos y pie | 13 / 20 |
| Botón | Celda #1E2B35 tipo pill, padding 13×28 (≈44 de alto), texto 15 #FFFFFF |

## Estructura

1. **Preheader oculto:** una frase que no repita el titular.
2. **Header (equivalente al P7):** pill de edición a la izquierda (contorno 1 px #1E2B35, label 11) y sello navy PNG mostrado a 48 a la derecha (mínimo del sello: 40). Es el único sello del mail.
3. **Hero:** titular en dos tonos, bajada en cuerpo y un solo botón por mail.
   - **Titular:** a todo el ancho y alineado a la izquierda. Si corta línea, cada tono va en su propio `<div>`.
   - **Escritorio (600):** debajo del titular van dos columnas. A la izquierda, la bajada y el botón en una línea, en 320 px (mínimo del texto). A 24, a la derecha, el cristal celeste suelto (`uno-celeste`, claro) a 176 px de ancho, centrado en alto con el texto. Dos columnas solo si el texto conserva al menos 320 px.
   - **Celular (≤600):** el cristal se oculta (clase `nomob` con `display:none` en la media query) y el hero queda en una columna. El cristal nunca va suelto debajo del botón.
   - **Imagen del cristal:** `osa-cristal-uno-celeste-mail-hero.png` (352×470, a 2×), mostrada a 176×235.
   - **Fuente en línea:** cada elemento con texto lleva `font-family:Arial,Helvetica,sans-serif` en su propio estilo. Gmail y Outlook no heredan la fuente del `<td>`: sin esto, el titular sale en Times.
4. **Bloques:** M4 con chip a la izquierda, M2 en 2 o 3 columnas, M1 con nodos de Ø6, P4a con contorno #B9C4CE y gráficos G2 o G3 hechos con celdas de tabla (sin imágenes).
5. **Bloque plano #1E2B35:** como máximo uno por mail. Sirve para una cifra destacada (P6, cifra en #A9C6DA) o para el contacto. Si lleva chips, son las versiones blancas.
6. **Pie:** la línea del eje (#1E2B35 40% · #6A8DA4 30% · #A9C6DA 30%, 4 px), salvo que el mail use pills sobre conector (ver abajo). Sin íconos de redes.
   - **Newsletter y envíos masivos:** una sola vez, nombre, ciudad y web, más el link de baja (`{{unsubscribe_link}}`).
   - **Mail comercial uno a uno** (seguimiento, invitación personal): sin link de baja ni ciudad. Cierra con la firma de la persona (`12_Firmas_email.md`).

## Reglas

- **Nada reiterado:** un sello, un botón, el web una sola vez y la unidad solo en el título del gráfico (label suelto).
- **Íconos solo en chips PNG del set propio:** celeste sobre claro y blanco sobre #1E2B35. Se muestran a 40 (en el archivo, 80 px).
- **Gráficos:** las barras G2 tienen radio solo arriba (16 si la barra mide 96 o más; 6 si no) y la cifra va arriba, nunca dentro. En progresión, #A9C6DA → #6A8DA4 → #1E2B35; en destacado, la serie va en #A9C6DA y la clave en #1E2B35.
- **Prohibido:** fotos, banners hechos como una sola imagen, el mail entero como imagen, degradados, sombras, bold, cursiva y emoji.

## Pills sobre conector en mail

Muestra: `exports/mail-seguimiento-envio.html` y `-preview.html`, con el contenido del post "¿Dónde se pierde el seguimiento?". Las capturas de escritorio y de celular están en el grupo Muestras.

- **Conector en mail = 3 tramos sólidos:** el degradado no es confiable en clientes de correo. Se reemplaza por una línea de 3 px hecha con tres celdas de color sólido: #A9C6DA, #6A8DA4 y #1E2B35, un tercio cada una.
- **Pills como timeline** (como la slide de proceso): van en una fila de tres celdas de un tercio, cada pill alineada a la izquierda de su tercio y arrancando justo sobre el inicio de su tramo de línea. Ninguna va centrada ni alineada a la derecha.
  - **Forma:** borde 1 px #1E2B35, radio 999 (en Outlook quedan rectas; se acepta), Arial 15/18 #1E2B35 y padding 8×14.
  - **Línea:** va 12 debajo de las pills, a todo el ancho útil.
  - **Celular:** las pills se apilan a la izquierda, separadas 8, y la línea queda debajo, horizontal y a todo el ancho.
- **El navy fuerte es el botón:** en mail, el elemento navy fuerte es el botón, porque es la acción. La pill final no se rellena; la marca el tramo #1E2B35 de la línea, que queda debajo de ella.
- **Header sin pill de sección** cuando el contenido usa pills (como en posts, `16_Marketing.md`): solo el sello, a la izquierda.
- **Cierre en dos columnas, sin imagen a lo ancho:**
  - **Izquierda (≈60%):** la frase, el párrafo y el botón, en 320, el mínimo del texto.
  - **Derecha (≈40%):** el cristal en su columna, a 24 del texto, saliendo por el borde derecho del bloque (esa celda no lleva padding derecho).
  - **Imagen:** recortada a su contenido, sin blanco extra, con alto chico (200) para que bloqueada no deje una caja grande. Va a 2× sin ampliar el archivo (`osa-cristal-uno-celeste-mail-derecha.png`, 233×399, mostrada a 117×200) y con alt vacío, porque es decorativa.
  - **Celular:** el cristal se oculta (`nomob`) y el texto queda a todo el ancho. No va debajo del botón, porque el cristal nunca queda suelto (regla del hero).
- **Sin palabras sueltas:** la última línea de la frase lleva al menos 3 palabras, en escritorio y en celular. Se aseguran uniendo las últimas palabras con `&nbsp;` ("revisar&nbsp;y&nbsp;mejorar.") y se verifica en los dos anchos.
- **Link de baja** con `white-space:nowrap`, para que "Darte de baja" nunca se corte.
- **Alt del sello:** `alt="OSA"`, en 11 px, para que con las imágenes bloqueadas entre en una línea dentro de los 48 px.
- **Frase de cierre:** en 24/30 #1E2B35 (el H3 del mail), seguida del párrafo de CTA en cuerpo #3E5262 y del botón.
- **Pie sin línea del eje** cuando el mail usa pills sobre conector, porque la repetiría. El resto del pie sigue la regla 6 de Estructura.
- **Máximo 3 pills:** con 4 o más etapas no entran en 520 px. Ahí va una lista M1 con nodos de Ø6 y el número de etapa en label.
- **Margen lateral:** 40 (24 en celular), como en la base. Todo el contenido arranca en ese borde.



| Salida | Imágenes | Uso |
|---|---|---|
| Preview | Embebidas en `data:` | Revisar, exportar, archivar |
| Envío | URLs absolutas a `https://osarevops.com/assets/` | Pegar en la herramienta de envío. Gmail y Outlook bloquean las imágenes embebidas |

La lista de archivos para publicar está en `17_Publicacion_email.md`.

## Variantes

| Variante | Contenido |
|---|---|
| Newsletter | Hero + 2 a 4 bloques + un bloque navy opcional + pie |
| Invitación o anuncio | Hero + datos del evento con chips de calendario y duración + botón |
| Seguimiento comercial | Texto corrido + una cifra P6 (solo si está confirmada; si no, se omite el bloque) + botón |

Muestra: `components/Newsletter`. Las dos salidas están en `exports/`.

## Tarjetas en mail

- **Listas paralelas:** todas #FFFFFF con borde sobre #F3F5F9. Como máximo una #1E2B35, si es la destacada.
- **Secuencias:** #FFFFFF con borde → #D9DFE6 → #A9C6DA → #1E2B35. Una sola por mail.
- **Número:** en label 11, arriba a la izquierda.
- **Titulares:** en Arial Regular, con letter-spacing negativo (Outlook lo ignora; se acepta).
