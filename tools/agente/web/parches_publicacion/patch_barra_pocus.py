"""Barra «Presione aquí para ver opciones de videos POCUS» (autor, 14-dic-2026).
En el iPhone, al abrir el teclado el visor desplaza la página y la fila de videos POCUS queda fuera
de la vista (el ✓ de arriba a la derecha es el botón «Listo» del teclado, no de la app).
Cambios:
 - Barra visible sobre la fila de videos que la muestra u oculta, con texto explícito (ES/EN).
 - La fila sigue abierta por defecto. Con el teclado abierto (visualViewport más bajo que la ventana)
   el panel del chat se ajusta al área visible, la fila se pliega sola y queda solo la barra;
   al tocar la barra se cierra el teclado y se abren las opciones.
Uso: python3 -I patch_barra_pocus.py entrada.html salida.html"""
import sys

src, dst = sys.argv[1], sys.argv[2]
h = open(src, encoding='utf-8').read()

JS = r"""
// ---- Barra de opciones POCUS (autor, 14-dic-2026) ----
function vbarTx() {
  var b = $('ch_vbar'), s = $('ch_side'); if (!b || !s) return; var en = S.IDIOMA === 'en', col = s.classList.contains('vcol');
  b.textContent = col ? (en ? '🎬 Tap here to see the POCUS video options ▼' : '🎬 Presione aquí para ver opciones de videos POCUS ▼') : (en ? '🎬 POCUS videos: choose an option (tap here to hide) ▲' : '🎬 Videos POCUS: elija una opción (presione aquí para ocultar) ▲');
  b.setAttribute('aria-expanded', col ? 'false' : 'true');
}
function vbarToggle() {
  var s = $('ch_side'); if (!s) return;
  if (s.classList.contains('vcol')) { s.classList.remove('vcol'); s._autoCol = false; try { if (document.activeElement && document.activeElement.blur) document.activeElement.blur(); } catch (e) {} }
  else { s.classList.add('vcol'); s._autoCol = false; try { cierraVid(); } catch (e) {} }
  vbarTx();
}
function vvFit() {
  var s = $('ch_side'), vv = window.visualViewport; if (!s || !vv) return;
  var kb = window.innerHeight - vv.height > 120;
  if (kb) { s.style.top = vv.offsetTop + 'px'; s.style.height = vv.height + 'px'; s.style.bottom = 'auto'; if (!s.classList.contains('vcol')) { s.classList.add('vcol'); s._autoCol = true; } }
  else { s.style.top = ''; s.style.height = ''; s.style.bottom = ''; if (s._autoCol) { s.classList.remove('vcol'); s._autoCol = false; } }
  vbarTx();
}
(function () {
  var b = $('ch_vbar'); if (b) b.onclick = vbarToggle;
  if (window.visualViewport) { window.visualViewport.addEventListener('resize', vvFit); window.visualViewport.addEventListener('scroll', vvFit); }
  vbarTx();
})();
"""

REP = [
('<div id="ch_vid" role="toolbar" aria-label="Videos POCUS"></div>',
 '<button type="button" id="ch_vbar" aria-controls="ch_vid"></button><div id="ch_vid" role="toolbar" aria-label="Videos POCUS"></div>'),
("#ch_vpanel{max-height:60vh;",
 "#ch_vbar{display:block;width:100%;text-align:left;padding:9px 12px;font:inherit;font-weight:600;font-size:.88rem;border:0;border-bottom:1px solid var(--br);background:var(--ac2);color:var(--ac);cursor:pointer;flex:0 0 auto}\n#ch_side.vcol #ch_vid{display:none}\n#ch_vpanel{max-height:60vh;"),
("memRestaurar();\nsetTimeout(function () { memPintar(); bibPintar(); }, 0);",
 JS + "memRestaurar();\nsetTimeout(function () { memPintar(); bibPintar(); }, 0);"),
("function ncPintar() {\n",
 "function ncPintar() {\n  try { vbarTx(); } catch (e) {}\n"),
]
for a, b in REP:
    n = h.count(a)
    if n != 1:
        raise SystemExit('no encontrado (%d): %s' % (n, a[:90]))
    h = h.replace(a, b)
open(dst, 'w', encoding='utf-8').write(h)
print('reemplazos:', len(REP))
