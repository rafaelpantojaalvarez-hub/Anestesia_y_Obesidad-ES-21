/* Prueba de la página en un navegador real. Se omite si Playwright no está instalado. */
import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import path from 'node:path';
import { createRequire } from 'node:module';
import { externo, entorno, memoria, sitio, CIERRE, LECTURA } from './simulado.mjs';
let pw = null; try { pw = createRequire(import.meta.url)('playwright'); } catch { /* sin navegador */ }

test('imagen, video, texto, conectores, memoria y dictado en pantalla', { skip: !pw && 'Playwright no está instalado' }, async () => {
  const E = { pedidos: [], pubmed: [], error: null, lecturas: [LECTURA], guion: [{ texto: 'ok' + CIERRE }] }, x = await externo(E), AI = { run: async () => ({ text: 'texto dictado' }) };
  const w = await sitio(path.resolve(import.meta.dirname, '../dist'), entorno(x.url, { AI, MEMORIA: memoria(), MEMORIA_ADMIN: 'clave-larga-de-prueba' }));
  const nav = await pw.chromium.launch({ args: ['--use-fake-ui-for-media-stream', '--use-fake-device-for-media-stream'] });
  try {
    const p = await (await nav.newContext({ viewport: { width: 390, height: 844 }, serviceWorkers: 'block' })).newPage(), err = []; p.on('pageerror', e => err.push(String(e))); p.on('console', m => m.type() === 'error' && err.push(m.text()));
    await p.route('https://upload.wikimedia.org/**', r => r.fulfill({ contentType: 'image/svg+xml', body: '<svg xmlns="http://www.w3.org/2000/svg" width="9" height="9"/>' }));
    await p.goto(w.url); await p.click('#acepto');
    const pon = async (n, f) => { await p.click('#mas'); const [c] = await Promise.all([p.waitForEvent('filechooser'), p.click(`#menu button:nth-child(${n})`)]); assert.equal(c.isMultiple(), false); await c.setFiles(f); };
    const png = await p.screenshot(), fin = async n => { await p.waitForFunction(k => document.querySelectorAll('.resp .frase').length === k && document.getElementById('parar').hidden, n); return p.locator('.resp').last().innerText(); };
    await pon(1, { name: 'herida.png', mimeType: 'image/png', buffer: png }); await p.waitForSelector('.ad'); assert.match(await p.innerText('#adj'), /herida\.png[\s\S]*Cubra la cara/);
    await pon(3, { name: 'nota.txt', mimeType: 'text/plain', buffer: Buffer.from('Hb 11') }); await p.waitForFunction(() => document.querySelectorAll('.ad').length === 2);
    await p.selectOption('#tipo', 'herida'); await p.click('#enviar'); let t = await fin(1);
    assert.match(t, /3 de 3 lecturas[\s\S]*Diagnóstico sugerido definitivo[\s\S]*Conductas[\s\S]*La IA no reemplaza el juicio clínico/); assert.match(E.pedidos[0].body.messages[0].content.at(-1).text, /Hb 11/); assert.equal(E.pedidos[0].body.messages[0].content[0].source.media_type, 'image/jpeg');
    // la siguiente pregunta lleva la imagen, y el historial solo el texto
    E.pedidos.length = 0; await p.fill('#q', '¿y ahora?'); await p.click('#enviar'); await fin(2); let m = E.pedidos[0].body.messages; assert.equal(typeof m[0].content, 'string'); assert.equal(m.at(-1).content[0].type, 'image');
    await p.click('#adj button'); E.pedidos.length = 0;
    // conectores
    E.guion = [{ texto: 'a', nombre: 'buscar_ensayos', herramienta: { consulta: 'seroma' } }, { texto: 'b', nombre: 'mostrar_imagen', herramienta: { consulta: 'flap' } }, { texto: 'Ensayo [NCT01234567].' + CIERRE }];
    await p.fill('#q', 'ensayos y foto'); await p.click('#enviar'); t = await fin(3); assert.match(t, /Wikimedia Commons[\s\S]*Autor, CC BY 4\.0[\s\S]*ClinicalTrials\.gov, NCT01234567/); assert.equal(typeof E.pedidos[0].body.messages.at(-1).content, 'string');
    // memoria con clave
    await p.locator('.despues').last().getByText('Guardar en la memoria').click(); await p.fill('#g-k', 'mala'); await p.click('#gf [type=submit]'); await p.waitForFunction(() => /clave/.test(document.getElementById('g-e').textContent)); assert.match(err.pop(), /401/);
    await p.fill('#g-k', 'clave-larga-de-prueba'); await p.click('#gf [type=submit]'); await p.waitForSelector('#guardar', { state: 'hidden' }); assert.match(await p.innerText('#vozst'), /Guardado/); assert.equal(await p.inputValue('#g-k'), '');
    // dictado: llena el cuadro y no envía
    const antes = await p.locator('.preg').count(); await p.click('#mic'); await p.waitForTimeout(1800); await p.click('#mic'); await p.waitForFunction(() => /texto dictado/.test(document.getElementById('q').value)); assert.equal(await p.locator('.preg').count(), antes);
    // pegar imagen, archivo ilegible y caso nuevo
    await p.evaluate(b => { const d = new DataTransfer(); d.items.add(new File([Uint8Array.from(atob(b), c => c.charCodeAt(0))], 'pegada.png', { type: 'image/png' })); document.dispatchEvent(new ClipboardEvent('paste', { clipboardData: d, bubbles: true })); }, png.toString('base64')); await p.waitForSelector('.ad');
    await pon(1, { name: 'mala.jpg', mimeType: 'image/jpeg', buffer: Buffer.from('no es imagen') }); await p.waitForFunction(() => /No se pudo abrir/.test(document.getElementById('vozst').textContent)); assert.equal(await p.locator('.ad').count(), 1);
    // si falla, no se pierde lo adjunto
    E.error = { status: 500, message: 'x' }; await p.click('#enviar'); await p.waitForSelector('.error'); assert.equal(await p.locator('.ad').count(), 1); E.error = null;
    await p.click('#nuevo'); assert.equal(await p.locator('.ad').count(), 0); assert.equal(await p.inputValue('#q'), '');
    // video corto grabado en el propio navegador: un adjunto, tres fotogramas
    const v = await p.evaluate(async () => { const c = document.createElement('canvas'); c.width = 160; c.height = 120; const g = c.getContext('2d'), r = new MediaRecorder(c.captureStream(20), { mimeType: 'video/webm' }), o = []; r.ondataavailable = e => o.push(e.data); r.start(); for (let i = 0; i < 20; i++) { g.fillStyle = `rgb(200,${i * 10},90)`; g.fillRect(0, 0, 160, 120); await new Promise(k => setTimeout(k, 60)); } await new Promise(k => { r.onstop = k; r.stop(); }); return Array.from(new Uint8Array(await new Blob(o).arrayBuffer())); });
    await pon(2, { name: 'corto.webm', mimeType: 'video/webm', buffer: Buffer.from(v) }); await p.waitForSelector('.ad', { timeout: 40000 }); assert.match(await p.innerText('.ad'), /corto\.webm\s*[13] fotogramas/);
    E.pedidos.length = 0; await p.click('#enviar'); await fin(1); assert.match(E.pedidos[0].body.messages[0].content.at(-1).text, /fotogramas consecutivos/);
    assert.equal(await p.evaluate(() => document.documentElement.scrollWidth > innerWidth), false); assert.deepEqual(err.filter(e => !/50\d/.test(e)), []);
    await p.goto(w.url + '/memoria.html'); await p.fill('#k', 'clave-larga-de-prueba'); await p.click('#m button'); await p.waitForSelector('.dato'); assert.match(await p.innerText('#r'), /1 entrada[\s\S]*ensayos y foto/);
    if (fs.existsSync(path.resolve(import.meta.dirname, '../calculadoras/calc_plastica.js'))) {
      await p.goto(w.url); const D = { sexo: 'F', peso: 70, talla: 161, hb_pre: 13, hb_min: 9, aspirado_ml: 4000, tecnica: 'superhumeda' };
      E.guion = [{ texto: 'a', nombre: 'calcular', herramienta: { calculadora: 'liposuccion', datos: D } }, { texto: 'b', nombre: 'calcular', herramienta: { calculadora: 'liposuccion', datos: { ...D, abdominoplastia: false } } }, { texto: 'Interpretación.' + CIERRE }]; E.pedidos.length = 0;
      await p.fill('#q', 'calcule'); await p.click('#enviar'); t = await fin(1); assert.match(t, /Calculado por el código[\s\S]*Hb preoperatoria \(g\/dL\): 13[\s\S]*Con abdominoplastia: No[\s\S]*10,2 g\/dL[\s\S]*5\.714 mL/); assert.match(JSON.stringify(E.pedidos[1].body.messages.at(-1)), /abdominoplastia: elija una opción/); assert.equal(await p.locator('.calculo').count(), 1);
    }
  } finally { await nav.close(); w.s.close(); x.s.close(); }
});
test('chat, PubMed, cierre, errores e idioma en pantalla', { skip: !pw && 'Playwright no está instalado' }, async () => {
  const E = { pedidos: [], pubmed: [], error: null, guion: [
    { texto: 'Busco.', herramienta: { consulta: 'seroma drains' } },
    { texto: 'Dato propio [LIM-01].\n\nFUERA DEL ARCHIVO DE CONOCIMIENTO (no verificado por los autores)\nOtro dato [PMID 11111111]. Falso [PMID 99999999].' },
    { texto: CIERRE }] };
  const x = await externo(E), w = await sitio(path.resolve(import.meta.dirname, '../dist'), entorno(x.url)), nav = await pw.chromium.launch();
  try {
    const p = await nav.newPage({ viewport: { width: 390, height: 844 } }), err = []; p.on('pageerror', e => err.push(String(e))); p.on('console', m => m.type() === 'error' && err.push(m.text()));
    await p.goto(w.url);
    await p.keyboard.press('Escape'); assert.ok(await p.locator('#legal').isVisible());
    await p.click('#acepto'); await p.fill('#q', 'Pregunta <b>1</b>'); await p.click('#enviar');
    await p.waitForSelector('.resp .frase'); const t = await p.innerText('.resp');
    assert.match(t, /Diagnóstico sugerido definitivo[\s\S]*Conductas \/ acciones sugeridas[\s\S]*no reemplaza el criterio del médico especialista[\s\S]*Fuentes/);
    assert.match(t, /PMID 20827238/); assert.match(t, /PMID 11111111/); assert.match(t, /PMID 99999999: cita no reconocida/); assert.deepEqual(E.pubmed, ['seroma drains|2022']); assert.equal(E.pedidos.length, 3);
    assert.equal(await p.evaluate(() => document.documentElement.scrollWidth > innerWidth), false);
    assert.deepEqual(err, []);
    E.guion = [{ texto: 'a medias', stop: null }]; await p.fill('#q', 'dos'); await p.click('#enviar'); await p.waitForSelector('.error');
    assert.match(await p.innerText('.error'), /incompleta/); assert.equal(await p.inputValue('#q'), 'dos');
    await p.click('#nuevo'); assert.equal(await p.locator('.resp').count(), 0);
    await p.click('#t-kb'); await p.fill('#b', 'caprini'); assert.ok(await p.locator('.dato').count() > 3);
    await p.click('#idioma'); assert.match(await p.innerText('#t-calc'), /Calculators/); await p.click('#t-calc'); assert.ok((await p.innerText('#calc')).length > 20);
    await p.reload(); assert.equal(await p.locator('#legal').isVisible(), false); assert.equal(await p.innerText('h1'), 'IA Plastic Surgery & Anesthesia'); assert.equal(await p.getAttribute('html', 'lang'), 'en');
    if (fs.existsSync(path.resolve(import.meta.dirname, '../calculadoras/calc_plastica.js'))) {
      await p.click('#idioma'); await p.click('#t-calc');
      const pon = async o => { for (const [k, v] of Object.entries(o)) { const c = p.locator(`[data-c="${k}"]`); if (v === true) await c.check(); else if (await c.evaluate(x => x.tagName) === 'SELECT') await c.selectOption(v); else await c.fill(v); } await p.click('.calcf [type=submit]'); return p.innerText('#res'); };
      assert.match(await pon({ sexo: 'F', peso: '70' }), /elija una opción/);   // dato que falta: se pide, no se supone
      assert.match(await pon({ talla: '161', hb_pre: '13', hb_min: '9', aspirado_ml: '4000', tecnica: 'superhumeda', abdominoplastia: 'no' }), /10,2 g\/dL[\s\S]*5\.714 mL[\s\S]*Tenga en cuenta[\s\S]*no reemplaza el criterio[\s\S]*42145834/);
      await p.fill('[data-c=peso]', '71'); assert.equal(await p.innerText('#res'), '');
      await p.click('[data-k=caprini]'); assert.match(await pon({ edad: '45', cirugia: 'mayor', ag_mas_60: 'si', sangrado_alto: 'no', f_varices: true }), /Puntaje de Caprini[\s\S]*5 \([\s\S]*Enoxaparina[\s\S]*ISAPS/);
      await p.click('[data-k=limites]'); assert.match(await pon({ ambito: 'hospital', p_liposuccion: true, aspirado_ml: '6000', infiltrativa: 'si' }), /alcanza o supera/);
      await p.click('[data-k=mamaReduccion]'); assert.match(await pon({ nn_cm: '32', ps_cm: '14', imc: '30' }), /Appel/);
      await p.click('[data-k=perdidaPorHb]'); assert.match(await pon({ hb_post: '10' }), /mL/);
      await p.click('#alchat'); assert.match(await p.inputValue('#q'), /Resultado de la calculadora/); assert.deepEqual(err, []);
    }
  } finally { await nav.close(); w.s.close(); x.s.close(); }
});
