"""Ventanas del chat (autor, 14-dic-2026).
1) Panel de videos POCUS: botón grande «✕ Cerrar ventana» también ABAJO, debajo de «Abrir la videoteca completa».
2) Se quita el recuadro «Imagen en memoria · Olvidar». La imagen sigue en la memoria del chat (se re-adjunta a
   las preguntas de seguimiento y se conserva en el dispositivo) y, si quien la sube es el autor/editor
   (permiso de assets + db), se guarda AUTOMÁTICAMENTE en la biblioteca de casos como «sin confirmar».
   Los casos sin confirmar NO entran como referencia en el prompt (casosRef) hasta que el autor pulse
   «Correcto» / «Corregir y guardar» (que ahora actualizan ese mismo caso) o «Confirmar» en la biblioteca.
   «Olvidar» (memoria del chat) y «Eliminar» (cada caso) quedan dentro de la Biblioteca de casos.
Uso: python3 -I patch_ventanas.py entrada.html salida.html"""
import sys

src, dst = sys.argv[1], sys.argv[2]
h = open(src, encoding='utf-8').read()

REP = [
# ---------- 1) botón inferior en el panel de videos ----------
("#ch_vpanel .vph{display:flex;justify-content:flex-end}",
 "#ch_vpanel .vph{display:flex;justify-content:flex-end}#ch_vpanel .vpf{margin:10px 0 4px}#ch_vpanel .vpf button{display:block;width:100%;font:inherit;font-weight:600;padding:10px 12px;border-radius:10px;border:1px solid var(--ac);background:var(--ac);color:var(--on-ac);cursor:pointer}"),
("' + vidHtml(c);\n  Array.prototype.forEach.call(document.querySelectorAll('[data-vcat]')",
 "' + vidHtml(c) + '<div class=\"vpf\"><button type=\"button\" id=\"ch_vclose2\">' + (vLang() === 'en' ? '✕ Close window' : '✕ Cerrar ventana') + '</button></div>';\n  Array.prototype.forEach.call(document.querySelectorAll('[data-vcat]')"),
("$('ch_vclose').onclick = cierraVid; pn.scrollTop = 0;",
 "$('ch_vclose').onclick = cierraVid; $('ch_vclose2').onclick = function () { cierraVid(); var bv = $('ch_vid'); if (bv && bv.scrollIntoView) bv.scrollIntoView({ block: 'nearest' }); }; pn.scrollTop = 0;"),

# ---------- 2a) memoria: guardar automáticamente en la biblioteca ----------
("function memGuardar(IM, TP, U, inf) { MEM_IMG = { items: IM.slice(0, 4), tipo: (U && U.tipo) || TP, U: U || null, informe: inf || '' }; memPintar(); memPersistir(); }",
 "function memGuardar(IM, TP, U, inf) { MEM_IMG = { items: IM.slice(0, 4), tipo: (U && U.tipo) || TP, U: U || null, informe: inf || '' }; casoAuto(MEM_IMG, U, TP); memPintar(); memPersistir(); }\n"
 "function casoAuto(M, U, TP) {\n"
 "  if (!M.items.length || !M.items[0].blob) return;\n"
 "  var B = U || { tipo: TP || 'otro', codigo: 'otro', diagnostico: '', hallazgos: [] };\n"
 "  var P = (async function () {\n"
 "    var as = AS_P ? await AS_P : null, db = DB_P ? await DB_P : null; if (!as || !db) return null;   // solo autor/editores\n"
 "    try {\n"
 "      var up = await as.upload(M.items[0].blob);\n"
 "      var r = await db.collection('casos').add({ tipo: B.tipo || TP || 'otro', codigo: B.codigo || 'otro', diagnostico: String(B.diagnostico || '').slice(0, 300), hallazgos: B.hallazgos || [], nota: '', ia_codigo: B.codigo || 'otro', ia_acierto: null, confirmado: false, auto: true, asset: up.id, fecha: new Date().toISOString() });\n"
 "      M.casoId = r && r.id; M.casoAsset = up.id; memPersistir(); await casosCargar(true); bibPintar(); return M.casoId || null;\n"
 "    } catch (e) { return null; }\n"
 "  })();\n"
 "  M.casoP = P; if (U) U._casoP = P;\n"
 "}\n"
 "async function casoConfirmar(db, id, U, codigo, dx, nota) {\n"
 "  await db.collection('casos').doc(id).update({ codigo: codigo, diagnostico: String(dx || '').slice(0, 300), nota: String(nota || '').slice(0, 400), ia_acierto: codigo === U.codigo, confirmado: true, fecha: new Date().toISOString() });\n"
 "}"),
("localStorage.setItem(MEM_KEY, JSON.stringify({ tipo: MEM_IMG.tipo, imgs: imgs, U: U, informe: String(MEM_IMG.informe || '').slice(0, 4000), t: Date.now() }));",
 "localStorage.setItem(MEM_KEY, JSON.stringify({ tipo: MEM_IMG.tipo, imgs: imgs, U: U, informe: String(MEM_IMG.informe || '').slice(0, 4000), casoId: MEM_IMG.casoId || null, t: Date.now() }));"),
("MEM_IMG = { items: items, tipo: j.tipo, U: U, informe: j.informe || '' };",
 "MEM_IMG = { items: items, tipo: j.tipo, U: U, informe: j.informe || '', casoId: j.casoId || null }; if (j.casoId) { MEM_IMG.casoP = Promise.resolve(j.casoId); if (U) U._casoP = MEM_IMG.casoP; }"),
# 2b) sin recuadro «Imagen en memoria»
("function memPintar() {\n  var f = $('ch_f'); if (!f || !f.parentNode) return; var z = $('ch_mem');",
 "function memPintar() {\n  var z0 = $('ch_mem'); if (z0) z0.remove(); return;   // recuadro quitado (autor, 14-dic-2026): Olvidar está en la Biblioteca\n  var f = $('ch_f'); if (!f || !f.parentNode) return; var z = $('ch_mem');"),
# 2c) referencias: solo casos confirmados
("var sel = cs.filter(function (c) { return TP === 'auto' || c.tipo === TP; }).slice(0, 15);",
 "var sel = cs.filter(function (c) { return c.confirmado !== false && (TP === 'auto' || c.tipo === TP); }).slice(0, 15);"),
# 2d) textos
("bib: '📚 Biblioteca de casos confirmados', vacia: 'Todavía no hay casos guardados.', del: 'Eliminar' },",
 "bib: '📚 Biblioteca de casos confirmados', vacia: 'Todavía no hay casos guardados.', del: '🗑 Eliminar', conf: '✓ Confirmar', pend: '⏳ sin confirmar (aún no se usa como referencia)', npend: 'sin confirmar', auto: 'Imagen guardada automáticamente en la Biblioteca de casos como «sin confirmar». Pulse Correcto o Corregir para que la IA la use como referencia; para borrarla, entre a la Biblioteca. No use imágenes con nombre, documento u otros datos del paciente.', memt: '🖼️ Imagen en la memoria del chat', memn: 'Se re-adjunta a sus preguntas de seguimiento hasta que adjunte otra imagen o pulse Olvidar.', olv: '✕ Olvidar', elim: '¿Seguro? Pulse otra vez para eliminar' },"),
("bib: '📚 Confirmed case library', vacia: 'No cases saved yet.', del: 'Delete' } };",
 "bib: '📚 Confirmed case library', vacia: 'No cases saved yet.', del: '🗑 Delete', conf: '✓ Confirm', pend: '⏳ unconfirmed (not yet used as a reference)', npend: 'unconfirmed', auto: 'Image saved automatically to the Case library as “unconfirmed”. Press Correct or Correct it so the AI uses it as a reference; to delete it, open the Library. Do not use images showing the patient’s name, ID or other identifying data.', memt: '🖼️ Image in the chat memory', memn: 'It is re-attached to your follow-up questions until you attach another image or press Forget.', olv: '✕ Forget', elim: 'Sure? Press again to delete' } };"),
# 2e) Correcto / Corregir actualizan el caso automático
("var ok = bt(ctx('ok')), fx = bt(ctx('fix')), msg = document.createElement('div'); msg.style.cssText = 'flex-basis:100%;font-size:.85em;color:var(--mut)'; msg.textContent = ctx('priv');",
 "var ok = bt(ctx('ok')), fx = bt(ctx('fix')), msg = document.createElement('div'); msg.style.cssText = 'flex-basis:100%;font-size:.85em;color:var(--mut)'; msg.textContent = U._casoP ? ctx('auto') : ctx('priv');"),
("  var up = await as.upload(U.blob);\n  await db.collection('casos').add({ tipo: U.tipo, codigo: codigo, diagnostico: String(dx || '').slice(0, 300),",
 "  var cid = U._casoP ? await U._casoP : null; if (cid) { await casoConfirmar(db, cid, U, codigo, dx, nota); await casosCargar(true); bibPintar(); return; }\n  var up = await as.upload(U.blob);\n  await db.collection('casos').add({ confirmado: true, tipo: U.tipo, codigo: codigo, diagnostico: String(dx || '').slice(0, 300),"),
("U = Object.assign({}, U, { blob: MEM_IMG.items[0].blob });",
 "U = Object.assign({}, U, { blob: MEM_IMG.items[0].blob, _casoP: MEM_IMG.casoP || U._casoP });"),
("    var up = await as.upload(U.blob);\n    await db.collection('casos').add({ tipo: U.tipo, codigo: codigo, diagnostico: dx.slice(0, 300),",
 "    var cid = U._casoP ? await U._casoP : null;\n    if (cid) await casoConfirmar(db, cid, U, codigo, dx, nota); else { var up = await as.upload(U.blob);\n    await db.collection('casos').add({ confirmado: true, tipo: U.tipo, codigo: codigo, diagnostico: dx.slice(0, 300),"),
("asset: up.id, fecha: new Date().toISOString() });\n    w.innerHTML = '';",
 "asset: up.id, fecha: new Date().toISOString() }); }\n    w.innerHTML = '';"),
# 2f) Biblioteca: contador, Olvidar (memoria) y Eliminar / Confirmar por caso
("var cs = await casosCargar(); b.textContent = ctx('bib') + ' (' + cs.length + ')';",
 "var cs = await casosCargar(); var np = cs.filter(function (c) { return c.confirmado === false; }).length; b.textContent = ctx('bib') + ' (' + cs.length + (np ? ' · ' + np + ' ' + ctx('npend') : '') + ')';"),
("var d = agrega('a', '<b>' + esc(ctx('bib')) + '</b>'); if (!cs.length) {",
 "var d = agrega('a', '<b>' + esc(ctx('bib')) + '</b>');\n"
 "  var BST = 'font:inherit;font-size:.85em;padding:4px 10px;border-radius:8px;cursor:pointer;white-space:nowrap;';\n"
 "  if (MEM_IMG) {\n"
 "    var mr = document.createElement('div'); mr.style.cssText = 'display:flex;gap:8px;align-items:center;flex-wrap:wrap;margin:6px 0;padding:6px 8px;border:1px dashed var(--img-line);border-radius:10px;background:var(--img-box)';\n"
 "    var mt = document.createElement('b'); mt.textContent = ctx('memt'); mr.appendChild(mt);\n"
 "    MEM_IMG.items.forEach(function (a) { var im = document.createElement('img'); im.src = a.url; im.alt = ''; im.style.cssText = 'height:40px;border-radius:4px'; mr.appendChild(im); });\n"
 "    var mo = document.createElement('button'); mo.type = 'button'; mo.textContent = ctx('olv'); mo.style.cssText = BST + 'margin-left:auto;border:1px solid var(--img-line);background:var(--img-btn);color:var(--img-ink)';\n"
 "    mo.onclick = function () { MEM_IMG = null; memPersistir(); mr.remove(); };\n"
 "    mr.appendChild(mo); var mn = document.createElement('div'); mn.style.cssText = 'flex-basis:100%;color:var(--mut);font-size:.85em'; mn.textContent = ctx('memn'); mr.appendChild(mn); d.appendChild(mr);\n"
 "  }\n"
 "  if (!cs.length) {"),
("(c.ia_acierto === false ? ' (IA: ' + String(c.ia_codigo) + ')' : ' ✓') + (c.nota ? ' · ' + String(c.nota) : ''); r.appendChild(t);",
 "(c.confirmado === false ? '' : c.ia_acierto === false ? ' (IA: ' + String(c.ia_codigo) + ')' : ' ✓') + (c.nota ? ' · ' + String(c.nota) : ''); if (c.confirmado === false) { var pe = document.createElement('div'); pe.style.cssText = 'color:var(--mut);font-size:.9em'; pe.textContent = ctx('pend'); t.appendChild(pe); } r.appendChild(t);\n"
 "    var ac = document.createElement('div'); ac.style.cssText = 'margin-left:auto;display:flex;flex-direction:column;gap:4px';\n"
 "    if (c.confirmado === false && db) { var cf = document.createElement('button'); cf.type = 'button'; cf.textContent = ctx('conf'); cf.style.cssText = BST + 'border:1px solid var(--ok);background:transparent;color:var(--ok)'; cf.onclick = async function () { cf.disabled = true; try { await db.collection('casos').doc(c._id).update({ confirmado: true, ia_acierto: true, fecha: new Date().toISOString() }); c.confirmado = true; cf.remove(); var pz = t.querySelector('div'); if (pz) pz.remove(); t.appendChild(document.createTextNode(' ✓')); await casosCargar(true); bibPintar(); } catch (e) { cf.disabled = false; } }; ac.appendChild(cf); }\n"
 "    r.appendChild(ac);"),
("if (as) { var x = document.createElement('button'); x.type = 'button'; x.textContent = ctx('del'); x.style.cssText = 'margin-left:auto;font:inherit;font-size:.8em'; x.onclick = async function () { x.disabled = true; try { await db.collection('casos').doc(c._id).delete(); if (c.asset) { try { await as.delete(c.asset); } catch (e) {} } r.remove(); await casosCargar(true); bibPintar(); } catch (e) { x.disabled = false; } }; r.appendChild(x); }",
 "if (as) { var x = document.createElement('button'); x.type = 'button'; x.textContent = ctx('del'); x.style.cssText = BST + 'border:1px solid #c0392b;background:transparent;color:#c0392b'; x.onclick = async function () { if (!x.dataset.ok) { x.dataset.ok = '1'; x.textContent = ctx('elim'); x.style.background = '#c0392b'; x.style.color = '#fff'; return; } x.disabled = true; try { await db.collection('casos').doc(c._id).delete(); if (c.asset) { try { await as.delete(c.asset); } catch (e) {} } if (MEM_IMG && MEM_IMG.casoId === c._id) { MEM_IMG.casoId = null; MEM_IMG.casoP = null; if (MEM_IMG.U) MEM_IMG.U._casoP = null; memPersistir(); } r.remove(); await casosCargar(true); bibPintar(); } catch (e) { x.disabled = false; } }; ac.appendChild(x); }"),
]
for a, b in REP:
    n = h.count(a)
    if n != 1:
        raise SystemExit('no encontrado (%d): %s' % (n, a[:90]))
    h = h.replace(a, b)
open(dst, 'w', encoding='utf-8').write(h)
print('reemplazos:', len(REP))
