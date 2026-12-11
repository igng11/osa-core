---
description: "Crear una especificación semántica de email gobernada por OSA Core."
---

# OSA Email Generate

## User Input

$ARGUMENTS

## Lectura del paquete y datos faltantes

- Antes de generar, leer `design-system/osa-revops/README.md` y
  `design-system/osa-revops/01_Sistema.md`, que manda sobre todo lo demás.
  Después, la sección del medio (slides 04–10, A4 14, mailing 15 y 17,
  firmas 12, posts/banners/imagen para compartir 16, cristales 18).
- Si el paquete trae una carpeta `archived/`, es historial: no se usa para
  generar.
- El contacto de OSA (nombre, cargo, mail, teléfono, web) sale de
  `design-system/osa-config.yml#contact` salvo que el pedido traiga otro.
- Nunca inventar cifras, precios ni nombres. En la pieza final, todo dato
  faltante va como `[dato]` (texto visible y editable), nunca como
  `[NEEDS CONTENT: ...]`. Los marcadores `[NEEDS ...]` quedan para la spec y
  el reporte final.
- Si una regla del paquete no funciona en el formato o falta algo, se
  pregunta al usuario antes de inventar una solución (en modo direct: se
  marca `[NEEDS DESIGN DECISION: ...]` y se reporta).

## Purpose

Convertir el brief en una spec semántica que `build` pueda componer como un
mailing OSA siguiendo la estructura de `design-system/osa-revops/15_Mailing.md`.
No diseñar HTML ni fijar valores visuales: la spec dice **qué** va en cada
parte del mailing, no **cómo** se ve.

## Required Context

Leer en cada corrida (el paquete OSA RevOps está en construcción: nunca
asumir valores de una corrida anterior ni de memoria):

- `design-system/osa-config.yml` (sección `formats.email`, `email` y
  `assets`);
- `design-system/osa-revops/01_Sistema.md` (fuente de verdad);
- `design-system/osa-revops/15_Mailing.md` (guía del formato:
  `formats.email.guide`): base, estructura, reglas, variantes y la sección
  de pills sobre conector;
- `design-system/osa-revops/17_Publicacion_email.md`
  (`formats.email.publishing`): lista exacta de imágenes publicables;
- `design-system/osa-revops/18_Cristales.md` (cristal del hero/cierre);
- `design-system/osa-revops/components/Newsletter/` (`README.md` y
  `preview.html`, pieza de referencia);
- los docs del paquete que la estructura nombre al elegir bloques
  (`06_Primitivos.md`, `07_Datos.md`, `08_Modulos.md`,
  `09_Iconos_y_diagramas.md`) cuando la spec use esos módulos.

No hay biblioteca cerrada de componentes ni engine de email: la estructura
del mailing es la de `15_Mailing.md`, y `components/Newsletter` es la
referencia de cómo se materializa.

## Variante

Elegir una de las variantes de `15_Mailing.md` (sección "Variantes") según
el contenido del brief y registrar en la spec cuál y por qué. Si el
contenido no encaja en ninguna, usar la estructura base y decirlo. No crear
variantes nuevas.

## Semantic Mapping

Asignar el contenido del brief a las partes de la estructura de
`15_Mailing.md`, en su orden:

- **Preheader**: una frase que no repita el titular. Si el brief no da
  material para una frase distinta, redactarla mínimamente desde el
  contenido (nunca inventar un dato) o marcar `[NEEDS CONTENT: preheader]`.
- **Header**: pill de edición (texto de la edición/contexto, si el brief lo
  da) + sello. Si el contenido usa pills sobre conector, header sin pill
  (ver `15_Mailing.md`).
- **Hero**: titular principal en dos tonos (dos líneas, una por tono), bajada
  y el único botón del mail. Uno solo por mail.
- **Bloques**: el contenido restante, cada uno asignado a un módulo de los
  que `15_Mailing.md` admite en mail (lista con chip, columnas, secuencia,
  tarjeta, gráfico con celdas). La regla de cada módulo vive en el paquete;
  la spec solo nombra el módulo y su contenido.
- **Bloque plano navy**: como máximo uno, solo para una cifra destacada o
  para el contacto (ver `15_Mailing.md`).
- **Cierre**: frase de cierre + párrafo de CTA + botón, cuando la variante lo
  usa (ver "Pills sobre conector" en `15_Mailing.md`).
- **Pie**: datos institucionales una sola vez y el link de baja
  (`{{unsubscribe_link}}`). Los datos institucionales salen de la pieza de
  referencia `components/Newsletter/preview.html`, nunca del brief ni
  inventados.

La idea del titular casi nunca llega como una oración ya armada: vive
distribuida en el saludo, la presentación y los diferenciales del brief.
Redactar mínimamente para convertirla en las dos líneas del titular (nunca
inventar un claim ajeno al brief). El titular vive solo en el hero: no
repetirlo como titular interno ni como título de un bloque.

**Reconocer grupos conceptuales (regla general)**: un grupo conceptual
homogéneo es un conjunto de 2 o más puntos sobre un mismo eje temático —
características, beneficios, diferenciales, capacidades, etapas, razones —
aunque llegue en prosa corrida repartida en varias oraciones o párrafos. No
exigir palabras clave: evaluar el sentido. Si hay puntos homogéneos reales,
extraerlos como ítems (título + cuerpo) del módulo que corresponda en lugar
de dejarlos aplanados en un párrafo. Si son pasos ordenados, es una
secuencia; si son paralelos, una lista o columnas (la cantidad de columnas
admitida está en `15_Mailing.md`). Nunca inventar un punto para completar
una grilla: si faltan puntos, cambiar de módulo o dejar el contenido como
cuerpo.

**Datos concretos**: una serie de datos etiqueta→valor (fecha, lugar, cupo,
duración, precio, plazo) no es un grupo conceptual. En la variante de
invitación o anuncio van como datos del evento con los chips que indica
`15_Mailing.md`; en otros casos, como datos o cifra según `07_Datos.md`.

**Íconos**: solo los chips PNG del set propio. Elegir el ícono por su
significado entre las claves de `osa-config.yml#assets.icons` y registrar
en la spec solo el nombre del ícono y el fondo (claro o navy); `build`
resuelve el archivo. No pedir íconos que no estén en el set.

**No-duplicación de datos concretos (regla general)**: un dato concreto
(cifra, fecha, cupo, precio, plazo, capacidad, etc.) que ya quedó
materializado en un bloque de datos no se vuelve a insertar literal en otro
bloque solo para reforzarlo. El cierre puede retomar el concepto o la
urgencia sin repetir el valor. Si repetirlo es realmente necesario para que
un bloque se entienda solo, permitirlo: no aplicar esta regla a ciegas. Esto
se suma a "Nada reiterado" de `15_Mailing.md` (un sello, un botón, el web
una vez).

## CTA

El mail lleva **un solo botón** (`15_Mailing.md`). Resolver el CTA efectivo
antes de escribir la spec:

1. **CTA explícito** (texto + URL en el brief): usarlo tal cual. Tiene
   prioridad absoluta sobre cualquier default.
2. **Sin CTA explícito, pero con invitación clara** a un encuentro humano —
   agendar, coordinar, conversar, reunirse, que alguien del equipo
   cuente/explique/muestre cómo se trabaja, o conocer más mediante un
   encuentro — usar `osa-config.yml#email.defaults.cta` (`label` y `url`)
   como CTA efectivo. Son ejemplos de la intención, no una lista cerrada:
   evaluar el sentido. Una pregunta retórica que ofrece que alguien te
   cuente algo en persona cuenta como invitación.
3. **Sin CTA explícito y sin esa invitación**: el mail no lleva botón.

`generate` decide cuál de los tres casos aplica y escribe el CTA efectivo
(texto + URL) ya resuelto en la spec; `build` no vuelve a evaluar el
contenido, solo consume ese valor. No hardcodear el texto ni la URL del
default en ningún comando: citarlos siempre desde `osa-config.yml`.

**Frase de refuerzo**: si hay CTA válido y el brief aporta una razón
concreta y real para actuar (deadline, cupo limitado, fecha cercana, cierre
de inscripción u otra equivalente), registrarla como refuerzo junto al CTA
(en el párrafo de CTA del hero o del cierre). No inventar urgencia ni tomar
una frase comercial genérica ("no te lo pierdas") como razón: tiene que
haber un hecho concreto. Sin CTA válido no se inventa uno para poder usar el
refuerzo. Si el refuerzo ya dice algo, el cierre no lo repite literal.

**Acción secundaria**: solo si el brief da una acción con **label y URL
propios y explícitos** (nunca inferida de "conocé más" o "seguinos"). Nunca
es un segundo botón: se registra en la spec como link de texto único dentro
del párrafo de CTA, y esa URL no se repite en ningún otro bloque. Si no hay
lugar para ella sin romper "Nada reiterado", omitirla por completo y
reportarlo; no reinsertarla suelta en otro bloque.

## Imágenes

Las únicas imágenes de un mailing OSA son las que admite `15_Mailing.md`:
sello, chips y cristal. `15_Mailing.md` prohíbe fotos, banners hechos como
una sola imagen y el mail entero como imagen. Por eso:

- Un adjunto o imagen del brief es fuente de **contenido** (copy, datos),
  nunca una imagen a insertar. Si el brief pide insertar una foto o banner,
  registrar `[DESIGN CONFLICT: imagen de campaña prohibida por 15_Mailing.md]`
  como pendiente no bloqueante y no incluirla.
- Un email viejo pegado es fuente de contenido, no de identidad visual.
- La spec registra solo qué imágenes del sistema usa (sello, chips por ícono
  y fondo, cristal según `18_Cristales.md`); `build` resuelve archivos y
  URLs.

## Fidelity

- Preservar todo copy, dato, URL y query string proporcionados. Preservar
  literalmente las variables de la herramienta de envío que traiga el brief.
- No inventar contenido. Usar marcadores `[NEEDS CONTENT: ...]`,
  `[NEEDS ASSET: ...]`, `[NEEDS DESIGN DECISION: ...]` y
  `[DESIGN CONFLICT: ...]` solo en la spec.
- No incluir HTML, colores, tamaños, fuentes, paddings ni radios en la spec:
  esos valores viven en el paquete y los toma `build`.

## Output

Crear `docs/osa-email/[slug]/email-spec.md` a partir del template
`osa-email-template`, con:

1. objetivo, audiencia y variante (o estructura base);
2. `Semantic Sections`: lista ordenada siguiendo la estructura de
   `15_Mailing.md` (preheader, header, hero, bloques, bloque navy opcional,
   cierre si aplica, pie), cada entrada con parte, módulo del paquete,
   propósito y contenido;
3. CTA efectivo (texto + URL) y su origen (explícito, default o ninguno);
4. imágenes del sistema que usa la pieza;
5. pendientes, restricciones de contenido y criterios de aceptación.

`email-spec.md` es la única capa intermedia. Nunca reutilizar silenciosamente
una spec anterior. Al finalizar reportar ruta, variante, secciones, CTA,
imágenes y pendientes. No construir el HTML salvo que el flujo sea `direct`.
