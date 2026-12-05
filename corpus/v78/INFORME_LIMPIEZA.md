# Informe de limpieza del corpus (libro v78)

Generado con `tools/corpus/` (extractor de texto visible). Páginas = páginas del PDF.

## Español

- Páginas: 314 · fragmentos: 624 · tipos: {'preliminar': 12, 'indice': 28, 'capitulo': 514, 'referencias': 69, 'siglas': 1}
- Guiones de fin de línea unidos: 514 (dudosos, conservados con guion: 39)
- Extracción exacta (texto vectorial visible): 301 págs.
- **OCR (Tesseract)**: 66–69, 71, 74, 76
- **comprobación de tinta**: 14, 18–21
- **SIN EXTRAER**: 75

### Qué hay que revisar a mano
- Páginas de índice (11–25) en modo de respaldo: 14, 18–21. Están marcadas `tipo: indice` y no deben usarse como fuente clínica.
- Páginas de contenido leídas por OCR o sin extraer: 66–69, 71, 74–76. En OCR las tablas salen aplanadas (sin separar columnas) y puede haber errores de letras (p. ej. SpO₂, subíndices, tildes). **No usar esas páginas para calculadoras ni dosis.**

- Páginas con ≥25 % del texto interno descartado por estar tapado (ediciones por superposición): 58, 73

- Páginas con muy poco texto (portadas, láminas o figuras): 75, 77, 139, 244, 313–314

## Inglés

- Páginas: 315 · fragmentos: 617 · tipos: {'preliminar': 11, 'indice': 30, 'capitulo': 505, 'referencias': 69, 'siglas': 2}
- Guiones de fin de línea unidos: 570 (dudosos, conservados con guion: 36)
- Extracción exacta (texto vectorial visible): 305 págs.
- **OCR (Tesseract)**: 67–71, 75, 77
- **comprobación de tinta**: 19–20
- **SIN EXTRAER**: 76

### Qué hay que revisar a mano
- Páginas de índice (11–25) en modo de respaldo: 19–20. Están marcadas `tipo: indice` y no deben usarse como fuente clínica.
- Páginas de contenido leídas por OCR o sin extraer: 67–71, 75–77. En OCR las tablas salen aplanadas (sin separar columnas) y puede haber errores de letras (p. ej. SpO₂, subíndices, tildes). **No usar esas páginas para calculadoras ni dosis.**

- Páginas con ≥25 % del texto interno descartado por estar tapado (ediciones por superposición): 58, 66, 74, 315

- Páginas con muy poco texto (portadas, láminas o figuras): 34, 76, 78, 139, 236, 273, 313

## Limitaciones conocidas
- Las tablas se reconstruyen con detección de tablas y filas separadas por rayas; si una tabla cambia de página se parte en dos fragmentos.
- Las figuras (imágenes) no aportan texto; solo sus pies de foto.
- La numeración impresa se infiere de la cabecera; en las páginas de apertura de capítulo se calcula con el desfase del capítulo.
- Los fragmentos son de ≈1700 caracteres como máximo y cortan por secciones; un fragmento de tabla puede tener su pie de foto en el anterior.
- Este corpus es un punto de partida para el agente; la verdad clínica sigue siendo el libro y su revisión por anestesiólogos.
