# Inter (TrueType de salida)

Derivadas de los woff2 del paquete OSA (`../../osa-revops/fonts/Inter-*.woff2`),
que vienen en CFF y no sirven para embeber en PPTX/DOCX ni para que un PDF
embeba TrueType (ver `osa-revops/14_Documentos_A4.md`).

- Conversión: contornos CFF → cuadráticos con fontTools `cu2qu` (error máx. 1.0
  unidad), tablas `glyf`/`loca` reconstruidas.
- Cada peso es su propia familia, porque OSA nunca usa bold y PowerPoint/Word
  solo distinguen regular/bold dentro de una familia:
  `Inter Light` (300), `Inter` (400), `Inter Medium` (500).
- Mismo subset que el paquete (386 glifos). Faltan, entre otros, `≥` y `≤`.

Si el paquete trae fuentes nuevas, regenerar estas tres desde ahí; no editar
a mano.
