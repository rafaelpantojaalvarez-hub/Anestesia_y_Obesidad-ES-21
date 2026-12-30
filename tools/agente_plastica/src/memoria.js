/* Memoria de los autores: respuestas, notas y correcciones de imágenes que ELLOS guardan con su clave (secreto MEMORIA_ADMIN).
 * Nadie más escribe, no se guardan imágenes y no se guarda nada en automático. La IA lee lo guardado con la herramienta buscar_memoria. */
const VACIAS = new Set('de la el los las un una unos unas y o en a al del por para con sin sobre entre es son ser que se su sus lo le como mas pero si no cual cuales cuando donde hay esta este the of and or in on for to with without is are what which how when paciente pacientes patient patients cirugia surgery'.split(' '));
export function palabras(s) {
  const t = String(s || '').normalize('NFD').replace(/[\u0300-\u036f]/g, '').toLowerCase().split(/[^a-z0-9]+/).filter(w => w.length > 2 && !VACIAS.has(w));
  return Array.from(new Set(t.map(w => (w.length > 4 && w.endsWith('s') ? w.slice(0, -1) : w))));
}
/* Solo bloquea lo que identifica al paciente (nombre con tratamiento, frase de presentación o documento). Edad, sexo, peso y talla no bloquean. */
const RX_PACIENTE = [/\b(?:[Ss]r|[Ss]ra|[Ss]e[nñ]ora?|[Dd]on|[Dd]o[nñ]a|[Mm]rs?|[Mm]s)\.?\s+[A-ZÁÉÍÓÚÑ][a-záéíóúñ]+/, /\b(se llama|su nombre es|name is|me llamo|paciente (?:llamad[oa]|de nombre))\b/i, /\b(hc|historia cl[ií]nica|c[eé]dula|dni|cc)\b\s*[:#]?\s*\d{4,}/i];
export function datosPaciente(s) { for (const r of RX_PACIENTE) { const m = r.exec(String(s || '')); if (m) return m[0].slice(0, 40); } return ''; }

export class Memoria {
  constructor(state) { this.state = state; }
  async todas() { return Array.from((await this.state.storage.list({ prefix: 'e:' })).values()).sort((a, b) => b.fecha.localeCompare(a.fecha)); }
  async fetch(request) {
    const { op, a } = await request.json();
    return Response.json(await this[{ buscar: 'buscar', guardar: 'guardar', listar: 'listar', borrar: 'borrar', correcciones: 'correcciones' }[op]](a || {}));
  }
  async buscar({ q }) {
    const tq = palabras(q); let mejor = null, ms = 0;
    for (const e of await this.todas()) {
      if (e.tipo !== 'nota') continue;
      const pt = palabras(e.titulo), px = new Set(palabras(e.titulo + ' ' + e.texto)), c = tq.filter(w => px.has(w)).length, ct = tq.filter(w => pt.includes(w)).length;
      const s = c / (tq.length || 1); if (c >= 2 && ct >= 1 && s >= 0.6 && s > ms) { ms = s; mejor = e; }
    }
    return mejor ? { encontrado: true, titulo: mejor.titulo, texto: mejor.texto, fecha: mejor.fecha.slice(0, 10), origen: 'Memoria guardada por los autores con su clave' } : { encontrado: false };
  }
  async guardar({ tipo, titulo, texto, dx_ia }) {
    const l = await this.todas(); if (l.length >= 500) return { guardada: false, codigo: 'llena' };
    const e = { id: crypto.randomUUID(), tipo, titulo, texto, dx_ia: dx_ia || '', fecha: new Date().toISOString() };
    await this.state.storage.put('e:' + e.id, e); return { guardada: true, id: e.id };
  }
  async listar() { return { entradas: await this.todas() }; }
  async borrar({ id }) { return { borrada: !!(await this.state.storage.delete('e:' + id)) }; }
  async correcciones() { return { correcciones: (await this.todas()).filter(e => e.tipo === 'correccion').slice(0, 15).map(e => ({ dx_ia: e.dx_ia, dx: e.titulo, nota: e.texto.slice(0, 600) })) }; }
}
