/* Lógica sin pantalla: citas, cierre, texto seguro y búsqueda. Se prueba con Node (test/app.test.mjs). */
(function (g) {
  'use strict';
  var FRASE = { es: 'Esta respuesta no reemplaza el criterio del médico especialista.', en: 'This answer does not replace the judgment of the specialist physician.' };

  function esc(s) { return String(s == null ? '' : s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;'); }
  function plano(s) { return String(s || '').toLowerCase().normalize('NFD').replace(/[\u0300-\u036f]/g, ''); }

  function indice(kb) {
    var d = {};
    kb.temas.forEach(function (t) { t.datos.forEach(function (x) { d[x.id] = x; }); });
    return d;
  }
  function enlace(f) { return f.doi ? 'https://doi.org/' + f.doi : f.url || (f.pmid ? 'https://pubmed.ncbi.nlm.nih.gov/' + f.pmid + '/' : ''); }
  function refTexto(f) { return [f.autores, f.titulo, (f.revista ? f.revista + '. ' : '') + f.anio + '.'].filter(Boolean).join(' ').replace(/\.\s*\./g, '.'); }

  /* Convierte [SAN-01] y [PMID 123] en llamadas numeradas. Cada fuente sale una sola vez al pie.
   * Lo que no existe en el archivo ni vino de PubMed queda marcado como no reconocido. */
  function citas(texto, kb, vistos) {
    var idx = indice(kb), refs = [], pos = {};
    vistos = vistos || {};
    function n(clave, ref) { if (!pos[clave]) { refs.push(ref); pos[clave] = refs.length; } return pos[clave]; }
    var MAL = '\u0002';
    var out = String(texto || '').replace(/\[([^\]\n]{3,160})\]/g, function (todo, dentro) {
      var piezas = dentro.split(/\s*[,;]\s*/);
      if (!piezas.every(function (p) { return /^(?:[A-Z]{3}-\d{2}|PMID:?\s*\d{5,9}|NCT\d{8})$/.test(p); })) return todo;
      return piezas.map(function (p) {
        if (/^PMID/.test(p)) {
          var id = p.replace(/\D/g, ''), a = vistos[id], k = Object.keys(kb.fuentes).filter(function (x) { return kb.fuentes[x].pmid === id; })[0];
          if (k) return '\u0001' + n(k, { tipo: 'archivo', f: kb.fuentes[k] }) + '\u0001';
          if (a) return '\u0001' + n('p' + id, { tipo: 'pubmed', f: { autores: a.autores, titulo: a.titulo, revista: a.revista, anio: a.fecha, pmid: id, doi: a.doi } }) + '\u0001';
          return MAL + p + MAL;
        }
        if (/^NCT/.test(p)) return vistos[p] ? '\u0001' + n(p, { tipo: 'ensayo', f: { autores: vistos[p].patrocinador ? vistos[p].patrocinador + '.' : '', titulo: vistos[p].titulo + '.', revista: 'ClinicalTrials.gov, ' + p, anio: vistos[p].inicio, url: 'https://clinicaltrials.gov/study/' + p } }) + '\u0001' : MAL + p + MAL;
        var d = idx[p];
        if (!d) return MAL + p + MAL;
        if (!d.fuentes.length) return '\u0003' + p + '\u0003';
        return (d.nivel === 'no_verificado' ? '\u0003' + p + '\u0003' : '') + d.fuentes.map(function (f) { return '\u0001' + n(f, { tipo: 'archivo', f: kb.fuentes[f] }) + '\u0001'; }).join('');
      }).join('');
    });
    return { texto: out, refs: refs };
  }

  function enLinea(s, L) {
    return esc(s).replace(/\*\*([^*]+)\*\*/g, '<strong>$1</strong>')
      .replace(/\s*((?:\u0001\d+\u0001\s*)*\u0001\d+\u0001)/g, function (_, c) { return '<sup class="cita">' + c.match(/\d+/g).filter(function (x, i, a) { return a.indexOf(x) === i; }).join(',') + '</sup>'; })
      .replace(/\u0002([^\u0002]+)\u0002/g, '<mark class="mal">$1: ' + (L === 'en' ? 'unrecognized citation' : 'cita no reconocida') + '</mark>')
      .replace(/\u0003([^\u0003]+)\u0003/g, '<mark class="pv">$1: ' + (L === 'en' ? 'to be verified' : 'por verificar') + '</mark>');
  }
  var RX_CIERRE = /^(diagn[oó]stico sugerido definitivo|conductas\s*\/\s*acciones sugeridas|definitive suggested diagnosis|suggested conduct\s*\/\s*actions)/i;
  var RX_FUERA = /^(fuera del archivo de conocimiento|outside the knowledge file)/i;
  function html(texto, L) {
    var o = [], lista = null, fuera = false;
    function cierra() { if (lista) { o.push('</' + lista + '>'); lista = null; } }
    String(texto || '').split(/\r?\n/).forEach(function (ln) {
      var t = ln.trim(), m;
      if (!t) { cierra(); return; }
      var limpio = t.replace(/^#+\s*/, '').replace(/^[«\*\s]+/, '');
      if (RX_FUERA.test(limpio)) { cierra(); if (!fuera) { o.push('<section class="fuera">'); fuera = true; } o.push('<h4>' + enLinea(t.replace(/^#+\s*/, '').replace(/[*«»]/g, ''), L) + '</h4>'); return; }
      if (RX_CIERRE.test(limpio)) {
        cierra(); if (fuera) { o.push('</section>'); fuera = false; }
        var tit = RX_CIERRE.exec(limpio)[0], resto = limpio.slice(tit.length).replace(/^[\s*:.]+/, '');
        o.push('<h3 class="cierre">' + esc(tit) + '</h3>'); if (resto) o.push('<p>' + enLinea(resto, L) + '</p>'); return;
      }
      if ((m = /^#+\s+(.*)$/.exec(t))) { cierra(); o.push('<h4>' + enLinea(m[1], L) + '</h4>'); return; }
      if ((m = /^[-•*]\s+(.*)$/.exec(t))) { if (lista !== 'ul') { cierra(); o.push('<ul>'); lista = 'ul'; } o.push('<li>' + enLinea(m[1], L) + '</li>'); return; }
      if ((m = /^(\d+)[.)]\s+(.*)$/.exec(t))) { if (lista !== 'ol') { cierra(); o.push('<ol start="' + m[1] + '">'); lista = 'ol'; } o.push('<li>' + enLinea(m[2], L) + '</li>'); return; }
      cierra(); o.push('<p>' + enLinea(t, L) + '</p>');
    });
    cierra(); if (fuera) o.push('</section>');
    return o.join('');
  }

  /* Dice qué falta del cierre obligatorio. La frase final la pone siempre la página. */
  function faltaCierre(t) {
    var p = plano(t), f = [];
    if (!/diagnostico sugerido definitivo|definitive suggested diagnosis/.test(p)) f.push('diagnostico');
    if (!/conductas\s*\/\s*acciones sugeridas|suggested conduct\s*\/\s*actions/.test(p)) f.push('conductas');
    return f;
  }

  /* Lo que se lee en voz alta: solo el cierre, sin citas ni marcas. */
  function cierreHablado(t) {
    var m = /(diagn[oó]stico sugerido definitivo|definitive suggested diagnosis)[\s\S]*$/i.exec(String(t || ''));
    return m ? m[0].replace(/\s*\[[^\]\n]*\]/g, '').replace(/[*#]/g, '').replace(/^\s*[-•]\s*/gm, '').replace(/([^.:!?\s])[ \t]*\n+/g, '$1.\n').trim() : '';
  }
  var VACIAS = ' de la el los las en con por para que un una del al se es y o a su cual cuanto cuanta cuantos como the of in and or for is what how ';
  function buscar(kb, q) {
    var ws = plano(q).split(/[^a-z0-9]+/).filter(function (w) { return w.length > 1 && VACIAS.indexOf(' ' + w + ' ') < 0; });
    var r = [];
    kb.temas.forEach(function (t) {
      t.datos.forEach(function (d) {
        var a = plano(d.claves) + ' ' + plano(t.titulo) + ' ' + plano(t.titulo_en), b = plano(d.texto) + ' ' + plano(d.id), s = 0;
        ws.forEach(function (w) { var z = w.length > 5 ? w.slice(0, 5) : w; if (a.indexOf(z) >= 0) s += 2; if (b.indexOf(z) >= 0) s += 1; });
        if (!ws.length || s) r.push({ d: d, t: t, s: s });
      });
    });
    return ws.length ? r.sort(function (x, y) { return y.s - x.s; }) : r;
  }
  function esNoche(h) { return h >= 20 || h < 6; }

  g.Nucleo = { FRASE: FRASE, esc: esc, indice: indice, enlace: enlace, refTexto: refTexto, citas: citas, html: html, faltaCierre: faltaCierre, cierreHablado: cierreHablado, buscar: buscar, esNoche: esNoche };
})(typeof window !== 'undefined' ? window : globalThis);
