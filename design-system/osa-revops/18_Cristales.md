# 18 · Cristales

> **Set nuevo (05/12/2026):** renders claros en la paleta provisoria de los cristales, sin sombras. Siguen con los renders anteriores solo `uno-celeste-34der-navy` (única versión navy disponible) y los navy de anillos y diagonal (que la regla 10 no deja usar sobre navy).

## Pendientes

1. **Versión navy de `uno-celeste`:** el archivo recibido como `-navy` es idéntico al claro. Hasta que llegue uno preparado para fondo #1E2B35, sobre navy se usa `uno-celeste-34der-navy` anterior.
2. **Resolución:** los renders nuevos miden entre 386 y 812 px de lado (el set anterior, cerca de 2000). Con la escala máxima de 1× (regla 11) alcanzan para slides de 1920 y posts por el alto, pero no para exportar a 2× sin perder definición.
3. **Piezas ya hechas:** las muestras y piezas publicadas siguen con los cristales anteriores hasta que se vuelvan a exportar.

Los cristales son el elemento gráfico propio de OSA: placas de vidrio de bordes redondeados en los cuatro colores del eje (transparente, celeste #A9C6DA, azul medio #6A8DA4 y navy #1E2B35). Le dan a cada pieza el peso visual y la identidad que la tipografía y las tarjetas solas no alcanzan. Ocupan el lugar que en la referencia original tenían los filamentos de vidrio.

**Colores de las placas (provisorios, 05/12/2026):** como el render dio problemas con los colores del eje, el set nuevo usa transparente (#E2E3E3 visible), celeste #ACC8D9, gris #ACB4BA y azul grisáceo #768D9B. Son **solo para los cristales**: no son colores oficiales y no se usan en texto, fondos, tarjetas, gráficos ni diagramas. El navy aparece únicamente donde las placas se superponen.

Son renders 3D en PNG con fondo transparente, en el grupo de assets **Cristales**. Es la única excepción a la regla de "solo primitivos, sin 3D ni raster" (decisión 35 de `01_Sistema.md`).

## Set aprobado

| Composición | Archivo | Versiones | Uso |
|---|---|---|---|
| Anillos (placas en fila, de frente a fondo) | `anillos` | claro | Portadas, método, afirmaciones |
| Diagonal ascendente | `diagonal` | claro | Propuesta, paso a paso, progresión |
| Dispersos | `dispersos` | claro | Problemas, diagnóstico |
| Del desorden al orden | `desorden-orden` | claro | Antes y después, "qué cambia". Uso secundario |
| 2×2 | `2x2` | claro | Modalidades, conjuntos de 4 |
| Apilados en vertical | `vertical` | claro | A4, posts verticales, columnas angostas |
| Un solo cristal celeste | `uno-celeste` | claro; navy anterior en `uno-celeste-34der-navy` | Hero de mailing, one-pager, piezas chicas |
| Un solo cristal navy | `uno-navy` | claro | Piezas chicas sobre fondo claro |
| Abanico | `abanico` | claro | [a definir] |
| Par | `par` | claro | [a definir] |

Todos los nombres empiezan con `osa-cristal-`. Los archivos vienen en una sola orientación; la otra se obtiene espejándolos (regla 6). Por ejemplo, `diagonal` sube de izquierda a derecha con la placa más oscura arriba a la derecha: para salir por el borde derecho se usa espejado (regla 9).

**Fuera del sistema (05/12/2026):** `escalera` (tiene 3 placas) y todas las variantes "alto" (`uno-celeste-alto`, `uno-navy-alto`), porque cambian el tamaño de la placa.

## Versiones

- **`-claro`:** para fondos #FFFFFF y #F3F5F9. El set actual va sin sombra.
- **`-navy`:** para fondos #1E2B35. Sin sombra. Nunca usar la versión clara sobre navy: salen bordes negros.
- El cristal navy no tiene versión navy: sobre fondo oscuro se pierde. Ahí va el celeste.

## Reglas

0. **Las placas tienen un solo tamaño y una sola proporción.** Ninguna composición ni variante cambia el tamaño de una placa (por eso no hay versiones "alto"). **No hay composiciones de 3 placas.**
1. **Un cristal por pieza**, como protagonista visual.
2. **Dónde va:**
   - **Slides:** en portada, afirmación, divisor y cierre (también en las muestras del sistema). Las slides de datos y de contenido denso van sin cristal.
   - **A4:** en portada, one-pager, divisor y cierre (informe largo, `14_Documentos_A4.md`).
   - **Mailing:** en el hero.
   - **Posts:** en el formato que lo pida.
3. **Puede salir del borde** de la pieza, recortado, como en la referencia. Nunca va detrás de texto, de gráficos ni de tarjetas.
4. **Escala y aire:** ocupa entre 1/3 y 1/2 de la pieza, medido en el lado que corresponda (alto o ancho), dentro del tamaño máximo de la regla 11. Lleva al menos 64 px de aire hasta el texto en slides y posts (32 en A4).
5. **Sin sombra.** El set actual no tiene sombras: el cristal flota.
6. **Sin efectos:** el cristal no se rota ni se deforma. **El espejado horizontal está permitido** (por ejemplo, `diagonal-izquierda` espejada da una diagonal que sube de izquierda a derecha con todas las placas enteras). No se recolorea ni se le agregan brillos, contornos o sombras propias.
7. **Composición según contenido:** se elige por lo que dice la pieza (tabla de arriba), no al azar. En una misma presentación se pueden alternar composiciones, pero nunca dos cristales en la misma slide.
8. **Con formas planas:** detrás del cristal se puede poner una forma plana grande del eje (rectángulo alto redondeado, radio de bloque, en #1E2B35 o #A9C6DA). Es opcional.
9. **Recorte por el inicio** (reforzada por la decisión 49 de `01_Sistema.md`: el extremo navy nunca se corta): si un cristal sale del borde, el corte cae del lado del inicio de la composición (la placa transparente), nunca del lado del final (la placa navy). Se elige la variante que deja el final adentro. Por ejemplo, para salir por el borde derecho se usa `diagonal-izquierda` y no `diagonal-derecha`.
10. **Navy sobre navy:** sobre fondo #1E2B35 nunca va una composición donde la placa navy sea protagonista, porque desaparece contra el fondo. Eso descarta `diagonal-*-navy` y también `anillos-*-navy`, cuya placa delantera es navy. Sobre navy va el cristal celeste suelto (`uno-celeste-34der-navy`).
11. **Tamaño máximo:** un cristal nunca se muestra más grande que su archivo (escala máxima 1×). Si no alcanza el tamaño que pide la composición, se achica para que se vea completo o con un recorte leve. En exportaciones a 2× se usa la resolución que tenga el archivo, sin ampliarlo.
12. **Sin centro vacío:** en las slides de afirmación, el cristal y la frase forman un grupo centrado en la zona útil, o la frase va centrada con el cristal al costado. Si la frase ocupa casi todo el ancho, el cristal va encima, alineado con ella.

## Técnica

- PNG de hasta 2400 px de lado mayor, recortados a su contenido con un margen del 4%.
- Resolución pensada para pantalla: slides de 1920, documentos A4 a 96 dpi, mails y posts. No están preparados para imprimir en gran formato.
- En email: el cristal va como imagen enlazada desde `https://osarevops.com/assets/` (ver `17_Publicacion_email.md`). Exportarlo a 1200 px de ancho como máximo para no pesar.
- **Sin celulares, tablets ni dispositivos:** OSA es un servicio tech, no una revista ni una agencia de marketing.

## Excepción: imagen para compartir (J2 y J1)

La imagen para compartir el link de la web (`16_Marketing.md`) usa un primer plano de cristal recortado, ampliado y fundido con el fondo navy. Es la única pieza donde eso vale: no se toma como modelo para otras.
