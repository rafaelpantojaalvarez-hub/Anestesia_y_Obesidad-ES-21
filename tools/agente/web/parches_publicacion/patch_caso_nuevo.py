"""Botón «Caso nuevo» junto al «+» del chat (autor, 14-dic-2026).
Al pulsarlo: la conversación del caso (preguntas y respuestas visibles) se guarda
 - en la biblioteca `casos` (solo autor/editores): se añade como campo `chat` a cada imagen de ese caso
   (ya guardadas solas como «sin confirmar»); si el caso no tuvo imágenes, se guarda un registro
   tipo «conversacion» sin confirmar;
 - y en este dispositivo (localStorage ia_ao_casos_cerrados_v1, últimos 20).
Después limpia el chat: mensajes, historial del modelo, imagen en memoria, adjuntos, texto y panel de videos.
Nada se borra de la biblioteca. Uso: python3 -I patch_caso_nuevo.py entrada.html salida.html"""
import sys

src, dst = sys.argv[1], sys.argv[2]
h = open(src, encoding='utf-8').read()

JS = r"""
// ---- Caso nuevo (autor, 14-dic-2026) ----
var CHAT_CASOS = [];
function ncTx(k) { var t = { es: { b: '🗂️ Caso nuevo', ti: 'Cerrar este caso y empezar uno nuevo: la conversación y las imágenes quedan guardadas en la Biblioteca de casos y el chat queda limpio', ok: '🗂️ Caso anterior cerrado y guardado', okd: 'La conversación y sus imágenes quedaron guardadas en la Biblioteca de casos para el aprendizaje. Escriba su nueva pregunta o adjunte una imagen con +.', okl: 'La conversación quedó guardada en este dispositivo. Escriba su nueva pregunta o adjunte una imagen con +.', ver: '💬 Ver conversación del caso' }, en: { b: '🗂️ New case', ti: 'Close this case and start a new one: the conversation and images are saved in the Case library and the chat is cleared', ok: '🗂️ Previous case closed and saved', okd: 'The conversation and its images were saved in the Case library for learning. Type your new question or attach an image with +.', okl: 'The conversation was saved on this device. Type your new question or attach an image with +.', ver: '💬 View case conversation' } }; return t[S.IDIOMA === 'en' ? 'en' : 'es'][k]; }
function ncPintar() {
  var f = $('ch_f'), a = $('ch_add'); if (!f || !a) return; var b = $('ch_new');
  if (!b) { b = document.createElement('button'); b.type = 'button'; b.id = 'ch_new'; b.onclick = casoNuevo; f.insertBefore(b, a); }
  b.textContent = ncTx('b'); b.title = ncTx('ti'); b.setAttribute('aria-label', ncTx('ti'));
}
function ncTranscript() {
  var o = []; Array.prototype.forEach.call(document.querySelectorAll('#ch_chat > .m'), function (d) {
    if (d.getAttribute('data-nc')) return;
    var who = d.classList.contains('u') ? (S.IDIOMA === 'en' ? 'Operator' : 'Operador') : 'IA';
    var tx = String(d.innerText || d.textContent || '').replace(/\n{3,}/g, '\n\n').trim(); var ni = d.querySelectorAll('img.adj').length;
    if (tx || ni) o.push(who + ': ' + (ni ? '[' + ni + (S.IDIOMA === 'en' ? ' image(s)] ' : ' imagen(es)] ') : '') + tx);
  });
  return o.join('\n\n');
}
async function casoNuevo() {
  if (ocupado) return; var b = $('ch_new');
  var tr = ncTranscript(); var hay = !!tr || !!MEM_IMG || ADJ.length;
  if (!hay) { $('ch_q').focus(); return; }
  if (b) b.disabled = true;
  var guardadoDb = false;
  try {
    var lst = JSON.parse(localStorage.getItem('ia_ao_casos_cerrados_v1') || '[]');
    lst.unshift({ fecha: new Date().toISOString(), chat: tr.slice(0, 8000) }); localStorage.setItem('ia_ao_casos_cerrados_v1', JSON.stringify(lst.slice(0, 20)));
  } catch (e) {}
  try {
    var db = DB_P ? await DB_P : null, as = AS_P ? await AS_P : null;
    if (db && as && tr) {
      var ids = (await Promise.all(CHAT_CASOS.map(function (p) { return p.catch(function () { return null; }); }))).filter(Boolean);
      if (ids.length) { for (var i = 0; i < ids.length; i++) await db.collection('casos').doc(ids[i]).update({ chat: tr.slice(0, 8000) }); }
      else await db.collection('casos').add({ tipo: 'conversacion', codigo: 'conversacion', diagnostico: tr.split('\n')[0].slice(0, 200), hallazgos: [], nota: '', ia_codigo: 'conversacion', ia_acierto: null, confirmado: false, auto: true, chat: tr.slice(0, 8000), fecha: new Date().toISOString() });
      guardadoDb = true; await casosCargar(true); bibPintar();
    }
  } catch (e) {}
  if (ctl) { try { ctl.abort(); } catch (e) {} }
  TURNOS = []; CHAT_CASOS = []; ADJ = []; try { pintaAdj(); } catch (e) {}
  MEM_IMG = null; AIMG_ULT = null; memPersistir(); memPintar();
  try { cierraVid(); } catch (e) {}
  $('ch_chat').innerHTML = ''; $('ch_q').value = '';
  var m = agrega('a', '<b>' + esc(ncTx('ok')) + '</b><br><small>' + esc(guardadoDb ? ncTx('okd') : ncTx('okl')) + '</small>'); m.setAttribute('data-nc', '1');
  var bd = $('ch_bd'); if (bd) bd.scrollTop = 0;
  if (b) b.disabled = false; $('ch_q').focus();
}
"""

REP = [
("#ch_f #ch_add[hidden]{display:none}",
 "#ch_f #ch_add[hidden]{display:none}\n#ch_f #ch_new{flex:0 0 auto;max-width:76px;padding:4px 6px;font-size:.72rem;line-height:1.15;white-space:normal;background:transparent;color:var(--ac);border:1px solid var(--ac);border-radius:10px}\n@media (max-width:440px){#ch_f{gap:4px;padding-left:8px;padding-right:8px}#ch_f #ch_go{padding:8px 10px}#ch_f #ch_add{padding:8px 10px}}"),
("memRestaurar();\nsetTimeout(function () { memPintar(); bibPintar(); }, 0);",
 JS + "memRestaurar();\nsetTimeout(function () { memPintar(); bibPintar(); }, 0);"),
# el botón se (re)pinta con el idioma: memPintar se llama desde aplicarIdioma
("function memPintar() {\n  var z0 = $('ch_mem');",
 "function memPintar() {\n  try { ncPintar(); } catch (e) {}\n  var z0 = $('ch_mem');"),
# casos guardados solos en este chat
("  M.casoP = P; if (U) U._casoP = P;\n}",
 "  M.casoP = P; if (U) U._casoP = P; CHAT_CASOS.push(P);\n}"),
# biblioteca: ver la conversación del caso
("r.appendChild(t);\n    var ac = document.createElement('div');",
 "if (c.chat) { var dt = document.createElement('details'); var sm = document.createElement('summary'); sm.textContent = ncTx('ver'); sm.style.cursor = 'pointer'; var pr = document.createElement('div'); pr.style.cssText = 'white-space:pre-wrap;font-size:.85em;max-height:240px;overflow:auto;margin-top:4px;color:var(--tx)'; pr.textContent = String(c.chat); dt.appendChild(sm); dt.appendChild(pr); t.appendChild(dt); } r.appendChild(t);\n    var ac = document.createElement('div');"),
]
for a, b in REP:
    n = h.count(a)
    if n != 1:
        raise SystemExit('no encontrado (%d): %s' % (n, a[:90]))
    h = h.replace(a, b)
open(dst, 'w', encoding='utf-8').write(h)
print('reemplazos:', len(REP))
