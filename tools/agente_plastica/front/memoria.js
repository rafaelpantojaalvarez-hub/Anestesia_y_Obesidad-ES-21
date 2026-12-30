(function () {
  'use strict';
  var N = window.Nucleo, $ = function (i) { return document.getElementById(i); };
  document.documentElement.toggleAttribute('data-noche', N.esNoche(new Date().getHours()));
  async function pide(q, metodo) {
    var r = await fetch('/api/memoria' + q, { method: metodo || 'GET', headers: { Authorization: 'Bearer ' + $('k').value } }), d = await r.json();
    if (!r.ok) throw new Error(d.error.message); return d;
  }
  async function ver() {
    try {
      var l = (await pide('?lista=1')).entradas;
      $('r').innerHTML = '<h2>' + l.length + (l.length === 1 ? ' entrada' : ' entradas') + '</h2>' + l.map(function (e) {
        return '<article class="dato"><h3>' + N.esc(e.titulo) + '</h3><p class="fu">' + (e.tipo === 'correccion' ? 'Corrección de imagen. La IA había dicho: ' + N.esc(e.dx_ia || 'sin registrar') : 'Nota') + ' · ' + N.esc(e.fecha.slice(0, 10)) + '</p><p class="pre">' + N.esc(e.texto) + '</p><button type="button" class="suave" data-id="' + N.esc(e.id) + '">Borrar</button></article>';
      }).join('');
      $('r').querySelectorAll('[data-id]').forEach(function (b) { b.onclick = async function () {
        if (!b.hasAttribute('data-seguro')) { b.setAttribute('data-seguro', ''); b.textContent = 'Sí, borrar para siempre'; return; }
        try { await pide('?id=' + encodeURIComponent(b.getAttribute('data-id')), 'DELETE'); ver(); } catch (e) { error(e); }
      }; });
    } catch (e) { error(e); }
  }
  function error(e) { $('r').innerHTML = '<p class="error" role="alert">' + N.esc(e.message) + '</p>'; }
  $('m').onsubmit = function (e) { e.preventDefault(); ver(); };
})();
