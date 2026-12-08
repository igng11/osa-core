# Feature Specification: [FEATURE NAME]

**Feature Branch**: `[###-feature-name]`

**Created**: [DATE]

**Status**: Draft

**Input**: User description: "$ARGUMENTS"

## Design System Compliance *(mandatory for visual/UI work)*

**Sources of truth**:

- `design-system/osa-revops/01_Sistema.md` — fuente de verdad de la identidad OSA RevOps (marca, composición, componentes y voz); remite al doc de cada medio.
- `design-system/osa-revops/tokens.json` — valores (color, tipografía, espaciado, radios).
- `design-system/osa-config.yml` — solo conexión: roles de color → nombres de token, fuentes, formatos (con su doc guía) y assets `category.key`.
- `design-system/osa-revops/assets/` — recursos visuales aprobados, referenciados desde `osa-config.yml`.

Antes de definir cualquier requisito visual, el agente DEBE inspeccionar las fuentes aplicables. El paquete está en construcción: leerlo en cada corrida y nunca asumir valores.

Reglas:

- `01_Sistema.md` y los docs del paquete gobiernan significado, composición, identidad visual y voz.
- `tokens.json` gobierna los valores literales; `osa-config.yml` solo dice dónde están.
- Los assets declarados en `osa-config.yml` son los únicos assets de marca aprobados.
- No inventar, recrear ni sustituir logos, íconos, ilustraciones u otros assets si existe uno aprobado.
- No copiar valores de marca a la spec: referenciar el rol, el token o la regla del doc del paquete.
- Si un asset necesario no está disponible, marcar `[NEEDS ASSET: ...]`.
- Si el paquete y `osa-config.yml` entran en conflicto, o el pedido contradice OSA, marcar `[DESIGN CONFLICT: ...]` en lugar de sobrescribir el sistema en silencio.
- Si una decisión visual necesaria no está definida en el paquete, marcar `[NEEDS DESIGN DECISION: ...]` en lugar de inventar una regla de marca.
- Literal values defined by the package are constraints, not suggestions: do NOT approximate, reinterpret or substitute them.
- No duplicar el sistema OSA dentro de cada feature spec; listar solo las reglas y assets aplicables.

### Applicable OSA Rules

- [Listar únicamente los docs y secciones de `design-system/osa-revops/` que afectan esta feature]

### Applicable Assets

- [Listar únicamente los assets `category.key` de `osa-config.yml` necesarios para esta feature]

## User Scenarios & Testing *(mandatory)*

<!--
  IMPORTANT: User stories should be PRIORITIZED as user journeys ordered by importance.
  Each user story/journey must be INDEPENDENTLY TESTABLE - meaning if you implement just ONE of them,
  you should still have a viable MVP (Minimum Viable Product) that delivers value.

  Assign priorities (P1, P2, P3, etc.) to each story, where P1 is the most critical.
  Think of each story as a standalone slice of functionality that can be:
  - Developed independently
  - Tested independently
  - Deployed independently
  - Demonstrated to users independently
-->

### User Story 1 - [Brief Title] (Priority: P1)

[Describe this user journey in plain language]

**Why this priority**: [Explain the value and why it has this priority level]

**Independent Test**: [Describe how this can be tested independently - e.g., "Can be fully tested by [specific action] and delivers [specific value]"]

**Acceptance Scenarios**:

1. **Given** [initial state], **When** [action], **Then** [expected outcome]
2. **Given** [initial state], **When** [action], **Then** [expected outcome]

---

### User Story 2 - [Brief Title] (Priority: P2)

[Describe this user journey in plain language]

**Why this priority**: [Explain the value and why it has this priority level]

**Independent Test**: [Describe how this can be tested independently]

**Acceptance Scenarios**:

1. **Given** [initial state], **When** [action], **Then** [expected outcome]

---

### User Story 3 - [Brief Title] (Priority: P3)

[Describe this user journey in plain language]

**Why this priority**: [Explain the value and why it has this priority level]

**Independent Test**: [Describe how this can be tested independently]

**Acceptance Scenarios**:

1. **Given** [initial state], **When** [action], **Then** [expected outcome]

---

[Add more user stories as needed, each with an assigned priority]

### Edge Cases

<!--
  ACTION REQUIRED: The content in this section represents placeholders.
  Fill them out with the right edge cases.
-->

- What happens when [boundary condition]?
- How does system handle [error scenario]?

## Requirements *(mandatory)*

<!--
  ACTION REQUIRED: The content in this section represents placeholders.
  Fill them out with the right functional requirements.
-->

### Functional Requirements

- **FR-001**: System MUST [specific capability, e.g., "allow users to create accounts"]
- **FR-002**: System MUST [specific capability, e.g., "validate email addresses"]
- **FR-003**: Users MUST be able to [key interaction, e.g., "reset their password"]
- **FR-004**: System MUST [data requirement, e.g., "persist user preferences"]
- **FR-005**: System MUST [behavior, e.g., "log all security events"]

*Example of marking unclear requirements:*

- **FR-006**: System MUST authenticate users via [NEEDS CLARIFICATION: auth method not specified - email/password, SSO, OAuth?]
- **FR-007**: System MUST retain user data for [NEEDS CLARIFICATION: retention period not specified]

### Key Entities *(include if feature involves data)*

- **[Entity 1]**: [What it represents, key attributes without implementation]
- **[Entity 2]**: [What it represents, relationships to other entities]

## Success Criteria *(mandatory)*

<!--
  ACTION REQUIRED: Define measurable success criteria.
  These must be technology-agnostic and measurable.
-->

### Measurable Outcomes

- **SC-001**: [Measurable metric, e.g., "Users can complete account creation in under 2 minutes"]
- **SC-002**: [Measurable metric, e.g., "System handles 1000 concurrent users without degradation"]
- **SC-003**: [User satisfaction metric, e.g., "90% of users successfully complete primary task on first attempt"]
- **SC-004**: [Business metric, e.g., "Reduce support tickets related to [X] by 50%"]

## Assumptions

<!--
Only document assumptions that are genuinely low-impact.

Do NOT invent requirements that materially affect:
- feature scope
- users or roles
- persistence
- authentication
- data ownership
- integrations
- destructive behavior
- visual/design-system rules

For those cases use [NEEDS CLARIFICATION: ...] instead.
-->

- [Assumption about target users, e.g., "Users have stable internet connectivity"]
- [Assumption about scope boundaries, e.g., "Mobile support is out of scope for v1"]
- [Assumption about data/environment, e.g., "Existing authentication system will be reused"]
- [Dependency on existing system/service, e.g., "Requires access to the existing user profile API"]
