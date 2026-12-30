/* Apoyo de las pruebas: Anthropic y PubMed falsos, y el Worker servido por HTTP local. No usa clave real ni internet. */
import http from 'node:http';
import fs from 'node:fs';
import path from 'node:path';
import worker, { Limiter, Memoria } from '../src/worker.js';

const abrir = h => new Promise(ok => { const s = http.createServer((q, r) => { const b = []; q.on('data', c => b.push(c)); q.on('end', () => h(q, r, Buffer.concat(b))); }); s.listen(0, '127.0.0.1', () => ok({ s, url: 'http://127.0.0.1:' + s.address().port })); });
/* Lectura de imagen de ejemplo, con todos los campos del esquema. */
export const LECTURA = { tipo_detectado: 'herida', interpretable: true, motivo_no_interpretable: '', identificable: false, calidad: 'buena', vista: 'Abdomen anterior', hallazgos: ['Eritema alrededor de la herida'], codigo: 'infeccion_sospecha', diagnostico: 'Infección del sitio operatorio', certeza: 'moderada', urgente: false, diferenciales: ['Dermatitis'], no_valorable: ['Temperatura'], mediciones: [], conducta: ['Examinar al paciente', 'Tomar cultivo'], vistas_sugeridas: [], respuesta_pregunta: '' };
export const CIERRE = '\n\n**Diagnóstico sugerido definitivo**\nCandidata con límite de volumen.\n\n**Conductas / acciones sugeridas**\n- Control de hemoglobina.';

/* guion: lista de turnos {texto, stop, herramienta} que la IA falsa entrega en orden; el último se repite. */
export async function externo(estado) {
  return abrir((q, r, b) => {
    const u = new URL(q.url, 'http://x');
    if (u.pathname === '/v1/messages') {
      const body = JSON.parse(b); estado.pedidos.push({ clave: q.headers['x-api-key'], body });
      if (estado.error) { r.writeHead(estado.error.status, { 'Content-Type': 'application/json' }); return r.end(JSON.stringify({ error: { type: 'x', message: estado.error.message } })); }
      if (!body.stream) {   // lectura de imagen
        const l = estado.lecturas.length > 1 ? estado.lecturas.shift() : estado.lecturas[0]; r.writeHead(200, { 'Content-Type': 'application/json' });
        return r.end(JSON.stringify({ stop_reason: (l && l.stop) || 'end_turn', content: [{ type: 'thinking', thinking: '' }, { type: 'text', text: JSON.stringify(l) }] }));
      }
      const t = estado.guion.length > 1 ? estado.guion.shift() : estado.guion[0], ev = [['message_start', { message: {} }]]; let i = 0;
      if (t.texto) { ev.push(['content_block_start', { index: i, content_block: { type: 'text', text: '' } }]); for (const p of t.texto.match(/[\s\S]{1,25}/g)) ev.push(['content_block_delta', { index: i, delta: { type: 'text_delta', text: p } }]); i++; }
      if (t.herramienta) { ev.push(['content_block_start', { index: i, content_block: { type: 'tool_use', id: 'tu1', name: t.nombre || 'buscar_pubmed', input: {} } }]); const j = JSON.stringify(t.herramienta); ev.push(['content_block_delta', { index: i, delta: { type: 'input_json_delta', partial_json: j.slice(0, 7) } }], ['content_block_delta', { index: i, delta: { type: 'input_json_delta', partial_json: j.slice(7) } }]); }
      if (t.stop !== null) ev.push(['message_delta', { delta: { stop_reason: t.stop || (t.herramienta ? 'tool_use' : 'end_turn') } }], ['message_stop', {}]);
      r.writeHead(200, { 'Content-Type': 'text/event-stream' });
      for (const [n, d] of ev) r.write(`event: ${n}\ndata: ${JSON.stringify({ type: n, ...d })}\n\n`);
      return r.end();
    }
    const j = o => { r.writeHead(200, { 'Content-Type': 'application/json' }); r.end(JSON.stringify(o)); };
    if (u.pathname === '/studies') return j({ totalCount: 1, studies: [{ protocolSection: { identificationModule: { nctId: 'NCT01234567', briefTitle: 'Ensayo de prueba' }, statusModule: { overallStatus: 'RECRUITING', startDateStruct: { date: '2025-01' } }, sponsorCollaboratorsModule: { leadSponsor: { name: 'Hospital X' } } } }] });
    if (u.pathname === '/commons') return j(/filetype/.test(u.search) ? { batchcomplete: true } : { query: { pages: [{ index: 1, title: 'File:Foto.jpg', imageinfo: [{ mime: 'image/jpeg', thumburl: 'https://upload.wikimedia.org/a.jpg', descriptionurl: 'https://commons.wikimedia.org/wiki/File:Foto.jpg', extmetadata: { Artist: { value: '<b>Autor</b>' }, LicenseShortName: { value: 'CC BY 4.0' } } }] }, { index: 2, title: 'File:Otra.jpg', imageinfo: [{ mime: 'image/jpeg', thumburl: 'https://malo.test/a.jpg', descriptionurl: 'https://malo.test' }] }] } });
    if (u.pathname.endsWith('esearch.fcgi') && /nada/.test(u.search)) { estado.pubmed.push(u.searchParams.get('term')); return j({ esearchresult: { idlist: / AND \(\w+ AND \w+\)$/.test(u.searchParams.get('term')) ? ['11111111'] : [] } }); }
    if (u.pathname.endsWith('esearch.fcgi')) { estado.pubmed.push(u.searchParams.get('term') + '|' + u.searchParams.get('mindate')); return j(/falla/.test(u.search) ? { error: 'límite' } : { esearchresult: { idlist: ['11111111'] } }); }
    if (u.pathname.endsWith('esummary.fcgi')) return j({ result: { 11111111: { title: 'Artículo de prueba', authors: [{ name: 'Prueba A' }], source: 'Rev Prueba', pubdate: '2024', pubtype: ['Review'], articleids: [{ idtype: 'doi', value: '10.1000/prueba' }] } } });
    if (u.pathname.endsWith('efetch.fcgi')) { r.writeHead(200); return r.end('<PubmedArticle><PMID>11111111</PMID><AbstractText Label="RESULTS">Texto &lt;1</AbstractText></PubmedArticle>'); }
    r.writeHead(404); r.end();
  });
}
export function objeto(Clase) {   // Durable Object en memoria
  const d = new Map(), st = { get: async k => d.get(k), put: async (k, v) => { d.set(k, structuredClone(v)); }, delete: async k => d.delete(k), list: async ({ prefix }) => new Map(Array.from(d).filter(([k]) => k.startsWith(prefix))) }, o = new Clase({ storage: st });
  return { idFromName: n => n, get: () => ({ fetch: (u, i) => o.fetch(new Request(u, i)) }) };
}
export const memoria = () => objeto(Memoria);
export function limitador() {
  const m = new Map();
  return { idFromName: n => n, get: n => { if (!m.has(n)) { const d = new Map(); m.set(n, new Limiter({ storage: { get: async k => d.get(k), put: async (k, v) => { d.set(k, structuredClone(v)); } } })); } return { fetch: (u, i) => m.get(n).fetch(new Request(u, i)) }; } };
}
export const entorno = (url, mas) => ({ ANTHROPIC_API_KEY: ' "sk-ant-FALSA"\n', ANTHROPIC_API_URL: url + '/v1/messages', EUTILS_URL: url, CTGOV_URL: url, COMMONS_URL: url + '/commons', NCBI_ESPERA_MS: '0', ...mas });
const TIPO = { '.png': 'image/png', '.html': 'text/html', '.js': 'text/javascript', '.css': 'text/css', '.svg': 'image/svg+xml', '.json': 'application/json' };
/* Página + API como en Cloudflare, con las mismas cabeceras de seguridad. */
export async function sitio(dist, env) {
  const csp = /Content-Security-Policy: (.*)/.exec(fs.readFileSync(path.join(dist, '_headers'), 'utf8'))[1];
  return abrir(async (q, r, b) => {
    const u = new URL(q.url, 'http://' + q.headers.host);
    if (u.pathname.startsWith('/api/')) {
      const w = await worker.fetch(new Request(u, { method: q.method, headers: q.headers, body: b.length ? b : undefined }), env);
      r.writeHead(w.status, Object.fromEntries(w.headers)); for await (const c of w.body || []) r.write(c); return r.end();
    }
    const p = path.join(dist, u.pathname === '/' ? 'index.html' : path.normalize(u.pathname));
    if (!fs.existsSync(p)) { r.writeHead(404); return r.end(); }
    r.writeHead(200, { 'Content-Type': TIPO[path.extname(p)] || 'text/plain', 'Content-Security-Policy': csp }); r.end(fs.readFileSync(p));
  });
}
