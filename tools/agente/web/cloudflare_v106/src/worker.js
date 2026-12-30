/* Worker de «AI Anesthesia & Obesity» (libro v106)
 * - Sirve la página (carpeta dist/) y expone solo tres rutas:
 *     POST /api/chat    -> proxy a la API de Anthropic (la clave vive solo aquí, como secreto)
 *     GET  /api/pubmed  -> búsqueda en PubMed (E-utilities del NCBI)
 *     GET  /api/ensayos -> ensayos clínicos registrados en ClinicalTrials.gov (solo lectura)
 *     GET  /api/imagen-web -> imágenes con licencia libre de Wikimedia Commons (para mostrarlas arriba del chat)
 *     GET  /api/health  -> estado (no revela la clave)
 * - Límites por IP (minuto y día) y tope global diario, con un Durable Object.
 * - CORS restringido: solo el mismo sitio y los orígenes de ALLOWED_ORIGINS.
 * No hay login ni cobro (fase posterior).
 */

import { MANUAL_VERSION, MANUAL_TEXTO, FUNCIONES, CARACTERISTICAS } from './manual.js';
import { evaluarGuardado, preguntaOriginal, tieneDatosPaciente, hallazgoPaciente, limpiarAnalisis, pmidsDe } from './memoria.js';
export { Memoria } from './memoria.js';

const ANTHROPIC_VERSION = '2023-06-01';
/* La clave pegada desde WhatsApp/notas puede traer espacios, saltos de línea o comillas: se limpian. */
export function cleanKey(k) { return String(k || '').replace(/[\s"'“”‘’]/g, ''); }
const ALLOWED_BLOCKS = new Set(['text', 'image', 'tool_use', 'tool_result']);
const ALLOWED_MEDIA = new Set(['image/jpeg', 'image/png', 'image/gif', 'image/webp']);

function num(v, d) { const n = Number(v); return Number.isFinite(n) && n > 0 ? n : d; }

export function config(env) {
  return {
    modelChat: env.MODEL_CHAT || 'claude-sonnet-5-5',
    modelComplex: env.MODEL_COMPLEX || env.MODEL_CHAT || 'claude-sonnet-5-5',
    maxTokens: num(env.MAX_OUTPUT_TOKENS, 8192),
    maxBody: num(env.MAX_BODY_BYTES, 14 * 1024 * 1024),
    perMinute: num(env.LIMIT_PER_MINUTE, 30),
    perDay: num(env.LIMIT_PER_DAY, 300),
    globalDay: num(env.LIMIT_GLOBAL_DAY, 1500),
    allowed: String(env.ALLOWED_ORIGINS || '').split(',').map(s => s.trim()).filter(Boolean),
    apiUrl: env.ANTHROPIC_API_URL || 'https://api.anthropic.com/v1/messages',
    eutils: env.EUTILS_URL || 'https://eutils.ncbi.nlm.nih.gov/entrez/eutils',
    ctgov: env.CTGOV_URL || 'https://clinicaltrials.gov/api/v2',
    ncbiEspera: Number(env.NCBI_ESPERA_MS) >= 0 && env.NCBI_ESPERA_MS !== undefined ? Number(env.NCBI_ESPERA_MS) : 700,
    commons: env.COMMONS_URL || 'https://commons.wikimedia.org/w/api.php',
    memOn: String(env.MEMORIA_ACTIVA || '1') !== '0' && !!env.MEMORIA,
    memMax: num(env.MEM_MAX_ENTRADAS, 800),
    memUmbral: num(env.MEM_UMBRAL, 0.55),
    memWritesIp: num(env.MEM_ESCRITURAS_IP_DIA, 10),
    memWritesGlobal: num(env.MEM_ESCRITURAS_GLOBAL_DIA, 60),
    memAdmin: String(env.MEMORIA_ADMIN || ''),
    sttPerMin: num(env.STT_POR_MINUTO, 60),
    sttPerDay: num(env.STT_POR_DIA, 3000),
    sttGlobalDay: num(env.STT_GLOBAL_DIA, 20000),
    sttMaxBytes: num(env.STT_MAX_BYTES, 1500000),
    memAutorDosis: String(env.MEM_AUTOR_DOSIS || '0') === '1',   // el botón del autor puede guardar respuestas con dosis
  };
}

/* ---------- utilidades de respuesta ---------- */
function cors(request, cfg) {
  const o = request.headers.get('Origin');
  const h = { 'Vary': 'Origin' };
  if (o && originOk(request, cfg)) {
    h['Access-Control-Allow-Origin'] = o;
    h['Access-Control-Allow-Methods'] = 'GET, POST, OPTIONS';
    h['Access-Control-Allow-Headers'] = 'Content-Type';
    h['Access-Control-Max-Age'] = '86400';
  }
  return h;
}
export function originOk(request, cfg) {
  const o = request.headers.get('Origin');
  if (!o) return true; // misma página (el navegador no lo envía en GET del mismo sitio) o herramientas locales
  try { if (new URL(o).host === new URL(request.url).host) return true; } catch (e) { return false; }
  return cfg.allowed.includes(o);
}
function json(request, cfg, status, obj, extra) {
  return new Response(JSON.stringify(obj), { status, headers: Object.assign({ 'Content-Type': 'application/json; charset=utf-8', 'Cache-Control': 'no-store' }, cors(request, cfg), extra || {}) });
}
function fail(request, cfg, status, code, message, extra, detail) {
  return json(request, cfg, status, { error: Object.assign({ code, message }, detail || {}) }, extra);
}

/* ---------- límites (Durable Object con ventanas fijas) ---------- */
export class Limiter {
  constructor(state) { this.state = state; }
  async fetch(request) {
    const { windows } = await request.json();
    const now = Math.floor(Date.now() / 1000);
    const data = (await this.state.storage.get('w')) || {};
    let ok = true, retry = 0;
    for (const w of windows) {
      const slot = Math.floor(now / w.seconds), cur = data[w.name];
      const count = cur && cur.slot === slot ? cur.count : 0;
      if (count >= w.limit) { ok = false; retry = Math.max(retry, (slot + 1) * w.seconds - now); }
    }
    if (ok) {
      for (const w of windows) {
        const slot = Math.floor(now / w.seconds), cur = data[w.name];
        data[w.name] = { slot, count: (cur && cur.slot === slot ? cur.count : 0) + 1 };
      }
      await this.state.storage.put('w', data);
    }
    return new Response(JSON.stringify({ ok, retry }), { headers: { 'Content-Type': 'application/json' } });
  }
}
async function sha(s) {
  const b = await crypto.subtle.digest('SHA-256', new TextEncoder().encode(s));
  return Array.from(new Uint8Array(b)).slice(0, 12).map(x => x.toString(16).padStart(2, '0')).join('');
}
async function ask(env, name, windows) {
  const stub = env.LIMITER.get(env.LIMITER.idFromName(name));
  const r = await stub.fetch('https://limiter/', { method: 'POST', body: JSON.stringify({ windows }) });
  return r.json();
}
/* Devuelve null si pasa, o {scope, retry} si excede. Sin binding LIMITER (p. ej. pruebas) no limita. */
export async function checkLimits(request, env, cfg) {
  if (!env.LIMITER) return null;
  const ip = request.headers.get('CF-Connecting-IP') || 'sin-ip';
  const day = new Date().toISOString().slice(0, 10);
  const mine = await ask(env, 'ip:' + await sha(ip), [
    { name: 'm', seconds: 60, limit: cfg.perMinute },
    { name: 'd' + day, seconds: 86400, limit: cfg.perDay }]);
  if (!mine.ok) return { scope: 'ip', retry: mine.retry };
  const glob = await ask(env, 'global', [{ name: 'g' + day, seconds: 86400, limit: cfg.globalDay }]);
  if (!glob.ok) return { scope: 'global', retry: glob.retry };
  return null;
}

/* ---------- validación del cuerpo de /api/chat ---------- */
export function sanitizeChat(body, cfg) {
  if (!body || typeof body !== 'object') throw new Error('cuerpo no válido');
  const msgs = body.messages;
  if (!Array.isArray(msgs) || !msgs.length || msgs.length > 60) throw new Error('messages no válido');
  const out = { messages: [] };
  for (const m of msgs) {
    if (!m || (m.role !== 'user' && m.role !== 'assistant')) throw new Error('rol no válido');
    if (typeof m.content === 'string') { out.messages.push({ role: m.role, content: m.content.trim() ? m.content : '(sin texto)' }); continue; }
    if (!Array.isArray(m.content) || m.content.length > 40) throw new Error('contenido no válido');
    const blocks = m.content.filter(b => !(b && b.type === 'text' && !String(b.text || '').trim())).map(b => {
      if (!b || !ALLOWED_BLOCKS.has(b.type)) throw new Error('bloque no permitido');
      if (b.type === 'image') {
        const s = b.source;
        if (!s || s.type !== 'base64' || !ALLOWED_MEDIA.has(s.media_type) || typeof s.data !== 'string') throw new Error('imagen no válida');
        return { type: 'image', source: { type: 'base64', media_type: s.media_type, data: s.data } };
      }
      if (b.type === 'text') { const t = { type: 'text', text: String(b.text || '') }; if (b.cache_control) t.cache_control = { type: 'ephemeral' }; return t; }
      if (b.type === 'tool_use') return { type: 'tool_use', id: String(b.id), name: String(b.name), input: b.input && typeof b.input === 'object' ? b.input : {} };
      return { type: 'tool_result', tool_use_id: String(b.tool_use_id), content: typeof b.content === 'string' ? b.content : JSON.stringify(b.content || ''), is_error: !!b.is_error };
    });
    if (!blocks.length) blocks.push({ type: 'text', text: '(sin texto)' });   // Anthropic rechaza bloques de texto vacíos
    out.messages.push({ role: m.role, content: blocks });
  }
  if (body.system != null) { if (typeof body.system !== 'string' || body.system.length > 40000) throw new Error('system no válido'); out.system = body.system; }
  out.system = (out.system ? out.system + '\n\n' : '') + MANUAL_TEXTO;   // módulo «manual»: reglas permanentes del autor en cada consulta
  if (body.tools != null) {
    if (!Array.isArray(body.tools) || body.tools.length > 16) throw new Error('tools no válido');
    out.tools = body.tools.map(t => ({ name: String(t.name).slice(0, 64), description: String(t.description || '').slice(0, 4000), input_schema: t.input_schema && typeof t.input_schema === 'object' ? t.input_schema : { type: 'object', properties: {} } }));
  }
  out.model = body.tier === 'complex' ? cfg.modelComplex : cfg.modelChat;   // el cliente NO elige el modelo
  out.max_tokens = Math.min(num(body.max_tokens, 2048), cfg.maxTokens);
  if (typeof body.temperature === 'number' && body.temperature >= 0 && body.temperature <= 1) out.temperature = body.temperature;
  if (body.stream) out.stream = true;
  return out;
}

function mapUpstream(status, text) {
  let msg = '', typ = '';
  try { const e = JSON.parse(text).error || {}; msg = String(e.message || ''); typ = String(e.type || ''); } catch (e) { msg = String(text || '').slice(0, 200); }
  msg = msg.replace(/sk-ant-[A-Za-z0-9_-]+/g, '[clave]').slice(0, 300);   // nunca devolver la clave
  const detail = { upstream_status: status, upstream_type: typ, upstream_message: msg };
  const o = (st, code, message) => Object.assign({ status: st, code, message }, detail);
  if (status === 401 || status === 403) return o(502, 'server_key', 'La clave de la IA del servidor no es válida o no tiene permiso. / The server AI key is invalid.');
  if (status === 429) return o(429, 'rate_limited', 'El servicio de IA está saturado o llegó a su límite. Espere un momento. / The AI service is busy or at its limit. Wait a moment.');
  if (status === 400 && /image/i.test(msg)) return o(400, 'image_rejected', 'La imagen fue rechazada (formato o tamaño). / The image was rejected.');
  if (status === 400 && /credit|balance/i.test(msg)) return o(502, 'no_credit', 'El servicio de IA no tiene saldo disponible. / The AI service has no credit left.');
  if (status === 413) return o(413, 'too_large', 'La solicitud es demasiado grande. / The request is too large.');
  if (status === 404 && /model/i.test(msg)) return o(502, 'bad_model', 'El modelo configurado no existe o no está disponible para esta clave. / The configured model is not available for this key.');
  if (status >= 500) return o(502, 'overloaded', 'El servicio de IA no responde en este momento. Intente de nuevo. / The AI service is not responding. Try again.');
  return o(400, 'bad_request', 'La IA rechazó la consulta. / The AI rejected the query.');
}

async function handleChat(request, env, cfg, ctx) {
  if (request.method !== 'POST') return fail(request, cfg, 405, 'method', 'Método no permitido');
  if (!cleanKey(env.ANTHROPIC_API_KEY)) return fail(request, cfg, 500, 'not_configured', 'Falta configurar la clave de la IA en el servidor (secreto ANTHROPIC_API_KEY). / The AI key is not configured.');
  const len = Number(request.headers.get('Content-Length') || 0);
  if (len > cfg.maxBody) return fail(request, cfg, 413, 'too_large', 'La solicitud es demasiado grande.');
  const raw = await request.text();
  if (raw.length > cfg.maxBody) return fail(request, cfg, 413, 'too_large', 'La solicitud es demasiado grande.');
  let body;
  try { body = sanitizeChat(JSON.parse(raw), cfg); } catch (e) { return fail(request, cfg, 400, 'bad_request', 'Solicitud no válida: ' + e.message); }
  const lim = await checkLimits(request, env, cfg);
  if (lim) return fail(request, cfg, 429, 'rate_limited', lim.scope === 'global'
    ? 'Se alcanzó el límite diario de uso de la herramienta. Vuelva a intentarlo mañana. / The tool reached its daily usage limit. Try again tomorrow.'
    : 'Demasiadas consultas desde este dispositivo. Espere un momento. / Too many queries from this device. Please wait.', { 'Retry-After': String(lim.retry) });
  let up;
  try {
    up = await fetch(cfg.apiUrl, { method: 'POST', headers: { 'Content-Type': 'application/json', 'x-api-key': cleanKey(env.ANTHROPIC_API_KEY), 'anthropic-version': ANTHROPIC_VERSION }, body: JSON.stringify(body) });
  } catch (e) { return fail(request, cfg, 502, 'overloaded', 'No se pudo contactar el servicio de IA. / Could not reach the AI service.'); }
  if (!up.ok) { const m = mapUpstream(up.status, await up.text()); return fail(request, cfg, m.status, m.code, m.message, null, { upstream_status: m.upstream_status, upstream_type: m.upstream_type, upstream_message: m.upstream_message }); }
  const h = Object.assign({ 'Content-Type': up.headers.get('Content-Type') || 'application/json', 'Cache-Control': 'no-store' }, cors(request, cfg));
  let cuerpo = up.body;
  if (cfg.memOn && body.stream && up.body) {   // memoria de consultas: se observa la respuesta real; el cliente recibe el flujo sin cambios
    const [paraCliente, paraMemoria] = up.body.tee();
    cuerpo = paraCliente;
    const tarea = guardarDesdeFlujo(paraMemoria, body, request, env, cfg).catch(() => {});
    if (ctx && ctx.waitUntil) ctx.waitUntil(tarea); else await tarea;
  }
  return new Response(cuerpo, { status: 200, headers: h });
}

/* ---------- memoria de consultas (ver memoria.js) ---------- */
function memoria(env) { return env.MEMORIA.get(env.MEMORIA.idFromName('principal')); }
async function memOp(env, op, args) {
  const r = await memoria(env).fetch('https://memoria/', { method: 'POST', body: JSON.stringify({ op, args }) });
  return r.json();
}
/* Lee el flujo SSE de Anthropic (copia), reconstruye el texto final y, si procede, lo guarda. Nunca afecta la respuesta al usuario. */
async function guardarDesdeFlujo(stream, body, request, env, cfg) {
  const reader = stream.getReader(), dec = new TextDecoder(); let buf = '', texto = '', stop = null;
  for (;;) {
    const { done, value } = await reader.read(); if (done) break;
    buf += dec.decode(value, { stream: true });
    const partes = buf.split(/\r?\n\r?\n/); buf = partes.pop();
    for (const p of partes) {
      const l = p.split(/\r?\n/).filter(x => x.startsWith('data:')).map(x => x.slice(5).trim()).join(''); if (!l) continue;
      let ev; try { ev = JSON.parse(l); } catch (e) { continue; }
      if (ev.type === 'content_block_delta' && ev.delta && ev.delta.type === 'text_delta') texto += ev.delta.text;
      else if (ev.type === 'message_delta' && ev.delta && ev.delta.stop_reason) stop = ev.delta.stop_reason;
    }
  }
  if (stop !== 'end_turn') return { guardada: false, motivo: 'turno intermedio' };   // solo la respuesta final
  // Candidata para el botón del autor (filtros duros siempre; el de «pregunta de dosis» no aplica). La guarda el servidor, no el cliente.
  const ca = evaluarGuardado(body, texto, { autor: true, permitirDosis: cfg.memAutorDosis });
  if (ca.ok) await memOp(env, 'pendiente', { entrada: ca.entrada }).catch(() => {});
  const ev = evaluarGuardado(body, texto);
  const nota = (codigo) => { if (codigo !== 'NO_CHAT') return memOp(env, 'intento', { q: preguntaOriginal(body.messages || []), codigo }).catch(() => {}); };
  if (!ev.ok) { await nota(ca.ok ? ev.codigo : ca.codigo); return { guardada: false, motivo: ev.motivo }; }   // si el botón del autor tampoco podrá guardar, se anota SU motivo (p. ej. IMAGEN)
  if (env.LIMITER) {   // tope de escrituras: por dispositivo y global, por día
    const day = new Date().toISOString().slice(0, 10), ip = request.headers.get('CF-Connecting-IP') || 'sin-ip';
    const mine = await ask(env, 'memw:' + await sha(ip), [{ name: 'w' + day, seconds: 86400, limit: cfg.memWritesIp }]);
    if (!mine.ok) { await nota('TOPE_DISPOSITIVO'); return { guardada: false, motivo: 'tope por dispositivo' }; }
    const glob = await ask(env, 'memw:global', [{ name: 'w' + day, seconds: 86400, limit: cfg.memWritesGlobal }]);
    if (!glob.ok) { await nota('TOPE_GLOBAL'); return { guardada: false, motivo: 'tope global del día' }; }
  }
  const g = await memOp(env, 'guardar', { entrada: ev.entrada, max: cfg.memMax });
  if (!g.guardada && /llena/.test(g.motivo || '')) await nota('LLENA');
  return g;
}
async function handleMemoriaBuscar(request, env, cfg) {
  if (request.method !== 'GET') return fail(request, cfg, 405, 'method', 'Método no permitido');
  if (!cfg.memOn) return json(request, cfg, 200, { encontrado: false, activa: false });
  const q = (new URL(request.url).searchParams.get('q') || '').trim().slice(0, 300);
  if (!q) return fail(request, cfg, 400, 'bad_request', 'Falta la consulta (q).');
  const lim = await checkLimits(request, env, cfg);
  if (lim) return fail(request, cfg, 429, 'rate_limited', 'Demasiadas consultas. Espere un momento.', { 'Retry-After': String(lim.retry) });
  const r = await memOp(env, 'buscar', { q, umbral: cfg.memUmbral });
  return json(request, cfg, 200, Object.assign({ activa: true }, r));
}
/* Botón «Agregar a la memoria de la IA»: NO escribe. Solo informa si el servidor ya guardó esa pregunta (el guardado lo hace el Worker tras la respuesta real, con todas las protecciones). */
/* Fármacos consultados y guardados por el autor, para «Otros medicamentos» de la ventana de medicación habitual (lectura pública, sin dosis). */
async function handleMedhabOtros(request, env, cfg) {
  if (request.method !== 'GET') return fail(request, cfg, 405, 'method', 'Método no permitido');
  if (!cfg.memOn) return json(request, cfg, 200, { activa: false, items: [] });
  const lim = await checkLimits(request, env, cfg);
  if (lim) return fail(request, cfg, 429, 'rate_limited', 'Demasiadas consultas. Espere un momento.', { 'Retry-After': String(lim.retry) });
  return json(request, cfg, 200, Object.assign({ activa: true }, await memOp(env, 'medhab_lista', {})));
}
async function handleMemoriaEstado(request, env, cfg) {
  if (request.method !== 'GET') return fail(request, cfg, 405, 'method', 'Método no permitido');
  if (!cfg.memOn) return json(request, cfg, 200, { activa: false, existe: false });
  const q = (new URL(request.url).searchParams.get('q') || '').trim().slice(0, 300);
  if (!q) return fail(request, cfg, 400, 'bad_request', 'Falta la consulta (q).');
  const lim = await checkLimits(request, env, cfg);
  if (lim) return fail(request, cfg, 429, 'rate_limited', 'Demasiadas consultas. Espere un momento.', { 'Retry-After': String(lim.retry) });
  return json(request, cfg, 200, Object.assign({ activa: true }, await memOp(env, 'estado', { q })));
}
/* Botón «➕ Agregar a la memoria de la IA»: SOLO el autor (clave MEMORIA_ADMIN). Pulsarlo = «verifiqué esta respuesta y autorizo guardarla».
   El texto lo pone el servidor (la respuesta real de la IA que quedó anotada), nunca el cliente; el cliente solo dice cuál pregunta. */
/* El autor ALIMENTA la memoria con un artículo/resumen que revisó (solo con su clave MEMORIA_ADMIN). */
async function handleMemoriaAportar(request, env, cfg) {
  if (request.method !== 'POST') return fail(request, cfg, 405, 'method', 'Método no permitido');
  if (!cfg.memOn || cfg.memAdmin.length < 16) return fail(request, cfg, 404, 'not_found', 'Ruta no encontrada');
  const lim = await checkLimits(request, env, cfg);
  if (lim) return fail(request, cfg, 429, 'rate_limited', 'Demasiados intentos.', { 'Retry-After': String(lim.retry) });
  const tok = (request.headers.get('Authorization') || '').replace(/^Bearer\s+/i, '');
  if (await sha('adm:' + tok) !== await sha('adm:' + cfg.memAdmin)) return fail(request, cfg, 401, 'unauthorized', 'Clave de autor incorrecta.');
  let b = {}; try { b = await request.json(); } catch (e) { return fail(request, cfg, 400, 'bad_request', 'Cuerpo no válido.'); }
  const titulo = String(b.titulo || '').trim().slice(0, 300), texto = String(b.texto || '').trim();
  if (titulo.length < 8) return fail(request, cfg, 400, 'bad_request', 'Escriba un título claro (mín. 8 letras): es el tema con el que se encontrará.');
  if (texto.length < 80) return fail(request, cfg, 400, 'bad_request', 'El texto es muy corto (mín. 80 caracteres).');
  if (texto.length > 20000) return fail(request, cfg, 400, 'too_large', 'El texto pasa de 20000 caracteres (' + texto.length + '). Pegue un resumen o divídalo en varios aportes.');
  const pmids = Array.from((String(b.pmids || '') + ' ' + String(b.fuente || '')).matchAll(/PMID\D{0,3}(\d{6,9})/gi)).map(m => m[1]).slice(0, 12);   // solo cifras precedidas de «PMID»
  return json(request, cfg, 200, await memOp(env, 'aportar', { titulo, texto, fuente: String(b.fuente || '').slice(0, 120), pmids, claves: String(b.claves || '').slice(0, 300), max: cfg.memMax }));
}
/* CASOS con imagen/video (solo autor): POST guarda la ficha + fotogramas JPEG (data URL, ≤4, ≤350 KB cada uno); GET ?id=&n= devuelve un fotograma para revisarlo. */
async function adminOk(request, env, cfg) {
  const tok = (request.headers.get('Authorization') || '').replace(/^Bearer\s+/i, '');
  return await sha('adm:' + tok) === await sha('adm:' + cfg.memAdmin);
}
async function handleMemoriaCaso(request, env, cfg) {
  if (!cfg.memOn || cfg.memAdmin.length < 16) return fail(request, cfg, 404, 'not_found', 'Ruta no encontrada');
  const lim = await checkLimits(request, env, cfg);
  if (lim) return fail(request, cfg, 429, 'rate_limited', 'Demasiados intentos.', { 'Retry-After': String(lim.retry) });
  if (!(await adminOk(request, env, cfg))) return fail(request, cfg, 401, 'unauthorized', 'Clave de autor incorrecta.');
  if (request.method === 'GET') {
    const u = new URL(request.url), r = await memOp(env, 'frame', { id: u.searchParams.get('id'), n: u.searchParams.get('n') });
    if (!r.data) return fail(request, cfg, 404, 'not_found', 'Fotograma no encontrado');
    const m = /^data:image\/jpeg;base64,(.+)$/.exec(r.data); if (!m) return fail(request, cfg, 404, 'not_found', 'Fotograma no válido');
    const bin = Uint8Array.from(atob(m[1]), c => c.charCodeAt(0));
    return new Response(bin, { status: 200, headers: { 'Content-Type': 'image/jpeg', 'Cache-Control': 'private, no-store' } });
  }
  if (request.method !== 'POST') return fail(request, cfg, 405, 'method', 'Método no permitido');
  if (Number(request.headers.get('content-length') || 0) > 1700000) return fail(request, cfg, 413, 'too_large', 'Archivos demasiado grandes (máx. ~1,6 MB en total).');
  let b = {}; try { b = await request.json(); } catch (e) { return fail(request, cfg, 400, 'bad_request', 'Cuerpo no válido.'); }
  const titulo = String(b.titulo || '').trim().slice(0, 300), desc = String(b.descripcion || '').trim(), dx = String(b.diagnostico || '').trim(), trans = String(b.transcripcion || '').trim();
  if (titulo.length < 8) return fail(request, cfg, 400, 'bad_request', 'Escriba un título claro (mín. 8 letras).');
  if (desc.length < 40) return fail(request, cfg, 400, 'bad_request', 'Describa lo que se ve (mín. 40 caracteres): sin su descripción la IA no aprende nada de la imagen.');
  if (dx.length < 5) return fail(request, cfg, 400, 'bad_request', 'Escriba su diagnóstico o interpretación.');
  if (desc.length > 2500 || dx.length > 800 || trans.length > 1500) return fail(request, cfg, 400, 'too_large', 'Texto demasiado largo (descripción 2500, diagnóstico 800, transcripción 1500).');
  if (b.privacidad !== true) return fail(request, cfg, 400, 'bad_request', 'Confirme que no se ven caras ni datos de pacientes (o que tiene autorización).');
  if (tieneDatosPaciente(titulo + ' ' + desc + ' ' + dx + ' ' + trans)) return fail(request, cfg, 400, 'bad_request', 'El texto parece traer datos del paciente (nombre propio o número de cédula/historia). Quítelos.');
  const frames = Array.isArray(b.frames) ? b.frames : [];
  if (frames.length < 1 || frames.length > 4) return fail(request, cfg, 400, 'bad_request', 'Debe enviar de 1 a 4 imágenes o fotogramas.');
  for (const f of frames) if (typeof f !== 'string' || !/^data:image\/jpeg;base64,[A-Za-z0-9+/=]+$/.test(f) || f.length > 480000) return fail(request, cfg, 400, 'bad_request', 'Cada imagen debe ser JPEG de hasta ~350 KB (la página la reduce sola).');
  const pmids = Array.from(String(b.fuente || '').matchAll(/PMID\D{0,3}(\d{6,9})/gi)).map(m => m[1]).slice(0, 12);
  const r = await memOp(env, 'caso', { titulo, tipo: b.tipo, descripcion: desc, diagnostico: dx, transcripcion: trans, fuente: String(b.fuente || '').slice(0, 120), claves: String(b.claves || '').slice(0, 300), frames, max: cfg.memMax });
  return json(request, cfg, 200, Object.assign(r, pmids.length ? { pmids } : {}));
}
/* IMÁGENES EXTRA de las ventanas POCUS. Escribir/borrar: SOLO el autor (clave MEMORIA_ADMIN). Leer lista e imagen: público (se muestran a todos los usuarios). */
const POCUS_CATS = ['cardiaco', 'pulmonar', 'neuroeje', 'fast', 'via-aerea', 'vexus', 'monitoria', 'bloqueo', 'antro'];
async function handlePocus(request, env, cfg, sub) {
  if (!cfg.memOn) return fail(request, cfg, 404, 'not_found', 'Ruta no encontrada');
  const u = new URL(request.url);
  const lim = await checkLimits(request, env, cfg);
  if (lim) return fail(request, cfg, 429, 'rate_limited', 'Demasiadas consultas. Espere un momento.', { 'Retry-After': String(lim.retry) });
  if (sub === 'lista') {
    if (request.method !== 'GET') return fail(request, cfg, 405, 'method', 'Método no permitido');
    const c = u.searchParams.get('c') || ''; if (c && !POCUS_CATS.includes(c)) return fail(request, cfg, 400, 'bad_request', 'Categoría no válida.');
    return json(request, cfg, 200, await memOp(env, 'pocus_lista', { c }));
  }
  if (sub === 'img') {
    if (request.method !== 'GET') return fail(request, cfg, 405, 'method', 'Método no permitido');
    const r = await memOp(env, 'pocus_img', { id: u.searchParams.get('id') });
    const m = r.data && /^data:image\/jpeg;base64,(.+)$/.exec(r.data); if (!m) return fail(request, cfg, 404, 'not_found', 'Imagen no encontrada');
    return new Response(Uint8Array.from(atob(m[1]), ch => ch.charCodeAt(0)), { status: 200, headers: { 'Content-Type': 'image/jpeg', 'Cache-Control': 'public, max-age=300' } });
  }
  if (sub === 'video') return pocusVideoLeer(request, env, cfg, u);
  if (sub !== 'agregar' && sub !== 'videosubir') return fail(request, cfg, 404, 'not_found', 'Ruta no encontrada');
  if (cfg.memAdmin.length < 16) return fail(request, cfg, 404, 'not_found', 'Ruta no encontrada');
  if (!(await adminOk(request, env, cfg))) return fail(request, cfg, 401, 'unauthorized', 'Clave de autor incorrecta.');
  if (sub === 'videosubir') return pocusVideoSubir(request, env, cfg, u);
  if (request.method === 'POST' && u.searchParams.get('desde') === 'web') {   // guarda una imagen de Wikimedia Commons (la que el chat mostró) en una ventana POCUS
    let b = {}; try { b = await request.json(); } catch (e) { return fail(request, cfg, 400, 'bad_request', 'Cuerpo no válido.'); }
    const titulo = String(b.titulo || '').trim().slice(0, 200);
    if (!POCUS_CATS.includes(b.c)) return fail(request, cfg, 400, 'bad_request', 'Ventana POCUS no válida.');
    if (titulo.length < 8) return fail(request, cfg, 400, 'bad_request', 'Falta el título.');
    if (!/^https:\/\/upload\.wikimedia\.org\/[^\s]+$/.test(String(b.url || ''))) return fail(request, cfg, 400, 'bad_request', 'Solo se guardan imágenes de Wikimedia Commons.');
    try {
      const r = await fetch(b.url, { headers: { 'User-Agent': 'ai-anesthesia-obesity/1.0 (educational medical tool)' } });
      if (!r.ok) return fail(request, cfg, 502, 'imagenes_unavailable', 'No se pudo descargar la imagen.');
      if (!/^image\/jpeg/.test(r.headers.get('content-type') || '')) return fail(request, cfg, 415, 'bad_request', 'Solo se guardan imágenes JPEG (esta no lo es).');
      const buf = new Uint8Array(await r.arrayBuffer()); if (buf.length > 340000) return fail(request, cfg, 413, 'too_large', 'La imagen es demasiado grande para guardarla (máx. ~340 KB).');
      let bin = ''; for (let i = 0; i < buf.length; i += 8192) bin += String.fromCharCode.apply(null, buf.subarray(i, i + 8192));
      return json(request, cfg, 200, await memOp(env, 'pocus_add', { c: b.c, titulo, frame: 'data:image/jpeg;base64,' + btoa(bin), max: 80 }));
    } catch (e) { return fail(request, cfg, 502, 'imagenes_unavailable', 'No se pudo descargar la imagen.'); }
  }
  if (request.method === 'DELETE') {
    const id = (u.searchParams.get('id') || '').replace(/[^a-f0-9]/g, ''); if (!id) return fail(request, cfg, 400, 'bad_request', 'Falta id.');
    const rb = await memOp(env, 'pocus_borrar', { id });
    if (env.VIDEOS && rb.borrada) { try { await env.VIDEOS.delete('v/' + id); } catch (e) {} }
    return json(request, cfg, 200, rb);
  }
  if (request.method !== 'POST') return fail(request, cfg, 405, 'method', 'Método no permitido');
  if (Number(request.headers.get('content-length') || 0) > 700000) return fail(request, cfg, 413, 'too_large', 'Imagen demasiado grande (máx. ~480 KB; la página la reduce sola).');
  let b = {}; try { b = await request.json(); } catch (e) { return fail(request, cfg, 400, 'bad_request', 'Cuerpo no válido.'); }
  const titulo = String(b.titulo || '').trim();
  if (!POCUS_CATS.includes(b.c)) return fail(request, cfg, 400, 'bad_request', 'Ventana POCUS no válida.');
  if (titulo.length < 8 || titulo.length > 200) return fail(request, cfg, 400, 'bad_request', 'Escriba un título o pie de foto de 8 a 200 letras.');
  if (b.privacidad !== true) return fail(request, cfg, 400, 'bad_request', 'Confirme que no se ven caras ni datos de pacientes (o que tiene autorización).');
  if (tieneDatosPaciente(titulo)) return fail(request, cfg, 400, 'bad_request', 'El título parece traer datos del paciente (nombre propio o número de cédula/historia). Quítelos.');
  const f = b.frame; if (typeof f !== 'string' || !/^data:image\/jpeg;base64,[A-Za-z0-9+/=]+$/.test(f) || f.length > 480000) return fail(request, cfg, 400, 'bad_request', 'La imagen debe ser JPEG de hasta ~350 KB (la página la reduce sola).');
  return json(request, cfg, 200, await memOp(env, 'pocus_add', { c: b.c, titulo, frame: f, max: 80 }));
}
/* VIDEOS de las ventanas POCUS (autor, 23-dic-2026): se guardan en R2 (binding VIDEOS) por partes de ≤12 MB (subida «multipart»), así no hay tope de 100 MB por petición.
 * Leer (GET /api/pocus/video?id=, con Range): público, igual que las imágenes. Subir/borrar: SOLO con la clave del autor (MEMORIA_ADMIN).
 * Sin el binding VIDEOS (bucket no creado) responde 501 con un mensaje claro y no rompe nada más. */
const VIDEO_MAX = 300 * 1024 * 1024, VIDEO_PARTE_MAX = 12 * 1024 * 1024, VIDEO_MAX_PARTES = 40, VIDEO_MAX_N = 40;
const VIDEO_MIME = ['video/mp4', 'video/quicktime', 'video/x-m4v'];
function hexAleatorio(n) { const b = new Uint8Array(n); crypto.getRandomValues(b); return Array.from(b, x => x.toString(16).padStart(2, '0')).join('').slice(0, n * 2); }
async function pocusVideoLeer(request, env, cfg, u) {
  if (request.method !== 'GET' && request.method !== 'HEAD') return fail(request, cfg, 405, 'method', 'Método no permitido');
  if (!env.VIDEOS) return fail(request, cfg, 404, 'not_found', 'Video no encontrado');
  const id = (u.searchParams.get('id') || '').replace(/[^a-f0-9]/g, ''); if (!id) return fail(request, cfg, 400, 'bad_request', 'Falta id.');
  const key = 'v/' + id, h = await env.VIDEOS.head(key); if (!h) return fail(request, cfg, 404, 'not_found', 'Video no encontrado');
  const size = h.size, tipo = (h.httpMetadata && h.httpMetadata.contentType) || 'video/mp4';
  const hd = { 'Content-Type': tipo, 'Accept-Ranges': 'bytes', 'Cache-Control': 'public, max-age=3600' };
  const rg = /^bytes=(\d*)-(\d*)$/.exec(request.headers.get('Range') || '');
  let opt, status = 200, cr = null, len = size;
  if (rg && (rg[1] !== '' || rg[2] !== '')) {
    let a, b;
    if (rg[1] === '') { const n = Math.min(Number(rg[2]), size); a = size - n; b = size - 1; } else { a = Number(rg[1]); b = rg[2] === '' ? size - 1 : Math.min(Number(rg[2]), size - 1); }
    if (!(a <= b) || a >= size) return new Response(null, { status: 416, headers: Object.assign({ 'Content-Range': 'bytes */' + size }, hd) });
    opt = { range: { offset: a, length: b - a + 1 } }; status = 206; len = b - a + 1; cr = 'bytes ' + a + '-' + b + '/' + size;
  }
  hd['Content-Length'] = String(len); if (cr) hd['Content-Range'] = cr;
  if (request.method === 'HEAD') return new Response(null, { status, headers: hd });
  const o = await env.VIDEOS.get(key, opt); if (!o) return fail(request, cfg, 404, 'not_found', 'Video no encontrado');
  return new Response(o.body, { status, headers: hd });
}
async function pocusVideoSubir(request, env, cfg, u) {
  if (!env.VIDEOS) return fail(request, cfg, 501, 'videos_off', 'Falta activar el almacenamiento de videos (R2) en Cloudflare. Los videos todavía no se pueden guardar.');
  if (request.method !== 'POST') return fail(request, cfg, 405, 'method', 'Método no permitido');
  const op = u.searchParams.get('op');
  if (op === 'inicio') {
    let b = {}; try { b = await request.json(); } catch (e) { return fail(request, cfg, 400, 'bad_request', 'Cuerpo no válido.'); }
    const mime = String(b.mime || '').toLowerCase() || 'video/mp4';
    if (!VIDEO_MIME.includes(mime)) return fail(request, cfg, 415, 'bad_request', 'Formato no admitido (use MP4 o MOV).');
    if (!(Number(b.size) > 0) || Number(b.size) > VIDEO_MAX) return fail(request, cfg, 413, 'too_large', 'El video pesa más de 300 MB. Redúzcalo (720p) y vuelva a intentar.');
    const ex = await memOp(env, 'pocus_lista', { c: '' }); if ((ex.items || []).filter(x => x.video).length >= VIDEO_MAX_N) return fail(request, cfg, 409, 'LLENA', 'Se alcanzó el máximo de videos agregados.');
    const id = hexAleatorio(6), m = await env.VIDEOS.createMultipartUpload('v/' + id, { httpMetadata: { contentType: mime } });
    return json(request, cfg, 200, { id, uploadId: m.uploadId, parte: VIDEO_PARTE_MAX - 2 * 1024 * 1024 });
  }
  const id = (u.searchParams.get('id') || '').replace(/[^a-f0-9]/g, ''), uploadId = u.searchParams.get('uploadId') || '';
  if (id.length !== 12 || !uploadId) return fail(request, cfg, 400, 'bad_request', 'Faltan datos de la subida.');
  const key = 'v/' + id, mp = env.VIDEOS.resumeMultipartUpload(key, uploadId);
  if (op === 'parte') {
    const n = Number(u.searchParams.get('n')); if (!(n >= 1 && n <= VIDEO_MAX_PARTES)) return fail(request, cfg, 400, 'bad_request', 'Número de parte no válido.');
    if (Number(request.headers.get('content-length') || 0) > VIDEO_PARTE_MAX) return fail(request, cfg, 413, 'too_large', 'Parte demasiado grande.');
    const buf = await request.arrayBuffer(); if (!buf.byteLength || buf.byteLength > VIDEO_PARTE_MAX) return fail(request, cfg, 413, 'too_large', 'Parte vacía o demasiado grande.');
    const p = await mp.uploadPart(n, buf); return json(request, cfg, 200, { partNumber: p.partNumber, etag: p.etag });
  }
  if (op === 'abortar') { try { await mp.abort(); } catch (e) {} return json(request, cfg, 200, { abortada: true }); }
  if (op === 'fin') {
    let b = {}; try { b = await request.json(); } catch (e) { return fail(request, cfg, 400, 'bad_request', 'Cuerpo no válido.'); }
    const titulo = String(b.titulo || '').trim(), parts = Array.isArray(b.parts) ? b.parts : [];
    const abortar = async () => { try { await mp.abort(); } catch (e) {} try { await env.VIDEOS.delete(key); } catch (e) {} };
    if (!POCUS_CATS.includes(b.c)) { await abortar(); return fail(request, cfg, 400, 'bad_request', 'Ventana POCUS no válida.'); }
    if (titulo.length < 8 || titulo.length > 200) { await abortar(); return fail(request, cfg, 400, 'bad_request', 'Escriba un título o pie de foto de 8 a 200 letras.'); }
    if (b.privacidad !== true) { await abortar(); return fail(request, cfg, 400, 'bad_request', 'Confirme que no se ven caras ni datos de pacientes (o que tiene autorización).'); }
    if (tieneDatosPaciente(titulo)) { await abortar(); return fail(request, cfg, 400, 'bad_request', 'El título parece traer datos del paciente (nombre propio o número de cédula/historia). Quítelos.'); }
    if (!parts.length || parts.length > VIDEO_MAX_PARTES || parts.some(x => !(Number(x.partNumber) >= 1) || typeof x.etag !== 'string')) { await abortar(); return fail(request, cfg, 400, 'bad_request', 'Partes no válidas.'); }
    const poster = b.poster == null ? null : String(b.poster);
    if (poster !== null && (!/^data:image\/jpeg;base64,[A-Za-z0-9+/=]+$/.test(poster) || poster.length > 480000)) { await abortar(); return fail(request, cfg, 400, 'bad_request', 'Carátula no válida.'); }
    let obj; try { obj = await mp.complete(parts.map(x => ({ partNumber: Number(x.partNumber), etag: x.etag }))); } catch (e) { await abortar(); return fail(request, cfg, 400, 'bad_request', 'No se pudo completar la subida. Intente de nuevo.'); }
    const h = await env.VIDEOS.head(key); if (!h || h.size > VIDEO_MAX) { await abortar(); return fail(request, cfg, 413, 'too_large', 'El video pesa más de 300 MB.'); }
    const r = await memOp(env, 'pocus_add', { c: b.c, titulo, frame: poster, max: 80, video: { id, size: h.size, mime: (h.httpMetadata && h.httpMetadata.contentType) || 'video/mp4' } });
    if (!r.guardada) await abortar();
    return json(request, cfg, 200, r);
  }
  return fail(request, cfg, 404, 'not_found', 'Ruta no encontrada');
}
/* Respuesta de un ANÁLISIS DE IMAGEN (la arma la página con varias lecturas; el servidor no la vio). Entra solo con la clave del autor (ya validada) y estos filtros. */
async function confirmarTextoImagen(env, cfg, q, texto, frames, tipo) {
  if (texto.length < 80) return { guardada: false, codigo: 'TEXTO_CORTO' };
  if (texto.length > 40000) return { guardada: false, codigo: 'TEXTO_LARGO' };
  const hq = q ? hallazgoPaciente(q) : '', ht = hallazgoPaciente(texto.replace(/PMID\s*[:#]?\s*\d+/gi, ''), true);
  if (hq || ht) return { guardada: false, codigo: 'DATOS_PACIENTE', detalle: hq || ht };
  if (pmidsDe(texto).length) return { guardada: false, codigo: 'PMID_IMAGEN', detalle: 'PMID ' + pmidsDe(texto)[0] };
  const resp = limpiarAnalisis(texto, cfg.memAutorDosis);
  if (!resp) return { guardada: false, codigo: 'TEXTO_CORTO' };
  if (resp.length > 20000) return { guardada: false, codigo: 'TEXTO_LARGO' };
  let pregunta = q;
  if (pregunta.length < 8) {
    const m = /Diagn[oó]stico sugerido definitivo[^\n]*\n+\s*[-*•]?\s*([^\n]+)/i.exec(texto);
    const dx = (m ? m[1] : (texto.split(/\n/).find(l => l.trim().length > 20) || '')).replace(/[*_#]/g, '').trim().slice(0, 160);
    pregunta = ('Análisis de imagen: ' + dx).slice(0, 300);
  }
  return memOp(env, 'confirmar_texto', { entrada: { pregunta, respuesta: resp }, max: cfg.memMax, frames, tipo_img: tipo });
}
/* CORRECCIÓN de un análisis de imagen (solo el autor, con clave): se guarda como «error previo de la IA» y entra a cada análisis de imagen nuevo. Solo texto. */
async function handleMemoriaCorreccion(request, env, cfg) {
  if (request.method !== 'POST') return fail(request, cfg, 405, 'method', 'Método no permitido');
  if (!cfg.memOn || cfg.memAdmin.length < 16) return fail(request, cfg, 404, 'not_found', 'Ruta no encontrada');
  const lim = await checkLimits(request, env, cfg);
  if (lim) return fail(request, cfg, 429, 'rate_limited', 'Demasiados intentos.', { 'Retry-After': String(lim.retry) });
  if (!(await adminOk(request, env, cfg))) return fail(request, cfg, 401, 'unauthorized', 'Clave de autor incorrecta.');
  let b = {}; try { b = await request.json(); } catch (e) { return fail(request, cfg, 400, 'bad_request', 'Cuerpo no válido.'); }
  const dx = String(b.dx || '').trim(), texto = String(b.texto || '').trim(), nota = String(b.nota || '').trim(), dxIa = String(b.dx_ia || '').trim();
  if (dx.length < 3) return fail(request, cfg, 400, 'bad_request', 'Escriba el diagnóstico correcto.');
  if (texto.length > 40000) return json(request, cfg, 200, { guardada: false, codigo: 'TEXTO_LARGO' });
  const hp = hallazgoPaciente(dx + ' ' + nota + ' ' + texto.replace(/PMID\s*[:#]?\s*\d+/gi, ''), true);
  if (hp) return json(request, cfg, 200, { guardada: false, codigo: 'DATOS_PACIENTE', detalle: hp });
  return json(request, cfg, 200, await memOp(env, 'correccion_add', { tipo: b.tipo, dx_ia: dxIa, dx, texto, nota, max: 300 }));
}
/* Lectura pública: las correcciones del autor que la página pasa al análisis de imágenes (texto del autor, sin datos de pacientes). */
async function handleMemoriaCorrecciones(request, env, cfg) {
  if (request.method !== 'GET') return fail(request, cfg, 405, 'method', 'Método no permitido');
  if (!cfg.memOn) return json(request, cfg, 200, { correcciones: [] });
  const lim = await checkLimits(request, env, cfg);
  if (lim) return fail(request, cfg, 429, 'rate_limited', 'Demasiadas consultas. Espere un momento.', { 'Retry-After': String(lim.retry) });
  return json(request, cfg, 200, await memOp(env, 'correcciones', { limite: 15 }));
}
/* PATRONES con imagen (lectura pública): lista y JPEG de los análisis guardados por el autor con su imagen. */
async function handleMemoriaPatrones(request, env, cfg, sub) {
  if (request.method !== 'GET') return fail(request, cfg, 405, 'method', 'Método no permitido');
  if (!cfg.memOn) return json(request, cfg, 200, { patrones: [] });
  const lim = await checkLimits(request, env, cfg);
  if (lim) return fail(request, cfg, 429, 'rate_limited', 'Demasiadas consultas. Espere un momento.', { 'Retry-After': String(lim.retry) });
  if (sub === 'lista') return json(request, cfg, 200, await memOp(env, 'patrones', { limite: 30 }));
  const u = new URL(request.url), id = String(u.searchParams.get('id') || '').replace(/[^a-f0-9]/g, '');
  const ok = ((await memOp(env, 'patrones', { limite: 200 })).patrones || []).some(p => p.id === id);
  if (!ok) return fail(request, cfg, 404, 'not_found', 'Patrón no encontrado');
  const r = await memOp(env, 'frame', { id, n: u.searchParams.get('n') });
  const m = r.data && /^data:image\/jpeg;base64,(.+)$/.exec(r.data); if (!m) return fail(request, cfg, 404, 'not_found', 'Imagen no encontrada');
  const bin = Uint8Array.from(atob(m[1]), c => c.charCodeAt(0));
  return new Response(bin, { status: 200, headers: { 'Content-Type': 'image/jpeg', 'Cache-Control': 'public, max-age=300' } });
}
async function handleMemoriaConfirmar(request, env, cfg) {
  if (request.method !== 'POST') return fail(request, cfg, 405, 'method', 'Método no permitido');
  if (!cfg.memOn || cfg.memAdmin.length < 16) return fail(request, cfg, 404, 'not_found', 'Ruta no encontrada');
  const lim = await checkLimits(request, env, cfg);
  if (lim) return fail(request, cfg, 429, 'rate_limited', 'Demasiados intentos.', { 'Retry-After': String(lim.retry) });
  const tok = (request.headers.get('Authorization') || '').replace(/^Bearer\s+/i, '');
  if (await sha('adm:' + tok) !== await sha('adm:' + cfg.memAdmin)) return fail(request, cfg, 401, 'unauthorized', 'Clave de autor incorrecta.');
  let b0 = {}; try { b0 = await request.json(); } catch (e) {}
  const q = String(b0.q || '').trim().slice(0, 300), texto = typeof b0.texto === 'string' ? b0.texto.trim() : '';
  if (texto) {
    const frames = Array.isArray(b0.frames) ? b0.frames.slice(0, 3) : [];
    for (const f of frames) if (typeof f !== 'string' || !/^data:image\/jpeg;base64,[A-Za-z0-9+/=]+$/.test(f) || f.length > 480000) return fail(request, cfg, 400, 'bad_request', 'Cada imagen debe ser JPEG de hasta ~350 KB (la página la reduce sola).');
    return json(request, cfg, 200, await confirmarTextoImagen(env, cfg, q, texto, frames, String(b0.tipo || 'auto').replace(/[^a-z0-9_-]/gi, '').slice(0, 20)));
  }   // análisis de imagen: la respuesta se armó en la página
  if (!q) return fail(request, cfg, 400, 'bad_request', 'Falta la pregunta (q).');
  let r = await memOp(env, 'confirmar', { q, max: cfg.memMax });
  /* Regla del autor (30-dic-2026): lo que él manda guardar con su clave SIEMPRE se guarda. Si el servidor no tenía la respuesta anotada (o la rechazó un filtro), se guarda el texto que el autor ve en pantalla. */
  const resp = typeof b0.respuesta === 'string' ? b0.respuesta.trim() : '';
  if (!r.guardada && r.codigo !== 'LLENA' && resp.length >= 40) r = await memOp(env, 'confirmar_chat', { entrada: { pregunta: q, respuesta: resp.slice(0, 20000) }, max: cfg.memMax });
  if (r.guardada) return json(request, cfg, 200, r);
  if (!r.guardada && r.codigo === 'NO_ENCONTRADA') { const e = await memOp(env, 'estado', { q }); if (e && e.codigo) r.codigo = e.codigo; }   // dice POR QUÉ no hay candidata (IMAGEN, DATOS_PACIENTE…)
  return json(request, cfg, 200, r);
}
/* Revisión por el autor: solo con el secreto MEMORIA_ADMIN (mín. 16 caracteres; los intentos ya cuentan en el límite por dispositivo) (cabecera Authorization: Bearer ...). GET lista; DELETE ?id= borra. */
async function handleMemoriaAdmin(request, env, cfg) {
  if (!cfg.memOn || cfg.memAdmin.length < 16) return fail(request, cfg, 404, 'not_found', 'Ruta no encontrada');
  const lim = await checkLimits(request, env, cfg);
  if (lim) return fail(request, cfg, 429, 'rate_limited', 'Demasiados intentos.', { 'Retry-After': String(lim.retry) });
  const tok = (request.headers.get('Authorization') || '').replace(/^Bearer\s+/i, '');
  if (await sha('adm:' + tok) !== await sha('adm:' + cfg.memAdmin)) return fail(request, cfg, 401, 'unauthorized', 'Clave de revisión incorrecta.');
  if (request.method === 'GET') return json(request, cfg, 200, await memOp(env, 'listar', {}));
  if (request.method === 'DELETE') {
    const id = (new URL(request.url).searchParams.get('id') || '').replace(/[^a-f0-9]/g, '');
    if (!id) return fail(request, cfg, 400, 'bad_request', 'Falta id.');
    return json(request, cfg, 200, await memOp(env, 'borrar', { id }));
  }
  return fail(request, cfg, 405, 'method', 'Método no permitido');
}

/* ---------- PubMed (E-utilities) ---------- */
function strip(x) { return String(x || '').replace(/<[^>]+>/g, '').replace(/&lt;/g, '<').replace(/&gt;/g, '>').replace(/&amp;/g, '&').replace(/&quot;/g, '"').replace(/&#39;/g, "'").replace(/\s+/g, ' ').trim(); }
export function parseAbstracts(xml) {
  const out = {};
  const re = /<PubmedArticle>([\s\S]*?)<\/PubmedArticle>/g; let m;
  while ((m = re.exec(xml))) {
    const id = (/<PMID[^>]*>(\d+)<\/PMID>/.exec(m[1]) || [])[1]; if (!id) continue;
    const parts = []; const r2 = /<AbstractText([^>]*)>([\s\S]*?)<\/AbstractText>/g; let a;
    while ((a = r2.exec(m[1]))) { const lab = (/Label="([^"]+)"/.exec(a[1]) || [])[1]; parts.push((lab ? lab + ': ' : '') + strip(a[2])); }
    out[id] = parts.join(' ').slice(0, 1500);
  }
  return out;
}
/* IMÁGENES DE LA WEB (23-dic-2026): solo Wikimedia Commons (licencias libres, con autor y enlace). Se muestran arriba del chat; no se guardan. */
function limpiaHtml(t) { return String(t || '').replace(/<[^>]*>/g, ' ').replace(/&amp;/g, '&').replace(/&quot;/g, '"').replace(/&#0?39;/g, "'").replace(/&lt;/g, '<').replace(/&gt;/g, '>').replace(/\s+/g, ' ').trim().slice(0, 160); }
async function handleImagenWeb(request, env, cfg) {
  if (request.method !== 'GET') return fail(request, cfg, 405, 'method', 'Método no permitido');
  const u = new URL(request.url);
  const q = (u.searchParams.get('q') || '').trim().slice(0, 200);
  if (q.length < 3) return fail(request, cfg, 400, 'bad_request', 'Falta la consulta (q).');
  if (tieneDatosPaciente(q)) return fail(request, cfg, 400, 'bad_request', 'La consulta parece traer el nombre del paciente.');
  const lim = await checkLimits(request, env, cfg);
  if (lim) return fail(request, cfg, 429, 'rate_limited', 'Demasiadas consultas. Espere un momento.', { 'Retry-After': String(lim.retry) });
  const diag = { intentos: [] };
  try {
    // Se prueba primero con filtro de imágenes de mapa de bits y, si no sale nada, sin el filtro (26-dic-2026: en vivo devolvía siempre lista vacía).
    for (const consulta of [q + ' filetype:bitmap', q]) {
      const url = cfg.commons + '?action=query&format=json&formatversion=2&generator=search&gsrnamespace=6&gsrlimit=15&gsrsearch=' + encodeURIComponent(consulta) + '&prop=imageinfo&iiprop=url|mime|extmetadata&iiurlwidth=640&iiextmetadatafilter=Artist|LicenseShortName|ImageDescription';
      const r = await fetch(url, { headers: { 'User-Agent': 'ai-anesthesia-obesity/1.0 (educational medical tool)', 'Api-User-Agent': 'ai-anesthesia-obesity/1.0 (educational medical tool)', 'Accept': 'application/json' } });
      const it = { consulta, http: r.status };
      diag.intentos.push(it);
      if (!r.ok) return fail(request, cfg, 502, 'imagenes_unavailable', 'Wikimedia Commons no respondió (HTTP ' + r.status + ').');
      const j = await r.json();
      if (j.error) { it.error = String(j.error.code || '').slice(0, 60); return fail(request, cfg, 502, 'imagenes_unavailable', 'Wikimedia Commons devolvió un error (' + it.error + ').'); }
      const crudas = (j.query || {}).pages || [];
      const pages = (Array.isArray(crudas) ? crudas : Object.values(crudas)).sort((x, y) => (x.index || 0) - (y.index || 0));
      it.paginas = pages.length;
      const imagenes = [];
      for (const p of pages) {
        const ii = (p.imageinfo || [])[0]; if (!ii || !/^image\/(jpeg|png)$/.test(ii.mime || '')) continue;
        const src = ii.thumburl || ii.url; if (!/^https:\/\/upload\.wikimedia\.org\//.test(src || '')) continue;
        const m = ii.extmetadata || {};
        imagenes.push({ titulo: limpiaHtml(String(p.title || '').replace(/^File:/, '').replace(/\.[a-z]{3,4}$/i, '').replace(/_/g, ' ')), descripcion: limpiaHtml((m.ImageDescription || {}).value), imagen: src, pagina: /^https:\/\/commons\.wikimedia\.org\//.test(ii.descriptionurl || '') ? ii.descriptionurl : '', autor: limpiaHtml((m.Artist || {}).value), licencia: limpiaHtml((m.LicenseShortName || {}).value) });
        if (imagenes.length >= 4) break;
      }
      it.utiles = imagenes.length;
      if (imagenes.length) return json(request, cfg, 200, { fuente: 'Wikimedia Commons', imagenes });
    }
    return json(request, cfg, 200, { fuente: 'Wikimedia Commons', imagenes: [], diag });   // vacío: se explica qué respondió Wikimedia (sin datos personales)
  } catch (e) { return fail(request, cfg, 502, 'imagenes_unavailable', 'Wikimedia Commons no respondió.'); }
}
async function handleEnsayos(request, env, cfg) {
  if (request.method !== 'GET') return fail(request, cfg, 405, 'method', 'Método no permitido');
  const u = new URL(request.url);
  const q = (u.searchParams.get('q') || '').trim().slice(0, 300);
  if (q.length < 3) return fail(request, cfg, 400, 'bad_request', 'Falta la consulta (q).');
  if (tieneDatosPaciente(q)) return fail(request, cfg, 400, 'bad_request', 'La consulta parece traer el nombre del paciente.');
  const n = Math.min(Math.max(parseInt(u.searchParams.get('max') || '5', 10) || 5, 1), 8);
  const lim = await checkLimits(request, env, cfg);
  if (lim) return fail(request, cfg, 429, 'rate_limited', 'Demasiadas consultas. Espere un momento.', { 'Retry-After': String(lim.retry) });
  try {
    const campos = 'NCTId|BriefTitle|OverallStatus|Phase|StudyType|Condition|InterventionName|LeadSponsorName|StartDate|PrimaryCompletionDate|BriefSummary|HasResults';
    const r = await fetch(`${cfg.ctgov}/studies?query.term=${encodeURIComponent(q)}&pageSize=${n}&format=json&countTotal=true&fields=${encodeURIComponent(campos)}`, { headers: { 'User-Agent': 'ai-anesthesia-obesity/1.0 (educational medical tool)', 'Accept': 'application/json' } });
    if (!r.ok) return fail(request, cfg, 502, 'ensayos_unavailable', 'ClinicalTrials.gov no respondió (HTTP ' + r.status + ').');
    const j = await r.json();
    const ensayos = (j.studies || []).slice(0, n).map(st => {
      const ps = st.protocolSection || {}, id = ps.identificationModule || {}, es = ps.statusModule || {}, di = ps.designModule || {}, co = ps.conditionsModule || {}, ar = ps.armsInterventionsModule || {}, sp = ps.sponsorCollaboratorsModule || {}, de = ps.descriptionModule || {};
      const nct = String(id.nctId || '');
      return { nct, enlace: /^NCT\d{8}$/.test(nct) ? 'https://clinicaltrials.gov/study/' + nct : '', titulo: String(id.briefTitle || '').slice(0, 220), estado: String(es.overallStatus || ''), tipo: String(di.studyType || ''), fases: (di.phases || []).map(String), condiciones: (co.conditions || []).slice(0, 6).map(String), intervenciones: (ar.interventions || []).slice(0, 6).map(x => String(x.name || '')), patrocinador: String(((sp.leadSponsor || {}).name) || ''), inicio: String(((es.startDateStruct || es.startDate || {}).date) || ''), fin_primario: String(((es.primaryCompletionDateStruct || es.primaryCompletionDate || {}).date) || ''), resumen: String(de.briefSummary || '').replace(/\s+/g, ' ').slice(0, 500), tiene_resultados: st.hasResults === true };
    });
    return json(request, cfg, 200, { fuente: 'ClinicalTrials.gov', total: Number(j.totalCount) || ensayos.length, ensayos });
  } catch (e) { return fail(request, cfg, 502, 'ensayos_unavailable', 'ClinicalTrials.gov no respondió.'); }
}
async function handlePubmed(request, env, cfg) {
  if (request.method !== 'GET') return fail(request, cfg, 405, 'method', 'Método no permitido');
  const u = new URL(request.url);
  const q = (u.searchParams.get('q') || '').trim().slice(0, 300);
  if (!q) return fail(request, cfg, 400, 'bad_request', 'Falta la consulta (q).');
  const n = Math.min(Math.max(parseInt(u.searchParams.get('max') || '5', 10) || 5, 1), 8);
  const from = String(parseInt(u.searchParams.get('from') || '2022', 10) || 2022);
  const fuente = String(u.searchParams.get('fuente') || '').toLowerCase();   // 'jama' | 'cochrane': filtros GRATUITOS sobre PubMed (esas bibliotecas no tienen API abierta)
  const FILTROS = { cochrane: '"Cochrane Database Syst Rev"[Journal]', jama: '(JAMA[Journal] OR "JAMA Netw Open"[Journal] OR "JAMA Surg"[Journal] OR "JAMA Intern Med"[Journal] OR "JAMA Pediatr"[Journal] OR "JAMA Cardiol"[Journal] OR "JAMA Neurol"[Journal] OR "JAMA Oncol"[Journal] OR "JAMA Psychiatry"[Journal] OR "JAMA Otolaryngol Head Neck Surg"[Journal] OR "JAMA Health Forum"[Journal])' };
  if (fuente && !FILTROS[fuente]) return fail(request, cfg, 400, 'bad_request', 'fuente no válida (jama o cochrane).');
  const termino = fuente ? FILTROS[fuente] + ' AND (' + q + ')' : q;
  const lim = await checkLimits(request, env, cfg);
  if (lim) return fail(request, cfg, 429, 'rate_limited', 'Demasiadas consultas. Espere un momento.', { 'Retry-After': String(lim.retry) });
  const common = '&tool=ai-anesthesia-obesity' + (env.NCBI_EMAIL ? '&email=' + encodeURIComponent(env.NCBI_EMAIL) : '') + (env.NCBI_API_KEY ? '&api_key=' + encodeURIComponent(env.NCBI_API_KEY) : '');
  // NCBI limita a ~3 consultas/s por IP (y los Workers comparten IPs): se reintenta con espera corta y las tres consultas van en fila, no en paralelo.
  const esperar = ms => new Promise(r => setTimeout(r, ms));
  async function ncbi(url, comoJson, valido) {
    for (let intento = 0; intento < 3; intento++) {
      try {
        const r = await fetch(url, { headers: { 'User-Agent': 'ai-anesthesia-obesity/1.0 (educational medical tool)' } });
        if (r.ok) { const cuerpo = comoJson ? await r.json() : await r.text(); if (!valido || valido(cuerpo)) return cuerpo; }
      } catch (e) { /* se reintenta */ }
      await esperar(cfg.ncbiEspera * (intento + 1));
    }
    return null;
  }
  try {
    const buscar = t => ncbi(`${cfg.eutils}/esearch.fcgi?db=pubmed&retmode=json&sort=relevance&retmax=${n}&datetype=pdat&mindate=${from}&maxdate=3000&term=${encodeURIComponent(t)}${common}`, true, x => !!(x && x.esearchresult));
    let s = await buscar(termino), aproximada = false;
    if (!s) return fail(request, cfg, 502, 'pubmed_unavailable', 'PubMed no respondió bien (posible límite de consultas). / PubMed did not respond properly.');   // antes: lista vacía silenciosa
    let ids = ((s.esearchresult || {}).idlist || []).slice(0, n);
    // Cochrane/JAMA: PubMed exige TODAS las palabras; si no hay resultados se repite con «alguna de las palabras» (mismo filtro de revista) y se avisa que es aproximada
    if (!ids.length && fuente) {
      const pal = [...new Set(q.split(/[^A-Za-z0-9\u00C0-\u017F-]+/).filter(w => w.length > 2 && !/^(and|or|not|the|for|with|after|during)$/i.test(w)))];
      if (pal.length >= 3) {   // se conservan las 2 palabras más largas (las más específicas) con AND: con «alguna palabra» (OR) PubMed devolvía temas sin relación
        const dos = pal.map((w, i) => ({ w, i })).sort((x, y) => y.w.length - x.w.length || x.i - y.i).slice(0, 2).sort((x, y) => x.i - y.i).map(x => x.w);
        const s2 = await buscar(FILTROS[fuente] + ' AND (' + dos.join(' AND ') + ')');
        if (s2) { ids = ((s2.esearchresult || {}).idlist || []).slice(0, n); aproximada = ids.length > 0; }
      }
    }
    if (!ids.length) return json(request, cfg, 200, { pmids: [], articulos: [], fuente: fuente || 'pubmed' });
    const sumJ = await ncbi(`${cfg.eutils}/esummary.fcgi?db=pubmed&retmode=json&id=${ids.join(',')}${common}`, true, x => !!(x && x.result));
    if (!sumJ) return fail(request, cfg, 502, 'pubmed_unavailable', 'PubMed no devolvió los datos de los artículos (posible límite de consultas). / PubMed did not return the article data.');
    const sum = sumJ.result || {};
    const absT = await ncbi(`${cfg.eutils}/efetch.fcgi?db=pubmed&retmode=xml&rettype=abstract&id=${ids.join(',')}${common}`, false, x => typeof x === 'string' && x.includes('<'));
    const abs = absT ? parseAbstracts(absT) : {};
    const articulos = ids.map(id => {
      const a = sum[id] || {};
      const doi = ((a.articleids || []).find(x => x.idtype === 'doi') || {}).value || '';
      return { pmid: id, titulo: strip(a.title), autores: (a.authors || []).slice(0, 6).map(x => x.name).join(', ') + ((a.authors || []).length > 6 ? ', et al.' : ''), revista: a.fulljournalname || a.source || '', fecha: a.pubdate || '', doi, tipo: a.pubtype || [], resumen: abs[id] || '' };
    });
    return json(request, cfg, 200, { pmids: ids, articulos, fuente: fuente || 'pubmed', ...(aproximada ? { aproximada: true, aviso: 'No hubo resultados con todas las palabras; se muestran los que coinciden con las 2 palabras más específicas. Verificar relevancia por el título/resumen.' } : {}) });
  } catch (e) { return fail(request, cfg, 502, 'pubmed_unavailable', 'PubMed no respondió. / PubMed did not respond.'); }
}

/* ---------- dictado por voz: POST /api/transcribir (audio WAV 16 kHz mono) -> Workers AI Whisper ---------- */
const STT_PROMPT = 'Consulta médica de anestesiología en obesidad: propofol, ketamina, fentanilo, remifentanilo, dexmedetomidina, rocuronio, sugammadex, succinilcolina, ondansetrón, enoxaparina, IMC, peso ideal, intubación, laringoscopia, POCUS, antro gástrico.';
function b64(buf) { let s = '', u = new Uint8Array(buf); for (let i = 0; i < u.length; i += 0x8000) s += String.fromCharCode.apply(null, u.subarray(i, i + 0x8000)); return btoa(s); }
async function handleTranscribir(request, env, cfg) {
  if (request.method !== 'POST') return fail(request, cfg, 405, 'method', 'Use POST.');
  if (!env.AI) return fail(request, cfg, 501, 'stt_no_disponible', 'La transcripción no está activada en el servidor.');
  const len = Number(request.headers.get('Content-Length') || 0);
  if (len > cfg.sttMaxBytes) return fail(request, cfg, 413, 'too_large', 'Audio demasiado largo.');
  if (env.LIMITER) {
    const ip = request.headers.get('CF-Connecting-IP') || 'sin-ip', day = new Date().toISOString().slice(0, 10);
    const mine = await ask(env, 'stt:' + await sha(ip), [{ name: 'm', seconds: 60, limit: cfg.sttPerMin }, { name: 'd' + day, seconds: 86400, limit: cfg.sttPerDay }]);
    if (!mine.ok) return fail(request, cfg, 429, 'rate_limited', 'Demasiado dictado por ahora. Espere un momento.', { 'Retry-After': String(mine.retry) });
    const glob = await ask(env, 'stt:global', [{ name: 'g' + day, seconds: 86400, limit: cfg.sttGlobalDay }]);
    if (!glob.ok) return fail(request, cfg, 429, 'rate_limited', 'Se alcanzó el límite diario de dictado.', { 'Retry-After': String(glob.retry) });
  }
  const buf = await request.arrayBuffer();
  if (buf.byteLength < 2000 || buf.byteLength > cfg.sttMaxBytes) return fail(request, cfg, 400, 'audio', 'Audio no válido.');
  const lang = new URL(request.url).searchParams.get('lang') === 'en' ? 'en' : 'es';
  try {
    const out = await env.AI.run('@cf/openai/whisper-large-v3-turbo', { audio: b64(buf), task: 'transcribe', language: lang, vad_filter: true, condition_on_previous_text: false, initial_prompt: lang === 'es' ? STT_PROMPT : 'Anesthesiology consultation in obesity: propofol, ketamine, fentanyl, rocuronium, sugammadex, ondansetron, enoxaparin, BMI, intubation, POCUS.' });
    return json(request, cfg, 200, { text: String((out && out.text) || '').trim() });
  } catch (e) { return fail(request, cfg, 502, 'stt_error', 'No se pudo transcribir el audio.'); }
}

/* ---------- entrada ---------- */
export default {
  async fetch(request, env, ctx) {
    const cfg = config(env);
    const url = new URL(request.url);
    if (!url.pathname.startsWith('/api/')) return env.ASSETS ? env.ASSETS.fetch(request) : new Response('No encontrado', { status: 404 });
    if (request.method === 'OPTIONS') return new Response(null, { status: originOk(request, cfg) ? 204 : 403, headers: cors(request, cfg) });
    if (!originOk(request, cfg)) return fail(request, cfg, 403, 'origin', 'Origen no permitido.');
    if (url.pathname === '/api/manual' && request.method === 'GET') return json(request, cfg, 200, { version: MANUAL_VERSION, reglas: MANUAL_TEXTO, funciones: FUNCIONES.map(f => f[0]), caracteristicas: CARACTERISTICAS });
    if (url.pathname === '/api/health') {
      const key = cleanKey(env.ANTHROPIC_API_KEY);
      const out = { ok: true, clave_configurada: !!key, clave_longitud: key.length, clave_formato_ok: /^sk-ant-/.test(key), limites: !!env.LIMITER, dictado: !!env.AI, videos: !!env.VIDEOS, memoria: cfg.memOn, memoria_revision: cfg.memOn && cfg.memAdmin.length >= 16, modelo_chat: cfg.modelChat, modelo_imagenes: cfg.modelComplex, manual_version: MANUAL_VERSION, manual_funciones: FUNCIONES.length };
      if (url.searchParams.get('probe') === '1') {   // llamada mínima real a la API (gasta una fracción de centavo)
        if (!key) { out.probe = { ok: false, error: 'sin clave' }; return json(request, cfg, 200, out); }
        const lim = await checkLimits(request, env, cfg);
        if (lim) { out.probe = { ok: false, error: 'límite de uso, espere' }; return json(request, cfg, 200, out); }
        try {
          const r = await fetch(cfg.apiUrl, { method: 'POST', headers: { 'Content-Type': 'application/json', 'x-api-key': key, 'anthropic-version': ANTHROPIC_VERSION }, body: JSON.stringify({ model: cfg.modelChat, max_tokens: 8, messages: [{ role: 'user', content: 'Responde solo: ok' }] }) });
          const t = await r.text();
          if (r.ok) out.probe = { ok: true, status: r.status, modelo: cfg.modelChat };
          else { const m = mapUpstream(r.status, t); out.probe = { ok: false, status: r.status, codigo: m.code, upstream_type: m.upstream_type, upstream_message: m.upstream_message, modelo: cfg.modelChat }; }
        } catch (e) { out.probe = { ok: false, error: 'no se pudo contactar la API: ' + String(e && e.message || e).slice(0, 120) }; }
      }
      return json(request, cfg, 200, out);
    }
    if (url.pathname === '/api/chat') return handleChat(request, env, cfg, ctx);
    if (url.pathname === '/api/transcribir') return handleTranscribir(request, env, cfg);
    if (url.pathname === '/api/memoria/buscar') return handleMemoriaBuscar(request, env, cfg);
    if (url.pathname === '/api/memoria/estado') return handleMemoriaEstado(request, env, cfg);
    if (url.pathname === '/api/medhab/otros') return handleMedhabOtros(request, env, cfg);
    if (url.pathname === '/api/memoria/aportar') return handleMemoriaAportar(request, env, cfg);
    if (url.pathname === '/api/memoria/caso') return handleMemoriaCaso(request, env, cfg);
    if (url.pathname === '/api/memoria/patrones') return handleMemoriaPatrones(request, env, cfg, 'lista');
    if (url.pathname === '/api/memoria/patron') return handleMemoriaPatrones(request, env, cfg, 'img');
    if (url.pathname === '/api/memoria/confirmar') return handleMemoriaConfirmar(request, env, cfg);
    if (url.pathname === '/api/memoria/correccion') return handleMemoriaCorreccion(request, env, cfg);
    if (url.pathname === '/api/memoria/correcciones') return handleMemoriaCorrecciones(request, env, cfg);
    if (url.pathname === '/api/memoria/admin') return handleMemoriaAdmin(request, env, cfg);
    if (url.pathname.startsWith('/api/pocus/')) return handlePocus(request, env, cfg, url.pathname.slice(11));
    if (url.pathname === '/api/pubmed') return handlePubmed(request, env, cfg);
    if (url.pathname === '/api/ensayos') return handleEnsayos(request, env, cfg);
    if (url.pathname === '/api/imagen-web') return handleImagenWeb(request, env, cfg);
    return fail(request, cfg, 404, 'not_found', 'Ruta no encontrada');
  },
};
