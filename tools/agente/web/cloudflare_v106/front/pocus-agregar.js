/* Barra «➕ Agregar imagen o video» DENTRO de cada ventana POCUS (autor, 23-dic-2026).
 * - Solo se ve cuando una ventana POCUS está abierta (abajo, junto al botón rojo «✕ Cerrar ventana» de después del último video; arriba queda un solo «Cerrar»); fuera de ella no hay nada.
 * - Muestra, junto a las imágenes/videos de la página, las imágenes que el autor agregó (se leen de /api/pocus/lista, públicas).
 * - Agregar o quitar exige SIEMPRE la clave del autor (ventana propia, nunca window.prompt; no se recuerda).
 * - Imágenes: se reducen a JPEG en el teléfono y se guardan en el servidor. Videos: no caben en el servidor (ver mensaje). */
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
  function conTiempo(p, ms) { return Promise.race([p, new Promise(function (_, rj) { setTimeout(function () { rj(new Error('tiempo')); }, ms); })]); }

  function cargar(c, fuerza) {
    if (!fuerza && (cache[c] !== undefined || pidiendo[c])) return;
    pidiendo[c] = true;
    fetch('/api/pocus/lista?c=' + encodeURIComponent(c)).then(function (r) { return r.json(); }).then(function (j) { cache[c] = (j && j.items) || []; })
      .catch(function () { if (cache[c] === undefined) cache[c] = []; }).then(function () { pidiendo[c] = false; var vp = document.getElementById('ch_vpanel'); if (vp) { var x = vp.querySelector('#ao_pgx'); if (x) x.remove(); } });
  }

  function quitar(it, tarjeta, c) {
    pedirClave(T('Confirma quitar esta imagen de la ventana.', 'Confirms removing this image from the window.')).then(function (k) {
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
      var im = document.createElement('img'); im.src = '/api/pocus/img?id=' + encodeURIComponent(it.id); im.alt = it.titulo; d.appendChild(im);
      var t = document.createElement('div'); var bb = document.createElement('b'); bb.textContent = it.titulo; t.appendChild(bb);
      var s = document.createElement('small'); s.textContent = ' · ' + T('Imagen agregada por el autor', 'Image added by the author'); t.appendChild(s);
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
      '<div class="m" style="opacity:.8;font-size:.8rem;margin-top:8px">' + T('Se pide su clave de autor al guardar. Videos: son muy pesados para guardarlos aquí; envíelos por el chat de Claude y se agregan con la ruta ligera (720p, menos de 25 MB), con su código QR si lo desea.', 'Your author key is asked when saving. Videos: too heavy to store here; send them in the Claude chat and they are added through the light route (720p, under 25 MB), with a QR code if you wish.') + '</div>';
    form.querySelector('.c').onclick = cierraForm;
    var fi = form.querySelector('.f'), th = form.querySelector('.th');
    fi.onchange = function () { th.textContent = ''; var f = fi.files && fi.files[0]; if (!f) return;
      if (/^video\//.test(f.type) || /\.(mov|mp4|m4v)$/i.test(f.name)) { nota(T('Los videos no se pueden guardar desde aquí (pesan demasiado para el servidor). Elija una imagen, o envíe el video por el chat de Claude.', 'Videos cannot be saved from here (too heavy for the server). Pick an image, or send the video in the Claude chat.'), true); return; }
      nota(''); var im = document.createElement('img'); im.style.cssText = 'height:80px;border-radius:6px'; im.src = URL.createObjectURL(f); th.appendChild(im); };
    form.querySelector('.g').onclick = function () { guardar(c); };
    document.body.appendChild(form); form.scrollTop = 0;
  }

  async function guardar(c) {
    var b = form.querySelector('.g'), f = form.querySelector('.f').files[0], t = form.querySelector('.t').value.trim(), ok = form.querySelector('.ok').checked;
    if (!f) { nota(T('Elija una imagen.', 'Pick an image.'), true); return; }
    if (/^video\//.test(f.type) || /\.(mov|mp4|m4v)$/i.test(f.name)) { nota(T('Los videos no se pueden guardar desde aquí. Elija una imagen, o envíe el video por el chat de Claude.', 'Videos cannot be saved from here. Pick an image, or send the video in the Claude chat.'), true); return; }
    if (t.length < 8) { nota(T('Escriba un título de al menos 8 letras.', 'Write a title of at least 8 letters.'), true); return; }
    if (!ok) { nota(T('Marque la casilla de confirmación.', 'Tick the confirmation box.'), true); return; }
    b.disabled = true; nota(T('Escriba su clave de autor en la ventana…', 'Type your author key in the window…'));
    var k = await pedirClave(T('Al aceptar, la imagen se agrega a esta ventana POCUS.', 'On accepting, the image is added to this POCUS window.'));
    if (!k) { b.disabled = false; nota(T('Cancelado: no se guardó nada.', 'Cancelled: nothing was saved.')); return; }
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
