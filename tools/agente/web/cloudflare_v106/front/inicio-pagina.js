/* La app SIEMPRE abre en la página inicial (autor, 26-dic-2026): idioma, modo noche/día y las barras de la calculadora; nunca en el chat.
 * Tras «Entiendo y acepto» el chat queda cerrado (en pantallas angostas) y la página arriba. */
(function () {
  'use strict';
  function aInicio() {
    if (window.innerWidth < 1100) document.body.classList.remove('ch-open');
    try { window.scrollTo(0, 0); } catch (e) {}
  }
  document.addEventListener('click', function (e) {
    var t = e.target && e.target.closest ? e.target.closest('#ia_ini_ok') : null;
    if (t) setTimeout(aInicio, 0);
  }, true);
  window.addEventListener('pageshow', function (ev) { if (ev.persisted) aInicio(); });   // volver a la app desde segundo plano / caché
  window.__AO_INICIO = { aInicio: aInicio };
})();
