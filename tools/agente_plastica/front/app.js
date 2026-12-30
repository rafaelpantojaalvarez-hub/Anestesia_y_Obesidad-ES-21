(function () {
  'use strict';
  var N = window.Nucleo, KB = window.CONOCIMIENTO, $ = function (i) { return document.getElementById(i); };
  var T = {
    es: { titulo: 'IA Plastic Surgery & Anesthesia', autores: 'Dr. Rafael Pantoja Álvarez y Dr. Sergio Arbelaez', tab_chat: 'Chat', tab_calc: 'Calculadoras', tab_kb: 'Conocimiento',
      borrador: 'Versión de prueba: el archivo de conocimiento está pendiente de aprobación médica por los autores.',
      vacio_t: '¿Qué necesita decidir en este caso?', ph: 'Escriba su pregunta', nuevo: 'Caso nuevo', parar: 'Detener', enviar: 'Preguntar',
      privacidad: 'No escriba nombres, documentos ni otros datos que identifiquen al paciente.', buscar: 'Buscar en el archivo de conocimiento',
      pie: 'Apoyo a la decisión clínica; no reemplaza el criterio del médico especialista.', aviso: 'Aviso de uso y privacidad',
      legal_t: 'Antes de empezar', legal_1: 'Esta IA apoya a cirujanos plásticos y anestesiólogos. No reemplaza el criterio del médico especialista, que toma las decisiones y responde por ellas.',
      legal_2: 'Las respuestas pueden contener errores. Verifique cada dosis y cada límite en la fuente citada y en la norma de su país.', legal_3: 'Sus preguntas y las imágenes que adjunte se envían a Anthropic; las búsquedas, a PubMed, ClinicalTrials.gov y Wikimedia; el dictado, a Cloudflare. No envíe caras, nombres ni otros datos que identifiquen al paciente.',
      acepto: 'Entiendo y acepto', pensando: 'Consultando el archivo de conocimiento…', pubmed: 'Buscando en PubMed…', fuentes: 'Fuentes', limitacion: 'Limitación: ', nada: 'Ningún dato coincide. Pruebe con otra palabra o pregunte en el chat.', pendientes: 'Pendiente de verificar',
      calc_t: 'Las calculadoras se están programando', calc_p: 'Cuando el módulo esté unido a la app, aquí se calculará la pérdida de sangre, los límites de seguridad y el riesgo de Caprini. El chat funciona sin ellas.',
      sinfuente: 'Sin fuente', mas: 'Adjuntar imagen, video o texto', m_imagen: 'Imagen o foto', m_video: 'Video corto (se analizan 3 fotogramas)', m_texto: 'Archivo de texto', quitar: 'Quitar', todo: 'Quitar todo', leyendo: 'Preparando el archivo…', fot: ' fotogramas',
      cara: 'Cubra la cara, los tatuajes y los datos del paciente antes de adjuntar.', tipo: 'Tipo de imagen', analiza: 'Analice lo adjunto.', sigue: 'La imagen del caso sigue disponible para sus preguntas.', olvidar: 'Olvidar imagen',
      avance: 'Interpretando la imagen: lecturas terminadas ', avimg: 'La IA no reemplaza el juicio clínico del médico. La responsabilidad de las decisiones recae en el médico que lo interpreta.',
      ensayos: 'Buscando en ClinicalTrials.gov…', memoria: 'Revisando las notas de los autores…', fotos: 'Buscando fotos con licencia libre…', fweb: 'Fotos de Wikimedia Commons, sin revisar por los autores', calculo: 'Calculado por el código: ', dato: 'Datos usados: ',
      oir: 'Escuchar diagnóstico y conductas', callar: 'Detener audio', mic: 'Dictar la pregunta', v_oyendo: 'Escuchando. Toque el micrófono para terminar; el texto no se envía solo.', v_escribiendo: 'Escribiendo lo dictado…', v_permiso: 'El micrófono está bloqueado. Permítalo en los ajustes del navegador.', v_falta: 'Faltó una parte del audio. Revise el texto.', v_nada: 'No se oyó voz. Toque el micrófono y hable.',
      g_btn: 'Guardar en la memoria (autores)', g_corr: 'Corregir esta lectura (autores)', g_t: 'Guardar en la memoria', g_p: 'Solo los autores, con su clave. Revise el texto y quite lo que identifique al paciente.', g_ti: 'Tema con el que se encontrará', g_tx: 'Texto', g_ct: 'Corregir la lectura de la imagen', g_cp: 'La corrección se tendrá en cuenta en las próximas lecturas. La imagen no se guarda.', g_cti: 'Diagnóstico correcto', g_ctx: 'Qué debió ver la IA', g_clave: 'Clave de los autores (no se recuerda)', g_no: 'Cancelar', g_si: 'Guardar', g_ok: 'Guardado en la memoria.' },
    en: { titulo: 'IA Plastic Surgery & Anesthesia', autores: 'Dr. Rafael Pantoja Álvarez and Dr. Sergio Arbelaez', tab_chat: 'Chat', tab_calc: 'Calculators', tab_kb: 'Knowledge',
      borrador: 'Test version: the knowledge file is pending medical approval by the authors.',
      vacio_t: 'What do you need to decide in this case?', ph: 'Type your question', nuevo: 'New case', parar: 'Stop', enviar: 'Ask',
      privacidad: 'Do not type names, ID numbers or other data that identify the patient.', buscar: 'Search the knowledge file (in Spanish)',
      pie: 'Clinical decision support; it does not replace the judgment of the specialist physician.', aviso: 'Notice of use and privacy',
      legal_t: 'Before you start', legal_1: 'This AI supports plastic surgeons and anesthesiologists. It does not replace the judgment of the specialist physician, who makes the decisions and answers for them.',
      legal_2: 'Answers may contain errors. Check every dose and limit in the cited source and in your country’s regulations.', legal_3: 'Your questions and attached images are sent to Anthropic; searches go to PubMed, ClinicalTrials.gov and Wikimedia; dictation goes to Cloudflare. Do not send faces, names or other data that identify the patient.',
      acepto: 'I understand and accept', pensando: 'Checking the knowledge file…', pubmed: 'Searching PubMed…', fuentes: 'Sources', limitacion: 'Limitation: ', nada: 'Nothing matches. Try another word (in Spanish) or ask in the chat.', pendientes: 'Pending verification',
      calc_t: 'The calculators are being built', calc_p: 'Once the module is merged into the app, blood loss, safety limits and Caprini risk will be calculated here. The chat works without them.',
      sinfuente: 'No source', mas: 'Attach image, video or text', m_imagen: 'Image or photo', m_video: 'Short video (3 frames are analyzed)', m_texto: 'Text file', quitar: 'Remove', todo: 'Remove all', leyendo: 'Preparing the file…', fot: ' frames',
      cara: 'Cover the face, tattoos and patient data before attaching.', tipo: 'Image type', analiza: 'Analyze the attachment.', sigue: 'The case image is still available for your questions.', olvidar: 'Forget image',
      avance: 'Interpreting the image: readings finished ', avimg: 'AI does not replace the physician’s clinical judgment. Responsibility for decisions lies with the physician who interprets it.',
      ensayos: 'Searching ClinicalTrials.gov…', memoria: 'Checking the authors’ notes…', fotos: 'Searching free-license photos…', fweb: 'Wikimedia Commons photos, not reviewed by the authors', calculo: 'Calculated by code: ', dato: 'Data used: ',
      oir: 'Listen to diagnosis and conduct', callar: 'Stop audio', mic: 'Dictate the question', v_oyendo: 'Listening. Tap the microphone to finish; the text is not sent by itself.', v_escribiendo: 'Writing what you dictated…', v_permiso: 'The microphone is blocked. Allow it in the browser settings.', v_falta: 'Part of the audio is missing. Check the text.', v_nada: 'No voice was heard. Tap the microphone and speak.',
      g_btn: 'Save to memory (authors)', g_corr: 'Correct this reading (authors)', g_t: 'Save to memory', g_p: 'Authors only, with their key. Check the text and remove anything that identifies the patient.', g_ti: 'Topic to find it by', g_tx: 'Text', g_ct: 'Correct the image reading', g_cp: 'The correction will be considered in future readings. The image is not stored.', g_cti: 'Correct diagnosis', g_ctx: 'What the AI should have seen', g_clave: 'Authors’ key (not remembered)', g_no: 'Cancel', g_si: 'Save', g_ok: 'Saved to memory.' },
  };
  var EJ = {
    es: ['Paciente de 70 kg, IMC 27, hemoglobina 13 g/dL: ¿cuánto se puede aspirar en liposucción?', '¿Conviene combinar abdominoplastia con liposucción y cirugía de mama?', 'Caprini 5 en abdominoplastia: ¿heparina o no?', '¿Cuál es la dosis máxima de lidocaína en infiltración tumescente?'],
    en: ['70 kg patient, BMI 27, hemoglobin 13 g/dL: how much can be aspirated in liposuction?', 'Is it wise to combine abdominoplasty with liposuction and breast surgery?', 'Caprini 5 in abdominoplasty: heparin or not?', 'What is the maximum lidocaine dose in tumescent infiltration?'],
  };
  /* Los mismos tipos que src/imagenes.js; una prueba compara las dos listas. */
  var TIPOS = [['auto', 'Detectar automáticamente', 'Detect automatically'], ['herida', 'Herida, cicatriz o sitio operatorio', 'Wound, scar or surgical site'], ['colgajo', 'Colgajo, injerto o complejo areola-pezón', 'Flap, graft or nipple-areola complex'], ['mama', 'Mama operada', 'Operated breast'], ['aspirado', 'Frasco de aspirado de liposucción', 'Liposuction aspirate canister'],
    ['monitor', 'Monitor de signos vitales o máquina de anestesia', 'Vital-signs monitor or anesthesia machine'], ['ecg', 'Electrocardiograma', 'Electrocardiogram'], ['rx', 'Radiografía de tórax', 'Chest radiograph'], ['eco', 'Ecografía', 'Ultrasound'], ['doc', 'Laboratorio o informe', 'Laboratory or report']];
  var ERR = {
    es: { rate_limited: 'Se alcanzó el límite de consultas. Espere un momento y vuelva a preguntar.', network: 'No hay conexión con el servidor. Revise su internet y vuelva a preguntar.', not_configured: 'Falta configurar la clave de la IA en el servidor.', server_key: 'La clave de la IA del servidor no es válida.', no_credit: 'El servicio de IA no tiene saldo.', incomplete: 'La respuesta quedó incompleta y no se muestra. Vuelva a preguntar.', refusal: 'La IA no quiso responder esta consulta. Cambie la pregunta o la imagen.', image_rejected: 'La imagen fue rechazada. Pruebe con otra foto en JPG o PNG.', too_large: 'El archivo es demasiado grande.', imagen: 'No se pudo abrir la imagen. Conviértala a JPG o adjunte una captura de pantalla.', video: 'No se pudo leer el video. Grábelo en formato «Más compatible» o adjunte capturas.', video_largo: 'El video pasa de 3 minutos. Recórtelo a la parte que quiere analizar.', texto_largo: 'El texto pasa de 20.000 letras. Adjunte solo la parte que importa.', formato: 'Ese archivo no se puede leer aquí. Adjunte una imagen, un video corto o un archivo de texto; de un PDF, una captura.', maximo: 'Caben hasta 4 imágenes por pregunta; un video ocupa 3.', otro: 'La IA no pudo responder. Vuelva a preguntar.' },
    en: { rate_limited: 'The query limit was reached. Wait a moment and ask again.', network: 'There is no connection to the server. Check your internet and ask again.', not_configured: 'The AI key is not configured on the server.', server_key: 'The server AI key is not valid.', no_credit: 'The AI service has no credit.', incomplete: 'The answer was incomplete and is not shown. Ask again.', refusal: 'The AI declined this query. Change the question or the image.', image_rejected: 'The image was rejected. Try another JPG or PNG photo.', too_large: 'The file is too large.', imagen: 'The image could not be opened. Convert it to JPG or attach a screenshot.', video: 'The video could not be read. Record it in “Most Compatible” format or attach screenshots.', video_largo: 'The video is over 3 minutes. Trim it to the part you want analyzed.', texto_largo: 'The text is over 20,000 characters. Attach only the part that matters.', formato: 'That file cannot be read here. Attach an image, a short video or a text file; for a PDF, a screenshot.', maximo: 'Up to 4 images fit in one question; a video takes 3.', otro: 'The AI could not answer. Ask again.' },
  };
  function lee(k) { try { return localStorage.getItem(k); } catch (e) { return null; } }
  function guarda(k, v) { try { localStorage.setItem(k, v); } catch (e) { /* modo privado */ } }
  var L = lee('cp_idioma') === 'en' ? 'en' : 'es', historial = [], vistos = {}, control = null, adj = [], imgCaso = null, tipoImg = 'auto', leyendo = 0, caso = 0, dictado = null, srv = {};
  var A = window.Adjuntos, V = window.Voz;

  function noche() { document.documentElement.toggleAttribute('data-noche', N.esNoche(new Date().getHours())); }
  noche(); setInterval(noche, 60000);

  function refsHtml(refs) {
    if (!refs.length) return '';
    return '<h4>' + T[L].fuentes + '</h4><ol class="refs">' + refs.map(function (r) {
      var u = N.enlace(r.f);
      return '<li>' + N.esc(N.refTexto(r.f)) + (r.f.pmid ? ' PubMed PMID ' + N.esc(r.f.pmid) + '.' : '') + (u ? ' <a href="' + N.esc(u) + '" target="_blank" rel="noopener">' + (r.f.doi ? 'DOI ' + N.esc(r.f.doi) : N.esc(new URL(u).hostname)) + '</a>' : '') + '</li>';
    }).join('') + '</ol>';
  }
  function pinta(el, texto, fin, lengua) {
    var c = N.citas(texto, KB, vistos);
    el.innerHTML = N.html(c.texto, lengua) + (fin ? '<p class="frase">' + N.FRASE[lengua] + '</p>' + refsHtml(c.refs) : '');
  }
  function extraHtml(x, lengua) {
    if (x.tipo === 'fotos') return '<section><h4>' + T[lengua].fweb + '</h4><div class="fotos">' + x.fotos.map(function (f) { return '<figure><img src="' + N.esc(f.imagen) + '" alt="' + N.esc(f.titulo) + '" loading="lazy"><figcaption><a href="' + N.esc(f.pagina) + '" target="_blank" rel="noopener">' + N.esc(f.titulo) + '</a>. ' + N.esc([f.autor, f.licencia].filter(Boolean).join(', ')) + '</figcaption></figure>'; }).join('') + '</div></section>';
    var c = x.calculo;
    return '<section class="calculo"><h4>' + T[lengua].calculo + N.esc(c.titulo) + '</h4><p class="nota">' + T[lengua].dato + N.esc(c.usados.join('; ')) + '</p><dl class="fil">' + c.filas.map(function (f) { return '<div' + (f.alerta ? ' class="alerta"' : '') + '><dt>' + N.esc(f.nombre) + '</dt><dd>' + N.esc(f.valor) + '</dd></div>'; }).join('') + '</dl>'
      + (c.avisos.length ? '<ul class="avs">' + c.avisos.map(function (a) { return '<li>' + N.esc(a) + '</li>'; }).join('') + '</ul>' : '') + '<ul class="refs">' + c.fuentes.map(function (f) { return '<li>' + (f.url ? '<a href="' + N.esc(f.url) + '" target="_blank" rel="noopener">' + N.esc(f.cita) + '</a>' : N.esc(f.cita)) + '</li>'; }).join('') + '</ul></section>';
  }
  function boton(caja, texto, f) { var b = document.createElement('button'); b.type = 'button'; b.className = 'suave'; b.textContent = texto; b.onclick = function () { f(b); }; caja.appendChild(b); return b; }
  /* Botones al pie de cada respuesta. informe: solo en análisis de imagen. */
  function despues(el, pregunta, texto, lengua, informe) {
    var d = document.createElement('div'); d.className = 'despues';
    if (V.puedeLeer) boton(d, T[lengua].oir, function (b) {
      var suena = b.getAttribute('aria-pressed') === 'true'; V.calla(); if (suena) return;
      b.setAttribute('aria-pressed', 'true'); b.textContent = T[lengua].callar;
      V.lee(N.cierreHablado(texto) + '. ' + N.FRASE[lengua], lengua, function () { b.setAttribute('aria-pressed', 'false'); b.textContent = T[lengua].oir; });
    });
    if (srv.memoria) {
      boton(d, T[lengua].g_btn, function () { abreGuardar({ tipo: 'nota', titulo: pregunta, texto: texto }); });
      if (informe && informe.interpretable) boton(d, T[lengua].g_corr, function () { abreGuardar({ tipo: 'correccion', titulo: '', texto: '', dx_ia: informe.diagnostico }); });
    }
    if (d.children.length) el.appendChild(d);
  }
  var guardando = null;
  function abreGuardar(o) {
    var c = o.tipo === 'correccion'; guardando = o;
    $('g-t').textContent = T[L][c ? 'g_ct' : 'g_t']; $('g-p').textContent = T[L][c ? 'g_cp' : 'g_p']; $('g-l').textContent = T[L][c ? 'g_cti' : 'g_ti']; $('g-l2').textContent = T[L][c ? 'g_ctx' : 'g_tx'];
    $('g-ti').value = o.titulo.slice(0, 300); $('g-tx').value = o.texto; $('g-k').value = ''; $('g-e').textContent = ''; $('guardar').showModal();
  }
  $('g-no').onclick = function () { $('guardar').close(); };
  $('guardar').addEventListener('close', function () { $('g-k').value = ''; });
  $('gf').onsubmit = async function (e) {
    e.preventDefault(); $('g-e').textContent = '';
    try {
      var r = await fetch('/api/memoria', { method: 'POST', headers: { 'Content-Type': 'application/json', Authorization: 'Bearer ' + $('g-k').value.trim() }, body: JSON.stringify({ tipo: guardando.tipo, dx_ia: guardando.dx_ia, titulo: $('g-ti').value, texto: $('g-tx').value }) }), d = await r.json();
      if (!r.ok || !d.guardada) { $('g-e').textContent = (d.error && d.error.message) || ERR[L].otro; return; }
      $('guardar').close(); estado(T[L].g_ok);
    } catch (x) { $('g-e').textContent = ERR[L].network; }
  };
  function estado(t) { $('vozst').textContent = t || ''; $('vozst').hidden = !t; }

  /* ---------- adjuntos ---------- */
  function cuantas() { return adj.reduce(function (n, a) { return n + (a.blobs ? a.blobs.length : 0); }, 0); }
  function pintaAdj() {
    var c = $('adj'), x = T[L]; c.innerHTML = '';
    adj.forEach(function (a) {
      var d = document.createElement('div'); d.className = 'ad'; d.innerHTML = (a.url ? '<img src="' + a.url + '" alt="">' : '') + '<b>' + N.esc(a.nombre) + '</b>' + (a.tipo === 'video' ? '<span>' + a.blobs.length + x.fot + '</span>' : '');
      boton(d, '×', function () { adj.splice(adj.indexOf(a), 1); pintaAdj(); }).setAttribute('aria-label', x.quitar + ' ' + a.nombre); c.appendChild(d);
    });
    if (adj.length > 1) boton(c, x.todo, function () { adj = []; pintaAdj(); });
    if (cuantas()) {
      var s = document.createElement('select'); s.id = 'tipo'; s.setAttribute('aria-label', x.tipo); TIPOS.forEach(function (t) { s.add(new Option(t[L === 'en' ? 2 : 1], t[0], false, t[0] === tipoImg)); }); s.onchange = function () { tipoImg = s.value; }; c.appendChild(s);
      var p = document.createElement('p'); p.className = 'nota'; p.textContent = x.cara; c.appendChild(p);
    } else if (imgCaso) { var q = document.createElement('p'); q.className = 'nota'; q.textContent = x.sigue + ' '; c.appendChild(q); boton(q, x.olvidar, function () { imgCaso = null; pintaAdj(); }); }
    c.hidden = !c.children.length;
  }
  async function adjunta(f) {
    if (leyendo) return; var c = caso; leyendo++; menu(false); estado(T[L].leyendo); $('enviar').disabled = true; var m = '';
    try { var a = await A.lee(f); if (c === caso) { if (a.blobs && cuantas() + a.blobs.length > A.MAX) m = ERR[L].maximo; else adj.push(a); } } catch (e) { m = ERR[L][e.code] || ERR[L].formato; }
    leyendo--; $('enviar').disabled = !!control; estado(m); pintaAdj();
  }
  function menu(si) { $('menu').hidden = !si; $('mas').setAttribute('aria-expanded', si); }
  $('mas').onclick = function () { menu($('menu').hidden); };
  $('menu').querySelectorAll('button').forEach(function (b) { b.onclick = function () { $('arch').accept = b.getAttribute('data-a'); $('arch').click(); }; });
  $('arch').onchange = function () { var f = this.files[0]; if (f) adjunta(f); this.value = ''; };
  document.addEventListener('paste', function (e) {   // pegar una imagen o un video en cualquier parte del chat; el texto se pega normal
    if ($('p-chat').hidden || $('guardar').open || $('legal').open) return;
    var f = Array.prototype.filter.call((e.clipboardData && e.clipboardData.files) || [], function (x) { return A.clase(x); })[0]; if (f) { e.preventDefault(); adjunta(f); }
  });

  /* ---------- dictado ---------- */
  $('mic').onclick = async function () {
    var b = $('mic'); if (b.disabled) return;
    if (dictado) { var d = dictado; dictado = null; b.setAttribute('aria-pressed', 'false'); b.disabled = true; await d.termina(); b.disabled = false; return; }
    V.calla(); b.disabled = true; var base = $('q').value.trim(), c = caso;
    try { dictado = await V.dictar({ idioma: L, onTexto: function (t) { if (c === caso) $('q').value = (base ? base + ' ' : '') + t; }, onEstado: function (s) { estado(T[L]['v_' + s] || ''); } }); } catch (e) { estado(T[L].v_permiso); }
    b.disabled = false; b.setAttribute('aria-pressed', !!dictado);
  };

  function calc() {
    if (window.CalcPlastica) { window.PanelCalculadoras.pinta($('calc'), L, function (x) { abre('chat'); $('q').value = x + $('q').value; $('q').rows = 6; $('q').focus(); }); return; }
    $('calc').innerHTML = '<h2>' + T[L].calc_t + '</h2><p>' + T[L].calc_p + '</p>';
  }
  function lista() {
    var q = $('b').value, r = N.buscar(KB, q), prev = '', o = [];
    r.forEach(function (x) {
      if (!q.trim() && x.t.id !== prev) { prev = x.t.id; o.push('<h2>' + N.esc(L === 'en' ? x.t.titulo_en : x.t.titulo) + '</h2>'); }
      var d = x.d, pv = d.nivel === 'no_verificado';
      o.push('<article class="dato"><p><span class="cod">' + d.id + '</span>' + N.esc(d.texto) + '</p>' + (d.limitacion ? '<p class="lim">' + T[L].limitacion + N.esc(d.limitacion) + '</p>' : '')
        + '<p class="fu">' + (d.fuentes.map(function (f) { var s = KB.fuentes[f]; return '<a href="' + N.esc(N.enlace(s)) + '" target="_blank" rel="noopener">' + N.esc(s.autores + ' ' + s.anio) + '</a>' + (s.pmid ? ' (PMID ' + s.pmid + ')' : ''); }).join('; ') || T[L].sinfuente) + '. ' + (pv ? '<mark class="pv">' : '<span class="niv">') + N.esc(KB.niveles[d.nivel]) + (pv ? '</mark>' : '</span>') + '</p></article>');
    });
    if (!r.length) o.push('<p>' + T[L].nada + '</p>');
    if (!q.trim()) o.push('<h2>' + T[L].pendientes + '</h2><ul>' + KB.pendientes.map(function (p) { return '<li>' + N.esc(p) + '</li>'; }).join('') + '</ul>');
    $('lista').innerHTML = o.join('');
  }
  function idioma() {
    document.documentElement.lang = L; document.title = T[L].titulo;
    document.querySelectorAll('[data-t]').forEach(function (e) { e.textContent = T[L][e.getAttribute('data-t')]; });
    $('q').placeholder = T[L].ph; $('idioma').textContent = L === 'es' ? 'English' : 'Español'; $('idioma').lang = L === 'es' ? 'en' : 'es';
    $('borrador').hidden = !/borrador/.test(KB.estado);
    $('ejemplos').innerHTML = '';
    EJ[L].forEach(function (t) { var b = document.createElement('button'); b.type = 'button'; b.textContent = t; b.onclick = function () { preguntar(t); }; $('ejemplos').appendChild(b); });
    $('mas').setAttribute('aria-label', T[L].mas); $('mic').setAttribute('aria-label', T[L].mic); pintaAdj(); calc(); lista();
  }
  function ocupado(si) { $('enviar').disabled = si; $('parar').hidden = !si; $('nuevo').hidden = si || !$('hilo').children.length; $('idioma').disabled = si; }

  async function preguntar(q) {
    q = String(q || '').trim(); if (control || leyendo || !q && !adj.length) return;
    if (dictado) { $('mic').click(); return; }   // primero termina el dictado; el médico revisa el texto y envía
    var mio = control = new AbortController(), lengua = L, x = T[L], enviados = adj, escrito = q, extras = [], dicho = '', viejos = imgCaso;
    var imgs = enviados.filter(function (a) { return a.blobs; }), textos = enviados.filter(function (a) { return a.texto; });
    q = q || x.analiza; V.calla(); menu(false); estado('');
    var completa = q + textos.map(function (a) { return '\n\nTexto adjunto «' + a.nombre + '»:\n' + a.texto; }).join('');
    $('vacio').hidden = true;
    var p = document.createElement('div'); p.className = 'preg'; p.innerHTML = enviados.map(function (a) { return a.url ? '<img src="' + a.url + '" alt="' + N.esc(a.nombre) + '">' : '<p>' + N.esc(a.nombre) + '</p>'; }).join(''); p.append(q);
    var a = document.createElement('div'); a.className = 'resp'; a.innerHTML = '<p class="estado">' + x.pensando + '</p>';
    function espera(t) { a.innerHTML = '<p class="estado">' + t + '</p>' + extras.map(function (e) { return extraHtml(e, lengua); }).join(''); }
    function escribe(t, fin) { pinta(a, t, fin, lengua); if (extras.length) a.insertAdjacentHTML('afterbegin', extras.map(function (e) { return extraHtml(e, lengua); }).join('')); }
    adj = []; pintaAdj(); $('hilo').append(p, a); $('q').value = ''; $('q').rows = 2; document.body.classList.add('conhilo'); ocupado(true); p.scrollIntoView({ block: 'start' });
    try {
      if (imgs.length) {
        var bs = [], video = imgs.length === 1 && imgs[0].tipo === 'video'; for (var k = 0; k < imgs.length; k++) bs = bs.concat(await A.bloques(imgs[k].blobs));
        var inf = await window.ChatIA.analizar({ imagenes: bs, tipo: tipoImg, video: video, pregunta: escrito || textos.length ? completa : '', idioma: lengua, signal: mio.signal, onAvance: function (h, n) { espera(x.avance + h + '/' + n); } });
        dicho = inf.texto; imgCaso = inf.interpretable ? bs : null; escribe(dicho, true); a.insertAdjacentHTML('beforeend', '<p class="nota">' + x.avimg + '</p>');
        historial = historial.concat([{ role: 'user', content: '[El usuario adjuntó ' + (video ? 'un video corto' : bs.length + ' imagen(es)') + ' del caso; la lectura está en la respuesta] ' + completa }, { role: 'assistant', content: dicho }]);
        despues(a, inf.diagnostico || q, dicho, lengua, inf);
      } else {
        var r = await window.ChatIA.consultar(historial, completa, { idioma: lengua, signal: mio.signal, vistos: vistos, imagenes: imgCaso,
          onText: function (t) { escribe(t, false); }, onEstado: function (e) { espera(x[e]); }, onExtra: function (e) { extras.push(e); } });
        historial = r.mensajes; escribe(r.texto, true); despues(a, q, r.texto, lengua);
      }
      while (historial.length > 40) { var i = 1; while (i < historial.length && !(historial[i].role === 'user' && typeof historial[i].content === 'string')) i++; if (i >= historial.length) break; historial = historial.slice(i); }
    } catch (e) {
      $('q').value = escrito; adj = enviados; imgCaso = viejos;   // nada de lo enviado se pierde
      if (e.code === 'cancelled') { p.remove(); a.remove(); $('vacio').hidden = !!$('hilo').children.length; document.body.classList.toggle('conhilo', $('vacio').hidden); }
      else { a.className = 'error'; a.setAttribute('role', 'alert'); a.textContent = ERR[lengua][e.code] || ERR[lengua].otro; }
    }
    control = null; ocupado(false); pintaAdj();
  }

  $('f').onsubmit = function (e) { e.preventDefault(); preguntar($('q').value); };
  $('q').onkeydown = function (e) { if (e.key === 'Enter' && !e.shiftKey && !e.isComposing && matchMedia('(pointer:fine)').matches) { e.preventDefault(); preguntar($('q').value); } };
  $('parar').onclick = function () { if (control) control.abort(); };
  $('nuevo').onclick = function () { historial = []; vistos = {}; caso++; adj = []; imgCaso = null; tipoImg = 'auto'; V.calla(); if (dictado) $('mic').click(); $('q').value = ''; estado(''); pintaAdj(); $('hilo').innerHTML = ''; document.body.classList.remove('conhilo'); $('vacio').hidden = false; $('nuevo').hidden = true; $('q').focus(); };
  $('idioma').onclick = function () { L = L === 'es' ? 'en' : 'es'; guarda('cp_idioma', L); idioma(); };
  $('b').oninput = lista;
  var tabs = ['chat', 'calc', 'kb'];
  function abre(x, foco) { tabs.forEach(function (t) { var s = t === x; $('p-' + t).hidden = !s; $('t-' + t).setAttribute('aria-selected', s); $('t-' + t).tabIndex = s ? 0 : -1; if (s && foco) $('t-' + t).focus(); }); }
  tabs.forEach(function (t, i) {
    $('t-' + t).onclick = function () { abre(t); };
    $('t-' + t).onkeydown = function (e) { var d = e.key === 'ArrowRight' ? 1 : e.key === 'ArrowLeft' ? 2 : 0; if (d) abre(tabs[(i + d) % 3], true); };
  });
  var acepto = lee('cp_acepto') === '1';
  $('legal').addEventListener('close', function () { if (!acepto) $('legal').showModal(); });   // Escape no salta el aviso
  $('acepto').onclick = function () { acepto = true; guarda('cp_acepto', '1'); $('legal').close(); };
  idioma(); abre('chat');
  if (!acepto) $('legal').showModal();
  fetch('/api/health').then(function (r) { return r.json(); }).then(function (h) { srv = h; $('mic').hidden = !(h.dictado && V.puedeDictar); }).catch(function () { /* sin servidor: quedan ocultos dictado y memoria */ });
  if ('serviceWorker' in navigator) navigator.serviceWorker.register('/sw.js').catch(function () { /* la app funciona igual */ });
})();
