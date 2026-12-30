/* Conversación con /api/chat: lee el flujo, ejecuta las herramientas y completa respuestas cortadas. */
(function (g) {
  'use strict';
  function falla(code, msg) { var e = new Error(msg || code); e.code = code; return e; }
  async function post(messages, idioma, signal) {
    var r;
    try { r = await fetch('/api/chat', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ messages: messages, idioma: idioma, calculadoras: !!g.CalcPlastica }), signal: signal }); }
    catch (e) { throw signal && signal.aborted ? falla('cancelled') : falla('network'); }
    if (!r.ok) { var d = null; try { d = await r.json(); } catch (e) { /* sin cuerpo */ } throw falla((d && d.error && d.error.code) || 'http_' + r.status, d && d.error && d.error.message); }
    return r;
  }
  async function turno(messages, o, previo) {
    var r = await post(messages, o.idioma, o.signal), rd = r.body.getReader(), dec = new TextDecoder(), buf = '', bl = [], stop = null, txt = '';
    function ev(e) {
      if (e.type === 'content_block_start') { var c = e.content_block || {}; bl[e.index] = c.type === 'tool_use' ? { type: 'tool_use', id: c.id, name: c.name, _j: '' } : c.type === 'text' ? { type: 'text', text: c.text || '' } : null; }
      else if (e.type === 'content_block_delta') {
        var b = bl[e.index], d = e.delta || {}; if (!b) return;
        if (d.type === 'text_delta') { b.text += d.text; txt += d.text; if (o.onText) o.onText(previo + txt); }
        else if (d.type === 'input_json_delta') b._j += d.partial_json || '';
      } else if (e.type === 'message_delta') { if (e.delta && e.delta.stop_reason) stop = e.delta.stop_reason; }
      else if (e.type === 'error') throw falla(e.error && e.error.type === 'rate_limit_error' ? 'rate_limited' : 'overloaded');
    }
    try {
      for (;;) {
        var c = await rd.read(); if (c.done) break;
        buf += dec.decode(c.value, { stream: true });
        var ps = buf.split(/\r?\n\r?\n/); buf = ps.pop();
        ps.forEach(function (p) {
          var l = p.split(/\r?\n/).filter(function (x) { return x.indexOf('data:') === 0; }).map(function (x) { return x.slice(5).trim(); }).join('');
          if (!l) return; var j; try { j = JSON.parse(l); } catch (e) { return; } ev(j);
        });
      }
    } catch (e) { if (o.signal && o.signal.aborted) throw falla('cancelled'); if (e.code) throw e; throw falla('network'); }
    if (!stop) throw falla('incomplete');   // la conexión se cortó: no se muestra una respuesta a medias como si fuera completa
    var cont = bl.filter(function (b) { return b && (b.type !== 'text' || b.text.trim()); }).map(function (b) {
      if (b.type !== 'tool_use') return b;
      var i = {}; try { i = b._j ? JSON.parse(b._j) : {}; } catch (e) { /* entrada ilegible */ } return { type: 'tool_use', id: b.id, name: b.name, input: i };
    });
    if (stop === 'refusal') throw falla('refusal');
    if (!cont.length) throw falla('empty');
    return { cont: cont, stop: stop, txt: txt };
  }
  async function pubmed(i, o, vistos) {
    var q = String(i.consulta || '').trim(); if (!q) return { error: 'falta la consulta' };
    if (o.onEstado) o.onEstado('pubmed');
    var r = await fetch('/api/pubmed?q=' + encodeURIComponent(q) + '&from=' + (parseInt(i.desde, 10) || 2022) + (i.fuente ? '&fuente=' + encodeURIComponent(i.fuente) : ''), { signal: o.signal }), d = await r.json();
    if (!r.ok) return { error: (d.error && d.error.message) || 'PubMed no disponible' };
    (d.articulos || []).forEach(function (a) { vistos[a.pmid] = a; });
    return d;
  }
  async function busca(ruta, estado, i, o) {
    var q = String(i.consulta || '').trim(); if (!q) return { error: 'falta la consulta' };
    if (o.onEstado) o.onEstado(estado);
    var r = await fetch(ruta + '?q=' + encodeURIComponent(q), { signal: o.signal }), d = await r.json();
    return r.ok ? d : { error: (d.error && d.error.message) || 'no disponible' };
  }
  var HACE = {
    buscar_pubmed: pubmed,
    buscar_ensayos: async function (i, o) { var d = await busca('/api/ensayos', 'ensayos', i, o); (d.ensayos || []).forEach(function (e) { o.vistos[e.nct] = e; }); return d; },
    buscar_memoria: function (i, o) { return busca('/api/memoria', 'memoria', i, o); },
    mostrar_imagen: async function (i, o) {
      var d = await busca('/api/imagen-web', 'fotos', i, o); if (d.error) return d;
      if (!d.imagenes.length) return { mostradas: 0, nota: 'No hubo fotos con licencia libre para esa búsqueda.' };
      o.onExtra({ tipo: 'fotos', fotos: d.imagenes }); return { mostradas: d.imagenes.length, titulos: d.imagenes.map(function (x) { return x.titulo; }), nota: 'La página ya las muestra. No has visto las fotos: no describas lo que contienen.' };
    },
    calcular: function (i, o) { if (!g.CalcPlastica) return { error: 'las calculadoras no están en esta versión' }; try { var r = g.PanelCalculadoras.calcula(i.calculadora, i.datos, o.idioma); o.onExtra({ tipo: 'calculo', calculo: r }); return r; } catch (e) { return { error: e.message }; } },
  };
  /* o: {idioma, signal, onText, onEstado, onExtra, vistos, imagenes}. Devuelve {texto, mensajes}. Las imágenes van solo en la pregunta en curso, no en el historial. */
  async function consultar(historial, pregunta, o) {
    var ms = historial.concat([{ role: 'user', content: o.imagenes && o.imagenes.length ? o.imagenes.concat([{ type: 'text', text: pregunta }]) : pregunta }]), previo = '', cortes = 0, cierre = false, vacia = false;
    for (var paso = 0; paso < 10; paso++) {
      var t;
      try { t = await turno(ms, o, previo); } catch (e) { if (e.code === 'empty' && !vacia) { vacia = true; continue; } throw e; }
      ms = ms.concat([{ role: 'assistant', content: t.cont }]);
      var usos = t.cont.filter(function (b) { return b.type === 'tool_use'; });
      if (t.stop === 'tool_use' && usos.length) {
        var res = [];
        for (var k = 0; k < usos.length; k++) {
          var s, mal = false;
          try { s = Object.hasOwn(HACE, usos[k].name) ? await HACE[usos[k].name](usos[k].input, o, o.vistos) : { error: 'herramienta desconocida' }; mal = !!s.error; }
          catch (e) { if (o.signal && o.signal.aborted) throw falla('cancelled'); s = { error: 'el servicio no respondió' }; mal = true; }
          res.push({ type: 'tool_result', tool_use_id: usos[k].id, content: JSON.stringify(s).slice(0, 60000), is_error: mal });
        }
        ms = ms.concat([{ role: 'user', content: res }]);
        continue;
      }
      previo += t.txt;
      if (t.stop === 'max_tokens' && !usos.length && cortes < 2) { cortes++; ms = ms.concat([{ role: 'user', content: 'Tu respuesta se cortó. Continúa exactamente donde quedaste, sin repetir, sé más breve y termina con el cierre obligatorio.' }]); continue; }
      if (t.stop === 'max_tokens') throw falla('incomplete');
      if (g.Nucleo.faltaCierre(previo).length && !cierre) { cierre = true; previo += '\n\n'; ms = ms.concat([{ role: 'user', content: 'Faltó el cierre obligatorio. Escribe solo las dos secciones finales, sin repetir lo anterior.' }]); continue; }
      ms[historial.length] = { role: 'user', content: pregunta };
      return { texto: previo, mensajes: ms };
    }
    throw falla('incomplete');
  }
  /* o: {imagenes, tipo, video, pregunta, idioma, signal, onAvance(hechas, total)}. Devuelve el informe que arma el servidor. */
  async function analizar(o) {
    var r;
    try { r = await fetch('/api/analizar', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ imagenes: o.imagenes, tipo: o.tipo, video: !!o.video, pregunta: o.pregunta, idioma: o.idioma }), signal: o.signal }); }
    catch (e) { throw falla(o.signal.aborted ? 'cancelled' : 'network'); }
    if (!r.ok) { var d = null; try { d = await r.json(); } catch (e) { /* sin cuerpo */ } throw falla((d && d.error && d.error.code) || 'http_' + r.status); }
    var rd = r.body.getReader(), dec = new TextDecoder(), buf = '', fin = null;
    function linea(l) { if (!l.trim()) return; var j = JSON.parse(l); if (j.total) o.onAvance(j.hechas, j.total); else fin = j; }
    try { for (;;) { var c = await rd.read(); if (c.done) break; buf += dec.decode(c.value, { stream: true }); var ls = buf.split('\n'); buf = ls.pop(); ls.forEach(linea); } linea(buf); }
    catch (e) { throw falla(o.signal.aborted ? 'cancelled' : 'network'); }
    if (!fin) throw falla('incomplete'); if (fin.error) throw falla(fin.error.code); return fin.informe;
  }
  g.ChatIA = { consultar: consultar, analizar: analizar };
})(window);
