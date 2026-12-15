/* VOZ 2 (15-dic-2026): diagnóstico del micrófono + modo conversación manos libres.
   Se añade DESPUÉS del bloque de voz del 15-dic (usa window.AOVoz.corregir). Solo toca el chat:
   no toca la calculadora ni calcula dosis (las dosis salen siempre del código y del corpus). */
(function () {
  'use strict';
  var $ = function (i) { return document.getElementById(i); };
  var en = function () { return window.LANG === 'en'; };
  var TX = {
    es: {
      conv: '🎧 Conversar', convT: 'Conversación por voz manos libres', terminar: '⏹ Terminar', interrumpir: '✋ Interrumpir',
      hable: '🎤 Escuchando… hable su pregunta.', pensando: '⏳ Pensando…', hablando: '🔊 Respondiendo… toque Interrumpir para hablar.',
      toque: '🎤 Toque aquí para hablar', fin: 'Conversación terminada.', silencio: 'No se oyó nada varias veces: conversación terminada.',
      soloLeer: 'Este visor no tiene reconocimiento de voz: no puedo escucharle. Dicte con el micrófono del teclado (🎤 junto a la barra espaciadora), pulse Enviar y yo leo cada respuesta en voz alta.',
      sinSR: 'Este visor no tiene reconocimiento de voz. Dicte con el micrófono del teclado del teléfono (🎤 junto a la barra espaciadora) o abra la herramienta en Safari o Chrome.',
      permiso: 'El micrófono está bloqueado. iPhone: Ajustes › Safari › Micrófono (o Ajustes › Claude › Micrófono) y active Dictado en Ajustes › General › Teclado. Si sigue igual, use el micrófono del teclado.',
      sinMic: 'Este visor no deja usar el micrófono de la página. Use el micrófono del teclado del teléfono.',
      iframe: 'La ventana donde corre esta app no recibe permiso de micrófono (límite de la plataforma de Claude, no un error suyo). Aviso único: use el dictado del teclado. Haga clic en el cuadro de texto y pulse Fn dos veces (Mac) o el 🎤 del teclado (iPhone).',
      mudo: 'El micrófono no respondió en este visor (el iPhone no lo deja usar dentro de esta ventana). Use el micrófono del teclado (🎤 junto a la barra espaciadora) o abra el enlace en Safari.',
      micOk: 'El micrófono responde, pero este visor no ofrece reconocimiento de voz. Use el micrófono del teclado.',
      escuchando: 'Escuchando… hable y toque ⏹ para terminar. Revise el texto antes de enviar.',
      cmdFin: /^(terminar|terminar conversaci[oó]n|detener|detener conversaci[oó]n|parar|fin|finalizar|adi[oó]s|cancelar)[.\s]*$/i,
      sigue: ' La respuesta completa continúa en pantalla.'
    },
    en: {
      conv: '🎧 Talk', convT: 'Hands-free voice conversation', terminar: '⏹ End', interrumpir: '✋ Interrupt',
      hable: '🎤 Listening… speak your question.', pensando: '⏳ Thinking…', hablando: '🔊 Answering… tap Interrupt to speak.',
      toque: '🎤 Tap here to speak', fin: 'Conversation ended.', silencio: 'Nothing was heard several times: conversation ended.',
      soloLeer: 'This viewer has no speech recognition, so I cannot hear you. Dictate with the keyboard microphone (🎤 next to the space bar), press Send and I will read each answer aloud.',
      sinSR: 'This viewer has no speech recognition. Dictate with the phone keyboard microphone (🎤 next to the space bar) or open the tool in Safari or Chrome.',
      permiso: 'The microphone is blocked. iPhone: Settings › Safari › Microphone (or Settings › Claude › Microphone) and turn on Dictation in Settings › General › Keyboard. If it still fails, use the keyboard microphone.',
      sinMic: 'This viewer does not let the page use the microphone. Use the phone keyboard microphone.',
      iframe: 'The window this app runs in gets no microphone permission (a Claude platform limit, not your fault). One-time notice: use keyboard dictation. Click the text box and press Fn twice (Mac) or the keyboard 🎤 (iPhone).',
      mudo: 'The microphone did not respond in this viewer (iPhone does not allow it inside this window). Use the keyboard microphone (🎤 next to the space bar) or open the link in Safari.',
      micOk: 'The microphone responds, but this viewer offers no speech recognition. Use the keyboard microphone.',
      escuchando: 'Listening… speak and tap ⏹ to finish. Review the text before sending.',
      cmdFin: /^(end|stop|end conversation|stop conversation|cancel|goodbye)[.\s]*$/i,
      sigue: ' The full answer continues on screen.'
    }
  };
  function T(k) { return TX[en() ? 'en' : 'es'][k]; }

  /* ---------- motores ---------- */
  var dict = null, tts = null, dictCb = null, dictTxt = '', dictParcial = '';
  var SR = window.SpeechRecognition || window.webkitSpeechRecognition, rec = null;
  function cap() {
    if (!(window.claude && window.claude.use)) return;
    try {
      window.claude.use('dictation').then(function (d) {
        if (!d) return; dict = d;
        d.onPartial(function (e) { dictParcial = e.text || ''; if (dictCb) dictCb.parcial(dictParcial); });
        d.onFinal(function (e) { var nt = (e.text || '').trim(); if (nt) { if (dictTxt && nt.indexOf(dictTxt) === 0) dictTxt = nt; else if (dictTxt.indexOf(nt) < 0) dictTxt += (dictTxt ? ' ' : '') + nt; } dictParcial = ''; if (dictCb) dictCb.parcial(dictTxt); });
        d.onState(function (e) { if (e.state === 'idle' && dictCb) { var cb = dictCb; dictCb = null; cb.fin(dictTxt.trim(), null); } });
      }).catch(function () {});
    } catch (e) {}
    try { window.claude.use('tts').then(function (t) { if (t) tts = t; }).catch(function () {}); } catch (e) {}
  }
  var sinOido = false;
  var hayEscucha = function () { return !sinOido && !!(dict || SR); };
  function info() { return 'voz v2 · reconocimiento: ' + (SR ? 'sí' : 'no') + ' · dictado: ' + (dict ? 'sí' : 'no') + ' · micrófono: ' + ((navigator.mediaDevices && navigator.mediaDevices.getUserMedia) ? 'sí' : 'no') + ' · permiso de la ventana: ' + pol(); }

  /* escuchar: parcial(texto) en vivo; fin(texto, error). error: 'permiso' | 'nada' | 'otro' */
  function limpia(t) {
    t = String(t || '').replace(/\s+/g, ' ').trim();
    var m = t.match(/^(.{6,}?)(?:\s+\1)+$/i); if (m) t = m[1];
    var ss = t.match(/[^.!?]+[.!?]*\s*/g) || [t], out = [];
    ss.forEach(function (s) { s = s.trim(); if (s && (!out.length || out[out.length - 1].toLowerCase() !== s.toLowerCase())) out.push(s); });
    return out.join(' ');
  }
  function escuchar(parcial, fin) {
    var hecho = false, motor;
    function cierra(t, err) { if (hecho) return; hecho = true; clearTimeout(tmo); fin(limpia(t), err); }
    var tmo = setTimeout(function () { try { motor.parar(); } catch (e) {} }, 25000);
    if (dict) {
      dictTxt = ''; dictParcial = '';
      dictCb = { parcial: function (t) { parcial(limpia(t)); }, fin: function (t, e) { cierra(t, e); } };
      motor = { parar: function () { try { dict.stop(); } catch (e) {} } };
      var p;
      try { p = dict.start(); } catch (e) { p = Promise.reject(e); }
      if (p && p.catch) p.catch(function (e) { dictCb = null; var c = e && (e.code || e.message); cierra('', /not_granted|denied|dismissed/.test(String(c)) ? 'permiso' : 'otro'); });
      return motor;
    }
    var fin_t = '', last = '', oyo = false;
    setTimeout(function () { if (!oyo) { try { rec.abort(); } catch (e) {} cierra('', 'mudo'); } }, 7000);
    try {
      rec = new SR(); rec.lang = en() ? 'en-US' : 'es-CO'; rec.interimResults = true; rec.continuous = false; rec.maxAlternatives = 1;
      rec.onstart = function () { oyo = true; }; rec.onaudiostart = function () { oyo = true; };
      rec.onresult = function (ev) {
        oyo = true; try { localStorage.removeItem('ao_aviso_mic'); } catch (e2) {} var f = '', i = ''; for (var k = 0; k < ev.results.length; k++) { var r = ev.results[k]; if (r.isFinal) f += (f ? ' ' : '') + r[0].transcript.trim(); else i += r[0].transcript; }
        fin_t = f; last = (f + ' ' + i).trim(); parcial(limpia(last));
      };
      rec.onerror = function (ev) { var c = ev && ev.error; if (c === 'not-allowed' || c === 'service-not-allowed') cierra('', 'permiso'); else if (c === 'no-speech') cierra('', 'nada'); else if (c !== 'aborted') cierra('', 'otro'); };
      rec.onend = function () { cierra((fin_t || last).trim(), null); };
      motor = { parar: function () { try { rec.stop(); } catch (e) {} } };
      rec.start();
    } catch (e) { cierra('', 'permiso'); }
    return motor;
  }

  /* diagnóstico cuando no hay reconocimiento de voz */
  function pol() { try { var pp = document.permissionsPolicy || document.featurePolicy; if (pp && pp.allowsFeature) return pp.allowsFeature('microphone') ? 'sí' : 'no'; } catch (e) {} return '?'; }
  function permisoMsg() { return pol() === 'no' ? T('iframe') : T('permiso'); }
  function esAvisoMic(m) { return ['permiso', 'iframe', 'mudo', 'sinMic', 'micOk', 'sinSR'].some(function (k) { return T(k) === m; }); }
  function avisoVisto() { try { return localStorage.getItem('ao_aviso_mic') === '1'; } catch (e) { return !!window.__aoAv; } }
  function marcaVisto() { try { localStorage.setItem('ao_aviso_mic', '1'); } catch (e) { window.__aoAv = true; } }
  function quieto() { var q = $('ch_q'); if (q) { q.placeholder = en() ? '🎤 Mic unavailable here: press Fn twice (Mac) or the keyboard mic to dictate' : '🎤 Micrófono no disponible aquí: pulse Fn dos veces (Mac) o el 🎤 del teclado para dictar'; try { q.focus(); } catch (e) {} } }
  function diagnostico(cb) {
    var md = navigator.mediaDevices, cb0 = cb, hecho = false;
    cb = function (m) { if (hecho) return; hecho = true; cb0(m); };
    setTimeout(function () { cb(T('mudo')); }, 6000);
    if (!md || !md.getUserMedia) { cb(T('sinMic')); return; }
    md.getUserMedia({ audio: true }).then(function (s) { try { s.getTracks().forEach(function (t) { t.stop(); }); } catch (e) {} cb(T('micOk')); })
      .catch(function (e) { cb(e && e.name === 'NotAllowedError' ? permisoMsg() : T('sinMic') + ' (' + (e && e.name) + ')'); });
  }

  /* ---------- lectura ---------- */
  function pronun(t) {
    var e = en();
    return t.replace(/(\d)\s*mg\/kg\/h\b/g, e ? '$1 milligrams per kilogram per hour' : '$1 miligramos por kilo por hora')
      .replace(/(\d)\s*(?:mcg|µg)\/kg\/min\b/g, e ? '$1 micrograms per kilogram per minute' : '$1 microgramos por kilo por minuto')
      .replace(/(\d)\s*(?:mcg|µg)\/kg\b/g, e ? '$1 micrograms per kilogram' : '$1 microgramos por kilo')
      .replace(/(\d)\s*mg\/kg\b/g, e ? '$1 milligrams per kilogram' : '$1 miligramos por kilo')
      .replace(/(\d)\s*(?:mcg|µg)\b/g, e ? '$1 micrograms' : '$1 microgramos')
      .replace(/(\d)\s*mg\b/g, e ? '$1 milligrams' : '$1 miligramos')
      .replace(/(\d)\s*mL\b/g, e ? '$1 milliliters' : '$1 mililitros')
      .replace(/(\d)\s*kg\b/g, e ? '$1 kilograms' : '$1 kilos')
      .replace(/\bi\.?v\.?\b/gi, e ? 'intravenous' : 'intravenoso');
  }
  function textoBub(b) {
    var c = b.cloneNode(true);
    Array.prototype.forEach.call(c.querySelectorAll('.voz-btn,button,details,pre,.src,img,video,script,style'), function (n) { n.remove(); });
    Array.prototype.forEach.call(c.querySelectorAll('li,p,tr,h1,h2,h3,h4,div,br'), function (n) { n.appendChild(document.createTextNode('. ')); });
    return (c.textContent || '').replace(/\[[^\]]*\]/g, ' ').replace(/https?:\/\/\S+/g, ' ').replace(/[*_`#>|]+/g, ' ').replace(/\s+/g, ' ').replace(/(\.\s*){2,}/g, '. ').trim();
  }
  function recorta(t, max) {
    if (t.length <= max) return t;
    var cut = t.slice(0, max), i = Math.max(cut.lastIndexOf('. '), cut.lastIndexOf('? '), cut.lastIndexOf('! '));
    return (i > 200 ? cut.slice(0, i + 1) : cut) + T('sigue');
  }
  function mejorVoz() {
    var vs = (window.speechSynthesis && speechSynthesis.getVoices && speechSynthesis.getVoices()) || [], best = null, bs = -1;
    var pref = en() ? /^en/i : /^es/i;
    vs.forEach(function (v) {
      if (!v.lang || !pref.test(v.lang.replace('_', '-'))) return;
      var s = 1, l = v.lang.replace('_', '-').toLowerCase(), n = (v.name || '');
      if (/premium|enhanced|mejorada|siri|neural|natural/i.test(n)) s += 6;
      if (!en()) { if (l === 'es-co') s += 3; else if (l === 'es-mx' || l === 'es-us') s += 2; }
      if (v.localService) s += 1;
      if (s > bs) { bs = s; best = v; }
    });
    return best;
  }
  var hablaCb = null, sinte = null;
  function pararVoz() {
    var cb = hablaCb; hablaCb = null;
    try { if (tts && tts.stop) tts.stop(); } catch (e) {}
    try { if (window.speechSynthesis) speechSynthesis.cancel(); } catch (e) {}
    return cb;
  }
  function hablar(texto, fin) {
    pararVoz(); var listo = false;
    function ok() { if (listo) return; listo = true; if (hablaCb === ok) hablaCb = null; fin(); }
    hablaCb = ok;
    function sintetizador() {
      if (!window.speechSynthesis) { ok(); return; }
      var v = mejorVoz(), ps = [], cur = '';
      texto.split(/(?<=[.!?:;])\s+/).forEach(function (s) { if ((cur + ' ' + s).length > 220 && cur) { ps.push(cur); cur = s; } else cur = (cur ? cur + ' ' : '') + s; });
      if (cur) ps.push(cur);
      ps.forEach(function (p, i) {
        var u = new SpeechSynthesisUtterance(p); u.lang = v ? v.lang : (en() ? 'en-US' : 'es-CO'); if (v) u.voice = v; u.rate = 0.97;
        u.onend = function () { if (i === ps.length - 1) ok(); }; u.onerror = function () { if (i === ps.length - 1) ok(); };
        speechSynthesis.speak(u);
      });
    }
    if (tts) {
      try {
        tts.speak(texto.slice(0, 1900), { language: en() ? 'en' : 'es' }).then(ok).catch(function (e) {
          var c = e && e.code;
          if (c === 'viewer_stopped' || c === 'stopped' || c === 'interrupted') return; /* interrumpido a propósito */
          if (!listo) sintetizador();
        });
      } catch (e) { sintetizador(); }
    } else sintetizador();
  }

  /* ---------- interfaz ---------- */
  var una = false, ocultaResp = false, modo = false, fase = 'idle', vacios = 0, eng = null, ivEsp = null, lock = null, cicloId = 0;
  function barra() {
    var b = $('ch_conv_bar'); if (b) return b;
    var f = $('ch_f'); if (!f) return null;
    b = document.createElement('div'); b.id = 'ch_conv_bar'; b.hidden = true;
    b.innerHTML = '<div id="ch_conv_tx" aria-live="polite"></div><div id="ch_conv_bt"><button type="button" id="ch_conv_int"></button><button type="button" id="ch_conv_fin"></button></div>';
    f.parentNode.insertBefore(b, f);
    $('ch_conv_int').addEventListener('click', interrumpir);
    $('ch_conv_fin').addEventListener('click', function () { terminar(T('fin')); });
    return b;
  }
  function pinta(txt, fase2) {
    var b = barra(); if (!b) return; b.hidden = !modo; $('ch_conv_tx').textContent = txt || '';
    var i = $('ch_conv_int'), f = $('ch_conv_fin');
    i.textContent = fase2 === 'toque' ? T('toque') : T('interrumpir'); i.hidden = !(fase2 === 'habla' || fase2 === 'toque' || fase2 === 'espera');
    f.textContent = T('terminar'); b.className = 'f-' + (fase2 || 'idle');
    var c = $('ch_conv'); if (c) { c.classList.toggle('on', modo); c.textContent = modo ? T('terminar') : T('conv'); }
  }
  function est(m) {
    if (m && esAvisoMic(m)) { if (avisoVisto()) { m = ''; quieto(); } else marcaVisto(); }
    var e = $('ch_voz_st'); if (e) { e.textContent = m || ''; e.hidden = !m; }
    var t = $('ch_toast');
    if (!m) { if (t) t.hidden = true; return; }
    if (!t) { t = document.createElement('div'); t.id = 'ch_toast'; t.setAttribute('role', 'alert'); t.style.cssText = 'position:fixed;left:10px;right:10px;bottom:12px;z-index:99999;background:#0b2f5b;color:#fff;padding:12px 14px;border-radius:10px;font:14px/1.4 -apple-system,sans-serif;box-shadow:0 2px 12px rgba(0,0,0,.4)'; t.addEventListener('click', function () { t.hidden = true; }); document.body.appendChild(t); }
    t.textContent = m + '  [' + info() + ']'; t.hidden = false; clearTimeout(t._tm); t._tm = setTimeout(function () { t.hidden = true; }, 14000);
  }
  function wake(on) {
    try {
      if (on && navigator.wakeLock && !lock) navigator.wakeLock.request('screen').then(function (l) { lock = l; l.addEventListener('release', function () { lock = null; }); }).catch(function () {});
      if (!on && lock) { lock.release(); lock = null; }
    } catch (e) {}
  }
  function terminar(msg) {
    modo = false; una = false; fase = 'idle'; cicloId++; clearInterval(ivEsp); pararVoz();
    try { if (eng) eng.parar(); } catch (e) {} eng = null; dictCb = null; wake(false);
    pinta('', 'idle'); if (msg) est(msg);
  }
  function interrumpir() {
    if (!modo) return;
    if (fase === 'habla' || fase === 'espera') { cicloId++; clearInterval(ivEsp); pararVoz(); escucha(true); }
    else if (fase === 'toque') escucha(true);
  }

  function unlockVoz() { try { if (window.speechSynthesis && window.SpeechSynthesisUtterance) { var u0 = new SpeechSynthesisUtterance('.'); u0.volume = 0; speechSynthesis.speak(u0); } } catch (e) {} }
  function ocultar(b) {
    b._ao = true; var p = b.previousElementSibling; if (p && p.className === 'ao-bar') { b.classList.add('ao-oc'); return; }
    var bar = document.createElement('div'); bar.className = 'ao-bar'; bar.style.cssText = 'margin:6px 0;padding:8px 10px;border:1px dashed var(--ac);border-radius:10px;font-size:.85em';
    var sp = document.createElement('span'); sp.textContent = en() ? '🔊 Voice answer ' : '🔊 Respuesta por voz ';
    var bt = document.createElement('button'); bt.type = 'button'; bt.textContent = en() ? '👁 Show text' : '👁 Ver texto'; bt.style.cssText = 'margin-left:8px;padding:4px 10px;border-radius:999px;border:1px solid var(--ac);background:transparent;color:var(--ac);font:inherit;cursor:pointer';
    bt.onclick = function () { var h = b.classList.toggle('ao-oc'); bt.textContent = h ? (en() ? '👁 Show text' : '👁 Ver texto') : (en() ? '🙈 Hide text' : '🙈 Ocultar texto'); };
    bar.appendChild(sp); bar.appendChild(bt); b.parentNode.insertBefore(bar, b); b.classList.add('ao-oc');
  }
  var QPUT = function (t) { var q = $('ch_q'); if (!q) return; q.value = t; q.dispatchEvent(new Event('input', { bubbles: true })); };
  function enviarVoz(texto) {
    var corr = (window.AOVoz && window.AOVoz.corregir) ? window.AOVoz.corregir(texto) : texto;
    QPUT(corr);
    var f = $('ch_f'), n = document.querySelectorAll('#ch_chat .m.a').length;
    fase = 'espera'; pinta(T('pensando'), 'espera'); ocultaResp = true;
    var id = ++cicloId;
    if (f && f.requestSubmit) f.requestSubmit(); else if ($('ch_go')) $('ch_go').click();
    vigilar(n, id);
  }
  function vigilar(nPrev, id) {
    clearInterval(ivEsp);
    var t0 = Date.now(), prev = '', desde = 0;
    ivEsp = setInterval(function () {
      if (!modo || id !== cicloId) { clearInterval(ivEsp); return; }
      var bubs = document.querySelectorAll('#ch_chat .m.a'), stop = $('ch_stop'), ocupado = stop && !stop.hidden, b = bubs[bubs.length - 1];
      if (ocultaResp && bubs.length > nPrev && b && !b._ao) ocultar(b);
      if (bubs.length > nPrev && !ocupado && b && !b.querySelector('.st')) {
        var tx = textoBub(b);
        if (tx.length >= 10) { if (tx === prev) { if (Date.now() - desde > 1500) { clearInterval(ivEsp); responde(tx, id); } } else { prev = tx; desde = Date.now(); } }
      }
      if (Date.now() - t0 > 180000) { clearInterval(ivEsp); escucha(false); }
    }, 400);
  }
  function responde(tx, id) {
    if (!modo || id !== cicloId) return;
    fase = 'habla'; pinta(T('hablando'), 'habla');
    hablar(recorta(pronun(tx), 1500), function () { if (modo && id === cicloId) { if (una) terminar(); else escucha(false); } });
  }
  function escucha(desdeToque) {
    if (!modo) return;
    if (!hayEscucha()) { fase = 'idle'; pinta(T('soloLeer'), 'solo'); return; }
    fase = 'escucha'; pinta(T('hable'), 'escucha'); var id = ++cicloId;
    eng = escuchar(function (t) { if (modo && id === cicloId) { var q = $('ch_q'); if (q && t) QPUT(t); } }, function (texto, err) {
      if (!modo || id !== cicloId) return;
      if (err === 'mudo' || err === 'otro') { sinOido = true; est(T('mudo')); escucha(false); return; }
      if (err === 'permiso') {
        if (desdeToque || vacios === 0 && !window.__aoMicOk) { diagnostico(function (m) { terminar(); est(m); }); return; }
        fase = 'toque'; pinta('', 'toque'); return; /* el reinicio automático necesita un toque (iOS) */
      }
      window.__aoMicOk = true;
      texto = (texto || '').trim();
      if (!texto) { vacios++; if (vacios >= 3) { terminar(T('silencio')); return; } escucha(false); return; }
      vacios = 0;
      if (T('cmdFin').test(texto)) { QPUT(''); terminar(T('fin')); return; }
      enviarVoz(texto);
    });
  }
  function alternarConv() {
    if (modo) { terminar(T('fin')); return; }
    est(''); modo = true; vacios = 0; wake(true); cap();
    try { if (window.speechSynthesis && window.SpeechSynthesisUtterance) { var u0 = new SpeechSynthesisUtterance('.'); u0.volume = 0; speechSynthesis.speak(u0); } } catch (e) {} /* desbloquea la voz en iOS con este toque */
    escucha(true);
  }
  var escuchaOrig = escucha;
  escucha = function (d) { if (modo && !hayEscucha()) { var n = document.querySelectorAll('#ch_chat .m.a').length; fase = 'espera'; pinta(T('soloLeer'), 'solo'); ocultaResp = false; vigilar(n, ++cicloId); return; } return escuchaOrig(d); };

  /* ---------- botón 🎤 (dictado simple): ahora con motor adaptable y diagnóstico ---------- */
  function micSimple() {
    var activo = false, m = null;
    var old = $('ch_mic'); if (!old) return;
    var b = old.cloneNode(true); old.parentNode.replaceChild(b, old);
    b.addEventListener('click', function () {
      if (activo) { try { m.parar(); } catch (e) {} return; }
      if (modo) terminar(); unlockVoz();
      cap(); if (!hayEscucha()) { try { $('ch_q').focus(); } catch (e) {} est(T('sinSR')); diagnostico(function (x) { est(x); }); return; }
      var q = $('ch_q'), base = (q.value || '').trim(); est(T('escuchando')); activo = true; b.classList.add('on'); b.textContent = '⏹';
      m = escuchar(function (t) { QPUT((base ? base + ' ' : '') + ((window.AOVoz && window.AOVoz.corregir) ? window.AOVoz.corregir(t) : t)); }, function (t, err) {
        activo = false; b.classList.remove('on'); b.textContent = '🎤'; est('');
        if (err === 'mudo' || err === 'otro') est(T('mudo'));
        else if (err === 'permiso') diagnostico(function (x) { est(x); });
        else if (t) { modo = true; una = true; vacios = 0; wake(true); QPUT(''); enviarVoz((base ? base + ' ' : '') + t); }
        if (!t) { var q2 = $('ch_q'); if (q2) q2.focus(); }
      });
    });
  }

  function css() {
    var s = document.createElement('style');
    s.textContent = '.m.a.ao-oc{display:none!important}#ch_f #ch_conv{flex:0 0 auto;background:transparent;color:var(--ac);padding:8px 10px;font-size:15px;line-height:1;border:1px solid var(--ac);border-radius:8px}#ch_f #ch_conv.on{background:var(--bad);border-color:var(--bad);color:#fff}' +
      '#ch_conv_bar{margin:0 12px 6px;padding:10px;border:2px solid var(--ac);border-radius:12px;font-size:.9em;line-height:1.35}#ch_conv_bar[hidden]{display:none}#ch_conv_bt{display:flex;gap:8px;margin-top:8px}#ch_conv_bt button{flex:1;padding:14px 8px;font:inherit;font-size:1.05em;font-weight:600;border-radius:10px;border:1px solid var(--ac);background:transparent;color:var(--ac);cursor:pointer}#ch_conv_bt button[hidden]{display:none}#ch_conv_bt #ch_conv_fin{background:var(--bad);border-color:var(--bad);color:#fff}#ch_conv_bar.f-toque #ch_conv_int{background:var(--ac);color:var(--on-ac)}';
    document.head.appendChild(s);
  }
  function arrancar() {
    var f = $('ch_f'), m = $('ch_mic');
    if (!f || !m) { setTimeout(arrancar, 300); return; }
    if ($('ch_conv')) return;
    css(); cap(); micSimple();
    var b = document.createElement('button'); b.type = 'button'; b.id = 'ch_conv'; b.className = 'sec'; b.textContent = T('conv'); b.title = T('convT'); b.setAttribute('aria-label', T('convT'));
    $('ch_mic').parentNode.insertBefore(b, $('ch_mic').nextSibling); b.addEventListener('click', alternarConv);
    new MutationObserver(function () { var c = $('ch_conv'); if (c && !modo) c.textContent = T('conv'); }).observe(document.documentElement, { attributes: true, attributeFilter: ['lang'] });
    window.addEventListener('pagehide', function () { terminar(); });
  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', arrancar); else arrancar();
  var IOS = /iPad|iPhone|iPod/.test(navigator.userAgent) || (navigator.platform === 'MacIntel' && navigator.maxTouchPoints > 1);
  function iosModo() {
    if (!IOS) return;
    var f = $('ch_f'); if (!f || !$('ch_go')) { setTimeout(iosModo, 300); return; }
    if ($('ch_autoleer')) return;
    document.documentElement.classList.add('ao-ios');
    var st = document.createElement('style');
    st.textContent = '.ao-ios #ch_f #ch_mic,.ao-ios #ch_f #ch_conv,.ao-ios #ch_conv_bar,.ao-ios #ch_f button.ao-mic-x{display:none!important}#ch_f #ch_autoleer{flex:0 0 auto;background:transparent;color:var(--ac);padding:8px 10px;font-size:15px;line-height:1;border:1px solid var(--ac);border-radius:8px}#ch_f #ch_autoleer.on{background:var(--ac);color:var(--on-ac)}';
    document.head.appendChild(st);
    function barre() { Array.prototype.forEach.call(f.querySelectorAll('button'), function (x) { var t = (x.textContent || '').trim(); if ((t === '🎤' || t === '⏹') && x.id !== 'ch_autoleer') x.classList.add('ao-mic-x'); }); }
    barre(); var nb = 0, ib = setInterval(function () { barre(); if (++nb > 12) clearInterval(ib); }, 1000);
    var on; try { on = localStorage.getItem('ao_autoleer') !== '0'; } catch (e) { on = true; }
    var b = document.createElement('button'); b.type = 'button'; b.id = 'ch_autoleer'; b.className = 'sec';
    function pinta2() { b.textContent = on ? '🔊 Voz' : '🔇 Voz'; b.classList.toggle('on', on); b.title = en() ? 'Read answers aloud' : 'Leer las respuestas en voz alta'; b.setAttribute('aria-label', b.title); }
    pinta2(); f.insertBefore(b, $('ch_go'));
    b.addEventListener('click', function () { on = !on; try { localStorage.setItem('ao_autoleer', on ? '1' : '0'); } catch (e) {} pinta2(); if (on) unlockVoz(); else pararVoz(); });
    var unl = function () { if (on) unlockVoz(); }; document.addEventListener('click', unl, { once: true, capture: true });
    var q = $('ch_q'); if (q) q.placeholder = en() ? 'Type, or dictate with the iOS keyboard mic (🎤 bottom right)' : 'Escriba, o dicte con el 🎤 del teclado de iOS (abajo a la derecha)';
    var nHab = document.querySelectorAll('#ch_chat .m.a').length, prev = '', desde = 0;
    setInterval(function () {
      var bubs = document.querySelectorAll('#ch_chat .m.a'), stop = $('ch_stop'), busy = stop && !stop.hidden;
      if (bubs.length < nHab || !on) { nHab = bubs.length; return; }
      if (bubs.length > nHab && !busy) {
        var bb = bubs[bubs.length - 1]; if (bb.querySelector('.st')) return;
        var tx = textoBub(bb); if (tx.length < 10) return;
        if (tx === prev) { if (Date.now() - desde > 1500) { nHab = bubs.length; prev = ''; hablar(recorta(pronun(tx), 1500), function () {}); } } else { prev = tx; desde = Date.now(); }
      }
    }, 500);
  }
  iosModo();
  window.AOVoz2 = { _estado: function () { return { modo: modo, fase: fase, vacios: vacios }; } };
})();
