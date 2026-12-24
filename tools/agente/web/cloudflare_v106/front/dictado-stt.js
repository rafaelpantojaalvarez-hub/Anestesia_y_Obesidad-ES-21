/* Dictado con grabación propia (autor, 22-dic-2026): graba SIN cortar por pausas y transcribe en el servidor (Workers AI Whisper, /api/transcribir).
   🎤 empieza · ⏹ termina · Enviar termina, espera la transcripción y envía todo lo acumulado.
   Audio: se captura PCM, se parte en trozos en las pausas (o cada 15 s) y se manda como WAV 16 kHz mono; no se guarda en ninguna parte.
   Si el navegador no puede grabar o el servidor no tiene la transcripción, se restablece el dictado del navegador. */
/* Correcciones: reintenta los trozos que fallan, no corta frases a los 9 s, avisa si falta texto, abre el micrófono dentro del toque
   y manda menos audio repetido. La ruta /api/transcribir no cambia. */
(function () {
  'use strict';
  var AC = window.AudioContext || window.webkitAudioContext;
  if (!AC || !navigator.mediaDevices || !navigator.mediaDevices.getUserMedia) return;
  function $(i) { return document.getElementById(i); }
  function en() { return document.documentElement.lang === 'en' || window.LANG === 'en'; }
  var TX = {
    es: { esc: 'Grabando… hable con calma; las pausas no cortan. Toque ⏹ o Enviar para terminar.', tr: 'Transcribiendo…', ndn: 'No se escuchó voz. Toque 🎤 y hable.', perm: 'El micrófono está bloqueado. Permítalo para esta página en los ajustes del navegador.', lim: 'Demasiado dictado por ahora. Espere un momento.', err: 'No se pudo transcribir una parte. Revise el texto.', abre: 'Abriendo el micrófono… espere para hablar.', noab: 'El micrófono no arrancó. Toque 🎤 otra vez.', falta: '⚠️ Falta una parte del dictado. Revise y complete el texto antes de enviar.', fallback: 'La transcripción no está disponible; se usa el dictado del navegador.' },
    en: { esc: 'Recording… speak calmly; pauses do not stop it. Tap ⏹ or Send to finish.', tr: 'Transcribing…', ndn: 'No voice heard. Tap 🎤 and speak.', perm: 'The microphone is blocked. Allow it for this page in the browser settings.', lim: 'Too much dictation for now. Wait a moment.', err: 'Part of the audio could not be transcribed. Check the text.', abre: 'Opening the microphone… wait to speak.', noab: 'The microphone did not start. Tap 🎤 again.', falta: '⚠️ Part of the dictation is missing. Check and complete the text before sending.', fallback: 'Transcription is not available; browser dictation is used.' }
  };
  function T(k) { return TX[en() ? 'en' : 'es'][k]; }
  function est(m) { var e = $('ch_voz_st'); if (!e) { var f = $('ch_f'); if (!f) return; e = document.createElement('div'); e.id = 'ch_voz_st'; e.setAttribute('aria-live', 'polite'); f.parentNode.insertBefore(e, f); } e.textContent = m || ''; e.hidden = !m; }

  var orig = null, btn = null, grabando = false, ctx = null, stream = null, proc = null, src = null;
  var base = '', segs = [], cur = null, vivos = new Set(), fallo = false, esperando = null, alerta = false, arrancando = false, ruido = 0.004;
  var RATE = 16000, MIN_S = 0.8, LARGO_S = 7, MAX_S = 15, SIL_MS = 800, SIL_CORTO = 250, SNAP_MS = 2500;
  var ALUCINA = /^(gracias\.?|thank you\.?|thanks for watching\.?|subt[ií]tulos.*|suscr[ií]bete.*|\.+)$/i;

  function wav(f32, inRate) {   // reduce a 16 kHz mono y codifica WAV de 16 bits
    var ratio = inRate / RATE, n = Math.floor(f32.length / ratio), out = new DataView(new ArrayBuffer(44 + n * 2));
    function w(o, s) { for (var i = 0; i < s.length; i++) out.setUint8(o + i, s.charCodeAt(i)); }
    w(0, 'RIFF'); out.setUint32(4, 36 + n * 2, true); w(8, 'WAVE'); w(12, 'fmt '); out.setUint32(16, 16, true); out.setUint16(20, 1, true); out.setUint16(22, 1, true);
    out.setUint32(24, RATE, true); out.setUint32(28, RATE * 2, true); out.setUint16(32, 2, true); out.setUint16(34, 16, true); w(36, 'data'); out.setUint32(40, n * 2, true);
    for (var i = 0; i < n; i++) { var a = Math.floor(i * ratio), b = Math.min(f32.length, Math.floor((i + 1) * ratio)), s = 0, c = 0; for (var k = a; k < b; k++) { s += f32[k]; c++; } var v = c ? s / c : 0; v = Math.max(-1, Math.min(1, v)); out.setInt16(44 + i * 2, v < 0 ? v * 0x8000 : v * 0x7fff, true); }
    return out.buffer;
  }
  function nuevo() { return { bufs: [], n: 0, hablo: false, silMs: 0, ult: 0, seq: 0, ok: 0, vuelo: 0, texto: '', final: false }; }
  function planas(c) { var t = new Float32Array(c.n), o = 0; c.bufs.forEach(function (b) { t.set(b, o); o += b.length; }); return t; }
  function pinta2() {   // el cuadro = lo que ya había + todos los segmentos transcritos (provisionales o finales)
    var q = $('ch_q'); if (!q) return;
    var t = segs.map(function (g) { return g.texto; }).filter(Boolean).join(' ');
    q.value = (base ? base + (t ? ' ' : '') : '') + t; q.dispatchEvent(new Event('input', { bubbles: true }));
  }
  function espera(ms) { return new Promise(function (ok) { setTimeout(ok, ms); }); }
  function pide(datos, final, intento) {   // los trozos finales se reintentan hasta 3 veces; los provisionales no
    var ab = window.AbortController ? new AbortController() : null, tm = setTimeout(function () { if (ab) ab.abort(); }, 20000);
    function otra() { return final && intento < 3 ? espera(700 * Math.pow(2, intento)).then(function () { return pide(datos, final, intento + 1); }) : null; }
    return fetch('/api/transcribir?lang=' + (en() ? 'en' : 'es'), { method: 'POST', headers: { 'Content-Type': 'audio/wav' }, body: datos, signal: ab ? ab.signal : undefined }).then(function (r) {
      if (r.status === 501 || r.status === 404) { fallo = true; return null; }
      if (r.status === 429 || r.status >= 500) return { otra: true };
      return r.ok ? r.json() : null;
    }).catch(function () { return { otra: true }; }).then(function (j) { clearTimeout(tm); return j && j.otra ? otra() : j; });
  }
  function snapshot(c, final) {   // transcribe TODO lo que va del segmento (la versión nueva reemplaza a la provisional anterior)
    if (final) c.final = true;
    if (!c.hablo || c.n < 0.3 * ctx.sampleRate) return;
    var seq = ++c.seq, datos = wav(planas(c), ctx.sampleRate), dur = c.n / ctx.sampleRate; c.vuelo++; c.ult = Date.now();
    var p = pide(datos, final, 0).then(function (j) {
      if (j && typeof j.text === 'string') { if (seq > c.ok) { c.ok = seq; var t = j.text.trim(); c.texto = (dur < 2 && ALUCINA.test(t)) ? '' : t; pinta2(); } }
      else if (final) { alerta = true; est(T('falta')); }
    }).then(function () { c.vuelo--; vivos.delete(p); });
    vivos.add(p);
  }
  function siguiente(c) { var n = nuevo(); var cola = c.bufs.slice(-2); n.bufs = cola; n.n = cola.reduce(function (a, b) { return a + b.length; }, 0); segs.push(n); cur = n; }
  function alProceso(ev) {
    if (!grabando || !cur) return;
    var d = ev.inputBuffer.getChannelData(0), c = new Float32Array(d.length); c.set(d); cur.bufs.push(c); cur.n += c.length;
    var s = 0; for (var i = 0; i < d.length; i += 8) s += d[i] * d[i]; var rms = Math.sqrt(s / (d.length / 8)), dt = d.length / ctx.sampleRate;
    ruido = rms < ruido ? rms * 0.3 + ruido * 0.7 : Math.min(ruido * 1.005 + 1e-6, 0.006);   // se adapta al ruido y a voces bajas
    if (rms > Math.max(0.004, Math.min(0.012, ruido * 2.5))) { cur.hablo = true; cur.silMs = 0; } else cur.silMs += dt * 1000;
    var dur = cur.n / ctx.sampleRate;
    if (!cur.hablo) {   // todavía sin voz: se conserva solo un instante previo
      if (dur > 1) { var keep = Math.ceil(0.4 * ctx.sampleRate / 4096); if (cur.bufs.length > keep) { cur.bufs = cur.bufs.slice(-keep); cur.n = cur.bufs.reduce(function (a, b) { return a + b.length; }, 0); } }
      return;
    }
    if ((cur.silMs >= SIL_MS && dur >= MIN_S) || (dur >= LARGO_S && cur.silMs >= SIL_CORTO) || dur >= MAX_S) { snapshot(cur, true); siguiente(cur); }   // fin de frase: versión final y nuevo segmento
    else if (Date.now() - cur.ult >= Math.max(SNAP_MS, dur * 700) && cur.vuelo < 1 && dur >= MIN_S) snapshot(cur, false);      // mientras habla: versión provisional cada 2,5 s o más
  }
  function pinta() { if (!btn) return; btn.textContent = grabando ? '⏹' : '🎤'; btn.classList.toggle('on', grabando); }
  async function empezar() {
    if (arrancando) return;   // un segundo toque mientras abre no lanza otra grabación
    arrancando = true; est(T('abre'));
    try {
      try { if (window.speechSynthesis) window.speechSynthesis.cancel(); } catch (e) {}
      ctx = new AC(); var desp = ctx.state === 'suspended' ? ctx.resume() : null; if (desp && desp.catch) desp.catch(function () {});   // dentro del toque: Safari lo exige
      try { stream = await navigator.mediaDevices.getUserMedia({ audio: { echoCancellation: true, noiseSuppression: true, autoGainControl: true, channelCount: 1 } }); }
      catch (e) { limpiar(); est(T(e && e.name === 'NotAllowedError' ? 'perm' : 'noab')); return; }
      if (ctx.state !== 'running') await Promise.race([ctx.resume(), espera(1500)]);
      if (ctx.state !== 'running') { limpiar(); est(T('noab')); return; }
      src = ctx.createMediaStreamSource(stream); proc = ctx.createScriptProcessor(4096, 1, 1);
      proc.onaudioprocess = alProceso; src.connect(proc); proc.connect(ctx.destination);
      ctx.onstatechange = function () { if (grabando && ctx && ctx.state !== 'running') { try { ctx.resume().catch(function () {}); } catch (e) {} } };
      stream.getTracks().forEach(function (t) { t.onended = function () { if (grabando) terminar(); }; });
      var q = $('ch_q'); base = (q && q.value || '').trim(); segs = []; fallo = false; alerta = false; ruido = 0.004; cur = nuevo(); segs.push(cur);
      grabando = true; pinta(); est(T('esc'));
    } catch (e) { limpiar(); est(T('noab')); }
    finally { arrancando = false; }
  }
  function limpiar() {
    try { proc && (proc.onaudioprocess = null, proc.disconnect()); } catch (e) {} try { src && src.disconnect(); } catch (e) {}
    try { stream && stream.getTracks().forEach(function (t) { t.stop(); }); } catch (e) {} try { ctx && ctx.close(); } catch (e) {}
    proc = src = stream = ctx = null;
  }
  function terminar() {   // promesa que se cumple cuando todo el audio ya fue transcrito
    if (esperando) return esperando;
    if (!grabando && !vivos.size) return Promise.resolve();
    if (grabando) { grabando = false; if (cur) snapshot(cur, true); limpiar(); pinta(); }
    if (vivos.size) est(T('tr'));
    function drena() { return vivos.size ? Promise.all(Array.from(vivos)).then(drena) : Promise.resolve(); }
    esperando = drena().then(function () {
      esperando = null; pinta2();
      if (fallo) { est(T('fallback')); restaurar(); } else if (alerta) est(T('falta')); else if (!segs.some(function (g) { return g.texto; })) est(T('ndn')); else est('');
      var q = $('ch_q'); if (q && !document.activeElement) q.focus();
    });
    return esperando;
  }
  function restaurar() { grabando = false; pinta(); if (btn && orig && orig.getAttribute('data-fb') === '1' && btn.parentNode) { btn.parentNode.removeChild(btn); btn = null; } else if (btn && orig && btn.parentNode) { btn.parentNode.replaceChild(orig, btn); btn = null; } desactivado = true; }
  var desactivado = false;
  var disp = null;   // ¿el servidor tiene la transcripción? (si no, se queda el dictado del navegador)
  function salud(n) {   // un fallo puntual de red ya no desactiva el dictado: se reintenta
    fetch('/api/health').then(function (r) { if (!r.ok) throw 0; return r.json(); }).then(function (j) { disp = !!(j && j.dictado); if (!disp) desactivado = true; })
      .catch(function () { if (n < 4) setTimeout(function () { salud(n + 1); }, 1500 * (n + 1)); else desactivado = true; });
  }
  try { salud(0); } catch (e) { desactivado = true; }
  function instalar() {
    if (desactivado || disp !== true) return;
    var b = $('ch_mic');
    if (!b) {   // respaldo (24-dic-2026): si el botón 🎤 del navegador no llegó a crearse (script de voz caído, iPhone antiguo), se crea aquí
      var f = $('ch_f'); if (!f) return;
      b = document.createElement('button'); b.type = 'button'; b.id = 'ch_mic'; b.className = 'sec'; b.textContent = '🎤'; b.setAttribute('data-fb', '1');
      b.title = en() ? 'Dictate your question (review the text before sending)' : 'Dictar la pregunta por voz (revise el texto antes de enviar)'; b.setAttribute('aria-label', b.title);
      f.insertBefore(b, $('ch_go'));
    }
    if (b.getAttribute('data-stt') === '1') return;
    orig = b; btn = b.cloneNode(true); btn.setAttribute('data-stt', '1'); b.parentNode.replaceChild(btn, b);
    btn.addEventListener('click', function () { if (grabando) terminar(); else empezar(); });
    pinta();
  }
  // Enviar: detiene la grabación, espera la transcripción y recién entonces envía todo lo acumulado.
  document.addEventListener('submit', function (e) {
    if (!e.target || e.target.id !== 'ch_f' || e.target.getAttribute('data-stt-ok') === '1') return;
    if (!grabando && !vivos.size) return;
    e.preventDefault(); e.stopImmediatePropagation();
    var f = e.target; terminar().then(function () { if (alerta || fallo) return;   // falta texto: no se envía solo, el médico lo revisa
      f.setAttribute('data-stt-ok', '1'); try { f.requestSubmit(); } finally { f.removeAttribute('data-stt-ok'); } });
  }, true);
  setInterval(instalar, 700); instalar();
  window.AODictadoSTT = { activo: function () { return grabando; } };
})();
