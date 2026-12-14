"""Aplica a la app «Chat y Calculadora Médica» el modo nocturno automático
(20:00–06:00), el contraste nocturno de los botones y quita colores fijos.
Uso: python3 -I patch_tema.py entrada.html salida.html"""
import sys

src, dst = sys.argv[1], sys.argv[2]
h = open(src, encoding='utf-8').read()
n0 = len(h)


def rep(old, new, count=None):
    global h
    c = h.count(old)
    if c == 0:
        raise SystemExit('no encontrado: ' + old[:80])
    if count is not None and c != count:
        raise SystemExit('esperaba %d y hay %d: %s' % (count, c, old[:80]))
    h = h.replace(old, new)
    return c


# 1) Texto blanco sobre el acento -> variable (oscuro de noche: 2,3:1 -> >7:1)
rep('background:var(--ac);color:#fff', 'background:var(--ac);color:var(--on-ac)')

# 2) Aviso inicial (modal): sigue al tema
rep('<div style="background:#fff;color:#1b2430;max-width:560px',
    '<div style="background:var(--card);color:var(--tx);max-width:560px', 1)
rep('font-size:17px;color:#0b5cab">', 'font-size:17px;color:var(--ac)">', 1)
rep('border-radius:9px;background:#0b5cab;color:#fff;',
    'border-radius:9px;background:var(--ac);color:var(--on-ac);', 1)

# 3) Herramienta de imágenes y memoria: colores fijos -> variables
rep('background:#fff;color:#0b3d7a', 'background:var(--img-btn);color:var(--img-ink)')
rep('#1f6fd1', 'var(--img-line)')
rep('#0b3d7a', 'var(--img-ink)')
rep('background:#eaf2fd', 'background:var(--img-sel)', 1)
rep('background:#f4f8fe', 'background:var(--img-box)', 1)
rep("color:#5b6675;font-size:.85em'", "color:var(--mut);font-size:.85em'", 1)
rep("font-size:.85em;color:#5b6675'", "font-size:.85em;color:var(--mut)'", 1)
rep("color:#0b5c2b;font-size:.9em'", "color:var(--ok);font-size:.9em'", 1)
rep('border-top:1px solid #eef1f5', 'border-top:1px solid var(--hair)', 1)

# 4) Variables nuevas (día / noche)
DIA = ('--on-ac:#fff;--img-line:#1f6fd1;--img-ink:#0b3d7a;--img-btn:#fff;'
       '--img-sel:#eaf2fd;--img-box:#f4f8fe;--ok:#0b5c2b;--hair:#eef1f5')
NOCHE = ('--on-ac:#10151c;--img-line:#4f8fde;--img-ink:#cfe0f7;--img-btn:#182029;'
         '--img-sel:#1b2c44;--img-box:#162233;--ok:#7fd49a;--hair:#2c3744')
rep('--bad:#a3171e;--badbg:#fdecec}', '--bad:#a3171e;--badbg:#fdecec;' + DIA + '}', 1)
rep('--bad:#ff9a9f;--badbg:#3a1618;color-scheme:dark}',
    '--bad:#ff9a9f;--badbg:#3a1618;' + NOCHE + ';color-scheme:dark}', 2)

# 5) Botón día/noche junto al idioma
rep('<button type="button" data-lang="en" aria-pressed="false">English</button></div>',
    '<button type="button" data-lang="en" aria-pressed="false">English</button>'
    '<button type="button" id="ao_tema" class="tema"></button></div>', 1)
rep('.pie{font-size:.8rem;color:var(--mut);margin:16px 0}',
    '.pie{font-size:.8rem;color:var(--mut);margin:16px 0}\n'
    '.lang button.tema{padding:6px 10px;min-width:44px;font-size:1rem;line-height:1}', 1)

# 6) Script del modo nocturno (en <head>, antes de pintar)
JS = r"""<script>
/* Modo nocturno automático: oscuro de 20:00 a 06:00 (hora del dispositivo).
   El botón ☾/☀ fuerza el otro tema hasta el próximo cambio automático. */
(function () {
  var KEY = 'ao_tema_manual', root = document.documentElement, tm = null;
  function porHora(d) { var h = d.getHours(); return (h >= 20 || h < 6) ? 'dark' : 'light'; }
  function proximo(d) {
    var n = new Date(d.getTime()), h = d.getHours();
    if (h >= 6 && h < 20) n.setHours(20, 0, 0, 0);
    else { if (h >= 20) n.setDate(n.getDate() + 1); n.setHours(6, 0, 0, 0); }
    return n;
  }
  function manual() {
    try {
      var m = JSON.parse(localStorage.getItem(KEY) || 'null');
      if (m && (m.tema === 'dark' || m.tema === 'light') && m.hasta > Date.now()) return m.tema;
      localStorage.removeItem(KEY);
    } catch (e) {}
    return null;
  }
  function boton(t) {
    var b = document.getElementById('ao_tema'); if (!b) return;
    var noche = t === 'dark';
    b.textContent = noche ? '☀' : '☾';
    var tx = noche
      ? 'Modo nocturno activo (auto 20:00–06:00). Pulsar para modo día · Night mode on (auto 8 pm–6 am). Tap for day mode'
      : 'Modo día (nocturno auto 20:00–06:00). Pulsar para modo nocturno · Day mode (night auto 8 pm–6 am). Tap for night mode';
    b.title = tx; b.setAttribute('aria-label', tx);
  }
  function aplicar() {
    var d = new Date(), t = manual() || porHora(d);
    root.setAttribute('data-theme', t); boton(t);
    clearTimeout(tm); tm = setTimeout(aplicar, Math.min(proximo(d) - d + 1000, 6 * 3600 * 1000));
  }
  function fijar(t) {
    try { localStorage.setItem(KEY, JSON.stringify({ tema: t, hasta: proximo(new Date()).getTime() })); } catch (e) {}
    aplicar();
  }
  aplicar();
  document.addEventListener('DOMContentLoaded', function () {
    boton(root.getAttribute('data-theme'));
    var b = document.getElementById('ao_tema');
    if (b) b.addEventListener('click', function () { fijar(root.getAttribute('data-theme') === 'dark' ? 'light' : 'dark'); });
  });
  document.addEventListener('visibilitychange', function () { if (!document.hidden) aplicar(); });
  window.addEventListener('focus', aplicar);
  window.addEventListener('beforeprint', function () { root.setAttribute('data-theme', 'light'); });
  window.addEventListener('afterprint', aplicar);
  window.AOModoNocturno = { porHora: porHora, proximo: proximo, aplicar: aplicar, fijar: fijar };
})();
</script>
"""
rep('<script src="corpus_v79.js"></script>', JS + '<script src="corpus_v79.js"></script>', 1)

open(dst, 'w', encoding='utf-8').write(h)
print('ok', n0, '->', len(h))
