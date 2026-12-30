/* Worker del agente de cirugía plástica (Dr. Rafael Pantoja Álvarez y Dr. Sergio Arbelaez).
 * Esqueleto tomado de tools/agente/web/cloudflare_v106.
 *   POST /api/chat         proxy a la API de Anthropic; la clave vive solo aquí, como secreto
 *   POST /api/analizar     interpretación de imágenes: 3 lecturas en paralelo y consenso por código
 *   GET  /api/pubmed       PubMed (E-utilities del NCBI); fuente=jama|cochrane filtra por revista
 *   GET  /api/ensayos      ClinicalTrials.gov, solo lectura
 *   GET  /api/imagen-web   fotos con licencia libre de Wikimedia Commons
 *   POST /api/transcribir  dictado (Workers AI Whisper); el audio no se guarda
 *   /api/memoria           GET ?q= lectura; con la clave de los autores: POST guarda, GET ?lista=1 y DELETE ?id=
 *   GET  /api/health       estado, sin revelar claves
 * Las reglas, el archivo de conocimiento y las herramientas los pone el servidor: la página no puede cambiarlos. */
import { MANUAL_VERSION, MANUAL_TEXTO, IDIOMA, HERRAMIENTAS, CALCULAR, conocimientoTexto } from './manual.js';
import { TIPOS, MAX_IMAGENES, REGLAS_IMAGEN, esquema, consenso, bloqueImagen } from './imagenes.js';
import { Memoria, datosPaciente } from './memoria.js';
import { CONOCIMIENTO } from './conocimiento.gen.js';

export { Memoria };
const ANTHROPIC_VERSION = '2023-06-01';
const KB_TEXTO = conocimientoTexto(CONOCIMIENTO), BASE = MANUAL_TEXTO + '\n\n' + KB_TEXTO;
const IDS = new Set(CONOCIMIENTO.temas.flatMap(t => t.datos.map(d => d.id)));
const AGENTE = { 'User-Agent': 'agente-cirugia-plastica/1.0 (educational medical tool)', 'Accept': 'application/json' };
/* La clave pegada desde notas puede traer espacios, saltos de línea o comillas: se limpian. */
export function cleanKey(k) { return String(k || '').replace(/[\s"'“”‘’]/g, ''); }
function num(v, d) { const n = Number(v); return Number.isFinite(n) && n > 0 ? n : d; }

export function config(env) {
  return {
    model: env.MODEL_CHAT || 'claude-sonnet-5-5',
    maxTokens: num(env.MAX_OUTPUT_TOKENS, 8192),
    maxBody: num(env.MAX_BODY_BYTES, 9000000),   // con imágenes; el texto tiene su propio tope
    maxTexto: 600000,
    lecturas: num(env.LECTURAS_IMAGEN, 3),
    perMinute: num(env.LIMIT_PER_MINUTE, 30),
    perDay: num(env.LIMIT_PER_DAY, 300),
    globalDay: num(env.LIMIT_GLOBAL_DAY, 1500),
    allowed: String(env.ALLOWED_ORIGINS || '').split(',').map(s => s.trim()).filter(Boolean),
    apiUrl: env.ANTHROPIC_API_URL || 'https://api.anthropic.com/v1/messages',
    ctgov: env.CTGOV_URL || 'https://clinicaltrials.gov/api/v2',
    commons: env.COMMONS_URL || 'https://commons.wikimedia.org/w/api.php',
    memAdmin: cleanKey(env.MEMORIA_ADMIN),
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
    h['Access-Control-Allow-Methods'] = 'GET, POST, DELETE, OPTIONS';
    h['Access-Control-Allow-Headers'] = 'Content-Type, Authorization';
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
      if (count + (w.n || 1) > w.limit) { ok = false; retry = Math.max(retry, (slot + 1) * w.seconds - now); }
    }
    if (ok) {
      for (const w of windows) {
        const slot = Math.floor(now / w.seconds), cur = data[w.name];
        data[w.name] = { slot, count: (cur && cur.slot === slot ? cur.count : 0) + (w.n || 1) };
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
export async function checkLimits(request, env, cfg, n = 1) {
  if (!env.LIMITER) return null;
  const ip = request.headers.get('CF-Connecting-IP') || 'sin-ip';
  const day = new Date().toISOString().slice(0, 10);
  const mine = await ask(env, 'ip:' + await sha(ip), [
    { name: 'm', seconds: 60, limit: cfg.perMinute, n },
    { name: 'd' + day, seconds: 86400, limit: cfg.perDay, n }]);
  if (!mine.ok) return { scope: 'ip', retry: mine.retry };
  const glob = await ask(env, 'global', [{ name: 'g' + day, seconds: 86400, limit: cfg.globalDay, n }]);
  if (!glob.ok) return { scope: 'global', retry: glob.retry };
  return null;
}

/* ---------- validación del cuerpo de /api/chat ---------- */
export function sanitizeChat(body, cfg) {
  if (!body || typeof body !== 'object') throw new Error('cuerpo no válido');
  const msgs = body.messages;
  if (!Array.isArray(msgs) || !msgs.length || msgs.length > 60) throw new Error('messages no válido');
  if (!msgs[0] || msgs[0].role !== 'user') throw new Error('el primer mensaje debe ser del usuario');
  let imagenes = 0, texto = 0;
  const messages = msgs.map(m => {
    if (!m || (m.role !== 'user' && m.role !== 'assistant')) throw new Error('rol no válido');
    if (typeof m.content === 'string') return { role: m.role, content: m.content.trim() || '(sin texto)' };
    if (!Array.isArray(m.content) || m.content.length > 40) throw new Error('contenido no válido');
    const blocks = [];
    for (const b of m.content) {
      if (b && b.type === 'text') { if (String(b.text || '').trim()) blocks.push({ type: 'text', text: String(b.text) }); }
      else if (b && b.type === 'tool_use' && m.role === 'assistant') blocks.push({ type: 'tool_use', id: String(b.id), name: String(b.name), input: b.input && typeof b.input === 'object' ? b.input : {} });
      else if (b && b.type === 'tool_result' && m.role === 'user') blocks.push({ type: 'tool_result', tool_use_id: String(b.tool_use_id), content: typeof b.content === 'string' ? b.content : JSON.stringify(b.content || ''), is_error: !!b.is_error });
      else if (b && b.type === 'image' && m.role === 'user') { if (++imagenes > MAX_IMAGENES) throw new Error('demasiadas imágenes'); blocks.push(bloqueImagen(b)); }
      else throw new Error('bloque no permitido');
    }
    if (!blocks.length) blocks.push({ type: 'text', text: '(sin texto)' });   // Anthropic rechaza bloques vacíos
    return { role: m.role, content: blocks };
  });
  for (const m of messages) texto += typeof m.content === 'string' ? m.content.length : m.content.reduce((n, b) => n + (b.type === 'image' ? 0 : JSON.stringify(b).length), 0);
  if (texto > cfg.maxTexto) throw new Error('texto demasiado largo');
  return {
    model: cfg.model, max_tokens: cfg.maxTokens, stream: true, messages, tools: body.calculadoras === true ? HERRAMIENTAS.concat(CALCULAR) : HERRAMIENTAS,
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

const SATURADO = ['Se alcanzó el límite diario de uso de la herramienta. Vuelva a intentarlo mañana. / The tool reached its daily usage limit. Try again tomorrow.', 'Demasiadas consultas desde este dispositivo. Espere un momento. / Too many queries from this device. Please wait.'];
function limitado(request, cfg, lim) { return fail(request, cfg, 429, 'rate_limited', SATURADO[lim.scope === 'global' ? 0 : 1], { 'Retry-After': String(lim.retry) }); }
/* Comprobaciones comunes de las rutas que gastan IA. Devuelve {raw} o {mal: Response}. */
async function entradaIA(request, env, cfg) {
  if (request.method !== 'POST') return { mal: fail(request, cfg, 405, 'method', 'Método no permitido') };
  if (!cleanKey(env.ANTHROPIC_API_KEY)) return { mal: fail(request, cfg, 500, 'not_configured', 'Falta configurar la clave de la IA en el servidor (secreto ANTHROPIC_API_KEY). / The AI key is not configured.') };
  if (Number(request.headers.get('Content-Length') || 0) > cfg.maxBody) return { mal: fail(request, cfg, 413, 'too_large', 'La solicitud es demasiado grande.') };
  const raw = await request.text();
  return raw.length > cfg.maxBody ? { mal: fail(request, cfg, 413, 'too_large', 'La solicitud es demasiado grande.') } : { raw };
}
function llamaIA(env, cfg, body) { return fetch(cfg.apiUrl, { method: 'POST', headers: { 'Content-Type': 'application/json', 'x-api-key': cleanKey(env.ANTHROPIC_API_KEY), 'anthropic-version': ANTHROPIC_VERSION }, body: JSON.stringify(body) }); }

async function handleChat(request, env, cfg) {
  const { raw, mal } = await entradaIA(request, env, cfg); if (mal) return mal;
  let body;
  try { body = sanitizeChat(JSON.parse(raw), cfg); } catch (e) { return fail(request, cfg, 400, 'bad_request', 'Solicitud no válida: ' + e.message); }
  const lim = await checkLimits(request, env, cfg);
  if (lim) return limitado(request, cfg, lim);
  let up;
  try {
    up = await llamaIA(env, cfg, body);
  } catch (e) { return fail(request, cfg, 502, 'overloaded', 'No se pudo contactar el servicio de IA. / Could not reach the AI service.'); }
  if (!up.ok) { const m = mapUpstream(up.status, await up.text()); return fail(request, cfg, m.status, m.code, m.message, null, { upstream_status: m.upstream_status, upstream_type: m.upstream_type, upstream_message: m.upstream_message }); }
  const h = Object.assign({ 'Content-Type': up.headers.get('Content-Type') || 'application/json', 'Cache-Control': 'no-store' }, cors(request, cfg));
  return new Response(up.body, { status: 200, headers: h });
}

/* ---------- interpretación de imágenes ---------- */
/* Responde línea por línea (JSON) para que la conexión del teléfono no se corte: {hechas, total}… y al final {informe} o {error}. */
async function handleAnalizar(request, env, cfg) {
  const { raw, mal } = await entradaIA(request, env, cfg); if (mal) return mal;
  let b, imgs;
  try {
    b = JSON.parse(raw);
    if (!Array.isArray(b.imagenes) || !b.imagenes.length || b.imagenes.length > MAX_IMAGENES) throw new Error('envíe de 1 a ' + MAX_IMAGENES + ' imágenes');
    imgs = b.imagenes.map(bloqueImagen);
  } catch (e) { return fail(request, cfg, 400, 'bad_request', 'Solicitud no válida: ' + e.message); }
  const tipo = Object.hasOwn(TIPOS, b.tipo) ? b.tipo : 'auto', idioma = b.idioma === 'en' ? 'en' : 'es', n = tipo === 'doc' ? 1 : cfg.lecturas;
  const lim = await checkLimits(request, env, cfg, n); if (lim) return limitado(request, cfg, lim);
  let corr = [];
  if (env.MEMORIA) try { corr = (await memoria(env, 'correcciones')).correcciones; } catch (e) { /* sin correcciones */ }
  const pregunta = String(b.pregunta || '').trim().slice(0, 12000);
  const texto = `Se adjuntan ${imgs.length} imagen(es)` + (b.video === true ? '. Son fotogramas consecutivos de un mismo video: compáralos' : '') + `. Tipo indicado: ${TIPOS[tipo][0]}.\n`
    + (tipo === 'auto' ? 'Enfoques y códigos por tipo:\n' + Object.entries(TIPOS).filter(([k]) => k !== 'auto').map(([k, t]) => `- ${k} (${t[0]}): ${t[2]} Códigos: ${t[3].join(', ')}, otro.`).join('\n') : `Enfoque: ${TIPOS[tipo][2]} Códigos: ${TIPOS[tipo][3].join(', ')}, otro.`)
    + (corr.length ? '\n\nCORRECCIONES DE LOS AUTORES a lecturas anteriores (otros pacientes; úsalas para no repetir el error, no como dato de este caso):\n' + corr.map(c => `- La IA dijo «${c.dx_ia || 'sin registrar'}»; lo correcto era «${c.dx}». ${c.nota}`).join('\n') : '')
    + '\n\nPregunta o datos del usuario: ' + (pregunta || '(ninguna)') + '\nEscribe los textos en ' + (idioma === 'en' ? 'inglés' : 'español') + '.';
  const body = { model: env.MODEL_IMAGEN || cfg.model, max_tokens: 16000, system: [{ type: 'text', text: REGLAS_IMAGEN + '\n\n' + KB_TEXTO, cache_control: { type: 'ephemeral' } }],
    messages: [{ role: 'user', content: [...imgs, { type: 'text', text: texto }] }], output_config: { effort: 'high', format: { type: 'json_schema', schema: esquema(tipo) } } };
  const { readable, writable } = new TransformStream(), w = writable.getWriter(), enc = new TextEncoder(), esc = o => w.write(enc.encode(JSON.stringify(o) + '\n')).catch(() => {});
  (async () => {
    let hechas = 0, error = null; const buenas = [], tic = setInterval(() => esc({ hechas, total: n }), 5000);
    esc({ hechas, total: n });
    await Promise.all(Array.from({ length: n }, async () => {
      try {
        const r = await llamaIA(env, cfg, body), t = await r.text();
        if (!r.ok) error = mapUpstream(r.status, t);
        else { const j = JSON.parse(t); if (j.stop_reason === 'refusal') error = { code: 'refusal', message: 'La IA no quiso interpretar esta imagen. / The AI declined to interpret this image.' }; else if (j.stop_reason === 'end_turn') buenas.push(JSON.parse(j.content.filter(c => c.type === 'text').map(c => c.text).join(''))); }
      } catch (e) { /* esta lectura no llegó */ }
      hechas++; esc({ hechas, total: n });
    }));
    clearInterval(tic);
    if (buenas.length) esc({ informe: consenso(buenas, n, tipo, idioma, IDS) });
    else esc({ error: { code: error ? error.code : 'overloaded', message: error ? error.message : 'La IA no pudo leer la imagen. Intente de nuevo.' } });
    w.close().catch(() => {});
  })();
  return new Response(readable, { status: 200, headers: Object.assign({ 'Content-Type': 'application/x-ndjson; charset=utf-8', 'Cache-Control': 'no-store' }, cors(request, cfg)) });
}

/* ---------- memoria de los autores ---------- */
async function memoria(env, op, a) { const r = await env.MEMORIA.get(env.MEMORIA.idFromName('global')).fetch('https://memoria/', { method: 'POST', body: JSON.stringify({ op, a }) }); return r.json(); }
const memActiva = (env, cfg) => !!env.MEMORIA && cfg.memAdmin.length >= 16;
async function handleMemoria(request, env, cfg) {
  if (!memActiva(env, cfg)) return fail(request, cfg, 501, 'memoria_off', 'La memoria no está activada en el servidor.');
  const u = new URL(request.url), q = (u.searchParams.get('q') || '').trim().slice(0, 300);
  const lim = await checkLimits(request, env, cfg); if (lim) return limitado(request, cfg, lim);
  if (request.method === 'GET' && q) return json(request, cfg, 200, await memoria(env, 'buscar', { q }));
  const clave = cleanKey((request.headers.get('Authorization') || '').replace(/^Bearer\s+/i, ''));
  if (await sha('adm:' + clave) !== await sha('adm:' + cfg.memAdmin)) return fail(request, cfg, 401, 'unauthorized', 'La clave de los autores no es correcta.');
  if (request.method === 'GET') return json(request, cfg, 200, await memoria(env, 'listar'));
  if (request.method === 'DELETE') return json(request, cfg, 200, await memoria(env, 'borrar', { id: u.searchParams.get('id') || '' }));
  if (request.method !== 'POST') return fail(request, cfg, 405, 'method', 'Método no permitido');
  let b; try { b = JSON.parse(await request.text()); } catch (e) { return fail(request, cfg, 400, 'bad_request', 'Cuerpo no válido.'); }
  const tipo = b.tipo === 'correccion' ? 'correccion' : 'nota', titulo = String(b.titulo || '').trim(), texto = String(b.texto || '').trim();
  if (titulo.length < 5 || titulo.length > 300) return fail(request, cfg, 400, 'bad_request', 'Escriba un título de 5 a 300 letras.');
  if (tipo === 'nota' && texto.length < 40 || texto.length > 20000) return fail(request, cfg, 400, 'bad_request', 'El texto debe tener de 40 a 20.000 letras.');
  const hp = datosPaciente(titulo + '\n' + texto); if (hp) return fail(request, cfg, 400, 'datos_paciente', 'El texto parece identificar al paciente («' + hp + '»). Quítelo y guarde de nuevo.');
  return json(request, cfg, 200, await memoria(env, 'guardar', { tipo, titulo, texto, dx_ia: String(b.dx_ia || '').slice(0, 300) }));
}

/* ---------- dictado ---------- */
async function handleTranscribir(request, env, cfg) {
  if (request.method !== 'POST') return fail(request, cfg, 405, 'method', 'Método no permitido');
  if (!env.AI) return fail(request, cfg, 501, 'dictado_off', 'El dictado no está activado en el servidor.');
  if (Number(request.headers.get('Content-Length') || 0) > 6000000) return fail(request, cfg, 413, 'too_large', 'El audio es demasiado largo.');
  const lim = await checkLimits(request, env, cfg); if (lim) return limitado(request, cfg, lim);
  const buf = new Uint8Array(await request.arrayBuffer());
  if (buf.length < 2000 || buf.length > 6000000) return fail(request, cfg, 400, 'audio', 'Audio no válido.');
  let bin = ''; for (let i = 0; i < buf.length; i += 0x8000) bin += String.fromCharCode.apply(null, buf.subarray(i, i + 0x8000));
  const en = new URL(request.url).searchParams.get('lang') === 'en';
  try {
    const o = await env.AI.run('@cf/openai/whisper-large-v3-turbo', { audio: btoa(bin), task: 'transcribe', language: en ? 'en' : 'es', vad_filter: true, condition_on_previous_text: false,
      initial_prompt: en ? 'Plastic surgery consultation: liposuction, tumescent, abdominoplasty, lipofilling, hemoglobin, Caprini, enoxaparin, lidocaine, tranexamic acid, seroma, flap.' : 'Consulta de cirugía plástica: liposucción, tumescente, abdominoplastia, lipoinyección, hemoglobina, Caprini, enoxaparina, lidocaína, ácido tranexámico, seroma, colgajo.' });
    return json(request, cfg, 200, { texto: String((o && o.text) || '').trim() });
  } catch (e) { return fail(request, cfg, 502, 'dictado_error', 'No se pudo transcribir el audio.'); }
}

/* ---------- ClinicalTrials.gov y Wikimedia Commons ---------- */
/* Consulta común: GET con ?q= y sin datos que identifiquen al paciente. Devuelve {q, u} o {mal}. */
async function entradaBusqueda(request, env, cfg) {
  if (request.method !== 'GET') return { mal: fail(request, cfg, 405, 'method', 'Método no permitido') };
  const u = new URL(request.url), q = (u.searchParams.get('q') || '').trim().slice(0, 300);
  if (q.length < 3) return { mal: fail(request, cfg, 400, 'bad_request', 'Falta la consulta (q).') };
  if (datosPaciente(q)) return { mal: fail(request, cfg, 400, 'datos_paciente', 'La consulta parece identificar a un paciente.') };
  const lim = await checkLimits(request, env, cfg); return lim ? { mal: limitado(request, cfg, lim) } : { q, u };
}
async function handleEnsayos(request, env, cfg) {
  const { q, mal } = await entradaBusqueda(request, env, cfg); if (mal) return mal;
  try {
    const campos = 'NCTId|BriefTitle|OverallStatus|Phase|StudyType|Condition|InterventionName|LeadSponsorName|StartDate|PrimaryCompletionDate|BriefSummary';
    const r = await fetch(`${cfg.ctgov}/studies?query.term=${encodeURIComponent(q)}&pageSize=6&format=json&countTotal=true&fields=${encodeURIComponent(campos)}`, { headers: AGENTE });
    if (!r.ok) return fail(request, cfg, 502, 'ensayos_unavailable', 'ClinicalTrials.gov no respondió (HTTP ' + r.status + ').');
    const j = await r.json();
    const ensayos = (j.studies || []).map(st => {
      const p = st.protocolSection || {}, id = p.identificationModule || {}, es = p.statusModule || {}, di = p.designModule || {};
      return { nct: String(id.nctId || ''), titulo: String(id.briefTitle || '').slice(0, 220), estado: String(es.overallStatus || ''), tipo: String(di.studyType || ''), fases: di.phases || [], condiciones: ((p.conditionsModule || {}).conditions || []).slice(0, 6),
        intervenciones: ((p.armsInterventionsModule || {}).interventions || []).slice(0, 6).map(x => String(x.name || '')), patrocinador: String((((p.sponsorCollaboratorsModule || {}).leadSponsor) || {}).name || ''), inicio: String((es.startDateStruct || {}).date || ''), fin_primario: String((es.primaryCompletionDateStruct || {}).date || ''), resumen: String((p.descriptionModule || {}).briefSummary || '').replace(/\s+/g, ' ').slice(0, 500) };
    }).filter(x => /^NCT\d{8}$/.test(x.nct));
    return json(request, cfg, 200, { fuente: 'ClinicalTrials.gov', total: Number(j.totalCount) || ensayos.length, ensayos });
  } catch (e) { return fail(request, cfg, 502, 'ensayos_unavailable', 'ClinicalTrials.gov no respondió.'); }
}
async function handleImagenWeb(request, env, cfg) {
  const { q, mal } = await entradaBusqueda(request, env, cfg); if (mal) return mal;
  try {
    for (const c of [q + ' filetype:bitmap', q]) {   // el filtro a veces deja la lista vacía: se repite sin él
      const r = await fetch(`${cfg.commons}?action=query&format=json&formatversion=2&generator=search&gsrnamespace=6&gsrlimit=15&gsrsearch=${encodeURIComponent(c)}&prop=imageinfo&iiprop=url|mime|extmetadata&iiurlwidth=640&iiextmetadatafilter=Artist|LicenseShortName`, { headers: AGENTE });
      const j = r.ok ? await r.json() : { error: true };
      if (j.error) return fail(request, cfg, 502, 'imagenes_unavailable', 'Wikimedia Commons no respondió bien.');
      const imagenes = ((j.query || {}).pages || []).sort((a, b) => (a.index || 0) - (b.index || 0)).map(p => {
        const i = (p.imageinfo || [])[0] || {}, m = i.extmetadata || {};
        return { titulo: strip(String(p.title || '').replace(/^File:/, '').replace(/\.[a-z]{3,4}$/i, '')).slice(0, 160), imagen: i.thumburl || i.url || '', pagina: i.descriptionurl || '', autor: strip((m.Artist || {}).value).slice(0, 120), licencia: strip((m.LicenseShortName || {}).value).slice(0, 60), mime: i.mime };
      }).filter(x => /^image\/(jpeg|png)$/.test(x.mime) && /^https:\/\/upload\.wikimedia\.org\//.test(x.imagen) && /^https:\/\/commons\.wikimedia\.org\//.test(x.pagina)).slice(0, 4);
      if (imagenes.length) return json(request, cfg, 200, { fuente: 'Wikimedia Commons', imagenes });
    }
    return json(request, cfg, 200, { fuente: 'Wikimedia Commons', imagenes: [] });
  } catch (e) { return fail(request, cfg, 502, 'imagenes_unavailable', 'Wikimedia Commons no respondió.'); }
}

/* ---------- PubMed ---------- */
/* JAMA y Cochrane no tienen API abierta: se buscan sus títulos y resúmenes dentro de PubMed. */
const REVISTAS = {
  cochrane: '"Cochrane Database Syst Rev"[Journal]',
  jama: '(' + ['JAMA', 'JAMA Netw Open', 'JAMA Surg', 'JAMA Facial Plast Surg', 'JAMA Dermatol', 'JAMA Otolaryngol Head Neck Surg', 'JAMA Intern Med', 'JAMA Oncol'].map(x => `"${x}"[Journal]`).join(' OR ') + ')',
};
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
  const fuente = String(u.searchParams.get('fuente') || '').toLowerCase();
  if (fuente && !Object.hasOwn(REVISTAS, fuente)) return fail(request, cfg, 400, 'bad_request', 'fuente no válida (jama o cochrane).');
  const lim = await checkLimits(request, env, cfg); if (lim) return limitado(request, cfg, lim);
  const common = '&tool=agente-cirugia-plastica' + (env.NCBI_EMAIL ? '&email=' + encodeURIComponent(env.NCBI_EMAIL) : '') + (env.NCBI_API_KEY ? '&api_key=' + encodeURIComponent(env.NCBI_API_KEY) : '');
  // NCBI limita a ~3 consultas/s por IP (y los Workers comparten IPs): se reintenta con espera corta y las tres consultas van en fila, no en paralelo.
  const esperar = ms => new Promise(r => setTimeout(r, ms));
  async function ncbi(url, comoJson, valido) {
    for (let intento = 0; intento < 3; intento++) {
      try {
        const r = await fetch(url, { headers: { 'User-Agent': AGENTE['User-Agent'] } });
        if (r.ok) { const cuerpo = comoJson ? await r.json() : await r.text(); if (!valido || valido(cuerpo)) return cuerpo; }
      } catch (e) { /* se reintenta */ }
      await esperar(cfg.ncbiEspera * (intento + 1));
    }
    return null;
  }
  try {
    const buscar = t => ncbi(`${cfg.eutils}/esearch.fcgi?db=pubmed&retmode=json&sort=relevance&retmax=${n}&datetype=pdat&mindate=${from}&maxdate=3000&term=${encodeURIComponent(t)}${common}`, true, x => !!(x && x.esearchresult));
    const s = await buscar(fuente ? REVISTAS[fuente] + ' AND (' + q + ')' : q);
    if (!s) return fail(request, cfg, 502, 'pubmed_unavailable', 'PubMed no respondió bien (posible límite de consultas). / PubMed did not respond properly.');
    let ids = ((s.esearchresult || {}).idlist || []).slice(0, n);
    let aviso;
    if (!ids.length && fuente) {   // PubMed exige todas las palabras: se repite con las dos más específicas y se avisa
      const dos = Array.from(new Set(q.split(/[^\p{L}\d-]+/u).filter(w => w.length > 2 && !/^(and|or|not|the|for|with|after|during)$/i.test(w)))).sort((a, b) => b.length - a.length).slice(0, 2);
      const s2 = dos.length === 2 ? await buscar(REVISTAS[fuente] + ' AND (' + dos.join(' AND ') + ')') : null;
      ids = (((s2 || {}).esearchresult || {}).idlist || []).slice(0, n);
      if (ids.length) aviso = 'Búsqueda aproximada: coinciden solo «' + dos.join('» y «') + '». Verifique la relevancia.';
    }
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
    return json(request, cfg, 200, { pmids: ids, articulos, aviso });
  } catch (e) { return fail(request, cfg, 502, 'pubmed_unavailable', 'PubMed no respondió. / PubMed did not respond.'); }
}

const RUTAS = { '/api/chat': handleChat, '/api/analizar': handleAnalizar, '/api/pubmed': handlePubmed, '/api/ensayos': handleEnsayos, '/api/imagen-web': handleImagenWeb, '/api/transcribir': handleTranscribir, '/api/memoria': handleMemoria };

export default {
  async fetch(request, env) {
    const cfg = config(env);
    const url = new URL(request.url);
    if (!url.pathname.startsWith('/api/')) return env.ASSETS ? env.ASSETS.fetch(request) : new Response('No encontrado', { status: 404 });
    if (request.method === 'OPTIONS') return new Response(null, { status: originOk(request, cfg) ? 204 : 403, headers: cors(request, cfg) });
    if (!originOk(request, cfg)) return fail(request, cfg, 403, 'origin', 'Origen no permitido.');
    if (url.pathname === '/api/health') {
      return json(request, cfg, 200, { ok: true, clave_configurada: !!cleanKey(env.ANTHROPIC_API_KEY), limites: !!env.LIMITER, dictado: !!env.AI, memoria: memActiva(env, cfg), imagenes: true, modelo: cfg.model, manual_version: MANUAL_VERSION, conocimiento_version: CONOCIMIENTO.version, conocimiento_estado: CONOCIMIENTO.estado });
    }
    const ruta = RUTAS[url.pathname]; if (ruta) return ruta(request, env, cfg);
    return fail(request, cfg, 404, 'not_found', 'Ruta no encontrada');
  },
};
