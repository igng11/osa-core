# 18 · Cristales

Los cristales son el elemento gráfico propio de OSA: placas de vidrio de bordes redondeados en los tonos del eje, de la placa transparente a la más oscura. Le dan a cada pieza el peso visual y la identidad que la tipografía y las tarjetas solas no alcanzan.

Son renders 3D en PNG con fondo transparente, en el grupo de assets **Cristales**. Son el único 3D y el único raster decorativo del sistema.

**Colores de las placas:** transparente (#E2E3E3 visible), celeste #ACC8D9, gris #ACB4BA y azul grisáceo #768D9B. Son provisorios y **solo para los cristales**: no son colores de la paleta y no se usan en texto, fondos, tarjetas, gráficos ni diagramas. El navy aparece únicamente donde las placas se superponen.

## Set aprobado

| Composición | Archivo | Versiones | Uso |
|---|---|---|---|
| Anillos (placas en fila, de frente a fondo) | `anillos` | claro | Portadas, método, afirmaciones |
| Diagonal ascendente | `diagonal` | claro | Propuesta, paso a paso, progresión, crecimiento |
| Dispersos | `dispersos` | claro | Problemas, diagnóstico |
| Del desorden al orden | `desorden-orden` | claro | Antes y después, "qué cambia". Uso secundario |
| 2×2 | `2x2` | claro | Modalidades, conjuntos de 4 |
| Apilados en vertical | `vertical` | claro | A4, posts verticales, columnas angostas |
| Un solo cristal celeste | `uno-celeste` | claro; para navy, `uno-celeste-34der-navy` (render anterior) | Hero de mailing, one-pager, piezas chicas, piezas sobre navy |
| Un solo cristal oscuro | `uno-navy` | claro | Piezas chicas sobre fondo claro |
| Abanico | `abanico` | claro | [a definir] |
| Par | `par` | claro | [a definir] |

- Todos los nombres empiezan con `osa-cristal-` y terminan en la versión (`-claro.png`, `-navy.png`).
- Cada archivo viene en una sola orientación; la otra se obtiene espejándolo (regla 6). `diagonal` sube de izquierda a derecha con la placa más oscura arriba a la derecha.
- No forman parte del sistema: composiciones de 3 placas ni variantes que cambien el tamaño de una placa.
- Los archivos `anillos-34izq-navy`, `anillos-34der-navy`, `diagonal-derecha-navy` y `diagonal-izquierda-navy` siguen en el grupo pero no se usan: la regla 10 no los deja ir sobre navy.

## Versiones

- **`-claro`:** para fondos #FFFFFF y #F3F5F9.
- **`-navy`:** para fondos #1E2B35. Nunca usar la versión clara sobre navy: salen bordes negros.
- El cristal oscuro no tiene versión navy: sobre fondo oscuro se pierde. Ahí va el celeste.

## Reglas

1. **Un cristal por pieza**, como protagonista visual. Nunca dos en la misma slide o página.
2. **Dónde va:**
   - **Slides:** en portada, afirmación, divisor y cierre. Las slides de datos y de contenido van sin cristal.
   - **A4:** en portada, one-pager, divisor y cierre.
   - **Mailing:** en el hero y en el cierre.
   - **Posts:** en el formato que lo pida.
   - **Nunca junto a un diagrama:** el diagrama va en el contenido y el cristal en portada, divisor y cierre.
3. **Puede salir del borde** de la pieza, recortado. Nunca va detrás de texto, de gráficos ni de tarjetas.
4. **Escala y aire:** ocupa entre 1/3 y 1/2 de la pieza, medido en el lado que corresponda (alto o ancho), dentro del tamaño máximo de la regla 11. Lleva al menos 64 px de aire hasta el texto en slides y posts (32 en A4).
5. **Sin sombra:** el cristal flota.
6. **Sin efectos:** el cristal no se rota ni se deforma. **El espejado horizontal está permitido.** No se recolorea ni se le agregan brillos, contornos o sombras propias.
7. **Composición según contenido:** se elige por lo que dice la pieza (tabla de arriba), no al azar. En una misma presentación se pueden alternar composiciones.
8. **Con formas planas:** detrás del cristal se puede poner una forma plana grande del eje (rectángulo alto redondeado, radio de bloque, en #1E2B35 o #A9C6DA). Es opcional.
9. **Recorte por el inicio:** si un cristal sale del borde, el corte cae del lado del inicio de la composición (la placa transparente), nunca del lado del final (la placa más oscura), que queda entera. Se elige la orientación que deja el final adentro: para salir por el borde derecho, `diagonal` va espejada.
10. **Sobre navy:** nunca va una composición cuya placa protagonista sea la oscura, porque desaparece contra el fondo. Sobre #1E2B35 va solo el cristal celeste suelto en versión navy.
11. **Tamaño máximo:** un cristal nunca se muestra más grande que su archivo (escala máxima 1×). Si no alcanza el tamaño que pide la composición, se achica para que se vea completo o con un recorte leve. En exportaciones a 2× se usa la resolución que tenga el archivo, sin ampliarlo.
12. **Sin centro vacío:** en las slides de afirmación, el cristal y la frase forman un grupo centrado en la zona útil, o la frase va centrada con el cristal al costado. Si la frase ocupa casi todo el ancho, el cristal va encima, alineado con ella.

## Técnica

- PNG de hasta 2400 px de lado mayor, recortados a su contenido con un margen del 4%.
- Resolución pensada para pantalla: slides de 1920, documentos A4 a 96 dpi, mails y posts. No están preparados para imprimir en gran formato.
- En email: el cristal va como imagen enlazada desde `https://osarevops.com/assets/` (`17_Publicacion_email.md`), a 1200 px de ancho como máximo.
- **Sin celulares, tablets ni dispositivos:** OSA es un servicio tech, no una revista ni una agencia de marketing.

## Excepción: imagen para compartir (J2 y J1)

La imagen para compartir el link de la web (`16_Marketing.md`) usa un primer plano de cristal recortado, ampliado y fundido con el fondo navy. Es la única pieza donde eso vale: no se toma como modelo para otras.

## Pendientes

- **Versión navy de `uno-celeste`:** falta un render preparado para fondo #1E2B35; hasta entonces se usa `uno-celeste-34der-navy`, que es un render anterior.
- **Resolución:** los renders actuales miden entre 386 y 812 px de lado. En slides quedan chicos (en un divisor, cada placa de `dispersos` o `diagonal` mide ≈150–200 px) y no alcanzan para exportar a 2×. Se re-renderiza todo el set a 2000–2400 px de lado mayor. La regla 11 (escala máxima 1×) no se relaja: mientras tanto, el cristal se usa al tamaño de su archivo.
- **Piezas ya exportadas:** las muestras siguen con los cristales anteriores hasta que se vuelvan a generar.
