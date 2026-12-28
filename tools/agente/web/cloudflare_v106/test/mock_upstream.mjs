// Servidor falso de Anthropic y de PubMed para probar el Worker SIN clave real ni internet.
import http from 'node:http';
export const LOG = [];
export const ULTIMO_TERM = { valor: '' };   // último término enviado a PubMed (esearch)
export const RETRY = { n: 0 };
export const NEXT = { text: null, analisis: null };   // analisis: JSON (texto) que devuelve la lectura de imágenes (llamada sin streaming); null = lectura normal interpretable   // las pruebas fijan aquí la respuesta final de la IA falsa
function sse(res, events) {
  res.writeHead(200, { 'Content-Type': 'text/event-stream' });
  for (const [t, d] of events) res.write(`event: ${t}\ndata: ${JSON.stringify(Object.assign({ type: t }, d))}\n\n`);
  res.end();
}
export function start(port) {
  const srv = http.createServer((req, res) => {
    let b = ''; req.on('data', c => b += c); req.on('end', () => {
      const u = new URL(req.url, 'http://x');
      if (u.pathname === '/v1/messages') {
        const body = JSON.parse(b || '{}');
        LOG.push({ key: req.headers['x-api-key'], ver: req.headers['anthropic-version'], body });
        if (req.headers['x-api-key'] !== 'sk-ant-FAKE') { res.writeHead(401, { 'Content-Type': 'application/json' }); return res.end('{"error":{"message":"invalid x-api-key"}}'); }
        if (body.model === 'claude-bad') { res.writeHead(404, { 'Content-Type': 'application/json' }); return res.end('{"type":"error","error":{"type":"not_found_error","message":"model: claude-bad"}}'); }
        if (body.model === 'claude-400') { res.writeHead(400, { 'Content-Type': 'application/json' }); return res.end('{"type":"error","error":{"type":"invalid_request_error","message":"messages.0: algo sk-ant-SECRETO raro"}}'); }
        const last = body.messages[body.messages.length - 1];
        const hasResult = Array.isArray(last.content) && last.content.some(c => c.type === 'tool_result');
        if (!body.stream) { res.writeHead(200, { 'Content-Type': 'application/json' }); return res.end(JSON.stringify({ content: [{ type: 'text', text: NEXT.analisis || '```json\n{"interpretable":true,"hallazgos":["prueba"]}\n```' }], stop_reason: 'end_turn' })); }
        if (body.tools && body.tools.length && !hasResult) {
          return sse(res, [['message_start', { message: {} }],
            ['content_block_start', { index: 0, content_block: { type: 'text', text: '' } }],
            ['content_block_delta', { index: 0, delta: { type: 'text_delta', text: 'Buscando…' } }],
            ['content_block_stop', { index: 0 }],
            ['content_block_start', { index: 1, content_block: { type: 'tool_use', id: 'tu_1', name: (/PUBMED/.test(JSON.stringify(body.messages)) ? 'buscar_pubmed' : body.tools[0].name), input: {} } }],
            ['content_block_delta', { index: 1, delta: { type: 'input_json_delta', partial_json: '{"consul' } }],
            ['content_block_delta', { index: 1, delta: { type: 'input_json_delta', partial_json: 'ta":"sugammadex obesity"}' } }],
            ['content_block_stop', { index: 1 }],
            ['message_delta', { delta: { stop_reason: 'tool_use' } }], ['message_stop', {}]]);
        }
        const tr = hasResult ? last.content.find(c => c.type === 'tool_result').content.slice(0, 400) : '';
        return sse(res, [['message_start', { message: {} }],
          ['content_block_start', { index: 0, content_block: { type: 'text', text: '' } }],
          ...(NEXT.text ? [['content_block_delta', { index: 0, delta: { type: 'text_delta', text: NEXT.text } }]] : [
          ['content_block_delta', { index: 0, delta: { type: 'text_delta', text: 'Según el libro v106: ' } }],
          ['content_block_delta', { index: 0, delta: { type: 'text_delta', text: 'RESPUESTA DE PRUEBA ' + tr } }]]),
          ['content_block_stop', { index: 0 }], ['message_delta', { delta: { stop_reason: 'end_turn' } }], ['message_stop', {}]]);
      }
      if (u.pathname.endsWith('/w/api.php')) {   // casos de prueba de Wikimedia: «sinfiltro» solo da resultados sin «filetype:bitmap»; «errorwm» devuelve un error de la API; «vacio» nunca da nada
        const gs = u.searchParams.get('gsrsearch') || '';
        if (/errorwm/.test(gs)) { res.writeHead(200, { 'Content-Type': 'application/json' }); return res.end(JSON.stringify({ error: { code: 'ratelimited', info: 'x' } })); }
        if (/vacio/.test(gs) || (/sinfiltro/.test(gs) && /filetype:bitmap/.test(gs))) { res.writeHead(200, { 'Content-Type': 'application/json' }); return res.end(JSON.stringify({ batchcomplete: true })); }
      }
      if (u.pathname.endsWith('/w/api.php')) { res.writeHead(200, { 'Content-Type': 'application/json' }); return res.end(JSON.stringify({ query: { pages: { 1: { index: 2, title: 'File:Gastric_antrum_ultrasound.jpg', imageinfo: [{ mime: 'image/jpeg', thumburl: 'https://upload.wikimedia.org/x/640px-a.jpg', descriptionurl: 'https://commons.wikimedia.org/wiki/File:Gastric_antrum_ultrasound.jpg', extmetadata: { Artist: { value: '<a href="x">Dr A</a>' }, LicenseShortName: { value: 'CC BY-SA 4.0' }, ImageDescription: { value: 'Antrum &amp; liquid' } } }] }, 2: { index: 1, title: 'File:Malo.svg', imageinfo: [{ mime: 'image/svg+xml', thumburl: 'https://upload.wikimedia.org/x/m.png' }] }, 3: { index: 3, title: 'File:Fuera.jpg', imageinfo: [{ mime: 'image/jpeg', thumburl: 'https://evil.example/x.jpg' }] } } } })); }
      if (u.pathname.endsWith('/studies')) {   // ClinicalTrials.gov API v2 simulada
        if (/errorct/.test(u.searchParams.get('query.term') || '')) { res.writeHead(500); return res.end('boom'); }
        res.writeHead(200, { 'Content-Type': 'application/json' });
        return res.end(JSON.stringify({ totalCount: 2, studies: [{ hasResults: true, protocolSection: { identificationModule: { nctId: 'NCT01234567', briefTitle: 'Sugammadex in obese patients' }, statusModule: { overallStatus: 'COMPLETED', startDateStruct: { date: '2022-03' }, primaryCompletionDateStruct: { date: '2023-05' } }, designModule: { studyType: 'INTERVENTIONAL', phases: ['PHASE4'] }, conditionsModule: { conditions: ['Obesity, Morbid'] }, armsInterventionsModule: { interventions: [{ name: 'Sugammadex' }] }, sponsorCollaboratorsModule: { leadSponsor: { name: 'Hospital X' } }, descriptionModule: { briefSummary: 'Reversal of rocuronium   in obesity.' } } }, { protocolSection: { identificationModule: { nctId: 'MALO', briefTitle: 'Sin NCT valido' } } }] }));
      }
      if (u.pathname.endsWith('esearch.fcgi') && /retrypm/.test(u.searchParams.get('term') || '') && (RETRY.n++ % 2 === 0)) { res.writeHead(429, { 'Content-Type': 'text/plain' }); return res.end('Too many requests'); }
      if (u.pathname.endsWith('esearch.fcgi') && /errorpm/.test(u.searchParams.get('term') || '')) { res.writeHead(200, { 'Content-Type': 'application/json' }); return res.end(JSON.stringify({ error: 'API rate limit exceeded' })); }
      if (u.pathname.endsWith('esearch.fcgi') && /zzsoloor/.test(u.searchParams.get('term') || '') && / AND \(zzsoloor[^)]* [^O)]/.test(u.searchParams.get('term') || '') && !/ (OR|AND) /.test((u.searchParams.get('term') || '').split(' AND (')[1] || '')) { ULTIMO_TERM.valor = u.searchParams.get('term'); res.writeHead(200, { 'Content-Type': 'application/json' }); return res.end(JSON.stringify({ esearchresult: { idlist: [] } })); }
      if (u.pathname.endsWith('esearch.fcgi')) ULTIMO_TERM.valor = u.searchParams.get('term');
      if (u.pathname.endsWith('esearch.fcgi')) { res.writeHead(200, { 'Content-Type': 'application/json' }); return res.end(JSON.stringify({ esearchresult: { idlist: ['11111111', '22222222'] } })); }
      if (u.pathname.endsWith('esummary.fcgi')) { res.writeHead(200, { 'Content-Type': 'application/json' }); return res.end(JSON.stringify({ result: { '11111111': { title: 'Sugammadex in obesity: a meta-analysis.', authors: [{ name: 'Perez A' }, { name: 'Lopez B' }], fulljournalname: 'Anesthesiology', pubdate: '2023 Mar', articleids: [{ idtype: 'doi', value: '10.1000/x' }], pubtype: ['Meta-Analysis'] }, '22222222': { title: 'Otro', authors: [], source: 'Br J Anaesth', pubdate: '2024' } } })); }
      if (u.pathname.endsWith('efetch.fcgi')) { res.writeHead(200, { 'Content-Type': 'text/xml' }); return res.end('<PubmedArticleSet><PubmedArticle><MedlineCitation><PMID Version="1">11111111</PMID><Article><Abstract><AbstractText Label="BACKGROUND">Dosing in <i>obesity</i>.</AbstractText><AbstractText Label="RESULTS">Adjusted weight works.</AbstractText></Abstract></Article></MedlineCitation></PubmedArticle></PubmedArticleSet>'); }
      res.writeHead(404); res.end();
    });
  });
  return new Promise(ok => srv.listen(port, '127.0.0.1', () => ok(srv)));
}
if (process.argv[1] && process.argv[1].endsWith('mock_upstream.mjs')) { start(8799).then(() => console.log('mock en 8799')); }
