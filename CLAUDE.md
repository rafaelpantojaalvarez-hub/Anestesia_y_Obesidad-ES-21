# Instrucciones para Claude (leer al iniciar un chat nuevo)

Este repositorio contiene el libro **Anestesia y obesidad** (español) y **Anesthesia and Obesity** (inglés), en PDF. El autor (Dr. Rafael Pantoja) pide cambios por chat; se aplican **siempre en ambos libros**.

## Versión de trabajo
- Archivos vigentes: `Anestesia_y_Obesidad_ES_vNN.pdf` y `Anesthesia_and_Obesity_EN_vNN.pdf` (hoy **v103**, con el «Anexo IA» al final y QR a los videos POCUS; desde el 11-dic-2026 el autor solo nutre el Anexo IA; desde el 12-dic vuelve a numerar: cada ronda de cambios sale como versión nueva; ver `README.md` para el número y el historial).
- Trabajar SIEMPRE sobre la última versión. No usar versiones anteriores.

## Flujo obligatorio por cada cambio
1. Aplicar el cambio en ES y EN sobre la última versión.
2. Guardar como versión NN+1 (`..._v(NN+1).pdf`, ambos idiomas), **eliminar** los PDF de la versión anterior (`git rm`; quedan en el historial) y actualizar `README.md` (versión actual, nº de páginas, fila nueva en el historial de cambios, próxima versión).
3. Commit y push a la rama de desarrollo de la sesión **y a `main`** (`git checkout main && git merge --ff-only <rama> && git push origin main`, luego volver a la rama).
4. Enviar los dos PDF al autor por el chat (herramienta SendUserFile, `display: attach`).
5. Si una corrección pertenece a un cambio recién hecho y el autor dice "en la misma versión", rehacer esa versión en vez de crear otra.
6. Antes de dar por bueno: renderizar las páginas tocadas con `pdftoppm` y mirarlas.

## Preferencias del autor
- Respuestas concretas, sin afirmar lo que no esté verificado; en español.
- Temas médicos con revisiones de 2022 en adelante; preguntar si quiere un PowerPoint del tema (por ahora ha dicho que no para el libro).
- Imágenes: tamaño mediano y nítidas; sin pie de foto/número salvo que lo pida. Si inserta contenido que no cabe, usar una página nueva **sin número impreso** para no alterar la numeración ni el índice.
- Pies de foto en versalitas "FIGURA n.m." con fuente del libro; en EN traducir.
- Enviar al autor SOLO los dos libros (ES y EN); no enviar capítulos sueltos salvo que lo pida.
- Decir con claridad lo que no pudo verificarse (p. ej. citas).

## Cómo se editan los PDF (no hay archivo fuente)
- Python con `pypdf` (`PdfWriter(clone_from=...)`, nunca actualización incremental) y `reportlab` para dibujar texto/figuras. Usar `python3 -I`.
- Cada página son «tiras» (formularios `fzFrmN`, ver `tools/strips3.py`) con una matriz de desplazamiento; se reubican cambiando matrices o reescribiendo el contenido de la página.
- Fuente del libro: TeX Gyre Pagella. Instalar `fonts-texgyre` (apt) y convertir con `tools/otf2ttf.py` (requiere `pip install fonttools`) para usarla en reportlab.
- Márgenes: texto en x 76–511 pt (páginas pares) y 84–519 pt (impares); cabecera en y≈787 desde abajo.
- `pdftotext` sobre el libro completo se cuelga: usar páginas sueltas (`-f N -l N`) con `timeout`.
- Scripts de referencia: `tools/capitulo17/` (capítulo completo: contenido, composición, figuras e integración) y `tools/ejemplos/` (inserciones de figuras, pies, apartados nuevos, figura vectorial). Son ejemplos con rutas del entorno anterior: hay que adaptarlos.
- Pendientes y notas de revisión: sección final de `README.md`.

## REGLA FIJA DE DOSIS (autor, 19-dic-2026) — no perder en ninguna versión futura
- **Sugammadex: SIEMPRE peso corregido = peso ideal + 40 % del exceso de peso** (PI + 0,4 × (PT − PI) = «peso ajustado» PA de la calculadora), con cualquier IMC y para 2, 4 y 16 mg/kg; si PT ≤ PI, peso real. La ficha técnica dice peso total: se menciona, pero no se usa. Aplica a tabla 8.2, tabla 12.1 (+ párrafo), §8.6, §8.8, §15.5.4, A1.2 (PA/AdjBW), A5.2, calculadora (`datos_dosis.py`, `calculadora.py`, `calc.js`, DATA del index vivo), regla SUGAMMADEX del prompt del chat y corpus. Cualquier versión nueva debe partir de la v102 o reaplicar `tools/v102/fix_body102.py` y `tools/anexo_ia/build_corpus_v102.py`; no revertir a «peso total».

## Anexo IA y herramienta de IA (vigente: libro v103)
- El anexo (A1–A5) se genera con `tools/anexo_ia/` (content_es.py, content_en.py, figs_anexo.py, typeset_anexo.py, integrate_anexo.py).
- **Corpus vigente: `corpus/v103/`** (v103 = v102 + ondansetrón NVPO 8 mg IV dosis única antes de la inducción, decisión del autor 20-dic-2026; `build_corpus_v103.py`; PDF con `tools/v103/fix_body103.py`; mismas páginas). **Corpus anterior: `corpus/v102/`** (v102 = v101 + regla del sugammadex con peso corregido; `build_corpus_v102.py`; mismas páginas).
- **Corpus anterior: `corpus/v101/`** (v101 = v100 con la Figura 1.14 sustituida por la figura propia del autor, sin rediseño; BPD/DS 35–45 %+; ES IMG/IMM/PTP; PDF con `tools/v101/insert_figura.py` sobre la v99; `build_corpus_v101.py`).
- **Corpus anterior: `corpus/v100/`** (v100 = v99 + Figura 1.14 «Algoritmo de Buchwald modificado 2026» en página nueva sin número (pdf 45, tras la pág. 18); numeración PDF +1 desde la 45; PDF con `tools/v100/insert_figura.py` sobre la v99; `build_corpus_v100.py`; ES 385/EN 386 págs.).
- **Corpus anterior: `corpus/v99/`** (v99 = v98 + ketamina IV inducción 1–2 mg/kg PM y propofol inducción 1,5–2,5 mg/kg PM; `build_corpus_v99.py` sobre corpus/v98; PDF con `tools/v99/fix_body99.py` aplicado a la v98, que además repone las correcciones del cuerpo de la v93 que las v96–v98 habían perdido: **construir siempre con fix_body99/fix_body93**; app 1797606490-6e9a con `patch_v99_dosis.py`).
- **Corpus anterior: `corpus/v98/`** (v98 = v97 + A2.20 más casos reales de monitoría del autor: `content_a2_casos2.py`, `build_corpus_v98.py`, imágenes `img/ref_mon_*.jpg`; ES 384/EN 385 págs.; app 1797482845-d613 con `patch_v98.py` y lámina `ref/ref_monitor2.jpg`; build: `build.sh` (sin fix_body), luego `CORPUS_DST=/tmp/w/c80 build_corpus_v80.py` → `build_corpus_v98.py`).
- **Corpus anterior: `corpus/v97/`** (v97 = v96 + A2.19 POCUS-VExUS, Doppler de la arteria renal normal: `content_a2_vexus.py`, `build_corpus_v97.py`; ES 380/EN 381 págs.; QR a 3 videos; app 1797465609-5f12 con `patch_v97.py`, videoteca 1797465024-2b77; build: `build.sh` (sin fix_body) y luego `CORPUS_DST=/tmp/w/c80 build_corpus_v80.py` → `build_corpus_v97.py`).
- **Corpus anterior: `corpus/v96/`** (v96 = v95 + A2.18 casos reales de referencia del autor: 5 fotos y 1 video de monitoría y diafragma; `build_corpus_v96.py`; `tools/anexo_ia/content_a2_fotos.py`; ES 377/EN 378 págs.; A3–A5 +5 págs.; app 1797463772-f7fe: `patch_v96.py` con láminas `ref_monitor.jpg`/`ref_diafragma.jpg`; build: `build.sh` y luego `CORPUS_DST=/tmp/w/c80 build_corpus_v80.py` → `build_corpus_v96.py`).
- **Corpus anterior: `corpus/v95/`** (v95 = v94 + A1.9 bupivacaína epidural, tabla A1.8; `build_corpus_v95.py`; `tools/v95/patch_content95.py`; A2 +1 pág.; QR/págs. del analizador +1; app: `patch_v95_bupivacaina.py`; build: `build.sh` → `fix_body93.py`).
- **Corpus anterior: `corpus/v94/`** (v94 = v93 + A1.8 antibióticos terapéuticos; `build_corpus_v94.py`; A2 +1 pág.; build: `build.sh` → `tools/v92/fix_body93.py`).
- **Corpus anterior: `corpus/v93/`** (v93 = v92 + decisiones de dosis del autor; `build_corpus_v93.py`; cuerpo editado con `tools/v92/fix_body93.py`; `tools/agente/buscador.py` y los `generar_*` deben apuntar a la versión vigente: revisar al subir de versión).
- **Corpus anterior: `corpus/v92/`** (v92 = v91 + correcciones de dosis del 15-dic-2026; `build_corpus_v92.py`; `tools/v92/fix_body.py`).
- **Corpus anterior: `corpus/v91/`** (v91 = v90 con el bolo inicial de labetalol de 20 mg en la tabla A1.1; `build_corpus_v91.py`; construcción completa: `build.sh` = v78 + typeset_anexo + integrate_anexo → add_qr → add_colaboradores, ver README v91).
- **Corpus anterior: `corpus/v90/`** (v90 = v89 con las dosis de la tabla A2.29 confirmadas por el autor; `build_corpus_v90.py`).
- **Corpus anterior: `corpus/v89/`** (v89 = v88 + A2.17 monitor multiparámetro y máquina de anestesia, `content_a2_monitor.py`; mismo flujo que la v88 con `build_corpus_v89.py`). Lo de abajo sobre v88 queda como historial.
- **Corpus anterior: `corpus/v88/`** (v88 = v87 + A2.13–A2.16: `bash`-construir con v78 + `typeset_anexo.py`/`integrate_anexo.py` → `add_qr.py` → `add_colaboradores.py`; corpus intermedio `CORPUS_DST=/tmp/w/c80 python3 -I tools/anexo_ia/build_corpus_v80.py es1.pdf en1.pdf` con el toc en `/tmp/w/anexo80_*_toc.json`, luego `python3 -I tools/anexo_ia/build_corpus_v88.py <ES_v88.pdf> <EN_v88.pdf>` y `buscador.py --indexar`). Lo de abajo sobre v87 queda como historial.
- **Corpus vigente: `corpus/v87/`** (`python3 -I tools/anexo_ia/build_corpus_v87.py <ES_v87.pdf> <EN_v87.pdf>`: mismo texto que v80, cotejado con los PDF v87; páginas impresas iguales; numeración PDF +1 desde la pág. 6 por «Colaboradores»). Índice: `python3 -I tools/agente/buscador.py --indexar` (cita «Libro v87 …»). `corpus/v78–v80` quedan solo como historial. Si el autor añade texto al libro (p. ej. al Anexo IA), regenerar el corpus desde la nueva versión antes de republicar la app.
- **Herramienta publicada** «Chat y Calculadora Médica» (pública): https://claude.ai/artifact/1K4hC3VB7HMHEMDkBQTiZT, versión 1797279888-3405 (14-dic-2026), alineada al libro v91 en ES y EN; el chat usa los datos y pesos de la calculadora (`patch_v91_chat_calculadora.py`): chat con citas v87, calculadora, videos POCUS, modo nocturno automático 20:00–06:00, analizador de imágenes v3 (también ECG y ecografía abdominal; criterios ampliados en `criterios_ampliados.js` y láminas sintéticas de ECG en `ref/`, ver `parches_publicacion/patch_analizador_v3.py`; tipo «monitor» de signos vitales y máquina de anestesia, fotos y videos, con acciones sugeridas por reglas del autor: `patch_monitor.py`, Anexo A2.17). **Siempre así (orden del autor):** analizador de imágenes activo (atlas A2 v87); lo que el libro no cubre se responde siempre con PubMed + Claude en bloque aparte «FUERA DEL LIBRO … NO VERIFICADO POR LOS AUTORES». **Sin registro de ensayo (autor, 14-dic-2026):** la herramienta ya no está en ensayo (validada por 5 especialistas y autorizada); no volver a mostrar la tarjeta «Registro de ensayo» ni sus preguntas (se quitó con `patch_quitar_ensayo.py`; no reaplicar `patch_ensayo_reglas.py` sin esa parte). **Decisión del autor (14-dic-2026):** la IA sigue siendo un artifact de Claude; cada operador la usa con su propia cuenta de Claude y los tokens salen de SU plan (capacidades `sample` y `mcp` con la cuenta de quien la abre). Por ahora no proponer app propia, API key ni hosting externo. **Opción abierta (autor, 14-dic-2026):** más adelante el autor decidirá si sigue con Claude o pasa a una app propia (web instalable en celular y PC sin cuenta de Claude, con su propia clave API de Anthropic guardada en un servidor intermedio, p. ej. Cloudflare Worker, y límite de consultas). No ejecutar ese cambio hasta que él lo pida. Su `index.html` (con logo) no se versiona: antes de cambiarla leer `tools/agente/web/parches_publicacion/README.md`, partir del `index.html` vivo y publicar con `shared_live: public`. Archivos de datos: `tools/agente/web/corpus_v79.js` (nombre histórico, contenido v87; `generar_corpus_js.py`), `criterios_imagen.js` (`criterios_imagen.py`), `anexo_a1.js`.
- Design system (colores, letra y componentes del libro, la app y la videoteca): https://claude.ai/artifact/MXJ7uqFZUoXRPdS8paWKnR (privado).
- Skill del proyecto: `.claude/skills/ia-anestesia-obesidad/` (mapa de páginas en `references/libro_v87_mapa.md`; para la v88 solo cambian A2.13–A2.16 en adelante, ver README).
- Marcas: [L] libro, [V] verificado, [PV] por verificar, [E] experto. Las dosis [PV] no entran en la calculadora. Verificar cada dosis en fuente real (fichas técnicas CIMA, revisiones ≥2022).

## Videos POCUS (desde v81)
- QR + enlace en el margen de las figuras con `tools/videos_qr/add_qr.py` (lista JOBS: página, y superior, ids). Videoteca: artifact https://claude.ai/artifact/436LCvQgMeAT5GFKdt17Ed; los `#id` no deben cambiar porque están impresos en los QR.
- Construir SIEMPRE desde v78 + anexo (`integrate_anexo.py`, equivale a v80): `add_qr.py` (páginas de JOBS = numeración pdf de v80) y después `tools/colaboradores/add_colaboradores.py` (inserta la pág. 6 «Colaboradores»; desde ahí la numeración pdf es +1).
