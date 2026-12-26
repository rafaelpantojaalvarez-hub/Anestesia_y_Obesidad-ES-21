// Pruebas del Worker con un servidor falso (sin clave real). Ejecutar: node test/worker.test.mjs
import assert from 'node:assert/strict';
import worker, { Limiter, sanitizeChat, config, parseAbstracts, originOk } from '../src/worker.js';
import { start, LOG, ULTIMO_TERM } from './mock_upstream.mjs';

const srv = await start(8799);
const base = 'http://127.0.0.1:8799';
// DO falso en memoria (mismo código de Limiter)
const mem = new Map();
const LIMITER = { idFromName: n => n, get: n => ({ fetch: (u, init) => { if (!mem.has(n)) { const st = {}; mem.set(n, new Limiter({ storage: { get: async k => st[k], put: async (k, v) => { st[k] = v; } } })); } return mem.get(n).fetch(new Request(u, init)); } }) };
const env = { ANTHROPIC_API_KEY: 'sk-ant-FAKE', ANTHROPIC_API_URL: base + '/v1/messages', EUTILS_URL: base, CTGOV_URL: base, COMMONS_URL: base + '/w/api.php', NCBI_ESPERA_MS: '5', LIMITER, LIMIT_PER_MINUTE: '5', LIMIT_PER_DAY: '50', LIMIT_GLOBAL_DAY: '1000', MODEL_CHAT: 'claude-sonnet-5-5', MODEL_COMPLEX: 'claude-opus-5-5' };
const U = 'https://app.example.workers.dev';
const chat = (body, hdr = {}, e = env) => worker.fetch(new Request(U + '/api/chat', { method: 'POST', headers: Object.assign({ 'Content-Type': 'application/json', 'CF-Connecting-IP': '1.2.3.4' }, hdr), body: JSON.stringify(body) }), e);
let n = 0; const ok = (m) => console.log('ok', ++n, m);

// health no revela la clave
let r = await worker.fetch(new Request(U + '/api/health'), env); let j = await r.json();
assert.equal(j.clave_configurada, true); assert.ok(!JSON.stringify(j).includes('FAKE')); ok('health');

// chat no-stream: usa la clave del servidor y el modelo elegido por el servidor (no por el cliente)
r = await chat({ tier: 'complex', model: 'claude-hacker', max_tokens: 99999, messages: [{ role: 'user', content: 'hola' }] });
assert.equal(r.status, 200);
let L = LOG.at(-1); assert.equal(L.key, 'sk-ant-FAKE'); assert.equal(L.body.model, 'claude-opus-5-5'); assert.equal(L.body.max_tokens, 8192); assert.equal(L.ver, '2023-06-01'); ok('proxy: clave + modelo + tope de tokens');

// campos no permitidos se descartan
assert.ok(!('model' in sanitizeChat({ model: 'x', messages: [{ role: 'user', content: 'a' }] }, config({}))) || sanitizeChat({ model: 'x', messages: [{ role: 'user', content: 'a' }] }, config({})).model === 'claude-sonnet-5-5'); ok('sanitize: modelo no elegible');
assert.throws(() => sanitizeChat({ messages: [{ role: 'system', content: 'x' }] }, config({}))); 
assert.throws(() => sanitizeChat({ messages: [{ role: 'user', content: [{ type: 'document' }] }] }, config({})));
assert.throws(() => sanitizeChat({ messages: [{ role: 'user', content: [{ type: 'image', source: { type: 'url', url: 'http://x' } }] }] }, config({}))); ok('sanitize: roles, bloques e imágenes por URL rechazados');

// stream SSE pasa tal cual
r = await chat({ stream: true, tools: [{ name: 'buscar_libro', description: 'd', input_schema: { type: 'object' } }], messages: [{ role: 'user', content: 'x' }] });
let t = await r.text(); assert.match(t, /tool_use/); assert.match(r.headers.get('content-type'), /event-stream/); ok('stream SSE');

// sin clave
r = await chat({ messages: [{ role: 'user', content: 'x' }] }, {}, Object.assign({}, env, { ANTHROPIC_API_KEY: '' })); assert.equal(r.status, 500); assert.equal((await r.json()).error.code, 'not_configured'); ok('sin clave -> not_configured');
// clave mala del servidor -> 502 server_key sin filtrar detalle
r = await chat({ messages: [{ role: 'user', content: 'x' }] }, {}, Object.assign({}, env, { ANTHROPIC_API_KEY: 'mala' })); j = await r.json(); assert.equal(r.status, 502); assert.equal(j.error.code, 'server_key'); ok('clave inválida -> server_key');

// CORS / origen
r = await chat({ messages: [{ role: 'user', content: 'x' }] }, { Origin: 'https://malo.example' }); assert.equal(r.status, 403); ok('origen ajeno bloqueado');
r = await chat({ messages: [{ role: 'user', content: 'x' }] }, { Origin: U }); assert.equal(r.status, 200); assert.equal(r.headers.get('access-control-allow-origin'), U); ok('mismo origen permitido');
r = await chat({ messages: [{ role: 'user', content: 'x' }] }, { Origin: 'https://otro.ok' }, Object.assign({}, env, { ALLOWED_ORIGINS: 'https://otro.ok, https://x.y' })); assert.equal(r.status, 200); assert.equal(r.headers.get('access-control-allow-origin'), 'https://otro.ok'); ok('origen de la lista permitido');
r = await worker.fetch(new Request(U + '/api/chat', { method: 'OPTIONS', headers: { Origin: 'https://malo.example' } }), env); assert.equal(r.status, 403); ok('preflight ajeno 403');

// cuerpo grande
r = await chat({ messages: [{ role: 'user', content: 'x'.repeat(200) }] }, {}, Object.assign({}, env, { MAX_BODY_BYTES: '100' })); assert.equal(r.status, 413); ok('cuerpo demasiado grande 413');

// límites por minuto (5) para una IP nueva
let st = []; for (let i = 0; i < 7; i++) st.push((await chat({ messages: [{ role: 'user', content: 'x' }] }, { 'CF-Connecting-IP': '9.9.9.9' })).status);
assert.deepEqual(st, [200, 200, 200, 200, 200, 429, 429]); r = await chat({ messages: [{ role: 'user', content: 'x' }] }, { 'CF-Connecting-IP': '9.9.9.9' }); assert.ok(Number(r.headers.get('retry-after')) > 0); ok('límite por minuto por IP (429 + Retry-After); otra IP no se afecta');
r = await chat({ messages: [{ role: 'user', content: 'x' }] }, { 'CF-Connecting-IP': '8.8.8.8' }); assert.equal(r.status, 200);
// tope global
const env2 = Object.assign({}, env, { LIMIT_GLOBAL_DAY: '2', LIMITER: Object.assign({}, LIMITER, { idFromName: n => 'T2' + n }) });
st = []; for (let i = 0; i < 4; i++) st.push((await chat({ messages: [{ role: 'user', content: 'x' }] }, { 'CF-Connecting-IP': '7.7.' + i + '.1' }, env2)).status);
assert.deepEqual(st, [200, 200, 429, 429]); ok('tope global diario');

// PubMed
r = await worker.fetch(new Request(U + '/api/pubmed?q=sugammadex%20obesity&max=3&from=2022', { headers: { 'CF-Connecting-IP': '5.5.5.5' } }), env); j = await r.json();
assert.equal(j.pmids.length, 2); assert.equal(j.articulos[0].doi, '10.1000/x'); assert.match(j.articulos[0].resumen, /BACKGROUND: Dosing in obesity\./); assert.equal(j.articulos[1].revista, 'Br J Anaesth'); ok('PubMed: PMID, DOI, resumen');
r = await worker.fetch(new Request(U + '/api/pubmed'), env); assert.equal(r.status, 400); ok('PubMed sin q -> 400');
r = await worker.fetch(new Request(U + '/api/imagen-web?q=gastric%20antrum%20ultrasound', { headers: { 'CF-Connecting-IP': '5.5.5.6' } }), env); j = await r.json();
assert.equal(r.status, 200); assert.equal(j.imagenes.length, 1); assert.equal(j.imagenes[0].autor, 'Dr A'); assert.equal(j.imagenes[0].licencia, 'CC BY-SA 4.0'); assert.equal(j.imagenes[0].descripcion, 'Antrum & liquid'); assert.equal(j.imagenes[0].titulo, 'Gastric antrum ultrasound'); ok('imagen-web: solo jpg/png de upload.wikimedia.org, autor y licencia');
// Módulo «manual» (26-dic-2026): las reglas permanentes se agregan a CADA consulta del chat
r = await chat({ system: 'PROMPT DE LA PAGINA', messages: [{ role: 'user', content: 'hola manual' }] }, { 'CF-Connecting-IP': '9.9.9.1' }); assert.equal(r.status, 200); await r.text();
let ult = LOG[LOG.length - 1].body; assert.ok(ult.system.startsWith('PROMPT DE LA PAGINA')); assert.ok(ult.system.includes('MANUAL PERMANENTE DEL AUTOR')); assert.match(ult.system, /peso ideal \+ 0,4 × \(peso total − peso ideal\)/); assert.match(ult.system, /4 mg IV cerca del final/); ok('manual: se agrega a las instrucciones del chat');
r = await chat({ messages: [{ role: 'user', content: 'sin system' }] }, { 'CF-Connecting-IP': '9.9.9.2' }); await r.text(); ult = LOG[LOG.length - 1].body; assert.ok(ult.system.includes('MANUAL PERMANENTE DEL AUTOR')); ok('manual: también sin instrucciones de la página');
r = await worker.fetch(new Request(U + '/api/manual'), env); j = await r.json(); assert.equal(r.status, 200); assert.ok(j.version && j.funciones.includes('ch_add') && j.reglas.includes('FUERA DEL LIBRO')); ok('/api/manual informa versión, reglas y funciones');
r = await worker.fetch(new Request(U + '/api/manual'), env); j = await r.json(); const car = Object.fromEntries(j.caracteristicas.map(c => [c.id, c.estado]));
assert.equal(car.api_propia, 'activo'); assert.equal(car.modelo_sonnet_5_5, 'activo'); assert.equal(car.planes_compra, 'en_estudio'); assert.equal(car.conector_clinicaltrials, 'activo'); assert.equal(car.voz_dictado, 'parcial'); assert.equal(car.app_descargable, 'parcial'); ok('/api/manual: características permanentes con su estado real (planes en estudio; ClinicalTrials activo)');
r = await chat({ messages: [{ role: 'user', content: 'x' }] }, { 'CF-Connecting-IP': '9.9.9.3' }); await r.text(); assert.match(LOG[LOG.length - 1].body.system, /nunca inventes un número NCT/); ok('manual: la IA no inventa números NCT');
r = await worker.fetch(new Request(U + '/api/health'), env); j = await r.json(); assert.equal(typeof j.manual_version, 'string'); assert.ok(j.manual_funciones >= 10); ok('health informa el módulo manual');
r = await worker.fetch(new Request(U + '/api/ensayos?q=sugammadex%20obesity&max=3', { headers: { 'CF-Connecting-IP': '6.6.6.1' } }), env); j = await r.json();
assert.equal(r.status, 200); assert.equal(j.fuente, 'ClinicalTrials.gov'); assert.equal(j.total, 2); assert.equal(j.ensayos[0].nct, 'NCT01234567'); assert.equal(j.ensayos[0].enlace, 'https://clinicaltrials.gov/study/NCT01234567'); assert.equal(j.ensayos[0].estado, 'COMPLETED'); assert.deepEqual(j.ensayos[0].fases, ['PHASE4']); assert.equal(j.ensayos[0].resumen, 'Reversal of rocuronium in obesity.'); assert.equal(j.ensayos[0].tiene_resultados, true); assert.equal(j.ensayos[0].inicio, '2022-03'); assert.equal(j.ensayos[0].fin_primario, '2023-05'); assert.equal(j.ensayos[1].enlace, '', 'un NCT mal formado no genera enlace'); ok('ensayos: ClinicalTrials.gov normalizado (NCT, estado, fase, enlace)');
r = await worker.fetch(new Request(U + '/api/ensayos'), env); assert.equal(r.status, 400); ok('ensayos sin q -> 400');
r = await worker.fetch(new Request(U + '/api/ensayos?q=Paciente%20Juan%20Perez%20cedula%2012345678', { headers: { 'CF-Connecting-IP': '6.6.6.2' } }), env); assert.equal(r.status, 400); ok('ensayos: consulta con datos de paciente -> 400');
r = await worker.fetch(new Request(U + '/api/ensayos?q=errorct%20x', { headers: { 'CF-Connecting-IP': '6.6.6.3' } }), env); assert.equal(r.status, 502); ok('ensayos: error de ClinicalTrials.gov -> 502');
r = await worker.fetch(new Request(U + '/api/pubmed?q=sugammadex%20obesity&fuente=cochrane', { headers: { 'CF-Connecting-IP': '7.7.7.1' } }), env); j = await r.json();
assert.equal(r.status, 200); assert.equal(j.fuente, 'cochrane'); assert.match(ULTIMO_TERM.valor, /"Cochrane Database Syst Rev"\[Journal\] AND \(sugammadex obesity\)/); ok('pubmed fuente=cochrane: filtro gratuito por revista Cochrane');
r = await worker.fetch(new Request(U + '/api/pubmed?q=bariatric%20anesthesia&fuente=jama', { headers: { 'CF-Connecting-IP': '7.7.7.2' } }), env); j = await r.json();
assert.equal(j.fuente, 'jama'); assert.match(ULTIMO_TERM.valor, /JAMA\[Journal\] OR "JAMA Netw Open"\[Journal\]/); assert.match(ULTIMO_TERM.valor, /AND \(bariatric anesthesia\)$/); ok('pubmed fuente=jama: filtro por revistas JAMA');
r = await worker.fetch(new Request(U + '/api/pubmed?q=x%20y&fuente=wiley', { headers: { 'CF-Connecting-IP': '7.7.7.3' } }), env); assert.equal(r.status, 400); ok('pubmed fuente desconocida -> 400 (nada de sitios de pago)');
r = await worker.fetch(new Request(U + '/api/pubmed?q=errorpm%20x', { headers: { 'CF-Connecting-IP': '7.7.7.5' } }), env); assert.equal(r.status, 502); ok('pubmed: respuesta sin esearchresult (límite de NCBI) -> 502, no lista vacía');
r = await worker.fetch(new Request(U + '/api/pubmed?q=retrypm%20x', { headers: { 'CF-Connecting-IP': '7.7.7.6' } }), env); j = await r.json(); assert.equal(r.status, 200); assert.ok(j.articulos.length > 0 && j.articulos[0].titulo); ok('pubmed: 429 de NCBI se reintenta y sale bien');
r = await worker.fetch(new Request(U + '/api/pubmed?fuente=cochrane&q=zzsoloor%20bariatric%20cpap', { headers: { 'CF-Connecting-IP': '7.7.7.8' } }), env); j = await r.json(); assert.equal(r.status, 200); assert.equal(j.aproximada, true); assert.match(ULTIMO_TERM.valor, /\(zzsoloor AND bariatric\)$/); assert.ok(j.articulos.length > 0); ok('pubmed cochrane: sin resultados con todas las palabras -> repite con las 2 más específicas y avisa (aproximada)');
{ const [ra, rb] = await Promise.all([worker.fetch(new Request(U + '/api/pubmed?fuente=cochrane&q=retrypm%20a', { headers: { 'CF-Connecting-IP': '7.7.7.9' } }), env), worker.fetch(new Request(U + '/api/pubmed?q=retrypm%20b', { headers: { 'CF-Connecting-IP': '7.7.7.9' } }), env)]); const [ja, jb] = [await ra.json(), await rb.json()]; assert.ok(ra.status === 200 && rb.status === 200 && ja.articulos.length > 0 && jb.articulos.length > 0); ok('pubmed: Cochrane y PubMed al mismo tiempo (con 429 intermedios) salen bien'); }
r = await worker.fetch(new Request(U + '/api/pubmed?q=sugammadex%20obesity', { headers: { 'CF-Connecting-IP': '7.7.7.4' } }), env); j = await r.json(); assert.equal(j.fuente, 'pubmed'); assert.equal(ULTIMO_TERM.valor, 'sugammadex obesity'); ok('pubmed sin fuente: igual que antes');
r = await worker.fetch(new Request(U + '/api/imagen-web?q=antro%20sinfiltro', { headers: { 'CF-Connecting-IP': '5.5.5.7' } }), env); j = await r.json();
assert.equal(r.status, 200); assert.equal(j.imagenes.length, 1); ok('imagen-web: si el filtro «filetype:bitmap» no da nada, reintenta sin filtro');
r = await worker.fetch(new Request(U + '/api/imagen-web?q=antro%20vacio', { headers: { 'CF-Connecting-IP': '5.5.5.8' } }), env); j = await r.json();
assert.equal(r.status, 200); assert.equal(j.imagenes.length, 0); assert.equal(j.diag.intentos.length, 2); assert.equal(j.diag.intentos[0].http, 200); ok('imagen-web vacío explica qué respondió Wikimedia (diag)');
r = await worker.fetch(new Request(U + '/api/imagen-web?q=antro%20errorwm', { headers: { 'CF-Connecting-IP': '5.5.5.9' } }), env);
assert.equal(r.status, 502); ok('imagen-web: error de la API de Wikimedia -> 502 (no lista vacía silenciosa)');
r = await worker.fetch(new Request(U + '/api/imagen-web'), env); assert.equal(r.status, 400); ok('imagen-web sin q -> 400');
assert.deepEqual(parseAbstracts('<PubmedArticle><PMID>1</PMID></PubmedArticle>'), { 1: '' }); ok('parseAbstracts sin resumen');
assert.equal(originOk(new Request(U + '/x', { headers: { Origin: 'null' } }), config({})), false); ok('Origin "null" rechazado');

// ruta desconocida y assets
r = await worker.fetch(new Request(U + '/api/nada'), env); assert.equal(r.status, 404); ok('ruta desconocida 404');
r = await worker.fetch(new Request(U + '/'), Object.assign({}, env, { ASSETS: { fetch: () => new Response('PAGINA') } })); assert.equal(await r.text(), 'PAGINA'); ok('no-/api va a los archivos estáticos');
// clave pegada con espacios/saltos/comillas
r = await chat({ messages: [{ role: 'user', content: 'x' }] }, { 'CF-Connecting-IP': '6.6.6.6' }, Object.assign({}, env, { ANTHROPIC_API_KEY: '  "sk-ant-FAKE"\n ' })); assert.equal(r.status, 200); ok('clave con espacios/comillas se limpia');
// probe de salud
r = await worker.fetch(new Request(U + '/api/health?probe=1', { headers: { 'CF-Connecting-IP': '4.4.4.4' } }), env); j = await r.json(); assert.equal(j.probe.ok, true); assert.equal(j.clave_formato_ok, true); assert.ok(!JSON.stringify(j).includes('FAKE')); ok('health?probe=1 ok y sin revelar la clave');
r = await worker.fetch(new Request(U + '/api/health?probe=1', { headers: { 'CF-Connecting-IP': '4.4.4.5' } }), Object.assign({}, env, { MODEL_CHAT: 'claude-bad' })); j = await r.json(); assert.equal(j.probe.ok, false); assert.equal(j.probe.codigo, 'bad_model'); assert.match(j.probe.upstream_message, /claude-bad/); ok('probe: modelo inexistente se diagnostica');
// el error 400 llega al front con el motivo y sin la clave
r = await chat({ messages: [{ role: 'user', content: 'x' }] }, { 'CF-Connecting-IP': '3.3.3.3' }, Object.assign({}, env, { MODEL_CHAT: 'claude-400' })); j = await r.json(); assert.equal(r.status, 400); assert.equal(j.error.upstream_status, 400); assert.match(j.error.upstream_message, /messages\.0/); assert.ok(!JSON.stringify(j).includes('SECRETO')); ok('400 de Anthropic: motivo visible, secretos tapados');
// bloques de texto vacíos (causa del 400 «text content blocks must be non-empty»)
const sx = sanitizeChat({ messages: [{ role: 'user', content: 'a' }, { role: 'assistant', content: [{ type: 'text', text: '' }, { type: 'tool_use', id: 't', name: 'n', input: {} }] }, { role: 'user', content: [{ type: 'tool_result', tool_use_id: 't', content: 'r' }] }, { role: 'user', content: '' }] }, config({}));
assert.deepEqual(sx.messages[1].content.map(b => b.type), ['tool_use']); assert.equal(sx.messages[3].content, '(sin texto)'); ok('bloques de texto vacíos eliminados');
srv.close(); console.log('\nTODAS LAS PRUEBAS DEL WORKER PASARON (' + n + ')');
