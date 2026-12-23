/* Imágenes pedidas en el chat (autor, 23-dic-2026).
 * Si el operador pide «una foto de …», el chat llama a la herramienta mostrar_imagen y la imagen se muestra en un
 * espacio ARRIBA de la ventana del chat, con una «x» pequeña arriba a la derecha para cerrarla.
 *  - fuente «libro»: imágenes y fotogramas del atlas de la app (catálogo VIDS: Anexo A2 del libro) + imágenes que el autor
 *    agregó a las ventanas POCUS (/api/pocus/lista).
 *  - fuente «web»: Wikimedia Commons (licencias libres) por /api/imagen-web; se muestra autor, licencia y enlace.
 * No guarda nada ni toca la calculadora. */
(function () {
  function en() { return document.documentElement.lang === 'en' || window.LANG === 'en'; }
  function T(a, b) { return en() ? b : a; }
  function esc(s) { return String(s == null ? '' : s).replace(/[&<>"]/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]; }); }
  function norm(s) { return String(s || '').toLowerCase().normalize('NFD').replace(/[\u0300-\u036f]/g, ''); }
  var STOP = /^(de|del|la|las|el|los|un|una|y|o|en|con|por|para|que|como|se|se ve|ve|foto|fotos|imagen|imagenes|figura|mandame|muestrame|enviame|dame|the|of|a|an|and|or|in|with|for|photo|image|picture|show|send|me|look|looks|like|how|what|is|are|its|por|ultrasonido|ecografia|ultrasound)$/;
  function tokens(s) { return norm(s).split(/[^a-z0-9]+/).filter(function (t) { return t.length > 2 && !STOP.test(t); }).map(function (t) { return t.slice(0, 5); }); }

  /* ---- panel ---- */
  function panel() {
    var p = document.getElementById('ch_imgpanel'); if (p) return p;
    var bd = document.getElementById('ch_bd'); if (!bd || !bd.parentNode) return null;
    p = document.createElement('div'); p.id = 'ch_imgpanel'; p.hidden = true;
    bd.parentNode.insertBefore(p, bd);
    return p;
  }
  function compacta(si) { try { var C = window.__AO_CHAT; if (C && C.compacta) C.compacta(si); } catch (e) {} }
  /* Al cerrar la imagen, la página vuelve sola a como estaba al abrir el chat (ventanas POCUS y barra «¿Quieres que analice una imagen…?» visibles). */
  function cerrar() { var p = document.getElementById('ch_imgpanel'); if (!p) return; var estaba = !p.hidden; p.hidden = true; p.innerHTML = ''; if (estaba) compacta(false); }
  var ctxCats = [];
  function mostrar(items, fuente, nota) {
    var p = panel(); if (!p) return false;
    var h = '<button type="button" class="ao_imgx" id="ch_imgx" aria-label="' + esc(T('Cerrar imagen', 'Close image')) + '" title="' + esc(T('Cerrar', 'Close')) + '">✕</button><div class="ao_imgl">';
    items.forEach(function (it) {
      h += '<figure><img src="' + esc(it.src) + '" alt="' + esc(it.titulo) + '">' +
        '<figcaption><b>' + esc(it.titulo) + '</b>' + (it.sub ? '<small> · ' + esc(it.sub) + '</small>' : '') +
        (it.enlace ? ' <small><a href="' + esc(it.enlace) + '" target="_blank" rel="noopener noreferrer">' + esc(T('ver fuente', 'source')) + '</a></small>' : '') +
        (fuente === 'web' ? ' <button type="button" class="ao_imgg" data-i="' + items.indexOf(it) + '">' + esc(T('💾 Guardar en la memoria (solo autor)', '💾 Save to memory (author only)')) + '</button>' : '') + '</figcaption></figure>';
    });
    h += '</div>' + (nota ? '<p class="ao_imgn">' + esc(nota) + '</p>' : '');
    p.innerHTML = h; p.hidden = false; p.scrollTop = 0;
    compacta(true);   // se pliegan las ventanas POCUS y la barra de análisis de imágenes para que la imagen se vea grande
    document.getElementById('ch_imgx').onclick = cerrar;
    Array.prototype.forEach.call(p.querySelectorAll('.ao_imgg'), function (b) { b.onclick = function () { guardar(items[+b.getAttribute('data-i')], b, ctxCats); }; });
    return true;
  }

  /* Guardar en la memoria una imagen de la web que NO estaba en el libro: solo el autor, con su clave (siempre se pide, no se recuerda). Queda en la ventana POCUS elegida. */
  var CATS = [['antro', 'Antro gástrico', 'Gastric antrum'], ['pulmonar', 'POCUS pulmonar', 'Lung POCUS'], ['cardiaco', 'POCUS cardíaco', 'Cardiac POCUS'], ['neuroeje', 'Neuroeje', 'Neuraxial'], ['fast', 'FAST / E-FAST', 'FAST / E-FAST'], ['via-aerea', 'Vía aérea', 'Airway'], ['vexus', 'VExUS', 'VExUS'], ['monitoria', 'Monitoría', 'Monitoring'], ['bloqueo', 'Bloqueo paragástrico', 'Paragastric block']];
  async function guardar(it, btn, cats) {
    if (!it || btn.disabled) return;
    var pc = window.aoPedirClaveAutor; if (typeof pc !== 'function') { btn.textContent = T('No disponible ahora', 'Not available now'); return; }
    var sel = btn.parentNode.querySelector('select');
    if (!sel) {
      sel = document.createElement('select'); sel.setAttribute('aria-label', T('Ventana POCUS donde guardar', 'POCUS window to save into'));
      CATS.forEach(function (c) { var o = document.createElement('option'); o.value = c[0]; o.textContent = T(c[1], c[2]); sel.appendChild(o); });
      if (cats && cats[0]) sel.value = cats[0];
      btn.parentNode.insertBefore(sel, btn); btn.textContent = T('💾 Confirmar y pedir clave', '💾 Confirm and ask key'); return;
    }
    var k = await pc(T('Al aceptar, esta imagen de la web se guarda en la memoria (ventana POCUS elegida).', 'On accepting, this web image is saved to memory (chosen POCUS window).')); if (!k) return;
    btn.disabled = true; var t0 = btn.textContent; btn.textContent = T('Guardando…', 'Saving…');
    try {
      var tit = (it.titulo + ' (Wikimedia Commons · ' + (it.sub || '').replace(/\s*·\s*Wikimedia Commons$/, '') + ')').slice(0, 200);
      var ac = new AbortController(), to = setTimeout(function () { ac.abort(); }, 25000);
      var r = await fetch('/api/pocus/agregar?desde=web', { method: 'POST', signal: ac.signal, headers: { 'Content-Type': 'application/json', Authorization: 'Bearer ' + k }, body: JSON.stringify({ c: sel.value, titulo: tit, url: it.src }) }); clearTimeout(to);
      var j = {}; try { j = await r.json(); } catch (e) {}
      if (r.ok) { btn.textContent = T('✓ Guardada en la memoria', '✓ Saved to memory'); sel.disabled = true; }
      else { btn.disabled = false; btn.textContent = r.status === 401 ? T('Clave incorrecta: no se guardó', 'Wrong key: not saved') : ((j && j.error && j.error.message) || T('No se pudo guardar', 'Could not save')); }
    } catch (e) { btn.disabled = false; btn.textContent = T('No se pudo guardar', 'Could not save'); }
  }
  var css = document.createElement('style');
  css.textContent = '#ch_imgpanel{position:relative;max-height:62vh;overflow-y:auto;padding:8px 12px;border-bottom:1px solid var(--br);background:var(--card)}#ch_imgpanel[hidden]{display:none}' +
    '#ch_imgpanel .ao_imgx{position:sticky;top:0;float:right;margin:0 0 0 6px;width:24px;height:24px;padding:0;line-height:22px;text-align:center;font:inherit;font-size:13px;font-weight:700;border:1px solid var(--br);border-radius:50%;background:var(--card);color:inherit;cursor:pointer;z-index:2}' +
    '#ch_imgpanel .ao_imgl{display:flex;flex-direction:column;gap:10px}#ch_imgpanel figure{margin:0}#ch_imgpanel img{width:100%;max-height:52vh;object-fit:contain;background:#000;border-radius:8px;display:block}' +
    '#ch_imgpanel figcaption{font-size:.82em;margin-top:3px}#ch_imgpanel .ao_imgg{font:inherit;font-size:.9em;margin-left:6px;padding:2px 8px;border:1px solid var(--ac);border-radius:999px;background:transparent;color:var(--ac);cursor:pointer}#ch_imgpanel select{font:inherit;font-size:.9em;margin-left:6px}#ch_imgpanel figcaption small{color:var(--mut)}#ch_imgpanel .ao_imgn{font-size:.76em;color:var(--mut);margin:6px 0 0}';
  document.head.appendChild(css);

  /* ---- búsqueda en el libro / atlas de la app ---- */
  function catsDe(q) {
    var out = [], V = (window.__AO_CHAT || {}).VCAT || [];
    for (var i = 0; i < V.length; i++) { try { if (V[i].k && V[i].k.test(q)) out.push(V[i].id); } catch (e) {} }
    return out;
  }
  async function delLibro(q) {
    var tq = tokens(q), cats = catsDe(q) , L = en() ? 'en' : 'es', lst = [];
    var V = (window.__AO_CHAT || {}).VIDS || [];
    V.forEach(function (v) {
      var tt = tokens((v.es || '') + ' ' + (v.en || '')), sc = 0;
      tq.forEach(function (t) { if (tt.indexOf(t) >= 0) sc += 2; });
      if (cats.indexOf(v.c) >= 0) sc += 1;
      if (sc < 2 && !(sc >= 1 && !tq.length)) return;
      var src = v.img ? v.img : (v.f ? 'p/' + v.f + '.jpg' : ''); if (!src) return;
      var r = (v.r && v.r[L === 'en' ? 1 : 0]) || '';
      lst.push({ sc: sc, src: src, titulo: v[L] || v.es, sub: (v.img ? '' : T('fotograma del video', 'video frame')) + (r ? (v.img ? '' : ' · ') + T('Libro: ', 'Book: ') + r : ''), tipo: v.img ? 'imagen' : 'video', id: v.id });
    });
    for (var k = 0; k < cats.length; k++) {   // imágenes que el autor agregó a esa ventana POCUS
      try {
        var j = await (await fetch('/api/pocus/lista?c=' + encodeURIComponent(cats[k]))).json();
        ((j && j.items) || []).forEach(function (it) {
          var tt = tokens(it.titulo), sc = 1; tq.forEach(function (t) { if (tt.indexOf(t) >= 0) sc += 2; });
          if (sc >= 2) lst.push({ sc: sc + 0.5, src: '/api/pocus/img?id=' + encodeURIComponent(it.id), titulo: it.titulo, sub: T('imagen agregada por el autor', 'image added by the author'), tipo: 'imagen', id: 'x' + it.id });
        });
      } catch (e) { /* sin servidor: solo el atlas */ }
    }
    lst.sort(function (a, b) { return b.sc - a.sc || (a.tipo === 'imagen' ? -1 : 1); });
    return lst.slice(0, 4);
  }
  async function delaWeb(q) {
    var r = await fetch('/api/imagen-web?q=' + encodeURIComponent(q)), j = null;
    try { j = await r.json(); } catch (e) {}
    if (!r.ok || !j) return { error: true };
    return { items: (j.imagenes || []).map(function (x) { return { src: x.imagen, titulo: x.titulo || 'Wikimedia Commons', sub: [x.autor, x.licencia].filter(Boolean).join(' · ') + ' · Wikimedia Commons', enlace: x.pagina }; }) };
  }

  async function tool_imagen(inp) {
    var q = String(inp.consulta || '').trim().slice(0, 200); if (!q) throw new Error('consulta vacía');
    var f = inp.fuente === 'web' ? 'web' : inp.fuente === 'libro' ? 'libro' : 'auto';
    ctxCats = catsDe(q);
    if (f !== 'web') {
      var it = await delLibro(q);
      if (!it.length && f === 'libro') { cerrar(); return { mostradas: 0, fuente: 'libro', nota: 'El atlas de la app no tiene una imagen de este tema. Dígalo en una frase y ofrezca buscar una imagen en la web (llame de nuevo con fuente "web", consulta en inglés) si el usuario la quiere.' }; }
      if (it.length) {
      mostrar(it, 'libro', T('Imágenes del atlas de la app (Anexo A2 del libro). Apoyo educativo.', 'Images from the app atlas (book Annex A2). Educational support.'));
      return { mostradas: it.length, fuente: 'libro (atlas de la app, Anexo A2)', titulos: it.map(function (x) { return x.titulo + (x.tipo === 'video' ? ' [fotograma de un video POCUS]' : ''); }), nota: 'Las imágenes ya están visibles arriba del chat con su «x» para cerrarlas. Diga en 1-2 frases qué se muestra usando SOLO estos títulos; no describa hallazgos que los títulos no digan.' };
      }
    }
    var w = await delaWeb(String(inp.consulta_web || '').trim().slice(0, 200) || q);
    if (w.error) { cerrar(); return { mostradas: 0, fuente: 'web', nota: 'No se pudo consultar la web ahora. Dígalo en una frase.' }; }
    if (!w.items.length) { cerrar(); return { mostradas: 0, fuente: 'web', buscado_antes_en_el_libro: true, nota: 'Wikimedia Commons no devolvió imágenes para esa búsqueda; pruebe con otros términos en inglés o dígalo.' }; }
    mostrar(w.items, 'web', T('Imágenes de la web (Wikimedia Commons, licencia libre; autor y licencia indicados). Ilustrativas: NO validadas por los autores del libro.', 'Images from the web (Wikimedia Commons, free license; author and license shown). Illustrative only: NOT validated by the book authors.'));
    return { mostradas: w.items.length, fuente: 'web (Wikimedia Commons); NO estaba en el libro', titulos: w.items.map(function (x) { return x.titulo; }), nota: 'Las imágenes ya están visibles arriba del chat con su «x» y un botón «Guardar en la memoria (solo autor)» (pide la clave del autor; no lo mencione a otros usuarios más que de pasada). Diga que no estaba en el libro y que la buscó en la web; en 1-2 frases qué se muestra usando SOLO estos títulos y avise que son ilustrativas, de la web, no validadas por los autores; si el título no confirma que corresponde a lo pedido, dilo.' };
  }

  function instalar() {
    var C = window.__AO_CHAT; if (!C) { setTimeout(instalar, 300); return; }
    var TOOLS = C.TOOLS;
    if (TOOLS.some(function (t) { return t.name === 'mostrar_imagen'; })) return;
    TOOLS.push({ name: 'mostrar_imagen', description: 'Muestra una o varias IMÁGENES ARRIBA de la ventana del chat (con una «x» para cerrarlas) cuando el usuario pide una foto, imagen, figura o ejemplo visual (p. ej. «mándame una foto de un antro gástrico vacío o lleno por ultrasonido»). fuente «auto» (por defecto): busca primero en el libro y, si allí no hay imagen del tema, la busca sola en la web. fuente «libro»: solo atlas de imágenes de la app (Anexo A2 del libro e imágenes agregadas por el autor); use términos clave en el idioma del usuario. fuente «web»: solo Wikimedia Commons (licencia libre); con «auto» o «web» use una consulta en inglés si es posible. SOLO cuando el usuario pide ver una imagen.',
      inputSchema: { type: 'object', properties: { consulta: { type: 'string', description: 'Qué imagen se pide, en pocas palabras y en el idioma del usuario (sin datos del paciente)' }, consulta_web: { type: 'string', description: 'La misma búsqueda en inglés, para la web (p. ej. gastric antrum ultrasound empty full)' }, fuente: { type: 'string', enum: ['auto', 'libro', 'web'] } }, required: ['consulta'] }, execute: function (i) { return tool_imagen(i); } });
    C.REGLAS += '\n2d. IMÁGENES PEDIDAS (autor, 23-dic-2026): si el usuario pide ver una foto, imagen o figura (no un video), llama a mostrar_imagen con fuente «auto» (busca primero en el libro y, si no está allí, la busca sola en la web y la muestra; si la imagen salió de la web, di que no estaba en el libro). Solo cuando el usuario la pide. El botón «Guardar en la memoria» lo ve cualquiera pero solo funciona con la clave del autor. Las imágenes salen solas arriba del chat; tú solo respondes en 1-2 frases qué se muestra, con los títulos devueltos, sin inventar hallazgos. Las de la web son ilustrativas y NO validadas por los autores: dilo siempre. No uses esta herramienta para interpretar imágenes que el usuario adjunte, ni para dosis. Si pide un VIDEO, no uses esta herramienta.\n';
  }
  instalar();
  window.aoCerrarImagenChat = cerrar;
})();
