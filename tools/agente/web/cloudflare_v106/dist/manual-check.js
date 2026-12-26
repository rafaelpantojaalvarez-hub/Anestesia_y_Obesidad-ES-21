/* Autoverificación del módulo «manual» (26-dic-2026): al abrir la página comprueba que sigan las funciones fijas del chat.
 * No muestra nada al operador; deja el resultado en window.__AO_MANUAL y avisa en la consola. */
(function () {
  'use strict';
  function revisar(lista) {
    var faltan = lista.filter(function (f) { return !document.getElementById(f); });
    window.__AO_MANUAL = { ok: faltan.length === 0, faltan: faltan, total: lista.length };
    if (faltan.length && window.console) console.warn('[manual] faltan funciones: ' + faltan.join(', '));
  }
  function iniciar() {
    fetch('/api/manual').then(function (r) { return r.json(); }).then(function (j) { revisar(j.funciones || []); window.__AO_MANUAL.version = j.version; })
      .catch(function () { window.__AO_MANUAL = { ok: null, faltan: [], total: 0, error: 'sin conexión' }; });
  }
  if (document.readyState === 'complete') setTimeout(iniciar, 800); else window.addEventListener('load', function () { setTimeout(iniciar, 800); });
})();
