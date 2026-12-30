/* Prueba de la página en un navegador real. Se omite si Playwright no está instalado. */
import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import path from 'node:path';
import { createRequire } from 'node:module';
import { externo, entorno, sitio, CIERRE } from './simulado.mjs';
let pw = null; try { pw = createRequire(import.meta.url)('playwright'); } catch { /* sin navegador */ }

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
    await p.reload(); assert.equal(await p.locator('#legal').isVisible(), false); assert.match(await p.innerText('h1'), /Plastic Surgery AI/);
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
