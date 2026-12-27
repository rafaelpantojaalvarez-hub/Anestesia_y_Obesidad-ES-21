/* Barra «➕ Agregar imagen o video» DENTRO de cada ventana POCUS (autor, 23-dic-2026).
 * - Solo se ve cuando una ventana POCUS está abierta (abajo, junto al botón rojo «✕ Cerrar ventana» de después del último video; arriba queda un solo «Cerrar»); fuera de ella no hay nada.
 * - Muestra, junto a las imágenes/videos de la página, las imágenes que el autor agregó (se leen de /api/pocus/lista, públicas).
 * - Agregar o quitar exige SIEMPRE la clave del autor (ventana propia, nunca window.prompt; no se recuerda).
 * - Imágenes: se reducen a JPEG en el teléfono y se guardan en el servidor. Videos (hasta 300 MB, MP4/MOV): se suben por partes de 10 MB a R2 (/api/pocus/videosubir) y se ven en la ventana con su carátula. */
(function () {
  function en() { return document.documentElement.lang === 'en' || window.LANG === 'en'; }
  function T(a, b) { return en() ? b : a; }
  var cache = {}, pidiendo = {}, form = null;

  function claveUI(msg, cancel, ok) {
    return new Promise(function (res) {
      var o = document.createElement('div'); o.id = 'ao_pg_clave';
      o.style.cssText = 'position:fixed;left:0;top:0;right:0;bottom:0;z-index:300000;background:rgba(0,0,0,.55);display:flex;align-items:center;justify-content:center;padding:16px';
      var c = document.createElement('div'); c.style.cssText = 'background:#fff;color:#111;border-radius:12px;padding:16px;max-width:380px;width:100%;font:16px system-ui,sans-serif;box-shadow:0 4px 24px rgba(0,0,0,.4)';
      var p = document.createElement('p'); p.style.cssText = 'margin:0 0 10px'; p.textContent = msg;
      var i = document.createElement('input'); i.type = 'password'; i.autocomplete = 'off'; i.setAttribute('autocapitalize', 'off'); i.style.cssText = 'width:100%;box-sizing:border-box;font-size:16px;padding:10px;border:1px solid #888;border-radius:8px';
      var d = document.createElement('div'); d.style.cssText = 'margin-top:12px;text-align:right';
      function btn(t, f) { var b = document.createElement('button'); b.type = 'button'; b.textContent = t; b.style.cssText = 'font:inherit;padding:10px 14px;border-radius:8px;border:1px solid #0b5cab;margin-left:8px;background:' + (f ? '#0b5cab' : 'transparent') + ';color:' + (f ? '#fff' : '#0b5cab'); return b; }
      var bc = btn(cancel, false), bo = btn(ok, true);
      function fin(v) { clearTimeout(to); o.remove(); res(v); }
      var to = setTimeout(function () { fin(null); }, 120000);   // tiempo límite: la ventana no queda abierta para siempre
      bc.onclick = function () { fin(null); }; bo.onclick = function () { fin(i.value.trim() || null); };
      i.onkeydown = function (e) { if (e.key === 'Enter') bo.onclick(); };
      d.appendChild(bc); d.appendChild(bo); c.appendChild(p); c.appendChild(i); c.appendChild(d); o.appendChild(c); document.body.appendChild(o);
      setTimeout(function () { try { i.focus(); } catch (e) {} }, 50);
    });
  }
  function pedirClave(que) {
    return claveUI(T('Clave de autor (la misma de la memoria). ', 'Author key (the same as the memory). ') + que, T('Cancelar', 'Cancel'), T('Aceptar', 'OK'));
  }

  window.aoPedirClaveAutor = pedirClave;   // la usa imagen-chat.js (guardar una imagen de la web en la memoria)

  async function jpg(blob) {
    var bm = null, w, h, src;
    try { bm = await createImageBitmap(blob, { imageOrientation: 'from-image' }); w = bm.width; h = bm.height; src = bm; }
    catch (e) { src = await new Promise(function (ok, no) { var im = new Image(), u = URL.createObjectURL(blob); im.onload = function () { URL.revokeObjectURL(u); ok(im); }; im.onerror = function () { URL.revokeObjectURL(u); no(new Error('x')); }; im.src = u; }); w = src.naturalWidth; h = src.naturalHeight; }
    var k = Math.min(1, 1280 / Math.max(w, h)), c = document.createElement('canvas'); c.width = Math.max(1, Math.round(w * k)); c.height = Math.max(1, Math.round(h * k));
    var x = c.getContext('2d'); x.fillStyle = '#fff'; x.fillRect(0, 0, c.width, c.height); x.drawImage(src, 0, 0, c.width, c.height); if (bm && bm.close) bm.close();
    var u = ''; for (var q = 9; q >= 2; q--) { u = c.toDataURL('image/jpeg', q / 10); if (u.length <= 330000) break; } c.width = c.height = 1; return u;
  }
  function esVideo(f) { return /^video\//.test(f.type) || /\.(mov|mp4|m4v)$/i.test(f.name); }
  var VIDEO_MAX = 300 * 1024 * 1024;
  function mimeVideo(f) { var t = (f.type || '').toLowerCase(); if (t === 'video/mp4' || t === 'video/quicktime' || t === 'video/x-m4v') return t; return /\.mov$/i.test(f.name) ? 'video/quicktime' : /\.m4v$/i.test(f.name) ? 'video/x-m4v' : 'video/mp4'; }
  function caratula(f) {   // fotograma JPEG del video (si el navegador lo puede leer); si no, null y el video se guarda sin carátula
    return new Promise(function (res) {
      var v = document.createElement('video'), u = URL.createObjectURL(f), listo = false;
      function fin(x) { if (listo) return; listo = true; clearTimeout(to); try { v.removeAttribute('src'); v.load(); } catch (e) {} URL.revokeObjectURL(u); res(x); }
      var to = setTimeout(function () { fin(null); }, 10000);
      v.muted = true; v.playsInline = true; v.preload = 'auto';
      v.onerror = function () { fin(null); };
      v.onloadedmetadata = function () { try { v.currentTime = Math.min(1, (v.duration || 2) / 2); } catch (e) { fin(null); } };
      v.onseeked = function () {
        try { var k = Math.min(1, 640 / Math.max(v.videoWidth || 640, v.videoHeight || 640)), c = document.createElement('canvas'); c.width = Math.max(1, Math.round(v.videoWidth * k)); c.height = Math.max(1, Math.round(v.videoHeight * k));
          c.getContext('2d').drawImage(v, 0, 0, c.width, c.height); var d = ''; for (var q = 8; q >= 2; q--) { d = c.toDataURL('image/jpeg', q / 10); if (d.length <= 330000) break; } fin(/^data:image\/jpeg/.test(d) ? d : null); } catch (e) { fin(null); }
      };
      v.src = u;
    });
  }
  async function subirVideo(f, c, t, k, prog) {   // devuelve la respuesta final del servidor; lanza Error con mensaje legible
    var H = { Authorization: 'Bearer ' + k };
    async function llamar(url, init, ms) {
      var ac = new AbortController(), to = setTimeout(function () { ac.abort(); }, ms || 60000);
      try { var r = await fetch(url, Object.assign({ signal: ac.signal }, init)); var j = await r.json().catch(function () { return {}; }); return { r: r, j: j }; } finally { clearTimeout(to); }
    }
    var ini = await llamar('/api/pocus/videosubir?op=inicio', { method: 'POST', headers: Object.assign({ 'Content-Type': 'application/json' }, H), body: JSON.stringify({ mime: mimeVideo(f), size: f.size }) });
    if (ini.r.status === 401) { var e1 = new Error('clave'); e1.clave = true; throw e1; }
    if (ini.j.error && ini.j.error.code === 'videos_off') { var e0 = new Error(ini.j.error.message); e0.sinR2 = true; throw e0; }   // R2 no activado: la página guarda fotogramas (gratis)
    if (!ini.r.ok) throw new Error((ini.j.error && ini.j.error.message) || T('No se pudo iniciar la subida.', 'Could not start the upload.'));
    var id = ini.j.id, up = ini.j.uploadId, tam = ini.j.parte || 10 * 1024 * 1024, total = Math.max(1, Math.ceil(f.size / tam)), parts = [];
    var q = '&id=' + encodeURIComponent(id) + '&uploadId=' + encodeURIComponent(up);
    try {
      for (var n = 1; n <= total; n++) {
        var trozo = f.slice((n - 1) * tam, Math.min(f.size, n * tam)), ok = null, ult = '';
        for (var intento = 0; intento < 3 && !ok; intento++) {
          prog(n, total, intento);
          try { var pr = await llamar('/api/pocus/videosubir?op=parte&n=' + n + q, { method: 'POST', headers: H, body: trozo }, 180000); if (pr.r.ok) ok = pr.j; else ult = (pr.j.error && pr.j.error.message) || ''; } catch (e) { ult = 'red'; }
        }
        if (!ok) throw new Error(T('Se cortó la conexión subiendo la parte ', 'The connection dropped uploading part ') + n + '/' + total + '. ' + T('No se guardó nada; intente de nuevo con mejor señal.', 'Nothing was saved; try again with a better signal.') + (ult && ult !== 'red' ? ' (' + ult + ')' : ''));
        parts.push({ partNumber: ok.partNumber, etag: ok.etag });
      }
    } catch (e) { try { await llamar('/api/pocus/videosubir?op=abortar' + q, { method: 'POST', headers: H }, 20000); } catch (e2) {} throw e; }
    prog(total, total, -1);
    var pos = await caratula(f);
    var fin = await llamar('/api/pocus/videosubir?op=fin' + q, { method: 'POST', headers: Object.assign({ 'Content-Type': 'application/json' }, H), body: JSON.stringify({ c: c, titulo: t, privacidad: true, parts: parts, poster: pos }) }, 90000);
    if (!fin.r.ok) throw new Error((fin.j.error && fin.j.error.message) || T('No se pudo completar la subida.', 'Could not finish the upload.'));
    return fin.j;
  }
  /* Sin R2: hasta 4 fotogramas del video (JPEG ≤330 KB cada uno), repartidos en el video; si el navegador no puede leerlo, devuelve []. */
  function fotogramas(f, n) {
    return new Promise(function (res) {
      var v = document.createElement('video'), u = URL.createObjectURL(f), out = [], i = 0, listo = false;
      function fin() { if (listo) return; listo = true; clearTimeout(to); try { v.removeAttribute('src'); v.load(); } catch (e) {} URL.revokeObjectURL(u); res(out); }
      var to = setTimeout(fin, 40000);
      v.muted = true; v.playsInline = true; v.preload = 'auto'; v.onerror = fin;
      function sig() { if (i >= n) return fin(); var d = v.duration || 2; try { v.currentTime = Math.min(d - 0.05, Math.max(0, d * (i === 0 ? 0.03 : i / (n - 1 || 1) * 0.97))); } catch (e) { fin(); } }
      v.onloadedmetadata = sig;
      v.onseeked = function () {
        try { var k = Math.min(1, 1024 / Math.max(v.videoWidth || 1024, v.videoHeight || 1024)), c = document.createElement('canvas'); c.width = Math.max(1, Math.round(v.videoWidth * k)); c.height = Math.max(1, Math.round(v.videoHeight * k));
          var x = c.getContext('2d'); x.fillStyle = '#fff'; x.fillRect(0, 0, c.width, c.height); x.drawImage(v, 0, 0, c.width, c.height);
          var d = ''; for (var q = 8; q >= 2; q--) { d = c.toDataURL('image/jpeg', q / 10); if (d.length <= 330000) break; }
          if (/^data:image\/jpeg/.test(d) && d.length <= 480000) out.push(d); } catch (e) { return fin(); }
        i++; sig();
      };
      v.src = u;
    });
  }
  var ETIQ = ['inicio del video', 'primer tercio', 'segundo tercio', 'final del video'];
  async function guardarFotogramas(f, c, t, k) {   // devuelve cuántos se guardaron; lanza Error con mensaje legible
    nota(T('El almacenamiento de videos no está activado: se guardan fotogramas del video (gratis).', 'Video storage is not enabled: saving frames from the video (free).'));
    var fr = await fotogramas(f, 4); if (!fr.length) throw new Error(T('Este navegador no pudo leer el video para sacar fotogramas. En iPhone o Safari suele funcionar.', 'This browser could not read the video to extract frames. It usually works on iPhone or Safari.'));
    var ok = 0, ult = '';
    for (var i = 0; i < fr.length; i++) {
      nota(T('Guardando fotograma ', 'Saving frame ') + (i + 1) + '/' + fr.length + '…');
      var ac = new AbortController(), to = setTimeout(function () { ac.abort(); }, 45000);
      try { var r = await fetch('/api/pocus/agregar', { method: 'POST', signal: ac.signal, headers: { 'Content-Type': 'application/json', Authorization: 'Bearer ' + k }, body: JSON.stringify({ c: c, titulo: (t + ' · ' + ETIQ[i]).slice(0, 200), privacidad: true, frame: fr[i] }) });
        var j = await r.json().catch(function () { return {}; });
        if (r.status === 401) { var e1 = new Error('clave'); e1.clave = true; throw e1; }
        if (r.ok && j.guardada) ok++; else ult = (j.error && j.error.message) || (j.codigo === 'YA_EXISTE' ? T('ya existe uno con ese título', 'one with that title already exists') : j.codigo === 'LLENA' ? T('se alcanzó el máximo de imágenes', 'the maximum of images was reached') : '');
      } finally { clearTimeout(to); }
    }
    if (!ok) throw new Error(T('No se guardó ningún fotograma', 'No frame was saved') + (ult ? ' (' + ult + ')' : '') + '.');
    return ok;
  }
  function conTiempo(p, ms) { return Promise.race([p, new Promise(function (_, rj) { setTimeout(function () { rj(new Error('tiempo')); }, ms); })]); }

  function cargar(c, fuerza) {
    if (!fuerza && (cache[c] !== undefined || pidiendo[c])) return;
    pidiendo[c] = true;
    fetch('/api/pocus/lista?c=' + encodeURIComponent(c)).then(function (r) { return r.json(); }).then(function (j) { cache[c] = (j && j.items) || []; })
      .catch(function () { if (cache[c] === undefined) cache[c] = []; }).then(function () { pidiendo[c] = false; var vp = document.getElementById('ch_vpanel'); if (vp) { var x = vp.querySelector('#ao_pgx'); if (x) x.remove(); } });
  }

  function quitar(it, tarjeta, c) {
    pedirClave(it.video ? T('Confirma quitar este video de la ventana.', 'Confirms removing this video from the window.') : T('Confirma quitar esta imagen de la ventana.', 'Confirms removing this image from the window.')).then(function (k) {
      if (!k) return;
      fetch('/api/pocus/agregar?id=' + encodeURIComponent(it.id), { method: 'DELETE', headers: { Authorization: 'Bearer ' + k } }).then(function (r) {
        if (r.status === 401) { alert(T('Clave de autor incorrecta. No se quitó nada.', 'Wrong author key. Nothing was removed.')); return; }
        cargar(c, true);
      }).catch(function () { alert(T('Sin conexión. No se quitó nada.', 'No connection. Nothing was removed.')); });
    });
  }

  function pintaExtras(vp, c) {
    if (vp.querySelector('#ao_pgx')) return;
    var items = cache[c]; if (items === undefined) { cargar(c); return; }
    if (!items.length) return;
    var x = document.createElement('div'); x.id = 'ao_pgx'; x.className = 'vidl';
    items.forEach(function (it) {
      var d = document.createElement('div'); d.className = 'ao_pgi';
      if (it.video) { var vd = document.createElement('video'); vd.controls = true; vd.playsInline = true; vd.setAttribute('playsinline', ''); vd.preload = 'metadata'; vd.style.maxWidth = '100%'; if (it.poster) vd.poster = '/api/pocus/img?id=' + encodeURIComponent(it.id); vd.src = '/api/pocus/video?id=' + encodeURIComponent(it.id); d.appendChild(vd); }
      else { var im = document.createElement('img'); im.src = '/api/pocus/img?id=' + encodeURIComponent(it.id); im.alt = it.titulo; d.appendChild(im); }
      var t = document.createElement('div'); var bb = document.createElement('b'); bb.textContent = it.titulo; t.appendChild(bb);
      var s = document.createElement('small'); s.textContent = ' · ' + (it.video ? T('Video agregado por el autor', 'Video added by the author') : T('Imagen agregada por el autor', 'Image added by the author')); t.appendChild(s);
      var q = document.createElement('button'); q.type = 'button'; q.className = 'ao_pgq'; q.textContent = '🗑'; q.title = T('Quitar (pide la clave del autor)', 'Remove (asks for the author key)'); q.onclick = function () { quitar(it, d, c); };
      t.appendChild(q); d.appendChild(t); x.appendChild(d);
    });
    var prev = vp.querySelector('.vidl'), ancla = vp.querySelector('.vpf');
    if (prev && prev.nextSibling) vp.insertBefore(x, prev.nextSibling); else if (ancla) vp.insertBefore(x, ancla); else vp.appendChild(x);
  }

  function nota(t, mal) { var n = form && form.querySelector('.n'); if (n) { n.textContent = t; n.style.color = mal ? '#b00020' : ''; } }
  function cierraForm() { if (form) { form.remove(); form = null; } }

  function abrir(c) {
    cierraForm(); form = document.createElement('div'); form.id = 'ao_pgform';
    var cs = getComputedStyle(document.body);
    form.style.cssText = 'position:fixed;left:0;top:0;right:0;bottom:0;z-index:100000;overflow:auto;padding:16px;box-sizing:border-box;background:' + cs.backgroundColor + ';color:' + cs.color;
    form.innerHTML = '<b>' + T('Agregar imagen o video a esta ventana (solo autor)', 'Add an image or video to this window (author only)') + '</b>' +
      '<div style="margin:8px 0"><input type="file" class="f" accept="image/*,video/*"></div><div class="th"></div>' +
      '<input type="text" class="t" maxlength="200" placeholder="' + T('Título o pie de foto (mín. 8 letras)', 'Title or caption (min. 8 letters)') + '">' +
      '<label style="display:block;margin:8px 0"><input type="checkbox" class="ok"> ' + T('Confirmo que no se ven caras ni datos de pacientes (difuminados o con autorización) y que no hay datos en pantalla que identifiquen a nadie.', 'I confirm no faces or patient data are visible (blurred or authorized) and no on-screen data identifies anyone.') + '</label>' +
      '<button type="button" class="g">' + T('Guardar', 'Save') + '</button> <button type="button" class="s c">' + T('Cancelar', 'Cancel') + '</button> <span class="n m" style="display:block;margin-top:8px"></span>' +
      '<div class="m" style="opacity:.8;font-size:.8rem;margin-top:8px">' + T('Se pide su clave de autor al guardar. Videos: MP4 o MOV de hasta 300 MB (mejor 720p y menos de 50 MB: cargan más rápido). Se suben por partes; no cierre la ventana mientras sube. En Chrome/Android algunos MOV del iPhone (H.265) pueden no reproducirse: en iPhone y Mac sí.', 'Your author key is asked when saving. Videos: MP4 or MOV up to 300 MB (720p under 50 MB is best: loads faster). Uploaded in parts; do not close the window while it uploads. In Chrome/Android some iPhone MOV files (H.265) may not play; on iPhone and Mac they do.') + '</div>';
    form.querySelector('.c').onclick = cierraForm;
    var fi = form.querySelector('.f'), th = form.querySelector('.th');
    fi.onchange = function () { th.textContent = ''; var f = fi.files && fi.files[0]; if (!f) return;
      if (esVideo(f)) { if (f.size > VIDEO_MAX) { nota(T('El video pesa más de 300 MB. Redúzcalo (720p) y vuelva a elegirlo.', 'The video is over 300 MB. Reduce it (720p) and pick it again.'), true); return; }
        nota(T('Video: ', 'Video: ') + (f.size / 1048576).toFixed(1) + ' MB'); var vv = document.createElement('video'); vv.muted = true; vv.playsInline = true; vv.style.cssText = 'height:80px;border-radius:6px'; vv.src = URL.createObjectURL(f); th.appendChild(vv); return; }
      nota(''); var im = document.createElement('img'); im.style.cssText = 'height:80px;border-radius:6px'; im.src = URL.createObjectURL(f); th.appendChild(im); };
    form.querySelector('.g').onclick = function () { guardar(c); };
    document.body.appendChild(form); form.scrollTop = 0;
  }

  async function guardar(c) {
    var b = form.querySelector('.g'), f = form.querySelector('.f').files[0], t = form.querySelector('.t').value.trim(), ok = form.querySelector('.ok').checked;
    if (!f) { nota(T('Elija una imagen o un video.', 'Pick an image or a video.'), true); return; }
    var vid = esVideo(f); if (vid && f.size > VIDEO_MAX) { nota(T('El video pesa más de 300 MB.', 'The video is over 300 MB.'), true); return; }
    if (t.length < 8) { nota(T('Escriba un título de al menos 8 letras.', 'Write a title of at least 8 letters.'), true); return; }
    if (!ok) { nota(T('Marque la casilla de confirmación.', 'Tick the confirmation box.'), true); return; }
    b.disabled = true; nota(T('Escriba su clave de autor en la ventana…', 'Type your author key in the window…'));
    var k = await pedirClave(vid ? T('Al aceptar, el video se sube a esta ventana POCUS.', 'On accepting, the video is uploaded to this POCUS window.') : T('Al aceptar, la imagen se agrega a esta ventana POCUS.', 'On accepting, the image is added to this POCUS window.'));
    if (!k) { b.disabled = false; nota(T('Cancelado: no se guardó nada.', 'Cancelled: nothing was saved.')); return; }
    if (vid) {
      try {
        var j2 = await subirVideo(f, c, t, k, function (n, tot, int) { nota(int < 0 ? T('Finalizando…', 'Finishing…') : T('Subiendo el video: parte ', 'Uploading the video: part ') + n + '/' + tot + (int > 0 ? T(' (reintento)', ' (retry)') : '') + T('. No cierre esta ventana.', '. Do not close this window.')); });
        if (j2.guardada) { cache[c] = undefined; cargar(c, true); form.innerHTML = '<b>✔ ' + T('Video agregado a esta ventana POCUS', 'Video added to this POCUS window') + '</b>'; setTimeout(cierraForm, 2500); return; }
        b.disabled = false; nota({ YA_EXISTE: T('Ya hay un elemento con un título casi igual en esta ventana.', 'An item with almost the same title is already in this window.'), LLENA: T('Se alcanzó el máximo de elementos agregados.', 'The maximum of added items was reached.') }[j2.codigo] || T('No se guardó.', 'Not saved.'), true);
      } catch (e) {
        if (e.sinR2) {
          try { var nf = await guardarFotogramas(f, c, t, k); cache[c] = undefined; cargar(c, true); form.innerHTML = '<b>✔ ' + nf + ' ' + T('fotogramas del video agregados a esta ventana POCUS (el video completo requiere activar R2 en Cloudflare)', 'video frames added to this POCUS window (the full video requires enabling R2 in Cloudflare)') + '</b>'; setTimeout(cierraForm, 4000); }
          catch (e3) { b.disabled = false; nota(e3.clave ? T('Clave de autor incorrecta. Pulse Guardar de nuevo.', 'Wrong author key. Press Save again.') : (e3.message || T('No se pudieron guardar fotogramas.', 'Could not save frames.')), true); }
          return;
        }
        b.disabled = false; nota(e.clave ? T('Clave de autor incorrecta. Pulse Guardar de nuevo.', 'Wrong author key. Press Save again.') : (e.message || T('No se pudo subir el video.', 'Could not upload the video.')), true); }
      return;
    }
    try {
      nota(T('Preparando la imagen…', 'Preparing the image…'));
      var fr = await conTiempo(jpg(f), 25000);
      nota(T('Guardando…', 'Saving…'));
      var ac = new AbortController(), to = setTimeout(function () { ac.abort(); }, 45000);
      var r = await fetch('/api/pocus/agregar', { method: 'POST', signal: ac.signal, headers: { 'Content-Type': 'application/json', Authorization: 'Bearer ' + k }, body: JSON.stringify({ c: c, titulo: t, privacidad: true, frame: fr }) });
      clearTimeout(to); var j = await r.json().catch(function () { return {}; });
      if (r.status === 401) { b.disabled = false; nota(T('Clave de autor incorrecta. Pulse Guardar de nuevo.', 'Wrong author key. Press Save again.'), true); return; }
      if (r.status === 404) { b.disabled = false; nota(T('La clave de autor (MEMORIA_ADMIN) no está configurada en el servidor.', 'The author key (MEMORIA_ADMIN) is not set on the server.'), true); return; }
      if (!r.ok) { b.disabled = false; nota((j.error && j.error.message) || T('No se pudo guardar.', 'Could not save.'), true); return; }
      if (j.guardada) { cache[c] = undefined; cargar(c, true); form.innerHTML = '<b>✔ ' + T('Imagen agregada a esta ventana POCUS', 'Image added to this POCUS window') + '</b>'; setTimeout(cierraForm, 2500); return; }
      b.disabled = false; nota({ YA_EXISTE: T('Ya hay una imagen con un título casi igual en esta ventana.', 'An image with almost the same title is already in this window.'), LLENA: T('Se alcanzó el máximo de imágenes agregadas.', 'The maximum of added images was reached.') }[j.codigo] || T('No se guardó.', 'Not saved.'), true);
    } catch (e) { b.disabled = false; nota(T('No se pudo preparar o enviar (tardó demasiado o falló la conexión). Intente de nuevo.', 'Could not prepare or send (too slow or connection failed). Try again.'), true); }
  }

  function tick() {
    var vp = document.getElementById('ch_vpanel'), c = vp && vp.getAttribute('data-c');
    var visible = !!(vp && !vp.hidden && c && (vp.offsetWidth || vp.offsetHeight || vp.getClientRects().length));
    if (!visible) return;
    var bar = vp.querySelector(':scope > .ao_cvbar.ao_bot');   // abajo, después del último video, al lado de «✕ Cerrar ventana»
    if (bar && !bar.querySelector('#ao_pgbtn')) {
      var b = document.createElement('button'); b.type = 'button'; b.id = 'ao_pgbtn'; b.className = 'ao_pgbtn';
      b.onclick = function (e) { e.preventDefault(); e.stopPropagation(); abrir(vp.getAttribute('data-c')); };
      bar.insertBefore(b, bar.firstChild);
    }
    var bt = vp.querySelector('#ao_pgbtn'); if (bt) bt.textContent = T('➕ Agregar imagen o video', '➕ Add image or video');
    pintaExtras(vp, c);
  }
  var st = document.createElement('style');
  st.textContent = '#ch_vpanel .vph,#ch_vpanel .vpf{display:none!important}' +   /* un solo «Cerrar» arriba y uno abajo (autor, 23-dic-2026) */
    '#ao_pgbtn{font:inherit;font-size:.8rem;padding:6px 10px;border-radius:8px;border:1px solid #0b5cab;background:transparent;color:#0b5cab;cursor:pointer;margin-right:8px}' +
    '#ao_pgform input[type=text]{font:inherit;width:100%;box-sizing:border-box;padding:8px;margin:6px 0}#ao_pgform button{font:inherit;padding:10px 14px;border-radius:8px;border:1px solid #0b5cab;background:#0b5cab;color:#fff;cursor:pointer;margin:4px 4px 4px 0}#ao_pgform button.s{background:transparent;color:#0b5cab}' +
    '#ao_pgx .ao_pgi img{max-width:100%}.ao_pgq{margin-left:8px;border:0;background:transparent;cursor:pointer;opacity:.6}';
  document.head.appendChild(st);
  setInterval(tick, 600);
})();
