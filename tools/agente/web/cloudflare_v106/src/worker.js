/* Worker de «AI Anesthesia & Obesity» (libro v106)
 * - Sirve la página (carpeta dist/) y expone solo tres rutas:
 *     POST /api/chat    -> proxy a la API de Anthropic (la clave vive solo aquí, como secreto)
 *     GET  /api/pubmed  -> búsqueda en PubMed (E-utilities del NCBI)
 *     GET  /api/health  -> estado (no revela la clave)
 * - Límites por IP (minuto y día) y tope global diario, con un Durable Object.
 * - CORS restringido: solo el mismo sitio y los orígenes de ALLOWED_ORIGINS.
 * No hay login ni cobro (fase posterior).
 */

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
    maxTokens: num(env.MAX_OUTPUT_TOKENS, 4096),
    maxBody: num(env.MAX_BODY_BYTES, 14 * 1024 * 1024),
    perMinute: num(env.LIMIT_PER_MINUTE, 30),
    perDay: num(env.LIMIT_PER_DAY, 300),
    globalDay: num(env.LIMIT_GLOBAL_DAY, 1500),
    allowed: String(env.ALLOWED_ORIGINS || '').split(',').map(s => s.trim()).filter(Boolean),
    apiUrl: env.ANTHROPIC_API_URL || 'https://api.anthropic.com/v1/messages',
    eutils: env.EUTILS_URL || 'https://eutils.ncbi.nlm.nih.gov/entrez/eutils',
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

async function handleChat(request, env, cfg) {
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
  return new Response(up.body, { status: 200, headers: h });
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
async function handlePubmed(request, env, cfg) {
  if (request.method !== 'GET') return fail(request, cfg, 405, 'method', 'Método no permitido');
  const u = new URL(request.url);
  const q = (u.searchParams.get('q') || '').trim().slice(0, 300);
  if (!q) return fail(request, cfg, 400, 'bad_request', 'Falta la consulta (q).');
  const n = Math.min(Math.max(parseInt(u.searchParams.get('max') || '5', 10) || 5, 1), 8);
  const from = String(parseInt(u.searchParams.get('from') || '2022', 10) || 2022);
  const lim = await checkLimits(request, env, cfg);
  if (lim) return fail(request, cfg, 429, 'rate_limited', 'Demasiadas consultas. Espere un momento.', { 'Retry-After': String(lim.retry) });
  const common = '&tool=ai-anesthesia-obesity' + (env.NCBI_EMAIL ? '&email=' + encodeURIComponent(env.NCBI_EMAIL) : '') + (env.NCBI_API_KEY ? '&api_key=' + encodeURIComponent(env.NCBI_API_KEY) : '');
  try {
    const s = await (await fetch(`${cfg.eutils}/esearch.fcgi?db=pubmed&retmode=json&sort=relevance&retmax=${n}&datetype=pdat&mindate=${from}&maxdate=3000&term=${encodeURIComponent(q)}${common}`)).json();
    const ids = ((s.esearchresult || {}).idlist || []).slice(0, n);
    if (!ids.length) return json(request, cfg, 200, { pmids: [], articulos: [] });
    const [sumR, absR] = await Promise.all([
      fetch(`${cfg.eutils}/esummary.fcgi?db=pubmed&retmode=json&id=${ids.join(',')}${common}`),
      fetch(`${cfg.eutils}/efetch.fcgi?db=pubmed&retmode=xml&rettype=abstract&id=${ids.join(',')}${common}`)]);
    const sum = (await sumR.json()).result || {};
    const abs = absR.ok ? parseAbstracts(await absR.text()) : {};
    const articulos = ids.map(id => {
      const a = sum[id] || {};
      const doi = ((a.articleids || []).find(x => x.idtype === 'doi') || {}).value || '';
      return { pmid: id, titulo: strip(a.title), autores: (a.authors || []).slice(0, 6).map(x => x.name).join(', ') + ((a.authors || []).length > 6 ? ', et al.' : ''), revista: a.fulljournalname || a.source || '', fecha: a.pubdate || '', doi, tipo: a.pubtype || [], resumen: abs[id] || '' };
    });
    return json(request, cfg, 200, { pmids: ids, articulos });
  } catch (e) { return fail(request, cfg, 502, 'pubmed_unavailable', 'PubMed no respondió. / PubMed did not respond.'); }
}

/* ---------- entrada ---------- */
export default {
  async fetch(request, env) {
    const cfg = config(env);
    const url = new URL(request.url);
    if (!url.pathname.startsWith('/api/')) return env.ASSETS ? env.ASSETS.fetch(request) : new Response('No encontrado', { status: 404 });
    if (request.method === 'OPTIONS') return new Response(null, { status: originOk(request, cfg) ? 204 : 403, headers: cors(request, cfg) });
    if (!originOk(request, cfg)) return fail(request, cfg, 403, 'origin', 'Origen no permitido.');
    if (url.pathname === '/api/health') {
      const key = cleanKey(env.ANTHROPIC_API_KEY);
      const out = { ok: true, clave_configurada: !!key, clave_longitud: key.length, clave_formato_ok: /^sk-ant-/.test(key), limites: !!env.LIMITER, modelo_chat: cfg.modelChat, modelo_imagenes: cfg.modelComplex };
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
    if (url.pathname === '/api/chat') return handleChat(request, env, cfg);
    if (url.pathname === '/api/pubmed') return handlePubmed(request, env, cfg);
    return fail(request, cfg, 404, 'not_found', 'Ruta no encontrada');
  },
};
