# v102 (19-dic-2026): sugammadex con peso corregido en la app publicada

Decisión del autor: el sugammadex SIEMPRE se calcula con el peso corregido (peso ideal + 40 % del exceso de peso = peso ajustado PA). Si PT ≤ PI, peso real.
Aplicado con `edit_version` sobre el index vivo (1797704139-939a → **1797704572-d8e7**) y luego `publish_files` de `corpus_v79.js` (corpus/v102) y `anexo_a1.js` → **1797704579-ed37**. Reemplazos (cada ancla única):
1. DATA: `"peso": ["total"], "regimenes": [{"tipo": "bolo", "condicion": "TOF ≥ 2"` → `"peso": ["ajustado"], …`
2. Nota ES/EN de la fila (`Dosis con peso ajustado se han estudiado; …`) → «Siempre con peso corregido (…); la ficha técnica indica el peso total. Monitorización cuantitativa obligatoria».
3. `calcular()`: tras `var descs = descPara(e.peso); …` se añade `if (e.id === '8.2/sugammadex' && d.PI >= d.PT) d.PA = d.PT;`.
4. Prompt del chat: antes de `'\n\n(A continuación, la conversación.)'` se añade la «REGLA SUGAMMADEX» (siempre peso corregido; usar calcular_dosis; mostrar el peso usado; aclarar que la ficha técnica dice peso total; monitorización cuantitativa).
No cambiadas: las ≈34 etiquetas «v101» en pantalla del index (como en v99). No probado en el navegador contra el modelo real (solo calc.js == Python en 303 pacientes con `test_equivalencia.py`).
