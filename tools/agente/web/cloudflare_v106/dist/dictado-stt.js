/* Dictado con grabación propia (autor, 22-dic-2026): graba SIN cortar por pausas y transcribe en el servidor (Workers AI Whisper, /api/transcribir).
   🎤 empieza · ⏹ termina · Enviar termina, espera la transcripción y envía todo lo acumulado.
   Audio: se captura PCM, se parte en trozos en las pausas (o cada 15 s) y se manda como WAV 16 kHz mono; no se guarda en ninguna parte.
   Si el navegador no puede grabar o el servidor no tiene la transcripción, se restablece el dictado del navegador. */
(function () {
  'use strict';
  var AC = window.AudioContext || window.webkitAudioContext;
  if (!AC || !navigator.mediaDevices || !navigator.mediaDevices.getUserMedia) return;
  function $(i) { return document.getElementById(i); }
  function en() { return document.documentElement.lang === 'en' || window.LANG === 'en'; }
  var TX = {
    es: { esc: 'Grabando… hable con calma; las pausas no cortan. Toque ⏹ o Enviar para terminar.', tr: 'Transcribiendo…', ndn: 'No se escuchó voz. Toque 🎤 y hable.', perm: 'El micrófono está bloqueado. Permítalo para esta página en los ajustes del navegador.', lim: 'Demasiado dictado por ahora. Espere un momento.', err: 'No se pudo transcribir una parte. Revise el texto.', fallback: 'La transcripción no está disponible; se usa el dictado del navegador.' },
    en: { esc: 'Recording… speak calmly; pauses do not stop it. Tap ⏹ or Send to finish.', tr: 'Transcribing…', ndn: 'No voice heard. Tap 🎤 and speak.', perm: 'The microphone is blocked. Allow it for this page in the browser settings.', lim: 'Too much dictation for now. Wait a moment.', err: 'Part of the audio could not be transcribed. Check the text.', fallback: 'Transcription is not available; browser dictation is used.' }
  };
  function T(k) { return TX[en() ? 'en' : 'es'][k]; }
  function est(m) { var e = $('ch_voz_st'); if (!e) { var f = $('ch_f'); if (!f) return; e = document.createElement('div'); e.id = 'ch_voz_st'; e.setAttribute('aria-live', 'polite'); f.parentNode.insertBefore(e, f); } e.textContent = m || ''; e.hidden = !m; }

  var orig = null, btn = null, grabando = false, ctx = null, stream = null, proc = null, src = null;
  var buf = [], nbuf = 0, silMs = 0, hablo = false, pico = 0, base = '', acum = '', cola = Promise.resolve(), pend = 0, fallo = false, esperando = null;
  var RATE = 16000, MIN_S = 3.5, MAX_S = 14, SIL_S = 0.6, UMBRAL = 0.012;

  function wav(f32, inRate) {   // reduce a 16 kHz mono y codifica WAV de 16 bits
    var ratio = inRate / RATE, n = Math.floor(f32.length / ratio), out = new DataView(new ArrayBuffer(44 + n * 2));
    function w(o, s) { for (var i = 0; i < s.length; i++) out.setUint8(o + i, s.charCodeAt(i)); }
    w(0, 'RIFF'); out.setUint32(4, 36 + n * 2, true); w(8, 'WAVE'); w(12, 'fmt '); out.setUint32(16, 16, true); out.setUint16(20, 1, true); out.setUint16(22, 1, true);
    out.setUint32(24, RATE, true); out.setUint32(28, RATE * 2, true); out.setUint16(32, 2, true); out.setUint16(34, 16, true); w(36, 'data'); out.setUint32(40, n * 2, true);
    for (var i = 0; i < n; i++) { var a = Math.floor(i * ratio), b = Math.min(f32.length, Math.floor((i + 1) * ratio)), s = 0, c = 0; for (var k = a; k < b; k++) { s += f32[k]; c++; } var v = c ? s / c : 0; v = Math.max(-1, Math.min(1, v)); out.setInt16(44 + i * 2, v < 0 ? v * 0x8000 : v * 0x7fff, true); }
    return out.buffer;
  }
  function junta() { var t = new Float32Array(nbuf), o = 0; buf.forEach(function (b) { t.set(b, o); o += b.length; }); buf = []; nbuf = 0; return t; }
  function pon(texto) {
    if (!texto) return; acum = (acum ? acum + ' ' : '') + texto;
    var q = $('ch_q'); if (!q) return; q.value = (base ? base + ' ' : '') + acum; q.dispatchEvent(new Event('input', { bubbles: true }));
  }
  function enviaTrozo(f32, rate) {
    var datos = wav(f32, rate); pend++;
    cola = cola.then(function () {
      return fetch('/api/transcribir?lang=' + (en() ? 'en' : 'es'), { method: 'POST', headers: { 'Content-Type': 'audio/wav' }, body: datos }).then(function (r) {
        if (r.status === 501 || r.status === 404) { fallo = true; return null; }
        if (r.status === 429) { est(T('lim')); return null; }
        if (!r.ok) { est(T('err')); return null; }
        return r.json();
      }).then(function (j) { if (j && j.text) pon(j.text); }).catch(function () { est(T('err')); });
    }).then(function () { pend--; });
  }
  function corta(final) {
    if (!nbuf) return; var t = junta(), rate = ctx ? ctx.sampleRate : 48000;
    if (!hablo && !final) { hablo = false; pico = 0; silMs = 0; return; }   // trozo sin voz: no se transcribe
    if (!hablo) { pico = 0; return; }
    hablo = false; pico = 0; silMs = 0; enviaTrozo(t, rate);
  }
  function alProceso(ev) {
    if (!grabando) return;
    var d = ev.inputBuffer.getChannelData(0), c = new Float32Array(d.length); c.set(d); buf.push(c); nbuf += c.length;
    var s = 0; for (var i = 0; i < d.length; i += 8) s += d[i] * d[i]; var rms = Math.sqrt(s / (d.length / 8));
    var dt = d.length / ctx.sampleRate;
    if (rms > UMBRAL) { hablo = true; silMs = 0; } else silMs += dt * 1000;
    var dur = nbuf / ctx.sampleRate;
    if ((dur >= MIN_S && hablo && silMs >= SIL_S * 1000) || dur >= MAX_S) corta(false);
    else if (!hablo && dur > 1) { var keep = Math.ceil(0.4 * ctx.sampleRate / 4096), cut = Math.max(0, buf.length - keep); if (cut) { buf = buf.slice(cut); nbuf = buf.reduce(function (a, b) { return a + b.length; }, 0); } }   // solo silencio: se conserva apenas un instante previo
  }
  function pinta() { if (!btn) return; btn.textContent = grabando ? '⏹' : '🎤'; btn.classList.toggle('on', grabando); }
  async function empezar() {
    try { stream = await navigator.mediaDevices.getUserMedia({ audio: { echoCancellation: true, noiseSuppression: true, channelCount: 1 } }); }
    catch (e) { est(T('perm')); restaurar(); return; }
    try {
      ctx = new AC(); if (ctx.state === 'suspended') await ctx.resume();
      src = ctx.createMediaStreamSource(stream); proc = ctx.createScriptProcessor(4096, 1, 1);
      proc.onaudioprocess = alProceso; src.connect(proc); proc.connect(ctx.destination);
    } catch (e) { limpiar(); restaurar(); return; }
    try { if (window.speechSynthesis) window.speechSynthesis.cancel(); } catch (e) {}
    var q = $('ch_q'); base = (q && q.value || '').trim(); acum = ''; fallo = false; buf = []; nbuf = 0; hablo = false; silMs = 0;
    grabando = true; pinta(); est(T('esc'));
  }
  function limpiar() {
    try { proc && (proc.onaudioprocess = null, proc.disconnect()); } catch (e) {} try { src && src.disconnect(); } catch (e) {}
    try { stream && stream.getTracks().forEach(function (t) { t.stop(); }); } catch (e) {} try { ctx && ctx.close(); } catch (e) {}
    proc = src = stream = ctx = null;
  }
  function terminar() {   // devuelve una promesa que se cumple cuando todo el audio ya fue transcrito
    if (esperando) return esperando;
    if (!grabando && !pend) return Promise.resolve();
    grabando = false; corta(true); limpiar(); pinta(); if (pend) est(T('tr'));
    esperando = cola.then(function () { esperando = null; if (fallo) { est(T('fallback')); restaurar(); } else if (!acum) est(T('ndn')); else est(''); var q = $('ch_q'); if (q && !document.activeElement) q.focus(); });
    return esperando;
  }
  function restaurar() { grabando = false; pinta(); if (btn && orig && btn.parentNode) { btn.parentNode.replaceChild(orig, btn); btn = null; } desactivado = true; }
  var desactivado = false;
  var disp = null;   // ¿el servidor tiene la transcripción? (si no, se queda el dictado del navegador)
  try { fetch('/api/health').then(function (r) { return r.json(); }).then(function (j) { disp = !!(j && j.dictado); if (!disp) desactivado = true; }).catch(function () { desactivado = true; }); } catch (e) { desactivado = true; }
  function instalar() {
    if (desactivado || disp !== true) return;
    var b = $('ch_mic'); if (!b || b.getAttribute('data-stt') === '1') return;
    orig = b; btn = b.cloneNode(true); btn.setAttribute('data-stt', '1'); b.parentNode.replaceChild(btn, b);
    btn.addEventListener('click', function () { if (grabando) terminar(); else empezar(); });
    pinta();
  }
  // Enviar: detiene la grabación, espera la transcripción y recién entonces envía todo lo acumulado.
  document.addEventListener('submit', function (e) {
    if (!e.target || e.target.id !== 'ch_f' || e.target.getAttribute('data-stt-ok') === '1') return;
    if (!grabando && !pend) return;
    e.preventDefault(); e.stopImmediatePropagation();
    var f = e.target; terminar().then(function () { f.setAttribute('data-stt-ok', '1'); try { f.requestSubmit(); } finally { f.removeAttribute('data-stt-ok'); } });
  }, true);
  setInterval(instalar, 700); instalar();
  window.AODictadoSTT = { activo: function () { return grabando; } };
})();
