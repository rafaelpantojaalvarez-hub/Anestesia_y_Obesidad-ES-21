/* Adjuntos del botón «+» y del pegado: imagen, video corto (3 fotogramas) o texto. Todo se prepara en el teléfono; aquí no se envía nada. */
(function (g) {
  'use strict';
  function falla(c) { var e = new Error(c); e.code = c; return e; }
  function espera(ms) { return new Promise(function (ok) { setTimeout(ok, ms); }); }
  function aBlob(c, q) { return new Promise(function (ok) { c.toBlob(ok, 'image/jpeg', q); }); }
  async function abre(f) {
    try { return await createImageBitmap(f); } catch (e) { /* algunos formatos solo abren con <img> */ }
    var u = URL.createObjectURL(f);
    try { return await new Promise(function (ok, ko) { var i = new Image(); i.onload = function () { ok(i); }; i.onerror = function () { ko(falla('imagen')); }; i.src = u; }); }
    finally { setTimeout(function () { URL.revokeObjectURL(u); }, 5000); }
  }
  /* JPEG de hasta 1600 px y 1,8 MB. Volver a dibujarla también borra los datos ocultos de la foto (ubicación, fecha, equipo). */
  async function aJpeg(f) {
    var s = await abre(new Blob([await f.arrayBuffer()], { type: f.type || 'image/jpeg' })), k = Math.min(1, 1600 / Math.max(s.width, s.height)), c = document.createElement('canvas'), b, q = 0.86;
    c.width = Math.max(1, Math.round(s.width * k)); c.height = Math.max(1, Math.round(s.height * k));
    var x = c.getContext('2d'); x.fillStyle = '#fff'; x.fillRect(0, 0, c.width, c.height); x.drawImage(s, 0, 0, c.width, c.height); if (s.close) s.close();
    do { b = await aBlob(c, q); q -= 0.15; } while (b && b.size > 1800000 && q > 0.3);
    if (!b || b.size > 1900000) throw falla('imagen'); return b;
  }
  function negro(c) { var x = c.getContext('2d'), s = 0; for (var i = 1; i < 6; i++) for (var j = 1; j < 6; j++) { var d = x.getImageData(Math.floor(c.width * i / 6), Math.floor(c.height * j / 6), 1, 1).data; s += d[0] + d[1] + d[2]; } return s / 25 < 6; }
  /* Pensado para iPhone: el video va dentro del documento, arranca mudo y se descartan los fotogramas negros. */
  async function fotogramas(f) {
    var u = URL.createObjectURL(f), v = document.createElement('video'), out = [];
    v.muted = true; v.playsInline = true; v.setAttribute('playsinline', ''); v.preload = 'auto'; v.className = 'fuera-vista'; document.body.appendChild(v);
    function ev(n, ms) { return new Promise(function (ok, ko) { var t = setTimeout(function () { ko(falla('video')); }, ms); v.addEventListener(n, function () { clearTimeout(t); ok(); }, { once: true }); }); }
    try {
      var listo = Promise.race([ev('loadedmetadata', 25000), new Promise(function (_, ko) { v.addEventListener('error', function () { ko(falla('video')); }, { once: true }); })]); v.src = u; await listo;
      try { await v.play(); await espera(250); v.pause(); } catch (e) { /* si no deja reproducir, se sigue igual */ }
      if (v.readyState < 2) await ev('loadeddata', 8000).catch(function () {});
      var d = isFinite(v.duration) && v.duration > 0 ? v.duration : 0; if (d > 180) throw falla('video_largo');
      var ps = d ? [0.05, 0.5, 0.9] : [0];
      for (var i = 0; i < ps.length; i++) for (var n = 0; n < 3; n++) {
        if (d) { var s = ev('seeked', 6000).catch(function () {}); v.currentTime = Math.min(d * ps[i] + n * 0.15, Math.max(0, d - 0.05)); await s; }
        await espera(120 + n * 250); if (!v.videoWidth) continue;
        var k = Math.min(1, 1280 / Math.max(v.videoWidth, v.videoHeight)), c = document.createElement('canvas'); c.width = Math.round(v.videoWidth * k); c.height = Math.round(v.videoHeight * k); c.getContext('2d').drawImage(v, 0, 0, c.width, c.height);
        if (negro(c)) continue; out.push(await aBlob(c, 0.88)); break;
      }
    } finally { v.pause(); v.remove(); URL.revokeObjectURL(u); }
    out = out.filter(Boolean); if (!out.length) throw falla('video'); return out;
  }
  function clase(f) {
    if (/^video\//.test(f.type) || /\.(mov|mp4|m4v|webm)$/i.test(f.name)) return 'video';
    if (/^image\//.test(f.type) || /\.(jpe?g|png|webp|heic|heif)$/i.test(f.name)) return 'imagen';
    if (/^text\//.test(f.type) || /\.(txt|md|csv)$/i.test(f.name)) return 'texto';
    return '';
  }
  /* Un archivo elegido = un adjunto. {tipo, nombre, blobs, url} o {tipo:'texto', nombre, texto}. */
  async function lee(f) {
    var t = clase(f), n = f.name || t; if (!t) throw falla('formato');
    if (t === 'texto') { var x = (await f.text()).trim(); if (!x) throw falla('formato'); if (x.length > 20000) throw falla('texto_largo'); return { tipo: t, nombre: n, texto: x }; }
    var b = t === 'video' ? await fotogramas(f) : [await aJpeg(f)];
    return { tipo: t, nombre: n, blobs: b, url: URL.createObjectURL(b[0]) };
  }
  function base64(b) { return new Promise(function (ok, ko) { var r = new FileReader(); r.onload = function () { ok(String(r.result).split(',')[1]); }; r.onerror = function () { ko(falla('imagen')); }; r.readAsDataURL(b); }); }
  async function bloques(blobs) { var o = []; for (var i = 0; i < blobs.length; i++) o.push({ type: 'image', source: { type: 'base64', media_type: 'image/jpeg', data: await base64(blobs[i]) } }); return o; }
  g.Adjuntos = { lee: lee, bloques: bloques, clase: clase, MAX: 4 };
})(window);
