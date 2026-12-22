// Pruebas de descargas por tramos de videos. Ejecutar: node test/video_range.test.mjs
import assert from 'node:assert/strict';
import worker, { parseRange } from '../src/worker.js';
const bytes = new Uint8Array(1000).map((_, i) => i % 251);
const env = { ASSETS: { fetch: async (req) => { assert.ok(!req.headers.get('Range')); return new Response(bytes, { status: 200, headers: { 'Content-Type': 'video/mp4', ETag: '"x"' } }); } } };
const U = 'https://app.example.workers.dev/v/v_x.mp4'; const g = (h, m = 'GET') => worker.fetch(new Request(U, { method: m, headers: h }), env);
let r = await g({}); assert.equal(r.status, 200); assert.equal(r.headers.get('Accept-Ranges'), 'bytes'); assert.equal((await r.arrayBuffer()).byteLength, 1000);
r = await g({ Range: 'bytes=0-1' }); assert.equal(r.status, 206); assert.equal(r.headers.get('Content-Range'), 'bytes 0-1/1000'); assert.equal(r.headers.get('Content-Length'), '2'); assert.deepEqual([...new Uint8Array(await r.arrayBuffer())], [0, 1]);
r = await g({ Range: 'bytes=100-199' }); assert.equal(r.status, 206); assert.deepEqual([...new Uint8Array(await r.arrayBuffer())], [...bytes.slice(100, 200)]);
r = await g({ Range: 'bytes=990-' }); assert.equal(r.headers.get('Content-Range'), 'bytes 990-999/1000');
r = await g({ Range: 'bytes=-10' }); assert.equal(r.headers.get('Content-Range'), 'bytes 990-999/1000');
r = await g({ Range: 'bytes=900-5000' }); assert.equal(r.headers.get('Content-Range'), 'bytes 900-999/1000');
r = await g({ Range: 'bytes=2000-' }); assert.equal(r.status, 416); assert.equal(r.headers.get('Content-Range'), 'bytes */1000');
r = await g({ Range: 'bytes=0-9' }, 'HEAD'); assert.equal(r.status, 206); assert.equal(await r.text(), '');
assert.equal(parseRange('items=1-2', 10), null); assert.equal(parseRange('bytes=5-2', 10), 'bad');
// no-video: pasa tal cual; asset faltante: 404
const e2 = { ASSETS: { fetch: async () => new Response('nf', { status: 404 }) } };
r = await worker.fetch(new Request(U), e2); assert.equal(r.status, 404);
console.log('ok video range');
