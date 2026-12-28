/* Botones bajo cada análisis de imagen en la versión propia (28-dic-2026, pedido del autor): «Corregir y guardar» y «Guardar en la memoria».
 * Igual que en el artefacto de Claude, pero sin las capacidades db/assets: aquí el guardado lo autoriza la CLAVE del autor (MEMORIA_ADMIN)
 * y se guarda solo TEXTO (nunca la imagen) con /api/memoria/confirmar. La página llama window.aoCasoAutor(caja, U) desde casoBotones. */
(function () {
  'use strict';
  function en() { return document.documentElement.lang === 'en' || window.LANG === 'en' || (window.S && window.S.IDIOMA === 'en'); }
  function T(a, b) { return en() ? b : a; }
  var ST = 'font:inherit;font-size:.9em;padding:6px 12px;border:1px solid var(--img-line,#8aa);border-radius:8px;background:var(--img-btn,#eaf1fb);color:var(--img-ink,#0b5cab);cursor:pointer';

  function cuerpo(b) {
    var o = [];
    Array.prototype.forEach.call(b.children, function (e) {
      if (e.matches('.ao_caso,.ao_cvbar,button,.ao_memb,.st,select,input,textarea')) return;
      var t = String(e.innerText || e.textContent || '').trim();
      if (t && !/^La IA no reemplaza|^The AI does not replace/i.test(t)) o.push(t);
    });
    return o.join('\n\n').slice(0, 11000);
  }

  async function guardar(texto, q, msg, btns) {
    var pedir = window.aoPedirClaveAutor;
    if (!pedir) { msg.textContent = T('No se pudo abrir la ventana de la clave. Recargue la página.', 'Could not open the key window. Reload the page.'); return false; }
    var k = await pedir(T('Al aceptar, el texto se guarda en la memoria de la IA (nunca la imagen).', 'On accepting, the text is saved in the AI memory (never the image).'));
    if (!k) return false;
    btns.forEach(function (x) { x.disabled = true; }); msg.style.color = ''; msg.textContent = T('Guardando…', 'Saving…');
    try {
      var r = await fetch('/api/memoria/confirmar', { method: 'POST', headers: { 'Content-Type': 'application/json', 'Authorization': 'Bearer ' + k }, body: JSON.stringify({ q: q, texto: texto }) });
      var j = {}; try { j = await r.json(); } catch (e) { /* sin cuerpo */ }
      if (r.status === 200 && j.guardada) { msg.style.color = 'var(--ok,#1a7f37)'; msg.textContent = j.ya ? T('✔ Ya estaba en la memoria.', '✔ Already in the memory.') : T('✔ Guardado en la memoria de la IA.', '✔ Saved in the AI memory.'); return true; }
      btns.forEach(function (x) { x.disabled = false; });
      msg.style.color = '#c0392b';
      if (r.status === 401) msg.textContent = T('Clave de autor incorrecta. Pulse de nuevo.', 'Wrong author key. Press again.');
      else if (r.status === 404) msg.textContent = T('La clave de autor (MEMORIA_ADMIN) no está configurada en el servidor.', 'The author key (MEMORIA_ADMIN) is not set on the server.');
      else if (r.status === 429) msg.textContent = T('Demasiados intentos. Espere un momento.', 'Too many attempts. Wait a moment.');
      else {
        var C = { TEXTO_CORTO: ['El texto es muy corto (mín. 80 caracteres).', 'The text is too short (min. 80 characters).'], TEXTO_LARGO: ['El texto es muy largo.', 'The text is too long.'], DATOS_PACIENTE: ['El texto parece traer datos del paciente (nombre, edad, peso, fechas). Quítelos.', 'The text seems to include patient data (name, age, weight, dates). Remove them.'], PMID_IMAGEN: ['Quite los PMID del texto de la imagen.', 'Remove PMIDs from the image text.'], LLENA: ['La memoria está llena.', 'The memory is full.'] };
        var c = C[j.codigo]; msg.textContent = (c ? c[en() ? 1 : 0] : T('No se guardó.', 'Not saved.')) + (j.detalle ? ' [' + j.detalle + ']' : '');
      }
    } catch (e) { btns.forEach(function (x) { x.disabled = false; }); msg.style.color = '#c0392b'; msg.textContent = T('Sin conexión. Intente de nuevo.', 'No connection. Try again.'); }
    return false;
  }

  window.aoCasoAutor = function (b, U) {
    if (!b || b.querySelector('.ao_caso')) return;
    var w = document.createElement('div'); w.className = 'ao_caso';
    w.style.cssText = 'margin-top:8px;padding-top:8px;border-top:1px solid #d6dbe3;display:flex;flex-wrap:wrap;gap:6px';
    var mk = function (t) { var x = document.createElement('button'); x.type = 'button'; x.textContent = t; x.style.cssText = ST; return x; };
    var fx = mk(T('✏️ Corregir y guardar', '✏️ Correct and save')), gm = mk(T('💾 Guardar en la memoria', '💾 Save in the memory'));
    var msg = document.createElement('div'); msg.style.cssText = 'flex-basis:100%;font-size:.85em;color:var(--mut,#555)';
    msg.textContent = T('Solo el autor, con su clave. Se guarda el texto, nunca la imagen ni datos del paciente.', 'Author only, with the key. Only the text is saved, never the image or patient data.');
    var dxIA = String((U && (U.diagnostico || U.codigo)) || '').slice(0, 160);
    gm.onclick = function () {
      var t = cuerpo(b);
      guardar(t, ('Análisis de imagen: ' + (dxIA || 'caso')).slice(0, 300), msg, [fx, gm]);
    };
    fx.onclick = function () {
      if (w.querySelector('.ao_fix')) return;
      var f = document.createElement('div'); f.className = 'ao_fix'; f.style.cssText = 'flex-basis:100%;display:grid;gap:6px';
      var l1 = document.createElement('label'); l1.textContent = T('Diagnóstico correcto', 'Correct diagnosis');
      var dx = document.createElement('input'); dx.type = 'text'; dx.value = dxIA; dx.style.cssText = 'font:inherit;font-size:16px;padding:8px;box-sizing:border-box;width:100%';
      var l2 = document.createElement('label'); l2.textContent = T('Respuesta corregida (edite lo que esté mal)', 'Corrected answer (edit what is wrong)');
      var ta = document.createElement('textarea'); ta.rows = 10; ta.value = cuerpo(b); ta.style.cssText = 'font:inherit;font-size:16px;padding:8px;box-sizing:border-box;width:100%';
      var l3 = document.createElement('label'); l3.textContent = T('Nota para la IA (opcional)', 'Note for the AI (optional)');
      var no = document.createElement('input'); no.type = 'text'; no.style.cssText = 'font:inherit;font-size:16px;padding:8px;box-sizing:border-box;width:100%';
      var fila = document.createElement('div'); fila.style.cssText = 'display:flex;gap:6px;flex-wrap:wrap';
      var gu = mk(T('Guardar corrección', 'Save correction')), ca = mk(T('Cancelar', 'Cancel'));
      ca.onclick = function () { f.remove(); };
      gu.onclick = async function () {
        var d = dx.value.trim(), t = ta.value.trim();
        if (d.length < 3) { dx.focus(); return; }
        var full = '**CORREGIDO POR EL AUTOR** · Diagnóstico correcto: ' + d + '\n\n' + t + (no.value.trim() ? '\n\nNota del autor: ' + no.value.trim() : '');
        var ok = await guardar(full, ('Análisis de imagen (corregido por el autor): ' + d).slice(0, 300), msg, [fx, gm, gu, ca]);
        if (ok) f.remove();
      };
      fila.appendChild(gu); fila.appendChild(ca);
      [l1, dx, l2, ta, l3, no, fila].forEach(function (x) { f.appendChild(x); });
      w.insertBefore(f, msg); try { dx.focus(); } catch (e) { /* sin foco */ }
    };
    w.appendChild(fx); w.appendChild(gm); w.appendChild(msg); b.appendChild(w);
  };
})();
