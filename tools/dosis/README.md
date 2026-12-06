# Tablas de dosis del libro v78 (transcripción + verificación + calculadora borrador)

Flujo: `extraer_tablas.py` (PDF → tablas, ES y EN) → `datos_dosis.py` (transcripción estructurada hecha a mano desde el libro) → `verificar.py`
(comprueba que los números transcritos coinciden con los de las celdas de AMBAS ediciones y genera `dosis_v78.json`, `VERIFICACION_AUTOMATICA.md`
y `REVISION_DOSIS.md`) → `calculadora.py` + `test_calculadora.py` (aplica las dosis por kilo al descriptor de peso que indica el libro).

Estado: 57 entradas transcritas (cap. 4, 7, 8, 14, 15, 16 y 17); las 57 coinciden numéricamente en ES y EN. **Ninguna está revisada por humanos**:
quedan como `revisado` cuando `firmas_revision.json` registra dos revisores (5-dic-2026) y además pasan la verificación automática ES+EN; si no, la calculadora muestra «NO VALIDADO CLÍNICAMENTE».
La comprobación automática verifica los NÚMEROS; la asignación de cada número a su fármaco, unidad, descriptor y condición la hicieron personas/modelo
leyendo la tabla y debe verificarla un clínico.

Regenerar: `python3 -I extraer_tablas.py es ../../Anestesia_y_Obesidad_ES_v78.pdf tablas_es.json` (igual para EN) y `python3 -I verificar.py`.
