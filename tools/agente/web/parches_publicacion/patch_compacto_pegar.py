"""Chat más amplio y pegar imágenes (autor, 14-dic-2026).
1) Pegar (Ctrl/Cmd+V o «Pegar» en el iPhone) una imagen copiada de otro sitio en el cuadro de texto:
   entra como adjunto, igual que con «+».
2) Al enviar una consulta, el chat se compacta solo: se ocultan la barra y la fila de videos POCUS y la
   barra azul «¿Quieres que analice una imagen…?» y las preguntas de ejemplo, para dejar más alto a la respuesta. Un botón
   «☰ Mostrar menú…» bajo la Biblioteca de casos vuelve a desplegarlos. «Caso nuevo» también los despliega.
3) Panel del chat un poco más ancho en pantallas grandes (400 → 480 px).
Uso: python3 -I patch_compacto_pegar.py entrada.html salida.html"""
import sys

src, dst = sys.argv[1], sys.argv[2]
h = open(src, encoding='utf-8').read()

JS = r"""
// ---- Chat compacto al consultar + pegar imágenes (autor, 14-dic-2026) ----
function menuTx() { return S.IDIOMA === 'en' ? '☰ Show menu: POCUS videos and image analysis' : '☰ Mostrar menú: videos POCUS y análisis de imágenes'; }
function menuPintar() {
  var f = $('ch_f'); if (!f || !f.parentNode) return; var b = $('ch_menu');
  if (!b) { b = document.createElement('button'); b.type = 'button'; b.id = 'ch_menu'; b.onclick = function () { compacta(false); }; f.parentNode.insertBefore(b, f); }
  b.textContent = menuTx();
}
function compacta(si) {
  var s = $('ch_side'); if (!s) return;
  if (si) { if (!s.classList.contains('compacto')) { try { cierraVid(); } catch (e) {} s.classList.add('compacto'); } }
  else { s.classList.remove('compacto'); s.classList.remove('vcol'); s._autoCol = false; try { vbarTx(); } catch (e) {} }
  menuPintar();
}
var enviarSinCompactar = enviar;
enviar = async function (texto) {
  if (!ocupado && (String(texto || '').trim() || ADJ.length)) compacta(true);
  return enviarSinCompactar.apply(this, arguments);
};
$('ch_q').addEventListener('paste', function (e) {
  var cd = e.clipboardData; if (!cd) return; var fs = [];
  Array.prototype.forEach.call(cd.items || [], function (it) { if (it.kind === 'file' && /^image\//i.test(it.type)) { var f = it.getAsFile(); if (f) fs.push(f); } });
  if (!fs.length && cd.files && cd.files.length) Array.prototype.forEach.call(cd.files, function (f) { if (/^image\//i.test(f.type)) fs.push(f); });
  if (!fs.length) return;
  if (!(cd.getData && cd.getData('text/plain'))) e.preventDefault();
  try { $('ch_file').onchange.call({ files: fs, value: '' }); } catch (err) {}
});
"""

REP = [
("width:min(400px,100vw);z-index:40;", "width:min(480px,100vw);z-index:40;"),
("@media (min-width:1100px){body.ch-open{padding-left:400px}", "@media (min-width:1100px){body.ch-open{padding-left:480px}"),
("#ch_side.vcol #ch_vid{display:none}",
 "#ch_side.vcol #ch_vid{display:none}\n#ch_side.compacto #ch_vbar,#ch_side.compacto #ch_vid,#ch_side.compacto #ch_img_ac,#ch_side.compacto #ch_ej{display:none!important}\n#ch_menu{display:none}#ch_side.compacto #ch_menu{display:block;width:calc(100% - 24px);margin:0 12px 6px;padding:7px 12px;text-align:left;font:inherit;font-size:.88em;font-weight:600;border:1px solid var(--ac);border-radius:10px;background:var(--ac2);color:var(--ac);cursor:pointer}"),
("function ncPintar() {\n", "function ncPintar() {\n  try { menuPintar(); } catch (e) {}\n"),
("$('ch_chat').innerHTML = ''; $('ch_q').value = '';", "$('ch_chat').innerHTML = ''; $('ch_q').value = ''; try { compacta(false); } catch (e) {}"),
]
for a, b in REP:
    n = h.count(a)
    if n != 1:
        raise SystemExit('no encontrado (%d): %s' % (n, a[:90]))
    h = h.replace(a, b)
# el código va al final del script principal (después de que existen enviar, ch_file.onchange y el envoltorio de videos)
K = "\n})();\naplicarIdioma();\n</script>"
if h.count(K) != 1:
    raise SystemExit('fin del script no encontrado')
h = h.replace(K, "\n" + JS + K)
open(dst, 'w', encoding='utf-8').write(h)
print('reemplazos:', len(REP))
