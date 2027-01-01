/* Subtítulos bajo cada video POCUS (1-ene-2027, pedido del autor).
   SOLO AGREGA: debajo de cada <video> del propio sitio (src .../v/<id>.mp4) inserta una franja con el subtítulo del instante actual,
   en el idioma elegido en la primera página (es / en / fr). No toca el audio, el guardado, el «+», «Agregar imagen o video» ni «Cerrar».
   Datos: window.__AO_SUBS (pocus-subtitulos-datos.js). Los videos agregados por el autor (/api/pocus/video) no tienen subtítulos. */
(function () {
  'use strict';
  function idioma() { try { return window.__FR ? 'fr' : (window.LANG === 'en' || document.documentElement.lang === 'en' ? 'en' : 'es'); } catch (e) { return 'es'; } }
  var ID = /\/?v\/(v_[a-z0-9_]+)\.mp4/i;
  function idDe(v) { var s = v.getAttribute('src') || v.currentSrc || ''; var m = ID.exec(s); return m ? m[1] : null; }
  function buscar(cues, t) { if (!cues) return ''; for (var i = 0; i < cues.length; i++) { if (t >= cues[i][0] - 0.05 && t <= cues[i][1] + 0.35) return cues[i][2]; } return ''; }
  function engancha(v) {
    try {
      if (v.__aoSub) return; var id = idDe(v); if (!id || !window.__AO_SUBS || !window.__AO_SUBS[id]) return;
      v.__aoSub = true;
      var d = document.createElement('div'); d.className = 'ao-sub'; d.setAttribute('aria-live', 'off'); d.setAttribute('data-sub-id', id);
      d.style.cssText = 'box-sizing:border-box;margin:4px 0 8px;padding:6px 10px;min-height:2.9em;background:#0b1d33;color:#fff;border-radius:6px;font:500 14px/1.35 system-ui,-apple-system,Segoe UI,sans-serif;text-align:center;max-width:100%';
      if (v.parentNode) v.parentNode.insertBefore(d, v.nextSibling);
      function pinta() { try { var l = idioma(), c = window.__AO_SUBS[id][l] || window.__AO_SUBS[id].es; d.textContent = buscar(c, v.currentTime || 0); d.setAttribute('lang', l); } catch (e) {} }
      ['timeupdate', 'seeked', 'play', 'loadedmetadata'].forEach(function (ev) { v.addEventListener(ev, pinta); });
      v.addEventListener('ended', function () { d.textContent = ''; });
      pinta();
    } catch (e) {}
  }
  function revisa() { try { var vs = document.getElementsByTagName('video'); for (var i = 0; i < vs.length; i++) engancha(vs[i]); } catch (e) {} }
  try { new MutationObserver(revisa).observe(document.documentElement, { childList: true, subtree: true }); } catch (e) {}
  revisa();
  window.aoSubsRevisar = revisa;
})();
