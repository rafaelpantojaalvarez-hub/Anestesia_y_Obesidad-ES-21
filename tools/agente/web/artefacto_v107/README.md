# Artefacto de Claude igualado a la app propia (v107)

`python3 -I armar_artefacto.py` genera `dist/` (no se versiona) desde `../publicada_v106/index.html` aplicando SOLO los pasos de `../cloudflare_v106/armar.py` que no necesitan servidor propio ni API propia.
Se publica como parche sobre el artefacto vivo (1797857999-d36f): index.html, corpus_v79.js, anexo_a1.js, manifest.json, 3 js nuevos y 3 videos + 3 carátulas nuevos.

Incluye: datos del libro v107 (ondansetrón 4 mg, máx. 8 mg), orden de la página (pesos bajo datos del paciente, parámetros ventilatorios, sección 2 de fármacos, «Calculadora médica»), sin «opcional», pie del autor, abre siempre en la página inicial, «+» de una sola elección (imagen/video/texto) con adjuntos ordenados y pegar en toda la ventana, fuentes sin repetir, cierre «Diagnóstico sugerido definitivo / Conductas», regla de no decir que libro y guías se contradicen, orden de respuesta libro → FUERA DEL LIBRO, videos nuevos (VTI TSVI, videolaringoscopio, antro parte 2), barra de cirugía bariátrica solo en panel.

NO incluye (requiere servidor propio): memoria del servidor y su botón con clave, agregar imagen/video en POCUS, fotos de la web en el chat, ClinicalTrials/JAMA/Cochrane vía Worker, dictado con transcripción en servidor, voz del navegador (retirada en el artefacto), límites y reintentos del shim (max_tokens 8192, continuación).

## Conectores nativos (agregados 27-dic)
`buscar_jama` / `buscar_cochrane`: PubMed del usuario filtrado por revista (fuentes-artefacto.js). `buscar_ensayos`: conector «Clinical Trials» del usuario (ensayos-artefacto.js). Al publicar: DECLARAR primero `mcp` con los servidores PubMed (search_articles, get_article_metadata) y «Clinical Trials» (search_trials); luego publicar. Corrige además la lectura de PMID del conector ({"pmids":[...]}).
