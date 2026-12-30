(function () {
  'use strict';
  var N = window.Nucleo, KB = window.CONOCIMIENTO, $ = function (i) { return document.getElementById(i); };
  var T = {
    es: { titulo: 'IA Cirugía Plástica', autores: 'Dr. Rafael Pantoja Álvarez y Dr. Sergio Arbelaez', tab_chat: 'Chat', tab_calc: 'Calculadoras', tab_kb: 'Conocimiento',
      borrador: 'Versión de prueba: el archivo de conocimiento está pendiente de aprobación médica por los autores.',
      vacio_t: '¿Qué necesita decidir en este caso?', ph: 'Escriba su pregunta', nuevo: 'Caso nuevo', parar: 'Detener', enviar: 'Preguntar',
      privacidad: 'No escriba nombres, documentos ni otros datos que identifiquen al paciente.', buscar: 'Buscar en el archivo de conocimiento',
      pie: 'Apoyo a la decisión clínica; no reemplaza el criterio del médico especialista.', aviso: 'Aviso de uso y privacidad',
      legal_t: 'Antes de empezar', legal_1: 'Esta IA apoya a cirujanos plásticos y anestesiólogos. No reemplaza el criterio del médico especialista, que toma las decisiones y responde por ellas.',
      legal_2: 'Las respuestas pueden contener errores. Verifique cada dosis y cada límite en la fuente citada y en la norma de su país.', legal_3: 'Sus preguntas se envían a Anthropic para generar la respuesta y a PubMed para buscar artículos. No escriba datos que identifiquen al paciente.',
      acepto: 'Entiendo y acepto', pensando: 'Consultando el archivo de conocimiento…', pubmed: 'Buscando en PubMed…', fuentes: 'Fuentes', limitacion: 'Limitación: ', nada: 'Ningún dato coincide. Pruebe con otra palabra o pregunte en el chat.', pendientes: 'Pendiente de verificar',
      calc_t: 'Las calculadoras se están programando', calc_p: 'Cuando el módulo esté unido a la app, aquí se calculará la pérdida de sangre, los límites de seguridad y el riesgo de Caprini. El chat funciona sin ellas.',
      sinfuente: 'Sin fuente' },
    en: { titulo: 'Plastic Surgery AI', autores: 'Dr. Rafael Pantoja Álvarez and Dr. Sergio Arbelaez', tab_chat: 'Chat', tab_calc: 'Calculators', tab_kb: 'Knowledge',
      borrador: 'Test version: the knowledge file is pending medical approval by the authors.',
      vacio_t: 'What do you need to decide in this case?', ph: 'Type your question', nuevo: 'New case', parar: 'Stop', enviar: 'Ask',
      privacidad: 'Do not type names, ID numbers or other data that identify the patient.', buscar: 'Search the knowledge file (in Spanish)',
      pie: 'Clinical decision support; it does not replace the judgment of the specialist physician.', aviso: 'Notice of use and privacy',
      legal_t: 'Before you start', legal_1: 'This AI supports plastic surgeons and anesthesiologists. It does not replace the judgment of the specialist physician, who makes the decisions and answers for them.',
      legal_2: 'Answers may contain errors. Check every dose and limit in the cited source and in your country’s regulations.', legal_3: 'Your questions are sent to Anthropic to produce the answer and to PubMed to search for articles. Do not type data that identify the patient.',
      acepto: 'I understand and accept', pensando: 'Checking the knowledge file…', pubmed: 'Searching PubMed…', fuentes: 'Sources', limitacion: 'Limitation: ', nada: 'Nothing matches. Try another word (in Spanish) or ask in the chat.', pendientes: 'Pending verification',
      calc_t: 'The calculators are being built', calc_p: 'Once the module is merged into the app, blood loss, safety limits and Caprini risk will be calculated here. The chat works without them.',
      sinfuente: 'No source' },
  };
  var EJ = {
    es: ['Paciente de 70 kg, IMC 27, hemoglobina 13 g/dL: ¿cuánto se puede aspirar en liposucción?', '¿Conviene combinar abdominoplastia con liposucción y cirugía de mama?', 'Caprini 5 en abdominoplastia: ¿heparina o no?', '¿Cuál es la dosis máxima de lidocaína en infiltración tumescente?'],
    en: ['70 kg patient, BMI 27, hemoglobin 13 g/dL: how much can be aspirated in liposuction?', 'Is it wise to combine abdominoplasty with liposuction and breast surgery?', 'Caprini 5 in abdominoplasty: heparin or not?', 'What is the maximum lidocaine dose in tumescent infiltration?'],
  };
  var ERR = {
    es: { rate_limited: 'Se alcanzó el límite de consultas. Espere un momento y vuelva a preguntar.', network: 'No hay conexión con el servidor. Revise su internet y vuelva a preguntar.', not_configured: 'Falta configurar la clave de la IA en el servidor.', server_key: 'La clave de la IA del servidor no es válida.', no_credit: 'El servicio de IA no tiene saldo.', incomplete: 'La respuesta quedó incompleta y no se muestra. Vuelva a preguntar.', otro: 'La IA no pudo responder. Vuelva a preguntar.' },
    en: { rate_limited: 'The query limit was reached. Wait a moment and ask again.', network: 'There is no connection to the server. Check your internet and ask again.', not_configured: 'The AI key is not configured on the server.', server_key: 'The server AI key is not valid.', no_credit: 'The AI service has no credit.', incomplete: 'The answer was incomplete and is not shown. Ask again.', otro: 'The AI could not answer. Ask again.' },
  };
  function lee(k) { try { return localStorage.getItem(k); } catch (e) { return null; } }
  function guarda(k, v) { try { localStorage.setItem(k, v); } catch (e) { /* modo privado */ } }
  var L = lee('cp_idioma') === 'en' ? 'en' : 'es', historial = [], vistos = {}, control = null;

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
    calc(); lista();
  }
  function ocupado(si) { $('enviar').disabled = si; $('parar').hidden = !si; $('nuevo').hidden = si || !$('hilo').children.length; $('idioma').disabled = si; }

  async function preguntar(q) {
    q = String(q || '').trim(); if (!q || control) return;
    var mio = control = new AbortController(), lengua = L;
    $('vacio').hidden = true;
    var p = document.createElement('div'); p.className = 'preg'; p.textContent = q;
    var a = document.createElement('div'); a.className = 'resp'; a.innerHTML = '<p class="estado">' + T[L].pensando + '</p>';
    $('hilo').append(p, a); $('q').value = ''; $('q').rows = 2; document.body.classList.add('conhilo'); ocupado(true); p.scrollIntoView({ block: 'start' });
    try {
      var r = await window.ChatIA.consultar(historial, q, { idioma: lengua, signal: mio.signal, vistos: vistos,
        onText: function (t) { pinta(a, t, false, lengua); }, onEstado: function () { a.innerHTML = '<p class="estado">' + T[lengua].pubmed + '</p>'; } });
      historial = r.mensajes; pinta(a, r.texto, true, lengua);
      while (historial.length > 40) { var i = 1; while (i < historial.length && !(historial[i].role === 'user' && typeof historial[i].content === 'string')) i++; if (i >= historial.length) break; historial = historial.slice(i); }
    } catch (e) {
      $('q').value = q;
      if (e.code === 'cancelled') { p.remove(); a.remove(); $('vacio').hidden = !!$('hilo').children.length; document.body.classList.toggle('conhilo', $('vacio').hidden); }
      else { a.className = 'error'; a.setAttribute('role', 'alert'); a.textContent = ERR[lengua][e.code] || ERR[lengua].otro; }
    }
    control = null; ocupado(false);
  }

  $('f').onsubmit = function (e) { e.preventDefault(); preguntar($('q').value); };
  $('q').onkeydown = function (e) { if (e.key === 'Enter' && !e.shiftKey && !e.isComposing && matchMedia('(pointer:fine)').matches) { e.preventDefault(); preguntar($('q').value); } };
  $('parar').onclick = function () { if (control) control.abort(); };
  $('nuevo').onclick = function () { historial = []; vistos = {}; $('hilo').innerHTML = ''; document.body.classList.remove('conhilo'); $('vacio').hidden = false; $('nuevo').hidden = true; $('q').focus(); };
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
})();
