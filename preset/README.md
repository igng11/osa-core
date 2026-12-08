# osa-core

Preset mínimo para que Spec Kit gobierne las especificaciones con la identidad OSA RevOps.

## Contenido
- `preset.yml` — manifiesto de integración con Spec Kit.
- `templates/spec-template.md` — plantilla de especificación gobernada por OSA.

La identidad no vive en el preset:
- `../design-system/osa-revops/` — paquete OSA RevOps; `01_Sistema.md` es la fuente de verdad, `tokens.json` los valores y `assets/` los únicos archivos de marca.
- `../design-system/osa-config.yml` — solo conexión: roles de color → tokens, fuentes, formatos y assets `category.key`.

## Cómo usarlo
1. Ejecutar `install-osa.ps1` para copiar `design-system/` al proyecto de destino.
2. Leer `design-system/osa-revops/01_Sistema.md` y el doc del paquete que corresponda al medio antes de generar cualquier pieza.
3. Referenciar roles, tokens, reglas y assets por nombre; nunca copiar valores de marca a una spec.
4. El paquete está en construcción: leerlo en cada corrida, sin asumir valores anteriores.
