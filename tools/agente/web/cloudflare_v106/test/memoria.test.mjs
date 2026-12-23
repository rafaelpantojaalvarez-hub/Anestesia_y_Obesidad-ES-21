// Pruebas de la memoria de consultas. Ejecutar: node test/memoria.test.mjs  (servidor falso, sin clave real)
import assert from 'node:assert/strict';
import worker, { Limiter, Memoria } from '../src/worker.js';
import { tokens, jaccard, tieneDatosPaciente, esPreguntaDeDosis, limpiarRespuesta } from '../src/memoria.js';
import { start, NEXT } from './mock_upstream.mjs';

const srv = await start(8798);
const base = 'http://127.0.0.1:8798';
function fakeDO(Clase) {
  const objs = new Map();
  return { idFromName: n => n, get: n => ({ fetch: (u, init) => {
    if (!objs.has(n)) { const st = new Map(); objs.set(n, new Clase({ storage: { get: async k => st.get(k), put: async (k, v) => { st.set(k, JSON.parse(JSON.stringify(v))); }, delete: async k => st.delete(k),
      list: async ({ prefix }) => new Map([...st].filter(([k]) => k.startsWith(prefix))) } })); }
    return objs.get(n).fetch(new Request(u, init)); } }) };
}
const mkEnv = (extra = {}) => Object.assign({ ANTHROPIC_API_KEY: 'sk-ant-FAKE', ANTHROPIC_API_URL: base + '/v1/messages', EUTILS_URL: base, LIMITER: fakeDO(Limiter), MEMORIA: fakeDO(Memoria),
  LIMIT_PER_MINUTE: '500', LIMIT_PER_DAY: '5000', LIMIT_GLOBAL_DAY: '10000', MEMORIA_ADMIN: 'clave-de-revision-larga-123' }, extra);
const U = 'https://app.example.workers.dev';
const ctxs = []; const ctx = { waitUntil: p => ctxs.push(p) };
let n = 0; const ok = m => console.log('ok', ++n, m);
const post = (body, env, ip = '1.1.1.1') => worker.fetch(new Request(U + '/api/chat', { method: 'POST', headers: { 'Content-Type': 'application/json', 'CF-Connecting-IP': ip }, body: JSON.stringify(body) }), env, ctx);
const get = (path, env, hdr = {}, method = 'GET') => worker.fetch(new Request(U + path, { method, headers: Object.assign({ 'CF-Connecting-IP': '2.2.2.2' }, hdr) }), env, ctx);

const TOOLS = [{ name: 'buscar_libro', input_schema: { type: 'object' } }, { name: 'buscar_pubmed', input_schema: { type: 'object' } }];
const REGLAS = 'Eres «IA de Anestesia y Obesidad», un agente...';
function conv(q, { pmid = '11111111', imagen = false, sinLibro = false } = {}) {
  const m = [{ role: 'user', content: REGLAS }, { role: 'assistant', content: 'Entendido.' }, { role: 'user', content: q }];
  if (!sinLibro) m.push({ role: 'assistant', content: [{ type: 'tool_use', id: 'a', name: 'buscar_libro', input: { consulta: q } }] }, { role: 'user', content: [{ type: 'tool_result', tool_use_id: 'a', content: '{"fragmentos":[]}' }] });
  m.push({ role: 'assistant', content: [{ type: 'tool_use', id: 'b', name: 'buscar_pubmed', input: { consulta: 'diaphragmatic ultrasound obesity weaning' } }] },
    { role: 'user', content: [{ type: 'tool_result', tool_use_id: 'b', content: JSON.stringify({ pmids: [pmid], articulos: '[{"pmid":"' + pmid + '"}]' }) }].concat(imagen ? [{ type: 'image', source: { type: 'base64', media_type: 'image/png', data: 'AAAA' } }] : []) });
  return { stream: true, tools: TOOLS, messages: m };
}
const RESP = (pmid = '11111111') => '**FUERA DEL LIBRO · Claude/PubMed · NO VERIFICADO POR LOS AUTORES**\nLa ecografía diafragmática en obesidad mórbida permite estimar la función diafragmática y predecir la dificultad del destete ventilatorio; la excursión reducida se asocia con atelectasias posoperatorias (Pérez 2023, Anesthesiology, PMID ' + pmid + ').\nSe recomienda medirla en decúbito supino con el transductor convex subcostal, siempre integrada al juicio clínico.';
async function chat(q, resp, opts, env, ip) { NEXT.text = resp; const r = await post(conv(q, opts), env, ip); await r.text(); await Promise.all(ctxs.splice(0)); return r; }
const lista = async env => (await (await get('/api/memoria/admin', env, { Authorization: 'Bearer clave-de-revision-larga-123' })).json()).entradas;

// ---- funciones puras
assert.ok(jaccard(tokens('¿Sirve la ecografía diafragmática para el destete en obesidad?'), tokens('ecografia diafragmatica destete obesidad mórbida')) > 0.5); ok('similitud entre preguntas parecidas');
assert.ok(tieneDatosPaciente('mi paciente de 45 años con 130 kg') && tieneDatosPaciente('peso 120 kg') && tieneDatosPaciente('Sr. Gómez') && !tieneDatosPaciente('ecografía diafragmática y destete')); ok('detecta datos del paciente');
assert.ok(esPreguntaDeDosis('¿Cuál es la dosis de dexmedetomidina?') && esPreguntaDeDosis('how much propofol') && !esPreguntaDeDosis('¿Sirve la ecografía diafragmática para el destete?')); ok('detecta preguntas de dosis');
const lim = limpiarRespuesta(RESP() + '\nDosis: 0,5 µg/kg en 10 minutos.\nOtra línea clínica sin cifras de dosis para dar contexto suficiente y que no quede vacío el texto.'); assert.ok(!/µg/.test(lim) && /dosis omitida/.test(lim)); ok('quita líneas con dosis');
assert.equal(limpiarRespuesta('Según el libro v106: algo'), null); ok('sin bloque FUERA DEL LIBRO no hay nada que guardar');

// ---- guardar y reutilizar
let env = mkEnv(); const Q = '¿Sirve la ecografía diafragmática para predecir el destete en obesidad?';
await chat(Q, RESP(), {}, env); let L = await lista(env); assert.equal(L.length, 1); assert.equal(L[0].fuente, 'PubMed'); assert.deepEqual(L[0].pmids, ['11111111']); assert.equal(L[0].verificada_por_autor, false); ok('guarda pregunta + respuesta + PMID verificado');
let j = await (await get('/api/memoria/buscar?q=' + encodeURIComponent('ecografía diafragmática y destete en obesidad'), env)).json(); assert.equal(j.encontrado, true); assert.match(j.entrada.respuesta, /diafragm/); ok('pregunta parecida encuentra lo guardado');
j = await (await get('/api/memoria/buscar?q=' + encodeURIComponent('vía aérea difícil en embarazo'), env)).json(); assert.equal(j.encontrado, false); ok('pregunta distinta no encuentra nada');
L = await lista(env); assert.equal(L[0].usos, 1); ok('cuenta usos');
// no sobrescribe
await chat('Ecografía diafragmática para el destete en obesidad: ¿sirve?', RESP().replace('Pérez', 'OTRO AUTOR'), {}, env, '3.3.3.3'); L = await lista(env); assert.equal(L.length, 1); assert.ok(!/OTRO AUTOR/.test(L[0].respuesta)); ok('no sobrescribe ni duplica');

// ---- NO guarda
env = mkEnv();
const no = async (q, resp, opts, motivo) => { await chat(q, resp, opts, env, Math.random() + ''); assert.equal((await lista(env)).length, 0, motivo); ok('no guarda: ' + motivo); };
await no('¿Qué opina de la ecografía gástrica en mi paciente de 52 años, 140 kg?', RESP(), {}, 'datos del paciente');
await no('¿Cuál es la dosis de dexmedetomidina en obesidad?', RESP(), {}, 'pregunta de dosis');
await no('¿Sirve la ecografía diafragmática para el destete en obesidad?', RESP(), { imagen: true }, 'con imagen');
await no('¿Sirve la ecografía diafragmática para el destete en obesidad?', RESP('99999999'), {}, 'PMID que PubMed no devolvió');
await no('¿Sirve la ecografía diafragmática para el destete en obesidad?', 'Según el libro v106: el libro sí lo cubre y no hay bloque externo alguno, texto largo largo largo largo largo largo largo largo largo largo.', {}, 'sin bloque fuera del libro');
await no('¿Sirve la ecografía diafragmática para el destete en obesidad?', RESP(), { sinLibro: true }, 'sin consultar el libro primero');
// tool_use intermedio (turno que pide otra herramienta) no guarda: la IA falsa responde tool_use solo si el último mensaje no es tool_result
NEXT.text = RESP(); const c0 = conv('¿Sirve la ecografía diafragmática para el destete en obesidad?'); c0.messages.pop(); c0.messages.pop(); c0.messages.pop(); c0.messages.pop(); // termina en pregunta -> la falsa pide herramienta
let r0 = await post(c0, env); await r0.text(); await Promise.all(ctxs.splice(0)); assert.equal((await lista(env)).length, 0); ok('turno intermedio (tool_use) no guarda');
// sin binding MEMORIA el chat funciona igual
{ const e2 = mkEnv(); delete e2.MEMORIA; NEXT.text = null; const r = await post({ stream: true, tools: TOOLS, messages: [{ role: 'user', content: 'x' }] }, e2); assert.equal(r.status, 200); await r.text(); ok('sin memoria el chat sigue igual'); }
// el cliente recibe el flujo completo aunque se guarde
NEXT.text = RESP(); env = mkEnv(); const rr = await post(conv('¿Sirve la ecografía diafragmática para el destete en obesidad?'), env); const tt = await rr.text(); await Promise.all(ctxs.splice(0)); assert.match(tt, /FUERA DEL LIBRO/); assert.equal((await lista(env)).length, 1); ok('el flujo al usuario llega completo');

// ---- topes
env = mkEnv({ MEM_ESCRITURAS_IP_DIA: '2' });
const qs = ['ecografía diafragmática destete', 'fibrinógeno cirugía bariátrica sangrado', 'dexametasona hiperglucemia obesidad', 'magnesio analgesia opioides'];
for (const q of qs) await chat('¿Qué se sabe sobre ' + q + '?', RESP(), {}, env, '6.6.6.6');
assert.equal((await lista(env)).length, 2); ok('tope de escrituras por dispositivo y día');
env = mkEnv({ MEM_MAX_ENTRADAS: '1' }); for (const q of qs.slice(0, 3)) await chat('¿Qué se sabe sobre ' + q + '?', RESP(), {}, env, Math.random() + '');
assert.equal((await lista(env)).length, 1); ok('tope de entradas');

// ---- administración y acceso
env = mkEnv(); await chat(Q, RESP(), {}, env);
assert.equal((await get('/api/memoria/admin', env)).status, 401); assert.equal((await get('/api/memoria/admin', env, { Authorization: 'Bearer mala' })).status, 401); ok('revisión exige la clave');
assert.equal((await get('/api/memoria/admin', mkEnv({ MEMORIA_ADMIN: '' }))).status, 404); ok('sin clave de revisión configurada la ruta no existe');
const id = (await lista(env))[0].id;
assert.equal((await (await get('/api/memoria/admin?id=' + id, env, { Authorization: 'Bearer clave-de-revision-larga-123' }, 'DELETE')).json()).borrada, true); assert.equal((await lista(env)).length, 0); ok('el autor puede borrar una entrada');
for (const m of ['POST', 'PUT', 'DELETE']) assert.equal((await get('/api/memoria/buscar?q=hola', env, {}, m)).status, 405); ok('no hay ruta pública de escritura');
assert.equal((await get('/api/memoria/buscar?q=x', mkEnv({ MEMORIA_ACTIVA: '0' }))).status, 200); ok('interruptor MEMORIA_ACTIVA=0');
// ---- botón «Agregar a la memoria»: solo informa, no escribe
env = mkEnv(); let es = await (await get('/api/memoria/estado?q=' + encodeURIComponent(Q), env)).json(); assert.equal(es.existe, false);
await chat(Q, RESP(), {}, env); es = await (await get('/api/memoria/estado?q=' + encodeURIComponent(Q), env)).json(); assert.deepEqual([es.existe, es.reciente], [true, true]);
assert.equal((await lista(env)).length, 1); assert.equal((await get('/api/memoria/estado?q=hola', env, {}, 'POST')).status, 405); ok('estado: informa si está guardada, sin escribir');
// ---- motivo exacto cuando no se guarda
env = mkEnv(); const qd = '¿Cuánto dura la ecografía diafragmática en el destete?';
await chat('Mi paciente de 50 años y 120 kg: ¿sirve la ecografía diafragmática?', RESP(), {}, env, '4.4.4.4');
let m1 = await (await get('/api/memoria/estado?q=' + encodeURIComponent('Mi paciente de 50 años y 120 kg: ¿sirve la ecografía diafragmática?'), env)).json(); assert.equal(m1.codigo, 'DATOS_PACIENTE');
await chat('¿Cuál es la dosis de dexmedetomidina en obesidad?', RESP(), {}, env, '4.4.4.5'); m1 = await (await get('/api/memoria/estado?q=' + encodeURIComponent('¿Cuál es la dosis de dexmedetomidina en obesidad?'), env)).json(); assert.equal(m1.codigo, 'DOSIS');
env = mkEnv({ MEM_ESCRITURAS_IP_DIA: '1' }); await chat('¿Qué se sabe sobre ecografía diafragmática destete?', RESP(), {}, env, '5.5.5.5'); await chat('¿Qué se sabe sobre fibrinógeno sangrado bariátrica?', RESP(), {}, env, '5.5.5.5');
m1 = await (await get('/api/memoria/estado?q=' + encodeURIComponent('¿Qué se sabe sobre fibrinógeno sangrado bariátrica?'), env)).json(); assert.equal(m1.codigo, 'TOPE_DISPOSITIVO'); assert.equal(m1.existe, false); ok('el servidor dice el motivo exacto (paciente, dosis, tope)');


// ---- botón del autor (22-dic-2026): confirmar = autorización; el texto lo pone el servidor
{
  const A = { Authorization: 'Bearer clave-de-revision-larga-123' };
  const conf = (q, env, hdr = A) => worker.fetch(new Request(U + '/api/memoria/confirmar', { method: 'POST', headers: Object.assign({ 'CF-Connecting-IP': '9.9.9.9', 'Content-Type': 'application/json' }, hdr), body: JSON.stringify({ q }) }), env, ctx);
  const env2 = mkEnv(); const QD = '¿Cuál es la dosis de dexmedetomidina en obesidad?';
  await chat(QD, RESP(), {}, env2, '4.4.4.5'); assert.equal((await lista(env2)).length, 0);
  assert.equal((await conf(QD, env2, {})).status, 401); assert.equal((await conf(QD, env2, { Authorization: 'Bearer mala' })).status, 401);
  assert.equal((await conf(QD, mkEnv({ MEMORIA_ADMIN: '' }))).status, 404); assert.equal((await get('/api/memoria/confirmar', env2, A)).status, 405);
  assert.equal((await lista(env2)).length, 0); ok('confirmar exige la clave de autor; el público no puede guardar');
  let r = await (await conf(QD, env2)).json(); assert.equal(r.guardada, true);
  let l = await lista(env2); assert.equal(l.length, 1); assert.equal(l[0].verificada_por_autor, true); assert.match(l[0].respuesta, /diafragm/); ok('el botón guarda aunque la pregunta sea de dosis (filtro automático no aplica)');
  assert.ok(/dosis omitida/.test(l[0].respuesta) === false); 
  r = await (await conf(QD, env2)).json(); assert.equal(r.ya, true); assert.equal((await lista(env2)).length, 1); ok('segundo pulso: ya estaba');
  assert.equal((await (await conf('pregunta que nunca se hizo en el servidor', env2)).json()).codigo, 'NO_ENCONTRADA'); ok('el cliente no puede inyectar texto: sin respuesta del servidor no hay guardado');
  const QP = 'Mi paciente de 50 años y 120 kg: ¿sirve la ecografía diafragmática?'; await chat(QP, RESP(), {}, env2, '4.4.4.6');
  assert.equal((await (await conf(QP, env2)).json()).codigo, 'DATOS_PACIENTE');
  await chat('¿Sirve la ecografía pulmonar con imágenes para atelectasia?', RESP(), { imagen: true }, env2, '4.4.4.7');
  { const rI = await (await conf('¿Sirve la ecografía pulmonar con imágenes para atelectasia?', env2)).json(); assert.equal(rI.guardada, true); const lI = await lista(env2); assert.ok(lI.every(e => !/data:image|base64/.test(JSON.stringify(e)))); }
  await chat('¿Qué evidencia hay de fibrinógeno en sangrado bariátrico?', RESP('99999999').replace('11111111', '22222222'), {}, env2, '4.4.4.8');
  assert.equal((await (await conf('¿Qué evidencia hay de fibrinógeno en sangrado bariátrico?', env2)).json()).codigo, 'PMID'); ok('el botón NO salta datos del paciente, imágenes ni PMID inventado');
  const env3 = mkEnv({ MEM_AUTOR_DOSIS: '1' }); const QX = '¿Qué dosis de sugammadex sugiere la literatura en obesidad?';
  await chat(QX, RESP().replace('\nSe recomienda', '\nSe usan 2 mg/kg de peso corregido.\nSe recomienda'), {}, env3, '4.4.4.9'); await conf(QX, env3);
  assert.match((await lista(env3))[0].respuesta, /2 mg\/kg/);
  const env4 = mkEnv(); await chat(QX, RESP().replace('\nSe recomienda', '\nSe usan 2 mg/kg de peso corregido.\nSe recomienda'), {}, env4, '4.4.4.9'); await conf(QX, env4);
  assert.doesNotMatch((await lista(env4))[0].respuesta, /2 mg\/kg/); ok('respuestas con dosis: solo con MEM_AUTOR_DOSIS=1; por defecto se omiten las líneas con dosis');
}


{ // respuesta sin bloque «fuera del libro» (como la del hierro): el botón del autor la guarda con etiqueta
  const A = { Authorization: 'Bearer clave-de-revision-larga-123' }; const env5 = mkEnv(); const Q5 = '¿Qué hierro intravenoso se usa antes de cirugía bariátrica?';
  await chat(Q5, 'Respuesta sugerida: confirme el producto y use la guía vigente; la decisión es del especialista. Faltan hemoglobina, ferritina, TSAT y función renal para decidir. (PMID 11111111)', {}, env5, '5.5.5.5');
  assert.equal((await lista(env5)).length, 0);
  const rr = await (await worker.fetch(new Request(U + '/api/memoria/confirmar', { method: 'POST', headers: Object.assign({ 'CF-Connecting-IP': '9.9.9.8', 'Content-Type': 'application/json' }, A), body: JSON.stringify({ q: Q5 }) }), env5, ctx)).json();
  assert.equal(rr.guardada, true); assert.match((await lista(env5))[0].respuesta, /NO VERIFICADO POR EL AUTOR/); ok('el botón del autor guarda también respuestas sin bloque «fuera del libro»');
}
// ---- la búsqueda informa si la entrada fue autorizada por el autor
{ const e3 = mkEnv(); const mem = e3.MEMORIA.get('principal'); const call = (op, args) => mem.fetch('https://m/', { method: 'POST', body: JSON.stringify({ op, args }) }).then(r => r.json());
  await call('guardar', { entrada: { pregunta: 'ecografía diafragmática destete obesidad', palabras_clave: '', respuesta: 'x'.repeat(130), pmids: [], fuente: 'Claude' }, max: 800 });
  let b = await call('buscar', { q: 'ecografía diafragmática destete obesidad', umbral: 0.55 }); assert.equal(b.entrada.verificada_por_autor, false);
  const c = await call('confirmar', { q: 'ecografía diafragmática destete obesidad', max: 800 }); assert.equal(c.guardada, true);
  b = await call('buscar', { q: 'ecografía diafragmática destete obesidad', umbral: 0.55 }); assert.equal(b.entrada.verificada_por_autor, true); ok('buscar informa verificada_por_autor'); }
// ---- el autor alimenta la memoria
{ const e4 = mkEnv(); const K = 'clave-de-revision-larga-123';
  const ap = (body, key = K) => worker.fetch(new Request(U + '/api/memoria/aportar', { method: 'POST', headers: { 'Content-Type': 'application/json', 'CF-Connecting-IP': '8.1.1.1', Authorization: 'Bearer ' + key }, body: JSON.stringify(body) }), e4, ctx);
  const T = 'Dexmedetomidina intranasal para sedación en resonancia magnética';
  const X = 'La dexmedetomidina intranasal se usa en sedación para resonancia magnética en dosis de 2 a 3 mcg/kg, con monitorización continua de saturación y capnografía, y observación hasta la recuperación. '.repeat(2);
  assert.equal((await ap({ titulo: T, texto: X }, 'mala')).status, 401); ok('aportar exige la clave de autor');
  assert.equal((await ap({ titulo: 'corto', texto: X })).status, 400); assert.equal((await ap({ titulo: T, texto: 'x'.repeat(7000) })).status, 400); ok('aportar valida título y tamaño');
  let r = await ap({ titulo: T, texto: X, fuente: 'Autor 2024, Revista. PMID: 12345678' }); let j = await r.json(); assert.equal(j.guardada, true);
  r = await ap({ titulo: T, texto: X }); j = await r.json(); assert.equal(j.guardada, false); assert.equal(j.codigo, 'YA_EXISTE'); ok('aportar guarda y no duplica');
  const L4 = (await (await get('/api/memoria/admin', e4, { Authorization: 'Bearer ' + K })).json()).entradas; assert.equal(L4[0].verificada_por_autor, true); assert.equal(L4[0].tipo, 'aporte_autor'); assert.deepEqual(L4[0].pmids, ['12345678']); assert.match(L4[0].respuesta, /2 a 3 mcg\/kg/);
  j = await (await get('/api/memoria/buscar?q=' + encodeURIComponent('sedación con dexmedetomidina intranasal en resonancia'), e4)).json(); assert.equal(j.encontrado, true); assert.equal(j.entrada.tipo, 'aporte_autor'); assert.equal(j.entrada.verificada_por_autor, true);
  j = await (await get('/api/memoria/buscar?q=' + encodeURIComponent('monitorización capnografía durante sedación pediátrica magnética'), e4)).json(); assert.equal(j.encontrado, true);
  j = await (await get('/api/memoria/buscar?q=' + encodeURIComponent('vía aérea difícil embarazo'), e4)).json(); assert.equal(j.encontrado, false); ok('el aporte se encuentra con preguntas distintas y sale como autorizado'); }

// ---- casos con imagen/video (solo autor)
{ const e5 = mkEnv(); const K5 = 'clave-de-revision-larga-123';
  const J = 'data:image/jpeg;base64,' + Buffer.from('fakejpegbytes').toString('base64');
  const cs = (body, key = K5) => worker.fetch(new Request(U + '/api/memoria/caso', { method: 'POST', headers: { 'Content-Type': 'application/json', 'CF-Connecting-IP': '9.1.1.1', Authorization: 'Bearer ' + key }, body: JSON.stringify(body) }), e5, ctx);
  const B = { tipo: 'video', titulo: 'Derrame pleural izquierdo en ángulo costofrénico POCUS', descripcion: 'Ventana lateral izquierda con sonda convex: espacio anecoico sobre el diafragma con pulmón flotante y atelectasia compresiva.', diagnostico: 'Derrame pleural izquierdo moderado', privacidad: true, frames: [J, J] };
  assert.equal((await cs(B, 'mala')).status, 401); ok('caso exige la clave de autor');
  assert.equal((await cs(Object.assign({}, B, { privacidad: false }))).status, 400); assert.equal((await cs(Object.assign({}, B, { descripcion: 'corto' }))).status, 400);
  assert.equal((await cs(Object.assign({}, B, { frames: [] }))).status, 400); assert.equal((await cs(Object.assign({}, B, { frames: ['data:image/png;base64,AAAA'] }))).status, 400);
  assert.equal((await cs(Object.assign({}, B, { descripcion: B.descripcion + ' paciente de 54 años con 130 kg' }))).status, 400); ok('caso valida privacidad, descripción, diagnóstico, fotogramas y datos de paciente');
  let r = await cs(B), j = await r.json(); assert.equal(j.guardada, true); assert.equal(j.fotogramas, 2);
  j = await (await cs(B)).json(); assert.equal(j.codigo, 'YA_EXISTE'); ok('caso se guarda y no se duplica');
  const L5 = (await (await get('/api/memoria/admin', e5, { Authorization: 'Bearer ' + K5 })).json()).entradas; assert.equal(L5[0].tipo, 'caso_video'); assert.equal(L5[0].n_frames, 2);
  const f = await get('/api/memoria/caso?id=' + L5[0].id + '&n=1', e5, { Authorization: 'Bearer ' + K5 }); assert.equal(f.status, 200); assert.equal(f.headers.get('content-type'), 'image/jpeg');
  assert.equal((await get('/api/memoria/caso?id=' + L5[0].id + '&n=1', e5)).status, 401); ok('fotograma solo con clave');
  j = await (await get('/api/memoria/buscar?q=' + encodeURIComponent('ecografía pulmonar derrame pleural izquierdo atelectasia compresiva'), e5)).json();
  assert.equal(j.encontrado, true); assert.equal(j.entrada.tipo, 'caso_video'); assert.match(j.entrada.respuesta, /Derrame pleural izquierdo moderado/); ok('la IA encuentra el caso por su descripción y diagnóstico');
  j = await (await get('/api/memoria/admin?id=' + L5[0].id, e5, { Authorization: 'Bearer ' + K5 }, 'DELETE')).json(); assert.equal(j.borrada, true);
  assert.equal((await get('/api/memoria/caso?id=' + L5[0].id + '&n=0', e5, { Authorization: 'Bearer ' + K5 })).status, 404); ok('borrar el caso borra también sus fotogramas'); }

// ---- el botón del autor explica POR QUÉ no hay candidata (conversación con imagen)
{ const e6 = mkEnv(); const K6 = 'clave-de-revision-larga-123'; const q = 'desmopresina antes de cirugía en enfermedad de von Willebrand';
  NEXT.text = RESP(); const rr = await post(conv(q, { imagen: true }), e6, '6.6.6.6'); await rr.text(); await Promise.all(ctxs.splice(0));
  const cf = await worker.fetch(new Request(U + '/api/memoria/confirmar', { method: 'POST', headers: { 'Content-Type': 'application/json', 'CF-Connecting-IP': '6.6.6.7', Authorization: 'Bearer ' + K6 }, body: JSON.stringify({ q }) }), e6, ctx);
  const jj = await cf.json(); assert.equal(jj.guardada, true); const l6 = await (await worker.fetch(new Request(U + '/api/memoria/admin', { headers: { Authorization: 'Bearer ' + K6, 'CF-Connecting-IP': '6.6.6.8' } }), e6, ctx)).text(); assert.ok(l6.includes('desmopresina') && !/base64|data:image/.test(l6)); ok('con imagen en la conversación el botón del autor guarda el TEXTO (nunca la imagen)'); }
{ const e7 = mkEnv(); const K7 = 'clave-de-revision-larga-123';
  const g = (body, key) => worker.fetch(new Request(U + '/api/pocus/agregar?desde=web', { method: 'POST', headers: Object.assign({ 'Content-Type': 'application/json', 'CF-Connecting-IP': '9.9.9.9' }, key ? { Authorization: 'Bearer ' + key } : {}), body: JSON.stringify(body) }), e7, ctx);
  assert.equal((await g({ c: 'antro', titulo: 'Antro gástrico (Wikimedia Commons)', url: 'https://upload.wikimedia.org/a.jpg' }, null)).status, 401); ok('guardar imagen de la web: sin clave → 401');
  assert.equal((await g({ c: 'antro', titulo: 'Antro gástrico (Wikimedia Commons)', url: 'https://upload.wikimedia.org/a.jpg' }, 'mala-clave-larga-123456')).status, 401); ok('guardar imagen de la web: clave mala → 401');
  assert.equal((await g({ c: 'antro', titulo: 'Antro gástrico (Wikimedia Commons)', url: 'https://evil.example/a.jpg' }, K7)).status, 400); ok('guardar imagen de la web: solo upload.wikimedia.org'); }
srv.close(); console.log('\nTODAS LAS PRUEBAS DE MEMORIA PASARON (' + n + ')');
