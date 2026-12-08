# design-system

La identidad de OSA Core es **OSA RevOps**. El core no define marca propia.

| Ruta | Qué es |
|---|---|
| `osa-revops/` | Paquete del sistema de diseño OSA RevOps, tal como sale de su fuente. `01_Sistema.md` es la fuente de verdad; `tokens.json`/`tokens.css` los valores; `components/` piezas de referencia; `assets/` sello, íconos, cristales y chips de email. **En construcción**: los comandos lo leen en cada corrida y no asumen valores. |
| `osa-config.yml` | Conexión entre el paquete y los engines: rutas, roles de color → nombre de token, fuentes, assets `category.key`, formatos. No copia valores. |
| `fonts/inter/` | Inter en TrueType para PPTX/DOCX/PDF, derivada del paquete (ver su README). |
| `slides/` | Mecanismo de autoría HTML para el engine `html-dom` y el Visual Quality Gate. |

## Actualizar la identidad

Reemplazar `osa-revops/` por la versión nueva del paquete. Las muestras
(`osa-revops/exports/`, `osa-revops/assets/Muestras/`) quedan fuera de git y
no se instalan. Si el paquete agrega o renombra assets o tokens, actualizar
solo los nombres en `osa-config.yml`.

## Docs del paquete por medio

- Slides: 05, 06, 07, 08, 09, 10, 13, 18 y `components/Slide*`.
- Documentos A4: 14 (y `components/PortadaA4`, `ContenidoA4`, `OnePagerA4`).
- Email: 15, 17, 12 y `components/Newsletter`, `components/Firmas`.
