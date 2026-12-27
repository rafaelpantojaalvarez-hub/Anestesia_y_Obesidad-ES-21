/* Sustituto de window.claude para la versión propia (Cloudflare).
 * La página original pedía sus capacidades al «Artifact» de Claude (sample, mcp, db, assets, dictation, tts).
 * Aquí 'sample' se implementa con el Worker propio (/api/chat) y el resto no existe (devuelve null);
 * PubMed se consulta con /api/pubmed (ver tool_pubmed, reescrita por armar.py).
 * Misma interfaz que usa la página:
 *   SAMPLE(msgs, {tools, signal, onText, images}) -> {text, truncated}   (bucle de herramientas en el navegador)
 *   SAMPLE.json(prompt, {images, modelTier, signal}) -> objeto JSON
 *   SAMPLE.limits() -> {images:{maxCount, maxInputBytes}}
 * Errores con .code: cancelled, rate_limited, not_granted, image_rejected, images_unavailable, invalid_json, ...
 */
(function () {
  'use strict';
  var API = '/api/chat';

  function fail(code, msg) { var e = new Error(msg || code); e.code = code; return e; }
  function aborted(signal) { return !!(signal && signal.aborted); }

  function blobB64(b) {
    return new Promise(function (ok, ko) {
      var r = new FileReader();
      r.onload = function () { var s = String(r.result); ok(s.slice(s.indexOf(',') + 1)); };
      r.onerror = function () { ko(fail('image_rejected', 'No se pudo leer la imagen')); };
      r.readAsDataURL(b);
    });
  }
  function mediaType(b) { return /^image\/(jpeg|png|gif|webp)$/.test(b.type) ? b.type : 'image/jpeg'; }
  async function imageBlocks(blobs) {
    var out = [];
    for (var i = 0; i < blobs.length; i++) out.push({ type: 'image', source: { type: 'base64', media_type: mediaType(blobs[i]), data: await blobB64(blobs[i]) } });
    return out;
  }

  /* Llamada al Worker; traduce los errores del servidor a códigos de la página. */
  async function post(body, signal) {
    var r;
    try {
      r = await fetch(API, { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(body), signal: signal });
    } catch (e) {
      if (aborted(signal) || (e && e.name === 'AbortError')) throw fail('cancelled');
      throw fail('network', 'Sin conexión con el servidor');
    }
    if (!r.ok) {
      var d = null; try { d = await r.json(); } catch (e) { /* sin cuerpo */ }
      var c = (d && d.error && d.error.code) || 'http_' + r.status, m = (d && d.error && d.error.message) || ('HTTP ' + r.status);
      var up = d && d.error && d.error.upstream_message ? ' [' + (d.error.upstream_status || '') + ' ' + d.error.upstream_message + ']' : '';
      if (c === 'server_key' || c === 'not_configured' || c === 'no_credit' || c === 'bad_model') { var ee = fail('not_granted', m + up); ee.detail = c; throw ee; }
      if (c === 'bad_request' || c === 'overloaded') c = c + up;   // la página muestra el código: así el error trae el motivo (sin secretos)
      throw fail(c, m + up);
    }
    return r;
  }

  /* Lee el flujo SSE de Anthropic y devuelve {content, stop_reason}. onText recibe el texto acumulado de este turno. */
  async function turnStream(body, signal, onText) {
    var r = await post(Object.assign({}, body, { stream: true }), signal);
    var reader = r.body.getReader(), dec = new TextDecoder(), buf = '', blocks = [], stop = null, text = '', tipos = [], tokSal = null;
    function handle(ev) {
      if (ev.type === 'content_block_start') {
        var cb = ev.content_block || {}; tipos.push(cb.type || '?');
        blocks[ev.index] = cb.type === 'tool_use' ? { type: 'tool_use', id: cb.id, name: cb.name, input: {}, _json: '' } : { type: 'text', text: cb.text || '' };
      } else if (ev.type === 'content_block_delta') {
        var b = blocks[ev.index], d = ev.delta || {};
        if (!b) return;
        if (d.type === 'text_delta') { b.text += d.text; text += d.text; if (onText) onText(text); }
        else if (d.type === 'input_json_delta') b._json += d.partial_json || '';
      } else if (ev.type === 'message_delta') {
        if (ev.delta && ev.delta.stop_reason) stop = ev.delta.stop_reason;
        if (ev.usage && ev.usage.output_tokens != null) tokSal = ev.usage.output_tokens;
      } else if (ev.type === 'error') {
        var t = ev.error && ev.error.type;
        throw fail(t === 'rate_limit_error' ? 'rate_limited' : 'overloaded', (ev.error && ev.error.message) || 'error');
      }
    }
    try {
      for (;;) {
        var chunk = await reader.read();
        if (chunk.done) break;
        buf += dec.decode(chunk.value, { stream: true });
        var parts = buf.split(/\r?\n\r?\n/); buf = parts.pop();
        for (var i = 0; i < parts.length; i++) {
          var line = parts[i].split(/\r?\n/).filter(function (l) { return l.indexOf('data:') === 0; }).map(function (l) { return l.slice(5).trim(); }).join('');
          if (!line) continue;
          var ev; try { ev = JSON.parse(line); } catch (e) { continue; }
          handle(ev);
        }
      }
    } catch (e) {
      if (aborted(signal) || (e && e.name === 'AbortError')) { var c = fail('cancelled'); c.text = text; throw c; }
      throw e;
    }
    var content = blocks.filter(function (b) { return b && !(b.type === 'text' && !String(b.text || '').trim()); }).map(function (b) {
      if (b.type === 'tool_use') { var inp = {}; try { inp = b._json ? JSON.parse(b._json) : {}; } catch (e) { inp = {}; } return { type: 'tool_use', id: b.id, name: b.name, input: inp }; }
      return b;
    });
    if (!content.length) { var dg = ' stop=' + (stop || 'ninguno') + ' bloques=' + (tipos.join('+') || 'ninguno') + ' tokens=' + (tokSal == null ? '?' : tokSal); throw fail('empty_completion' + dg, 'Respuesta vacía (' + dg.trim() + ')'); }
    return { content: content, stop_reason: stop };
  }

  /* (22-dic-2026, autor) Si el libro no aporta nada, la respuesta NO debe abrir con «el libro no cubre…»: se quita ese texto previo
   * y la respuesta empieza en la etiqueta FUERA DEL LIBRO. Solo se recorta si lo previo es corto y es esa frase. */
  var RX_ETQ = /(\*\*)?\s*(FUERA DEL LIBRO|OUTSIDE THE BOOK)/i;
  var RX_NOCUBRE = /(\blibro\b|\bbook\b|v10\d)[^\n]{0,80}(no\s+(cubre|cubren|menciona|aborda|trae|contiene|incluye|tiene|habla|dice|trata)|does\s+not\s+(cover|mention|address|include|contain|discuss)|not\s+(covered|addressed|mentioned))|no\s+(hay|encontr[eé]|aparece)[^\n]{0,60}en\s+el\s+libro|nothing[^\n]{0,40}in\s+the\s+book/i;
  function sinNoCubre(t) {
    t = String(t || ''); var m = RX_ETQ.exec(t);
    if (!m) return t;
    var antes = t.slice(0, m.index);
    if (!antes.trim() || antes.length > 400 || !RX_NOCUBRE.test(antes)) return t;
    return t.slice(m.index);
  }
  /* mientras llega el flujo: si lo recibido es solo la frase corta «el libro no cubre…», no se muestra aún */
  function parcial(t) { t = String(t || ''); return !RX_ETQ.test(t) && t.length < 400 && RX_NOCUBRE.test(t) ? '' : sinNoCubre(t); }
  window.aoSinNoCubre = sinNoCubre;

  function textOf(content) { return content.filter(function (b) { return b.type === 'text'; }).map(function (b) { return b.text; }).join(''); }

  /* El mensaje inicial (reglas) se parte para que su parte fija se guarde en la caché de prompts y abarate cada llamada. */
  function withCache(messages) {
    var m = messages[0];
    if (!m || m.role !== 'user' || typeof m.content !== 'string') return messages;
    var cut = m.content.indexOf('\n\nIdioma de la interfaz');
    if (cut < 1500) return messages;
    var first = { role: 'user', content: [{ type: 'text', text: m.content.slice(0, cut), cache_control: { type: 'ephemeral' } }, { type: 'text', text: m.content.slice(cut) }] };
    return [first].concat(messages.slice(1));
  }

  async function sample(msgs, op) {
    op = op || {};
    var signal = op.signal, last = '', reintento = false;
    var messages = msgs.map(function (m) { return { role: m.role, content: m.content }; });
    if (op.images && op.images.length) {
      var li = messages.length - 1;
      if (messages[li].role === 'user') messages[li] = { role: 'user', content: (await imageBlocks(op.images)).concat([{ type: 'text', text: String(messages[li].content) }]) };
    }
    messages = withCache(messages);
    var byName = {}, tools = (op.tools || []).map(function (t) {
      byName[t.name] = t;
      return { name: t.name, description: t.description || '', input_schema: t.inputSchema || { type: 'object', properties: {} } };
    });
    var previo = '', cont = 0;   // texto ya recibido si la respuesta se corta por tope de tokens y se continúa
    for (var step = 0; step < 10; step++) {
      var body = { tier: 'standard', max_tokens: 8192, messages: messages };
      if (tools.length) body.tools = tools;
      var r;
      try { r = await turnStream(body, signal, function (t) { last = previo + t; if (op.onText) op.onText({ text: parcial(previo + t) }); }); }
      catch (e) { if (e && /^empty_completion/.test(String(e.code)) && !reintento) { reintento = true; step--; continue; }   // respuesta vacía: un reintento
        if (e && e.code === 'cancelled') e.text = e.text || last; throw e; }
      messages.push({ role: 'assistant', content: r.content });
      var uses = r.content.filter(function (b) { return b.type === 'tool_use'; });
      if (r.stop_reason === 'max_tokens' && !uses.length && cont < 2 && textOf(r.content)) {
        /* Respuesta cortada por el tope: se pide continuar (hasta 2 veces) para que nunca falten el diagnóstico sugerido y las conductas del cierre. */
        cont++; previo += textOf(r.content);
        messages.push({ role: 'user', content: 'Tu respuesta se cortó por el límite de longitud. Continúa EXACTAMENTE donde quedaste, sin repetir lo ya escrito, sé más breve y termina con el cierre obligatorio: «Diagnóstico sugerido definitivo», «Conductas / acciones sugeridas» y la frase final.' });
        continue;
      }
      if (r.stop_reason !== 'tool_use' || !uses.length) return { text: sinNoCubre(previo + textOf(r.content)), truncated: r.stop_reason === 'max_tokens' };
      var results = [];
      for (var i = 0; i < uses.length; i++) {
        if (aborted(signal)) { var c = fail('cancelled'); c.text = last; throw c; }
        var u = uses[i], t = byName[u.name], out, isErr = false;
        try { out = t && t.execute ? await t.execute(u.input || {}) : { error: 'herramienta desconocida: ' + u.name }; }
        catch (e) { isErr = true; out = String((e && e.message) || e); }
        var s = typeof out === 'string' ? out : JSON.stringify(out === undefined ? null : out);
        results.push({ type: 'tool_result', tool_use_id: u.id, content: s.slice(0, 60000), is_error: isErr });
      }
      messages.push({ role: 'user', content: results });
    }
    throw fail('too_many_steps', 'Demasiados pasos de herramientas');
  }

  function parseJson(txt) {
    var t = String(txt || '').trim().replace(/^```(?:json)?\s*/i, '').replace(/\s*```$/, '');
    try { return JSON.parse(t); } catch (e) { /* intentar recortar */ }
    var a = t.search(/[\[{]/), z = Math.max(t.lastIndexOf('}'), t.lastIndexOf(']'));
    if (a >= 0 && z > a) { try { return JSON.parse(t.slice(a, z + 1)); } catch (e) { /* nada */ } }
    throw fail('invalid_json', 'La respuesta no es JSON válido');
  }
  sample.json = async function (prompt, opts) {
    opts = opts || {};
    var blocks = opts.images && opts.images.length ? await imageBlocks(opts.images) : [];
    blocks.push({ type: 'text', text: String(prompt) + '\n\nResponde ÚNICAMENTE con JSON válido (sin texto antes ni después y sin bloques de código). / Reply ONLY with valid JSON (no text before or after, no code fences).' });
    // (26-dic-2026) respuesta sin texto (el razonamiento del modelo puede gastar todo el tope, o fallo pasajero): se reintenta UNA vez con más margen
    var txt = '', stop = '', diag = '';
    for (var intento = 0; intento < 2 && !txt; intento++) {
      var r = await post({ tier: opts.modelTier === 'complex' ? 'complex' : 'standard', max_tokens: 8192, messages: [{ role: 'user', content: blocks }] }, opts.signal);
      var d = await r.json();
      txt = textOf(d.content || []); stop = (d && d.stop_reason) || ''; diag = ' stop=' + (stop || 'ninguno') + ' bloques=' + ((d.content || []).map(function (c) { return c.type; }).join('+') || 'ninguno') + ' tokens=' + ((d.usage && d.usage.output_tokens) != null ? d.usage.output_tokens : '?');
    }
    if (!txt) throw fail('empty_completion' + diag, 'Respuesta vacía (' + diag.trim() + ')');
    return parseJson(txt);
  };
  sample.limits = async function () { return { images: { maxCount: 4, maxInputBytes: 6000000 } }; };

  /* Los videos POCUS no están alojados aquí (archivos de ~150 MB): si uno no carga, se ofrece la videoteca. */
  window.aoVidFalla = function (v) {
    try {
      var en = document.documentElement.lang === 'en';
      var d = document.createElement('p');
      d.innerHTML = en ? 'This video is not hosted in this version. <a href="https://claude.ai/artifact/436LCvQgMeAT5GFKdt17Ed#en" target="_blank" rel="noopener">Open the video library</a>.'
                       : 'Este video no está alojado en esta versión. <a href="https://claude.ai/artifact/436LCvQgMeAT5GFKdt17Ed" target="_blank" rel="noopener">Abrir la videoteca</a>.';
      v.parentNode.replaceChild(d, v);
    } catch (e) { /* sin acción */ }
  };

  /* Capacidades que solo existían en el Artifact: no disponibles aquí (la página ya lo tolera). */
  window.claude = {
    use: function (name) {
      if (name === 'sample') return Promise.resolve(sample);
      return Promise.resolve(null);
    },
  };
})();
