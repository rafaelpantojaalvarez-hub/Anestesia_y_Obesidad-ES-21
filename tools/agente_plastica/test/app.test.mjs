import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import { armar, validar, enMarkdown } from '../armar.mjs';
import { MANUAL_TEXTO, FRASE_FINAL } from '../src/manual.js';
import { TIPOS } from '../src/imagenes.js';
await import('../front/nucleo.js');

const R = path.resolve(import.meta.dirname, '..'), N = globalThis.Nucleo;
const lee = f => fs.readFileSync(path.join(R, f), 'utf8');
const kb = JSON.parse(lee('conocimiento/conocimiento.json'));
const datos = kb.temas.flatMap(t => t.datos);

test('el archivo de conocimiento es válido y cubre los temas pedidos', () => {
  assert.deepEqual(validar(kb), []);
  for (const t of ['sangrado', 'limites', 'tiempo', 'combinados', 'mama', 'tev']) assert.ok(kb.temas.find(x => x.id === t).datos.length >= 5, t);
  assert.equal(lee('conocimiento/CONOCIMIENTO.md'), enMarkdown(kb));
});
test('validar detecta datos sin fuente, fuentes inexistentes y DOI malos', () => {
  const m = structuredClone(kb); m.temas[0].datos[0].fuentes = []; m.temas[0].datos[1].fuentes = ['nada']; m.fuentes.chow2015.doi = 'x'; m.temas[1].datos[0].id = 'SAN-01';
  assert.equal(validar(m).length, 4);
});
test('no quedan textos del libro ni propios de la app de obesidad', () => {
  for (const f of ['src/manual.js', 'src/imagenes.js', 'src/memoria.js', 'conocimiento/conocimiento.json', ...fs.readdirSync(path.join(R, 'front')).filter(f => !/png$/.test(f)).map(f => 'front/' + f)])
    assert.doesNotMatch(lee(f), /\blibros?\b|\bbook\b|v10\d|bari[aá]tric|Buchwald|sugammadex|POCUS|Anesthesia (&|and) Obesity/i, f);
});
test('el aviso legal, la autoría y la frase final se conservan', () => {
  assert.deepEqual({ ...N.FRASE }, FRASE_FINAL); assert.match(N.FRASE.es, /no reemplaza el criterio del médico especialista/);
  const app = lee('front/app.js'); assert.match(app, /Entiendo y acepto/); assert.match(app, /Dr\. Rafael Pantoja Álvarez y Dr\. Sergio Arbelaez/); assert.match(lee('front/aviso.html'), /no reemplazan el criterio del médico especialista/);
  assert.match(MANUAL_TEXTO, /Diagnóstico sugerido definitivo[\s\S]*Conductas \/ acciones sugeridas/);
});
test('citas: una sola vez al pie, y las inventadas quedan marcadas', () => {
  const c = N.citas('A [SAN-01] b [SAN-01, LIM-03]. C [XYZ-99]. D [PMID 99999999] [PMID 11111111] [PMID: 26313819] [nota normal] [SAN-14]', kb, { 11111111: { titulo: 'T', autores: 'A', fecha: '2024' } });
  assert.deepEqual(c.refs.map(r => r.f.pmid), ['42145834', '26313819', '11111111', '6829965']);
  const h = N.html(c.texto, 'es');
  assert.match(h, /XYZ-99: cita no reconocida/); assert.match(h, /PMID 99999999: cita no reconocida/); assert.match(h, /SAN-14: por verificar/); assert.match(h, /\[nota normal\]/);
});
test('un ensayo se cita solo si lo devolvió ClinicalTrials.gov', () => {
  const c = N.citas('A [NCT01234567] b [NCT99999999]', kb, { NCT01234567: { titulo: 'T', inicio: '2025', patrocinador: 'X' } });
  assert.equal(c.refs[0].f.url, 'https://clinicaltrials.gov/study/NCT01234567'); assert.match(N.html(c.texto, 'es'), /NCT99999999: cita no reconocida/);
});
test('la página y el servidor ofrecen los mismos tipos de imagen', () => { const a = lee('front/app.js'); for (const [k, t] of Object.entries(TIPOS)) assert.ok(a.includes(`['${k}', '${t[0]}', '${t[1]}']`), k); });
test('en voz alta se lee solo el cierre, sin códigos', () => assert.equal(N.cierreHablado('Texto [SAN-01]\n**Diagnóstico sugerido definitivo**\nAnemia [SAN-02]\n\n**Conductas / acciones sugeridas**\n- Control'), 'Diagnóstico sugerido definitivo.\nAnemia.\nConductas / acciones sugeridas.\nControl'));
test('el texto de la IA no puede meter HTML', () => assert.doesNotMatch(N.html('<img src=x onerror=alert(1)> **a** <script>', 'es'), /<img|<script/));
test('cierre obligatorio y bloque fuera del archivo', () => {
  assert.deepEqual(N.faltaCierre('hola'), ['diagnostico', 'conductas']);
  const t = '**FUERA DEL ARCHIVO DE CONOCIMIENTO (no verificado por los autores)**\nx\n**Diagnóstico sugerido definitivo:** y\n## Conductas / acciones sugeridas\n- z';
  assert.deepEqual(N.faltaCierre(t), []); assert.match(N.html(t, 'es'), /<section class="fuera">.*<\/section><h3 class="cierre">Diagnóstico/);
});
test('búsqueda en el archivo', () => {
  const p = q => N.buscar(kb, q).slice(0, 4).map(r => r.d.id);
  assert.ok(p('lidocaína máxima').includes('LIM-05')); assert.ok(p('seis horas').includes('TIE-01')); assert.ok(p('enoxaparina dosis').includes('TEV-06')); assert.equal(N.buscar(kb, '').length, datos.length); assert.equal(N.buscar(kb, 'xqzw').length, 0);
});
test('modo nocturno de 20:00 a 06:00', () => assert.deepEqual([19, 20, 5, 6].map(N.esNoche), [false, true, true, false]));
test('las calculadoras entran solo si el módulo está completo', () => {
  const t = fs.mkdtempSync(path.join(os.tmpdir(), 'plas-')), calculadoras = path.join(t, 'c'), dist = path.join(t, 'd');
  const idx = () => fs.readFileSync(path.join(dist, 'index.html'), 'utf8');
  assert.equal(armar({ dist, calculadoras }).calculadoras, false); assert.doesNotMatch(idx(), /calc_plastica|__V__|<!--/);
  fs.mkdirSync(calculadoras); fs.writeFileSync(path.join(calculadoras, 'fuentes.js'), ''); assert.throws(() => armar({ dist, calculadoras }), /incompleto/);
  fs.writeFileSync(path.join(calculadoras, 'calc_plastica.js'), ''); assert.equal(armar({ dist, calculadoras }).calculadoras, true);
  assert.match(idx(), /fuentes\.js[\s\S]*calc_plastica\.js[\s\S]*app\.js/); fs.rmSync(t, { recursive: true });
});
