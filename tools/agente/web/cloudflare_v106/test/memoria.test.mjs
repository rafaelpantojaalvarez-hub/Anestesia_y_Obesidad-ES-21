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
const mkEnv = (extra = {}) => Object.assign({ ANTHROPIC_API_KEY: 'sk-ant-FAKE', ANTHROPIC_API_URL: base + '/v1/messages', EUTILS_URL: base, CTGOV_URL: base, LIMITER: fakeDO(Limiter), MEMORIA: fakeDO(Memoria),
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
assert.ok(!tieneDatosPaciente('mi paciente de 45 años con 130 kg, 170 cm, mujer, nacida el 12/03/1980') && !tieneDatosPaciente('peso 120 kg talla 165 IMC 44 sexo masculino 3 de marzo de 2026') && !tieneDatosPaciente('ecografía diafragmática y destete') && !tieneDatosPaciente('puede tomar don de mando'), 'peso/talla/sexo/edad/fechas NO bloquean'); assert.ok(tieneDatosPaciente('Sr. Gómez') && tieneDatosPaciente('la paciente se llama Ana') && tieneDatosPaciente('cédula 1234567'), 'nombre propio SÍ bloquea'); ok('solo el nombre del paciente bloquea (regla fija 28-dic)');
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
await no('¿Qué opina de la ecografía gástrica en la paciente que se llama Ana Pérez?', RESP(), {}, 'datos del paciente');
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
await chat('Mi paciente Sr. Gómez: ¿sirve la ecografía diafragmática?', RESP(), {}, env, '4.4.4.4');
let m1 = await (await get('/api/memoria/estado?q=' + encodeURIComponent('Mi paciente Sr. Gómez: ¿sirve la ecografía diafragmática?'), env)).json(); assert.equal(m1.codigo, 'DATOS_PACIENTE');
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
  const QP = 'Mi paciente Sr. Gómez: ¿sirve la ecografía diafragmática?'; await chat(QP, RESP(), {}, env2, '4.4.4.6');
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


// ---- 27-dic-2026: guardar la respuesta de un ANÁLISIS DE IMAGEN (la arma la página; el servidor no la vio) con la clave del autor
{
  const A = { Authorization: 'Bearer clave-de-revision-larga-123' }; const envI = mkEnv();
  const confT = (body, env = envI, hdr = A) => worker.fetch(new Request(U + '/api/memoria/confirmar', { method: 'POST', headers: Object.assign({ 'CF-Connecting-IP': '9.9.8.7', 'Content-Type': 'application/json' }, hdr), body: JSON.stringify(body) }), env, ctx).then(r => r.json());
  const AN = 'Imagen de ecografía pulmonar: se observan líneas A y deslizamiento pleural conservado en ambos campos; excursión del diafragma de 2,5 cm a 3 cm en respiración tranquila.\n\nDiagnóstico sugerido definitivo\n- Ventilación pulmonar normal sin neumotórax.\n\nConductas / acciones sugeridas\n- Continuar vigilancia y repetir si hay cambios.';
  const sinClave = await worker.fetch(new Request(U + '/api/memoria/confirmar', { method: 'POST', headers: { 'CF-Connecting-IP': '9.9.8.7', 'Content-Type': 'application/json' }, body: JSON.stringify({ q: '', texto: AN }) }), envI, ctx); assert.equal(sinClave.status, 401); assert.equal((await lista(envI)).length, 0);
  let r = await confT({ q: '', texto: AN }); assert.equal(r.guardada, true); let l = await lista(envI); assert.equal(l.length, 1);
  assert.equal(l[0].tipo, 'respuesta_imagen'); assert.equal(l[0].verificada_por_autor, true); assert.match(l[0].pregunta, /^Análisis de imagen: Ventilación pulmonar normal/); assert.match(l[0].respuesta, /Conductas \/ acciones sugeridas/); assert.match(l[0].respuesta, /2,5 cm/);
  ok('imagen: con la clave se guarda el análisis completo (con diagnóstico y conductas; medidas en cm no bloquean) y sin clave no');
  r = await confT({ q: '', texto: AN }); assert.equal(r.ya, true); assert.equal((await lista(envI)).length, 1); ok('imagen: segundo pulso = ya estaba (no duplica)');
  r = await confT({ q: 'analiza', texto: AN.replace('Imagen de', 'Sr. Gómez, imagen de') }); assert.equal(r.guardada, false); assert.equal(r.codigo, 'DATOS_PACIENTE'); assert.match(r.detalle, /Sr. Gómez/);
  r = await confT({ q: '', texto: AN + '\nVer PMID 12345678.' }); assert.equal(r.codigo, 'PMID_IMAGEN');
  r = await confT({ q: '', texto: 'muy corto' }); assert.equal(r.codigo, 'TEXTO_CORTO'); r = await confT({ q: '', texto: 'x '.repeat(21000) }); assert.equal(r.codigo, 'TEXTO_LARGO');
  assert.equal((await lista(envI)).length, 1); ok('imagen: datos del paciente (dice cuáles), PMID no comprobable, muy corto y muy largo NO se guardan');
  { const envP = mkEnv(); const JP = 'data:image/jpeg;base64,' + Buffer.from('imagen-de-prueba').toString('base64');
    r = await confT({ q: '', texto: AN, frames: [JP, JP], tipo: 'pulmon' }, envP); assert.equal(r.guardada, true); assert.equal(r.fotogramas, 2);
    const lp = await (await get('/api/memoria/patrones', envP)).json(); assert.equal(lp.patrones.length, 1); assert.equal(lp.patrones[0].tipo, 'pulmon'); assert.ok(/líneas A/.test(lp.patrones[0].resumen));
    const ri = await get('/api/memoria/patron?id=' + lp.patrones[0].id + '&n=1', envP); assert.equal(ri.status, 200); assert.equal(ri.headers.get('Content-Type'), 'image/jpeg');
    assert.equal((await get('/api/memoria/patron?id=abc123&n=0', envP)).status, 404);
    r = await confT({ q: '', texto: AN, frames: ['data:text/html;base64,AAAA'] }, mkEnv(), A); assert.equal(r.status === undefined ? 'x' : r.status, 'x');
    ok('imagen + texto se guardan juntos como patrón (lista y JPEG públicos); solo JPEG'); }
  { const envL = mkEnv(); const largo = AN + ('\nLectura adicional del hallazgo, sin datos del paciente y sin cifras clínicas largas. '.repeat(120)); assert.ok(largo.length > 9000 && largo.length < 20000); r = await confT({ q: '', texto: largo }, envL); assert.equal(r.guardada, true); assert.ok((await lista(envL))[0].respuesta.length > 8000); ok('imagen: análisis largo (~10 000 caracteres) SÍ se guarda completo'); }
  const envD = mkEnv(); await confT({ q: '', texto: AN.replace('Continuar', 'Dar 2 mg/kg de sugammadex y continuar') }, envD); assert.doesNotMatch((await lista(envD))[0].respuesta, /2 mg\/kg/); ok('imagen: líneas con dosis se omiten por defecto');
  assert.ok((await lista(envI)).every(e => !/data:image|base64/.test(JSON.stringify(e)))); ok('imagen: nunca se guarda la imagen por este botón');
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
  assert.equal((await ap({ titulo: 'corto', texto: X })).status, 400); assert.equal((await ap({ titulo: T, texto: 'x'.repeat(21000) })).status, 400); ok('aportar valida título y tamaño');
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
  assert.equal((await cs(Object.assign({}, B, { descripcion: B.descripcion + ' el paciente se llama Luis Pérez' }))).status, 400); ok('caso valida privacidad, descripción, diagnóstico, fotogramas y datos de paciente');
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

// ---- VIDEOS en ventanas POCUS (R2 simulado): subida por partes con clave, lectura con Range, borrado
{ const K = 'clave-de-revision-larga-123';
  const store = new Map(), ups = new Map();
  const R2 = { createMultipartUpload: async (key, o) => { const uploadId = 'u' + ups.size; ups.set(uploadId, { key, ct: o.httpMetadata.contentType, parts: new Map() }); return { uploadId }; },
    resumeMultipartUpload: (key, uploadId) => ({ uploadPart: async (n, buf) => { ups.get(uploadId).parts.set(n, new Uint8Array(buf)); return { partNumber: n, etag: 'e' + n }; },
      complete: async ps => { const u = ups.get(uploadId); const tot = ps.reduce((a, p) => a + u.parts.get(p.partNumber).length, 0); const all = new Uint8Array(tot); let o = 0; for (const p of ps) { const x = u.parts.get(p.partNumber); all.set(x, o); o += x.length; } store.set(key, { data: all, ct: u.ct }); return {}; },
      abort: async () => { ups.delete(uploadId); } }),
    head: async key => store.has(key) ? { size: store.get(key).data.length, httpMetadata: { contentType: store.get(key).ct } } : null,
    get: async (key, opt) => { const o = store.get(key); if (!o) return null; const d = opt && opt.range ? o.data.slice(opt.range.offset, opt.range.offset + opt.range.length) : o.data; return { body: d }; },
    delete: async key => { store.delete(key); } };
  const ev = mkEnv({ VIDEOS: R2 }), ev0 = mkEnv();
  const au = { Authorization: 'Bearer ' + K };
  const vs = (q, init, env = ev) => worker.fetch(new Request(U + '/api/pocus/videosubir?' + q, Object.assign({ method: 'POST', headers: Object.assign({ 'CF-Connecting-IP': '3.3.3.3' }, init && init.h) }, init && { body: init.body })), env, ctx);
  assert.equal((await vs('op=inicio', { h: { 'Content-Type': 'application/json' }, body: JSON.stringify({ mime: 'video/mp4', size: 10 }) })).status, 401); ok('videos: iniciar sin clave → 401');
  assert.equal((await vs('op=inicio', { h: Object.assign({ 'Content-Type': 'application/json' }, au), body: JSON.stringify({ mime: 'video/mp4', size: 10 }) }, ev0)).status, 501); ok('videos: sin bucket R2 → 501 con mensaje claro');
  assert.equal((await vs('op=inicio', { h: Object.assign({ 'Content-Type': 'application/json' }, au), body: JSON.stringify({ mime: 'video/mp4', size: 400 * 1048576 }) })).status, 413); ok('videos: más de 300 MB → 413');
  assert.equal((await vs('op=inicio', { h: Object.assign({ 'Content-Type': 'application/json' }, au), body: JSON.stringify({ mime: 'application/x-msdownload', size: 10 }) })).status, 415); ok('videos: formato no admitido → 415');
  let ini = await (await vs('op=inicio', { h: Object.assign({ 'Content-Type': 'application/json' }, au), body: JSON.stringify({ mime: 'video/quicktime', size: 20 }) })).json(); assert.ok(ini.id && ini.uploadId);
  const q = '&id=' + ini.id + '&uploadId=' + ini.uploadId;
  assert.equal((await vs('op=parte&n=1' + q, { h: {}, body: new Uint8Array([0, 1, 2, 3, 4, 5, 6, 7, 8, 9]) })).status, 401); ok('videos: parte sin clave → 401');
  const p1 = await (await vs('op=parte&n=1' + q, { h: au, body: new Uint8Array([0, 1, 2, 3, 4, 5, 6, 7, 8, 9]) })).json(), p2 = await (await vs('op=parte&n=2' + q, { h: au, body: new Uint8Array([10, 11, 12, 13, 14, 15, 16, 17, 18, 19]) })).json();
  const fin = body => vs('op=fin' + q, { h: Object.assign({ 'Content-Type': 'application/json' }, au), body: JSON.stringify(body) });
  const parts = [p1, p2];
  assert.equal((await fin({ c: 'cardiaco', titulo: 'Trombo intracavitario del VI', privacidad: false, parts })).status, 400); ok('videos: sin casilla de privacidad → 400 y se descarta');
  assert.equal(store.size, 0); ini = await (await vs('op=inicio', { h: Object.assign({ 'Content-Type': 'application/json' }, au), body: JSON.stringify({ mime: 'video/quicktime', size: 20 }) })).json();
  const q2 = '&id=' + ini.id + '&uploadId=' + ini.uploadId, pa = await (await vs('op=parte&n=1' + q2, { h: au, body: new Uint8Array([0, 1, 2, 3, 4, 5, 6, 7, 8, 9]) })).json(), pb = await (await vs('op=parte&n=2' + q2, { h: au, body: new Uint8Array([10, 11, 12, 13, 14, 15, 16, 17, 18, 19]) })).json();
  const poster = 'data:image/jpeg;base64,/9j/4AAQ';
  let f = await (await vs('op=fin' + q2, { h: Object.assign({ 'Content-Type': 'application/json' }, au), body: JSON.stringify({ c: 'cardiaco', titulo: 'Trombo intracavitario del VI', privacidad: true, parts: [pa, pb], poster }) })).json();
  assert.equal(f.guardada, true); assert.equal(f.id, ini.id); ok('videos: subida por 2 partes completa y queda en la ventana');
  const L = await (await get('/api/pocus/lista?c=cardiaco', ev)).json(); assert.equal(L.items.length, 1); assert.equal(L.items[0].video, true); assert.equal(L.items[0].poster, true); ok('videos: la lista pública marca video y carátula');
  let g1 = await get('/api/pocus/video?id=' + f.id, ev); assert.equal(g1.status, 200); assert.equal(g1.headers.get('content-type'), 'video/quicktime'); assert.equal(g1.headers.get('accept-ranges'), 'bytes'); assert.equal((await g1.arrayBuffer()).byteLength, 20); ok('videos: lectura pública completa');
  let g2 = await get('/api/pocus/video?id=' + f.id, ev, { Range: 'bytes=5-9' }); assert.equal(g2.status, 206); assert.equal(g2.headers.get('content-range'), 'bytes 5-9/20'); assert.deepEqual(Array.from(new Uint8Array(await g2.arrayBuffer())), [5, 6, 7, 8, 9]); ok('videos: Range 206 correcto');
  let g3 = await get('/api/pocus/video?id=' + f.id, ev, { Range: 'bytes=15-' }); assert.equal(g3.headers.get('content-range'), 'bytes 15-19/20');
  let g4 = await get('/api/pocus/video?id=' + f.id, ev, { Range: 'bytes=-4' }); assert.equal(g4.headers.get('content-range'), 'bytes 16-19/20'); assert.equal((await get('/api/pocus/video?id=' + f.id, ev, { Range: 'bytes=99-' })).status, 416); ok('videos: Range abierto, sufijo y fuera de rango (416)');
  assert.equal((await get('/api/pocus/video?id=aaaaaaaaaaaa', ev)).status, 404); ok('videos: id inexistente → 404');
  assert.equal((await get('/api/pocus/agregar?id=' + f.id, ev, {}, 'DELETE')).status, 401); assert.equal(store.size, 1); ok('videos: borrar sin clave → 401, el video sigue');
  assert.equal((await (await get('/api/pocus/agregar?id=' + f.id, ev, au, 'DELETE')).json()).borrada, true); assert.equal(store.size, 0); assert.equal((await (await get('/api/pocus/lista?c=cardiaco', ev)).json()).items.length, 0); ok('videos: borrar con clave quita ficha y objeto R2');
  assert.equal((await (await get('/api/health', ev)).json()).videos, true); assert.equal((await (await get('/api/health', ev0)).json()).videos, false); ok('health informa si hay almacenamiento de videos'); }
// ---- consulta de fármaco desde la ventana de medicación (30-dic-2026): se puede guardar con la clave aunque no haya consultado el libro, y pasa a «Otros medicamentos»
{
  const A = { Authorization: 'Bearer clave-de-revision-larga-123' };
  const env3 = mkEnv(); const QM = 'Fármaco «metotrexato» en obesidad: ¿suspender, continuar u opcional antes de cirugía? Primero buscar_memoria; si no hay, PubMed, JAMA, Cochrane, ClinicalTrials (2022+), en FUERA DEL LIBRO, NO verificado. Sin dosis. Sin mencionar imágenes ni casos previos.';
  assert.ok(QM.length <= 300);
  assert.equal((await (await get('/api/medhab/otros', env3, {})).json()).items.length, 0);
  await chat(QM, RESP(), { sinLibro: true }, env3, '4.4.4.9');
  const rc = await (await worker.fetch(new Request(U + '/api/memoria/confirmar', { method: 'POST', headers: Object.assign({ 'CF-Connecting-IP': '9.9.9.8', 'Content-Type': 'application/json' }, A), body: JSON.stringify({ q: QM }) }), env3, ctx)).json();
  assert.equal(rc.guardada, true, JSON.stringify(rc));
  const ol = await (await get('/api/medhab/otros', env3, {})).json();
  assert.equal(ol.items.length, 1); assert.equal(ol.items[0].farmaco, 'metotrexato'); assert.ok(ol.items[0].resumen.length > 40 && !/\d\s*mg/i.test(ol.items[0].resumen));
  ok('consulta de fármaco: se guarda con la clave sin exigir libro y aparece en «Otros medicamentos» (sin dosis)');
}
// ---- regla del autor 30-dic-2026: lo que manda guardar con su clave SIEMPRE se guarda (aunque el servidor no tenga la respuesta anotada)
{
  const A = { Authorization: 'Bearer clave-de-revision-larga-123' };
  const env4 = mkEnv(); const QX = 'Fármaco «micofenolato de mofetilo» en obesidad: ¿suspender, continuar u opcional antes de cirugía? Sin mencionar imágenes ni casos previos.';
  const TX = '**FUERA DEL LIBRO · PubMed · NO VERIFICADO POR LOS AUTORES**\nMicofenolato: la revisión sugiere continuarlo en el perioperatorio de bajo riesgo y vigilar infecciones (PMID 12345678).\nEl paciente de 60 años con 130 kg y 45 mg de otra droga no cambia la conducta.';
  const rr = await (await worker.fetch(new Request(U + '/api/memoria/confirmar', { method: 'POST', headers: Object.assign({ 'CF-Connecting-IP': '9.9.9.7', 'Content-Type': 'application/json' }, A), body: JSON.stringify({ q: QX, respuesta: TX }) }), env4, ctx)).json();
  assert.equal(rr.guardada, true, JSON.stringify(rr));
  const l4 = await lista(env4); assert.equal(l4.length, 1); assert.equal(l4[0].verificada_por_autor, true); assert.match(l4[0].respuesta, /45 mg/);
  assert.equal((await (await worker.fetch(new Request(U + '/api/memoria/confirmar', { method: 'POST', headers: { 'CF-Connecting-IP': '9.9.9.7', 'Content-Type': 'application/json' }, body: JSON.stringify({ q: QX, respuesta: TX }) }), env4, ctx)).status), 401);
  const ol4 = await (await get('/api/medhab/otros', env4, {})).json(); assert.equal(ol4.items.length, 1); assert.ok(!/45 mg/.test(ol4.items[0].resumen));
  ok('el autor con clave guarda siempre (sin filtros) aunque el servidor no tenga la respuesta; sin clave no; «Otros medicamentos» no muestra dosis');
}
srv.close(); console.log('\nTODAS LAS PRUEBAS DE MEMORIA PASARON (' + n + ')');

/* Fármacos distintos con el mismo texto fijo NO se confunden (31-dic-2026: glucagón y somatotropina no se guardaban porque coincidían 0,91 con metotrexato). */
{
  const { otroFarmaco } = await import('../src/memoria.js');
  const P = f => 'Fármaco «' + f + '» en obesidad: ¿suspender, continuar u opcional antes de cirugía? Primero buscar_memoria; si no hay, PubMed, JAMA, Cochrane, ClinicalTrials (2022+), en FUERA DEL LIBRO, NO verificado. Sin dosis.';
  assert.equal(otroFarmaco(P('glucagón'), P('metotrexato')), true);
  assert.equal(otroFarmaco(P('Glucagon'), P('glucagón')), false);
  assert.equal(otroFarmaco('¿Cuánto dura el sugammadex?', P('glucagón')), false);
  ok('fármacos distintos no se confunden en la memoria');
}
