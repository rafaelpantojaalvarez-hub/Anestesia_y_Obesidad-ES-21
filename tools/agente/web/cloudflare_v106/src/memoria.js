/* Memoria de consultas de «AI Anesthesia & Obesity» (libro v106).
 *
 * QUÉ ES: una libreta del servidor. Cuando una pregunta NO se responde con el libro y la IA tuvo que buscar fuera
 *   (bloque «FUERA DEL LIBRO»), el Worker guarda pregunta general + respuesta + fuentes. Si luego alguien hace la misma
 *   pregunta (o una muy parecida), la IA puede mostrar lo guardado con la marca «DATO NO VERIFICADO POR EL AUTOR».
 * QUÉ NO ES: no re-entrena ni modifica el modelo. Es memoria de consulta.
 *
 * REGLAS DE SEGURIDAD (todas se aplican en el servidor):
 *  - No hay ruta pública de escritura: solo el Worker escribe, después de una respuesta real de la API (guardarDesdeRespuesta).
 *  - Nunca se guarda si hay imágenes, datos del paciente en la pregunta, o la pregunta es de dosis.
 *  - Las respuestas se guardan SIN líneas con dosis (se sustituyen por un aviso): las dosis salen solo del libro/calculadora.
 *  - Todo PMID citado debe haber sido devuelto por PubMed en esa misma consulta (nunca se guardan PMID inventados).
 *  - No se sobrescribe: una pregunta ya guardada o casi igual se ignora. Tope de entradas y de escrituras por día.
 *  - El libro siempre gana: la herramienta de lectura se usa solo si el libro no cubre el tema (regla del prompt + comprobación en la página).
 */

const STOP = new Set(('de la el los las un una unos unas y o u en a al del por para con sin sobre entre es son ser que se su sus lo le les como mas pero si no ' +
  'cual cuales cuando donde hay esta este estos estas the of and or in on for to with without is are be what which how when does do can should a an it its by from at as ' +
  'paciente pacientes patient patients cirugia surgery anestesia anesthesia obesidad obesity obeso obeso obese').split(/\s+/));

export function sinAcentos(s) { return String(s || '').normalize('NFD').replace(/[\u0300-\u036f]/g, ''); }

export function tokens(s) {
  const t = sinAcentos(s).toLowerCase().replace(/[^a-z0-9 ]/g, ' ').split(/\s+/).filter(w => w.length > 2 && !STOP.has(w));
  return Array.from(new Set(t.map(w => (w.length > 4 && w.endsWith('s') ? w.slice(0, -1) : w))));
}
/* Consultas de fármacos («Fármaco «X» en obesidad: …»): el texto fijo domina los tokens y dos fármacos distintos salían «casi iguales» (0,91). Si ambas preguntas nombran un fármaco y es distinto, NO son la misma. */
export function otroFarmaco(a, b) {
  const f = s => { const m = /(?:F[aá]rmaco|Drug)\s*«([^»]{2,60})»/i.exec(String(s || '')); return m ? sinAcentos(m[1]).toLowerCase().replace(/[^a-z0-9]/g, '') : ''; };
  const x = f(a), y = f(b); return !!x && !!y && x !== y;
}
export function jaccard(a, b) {
  if (!a.length || !b.length) return 0;
  const sb = new Set(b); let inter = 0;
  for (const w of a) if (sb.has(w)) inter++;
  return inter / (a.length + b.length - inter);
}
function comunes(a, b) { const sb = new Set(b); return a.filter(w => sb.has(w)).length; }

/* ---------- filtros de privacidad y de dosis ---------- */
/* REGLA FIJA DEL AUTOR (28-dic-2026): peso, talla, sexo, edad, fechas y datos demográficos NUNCA bloquean un guardado ni una búsqueda.
   Solo se bloquea si se ve el NOMBRE del paciente (o su cara, que se avisa en la tarjeta de privacidad). Aquí: nombre propio con tratamiento
   (Sr./Sra./Don/Doña/Mr./Mrs.…) o frases de presentación («se llama», «me llamo», «named», «name is»), y número de cédula/historia clínica rotulado. */
const RX_NOMBRE_TITULO = /\b(?:[Ss]r|[Ss]ra|[Ss]e[nñ]or|[Ss]e[nñ]ora|[Dd]on|[Dd]o[nñ]a|[Mm]r|[Mm]rs|[Mm]s)\.?\s+[A-ZÁÉÍÓÚÑ][a-záéíóúñ]+/;
const RX_NOMBRE_FRASE = /\b(se llama|su nombre es|su nombre|named|name is|me llamo|paciente (?:llamad[oa]|de nombre))\b/i;
const RX_ID_ROTULADO = /\b(hc|historia cl[ií]nica|c[eé]dula|dni|cc)\b\s*[:#]?\s*\d/i;
const RX_PACIENTE = { test(q) { q = String(q || ''); return RX_NOMBRE_TITULO.test(q) || RX_NOMBRE_FRASE.test(q) || RX_ID_ROTULADO.test(q); }, exec(q) { q = String(q || ''); return RX_NOMBRE_TITULO.exec(q) || RX_NOMBRE_FRASE.exec(q) || RX_ID_ROTULADO.exec(q); } };
const RX_PACIENTE_IMG = RX_PACIENTE;
export function tieneDatosPaciente(q) { return RX_PACIENTE.test(String(q || '')); }
/* Devuelve el fragmento que activó el filtro (para decirle al autor QUÉ lo bloqueó), o ''. img=true: filtro del texto de un análisis de imagen. */
export function hallazgoPaciente(q, img) { const m = (img ? RX_PACIENTE_IMG : RX_PACIENTE).exec(String(q || '')); return m ? m[0].trim().slice(0, 40) : ''; }

const RX_PREG_DOSIS = /\b(dosis|dose|doses|dosing|dosage|posolog|cu[aá]nto|how much|mg|mcg|µg|μg|ml|ui|iu|infusi[oó]n|infusion|bolo|bolus|mg\/kg|titular|titrat)/i;
export function esPreguntaDeDosis(q) { return RX_PREG_DOSIS.test(sinAcentos(q)) || RX_PREG_DOSIS.test(String(q || '')); }

const RX_DOSIS = /(\d[\d.,]*\s*(?:[-–—a]\s*\d[\d.,]*\s*)?(?:mg|mcg|µg|μg|ug|ml|mL|UI|IU|mEq|mmol|g)\b|\b(?:mg|mcg|µg|μg|ug)\s*\/\s*(?:kg|h|min|d[ií]a|day|dl|l)\b|\d\s*(?:mg|mcg|µg|μg|ug)\s*\/\s*kg)/i;
export const AVISO_FINAL = '\n\n_Esta información no reemplaza el criterio del médico: el especialista decide y tiene la última palabra en la conducta. / This information does not replace medical judgment: the specialist decides and has the final word._';
export const AVISO_DOSIS = '[dosis omitida: las dosis se calculan solo con el libro y la calculadora]';

/* Deja solo el bloque «FUERA DEL LIBRO / OUTSIDE THE BOOK» y quita toda línea con cifras de dosis. null si no queda nada útil. */
export function limpiarRespuesta(texto, permitirDosis, autor) {
  const t = String(texto || '');
  const m = /(\*\*)?\s*(FUERA DEL LIBRO|OUTSIDE THE BOOK)/i.exec(t);
  if (!m && !autor) return null;
  // botón del autor: si la respuesta no trae el bloque, se guarda toda con la etiqueta de «no verificado»
  const bloque = m ? t.slice(m.index) : '**FUERA DEL LIBRO · guardada a pedido del autor · DATO NO VERIFICADO POR EL AUTOR**\n' + t;
  const out = []; let omitio = false;
  for (const ln of bloque.split(/\r?\n/)) {
    if (!permitirDosis && RX_DOSIS.test(ln)) { if (!omitio) { out.push('• ' + AVISO_DOSIS); omitio = true; } continue; }
    omitio = false; out.push(ln);
  }
  const res = out.join('\n').replace(/\n{3,}/g, '\n\n').trim();
  const util = res.replace(AVISO_DOSIS, '').replace(/\*\*[^*]*\*\*/, '').trim();
  return util.length >= (autor ? 60 : 120) ? res.slice(0, 3350) + AVISO_FINAL : null;
}
/* Texto de un ANÁLISIS DE IMAGEN que el autor decide guardar (botón con clave): se conserva completo (el diagnóstico va al final); sin dosis salvo permitirDosis. null si no queda nada útil. */
export function limpiarAnalisis(texto, permitirDosis) {
  const out = []; let omitio = false;
  for (const ln of String(texto || '').split(/\r?\n/)) {
    if (!permitirDosis && RX_DOSIS.test(ln)) { if (!omitio) { out.push('• ' + AVISO_DOSIS); omitio = true; } continue; }
    omitio = false; out.push(ln);
  }
  const res = out.join('\n').replace(/\n{3,}/g, '\n\n').trim();
  if (res.replace(AVISO_DOSIS, '').trim().length < 80) return null;
  return '**ANÁLISIS DE IMAGEN POR LA IA · guardado a pedido del autor · NO VERIFICADO POR LOS AUTORES**\n' + res + AVISO_FINAL;
}
export function pmidsDe(texto) {
  const s = new Set(); const re = /PMID\s*[:#]?\s*(\d{6,9})/gi; let m;
  while ((m = re.exec(String(texto || '')))) s.add(m[1]);
  return Array.from(s);
}

/* ---------- decisión de guardar (puro: recibe el cuerpo ya validado y el texto final de la IA) ---------- */
export function preguntaOriginal(messages) {
  for (let i = messages.length - 1; i >= 1; i--) {
    const m = messages[i];
    if (m.role === 'user' && typeof m.content === 'string') return m.content.trim();
  }
  return '';
}
function bloques(messages) { const o = []; for (const m of messages) if (Array.isArray(m.content)) for (const b of m.content) o.push(b); return o; }

/* Devuelve {ok:true, entrada} o {ok:false, motivo}. */
/* opts.autor = candidato para el botón del autor: no aplica el filtro de «pregunta de dosis» (y, si opts.permitirDosis, tampoco borra las líneas con dosis).
   Con opts.autor SÍ se permite que la conversación tenga imágenes (solo se guarda el TEXTO; las imágenes nunca; el autor decidió el 23-dic-2026). Los filtros duros (imágenes —salvo autor—, datos del paciente, sin libro, PMID no devuelto por PubMed) se aplican SIEMPRE. */
export function evaluarGuardado(body, textoFinal, opts) {
  opts = opts || {};
  const msgs = body.messages || [];
  const bl = bloques(msgs);
  if (!body.stream || !(body.tools || []).some(t => t.name === 'buscar_pubmed')) return { ok: false, codigo: 'NO_CHAT', motivo: 'no es el chat de la página' };
  if (!opts.autor && bl.some(b => b.type === 'image')) return { ok: false, codigo: 'IMAGEN', motivo: 'tiene imágenes' };
  const first = msgs[0] && typeof msgs[0].content === 'string' ? msgs[0].content : (msgs[0] && msgs[0].content && msgs[0].content[0] && msgs[0].content[0].text) || '';
  if (!/IA de Anestesia y Obesidad/.test(first)) return { ok: false, codigo: 'NO_CHAT', motivo: 'sin las reglas de la página' };
  if (!opts.autor && !bl.some(b => b.type === 'tool_use' && b.name === 'buscar_libro')) return { ok: false, codigo: 'SIN_LIBRO', motivo: 'no consultó el libro primero' };
  const usoMem = bl.some(b => b.type === 'tool_result' && /"encontrado"\s*:\s*true/.test(String(b.content || '')));
  if (usoMem) return { ok: false, codigo: 'DESDE_MEMORIA', motivo: 'respuesta tomada de la memoria' };
  const q = preguntaOriginal(msgs);
  if (q.length < 8 || q.length > 300) return { ok: false, codigo: 'LARGO', motivo: 'pregunta de longitud no válida' };
  if (tieneDatosPaciente(q)) return { ok: false, codigo: 'DATOS_PACIENTE', motivo: 'la pregunta trae datos del paciente' };
  if (!opts.autor && esPreguntaDeDosis(q)) return { ok: false, codigo: 'DOSIS', motivo: 'pregunta de dosis' };
  const resp = limpiarRespuesta(textoFinal, !!opts.permitirDosis, !!opts.autor);
  if (!resp) return { ok: false, codigo: 'SIN_BLOQUE', motivo: 'sin bloque «fuera del libro» útil' };
  if (tieneDatosPaciente(resp.replace(/PMID\s*[:#]?\s*\d+/gi, ''))) return { ok: false, codigo: 'DATOS_PACIENTE', motivo: 'la respuesta trae datos del paciente' };
  // PMID: solo los devueltos por PubMed en esta misma consulta
  const devueltos = new Set(); let pubmedLlamado = false;
  const usos = new Map();
  for (const b of bl) if (b.type === 'tool_use' && b.name === 'buscar_pubmed') { pubmedLlamado = true; usos.set(b.id, b); }
  for (const b of bl) if (b.type === 'tool_result' && usos.has(b.tool_use_id)) {
    const re = /"pmid"\s*:\s*"?(\d{6,9})|"pmids"\s*:\s*\[([^\]]*)\]/g; let m; const c = String(b.content || '');
    while ((m = re.exec(c))) { if (m[1]) devueltos.add(m[1]); else (m[2].match(/\d{6,9}/g) || []).forEach(x => devueltos.add(x)); }
  }
  const citados = pmidsDe(resp);
  if (citados.some(p => !devueltos.has(p))) return { ok: false, codigo: 'PMID', motivo: 'cita un PMID que PubMed no devolvió' };
  const kw = []; for (const u of usos.values()) if (u.input && u.input.consulta) kw.push(String(u.input.consulta).slice(0, 200));
  return { ok: true, entrada: { pregunta: q, palabras_clave: kw.join(' | '), respuesta: resp, pmids: citados, fuente: citados.length ? 'PubMed' : (pubmedLlamado ? 'Claude (PubMed sin resultados útiles)' : 'Claude') } };
}

/* ---------- Durable Object: almacenamiento ---------- */
async function sha12(s) {
  const b = await crypto.subtle.digest('SHA-256', new TextEncoder().encode(s));
  return Array.from(new Uint8Array(b)).slice(0, 8).map(x => x.toString(16).padStart(2, '0')).join('');
}
export class Memoria {
  constructor(state) { this.state = state; }
  async todas() { return Array.from((await this.state.storage.list({ prefix: 'e:' })).values()); }
  async fetch(request) {
    const { op, args } = await request.json(); const a = args || {};
    let out;
    if (op === 'buscar') out = await this.buscar(a);
    else if (op === 'estado') out = await this.estado(a);
    else if (op === 'medhab_lista') out = await this.medhabLista();
    else if (op === 'intento') out = await this.intento(a);
    else if (op === 'guardar') out = await this.guardar(a);
    else if (op === 'aportar') out = await this.aportar(a);
    else if (op === 'pendiente') out = await this.pendiente(a);
    else if (op === 'confirmar') out = await this.confirmar(a);
    else if (op === 'confirmar_texto') out = await this.confirmarTexto(a);
    else if (op === 'confirmar_chat') out = await this.confirmarChat(a);
    else if (op === 'caso') out = await this.caso(a);
    else if (op === 'patrones') out = await this.patrones(a);
    else if (op === 'correccion_add') out = await this.correccionAdd(a);
    else if (op === 'correcciones') out = await this.correcciones(a);
    else if (op === 'pocus_add') out = await this.pocusAdd(a);
    else if (op === 'pocus_lista') out = await this.pocusLista(a);
    else if (op === 'pocus_img') out = { data: (await this.state.storage.get('xi:' + String(a.id || '').replace(/[^a-f0-9]/g, ''))) || null };
    else if (op === 'pocus_borrar') out = await this.pocusBorrar(a);
    else if (op === 'frame') out = { data: (await this.state.storage.get('f:' + String(a.id || '').replace(/[^a-f0-9]/g, '') + ':' + (parseInt(a.n, 10) || 0))) || null };
    else if (op === 'listar') {
      const cs = Array.from((await this.state.storage.list({ prefix: 'c:' })).values()).map(c => ({ id: c.id, tipo: 'correccion_imagen', pregunta: 'CORRECCIÓN DE IMAGEN: ' + c.dx + ' (la IA había dicho: ' + c.dx_ia + ')', respuesta: c.texto + (c.nota ? '\nNota: ' + c.nota : ''), fecha: c.fecha, usos: 0, verificada_por_autor: true, fuente: 'Corrección del autor a un análisis de imagen' }));
      out = { entradas: (await this.todas()).concat(cs).sort((x, y) => String(y.fecha).localeCompare(String(x.fecha))) };
    }
    else if (op === 'borrar') { const id = String(a.id || ''); const ex = await this.state.storage.get('e:' + id); if (ex) { await this.state.storage.delete('e:' + id); for (let n = 0; n < (ex.n_frames || 0); n++) await this.state.storage.delete('f:' + id + ':' + n); } const co = ex ? null : await this.state.storage.get('c:' + id); if (co) await this.state.storage.delete('c:' + id); out = { borrada: !!ex || !!co }; }
    else out = { error: 'op desconocida' };
    return new Response(JSON.stringify(out), { headers: { 'Content-Type': 'application/json' } });
  }
  async buscar({ q, umbral }) {
    const tq = tokens(q); if (tq.length < 2) return { encontrado: false };
    let mejor = null, ms = 0;
    for (const e of await this.todas()) {
      if (otroFarmaco(q, e.pregunta)) continue;
      const s = Math.max(jaccard(tq, e.t_pregunta || []), jaccard(tq, e.t_clave || []));
      const c = Math.max(comunes(tq, e.t_pregunta || []), comunes(tq, e.t_clave || []));
      if (c >= 2 && s > ms) { ms = s; mejor = e; }
      if (e.t_texto && e.t_texto.length) {   // aporte del autor: la pregunta debe quedar cubierta por el tema y el texto del aporte
        const cc = comunes(tq, e.t_texto.concat(e.t_pregunta || [], e.t_clave || [])), cob = cc / tq.length;
        if (cc >= 3 && cob >= 0.6 && cob * 0.9 > ms) { ms = Math.max(cob * 0.9, 0.56); mejor = e; }
      }
    }
    if (!mejor || ms < (umbral || 0.55)) return { encontrado: false };
    mejor.usos = (mejor.usos || 0) + 1; mejor.ultimo_uso = new Date().toISOString();
    await this.state.storage.put('e:' + mejor.id, mejor);
    return { encontrado: true, similitud: Math.round(ms * 100) / 100, entrada: { id: mejor.id, pregunta: mejor.pregunta, respuesta: mejor.respuesta, pmids: mejor.pmids, tipo: mejor.tipo || 'respuesta', fuente: mejor.fuente, fecha: mejor.fecha, verificada_por_autor: !!mejor.verificada_por_autor, veces_usada: mejor.usos } };
  }
  /* Sin escribir nada: ¿hay una entrada igual o muy parecida?  reciente = guardada hace menos de 15 min (la acaba de guardar el servidor). */
  async estado({ q }) {
    const tq = tokens(q); if (tq.length < 2) return { existe: false };
    for (const e of await this.todas()) if (!otroFarmaco(q, e.pregunta) && jaccard(tq, e.t_pregunta || []) >= 0.7) return { existe: true, reciente: Date.now() - Date.parse(e.fecha) < 15 * 60 * 1000 };
    const it = await this.state.storage.get('i:' + await sha12(tq.slice().sort().join(' ')));
    return it && Date.now() - Date.parse(it.fecha) < 6 * 3600 * 1000 ? { existe: false, codigo: it.codigo } : { existe: false };
  }
  /* Anota SOLO el código del motivo por el que no se guardó (no el texto de la pregunta): lo usa el botón para explicarse. Máx. 300, se borran los viejos. */
  async intento({ q, codigo }) {
    const tq = tokens(q); if (tq.length < 2) return { anotado: false };
    await this.state.storage.put('i:' + await sha12(tq.slice().sort().join(' ')), { codigo: String(codigo || 'OTRO').slice(0, 20), fecha: new Date().toISOString() });
    const todos = Array.from((await this.state.storage.list({ prefix: 'i:' })).entries());
    if (todos.length > 300) for (const [k] of todos.sort((x, y) => String(x[1].fecha).localeCompare(String(y[1].fecha))).slice(0, todos.length - 300)) await this.state.storage.delete(k);
    return { anotado: true };
  }
  /* Lista pública para «Otros medicamentos» de la ventana de medicación habitual (autor, 30-dic-2026): solo consultas de fármacos que el autor verificó y guardó; SIN dosis. */
  async medhabLista() {
    const RE = /^(?:F[aá]rmaco|Drug)\s*«([^»]{2,60})»/i, items = [];
    for (const e of await this.todas()) {
      const mm = RE.exec(String(e.pregunta || '')); if (!mm || !e.verificada_por_autor) continue;
      const ls = String(e.respuesta || '').split(/\r?\n/).filter(x => !RX_DOSIS.test(x) && x.indexOf(AVISO_DOSIS) < 0).map(x => x.replace(/\*\*|^#+\s*/g, '').trim()).filter(Boolean);
      const resumen = ls.slice(1).join(' ').replace(/\s+/g, ' ').slice(0, 700);
      if (resumen.length < 40) continue;
      items.push({ farmaco: mm[1].trim(), resumen, pmids: (e.pmids || []).slice(0, 5), fecha: String(e.fecha_verificada || e.fecha || '').slice(0, 10) });
    }
    return { items: items.slice(0, 200) };
  }
  /* Candidata para el botón del autor: la guarda el SERVIDOR (texto real de la IA, ya filtrado). Dura 24 h; máx. 100. El cliente nunca aporta el texto. */
  async pendiente({ entrada }) {
    const tp = tokens(entrada.pregunta); if (tp.length < 2) return { ok: false };
    await this.state.storage.put('p:' + await sha12(tp.slice().sort().join(' ')), { entrada, fecha: new Date().toISOString() });
    const todos = Array.from((await this.state.storage.list({ prefix: 'p:' })).entries()).sort((x, y) => String(x[1].fecha).localeCompare(String(y[1].fecha)));
    for (const [k, v] of todos) if (Date.now() - Date.parse(v.fecha) > 24 * 3600 * 1000) await this.state.storage.delete(k);
    const resto = todos.filter(([, v]) => Date.now() - Date.parse(v.fecha) <= 24 * 3600 * 1000);
    for (const [k] of resto.slice(0, Math.max(0, resto.length - 100))) await this.state.storage.delete(k);
    return { ok: true };
  }
  /* El autor pulsó «Agregar»: guarda la candidata del servidor como verificada_por_autor (sin topes de escritura; el límite de entradas sí aplica).
     Si ya había una entrada casi igual (guardado automático), solo se marca como verificada. */
  async confirmar({ q, max }) {
    const tq = tokens(q); if (tq.length < 2) return { guardada: false, codigo: 'LARGO' };
    for (const e of await this.todas()) if (!otroFarmaco(q, e.pregunta) && jaccard(tq, e.t_pregunta || []) >= 0.7) {
      e.verificada_por_autor = true; e.fecha_verificada = new Date().toISOString(); await this.state.storage.put('e:' + e.id, e); return { guardada: true, ya: true, id: e.id };
    }
    const k = 'p:' + await sha12(tq.slice().sort().join(' ')); const p = await this.state.storage.get(k);
    if (!p || Date.now() - Date.parse(p.fecha) > 24 * 3600 * 1000) return { guardada: false, codigo: 'NO_ENCONTRADA' };
    const lista = await this.todas(); if (lista.length >= (max || 800)) return { guardada: false, codigo: 'LLENA' };
    const en = p.entrada, tp = tokens(en.pregunta), id = await sha12(tp.slice().sort().join(' '));
    const e = { id, pregunta: en.pregunta.slice(0, 300), respuesta: en.respuesta.slice(0, 3500), pmids: (en.pmids || []).slice(0, 12), fuente: String(en.fuente || '').slice(0, 80),
      fecha: new Date().toISOString(), usos: 0, t_pregunta: tp, t_clave: tokens(en.palabras_clave || ''), verificada_por_autor: true, fecha_verificada: new Date().toISOString() };
    await this.state.storage.put('e:' + id, e); await this.state.storage.delete(k);
    return { guardada: true, id };
  }
  /* El autor pulsó «Guardar» en la respuesta de un ANÁLISIS DE IMAGEN (esa respuesta se arma en la página con varias lecturas, así que el servidor no la vio).
     El texto viene del cliente, pero SOLO entra con la clave del autor y tras los filtros del Worker (datos del paciente, PMID, dosis). Nunca guarda la imagen. */
  async confirmarTexto({ entrada, max, frames, tipo_img }) {
    const fr = (frames || []).slice(0, 3);
    const guardarFrames = async (id, e) => { for (let n = 0; n < fr.length; n++) await this.state.storage.put('f:' + id + ':' + n, fr[n]); e.n_frames = fr.length; e.tipo_img = String(tipo_img || 'auto').slice(0, 20); };
    const tp = tokens(entrada.pregunta); if (tp.length < 2) return { guardada: false, codigo: 'LARGO' };
    const id = await sha12('img:' + tp.slice().sort().join(' ') + '|' + entrada.respuesta.length + '|' + entrada.respuesta.slice(0, 80));
    const previa = await this.state.storage.get('e:' + id);
    if (previa) { previa.verificada_por_autor = true; previa.fecha_verificada = new Date().toISOString(); if (fr.length && !previa.n_frames) await guardarFrames(id, previa); await this.state.storage.put('e:' + id, previa); return { guardada: true, ya: true, id, fotogramas: previa.n_frames || 0 }; }
    if ((await this.todas()).length >= (max || 800)) return { guardada: false, codigo: 'LLENA' };
    const e = { id, tipo: 'respuesta_imagen', pregunta: entrada.pregunta.slice(0, 300), respuesta: entrada.respuesta.slice(0, 20200), pmids: [], fuente: 'Análisis de imagen por la IA (guardado por el autor)',
      fecha: new Date().toISOString(), usos: 0, t_pregunta: tp, t_clave: tokens(entrada.respuesta.slice(0, 600)), verificada_por_autor: true, fecha_verificada: new Date().toISOString() };
    if (fr.length) await guardarFrames(id, e);
    await this.state.storage.put('e:' + id, e);
    return { guardada: true, id, fotogramas: fr.length };
  }
  /* Respuesta del chat que el autor manda guardar con su clave (30-dic-2026): se guarda SIEMPRE, sin filtros (el autor ya la revisó). Reemplaza si ya había una igual. */
  async confirmarChat({ entrada, max }) {
    const tp = tokens(entrada.pregunta); if (tp.length < 2) return { guardada: false, codigo: 'LARGO' };
    const id = await sha12('chat:' + tp.slice().sort().join(' '));
    const previa = await this.state.storage.get('e:' + id);
    if (!previa && (await this.todas()).length >= (max || 800)) return { guardada: false, codigo: 'LLENA' };
    const pm = Array.from(new Set((entrada.respuesta.match(/PMID\s*[:#]?\s*(\d{6,9})/gi) || []).map(x => x.replace(/\D/g, '')))).slice(0, 12);
    const e = { id, tipo: 'respuesta_chat', pregunta: entrada.pregunta.slice(0, 300), respuesta: entrada.respuesta.slice(0, 20000), pmids: pm, fuente: 'Consulta a PubMed y fuentes (guardada por el autor)',
      fecha: new Date().toISOString(), usos: previa ? previa.usos || 0 : 0, t_pregunta: tp, t_clave: tokens(entrada.respuesta.slice(0, 600)), verificada_por_autor: true, fecha_verificada: new Date().toISOString() };
    await this.state.storage.put('e:' + id, e);
    return { guardada: true, id, ya: !!previa };
  }
  /* PATRONES (29-dic-2026, autor): análisis de imagen guardado CON su imagen; la página los usa como referencia en análisis nuevos parecidos. */
  async patrones({ limite }) {
    const l = (await this.todas()).filter(e => e.tipo === 'respuesta_imagen' && e.n_frames > 0).sort((x, y) => String(y.fecha).localeCompare(String(x.fecha))).slice(0, limite || 30);
    return { patrones: l.map(e => ({ id: e.id, tipo: e.tipo_img || 'auto', pregunta: e.pregunta, resumen: String(e.respuesta || '').replace(/\s+/g, ' ').slice(0, 900), n: e.n_frames })) };
  }
  /* CORRECCIÓN de un análisis de imagen (solo el autor, ruta con clave): «la IA dijo X, lo correcto es Y». Se guarda aparte ('c:') y se entrega a cada
     análisis de imagen nuevo como «error previo de la IA» (solo texto; nunca la imagen). */
  async correccionAdd({ tipo, dx_ia, dx, texto, nota, max }) {
    const lista = Array.from((await this.state.storage.list({ prefix: 'c:' })).values());
    if (lista.length >= (max || 300)) return { guardada: false, codigo: 'LLENA' };
    const id = await sha12('corr:' + tokens(dx).slice().sort().join(' ') + '|' + String(texto).slice(0, 120));
    const ya = await this.state.storage.get('c:' + id);
    const e = { id, tipo: String(tipo || 'otro').slice(0, 20), dx_ia: String(dx_ia || '').slice(0, 200), dx: String(dx).slice(0, 300), texto: String(texto || '').slice(0, 1500), nota: String(nota || '').slice(0, 400), fecha: new Date().toISOString() };
    await this.state.storage.put('c:' + id, e);
    return { guardada: true, ya: !!ya, id, total: ya ? lista.length : lista.length + 1 };
  }
  async correcciones({ limite }) {
    const l = Array.from((await this.state.storage.list({ prefix: 'c:' })).values()).sort((x, y) => String(y.fecha).localeCompare(String(x.fecha)));
    return { correcciones: l.slice(0, limite || 15) };
  }
  /* El autor ALIMENTA la memoria con un texto/artículo revisado por él (la ruta exige su clave). Queda verificada_por_autor, con dosis tal cual. */
  async aportar({ titulo, texto, fuente, pmids, claves, max }) {
    const tp = tokens(titulo); if (tp.length < 2) return { guardada: false, codigo: 'TITULO' };
    const lista = await this.todas();
    if (lista.length >= (max || 800)) return { guardada: false, codigo: 'LLENA' };
    for (const e of lista) if (jaccard(tp, e.t_pregunta || []) >= 0.7) return { guardada: false, codigo: 'YA_EXISTE', id: e.id, pregunta: e.pregunta };
    const frec = new Map(); for (const w of tokens(texto)) frec.set(w, (frec.get(w) || 0) + 1);
    const tt = Array.from(frec.keys()).slice(0, 400);   // vocabulario del texto, para encontrarlo con preguntas con otras palabras
    const id = await sha12(tp.slice().sort().join(' '));
    const e = { id, tipo: 'aporte_autor', pregunta: String(titulo).slice(0, 300), respuesta: String(texto).slice(0, 20000) + AVISO_FINAL, pmids: (pmids || []).slice(0, 12), fuente: String(fuente || 'Aporte del autor').slice(0, 120),
      fecha: new Date().toISOString(), usos: 0, t_pregunta: tp, t_clave: tokens(claves || ''), t_texto: tt, verificada_por_autor: true, fecha_verificada: new Date().toISOString() };
    await this.state.storage.put('e:' + id, e);
    return { guardada: true, id };
  }
  /* CASO DE REFERENCIA con imagen o video (solo el autor, ruta con clave): ficha escrita por él + 1 a 4 fotogramas JPEG (data URL).
     La IA no «ve» los fotogramas al responder: aprende de la ficha (hallazgos y diagnóstico del autor). Los fotogramas se guardan para que el autor los revise. */
  async caso({ titulo, tipo, descripcion, diagnostico, transcripcion, fuente, claves, frames, max }) {
    const tp = tokens(titulo); if (tp.length < 2) return { guardada: false, codigo: 'TITULO' };
    const lista = await this.todas();
    if (lista.length >= (max || 800)) return { guardada: false, codigo: 'LLENA' };
    for (const e of lista) if (jaccard(tp, e.t_pregunta || []) >= 0.7) return { guardada: false, codigo: 'YA_EXISTE', id: e.id, pregunta: e.pregunta };
    const id = await sha12('caso:' + tp.slice().sort().join(' '));
    const fr = (frames || []).slice(0, 4);
    for (let n = 0; n < fr.length; n++) await this.state.storage.put('f:' + id + ':' + n, fr[n]);
    const t = tipo === 'video' ? 'video' : 'imagen';
    const cuerpo = 'CASO DE REFERENCIA DEL AUTOR (' + t + ').\nHallazgos descritos por el autor: ' + String(descripcion).slice(0, 2500) + '\nDiagnóstico / interpretación del autor: ' + String(diagnostico).slice(0, 800) +
      (transcripcion ? '\nAudio del video (transcrito, no revisado): ' + String(transcripcion).slice(0, 1500) : '');
    const frec = new Map(); for (const w of tokens(titulo + ' ' + descripcion + ' ' + diagnostico + ' ' + (transcripcion || ''))) frec.set(w, 1);
    const e = { id, tipo: 'caso_' + t, pregunta: String(titulo).slice(0, 300), respuesta: cuerpo + AVISO_FINAL, pmids: [], fuente: String(fuente || 'Caso del autor').slice(0, 120), n_frames: fr.length,
      fecha: new Date().toISOString(), usos: 0, t_pregunta: tp, t_clave: tokens(claves || ''), t_texto: Array.from(frec.keys()).slice(0, 400), verificada_por_autor: true, fecha_verificada: new Date().toISOString() };
    await this.state.storage.put('e:' + id, e);
    return { guardada: true, id, fotogramas: fr.length };
  }
  /* IMÁGENES EXTRA de las ventanas POCUS (solo el autor, ruta con clave): se muestran junto a las que ya trae la página. Prefijos 'x:' (ficha) y 'xi:' (JPEG). No tocan ids ni QR existentes. */
  async pocusAdd({ c, titulo, frame, max, video }) {
    const lista = Array.from((await this.state.storage.list({ prefix: 'x:' })).values());
    if (lista.length >= (max || 80)) return { guardada: false, codigo: 'LLENA' };
    const tt = tokens(titulo);
    for (const e of lista) if (e.c === c && jaccard(tt, tokens(e.titulo)) >= 0.8) return { guardada: false, codigo: 'YA_EXISTE', id: e.id };
    const id = await sha12('pocus:' + c + ':' + titulo + ':' + Date.now() + ':' + Math.random());
    const vid = video && video.id ? String(video.id).replace(/[^a-f0-9]/g, '') : '';
    const idf = vid || id;   // un video usa su propio id (el objeto R2 se llama v/<id>)
    if (frame) await this.state.storage.put('xi:' + idf, frame);
    await this.state.storage.put('x:' + idf, Object.assign({ id: idf, c, titulo: String(titulo).slice(0, 200), fecha: new Date().toISOString() }, vid ? { video: { size: Number(video.size) || 0, mime: String(video.mime || 'video/mp4') }, poster: !!frame } : {}));
    return { guardada: true, id: idf };
  }
  async pocusLista({ c }) {
    const l = Array.from((await this.state.storage.list({ prefix: 'x:' })).values()).filter(e => !c || e.c === c);
    return { items: l.sort((x, y) => String(x.fecha).localeCompare(String(y.fecha))).map(e => Object.assign({ id: e.id, c: e.c, titulo: e.titulo }, e.video ? { video: true, poster: !!e.poster } : {})) };
  }
  async pocusBorrar({ id }) {
    id = String(id || '').replace(/[^a-f0-9]/g, ''); const ex = await this.state.storage.get('x:' + id);
    if (ex) { await this.state.storage.delete('x:' + id); await this.state.storage.delete('xi:' + id); }
    return { borrada: !!ex };
  }
  async guardar({ entrada, max }) {
    const tp = tokens(entrada.pregunta); if (tp.length < 2) return { guardada: false, motivo: 'pregunta demasiado corta' };
    const lista = await this.todas();
    if (lista.length >= (max || 800)) return { guardada: false, motivo: 'memoria llena' };
    for (const e of lista) if (!otroFarmaco(entrada.pregunta, e.pregunta) && jaccard(tp, e.t_pregunta || []) >= 0.7) return { guardada: false, motivo: 'ya existe una pregunta igual o muy parecida' };   // nunca se sobrescribe
    const id = await sha12(tp.slice().sort().join(' '));
    if (await this.state.storage.get('e:' + id)) return { guardada: false, motivo: 'ya existe' };
    const e = { id, pregunta: entrada.pregunta.slice(0, 300), respuesta: entrada.respuesta.slice(0, 3500), pmids: (entrada.pmids || []).slice(0, 12), fuente: String(entrada.fuente || '').slice(0, 80),
      fecha: new Date().toISOString(), usos: 0, t_pregunta: tp, t_clave: tokens(entrada.palabras_clave || ''), verificada_por_autor: false };
    await this.state.storage.put('e:' + id, e);
    return { guardada: true, id };
  }
}
