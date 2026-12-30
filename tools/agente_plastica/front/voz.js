/* Voz: dictado que solo llena el cuadro (nunca envía) y lectura en voz alta del cierre de la respuesta. */
(function (g) {
  'use strict';
  var AC = g.AudioContext || g.webkitAudioContext, R = 16000;
  function wav(bufs, n, rate) {
    var f = new Float32Array(n), o = 0; bufs.forEach(function (b) { f.set(b, o); o += b.length; });
    var k = rate / R, m = Math.floor(n / k), d = new DataView(new ArrayBuffer(44 + m * 2)); function w(p, s) { for (var i = 0; i < s.length; i++) d.setUint8(p + i, s.charCodeAt(i)); }
    w(0, 'RIFF'); d.setUint32(4, 36 + m * 2, true); w(8, 'WAVEfmt '); d.setUint32(16, 16, true); d.setUint16(20, 1, true); d.setUint16(22, 1, true); d.setUint32(24, R, true); d.setUint32(28, R * 2, true); d.setUint16(32, 2, true); d.setUint16(34, 16, true); w(36, 'data'); d.setUint32(40, m * 2, true);
    for (var i = 0; i < m; i++) { var a = Math.floor(i * k), b = Math.min(n, Math.max(a + 1, Math.floor((i + 1) * k))), s = 0; for (var j = a; j < b; j++) s += f[j]; d.setInt16(44 + i * 2, Math.max(-1, Math.min(1, s / (b - a))) * 32767, true); }
    return d.buffer;
  }
  function espera(ms) { return new Promise(function (ok) { setTimeout(ok, ms); }); }
  /* Se parte en las pausas (o cada 25 s) y cada trozo se reintenta. o: {idioma, onTexto(texto), onEstado('oyendo'|'escribiendo'|'fin'|'permiso'|'falta'|'nada')} */
  async function dictar(o) {
    var st = null, ctx = new AC(), src, pr, trozos = [], pend = [], cur = nuevo(), viva = true, falta = false;   // el contexto se abre dentro del toque: Safari lo exige
    function nuevo() { return { b: [], n: 0, voz: false, sil: 0 }; }
    if (ctx.state === 'suspended') ctx.resume().catch(function () {});
    try { st = await navigator.mediaDevices.getUserMedia({ audio: { echoCancellation: true, noiseSuppression: true, channelCount: 1 } }); } catch (e) { ctx.close(); o.onEstado('permiso'); return null; }
    async function manda(c, i) {
      var datos = wav(c.b, c.n, ctx.sampleRate);
      for (var n = 0; n < 3; n++) {
        try { var r = await fetch('/api/transcribir?lang=' + o.idioma, { method: 'POST', headers: { 'Content-Type': 'audio/wav' }, body: datos }); if (r.ok) { trozos[i] = (await r.json()).texto; o.onTexto(trozos.filter(Boolean).join(' ')); return; } if (r.status < 429) break; } catch (e) { /* se reintenta */ }
        await espera(700 * (n + 1));
      }
      falta = true;
    }
    function corta() { if (cur.voz && cur.n > ctx.sampleRate * 0.3) { trozos.push(''); pend.push(manda(cur, trozos.length - 1)); } cur = nuevo(); }
    src = ctx.createMediaStreamSource(st); pr = ctx.createScriptProcessor(4096, 1, 1);
    pr.onaudioprocess = function (e) {
      if (!viva) return; var d = new Float32Array(e.inputBuffer.getChannelData(0)), s = 0; for (var i = 0; i < d.length; i += 8) s += d[i] * d[i];
      if (Math.sqrt(s / (d.length / 8)) > 0.006) { cur.voz = true; cur.sil = 0; } else cur.sil += d.length / ctx.sampleRate;
      cur.b.push(d); cur.n += d.length; if (!cur.voz && cur.b.length > 5) cur.n -= cur.b.shift().length;
      var seg = cur.n / ctx.sampleRate; if (cur.voz && (cur.sil > 0.9 && seg > 1.5 || seg > 25)) corta();
    };
    src.connect(pr); pr.connect(ctx.destination); o.onEstado('oyendo');
    return { termina: async function () {
      if (!viva) return; corta(); viva = false; pr.disconnect(); src.disconnect(); st.getTracks().forEach(function (t) { t.stop(); }); o.onEstado('escribiendo');
      await Promise.all(pend); ctx.close(); o.onEstado(falta ? 'falta' : trozos.some(Boolean) ? 'fin' : 'nada');
    } };
  }
  function lee(texto, idioma, alFin) {
    var S = g.speechSynthesis; S.cancel(); var u = new SpeechSynthesisUtterance(texto); u.lang = idioma === 'en' ? 'en-US' : 'es-CO'; u.onend = u.onerror = alFin; S.speak(u);
  }
  g.Voz = { puedeDictar: !!(AC && navigator.mediaDevices && navigator.mediaDevices.getUserMedia), dictar: dictar, puedeLeer: !!g.speechSynthesis, lee: lee, calla: function () { if (g.speechSynthesis) g.speechSynthesis.cancel(); } };
})(window);
