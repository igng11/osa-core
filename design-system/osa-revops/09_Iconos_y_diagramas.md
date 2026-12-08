# 09 · Íconos y diagramas

## Sistema de íconos

- **Construcción:** área de 48 con zona viva de 40.
  - Formas guía: círculo Ø40, cuadrado 36, rectángulos 40×32 y 32×40.
  - Geometría ortogonal y a 45°; radio 2 en esquinas exteriores.
- **Trazo:** 2 px fijo a cualquier tamaño, con terminaciones y uniones redondeadas.
  - En el viewBox de 48, el stroke es 96 ÷ tamaño: 2 a 48 px y 3 a 32 px.
- **Sin** rellenos, dos tonos ni flechas.
- **Color:** #1E2B35 sobre claro y #FFFFFF sobre #1E2B35.
- **Tamaños:** 32 junto a texto, a 16 de distancia. 48 en título de bloque: encima en M2, a la izquierda en M4.
- **Uso:** solo en M2, M4 y M10. Uno por bloque; todos o ninguno en una fila.
- **Chips de ícono:** círculo plano #FFFFFF o #A9C6DA con trazo #1E2B35. Sobre un bloque #1E2B35, chip #FFFFFF.
- Todo ícono nuevo se dibuja con esta grilla. Sin librerías externas.

### Set base: 26 íconos (en `iconos/`)

01 Equipo · 02 Persona · 03 Cuenta / empresa · 04 Objetivo / alcance · 05 Beneficio · 06 Duración · 07 Calendario · 08 CRM / base de datos · 09 Integración · 10 Automatización · 11 Tablero · 12 Forecast · 13 Embudo · 14 Proceso · 15 Ciclo · 16 Soporte · 17 Capacitación · 18 Documento · 19 Gobernanza · 20 Precio · 21 Alerta · 22 Diagnóstico · 23 Mail · 24 Teléfono · 25 Web · 26 Check (el único check del sistema).

## Diagramas D1–D6 (reexpresados con el kit, 25/11/2026)

Los seis esquemas base se arman con las piezas del kit visual (más abajo): panel de superficie sin borde, tarjetas de entidad, nodos de etapa con estado, chips y conectores ortogonales de 3 px #1E2B35 con terminal cuadrado de 12 (estructura de fondo y tramos pendientes en #B9C4CE). Sin flechas. El titular queda fijo arriba, en su lugar de siempre, y el diagrama se centra en vertical en el alto libre que queda debajo (no se ancla al margen inferior). Navy solo si marca un resultado o una decisión: máximo uno, no obligatorio. Lo que es ejemplo lleva su marca en texto secundario ("Estado ilustrativo", "Datos ilustrativos", "Posiciones ilustrativas", "Duraciones ilustrativas").

**Dos capas (regla para todo diagrama):**
- **Estructura:** lo principal (tarjetas, nodos, barras, chips y s| Esquema | Estructura | Detalle | Máximo | Color |
|---|---|---|---|---|
| D1 · Hub | Núcleo "Operación comercial" al centro, en tarjeta de entidad con contorno 2 px #1E2B35; frentes en tarjetas de entidad a los lados, unidas por troncales verticales | Rótulos de columna "FRENTES" y "OPERACIÓN"; dos campos por tarjeta: "Qué hacemos" y "Entregable" | 6 frentes, 3 por lado | Sin navy de relleno: el foco es el contorno del núcleo |
| D2 · Proceso | Nodos de etapa sobre la línea y una tarjeta por etapa con su nombre en la cabecera | Campos "Entregable" y "Duración"; número de etapa junto al nodo; marcador "Hoy" sobre la línea, entre la última etapa completada y la que está en proceso | 5 etapas | Estados: completado blanco con contorno #1E2B35 y check, en proceso #A9C6DA, pendiente blanco con contorno #B9C4CE y tramo gris. Navy solo en el nodo de resultado, si lo hay |
| D3 · Ciclo | Iteraciones: una fila por proceso con los nodos de las etapas, cada uno en su estado. El ciclo se ve en las filas, no se dice con una línea de retorno | Rótulos de columna con las etapas; nombre del proceso y su estado en texto secundario; separadores de 1 px | 4 etapas, 3 procesos | Solo los colores de estado; sin celeste decorativo |
| D4 · Embudo | Filas con barras alineadas a la izquierda, proporcionales | Nombre de etapa en texto secundario, cifra Light al final de cada barra, separadores de 1 px; anotación unida a la cifra clave por una derivación punteada; rango esperado como banda #A9C6DA si existe, si no "[rango]" | 5 etapas | Barras #A9C6DA; la caída que se marca como hallazgo en #1E2B35 |
| D5 · Matriz 2×2 | Ejes de 1 px #B9C4CE cruzados; opciones como chips posicionados | Extremos de los ejes y rótulos de cuadrante en texto secundario. **Plantilla** hasta que OSA defina los ejes: van "[eje]" y "[cuadrante]" | 8 chips | Chips blancos; el elegido, si lo hay, en #A9C6DA |
| D6 · Cronograma | Chips de semana, guías verticales de 1 px, nombre de fase y una barra por fase | Hito: terminal cuadrado al final de cada barra, con el entregable debajo en texto secundario; dependencias punteadas de fin a inicio entre fases; marcador "Hoy" (línea de 2 px #1E2B35) | 8 fases, 12 semanas | Fases paralelas en un tono, #A9C6DA; sin navy salvo que una barra marque un resultado. Solo claro |

a en texto secundario, barra centrada y proporcional, y cifra Light a la derecha; separadores de 1 px | 5 etapas | Barras #A9C6DA; la caída que se marca como hallazgo en #1E2B35 |
| D5 · Matriz 2×2 | Ejes de 1 px #B9C4CE cruzados con sus extremos rotulados en texto secundario; opciones como chips posicionados | 8 chips | Chips blancos; el elegido, si lo hay, en #A9C6DA |
| D6 · Cronograma | Chips de semana arriba, guías verticales de 1 px, nombre de fase a la izquierda y barras de 60 en filas de 136 (slide) | 8 fases, 12 semanas | Fases paralelas en un tono, #A9C6DA; sin navy salvo que una barra marque un resultado. Solo claro |

D2 y D3 van en composición centrada. Las versiones sobre #1E2B35 están en la Reserva (R-21).

## Lenguaje de diagramas (25/11/2026)

La referencia son los cuatro diagramas de servicios de la web: Implementación CRM, Automatización, Datos y reporting, e Integraciones (reporte técnico de los Lottie). **Son referencia, no plantillas:** no se copian a las piezas. De ellos sale un lenguaje, y cada pieza construye su propio diagrama según lo que tiene que contar. D1–D6 están reexpresados con este lenguaje (arriba).

Muestra: `exports/slide-diagrama-registros.html`, "¿Dónde se pierde el seguimiento?" con el kit visual.
- **Panel:** tres registros del CRM (Lead, Oportunidad y Reporte) como tarjetas de entidad.
- **Campos:** cada tarjeta tiene 3 campos, y uno muestra la falla en estado descartado. El rótulo de cada columna nombra el problema.
- **Conexión:** los registros se unen con una línea de flujo continua.
- **Navy:** sin navy, porque no hay resultado ni decisión. Los tres registros van iguales, en un panel solo de superficie.

### Kit visual: fragmentos de producto

Lo que hace buenos a los diagramas de la web es que **parecen fragmentos de producto**: paneles, registros, campos y estados que se reconocen de un CRM real. El lenguaje conserva eso. Las primitivas de abajo (nodo, entidad, opción…) se dibujan con estas piezas, no como formas abstractas. **"Reducido" significa menos piezas que en la web, con el mismo nivel de detalle y de oficio.**

Medidas en el lienzo base de 1200; entre paréntesis, en slide (≈×1,5).

| Pieza | Construcción |
|---|---|
| **Panel** | Solo superficie, sin borde (no hay marco dentro de marco): #FFFFFF sobre #F3F5F9, o #F3F5F9 sobre blanco. Radio de 14 a 20 (24 en slide) y padding de 32 (48). Rótulos de columna arriba, en label #1E2B35 (por ejemplo, "ORÍGENES" u "OBJETO PRINCIPAL"). Un rótulo puede nombrar un problema |
| **Tarjeta de entidad** | Como la tarjeta "Cuenta". Radio 14 (16), borde 1 px #B9C4CE y fondo #FFFFFF. Cabecera con el título del objeto (título de tarjeta), sin etiqueta "OBJETO" (que se repetiría en cada tarjeta), separada de las filas por 1 px #B9C4CE. Debajo, filas de campos: nombre del campo **en tipo de oración** y en texto secundario #3E5262 (18 en base; 28 en slide) a la izquierda, y valor #1E2B35 (20; 32) a la derecha, con separadores de 1 px. Como en un CRM real. De 3 a 4 campos en slide |
| **Campo con estado** | Lleno: el valor en texto. Vacío o en falla (descartado): el valor va en un chip de contorno punteado #6A8DA4 con texto #3E5262 ("Sin asignar", "Vacío"). Es el punteado de pérdida aplicado a un dato |
| **Nodo de etapa** | Círculo de 48 (72) con tres estados: base (#FFFFFF, borde #B9C4CE), en proceso (relleno #A9C6DA, el camino activo) y completado (#FFFFFF, borde #1E2B35 y check #1E2B35). Solo el nodo que es el resultado va relleno en #1E2B35. Número de etapa en label |
| **Chip de opción** | Pill de alto 42 (56) y radio medio alto. Activo: #A9C6DA. Seleccionado: #1E2B35 con texto #FFFFFF (uno por diagrama). Descartado: contorno #B9C4CE, texto #3E5262 |
| **Conectores** | Derivaciones punteadas 4/4 (6/6), terminales de 8×8 (12) donde un conector toca una pieza o cambia de trazo, y troncales: un tramo recto del que salen varias derivaciones en ángulo recto. Trazo de 2 (3) |

- **Navy solo si marca un resultado o una decisión:** como máximo una pieza (el nodo resultado, el chip seleccionado, la opción recomendada). Es "máximo uno", no obligatorio. Si no hay resultado ni decisión que marcar, el diagrama va sin navy y las piezas del mismo tipo van iguales.
- **Mayúsculas:** el label en mayúsculas queda solo para los rótulos de columna (el problema o la sección). Los nombres de campo, los títulos de tarjeta y los valores van en tipo de oración.
- Sin sombras, degradés de superficie ni íconos decorativos. El realismo sale de la estructura (cabeceras, campos, separadores y estados), no de efectos.

### 1. Vocabulario

Pocas primitivas, cada una con un rol:

| Primitiva | Rol | Forma base (lienzo de 1200) |
|---|---|---|
| **Nodo** | Paso o estado | Círculo de 48, borde de 1,5 a 2,5 |
| **Entidad** | Objeto con datos (cuenta, oportunidad) | Tarjeta de radio 14, con cabecera opcional en label |
| **Opción** | Alternativa o valor posible (canal, responsable) | Pill de radio medio alto (alto 42, radio 21) |
| **Valor** | Una cifra | Cifra en Light, con su label |
| **Grupo** | Contenedor de varias entidades | Marco de radio 14, borde de 1 o punteado |
| **Núcleo** | Punto de convergencia | Nodo con anillo exterior, o tarjeta central de mayor jerarquía |

- **Medidas base, tomadas del reporte:**
  - Grosores de 1,5 a 3. Terminales y cambios de estado en cuadrados de 8×8. Radios de 14 (tarjetas) y medio alto (pills). Punteado de 4/4.
  - Se escalan con el ancho útil del medio, tomando 1200 como base: slide ≈×1,5 y A4 ≈×0,57. Después se redondean a número entero.
- **Colores:** los del sistema. Los colores viejos del reporte pasan a los actuales: #304A5B → #1E2B35, #B7C8D4 → #B9C4CE y #A5D1ED → #A9C6DA.
- **Tipografía:** solo Inter, con la escala del medio (Regular y Medium; nunca SemiBold, aunque el reporte lo use). Los rótulos técnicos van en label. IBM Plex Mono no se usa.

### 2. Conectores con significado

| Trazo | Significa |
|---|---|
| **Continuo** | Relación o estructura: el camino que existe |
| **Punteado** (4/4) | Transferencia, flujo potencial o pérdida: lo que se pasa, lo que podría pasar o lo que se cae |
| **Degradé** (#A9C6DA → #6A8DA4 → #1E2B35) | Progresión. Sobre navy, #6A8DA4 → #A9C6DA → #FFFFFF |

- El trazo continuo va en #1E2B35 y el punteado en #6A8DA4. Las líneas de fondo o inactivas van en #B9C4CE.
- El paso de un trazo a otro se marca con un terminal de 8×8.
- Sin flechas: la dirección la da el orden de lectura.

### 3. Estados

| Estado | Cómo se ve |
|---|---|
| **Base** | Neutro: #FFFFFF con borde #B9C4CE y texto #1E2B35 |
| **Activo** | Celeste #A9C6DA, en un solo camino por diagrama |
| **Resultado o decisión** | #1E2B35, uno solo por diagrama (cuenta como el navy de la pieza) |
| **Descartado** | Atenuado: al 40% sin cambiar de color, o solo en contorno #B9C4CE con texto #3E5262 (así queda legible) |

### 4. Esquemas por intención

| Esquema | Cuándo se usa |
|---|---|
| **Flujo** | Algo avanza por pasos en un orden: un lead hasta el cierre, una tarea automática. Nodos sobre una línea, en el sentido de lectura |
| **Convergencia** | Varias fuentes terminan en un solo lugar: migración de datos, unificación de canales. Opciones o entidades que se juntan en un núcleo |
| **Ramificación** | Un punto que reparte en varios caminos: asignación, reglas, validaciones. Un nodo que abre a opciones, con un solo camino activo |
| **Estructura** | Cómo se relacionan los objetos: cuenta, contactos, oportunidades. Entidades unidas por trazo continuo, con una entidad principal |
| **Antes / después** | Qué cambia con el trabajo: dos estados del mismo esquema, con el anterior atenuado o punteado |
| **Tendencia** | Una magnitud en el tiempo: real en continuo, proyección en punteado, rango en celeste. Se rige por los gráficos de `07_Datos.md` |

- **Los esquemas se combinan** cuando el contenido lo pide. Por ejemplo, flujo + ramificación: la línea principal continua lleva el camino, y de cada tramo sale hacia abajo, desde un terminal, una derivación punteada que termina en una opción descartada (la pérdida). Así la pérdida se ve como algo que se va del camino, no como un tramo del camino.
- **Ubicación:** el titular queda fijo arriba y el diagrama se centra en vertical en el alto libre de abajo.

### 5. Reducción por medio

| Medio | Máximo de elementos | Texto |
|---|---|---|
| Slide | 10 | Labels y rótulos de la escala de slides |
| A4 | 8 | Escala A4 |
| Post | 5 | Casi sin texto |
| Mail | 3, o ninguno | Mejor sin diagrama |

- Cuentan como elementos los nodos, las entidades, las opciones, los valores y los grupos. Los conectores y los terminales no cuentan.
- **Modo "ilustración":** sin labels, para posts y banners. El diagrama funciona como forma, y el mensaje queda en el titular.

### 6. Rol

- El cristal va en la portada, el divisor y el cierre.
- El diagrama va en el contenido.
- Nunca van los dos en la misma pieza o página.

### 7. Terceros y cifras

- **Logos de otras marcas** solo para integraciones reales del cliente o de OSA. Nunca de relleno.
- **Cifras de ejemplo:** siempre marcadas como ilustrativas, con un label "Ilustrativo" junto al diagrama.
