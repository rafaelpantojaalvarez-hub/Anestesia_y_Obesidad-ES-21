/* Worker del agente de cirugía plástica (Dr. Rafael Pantoja Álvarez y Dr. Sergio Arbelaez).
 * Esqueleto tomado de tools/agente/web/cloudflare_v106, sin memoria, dictado, videos ni análisis de imágenes.
 *   POST /api/chat    proxy a la API de Anthropic; la clave vive solo aquí, como secreto
 *   GET  /api/pubmed  búsqueda en PubMed (E-utilities del NCBI)
 *   GET  /api/health  estado, sin revelar la clave
 * Las reglas, el archivo de conocimiento y las herramientas los pone el servidor: la página no puede cambiarlos. */
import { MANUAL_VERSION, MANUAL_TEXTO, IDIOMA, HERRAMIENTAS, conocimientoTexto } from './manual.js';
import { CONOCIMIENTO } from './conocimiento.gen.js';

const ANTHROPIC_VERSION = '2023-06-01';
const BASE = MANUAL_TEXTO + '\n\n' + conocimientoTexto(CONOCIMIENTO);
/* La clave pegada desde notas puede traer espacios, saltos de línea o comillas: se limpian. */
export function cleanKey(k) { return String(k || '').replace(/[\s"'“”‘’]/g, ''); }
function num(v, d) { const n = Number(v); return Number.isFinite(n) && n > 0 ? n : d; }

export function config(env) {
  return {
    model: env.MODEL_CHAT || 'claude-sonnet-5-5',
    maxTokens: num(env.MAX_OUTPUT_TOKENS, 8192),
    maxBody: num(env.MAX_BODY_BYTES, 600000),
    perMinute: num(env.LIMIT_PER_MINUTE, 30),
    perDay: num(env.LIMIT_PER_DAY, 300),
    globalDay: num(env.LIMIT_GLOBAL_DAY, 1500),
    allowed: String(env.ALLOWED_ORIGINS || '').split(',').map(s => s.trim()).filter(Boolean),
    apiUrl: env.ANTHROPIC_API_URL || 'https://api.anthropic.com/v1/messages',
    eutils: env.EUTILS_URL || 'https://eutils.ncbi.nlm.nih.gov/entrez/eutils',
    ncbiEspera: env.NCBI_ESPERA_MS !== undefined ? Number(env.NCBI_ESPERA_MS) || 0 : 700,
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
  if (!msgs[0] || msgs[0].role !== 'user') throw new Error('el primer mensaje debe ser del usuario');
  const messages = msgs.map(m => {
    if (!m || (m.role !== 'user' && m.role !== 'assistant')) throw new Error('rol no válido');
    if (typeof m.content === 'string') return { role: m.role, content: m.content.trim() || '(sin texto)' };
    if (!Array.isArray(m.content) || m.content.length > 40) throw new Error('contenido no válido');
    const blocks = [];
    for (const b of m.content) {
      if (b && b.type === 'text') { if (String(b.text || '').trim()) blocks.push({ type: 'text', text: String(b.text) }); }
      else if (b && b.type === 'tool_use' && m.role === 'assistant') blocks.push({ type: 'tool_use', id: String(b.id), name: String(b.name), input: b.input && typeof b.input === 'object' ? b.input : {} });
      else if (b && b.type === 'tool_result' && m.role === 'user') blocks.push({ type: 'tool_result', tool_use_id: String(b.tool_use_id), content: typeof b.content === 'string' ? b.content : JSON.stringify(b.content || ''), is_error: !!b.is_error });
      else throw new Error('bloque no permitido');   // esta versión no recibe imágenes
    }
    if (!blocks.length) blocks.push({ type: 'text', text: '(sin texto)' });   // Anthropic rechaza bloques vacíos
    return { role: m.role, content: blocks };
  });
  return {
    model: cfg.model, max_tokens: cfg.maxTokens, stream: true, messages, tools: HERRAMIENTAS,
    system: [{ type: 'text', text: BASE, cache_control: { type: 'ephemeral' } }, { type: 'text', text: body.idioma === 'en' ? IDIOMA.en : IDIOMA.es }],
  };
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

/* ---------- PubMed ---------- */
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
  const common = '&tool=agente-cirugia-plastica' + (env.NCBI_EMAIL ? '&email=' + encodeURIComponent(env.NCBI_EMAIL) : '') + (env.NCBI_API_KEY ? '&api_key=' + encodeURIComponent(env.NCBI_API_KEY) : '');
  // NCBI limita a ~3 consultas/s por IP (y los Workers comparten IPs): se reintenta con espera corta y las tres consultas van en fila, no en paralelo.
  const esperar = ms => new Promise(r => setTimeout(r, ms));
  async function ncbi(url, comoJson, valido) {
    for (let intento = 0; intento < 3; intento++) {
      try {
        const r = await fetch(url, { headers: { 'User-Agent': 'agente-cirugia-plastica/1.0 (educational medical tool)' } });
        if (r.ok) { const cuerpo = comoJson ? await r.json() : await r.text(); if (!valido || valido(cuerpo)) return cuerpo; }
      } catch (e) { /* se reintenta */ }
      await esperar(cfg.ncbiEspera * (intento + 1));
    }
    return null;
  }
  try {
    const buscar = t => ncbi(`${cfg.eutils}/esearch.fcgi?db=pubmed&retmode=json&sort=relevance&retmax=${n}&datetype=pdat&mindate=${from}&maxdate=3000&term=${encodeURIComponent(t)}${common}`, true, x => !!(x && x.esearchresult));
    const s = await buscar(q);
    if (!s) return fail(request, cfg, 502, 'pubmed_unavailable', 'PubMed no respondió bien (posible límite de consultas). / PubMed did not respond properly.');
    const ids = ((s.esearchresult || {}).idlist || []).slice(0, n);
    if (!ids.length) return json(request, cfg, 200, { pmids: [], articulos: [] });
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
    return json(request, cfg, 200, { pmids: ids, articulos });
  } catch (e) { return fail(request, cfg, 502, 'pubmed_unavailable', 'PubMed no respondió. / PubMed did not respond.'); }
}

export default {
  async fetch(request, env) {
    const cfg = config(env);
    const url = new URL(request.url);
    if (!url.pathname.startsWith('/api/')) return env.ASSETS ? env.ASSETS.fetch(request) : new Response('No encontrado', { status: 404 });
    if (request.method === 'OPTIONS') return new Response(null, { status: originOk(request, cfg) ? 204 : 403, headers: cors(request, cfg) });
    if (!originOk(request, cfg)) return fail(request, cfg, 403, 'origin', 'Origen no permitido.');
    if (url.pathname === '/api/health') {
      return json(request, cfg, 200, { ok: true, clave_configurada: !!cleanKey(env.ANTHROPIC_API_KEY), limites: !!env.LIMITER, modelo: cfg.model, manual_version: MANUAL_VERSION, conocimiento_version: CONOCIMIENTO.version, conocimiento_estado: CONOCIMIENTO.estado });
    }
    if (url.pathname === '/api/chat') return handleChat(request, env, cfg);
    if (url.pathname === '/api/pubmed') return handlePubmed(request, env, cfg);
    return fail(request, cfg, 404, 'not_found', 'Ruta no encontrada');
  },
};
