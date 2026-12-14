# Cambios a la app publicada «Chat y Calculadora Médica» (14-dic-2026)

App pública: https://claude.ai/artifact/1K4hC3VB7HMHEMDkBQTiZT (slug `0285a9e9-25ba-45a0-b3d7-b58c3b3aff9e`).
Versión vigente: **1797254585-d598** (libro v88; analizador de imágenes v3 con sus criterios ya en el Anexo IA A2.13–A2.16). Para pasar de v87 a v88 sobre el index vivo: `python3 -I patch_v88.py vivo.html index.html` (34 «v87» → «v88») y republicar `corpus_v79.js`, `criterios_imagen.js` y `criterios_ampliados.js` regenerados.

La página publicada (`index.html`) lleva el logo incrustado y sale de `assets_privados/`, que **no se versiona** (repositorio público). Por eso aquí no está el `index.html`, sino los scripts que le aplicaron los cambios del 14-dic sobre la versión del 13-dic (1797178022-ed00). Para republicar: descargar el `index.html` vigente del artifact, aplicar el cambio nuevo y publicar con `base_version` = versión viva. Ojo: los generadores de `..` (`generar_combo.py`, `chat.js`) producen una versión ANTERIOR de la app (prototipo v78); no regenerar la página con ellos.

## Orden de aplicación (sobre el index.html del 13-dic)
```bash
python3 -I patch_tema.py index_13dic.html paso1.html     # modo nocturno 20:00–06:00, contraste y colores fijos
python3 -I patch_v87.py paso1.html paso2.html            # etiquetas y citas «v80» -> «v87»
python3 -I patch_descargas.py paso2.html paso3.html      # «Descargar CSV» con la capacidad downloads
python3 -I patch_ensayo_reglas.py paso3.html paso4.html  # el chat responde siempre (su parte del registro de ensayo quedó anulada)
python3 -I patch_quitar_ensayo.py paso4.html index.html   # quita el registro de ensayo (autor, 14-dic-2026)
```
Hasta `patch_descargas.py` (más la guarda del corpus) el resultado es idéntico a la versión 1797218180-cc37; con `patch_ensayo_reglas.py` aplicado sobre ese index vivo se publicó la 1797219040-63c1 (14-dic-2026).

## Qué hace cada uno
- `patch_tema.py`: tema oscuro automático de 20:00 a 06:00 (hora del dispositivo), botón ☾/☀ junto al idioma (la elección manual dura hasta el próximo cambio), modo día al imprimir. Texto sobre el acento con `--on-ac` (de noche #10151c sobre #6db0f2 = 8,0:1). Aviso inicial y herramienta de imágenes con variables (`--img-*`, `--ok`, `--hair`) en lugar de colores fijos.
- `patch_v87.py`: «v80» -> «v87» en textos, prompt del chat y citas; las citas de la calculadora (escritas «v78» en DATA) se muestran como «v87»; aviso de dosis «tablas iguales de la v78 a la v87», con la fecha de la revisión del 5-dic. Incluye un ajuste del corpus en el navegador que **solo actúa si la etiqueta aún dice v80** (con el `corpus_v79.js` actual, generado desde `corpus/v87`, no cambia nada; evita sumar dos veces +1 a la página PDF).
- `patch_descargas.py`: el botón «Descargar CSV» del registro de ensayo usa `claude.use('downloads')` (la capacidad `downloads: true` ya está declarada en el artifact). 
- `patch_ensayo_reglas.py` (pedido del autor): el registro de ensayo queda **siempre visible y activado** (guardar caso, descargar/copiar CSV, borrar; versión del registro «ensayo 2.1 · libro v87»), y la regla 2 del chat obliga a seguir con la 2b: si el libro no cubre la pregunta, responde siempre con PubMed + Claude en el bloque «FUERA DEL LIBRO». El analizador de imágenes ya estaba activo (reglas 5–5c del prompt).

## Archivos de la app que sí están en esta carpeta
- `../corpus_v79.js`: nombre histórico; contenido = `corpus/v87` (`../generar_corpus_js.py`). Publicado en 1797218180-cc37.
- `../criterios_imagen.js`: generado por `../criterios_imagen.py` (atlas A2 v87: ES págs. 285–306, EN 283–304). Publicado.
- `../anexo_a1.js`: sin cambios.

## Verificación hecha
- Corpus: 1586 de 1769 fragmentos coinciden con su página del PDF v87 (el resto, tablas y pies de figura leídos en otro orden); por página, mediana de coincidencia 0,99 en ES y EN.
- Citas de la calculadora: tablas 4.2, 7.2, 8.2, 14.2, 16.6 y 17.4 en la misma página impresa en la v87.
- Playwright: día (14:00) y noche (21:00) sin errores; descarga aceptada, cancelada y sin capacidad.
- Playwright (1797219040-63c1): registro de ensayo visible al abrir, «Caso guardado», CSV `ensayo_calculadora_AAAA-MM-DD.csv` con la versión «ensayo 2.1 · libro v87», sin errores.

- `patch_quitar_ensayo.py` (autor, 14-dic-2026): la herramienta ya no está en ensayo (validada por 5 especialistas y autorizada). Quita la tarjeta «Registro de ensayo / Trial log» con sus preguntas, sus textos ES/EN y su lógica (guardar caso, CSV). Publicado sobre el index vivo 1797219040-63c1 → **1797224581-8f4c**. Playwright: sin errores de página, sin «ensayo/trial» en el texto, calculadora y cambio a EN funcionan. El registro había reaparecido porque `patch_ensayo_reglas.py` (pedido el 14-dic) lo dejó siempre visible.
- 14-dic-2026: borradas por orden del autor las versiones viejas de la herramienta (artifacts «Calculadora IA Anestesia y Obesidad», «Calculadora Anestesia y Obesidad», «Chat Anestesia y Obesidad»). Única vigente: 1K4hC3VB7HMHEMDkBQTiZT. Comprobado que sus archivos corpus_v79.js, anexo_a1.js y criterios_imagen.js son idénticos (sha256) a los del repo (v87).

- `patch_analizador_v3.py` (autor, 14-dic-2026: «que el analizador no falle nunca»): tipos nuevos **ECG** y **Ecografía abdominal**; códigos ampliados de RX (neumotórax a tensión, cardiomegalia, mediastino/aorta, masa o nódulo, tubo mal posicionado) y POCUS pulmonar; criterios ampliados por tipo (`../criterios_ampliados.js`, generado con `../criterios_ampliados.py`, fuentes con PMID, umbrales sin verificar marcados [PV]); láminas de referencia SINTÉTICAS de ECG (`../ref/ecg_*.png`, `../laminas_ecg.py`) enviadas junto a la imagen cuando el tipo es ECG (solo si caben en el límite de imágenes); objeto `ecg` en el JSON y comprobación por reglas en la app (`ecgReglas`), que baja la confianza si no coincide con la IA; `tipo_detectado` en modo automático ahora lista todos los tipos (antes faltaban rx, vasc, fast, vexus). Publicado sobre 1797224581-8f4c → **1797227676-0566**. Playwright con `sample` simulado: 3 lecturas, 4 imágenes por lectura (ECG + 3 láminas), informe con «Criterios ECG», sin errores; 12 casos de reglas correctos (FA, BAV 1, Mobitz I, 2:1, BAV 3, BRIHH, bifascicular, HAI, flutter, TSV, TV, normal).

- `patch_monitor.py` (autor, 14-dic-2026): tipo de imagen **«monitor»** (monitor multiparámetro y máquina de anestesia), primero en los botones. Acepta fotos y **videos** (3 fotogramas al 20/50/80 %; los .MOV HEVC que el navegador no decodifica dan un aviso). La IA rellena el objeto `monitor` (FC, ritmo, PA, SpO2, pleth, EtCO2, forma de capnografía, Vt, presiones, PEEP, FiO2/FeO2, agente y CAM, BIS/PSI/SR, temperatura, neumoperitoneo); la app toma la mediana de las 3 lecturas (`monMediana`) y aplica las reglas de acción del autor (`monReglas`: hipotensión según BIS/PSI, hipertensión, bradicardia + hipotensión, desaturación de paciente a máquina, capnografía, presiones, PEEP en laparoscopia, CAM). Informe: valores leídos, problemas, ACCIONES SUGERIDAS numeradas. Publicado sobre 1797254585-d598 → **1797259293-6439**. Pruebas: 11/11 casos de reglas (node), Playwright con `sample` simulado y video sintético sin errores.
- `patch_v89.py` (14-dic-2026): etiquetas v88 → v89 y la fuente del informe del monitor cita «Libro v89, Anexo A2.17» (tabla A2.29). Con `corpus_v79.js` (corpus/v89), `criterios_imagen.js` y `criterios_ampliados.js` regenerados. Publicado sobre 1797259293-6439 → **1797259823-3968**.
- `patch_v90.py` (autor, 14-dic-2026): v89 → v90 y dosis confirmadas en `monReglas`: atropina 0,6 mg inicial titulada hasta 1 mg por dosis, máximo 3 mg; hioscina 5 mg en bolo inicial titulada hasta 20 mg; nitroprusiato 0,3–10 µg/kg/min (ficha FDA, DailyMed). Publicado sobre 1797259823-3968 → **1797260894-b73d**. node: 11/11 casos y sintaxis OK.
