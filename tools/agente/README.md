# Buscador con citas (`tools/agente`)

> **Vigente (14-dic-2026):** libro v87 y app publicada «Chat y Calculadora Médica» (https://claude.ai/artifact/1K4hC3VB7HMHEMDkBQTiZT, versión 1797219040-63c1: analizador de imágenes siempre activo, PubMed + Claude para lo que el libro no cubre, registro de ensayo activado). Cambios a la página publicada: `web/parches_publicacion/README.md`. Las secciones de abajo conservan el historial (v78) de cómo se construyó.

Búsqueda sobre el corpus limpio del libro **v87** (ES/EN, con Anexo IA; `corpus/v87/`): SQLite FTS5 + BM25, raíz ligera ES/EN, puntuación ponderada por cobertura de términos (IDF). Cada resultado trae la cita: capítulo, sección, página impresa y página PDF.

```bash
cd tools/agente
python3 -I buscador.py --indexar          # reconstruye corpus/v87/indice.sqlite (1769 fragmentos)
python3 -I buscador.py "dosis de sugammadex en obesidad" -k 5
python3 -I evaluar.py 5                   # evaluación con preguntas_prueba.json
```

## Resultado de la evaluación (36 preguntas ES/EN con capítulo esperado)
- 14-dic-2026, corpus v87: acierto@5 36/36 con la hoja ya ampliada (ver la nota de abajo); detección de «no cubierto» 0/2 (misma limitación del buscador léxico; en la app no impide responder: el modelo juzga la cobertura y, si el libro no cubre la pregunta, responde siempre con PubMed + Claude en bloque aparte).
- Acierto@5: **35/36 (97 %)** con la hoja inicial; la pregunta fallida (analgesia multimodal) devolvió cap. 14.6 y 8.7 (anestesia libre de opioides), pertinentes. Amplié el capítulo esperado de esa pregunta (11, 14, 8) y salió 36/36; **esa corrección fue posterior al resultado, así que la cifra honesta es 35/36**. Las preguntas y capítulos esperados los fijé yo y no están validados por el autor.
- **Limitación importante:** el indicador `cubierto` NO separa bien las preguntas fuera del libro (2 de 2 preguntas ajenas, p. ej. cáncer de páncreas, salieron «cubiertas» con cobertura 0.44–0.54, similar a preguntas válidas con 0.46). Por eso el agente debe comprobar que el fragmento responde la pregunta (regla 2 del prompt) y no fiarse del umbral. Pendiente: evaluación con el LLM en el bucle.
- Páginas aún sin extraer: ES p. 75 y EN p. 76 (OCR pendiente).
- Las dosis son del módulo `tools/dosis` (57 entradas verificadas numéricamente ES/EN; **pendiente doble revisión humana**).

## Calculadora web (`web/calculadora_dosis.html`)
Página única, funciona sin internet (se abre con doble clic). Ingresa sexo, peso real y talla → muestra IMC, peso ideal, magro y ajustado → pregunta los inductores → cuadro de dosis. Se regenera con `python3 -I web/generar_web.py`.
`python3 -I web/test_equivalencia.py` comprueba que el JavaScript da exactamente los mismos resultados que la calculadora Python (303 pacientes, 18 fármacos, 9696 resultados). El redondeo es «mitad hacia arriba» (68,25 → 68,3) en ambos.
Estado: las 57 dosis figuran como revisadas por dos anestesiólogos (5-dic-2026, ver `tools/dosis/firmas_revision.json`); la página muestra el aviso permanente «orientación rápida, siempre bajo verificación del operador». Las dosis ingresadas por el operador no están validadas.

## Fármacos fuera del libro (decisión de diseño)
- La página tiene la sección «Otro fármaco que no está en el libro»: el operador ingresa la dosis y su fuente (obligatoria); el código solo multiplica por el peso elegido. La fila sale marcada «NO ESTÁ EN EL LIBRO», con fuente «no verificada por esta página».
- «Preparar consulta para otra IA» arma el texto con peso/talla (sin identidad) para pegarlo en OpenEvidence o Vera Health.
- NO hay conexión automática a esas IA: OpenEvidence no tiene API pública según un artículo de un competidor (EvidenceMD, no verificado con OpenEvidence); Vera Health tiene API con credenciales a solicitud (support@verahealth.ai), sin precio verificado. Una conexión exigiría un servidor propio (la clave no puede ir en la página), acuerdo de uso y que la respuesta se muestre separada, nunca mezclada con las dosis del libro.
