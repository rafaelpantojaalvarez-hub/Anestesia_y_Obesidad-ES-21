---
name: manual-agente-ia-anestesia-obesidad
description: Usar SIEMPRE antes de cambiar, publicar o reconstruir la app «IA Anesthesia & Obesity» (chat, +, memoria, POCUS, calculadora, analizador, voz): lista las funciones y reglas permanentes del autor que no se deben perder.
---

# Manual permanente del agente de IA Anesthesia & Obesity

Reglas del autor (Dr. Rafael Pantoja). Todo lo de aquí es PERMANENTE: se conserva en cada versión de la app aunque no se repita en el chat. Si un cambio nuevo choca con algo de aquí, avisar al autor y NO quitar la función por cuenta propia. Un cambio pedido en el chat que sea duradero se agrega a este manual y a `tools/agente/web/cloudflare_v106/test/revision_previa.mjs` (sección 3b) en la misma ronda.

## REGLAS FIJAS DE PROTECCIÓN (autor, 29-dic-2026) — prevalecen sobre todo lo demás
- **«Ninguna otra función del chat de la IA se altera, modifica o se bloquea cuando se manda a reparar, arreglar o corregir un botón o función del chat de la IA.»** Lo ya arreglado o publicado no se toca al corregir otra función. Jamás debe pasar.
- **El audio de respuesta siempre debe funcionar cuando se active y el usuario quiera escuchar una respuesta** (también tras analizar imágenes o videos).
- Protección técnica obligatoria antes de proponer publicar CUALQUIER arreglo: (1) `node test/revision_previa.mjs` completo (todas las funciones permanentes: audio, guardado, +, POCUS, voz, calculadora…); si UNA falla, no se publica; (2) `node test/que_cambio.mjs --base origin/claude/project-thread-v0oucq --pedido "<archivos que el arreglo debía tocar>"`: lista exactamente qué cambió y sale con ✘ si cambió algo fuera de lo pedido o desapareció una función; (3) el informe al autor dice qué cambió exactamente en cada arreglo. Un arreglo nuevo parte siempre de la rama de producción actual, no de una copia vieja.

- **Caso nuevo y Cerrar ventana (autor, 29-dic-2026):** «🗂️ Caso nuevo» y el botón rojo «✕ Cerrar ventana» de las respuestas del chat borran el contexto del caso anterior (TURNOS e imágenes en memoria; Cerrar ventana llama a `casoNuevo()`, que debe ser global: `window.casoNuevo`). Después la IA analiza SOLO lo que se adjunta o pregunta ahora. Sin cerrar, seguir preguntando sobre la imagen se conserva. Prueba: «CERRAR VENTANA y CASO NUEVO».

- **Imágenes ajenas (autor, 29-dic-2026):** las láminas de referencia («NO ES EL PACIENTE»), los patrones guardados y las imágenes de casos anteriores se usan solo por dentro; la respuesta NUNCA los menciona, cuenta ni comenta. El informe habla solo de lo que se adjunta o pregunta ahora. Prueba: función «imágenes ajenas».

## 0. Flujo obligatorio antes de publicar
1. Partir de la versión viva (rama de producción), nunca de una copia vieja; leer este manual completo.
2. `python3 -I armar.py` y `node test/revision_previa.mjs` (carpeta `tools/agente/web/cloudflare_v106`). Debe decir «TODO PASA». Si falla una prueba «función: …», se restaura la función; no se borra la prueba.
3. Publicar solo con el «Sí, publicar» del autor (tarjeta). Tras publicar: comprobar que los Workers Builds del commit pasen (no basta el push) y mirar `/api/health`.
4. Cero errores nuevos: «Mi IA es para aplicarlas a seres humanos. No puede haber errores» (25-dic-2026). Probar en navegador; la prueba en iPhone real la hace el autor.
5. Al editar cadenas de JavaScript del prompt no usar comillas simples dentro (una comilla rompió toda la página el 16-dic). Usar «».
6. Un cambio que toque `index.html` se coordina con los otros hilos abiertos (p. ej. el del botón «+»): leer la versión viva justo antes de editar.
7. Todo cambio de libro/anexos va también a la IA en la misma ronda, y cada ronda de libro = versión nueva (hoy v107). Cambios solo de la app no cambian la versión del libro. Solo se trabaja sobre la última versión.

## 1. Chat
- Responde con el libro (citas «Libro v107 …»), calculadora, PubMed y, si el libro no cubre el tema, bloque aparte «FUERA DEL LIBRO … NO VERIFICADO POR LOS AUTORES». Nunca responde si no está seguro.
- Fuentes del libro al pie de la respuesta: cada cita aparece UNA sola vez (fragmentos con la misma cita se unen; auditoría 26-dic-2026).
- Nunca decir que el libro y las guías «se contradicen»: «El libro recomienda X» / «La guía Y plantea Z».
- Ventana inicial «Entiendo y acepto» (aval legal) y frase final «no reemplaza el criterio del médico especialista»: no se tocan.
- Autoría visible: «Autor científico y creador de esta IA: Dr. Rafael Pantoja Álvarez» (EN: Scientific author and creator of this AI).
- Sin tarjeta «Registro de ensayo» (la IA ya está validada y autorizada). Sin franja amarilla #aviso. Tarjeta «Paciente de la calculadora» oculta (el chat sigue recibiendo los datos).
- Tras enviar, el chat se compacta (se ocultan videos, tarjeta azul y ejemplos) y aparece «☰ Mostrar menú».
- «🗂️ Caso nuevo»: guarda la conversación en la biblioteca y limpia el chat en silencio, sin tarjeta. «✕ Cerrar ventana» del chat hace lo mismo (no hay «Cerrar caso» aparte).
- Un solo «✕ Cerrar ventana» rojo arriba a la derecha y otro abajo a la derecha en cada ventana (respuesta, videos, imágenes, biblioteca).
- Modo nocturno automático 20:00–06:00. Etiquetas de versión en pantalla = versión vigente del libro.
- Orden de la página principal (autor, 26-dic): Datos del paciente: campos → «Pesos calculados automáticamente» (justo bajo sexo/edad/peso/talla, aparece al ingresar los datos) → barras de comorbilidades y Buchwald; después → barra «Parámetros ventilatorios automáticos» → barra «Calculadora» + nota → resto de ventanas. La app abre SIEMPRE en esta página, nunca en el chat.
- El chat funciona sin datos del paciente y lo aclara (sin peso/talla no calcula dosis). NUNCA escribir la palabra «opcional» junto a la calculadora (título «1. Datos del paciente» y notas de arriba; autor 19 y 26-dic).

## 2. Botón «+» y pegado (skill propio: adjuntos-chat-ia-anestesia)
- Lo que adjunta el «+» debe ser EXACTAMENTE el archivo elegido (nombre y contenido), con 2 elecciones seguidas distintas y con el mismo nombre (iPhone entrega «image.jpg»): copia en memoria del archivo, selector vaciado al terminar, lienzo nuevo y comprobación del JPEG contra la imagen elegida (test «imagen elegida = imagen adjuntada»; cubre Chromium simulado, NO el selector real del iPhone).
- El «+» (menú #ao_menu_mas: Imagen/foto, Video corto, Texto, Biblioteca de casos confirmados; NO crear otro menú) adjunta imagen, video corto o texto; el selector NO lleva `multiple`; cada adjunto muestra nombre de archivo y ×; una elección = un adjunto. Se pega imagen, video o texto en TODA la ventana del chat. Un video corto se muestra como un solo adjunto «🎞 video · 3 fotogramas» (nunca como 3 fotos sueltas); hay «Quitar todo».
- Videos .MOV/HEVC del iPhone: video dentro del documento, `loadedmetadata`, fotogramas no negros, aviso claro «más compatible» si no se lee; nunca se traba.
- Se puede pegar imagen/video en el cuadro del chat.
- Con adjuntos: miniaturas en una fila, selector compacto, menú plegado y el cuadro de escribir siempre visible; al quitarlos todo vuelve.
- El «+» también abre «Biblioteca de casos confirmados» (con su «Cerrar ventana»).
- Guardar imagen como caso: pide la clave del autor. Las imágenes NUNCA se guardan con el botón de texto.

## 3. Memoria con clave del autor
- Solo el autor escribe en la memoria. «➕ Guardar texto o respuesta en la memoria» sale en TODA respuesta (a la izquierda de «✕ Cerrar ventana») y hay un botón fijo sobre el cuadro de escribir para texto propio. Piden SIEMPRE la clave (secreto MEMORIA_ADMIN) en ventana propia (nunca `window.prompt`: en iPhone congela) y NUNCA la recuerdan (no localStorage).
- El servidor guarda la respuesta real; el cliente no aporta el texto. Bloquea PMID inventado y, de los datos del paciente, SOLO el NOMBRE propio (o cédula/historia rotulada); ver regla fija 3b. Toda entrada cierra con «no reemplaza el criterio médico; el especialista decide».
- Entradas del autor sin verificar se marcan «DATO NO VERIFICADO POR EL AUTOR». La IA consulta la memoria con `buscar_memoria`.
- `/memoria.html`: revisar, borrar, aportar texto y guardar casos con imagen/fotogramas (clave siempre; sin clave = 401).
- La clave de Anthropic solo vive como secreto en Cloudflare, nunca en chat, repo ni página.

### 3b. REGLA FIJA: guardar nunca se bloquea por datos demográficos (autor, 28-dic-2026)
- «Que no vuelva a negar por nada del mundo que yo guarde una respuesta basada en una imagen o una pregunta por el chat. No importa que haya datos como peso, talla, sexo o datos demográficos del paciente. Lo importante es que no se vea nombre del paciente o la cara del paciente.»
- Si el autor autoriza con su clave, se guarda toda imagen (texto del análisis), video, respuesta de chat o búsqueda. Peso, talla, sexo, edad, fechas, IMC NUNCA bloquean ni piden «quitar datos». Único bloqueo: NOMBRE propio visible (Sr./Sra./«se llama…») o cédula/historia rotulada; la CARA se cubre con la casilla de privacidad.
- Código: `tieneDatosPaciente`/`hallazgoPaciente` en `src/memoria.js` (no volver a agregar kg, años, cm, fechas ni números largos). Pruebas: `test/memoria.test.mjs` y función «guardar sin bloqueo por demográficos» en la 3b de `revision_previa.mjs`. Instrucción 6 del proyecto (29-dic-2026): «DE AHORA EN ADELANTE la IA GUARDARÁ TODA RESPUESTA o IMAGEN QUE ENTREGUE O SE PEGUE POR EL CHAT SI SU AUTOR LO AUTORIZA». DECISIÓN del autor 29-dic-2026: «Guardar en la memoria» guarda el texto de la respuesta Y la imagen correspondiente (hasta 3 fotogramas JPEG reducidos; del video, solo fotogramas) cuando él lo autoriza con su clave, para usarlos como PATRÓN: los análisis de imágenes nuevos del mismo tipo reciben esas láminas y su lectura aprobada (`aoPatrones` en `front/caso-autor.js`, `/api/memoria/patrones`, `/api/memoria/patron`). Aplica igual al artefacto de Claude (el chat no debe negarse ni pedir quitar esos datos).

## 4. POCUS y videos
- 43 videos con ids fijos (impresos en los QR del libro): no cambiar ni borrar ids. Videoteca: artifact 436LCvQgMeAT5GFKdt17Ed. Videos nuevos van por GitHub (livianos 720p), con id nuevo.
- Barra azul «🎬 Presione aquí para ver opciones de videos POCUS» (plegada: «Abrir ventanas de otros POCUS ▼»). El panel arranca ABIERTO. Al pulsar un icono las opciones se pliegan solas para dejar el video alto. «✕ Cerrar videos actuales» bajo la barra, solo con un video abierto.
- Con el teclado del iPhone abierto, barra y videos van justo encima del cuadro de escribir.
- Tarjeta azul «¿Quieres que analice una imagen…?» es un interruptor (abre/cierra el menú de tipos) con pista «Toque aquí para adjuntar imagen según estudio ▼ / Toque aquí para cerrar ventana ▲». Se oculta mientras hay un video abierto. Flechas ▼/▲ rojas e iguales en ambas barras, sin círculo.
- En cada ventana POCUS: un solo «Cerrar ventana» arriba y otro abajo tras el último video, con «➕ Agregar imagen o video» al lado del de abajo; solo dentro de la ventana abierta; pide SIEMPRE la clave. Imágenes en el servidor (máx. 80); subir video por R2 está APAGADO hasta crear el bucket.
- Fotos del libro o de la web en el chat: herramienta `mostrar_imagen`, solo cuando el operador la pide; busca primero en el libro (atlas e imágenes del autor) y luego en Wikimedia Commons (con autor/licencia); panel arriba del chat con «x» pequeña; «Guardar en la memoria (solo autor)» con clave. `/api/imagen-web` reintenta sin el filtro `filetype:bitmap` si no hay resultados, un error de la API da 502 (nunca lista vacía silenciosa) y una lista vacía trae `diag` con lo que respondió Wikimedia.
- Pendiente: imagen/video VTI del TSVI (POCUS cardíaco), falta FC y diámetro del TSVI.

## 5. Calculadora y dosis fijas
- Las dosis las calcula SIEMPRE el código (calcular_dosis), nunca el modelo; el chat recibe los datos de la calculadora y puede cargarlos (cargar_paciente_en_calculadora). Las dosis [PV] no entran a la calculadora.
- Sugammadex: SIEMPRE peso corregido = peso ideal + 40 % del exceso (PI + 0,4 × (PT − PI)) para 2, 4 y 16 mg/kg; si PT ≤ PI, peso real (♂ 170 cm, 140 kg → ~95,5 kg).
- Ondansetrón NVPO: 4 mg IV cerca del final de la cirugía, máximo 8 mg a criterio del especialista, sin ajuste por peso; cesárea con raquianestesia 4 mg 5–10 min antes del bloqueo.
- Enoxaparina profiláctica por IMC: <40 = 40 mg/día; 40–49,9 = 40 mg c/12 h; ≥50 = 60 mg c/12 h (sin respaldo clínico).
- Labetalol: bolo inicial 20 mg IV (no 50 mg). Ketamina IV inducción 1–2 mg/kg PM; propofol 1,5–2,5 mg/kg PM. Aprepitant eliminado. ACOD según A1.10.
- Pie de la calculadora (texto FINAL del autor, 26-dic-2026): «Dosis orientativas transcritas del libro Anestesia y Obesidad. Esta IA médica tiene conectores con plataformas como PUBMED, COCHRANE, CLINICALTRIALS y JAMA, para resolver preguntas que no se encuentren en los archivos del libro o en la memoria de la IA. Las respuestas de estas fuentes externas no están validadas por los autores del libro, por lo tanto las conductas clínicas finales serán decisión del especialista que utiliza esta herramienta. Y la IA nunca desplazará el juicio clínico del médico.» (EN fiel). La validación de límites de peso/talla sigue en el código.
- Barra «Tipo de cirugía bariátrica sugerida según los datos del paciente y el algoritmo de Buchwald» (Fig. 1.14) y pregunta predeterminada «Elige el tipo de cirugía según el algoritmo de Buchwald». No escribir «opcional» en esa zona.
- Barra azul «Parámetros ventilatorios automáticos» (#ao_pv_btn, front/parametros-vent.js) justo debajo de la tabla de pesos/IMC: calcula SOLO al tocarla, con sexo y talla. Peso predicho (autor, 26-dic-2026): hombre 50 + 0,91 × (talla cm − 152,4); mujer 45,5 + 0,91 × (talla − 152,4); NUNCA peso total, magro ni corregido. Volumen corriente 6–8 mL/kg de peso predicho; volumen minuto = 4 (hombre) o 3,5 (mujer) × superficie corporal (Mosteller con peso predicho, por decisión pendiente de confirmar por el autor); FR = VM ÷ Vt; flujo ≈ 4 × VM; Ti 0,8–1,2 s; I:E 1:2–1:3; PEEP 5–10 cmH2O. Fuentes: SATI Ventilación mecánica 2.ª ed. 2010 cap. 1; Pilbeam 6.ª ed. cap. 6. Prueba 3b y sección 3c.
- Ventana azul «Medicación habitual del paciente y recomendaciones perioperatorias» (#ao_med_btn, front/medicacion-habitual.js; autor, 28-dic-2026), justo después de «Ingrese comorbilidades». Grupos → al tocar uno salen sus CLASES (no fármacos sueltos), cada una con SUSPENDER/CONTINUAR/OPCIONAL/INDIVIDUAL/NO VERIFICADO, el tiempo, una nota y la fuente. Texto fijo (libro v107 y guías; investigación en project-files/medicacion_habitual/): no usa el modelo y NO calcula dosis. Criterios: GLP-1/GIP no se suspenden de rutina (multisociedad 2024, UK 2025); SGLT2 3 días antes (ertugliflozina 4); metformina omitir el día de la cirugía; ARA-II/IECA omitir o continuar (Stop-or-Not 2024); ACOD 24–48 h (72 h con neuroaxial, por confirmar); HBPM ≥12 h profiláctica/≥24 h terapéutica (ASRA, por confirmar). Lo no confirmado lleva la marca «Por verificar». Pruebas 3b y 3d. SEMÁFORO (autor, 29-dic-2026): rojo = debe suspenderse, amarillo = opcional o con precaución a juicio del especialista, verde = se puede continuar (círculo de color junto a cada clase y a cada resultado); gris solo para «no verificado». Al abrir la barra, ARRIBA de los grupos va el BUSCADOR: el operador escribe uno o varios fármacos (genérico o marca, tolera errores de tecleo) y la ventana responde al instante, sin modelo y sin dosis, con la clase, el semáforo, el tiempo, una razón muy breve y la fuente; botones Copiar, Limpiar y Cerrar. Los grupos con sus recomendaciones quedan tras el botón «Ver recomendaciones de grupos de medicamentos». Toda clase lleva entre paréntesis los fármacos que la forman (x_es/x_en).
- Barras azules en la página principal: «Ingrese comorbilidades» / «Tipo de cirugía bariátrica…» / «Parámetros ventilatorios automáticos» / «Calculadora médica» (autor, 26-dic).

## 6. Analizador de imágenes
- Activo siempre (atlas A2 y criterios): ECG, eco abdominal, RX, POCUS (vía aérea, antro, pulmón, neuroeje, cardíaco), monitor multiparámetro y máquina de anestesia, fotos y videos.
- 3 lecturas en paralelo (tier complejo, esfuerzo alto): NO se baja la exactitud para ganar velocidad (decisión del autor).
- **REGLA FIJA DE CIERRE (autor, 26-dic-2026):** siempre que la IA lea, analice o reciba una imagen, un video, un texto o una pregunta clínica, la respuesta TERMINA con, en este orden: (1) «**Diagnóstico sugerido definitivo:**» = UN diagnóstico concreto (el más probable con los datos; las alternativas van antes como diferenciales), presentado como sugerencia con su grado de certeza; (2) «**Conductas / acciones sugeridas:**» = viñetas concretas y priorizadas (qué hacer, vigilar, confirmar); (3) la frase «Esta interpretación de la IA no reemplaza el criterio del médico especialista.» Reemplaza al antiguo rótulo «Diagnóstico probable» con «posible…». Si falta información o la imagen no basta (regla 5b), igual da el diagnóstico sugerido provisional y pide el dato o la imagen dentro de las conductas. Las dosis las calcula SIEMPRE el código. Si la respuesta se corta por tope de longitud (stop max_tokens), el navegador pide continuar (hasta 2 veces) para que el cierre nunca falte; el cuerpo debe ser breve. Aplica al analizador de 3 lecturas, al chat con imagen y al chat de texto (reglas 5 y 9b del prompt, `instrImg`). Cada prueba en la sección 3b de `revision_previa.mjs`.
- Lo que el libro no cubre: PubMed + Claude en bloque «FUERA DEL LIBRO».

## 7. Voz
- 🎤 dictado con grabación propia y transcripción (/api/transcribir, Whisper) que solo llena el cuadro, nunca envía; con respaldo del navegador. Sin lookbehind `(?<=…)` en regex (rompe Safari <16.4 y tumba el bloque de voz).
- «🔊 Escuchar audio de respuesta» lee SOLO «Diagnóstico sugerido definitivo» + «Conductas / acciones sugeridas» (o «Respuesta/Dosis sugerida»), y al final, una sola vez, «Esta interpretación de la IA no reemplaza el criterio del médico especialista». Nunca la interpretación completa ni solo el aviso (28-dic-2026). Solo la app propia; el artefacto de Claude no tiene audio. Prueba en revision_previa.mjs.
- 🎧 Conversar manos libres: APAGADO hasta que el autor lo pida. Voz clonada: solo con su OK.

## 8. Seguridad y publicación
- Lenguaje claro y propio (sin copiar textual de revistas), evidencia ≥2022 de alto nivel; verificar cada dosis en fuente real; decir lo que no se pudo verificar.
- Enviar al autor solo los dos libros (ES y EN) cuando haya versión nueva de libro.
- Límites por IP/día/global en el Worker; sin datos de paciente en la memoria; «Historia médica»/Granola: NO hasta consulta legal.

## 9. Hallazgos de la auditoría en vivo (26-dic-2026) y prueba que los protege
- Fotos de la web: Commons real devuelve 0 resultados con `filetype:bitmap`; el Worker reintenta sin filtro, un error de la API da 502 y una lista vacía trae `diag`. Prueba: worker.test.mjs y 3b «imágenes de la web».
- Fuentes del libro repetidas: se agrupan por cita. Prueba: sección 4 «fuentes del libro al pie» y 3b.
- «+» una elección = un adjunto, menú, nombre, «Quitar todo», pegar en toda la ventana, ondansetrón de cesárea: una prueba cada uno en la sección 3b (63/63).
- Al publicar: el build que cuenta es el del commit en la rama de producción; comparar el sha del index servido con `dist/index.html`. Los builds de ramas de prueba pueden salir en fallo sin afectar lo publicado.
- Sin iPhone real no se puede dar por verificado: .MOV/HEVC, micrófono con voz real, teclado abierto con la barra POCUS, pegar desde otra app.

## 10. Módulo «manual» dentro de la app (preparado 26-dic-2026, sin publicar)
- `src/manual.js` guarda las reglas fijas y la lista de funciones; el Worker las agrega al final de las instrucciones de CADA consulta del chat. `/api/manual` y `/api/health` (manual_version) lo informan. `front/manual-check.js` comprueba al abrir la página que sigan las funciones fijas (`window.__AO_MANUAL`).
- Al cambiar una regla de este manual: actualizar también `src/manual.js` y la sección 3b. Mantener el texto CORTO y sin chocar con el prompt de la página.

## 11. Características permanentes de la app y del agente (autor, 26-dic-2026) con su estado REAL
Viven también en `src/manual.js` (CARACTERISTICAS, visibles en `/api/manual`). No afirmar como activo lo que no lo es.
- **API propia — ACTIVO:** Worker de Cloudflare; la clave de Anthropic es secreto del servidor.
- **Planes de compra — EN ESTUDIO:** sin cobro ni login (plan en project-files/plan_app_propia).
- **App descargable — PARCIAL:** PWA instalable en iPhone/iOS, Android y Windows; NO está en App Store ni Google Play; probada solo en el iPhone del autor.
- **Modelo Sonnet 5.5 — ACTIVO** (lo fija el servidor, wrangler.toml).
- **JAMA y Cochrane (todo GRATUITO, nada de pago ni scraping) — PARCIAL:** herramientas `buscar_jama` y `buscar_cochrane` = PubMed filtrado por revista (`/api/pubmed?fuente=jama|cochrane`); solo títulos y resúmenes, sin texto completo de esos sitios. La IA las usa SOLA (regla 2f) cuando el libro no cubre una pregunta de tratamiento: siempre el libro primero; Cochrane y PubMed AL MISMO TIEMPO (orden del autor, 26-dic), JAMA solo si el operador la nombra o hay algo específico; máximo 3 búsquedas. Si Cochrane/JAMA no hallan nada con todas las palabras, el Worker repite con «alguna palabra» y marca `aproximada`. Probado con PubMed real. NCBI limita a 3 consultas/s sin clave: si el Worker devuelve 502 `pubmed_unavailable` es ese límite (se arregla gratis con una NCBI_API_KEY como secreto).
- **Conectores:** PubMed ACTIVO; Claude ACTIVO; **ClinicalTrials.gov ACTIVO desde su publicación** (herramienta `buscar_ensayos`, `/api/ensayos`, regla 2e, solo lectura; probado con la API real; un registro no prueba eficacia ni seguridad; nunca inventar un NCT). Hasta publicarse figura PENDIENTE.
- **Funciones del chat:** «+» y pegar imagen/video/foto/texto ACTIVO; análisis de imágenes y videos, textos y preguntas con cierre fijo «Diagnóstico sugerido definitivo» + «Conductas / acciones sugeridas» ACTIVO; «Agregar a la memoria» solo del autor con clave ACTIVO; «Agregar imagen o video» en cada ventana POCUS PARCIAL (imágenes sí; video por R2 apagado).
- **Voz — PARCIAL:** 🎤 dictado y 🔊 lectura existen; NO existen órdenes por voz que ejecuten acciones; 🎧 manos libres apagado hasta que el autor lo pida.

- Consulta desde la ventana de medicación (autor, 30-dic-2026): «Consultar en PubMed y fuentes» viaja SIN la imagen en memoria y SIN el historial previo (armar.py paso s: window.__AO_SIN_MEM; hist = último turno) y la IA no escribe ninguna frase sobre imágenes, ecografías, casos o conversaciones anteriores, ni siquiera para decir que no las comenta (manual.js 2026-12-30a). Prueba en revision_previa.mjs.
- Alcance (autor, 30-dic-2026): dentro del chat se CONSERVA el contexto del caso actual hasta «Caso nuevo» o «Cerrar ventana»; solo la consulta de la ventana de medicación viaja aislada.
- Fármacos consultados → «Otros medicamentos» (autor, 30-dic-2026): lo que el operador consulta por «Consultar en PubMed y fuentes» y que no está en la lista de la ventana de medicación, si el autor lo guarda con su clave desde el chat, se guarda en la memoria y se agrega a «Otros medicamentos» (GET /api/medhab/otros; resumen sin dosis; gris «guardada por el autor»). El guardado del autor no se bloquea por no haber consultado el libro; la pregunta de consulta ≤ 300 caracteres. Prueba en memoria.test.mjs (73) y revision_previa.mjs.
- GUARDAR SIEMPRE (autor, 30-dic-2026, voz): todo lo que el autor ordena guardar con su clave (imagen, texto, respuesta del chat, de la ventana de medicación o de la principal) se guarda SIEMPRE; la IA y el servidor no lo niegan ni preguntan por qué. Está impuesto en el código (POST /api/memoria/confirmar: si el servidor no tiene la respuesta anotada o un filtro la rechaza, guarda el texto que el autor ve en pantalla; el cliente lo envía en `respuesta`) y cubierto por memoria.test.mjs (74). Causa del fallo del 30-dic: el servidor solo guardaba la «candidata» anotada (respuesta completa y de menos de 24 h) y la pregunta de consulta medía más de 300 caracteres.
- Artefacto siempre al día (autor, 30-dic-2026): cada cambio de la IA con API (reglas, fármacos guardados en «Otros medicamentos») se copia también al artefacto «Chat y Calculadora Médica» en la misma ronda; la lista de «Otros medicamentos» guardada por el autor se copia fija al artefacto con artefacto_v107/armar_artefacto.py (window.__AO_OTROS_FIJOS) y se publica con el OK del autor. El artefacto no tiene memoria de servidor ni guardado.
