# 03 · Color

Paleta v3 (25/11/2026, decisión 36 de `01_Sistema.md`). Reemplaza la anterior en todo el sistema: #304A5B, #687E8D, #A5D1ED y #B7C8D4 ya no se usan.

**El color de las superficies es plano.** Los degradados se permiten solo en líneas (ver "Degradados en líneas"). Sin brillos.

## Paleta y roles

| Token | Color | Rol | Nunca |
|---|---|---|---|
| `navy` | #1E2B35 | Texto principal, botón principal, tarjeta o bloque oscuro, fondo navy a sangre (afirmaciones), destino de las secuencias | — |
| `texto-secundario` | #3E5262 | Texto secundario: bajadas, descripciones, pies | En titulares |
| `eje-2` | #6A8DA4 | Segundo tono del titular (solo ≥24 px) y nivel intermedio en series y gráficos | Texto blanco encima por debajo de 32 px; como texto chico |
| `celeste` | #A9C6DA | Tarjetas de secuencias, estados chicos, segundo tono del titular sobre navy | Más de una tarjeta #A9C6DA por fila en conjuntos sin orden; como texto sobre claro |
| `superficie` | #D9DFE6 | Superficie y tarjeta gris azulada | Segundo tono del titular encima (2,6:1) |
| `blanco` | #FFFFFF | Superficie, tarjeta, página A4 | — |
| `base` | #F3F5F9 | Fondo de slides, posts, web y exterior del mail | — |
| `linea` | #B9C4CE | Líneas, contornos y divisores de 1 px | Como relleno o texto |

- **Negro #000000:** solo en piezas impresas puntuales.
- **Hover del botón principal (web):** #2C3D4A.

## Contrastes (WCAG 2.1, recalculados)

| Combinación | Contraste | Uso permitido |
|---|---|---|
| #1E2B35 sobre #FFFFFF | 14,5:1 | Todo texto |
| #1E2B35 sobre #F3F5F9 | 13,2:1 | Todo texto |
| #1E2B35 sobre #D9DFE6 | 10,8:1 | Todo texto |
| #1E2B35 sobre #A9C6DA | 8,1:1 | Todo texto |
| #3E5262 sobre #FFFFFF | 8,1:1 | Texto secundario |
| #3E5262 sobre #F3F5F9 | 7,4:1 | Texto secundario |
| #3E5262 sobre #D9DFE6 | 6,0:1 | Texto secundario |
| #3E5262 sobre #A9C6DA | 4,6:1 | Texto secundario (justo sobre el mínimo) |
| #6A8DA4 sobre #FFFFFF | 3,5:1 | Solo texto ≥24 px (segundo tono) |
| #6A8DA4 sobre #F3F5F9 | 3,2:1 | Solo texto ≥24 px (segundo tono) |
| #6A8DA4 sobre #D9DFE6 | 2,6:1 | **No** como texto |
| #FFFFFF sobre #6A8DA4 | 3,5:1 | Solo texto ≥32 px |
| #FFFFFF sobre #1E2B35 | 14,5:1 | Todo texto |
| #A9C6DA sobre #1E2B35 | 8,1:1 | Todo texto (segundo tono sobre navy, números) |
| #B9C4CE sobre #1E2B35 | 8,2:1 | Líneas y texto sobre navy |
| #6A8DA4 sobre #1E2B35 | 4,1:1 | Texto ≥24 px; nodos y líneas |
| #B9C4CE sobre #FFFFFF | 1,8:1 | Solo líneas decorativas y contornos: **no** alcanza 3:1 para nodos o líneas que lleven información |
| #B9C4CE sobre #F3F5F9 | 1,6:1 | Ídem |
| #A9C6DA sobre #F3F5F9 | 1,6:1 | Superficie: la tarjeta se distingue por el contenido, no por el borde |
| #D9DFE6 sobre #F3F5F9 | 1,2:1 | Superficie muy próxima a la base: sobre #F3F5F9 conviene con contorno 1 px #B9C4CE, o usarla sobre #FFFFFF |

## Titular en dos tonos

- **Sobre claro (#FFFFFF, #F3F5F9):** idea en #1E2B35 y matiz en #6A8DA4, solo a 24 px o más.
- **Sobre #1E2B35:** idea en #FFFFFF y matiz en #A9C6DA.
- **Nunca sobre #D9DFE6 ni #A9C6DA:** ahí el matiz no llega a 3:1. Si el titular va dentro de una tarjeta clara, va en un solo tono.

## Tarjetas

**El color significa algo** (decisión 48 de `01_Sistema.md`):

- **Secuencia** (método, etapas, proceso): progresión #FFFFFF con borde → #D9DFE6 → #A9C6DA → #1E2B35, terminando en navy, que es el destino. Con 5 o más pasos, los intermedios repiten #D9DFE6 / #A9C6DA. **Una sola progresión por documento.**
- **Lista paralela** (problemas, alcance, modalidades): todas las tarjetas del mismo tono, #FFFFFF con contorno 1 px #B9C4CE sobre #F3F5F9, o #D9DFE6 sobre #FFFFFF. Como máximo una en #1E2B35, si es la destacada; si no hay destacada, todas iguales.
- **#A9C6DA:** para datos, chips y progreso. Nunca como relleno de tarjeta en una lista.
- **Texto en tarjetas:** sobre #FFFFFF, #D9DFE6 y #A9C6DA, título en #1E2B35 y descripción en #3E5262. Sobre #1E2B35, título #FFFFFF y descripción #B9C4CE.

## Gráficos (dos modos)

- **Progresión:** #A9C6DA → #6A8DA4 → #1E2B35; el más oscuro es el destino.
- **Destacado:** toda la serie en #A9C6DA y el dato clave en #1E2B35. Sobre #1E2B35: clave #A9C6DA y serie #6A8DA4.
- Los dos modos nunca se mezclan en un mismo gráfico.

## Degradados en líneas

- Se permiten **solo en líneas**, por ejemplo la línea del proceso (3 px): #A9C6DA → #6A8DA4 → #1E2B35, en la dirección de la secuencia.
- **Sobre #1E2B35:** #6A8DA4 → #A9C6DA → #FFFFFF, en la misma dirección. El extremo claro marca el destino, porque el navy se perdería contra el fondo.
- En superficies, tarjetas, botones y fondos siguen prohibidos.

## Bloque oscuro y fondo navy

- Bloque o tarjeta #1E2B35: texto #FFFFFF, secundario #B9C4CE, segundo tono #A9C6DA. Si lleva logo, va la versión blanca.
- Fondo navy a sangre: solo en 1 o 2 slides de afirmación por presentación (decisión 25).

## Pendiente

Los chips de email y los cristales navy siguen con la paleta anterior (#304A5B, #A5D1ED). Los cristales claros nuevos (05/12/2026) usan colores provisorios propios (#E2E3E3, #ACC8D9, #ACB4BA, #768D9B): **son solo para los cristales y no forman parte de la paleta oficial** (`18_Cristales.md`).
