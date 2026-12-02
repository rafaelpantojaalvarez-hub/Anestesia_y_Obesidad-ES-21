# v78 – Capítulo 7 (ERAS) con las correcciones del autor

- EN: se sustituyen las 11 páginas del capítulo 7 por el PDF corregido enviado por el autor (`Chapter_7_ERAS_Protocols_EN_autor.pdf`, compilado en LaTeX), con `tools/capitulo16/swap_chapter.py` (páginas 140–150).
- ES: no hay fuente LaTeX; el capítulo se recompone con reportlab (`tools/capitulo7/`: `content_es7.py`, `refs7.py`, `typeset7.py`) traduciendo las correcciones del EN. Mantiene 12 páginas (107–118), así que no cambia la numeración del resto del libro. Figuras 7.1 y 7.2 y fotos 7.3/7.4 reutilizadas del libro.
- Índices: `tools/v78/patch_front7.py` actualiza el índice general (ES: 7.4→112, 7.8→116; EN: 7.5→111, 7.6→112, 7.7→113) y las entradas 7.1–7.5 del índice de tablas.
- Cambios de fondo del autor (EN): referencias renumeradas (20; nuevas: McKechnie 2025, El-Boghdadly 2025, Debel/PROSPECT 2026, FDA 2020 y 2025, Calderwood 2022, Regulation (EU) 2024/573, Gan 2025/26), consenso británico 2025 sobre GLP-1, ranitidina reformulada, NVPO (quinta guía), desflurano en la UE, abreviaturas desplegadas, tabla 7.4 con fila nueva, tabla 7.5 ajustada.
- Verificado en línea: aprobación FDA de ranitidina reformulada (24 nov 2025) y existencia de la quinta guía de consenso de NVPO (Gan, Jin, Ayad et al.; publicada en 2025).
- Sin verificar: Reglamento (UE) 2024/573 y la restricción del desflurano desde 2026; PROSPECT 2026 (Debel); resto de datos clínicos nuevos.
- Incoherencia a revisar por el autor: el texto dice «Gan et al., 2025» y la referencia 19 dice 2026.
