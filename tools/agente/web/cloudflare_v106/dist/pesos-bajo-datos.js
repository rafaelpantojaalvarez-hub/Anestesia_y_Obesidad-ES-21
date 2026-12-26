/* «Pesos calculados automáticamente» JUSTO DEBAJO de los campos de datos del paciente (autor, 26-dic-2026): dentro de la tarjeta «1. Datos del paciente»,
 * después de sexo/edad/peso/talla y antes de las barras azules (comorbilidades y Buchwald). La barra «Parámetros ventilatorios» queda tras la tarjeta.
 * Misma tabla y mismas funciones: solo cambia de lugar. */
(function () {
  'use strict';
  function acomoda() {
    var sx = document.getElementById('sexo'), cp = document.getElementById('cpesos'); if (!sx || !cp) return false;
    var card = sx.closest('.card'), fila = card && card.querySelector('.row'); if (!card || !fila) return false;
    if (cp.parentNode !== card || fila.nextElementSibling !== cp) card.insertBefore(cp, fila.nextSibling);
    var pv = document.getElementById('ao_pv');
    if (pv && pv.previousElementSibling !== card) card.parentNode.insertBefore(pv, card.nextSibling);   // la barra de parámetros ventilatorios, justo después de la tarjeta
    return true;
  }
  function arranca() {
    acomoda();
    var n = 0, t = setInterval(function () { acomoda(); if (++n > 40) clearInterval(t); }, 250);   // por si otro bloque crea la barra después
    if (window.MutationObserver) new MutationObserver(function () { acomoda(); }).observe(document.body, { childList: true, subtree: true });
  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', arranca); else arranca();
  var st = document.createElement('style'); st.textContent = '.card #cpesos{margin:14px 0 0;box-shadow:none}';
  document.head.appendChild(st);
})();
