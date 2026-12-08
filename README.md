# OSA Core

OSA Core es el paquete portable que conecta el sistema de diseño OSA RevOps con Spec Kit y sus engines de generación (DOCX, PPTX y HTML de email).

La identidad vive en un único lugar, el paquete `design-system/osa-revops/` (ver `design-system/README.md`); el core solo aporta el mecanismo. Expone tres sistemas independientes, cada uno con su propio output final:

| Sistema | Comandos | Output final |
|---|---|---|
| **OSA Doc** | `speckit.osa-doc.*` | `.docx` editable |
| **OSA Slides** | `speckit.osa-slides.*` | `.pptx` editable (usa HTML/CSS como etapa interna de autoría; el output final sigue siendo PPTX, nunca el HTML) |
| **OSA Email** | `speckit.osa-email.*` | `.html` — el HTML **es** el entregable final (preview con imágenes embebidas + versión de envío con URLs absolutas), no un paso intermedio |

**¿OSA genera HTML?** Sí: OSA Email genera el HTML final del mailing
(600 px, compatible con clientes de correo, según
`design-system/osa-revops/15_Mailing.md`) — nunca una landing page ni
HTML genérico. OSA Slides también usa HTML internamente como etapa de
autoría, pero su output final es PPTX, no HTML. No existe un generador de
HTML genérico ni un sistema `osa-html` separado.

El resto de este README documenta el flujo de **OSA Doc** en detalle,
como ejemplo representativo del patrón generate → build → direct que
comparten los tres sistemas. Para el detalle propio de Slides o Email, ver
`extensions/osa-slides/commands/` y `extensions/osa-email/commands/`
respectivamente.

Flujo de OSA Doc (dos etapas):

    pedido
      ↓
    speckit.osa-doc.generate
      ↓
    document-spec.md
      ↓
    speckit.osa-doc.build
      ↓
    document-plan.yml
      ↓
    OSA DOCX Engine
      ↓
    DOCX editable

## Requisitos

En la PC deben estar disponibles:

- Git.
- PowerShell.
- Spec Kit, con el comando `specify` disponible en `PATH`.
- `uv`, disponible en `PATH`.
- Node.js y pnpm en `PATH` (engine `html-dom` de OSA Slides).
- Codex, Claude Code u otro entorno de agente compatible con las extensiones/skills instaladas por Spec Kit.

No es necesario instalar manualmente Python ni las dependencias del engine DOCX.

## Obtener OSA Core

El repositorio es privado porque contiene la identidad y los assets de OSA RevOps.

Comandos:

    git clone https://github.com/igng11/osa-core.git
    cd osa-core

## Instalar OSA en un proyecto

El proyecto destino puede estar vacío.

Ejemplo:

    .\install-osa.ps1 -TargetProject "C:\ruta\al\proyecto"

Si el proyecto todavía no está inicializado con Spec Kit, el instalador lo hace automáticamente.

Por defecto instala la integración Codex. Para instalar con Claude Code:

    .\install-osa.ps1 -TargetProject "C:\ruta\al\proyecto" -Integration claude

Si el proyecto ya tiene Spec Kit inicializado, el instalador usa los comandos oficiales de Spec Kit (`specify integration install` / `specify integration use`) para asegurar que la integración solicitada quede instalada y activa, sin reinicializar el proyecto.

El instalador:

1. Inicializa Spec Kit (con la integración elegida) cuando falta `.specify/`.
2. Copia la identidad OSA RevOps (`design-system/osa-revops/`, sin muestras), `osa-config.yml`, las fuentes Inter TTF y el mecanismo de slides.
3. Instala el preset OSA Core.
4. Instala las extensiones `osa-doc`, `osa-slides` y `osa-email`.
5. Instala el engine DOCX con su `.venv` local (uv: PyYAML, python-docx, Pillow).
6. Instala el engine `html-dom` de slides (Node + pnpm + Chromium) y lo verifica generando un PPTX de prueba.

Después de la instalación, el proyecto consumidor contiene aproximadamente:

    proyecto/
    ├── design-system/
    ├── .osa/
    │   ├── preset/
    │   ├── extensions/
    │   └── engines/
    │       ├── docx/
    │       │   └── .venv/
    │       └── html-dom/
    ├── .specify/
    ├── .agents/
    └── docs/

El runtime `.venv` es local al proyecto consumidor. No se distribuye ni se versiona en Git.

## Modo directo (uso recomendado)

Para la mayoría de los casos, alcanza con un solo comando:

    $speckit-osa-doc-direct Crear una propuesta comercial de 4 páginas para ACME usando estos archivos.

Este comando encadena automáticamente `generate` y `build`: genera la
especificación, toma su slug sin que el usuario tenga que copiarlo, y
construye el DOCX. `document-spec.md` y `document-plan.yml` siguen
generándose internamente como artefactos normales; el modo directo no
elimina esas capas, solo evita tener que invocarlas por separado.

Si `generate` encuentra un bloqueo estructural real (por ejemplo un
`[DESIGN CONFLICT: ...]` sin resolver), el modo directo se detiene ahí y
reporta el motivo, sin llegar a construir el DOCX.

## Modo avanzado: generate y build por separado

Para revisión, debugging o mejora del sistema, `generate` y `build` siguen
disponibles como comandos independientes, exactamente como antes.

### Generar una especificación

Abrir el proyecto consumidor en el agente y ejecutar:

    $speckit-osa-doc-generate Crear una propuesta comercial de 4 páginas para...

El sistema lee `design-system/` y crea:

    docs/osa-docs/<slug>/document-spec.md

La especificación define:

- objetivo;
- formato;
- estructura;
- aplicación de OSA;
- assets;
- contenido pendiente;
- decisiones pendientes;
- criterios de aceptación.

Esta etapa no genera el DOCX.

### Construir el DOCX

Con una especificación existente:

    $speckit-osa-doc-build <slug>

Ejemplo:

    $speckit-osa-doc-build propuesta-comercial-osa-partner

El build default:

1. Lee `document-spec.md`.
2. Conserva placeholders cuando corresponde.
3. Genera `document-plan.yml`.
4. Ejecuta el engine OSA Doc instalado.
5. Valida estructuralmente el resultado.
6. Genera el DOCX editable.
7. Termina.

El build default NO realiza QA visual iterativo, no entra en ciclos render → corrección → render y no depende de Word o LibreOffice para completar la generación.

Los outputs quedan bajo:

    docs/osa-docs/<slug>/output/

## Qué pertenece a OSA Core

### `design-system/`

Fuente de verdad global de identidad OSA:

- colores;
- tipografías;
- assets;
- reglas;
- formatos;
- voz.

### `extensions/`

Interfaz para agentes. Cada sistema (`osa-doc`, `osa-slides`,
`osa-email`) es su propia extensión, con el mismo patrón
`generate` / `build` / `direct`:

    speckit.osa-doc.{generate,build,direct}      → .docx
    speckit.osa-slides.{generate,build,direct}   → .pptx
    speckit.osa-email.{generate,build,direct}    → .html (final, HubSpot)

### `engines/docx/`

Implementación técnica reutilizable para convertir `document-plan.yml` en un DOCX editable.

### `preset/`

Integración del sistema de diseño OSA con Spec Kit.

### `install-osa.ps1`

Instalador portable. No depende de rutas absolutas ni de una ubicación específica del repositorio.

## Actualizar OSA Core

Actualizar el checkout:

    git pull

Después volver a ejecutar:

    .\install-osa.ps1 -TargetProject "C:\ruta\al\proyecto"

La instalación es idempotente: puede ejecutarse nuevamente para actualizar OSA sin recrear innecesariamente el entorno local.

## Desarrollo y tests

Tests principales:

    .\tests\install-osa.tests.ps1
    .\tests\install-osa-integration.tests.ps1
    .\tests\portability.tests.ps1
    .\tests\osa-doc-direct.tests.ps1
    .\tests\osa-doc-build-policy.tests.ps1

Tests del engine:

    uv run --with PyYAML --with python-docx --with Pillow python -m unittest tests/test_engine.py

## Portabilidad

OSA Core puede clonarse en otra PC y ejecutarse desde cualquier ruta.

No deben versionarse:

- `.venv/`
- `__pycache__/`
- `*.pyc`
- DOCX generados
- PDF generados
- outputs temporales

Los assets del design system sí forman parte del repositorio privado oficial.

## Arquitectura

Ver `ARCHITECTURE.md`.
