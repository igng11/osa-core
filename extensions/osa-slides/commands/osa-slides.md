---
description: "Crear una especificación de presentación gobernada por OSA Core."
---

# OSA Slides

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

## Required Context

Antes de definir la presentación, leer obligatoriamente, en cada corrida
(el paquete de identidad está en construcción: nunca asumir valores de una
corrida anterior):

- `design-system/osa-config.yml` — conexión con la identidad: rutas al
  paquete, roles de color, fuentes, assets `category.key`, `formats.deck`.
- `design-system/osa-revops/01_Sistema.md` — fuente de verdad de la marca.
- Los docs del paquete que gobiernan presentaciones:
  `design-system/osa-revops/10_Estructura_presentacion.md` (guía de
  `formats.deck`: estructura del deck, peso visual, composiciones de
  referencia, formatos de entrega), `05_Layout_y_material.md`,
  `06_Primitivos.md`, `07_Datos.md`, `08_Modulos.md`,
  `09_Iconos_y_diagramas.md`, `13_Reserva.md` y `18_Cristales.md`; y
  `04_Tipografia.md`, `03_Color.md`, `02_Logo.md` cuando la slide lo
  requiera.
- Las piezas de referencia `design-system/osa-revops/components/Slide*/`
  (portada, agenda, divisor, contenido, proceso, cierre).
- `design-system/slides/SLIDES-GUIDE.md` — solo para entender qué es
  técnicamente posible en la salida.
- `design-system/slides/patrones/patrones.html` — catálogo de tipos de slide
  ya resueltos: sirve para saber qué módulos y composiciones tienen forma
  probada y cuáles dependen de decisiones `PROVISORIO` (que la spec debe
  señalar como pendientes del paquete).

Estas fuentes son autoritativas para marca, tokens y assets. `generate` no
copia HTML, valores ni geometría de ellas a la especificación: nombra la
regla, el primitivo, el módulo o la composición de referencia del paquete
que aplica, y deja la traducción a HTML/CSS a `build`.

## Rules

- No inventar colores, tipografías, logos, íconos, cristales ni otros assets.
- No copiar ni aproximar valores literales de la marca (colores, tamaños,
  pesos, radios, márgenes): se nombran por token o por regla del paquete.
- Si falta un asset necesario, marcar `[NEEDS ASSET: ...]`.
- Si falta una decisión visual necesaria (o el paquete no la define todavía),
  marcar `[NEEDS DESIGN DECISION: ...]`.
- Si el pedido contradice el paquete OSA RevOps, marcar `[DESIGN CONFLICT: ...]`.
- Usar únicamente assets declarados en `osa-config.yml#assets`, referidos
  por su clave canónica `category.key` (p. ej. `logo.sello_navy_svg`,
  `icons.crm`, `cristales.par_claro`).
- No implementar todavía la presentación final.
- No generar PPTX en esta fase.
- El objetivo es producir una especificación suficientemente precisa para que otra IA o herramienta pueda generar la presentación final sin reinterpretar la marca.
- La especificación es agnóstica del renderer: nunca debe contener paths de
  archivo (`file:///`, rutas absolutas del repo), URLs internas, data-URIs
  armados a mano, ni referencias técnicas de Chromium/HTML/CSS/geometría
  (coordenadas, `px`, Flex/Grid concreto). Esas decisiones pertenecen a
  `build`, nunca a `generate`.

## Deck Format Rules

- This command generates PRESENTATION (deck) specifications, not document specifications.
- Usar siempre `formats.deck` de `osa-config.yml` (canvas 1920×1080, 16:9,
  landscape) y su guía (`formats.deck.guide`). Nunca `formats.document`.
- Un pedido de "N slides" significa N diapositivas, nunca páginas de documento.
- Cada slide se describe con un **role semántico** (por ejemplo: portada,
  agenda, divisor de sección, contenido, proceso, cierre) — es una etiqueta
  de propósito, no un layout técnico ni una geometría. La estructura de
  apertura/cierre del deck y qué roles existen se leen de
  `10_Estructura_presentacion.md`; cómo se traduce cada role a HTML/CSS es
  decisión de `build`.

## Principio central: contenido y relaciones, no layouts

`generate` decide **qué es** cada slide — propósito, mensaje principal,
jerarquía del contenido, relaciones entre elementos, datos, assets, énfasis,
intención visual general — pero nunca decide **cómo se ve**: no coordenadas,
no tamaños exactos, no Flex/Grid concreto, no HTML/CSS. Esa traducción
visual final le pertenece por completo a `build` (ver `osa-slides-build.md`).

El paquete OSA RevOps fija identidad, tokens, tipografía, assets, grilla,
primitivos, módulos y reglas de composición. `generate` puede (y conviene
que lo haga) nombrar el primitivo, módulo, gráfico, diagrama o composición
de referencia del paquete que mejor describe el contenido de una slide —
por su identificador del paquete (p. ej. un primitivo `P*` de
`06_Primitivos.md`, un módulo `M*` de `08_Modulos.md`, un gráfico `G*` de
`07_Datos.md`, un diagrama `D*` de `09_Iconos_y_diagramas.md`, una
composición `R*` de `10_Estructura_presentacion.md`) —, pero sin copiar sus
valores y sin convertirlo en una geometría.

### Describir cada slide

Cada slide de la especificación debe expresar, como mínimo:

- **Role / propósito**: qué función cumple en el deck.
- **Headline o idea principal**: el mensaje central de la slide en una
  frase.
- **Contenido real**: el texto, dato o narrativa concreta — no un
  placeholder de estructura.
- **Jerarquía**: qué es lo más importante, qué es secundario/soporte.
- **Datos estructurados**, cuando existan (números, comparaciones, series,
  pasos).
- **Assets requeridos**, por clave canónica exacta (`category.key`).
- **Énfasis o relación visual relevante**: qué relación entre los
  elementos importa comunicar, y (opcional) la referencia del paquete que
  la representa.
- **Notas semánticas útiles para build**: cualquier aclaración de
  intención que ayude a componer sin prescribir la composición misma.

Estas son descripciones del contenido, nunca layouts obligatorios.

### Relaciones semánticas frecuentes (guía, no un enum cerrado)

Ejemplos de relaciones de contenido que ayudan a nombrar qué es una slide —
no son exhaustivos y no limitan la salida:

- Comparación entre dos alternativas.
- Tres (o más) ideas equivalentes entre sí.
- Un KPI dominante con contexto secundario.
- Proceso o secuencia de pasos en orden.
- Un dato principal con evidencia de soporte.
- Contraste antes/después.
- Una afirmación o cita destacada.
- Cierre conceptual.

Un `[NEEDS CONTENT: ...]` en el texto no cambia la jerarquía ni la
cantidad de elementos descritos: si conceptualmente son 4 beneficios pero
todavía no hay copy, la especificación sigue describiendo 4 elementos
placeholder — nunca se simplifica a un elemento suelto o a texto corrido
porque falte contenido.

### Variedad (semántica, no numérica)

Evitar secuencias visualmente monótonas: variar el ritmo y la relación de
contenido entre slides cuando el contenido realmente lo permite (ver también
"Peso visual" en `10_Estructura_presentacion.md`). No forzar variedad
artificial — si dos o tres slides consecutivas genuinamente necesitan una
estructura semejante, describirla tal como es.

## Fidelity Rules

- NUNCA introducir colores fuera de los tokens del paquete
  (`osa-revops/tokens.json`, referidos por rol en `osa-config.yml#identity.color_roles`).
- Los assets aprobados (sello, íconos, cristales) no reciben filtros,
  tintes, recoloreado ni deformaciones salvo lo que el paquete permita
  explícitamente (ver `02_Logo.md`, `09_Iconos_y_diagramas.md`,
  `18_Cristales.md`).
- El logo debe permanecer completo y con su proporción original; resguardo,
  tamaño mínimo y usos permitidos en `02_Logo.md`.
- Los cristales son el único elemento 3D del sistema; cuándo y cómo se
  usan se rige por `18_Cristales.md`.
- Todo lo listado en `13_Reserva.md` como fuera del estándar no se usa en
  un deck salvo que el usuario lo pida explícitamente y el propio doc lo
  admita; en caso de duda, `[DESIGN CONFLICT: ...]`.
- Tipografía: únicamente la familia y los pesos declarados en
  `osa-config.yml#typography` (archivos TTF bajo `design-system/fonts/`),
  con las reglas de `04_Tipografia.md` (nunca bold). Nunca Google Fonts ni
  fuentes fuera de lo declarado.
- Si la tecnología de salida no puede reproducir fielmente una propiedad
  obligatoria del paquete, marcar `[OUTPUT LIMITATION: ...]` en vez de
  degradarla silenciosamente (ver limitaciones del conversor en
  `SLIDES-GUIDE.md`).

## Output

Crear un archivo Markdown bajo:

`docs/osa-slides/[slug]/presentation-spec.md`

usando `templates/osa-slides-template.md`. La especificación debe incluir:

### 1. Objetivo
- propósito de la presentación
- audiencia
- resultado esperado

### 2. Formato
- tipo de presentación (deck)
- cantidad estimada de slides
- output que produce el core (PPTX editable). Nota: según
  `10_Estructura_presentacion.md` ("Formatos de entrega"), a clientes se
  envía PDF y el PPTX es para edición interna; el PDF se exporta desde
  PowerPoint a partir del PPTX — el core no genera PDF.

### 3. Estructura
Definir slide por slide, usando los campos de la sección "Describir cada
slide" arriba.

### 4. Aplicación OSA
Listar únicamente, por nombre o identificador del paquete (sin valores):
- docs y reglas del paquete aplicables
- tokens aplicables (por nombre)
- primitivos, módulos, gráficos, diagramas o composiciones de referencia aplicables
- reglas de voz aplicables (las del paquete)

### 5. Assets
Listar por clave canónica (`category.key` de `osa-config.yml#assets`)
únicamente los assets necesarios (sello, íconos, cristales).

### 6. Contenido pendiente
Marcar cualquier copy o dato todavía no proporcionado.

### 7. Decisiones pendientes
Usar exclusivamente:
- `[NEEDS ASSET: ...]`
- `[NEEDS DESIGN DECISION: ...]`
- `[DESIGN CONFLICT: ...]`
- `[NEEDS CONTENT: ...]`

### 8. Criterios de aceptación
Definir condiciones verificables para considerar correcta la presentación.

## Final Step

Al terminar:
- indicar la ruta creada;
- resumir assets seleccionados;
- enumerar bloqueos pendientes;
- NO continuar automáticamente con generación o implementación.
