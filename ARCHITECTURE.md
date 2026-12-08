# Arquitectura de OSA Core

## Vista general

OSA Core se ubica entre Spec Kit y los proyectos donde se producen documentos reales.

    Spec Kit
       ↓
    OSA Core
       ↓ install-osa.ps1
    Proyecto consumidor
       ↓
    speckit.osa-doc.generate
       ↓
    document-spec.md
       ↓
    speckit.osa-doc.build
       ↓
    document-plan.yml
       ↓
    OSA DOCX Engine + Design System
       ↓
    DOCX editable

## 1. Spec Kit

Spec Kit es infraestructura externa.

Aporta:

- presets;
- extensiones;
- skills/comandos;
- estructura de especificaciones;
- integración con agentes.

El usuario necesita tener `specify` instalado, pero no necesita clonar el repositorio fuente de Spec Kit para utilizar OSA Core.

## 2. OSA Core

Este repositorio es la fuente oficial distribuible de OSA.

Contiene:

    osa-core/
    ├── design-system/
    ├── engines/
    ├── extensions/
    ├── preset/
    ├── tests/
    └── install-osa.ps1

OSA Core no contiene encargos concretos de clientes ni outputs generados.

## 3. `design-system/`: identidad global

La identidad es **OSA RevOps** y vive en el paquete `design-system/osa-revops/`
(fuente de verdad: `01_Sistema.md`; valores: `tokens.json`/`tokens.css`;
piezas de referencia: `components/`; sello, íconos, cristales y chips:
`assets/`). El core no define marca propia ni copia sus valores.

`design-system/osa-config.yml` solo conecta: dice dónde está el paquete, qué
token cubre cada rol que usan los engines (título, cuerpo, tarjeta, línea...),
qué fuentes TTF embeber (`fonts/inter/`) y cómo se llaman los assets
(`category.key`). Si el paquete cambia, el core lo toma sin tocar código.

`design-system/slides/` contiene solo mecanismo: la guía de autoría HTML para
`html-dom` y el Visual Quality Gate.

Esta capa es independiente del tipo de salida.

## 4. `extensions/`: interfaz para agentes

La extensión `osa-doc` expone actualmente:

    speckit.osa-doc.generate
    speckit.osa-doc.build

### `generate`

Convierte un pedido humano en una especificación declarativa:

    pedido
      ↓
    document-spec.md

No implementa todavía el documento.

### `build`

Convierte la especificación en un plan técnico y ejecuta el engine oficial:

    document-spec.md
      ↓
    document-plan.yml
      ↓
    engine DOCX
      ↓
    DOCX

El build default prioriza generación determinista y validación estructural. No realiza QA visual iterativo automáticamente.

## 5. `engines/docx/`: implementación técnica

Contiene el motor reusable que genera Word.

Responsabilidades principales:

- geometría A4/Letter;
- orientación;
- tipografía;
- interlineado;
- colores;
- assets;
- logos;
- cards;
- CTA;
- flujo vertical;
- componentes editables;
- validación de reglas OSA.

El engine no debe inventar identidad.

Los valores de marca se leen del paquete `design-system/osa-revops/` (vía `osa-config.yml`).

## 6. `preset/`: integración con Spec Kit

El preset inserta las reglas OSA dentro del sistema de resolución de templates de Spec Kit.

Su función es hacer que las especificaciones visuales conozcan la fuente de verdad de OSA y no inventen decisiones cuando existe una regla definida.

## 7. Proyecto consumidor

Es el lugar donde ocurre el trabajo real.

Ejemplo:

    propuesta-cliente/
    ├── design-system/
    ├── .osa/
    ├── .specify/
    ├── .agents/
    └── docs/
        └── osa-docs/
            └── propuesta-x/
                ├── document-spec.md
                ├── document-plan.yml
                └── output/

El proyecto consumidor recibe una copia instalable del sistema OSA y produce sus propios documentos.

No modifica la fuente oficial de OSA Core.

## 8. Instalación

`install-osa.ps1` convierte un proyecto cualquiera en un proyecto consumidor OSA.

Si falta `.specify/`, inicializa Spec Kit automáticamente.

Después instala:

    design-system/
    .osa/preset/
    .osa/extensions/osa-doc/
    .osa/engines/docx/

y registra preset y extensión en Spec Kit.

El engine obtiene su propio runtime:

    .osa/engines/docx/.venv/

creado localmente mediante `uv`.

## 9. Separación entre fuente y consumo

La relación correcta es:

    GitHub privado
    igng11/osa-core
           ↓
    checkout local de osa-core
           ↓ install-osa.ps1
    proyecto consumidor
           ↓
    documentos reales

Los cambios permanentes al sistema deben realizarse en el repo oficial `osa-core`.

Los proyectos consumidores reciben esos cambios volviendo a ejecutar el instalador.

## 10. Portabilidad

OSA Core no debe contener:

- rutas absolutas;
- referencias a PCs específicas;
- `.venv`;
- caches;
- DOCX/PDF generados;
- outputs temporales.

Las dependencias externas son:

- PowerShell;
- Git;
- `specify`;
- `uv`;
- un agente compatible con la integración instalada.

El objetivo es que un checkout limpio pueda instalar OSA en un proyecto limpio mediante un único comando:

    .\install-osa.ps1 -TargetProject "C:\ruta\proyecto"
