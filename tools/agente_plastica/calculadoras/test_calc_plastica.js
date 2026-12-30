// Casos resueltos a mano (la cuenta va en el comentario). Ejecutar: node --test tools/agente_plastica/calculadoras/test_calc_plastica.js
'use strict';
const test = require('node:test'), assert = require('node:assert/strict'), fs = require('node:fs'), path = require('node:path');
const C = require('./calc_plastica.js'), F = require('./fuentes.js');
const mujer = { sexo: 'F', peso: 70, talla: 165 };                 // IMC = 70 / 1,65² = 25,71
const lipo = Object.assign({}, mujer, { aspirado_ml: 4000, hb_pre: 13, hb_min: 9, tecnica: 'superhumeda', abdominoplastia: false });
const est = (r, id) => r.estimaciones.find(e => e.id === id);
const crit = (r, id) => r.criterios.find(e => e.id === id);
test.beforeEach(() => C.setIdioma('es'));

// ---------- volemia ----------
test('volemia: Nadler mujer 70 kg, 165 cm', () => {
  // 0,3561×1,65³ + 0,03308×70 + 0,1833 = 1,5996 + 2,3156 + 0,1833 = 4,0985 L
  const v = C.volemia(mujer); assert.equal(v.volemia_ml, 4099); assert.equal(v.formula, 'nadler');
});
test('volemia: Nadler varón 80 kg, 180 cm', () => {
  // 0,3669×5,832 + 0,03219×80 + 0,6041 = 2,1398 + 2,5752 + 0,6041 = 5,3191 L
  assert.equal(C.volemia({ sexo: 'M', peso: 80, talla: 180 }).volemia_ml, 5319);
});
test('volemia: desde IMC 30 usa Lemmens', () => {
  // IMC 39,0625; 70/√(39,0625/22) = 70/1,3325 = 52,53 mL/kg; ×100 kg = 5253 mL
  const v = C.volemia({ sexo: 'F', peso: 100, talla: 160 }); assert.equal(v.volemia_ml, 5253); assert.equal(v.formula, 'lemmens');
});

// ---------- 1. liposucción ----------
test('liposucción 4 L: sangrado de Swanson', () => {
  // 217,5 + 187×4 = 965,5 → 966 mL
  assert.equal(est(C.liposuccion(lipo), 'swanson').sangrado_ml, 966);
});
test('liposucción 4 L + abdominoplastia: suma 290 mL', () => {
  // 965,5 + 290 = 1255,5 → 1256 mL
  assert.equal(est(C.liposuccion(Object.assign({}, lipo, { abdominoplastia: true })), 'swanson').sangrado_ml, 1256);
});
test('caída de Hb: Sanchez-Peña 0,75 × 4 L = 3,0', () => {
  const e = est(C.liposuccion(lipo), 'sanchez'); assert.equal(e.caida, 3); assert.equal(e.hb_post, 10);
});
test('caída de Hb a partir del sangrado de Swanson', () => {
  // 965,5 × 13 / 4098,5 = 3,06 → 3,1; Hb 13 − 3,06 = 9,9
  const e = est(C.liposuccion(lipo), 'swanson'); assert.equal(e.caida, 3.1); assert.equal(e.hb_post, 9.9);
});
test('constante por IMC: límites de cada tramo', () => {
  assert.deepEqual([19.99, 20, 25.99, 26, 29.99, 30].map(C.constanteHb), [0.80, 0.75, 0.75, 0.70, 0.70, 0.60]);
});
test('ejemplo publicado por Sanchez-Peña: Hb 13, meta 9, IMC 27 → 5,7 L', () => {
  // (13 − 9)/0,70 = 5,714 L ; talla 160, peso 69,12 → IMC 27,0
  const r = C.liposuccion(Object.assign({}, lipo, { peso: 69.12, talla: 160 })); assert.equal(r.aspirado_max_ml, 5714);
});
test('pérdida permisible: 4098,5 × (13 − 9)/13 = 1261 mL', () => {
  assert.equal(C.liposuccion(lipo).perdida_permisible_ml, 1261);
});
test('Hb más baja estimada y bandera frente a la meta', () => {
  let r = C.liposuccion(lipo); assert.equal(r.hb_mas_baja, 9.9); assert.equal(r.bajo_meta, false);
  // 6 L: Swanson 217,5+1122 = 1339,5 mL → 1339,5×13/4098,5 = 4,25; Sanchez 4,5 → Hb 8,5 < 9
  r = C.liposuccion(Object.assign({}, lipo, { aspirado_ml: 6000 })); assert.equal(r.hb_mas_baja, 8.5); assert.equal(r.bajo_meta, true);
});
test('bajo_meta usa el valor sin redondear', () => {
  // 4,98 L × 0,75 = 3,735; Hb 12,73 − 3,735 = 8,995 (se muestra 9,0) y sigue siendo < 9
  const r = C.liposuccion(Object.assign({}, lipo, { hb_pre: 12.73, aspirado_ml: 4980 })); assert.equal(r.hb_mas_baja, 9); assert.equal(r.bajo_meta, true);
});
test('técnica seca: usa 20–45 % del aspirado y no aplica Swanson ni Sanchez-Peña', () => {
  // 1000 mL × 20–45 % = 200–450 mL; 450×13/4098,5 = 1,43 → 1,4
  const r = C.liposuccion(Object.assign({}, lipo, { tecnica: 'seca', aspirado_ml: 1000 }));
  const a = est(r, 'asps'); assert.deepEqual([a.sangrado_min_ml, a.sangrado_ml, a.caida], [200, 450, 1.4]);
  assert.equal(est(r, 'swanson'), undefined); assert.equal(est(r, 'sanchez'), undefined); assert.equal(r.aspirado_max_ml, null);
  assert.ok(r.avisos.some(x => /100 mL/.test(x)));
});
test('técnica húmeda: añade 4–30 % del aspirado', () => {
  // 4000 × 30 % = 1200 mL; 1200×13/4098,5 = 3,81 → 3,8
  const a = est(C.liposuccion(Object.assign({}, lipo, { tecnica: 'humeda' })), 'asps'); assert.deepEqual([a.sangrado_min_ml, a.sangrado_ml, a.caida], [160, 1200, 3.8]);
});
test('marca lo que queda fuera de la población estudiada', () => {
  const val = x => est(C.liposuccion(Object.assign({}, lipo, x)), 'sanchez').validado;
  assert.equal(val({}), true); assert.equal(val({ sexo: 'M' }), false); assert.equal(val({ abdominoplastia: true }), false);
  assert.equal(val({ peso: 100 }), false); assert.equal(val({ tecnica: 'tumescente' }), false); assert.equal(val({ aspirado_ml: 1000 }), false);
});
test('siempre muestra la serie de Pereira, que halló una caída mayor', () => {
  assert.ok(C.liposuccion(lipo).avisos.some(x => /Pereira/.test(x) && /3,8/.test(x)));
});
test('pérdida por caída de Hb: 4098,5 × (13 − 10)/13 = 946 mL', () => {
  assert.equal(C.perdidaPorHb(Object.assign({}, mujer, { hb_pre: 13, hb_post: 10 })).perdida_ml, 946);
});
test('Hb posterior mayor que la previa: error, no pérdida negativa', () => {
  assert.throws(() => C.perdidaPorHb(Object.assign({}, mujer, { hb_pre: 10, hb_post: 11 })), /mayor/);
});

// ---------- 2. mama ----------
test('mamoplastia de reducción: Appel y Descamps', () => {
  // Appel 40×32 + 24,7×14 + 17,7×30 − 1443 = 1280 + 345,8 + 531 − 1443 = 713,8
  // Descamps 35,4×32 + 60,66×14 − 1239,64 = 1132,8 + 849,24 − 1239,64 = 742,4
  const r = C.mamaReduccion({ nn_cm: 32, ps_cm: 14, imc: 30 }); assert.equal(r.appel_g, 714); assert.equal(r.descamps_g, 742); assert.equal(r.poco_fiable, false);
});
test('mama pequeña: resultado negativo se informa como no aplicable', () => {
  // Appel 880 + 172,9 + 389,4 − 1443 = −0,7 ; Descamps 778,8 + 424,62 − 1239,64 = −36,2
  const r = C.mamaReduccion({ nn_cm: 22, ps_cm: 7, imc: 22 }); assert.equal(r.appel_g, null); assert.equal(r.descamps_g, null); assert.equal(r.poco_fiable, true);
});
test('por debajo de 500 g avisa que ninguna fórmula fue exacta', () => {
  // Appel 1040 + 247 + 442,5 − 1443 = 286,5 → 287
  const r = C.mamaReduccion({ nn_cm: 26, ps_cm: 10, imc: 25 }); assert.equal(r.appel_g, 287); assert.equal(r.poco_fiable, true); assert.ok(r.avisos.some(x => /500 g/.test(x)));
});

// ---------- 3. límites ----------
const lim = Object.assign({}, mujer, { ambito: 'hospital', procedimientos: ['liposuccion'], aspirado_ml: 5000, infiltrativa: true });
test('límites de volumen para 70 kg, IMC 25,71', () => {
  // Chow 100×25,712 = 2571; Cantarelli 5 % = 3500; CFM 7 % = 4900; ASPS 5000
  const r = C.limites(lim);
  assert.deepEqual(['chow', 'cantarelli', 'cfm_peso', 'asps_volumen'].map(i => [crit(r, i).limite, crit(r, i).supera]), [[2571, true], [3500, true], [4900, true], [5000, true]]);
  assert.equal(r.volumen_mas_estricto_ml, 2571);
});
test('ASPS: 4999 mL no es gran volumen y 5000 sí', () => {
  assert.equal(crit(C.limites(Object.assign({}, lim, { aspirado_ml: 4999 })), 'asps_volumen').supera, false);
});
test('no infiltrativa: CFM baja a 5 % y no aplica Cantarelli', () => {
  const r = C.limites(Object.assign({}, lim, { infiltrativa: false })); assert.equal(crit(r, 'cfm_peso').limite, 3500); assert.equal(crit(r, 'cantarelli'), undefined);
});
test('superficie: máximo 40 %', () => {
  assert.equal(crit(C.limites(Object.assign({}, lim, { superficie_pct: 40 })), 'cfm_area').supera, false);
  assert.equal(crit(C.limites(Object.assign({}, lim, { superficie_pct: 41 })), 'cfm_area').supera, true);
});
test('consultorio (Florida): 4000 cc sola y 1000 cc combinada, solo sobre grasa sobrenadante', () => {
  const o = Object.assign({}, lim, { ambito: 'consultorio', sobrenadante_ml: 1500, duracion_h: 8.5 });
  let r = C.limites(o); assert.deepEqual([crit(r, 'florida_grasa').limite, crit(r, 'florida_grasa').supera, crit(r, 'florida_horas').supera], [4000, false, true]);
  r = C.limites(Object.assign({}, o, { procedimientos: ['liposuccion', 'abdominoplastia'] })); assert.deepEqual([crit(r, 'florida_grasa').limite, crit(r, 'florida_grasa').supera], [1000, true]);
  assert.equal(crit(C.limites(Object.assign({}, o, { ambito: 'hospital' })), 'florida_grasa'), undefined);
});
test('tiempo: tramos de Hardy', () => {
  const or = h => C.limites(Object.assign({}, lim, { duracion_h: h })).tiempo.or;
  assert.deepEqual([2, 3.1, 3.2, 4.5, 4.6, 6.8, 7].map(or), [1, 1, 1.6, 1.6, 3.1, 3.1, 4.7]);
});
test('tiempo: la ASPS recomienda no pasar de 6 h en cirugía electiva', () => {
  assert.equal(crit(C.limites(Object.assign({}, lim, { duracion_h: 6 })), 'asps_horas').supera, false);
  assert.equal(crit(C.limites(Object.assign({}, lim, { duracion_h: 6.1 })), 'asps_horas').supera, true);
});
test('tiempo en mama: 91 min en aumento y 156 min en reducción', () => {
  const m = (p, h) => C.limites(Object.assign({}, mujer, { ambito: 'hospital', procedimientos: [p], duracion_h: h })).criterios.filter(c => c.id.startsWith('tiempo_')).map(c => c.supera);
  assert.deepEqual([m('mama_aumento', 1.5), m('mama_aumento', 1.6), m('mama_reduccion', 2.6), m('mama_reduccion', 2.7)], [[false], [true], [false], [true]]);   // 90, 96, 156 y 162 min
});
test('combinados: tasas de Winocour y contraste con Chaker', () => {
  const t = p => C.limites(Object.assign({}, lim, { procedimientos: p })).combinacion;
  assert.equal(t(['abdominoplastia', 'liposuccion']).complicaciones_pct, 3.8);
  assert.equal(t(['abdominoplastia', 'liposuccion', 'mama_aumento']).complicaciones_pct, 4.6);
  assert.equal(t(['liposuccion', 'contorno', 'abdominoplastia']).complicaciones_pct, 10.4);
  assert.equal(t(['abdominoplastia', 'liposuccion', 'mama_aumento', 'contorno']).complicaciones_pct, null);
  assert.ok(t(['abdominoplastia', 'liposuccion']).fuentes.includes('chaker2024'));
});
test('combinación sin liposucción no exige aspirado', () => {
  const r = C.limites(Object.assign({}, mujer, { ambito: 'hospital', procedimientos: ['abdominoplastia'] })); assert.equal(r.volumen_mas_estricto_ml, null); assert.equal(r.combinacion.complicaciones_pct, 3.1);
});
test('lidocaína tumescente: 35 mg/kg con liposucción y 28 sin ella', () => {
  // 70×35 = 2450 ; 70×28 = 1960
  assert.equal(crit(C.limites(Object.assign({}, lim, { lidocaina_mg: 2451 })), 'lidocaina').supera, true);
  const s = C.limites(Object.assign({}, mujer, { ambito: 'hospital', procedimientos: ['abdominoplastia'], lidocaina_mg: 1960 })); assert.deepEqual([crit(s, 'lidocaina').limite, crit(s, 'lidocaina').supera], [1960, false]);
});
test('declara que no hay límite colombiano verificado y que no superar no equivale a seguro', () => {
  const a = C.limites(lim).avisos.join(' '); assert.match(a, /Colombia/); assert.match(a, /no significa que sea segur/);
});

// ---------- 4. Caprini ----------
const cap = Object.assign({}, mujer, { edad: 45, cirugia: 'mayor', factores: ['anticonceptivos'], ag_mas_60: true, sangrado_alto: false, aclaramiento: 90 });
test('Caprini: 45 años 1 + IMC 25,7 1 + cirugía mayor 2 + anticonceptivos 1 = 5', () => {
  const r = C.caprini(cap); assert.equal(r.puntaje, 5); assert.equal(r.nivel, '3-6'); assert.equal(r.conducta, 'considerar'); assert.equal(r.dosis[0].texto, '40 mg SC cada 24 h');
});
test('Caprini: tramos de edad e IMC', () => {
  const p = (edad, peso) => C.caprini(Object.assign({}, cap, { edad, peso, cirugia: 'ninguna', factores: [] })).puntaje;
  assert.deepEqual([40, 41, 60, 61, 74, 75].map(e => p(e, 60)), [0, 1, 1, 2, 2, 3]);   // 60 kg → IMC 22,0
  assert.equal(p(30, 68.0625), 0); assert.equal(p(30, 68.1), 1);                        // IMC 25,00 y 25,01
});
test('Caprini: 9 puntos es extendida y propone reconsiderar la cirugía electiva', () => {
  // 76 años 3 + TVP previa 3 + mayor 2 + IMC 1 = 9
  const r = C.caprini(Object.assign({}, cap, { edad: 76, factores: ['tev_previo'] })); assert.equal(r.puntaje, 9); assert.equal(r.conducta, 'considerar_fuerte'); assert.equal(r.duracion_dias, 28); assert.ok(r.avisos.some(x => /11,3/.test(x)));
});
test('Caprini 0–2: sin fármaco', () => {
  const r = C.caprini(Object.assign({}, cap, { edad: 30, peso: 60, factores: [] })); assert.equal(r.puntaje, 2); assert.equal(r.conducta, 'mecanica'); assert.deepEqual(r.dosis, []);
});
test('Caprini 6 y 7 caen en niveles distintos', () => {
  const p = f => { const r = C.caprini(Object.assign({}, cap, { factores: f })); return [r.puntaje, r.nivel]; };
  assert.deepEqual(p(['anticonceptivos', 'varices']), [6, '3-6']); assert.deepEqual(p(['tev_previo']), [7, '>=7']);
});
test('enoxaparina: sangrado alto o TIH no muestran dosis', () => {
  let r = C.caprini(Object.assign({}, cap, { sangrado_alto: true })); assert.deepEqual(r.dosis, []); assert.equal(r.conducta, 'individualizar');
  r = C.caprini(Object.assign({}, cap, { factores: ['tih'] })); assert.equal(r.puntaje, 7); assert.deepEqual(r.dosis, []); assert.ok(r.avisos.some(x => /TIH/.test(x)));
});
test('enoxaparina: función renal', () => {
  const d = a => C.caprini(Object.assign({}, cap, { aclaramiento: a })).dosis.map(x => x.texto);
  assert.deepEqual(d(30), ['40 mg SC cada 24 h']); assert.deepEqual(d(29), ['20 mg SC cada 24 h']); assert.deepEqual(d(15), ['20 mg SC cada 24 h']); assert.deepEqual(d(14), []);
  assert.ok(C.caprini(Object.assign({}, cap, { aclaramiento: undefined })).avisos.some(x => /aclaramiento/.test(x)));
});
test('enoxaparina: IMC ≥ 40 muestra las dos pautas que difieren', () => {
  const d = peso => C.caprini(Object.assign({}, cap, { peso, talla: 160 })).dosis.map(x => x.texto);
  assert.deepEqual(d(102.3), ['40 mg SC cada 24 h']);                                 // IMC 39,96
  assert.deepEqual(d(102.4), ['40 mg SC cada 12 h', '30 mg SC cada 12 h']);           // IMC 40,00
  assert.deepEqual(d(128), ['60 mg SC cada 12 h', '30 mg SC cada 12 h']);             // IMC 50,00
});
test('Caprini: declara que la ISAPS cuenta la duración por encima de 3 y de 7, no desde 3 y 7', () => {
  const a = f => C.caprini(Object.assign({}, cap, { factores: f })).avisos.join(' ');
  assert.match(a(['tev_previo']), /más de 7 puntos/); assert.doesNotMatch(a(['tev_previo', 'varices']), /más de 7 puntos/);          // 7 y 8 puntos
  assert.match(C.caprini(Object.assign({}, cap, { factores: [], edad: 30 })).avisos.join(' '), /más de 3 puntos/);                   // 3 puntos
});
test('Caprini ≥ 3: avisa que la compresión neumática tampoco mostró beneficio en abdominoplastia', () => assert.match(C.caprini(cap).avisos.join(' '), /0,9 %/));
test('Caprini rechaza factores desconocidos, repetidos o incompatibles con el sexo', () => {
  assert.throws(() => C.caprini(Object.assign({}, cap, { factores: ['xyz'] })), /xyz/);
  assert.throws(() => C.caprini(Object.assign({}, cap, { factores: ['varices', 'varices'] })), /repetido/);
  assert.throws(() => C.caprini(Object.assign({}, cap, { sexo: 'M' })), /mujer/);
});

// ---------- validación, idioma y fuentes ----------
test('entradas: vacías, fuera de rango, texto o en otra unidad dan error', () => {
  for (const x of [{ peso: '' }, { peso: null }, { peso: 'abc' }, { peso: 700 }, { talla: 1.65 }, { sexo: '' }, { aspirado_ml: 4 }, { aspirado_ml: '4,000' }, { hb_pre: 130 }, { hb_min: 13 }, { hb_min: 5 }, { hb_min: undefined }, { tecnica: 'otra' }, { abdominoplastia: 'no' }, { peso: true }, { peso: [70] }])
    assert.throws(() => C.liposuccion(Object.assign({}, lipo, x)), Error, JSON.stringify(x));
  for (const x of [{ procedimientos: [] }, { procedimientos: ['x'] }, { procedimientos: ['liposuccion', 'liposuccion'] }, { aspirado_ml: undefined }, { infiltrativa: undefined }, { ambito: 'casa' }, { duracion_h: 0 }, { duracion_h: 180 }, { superficie_pct: 101 }, { sobrenadante_ml: 5001 }, { lidocaina_mg: -1 }])
    assert.throws(() => C.limites(Object.assign({}, lim, x)), Error, JSON.stringify(x));
  for (const x of [{ edad: 17 }, { edad: 45.5 }, { cirugia: undefined }, { factores: 'varices' }, { sangrado_alto: undefined }, { ag_mas_60: 1 }, { aclaramiento: 0 }])
    assert.throws(() => C.caprini(Object.assign({}, cap, x)), Error, JSON.stringify(x));
  for (const x of [{ nn_cm: 320 }, { ps_cm: 0 }, { imc: 5 }]) assert.throws(() => C.mamaReduccion(Object.assign({ nn_cm: 32, ps_cm: 14, imc: 30 }, x)), Error, JSON.stringify(x));
});
test('acepta coma decimal', () => { assert.equal(C.liposuccion(Object.assign({}, lipo, { hb_pre: '13,0', peso: '70,0' })).perdida_permisible_ml, 1261); });
const todos = () => [C.volemia(mujer), C.volemia({ sexo: 'F', peso: 100, talla: 160 }), C.liposuccion(lipo), C.liposuccion(Object.assign({}, lipo, { tecnica: 'seca', sexo: 'M', abdominoplastia: true })), C.perdidaPorHb(Object.assign({}, mujer, { hb_pre: 13, hb_post: 10 })), C.mamaReduccion({ nn_cm: 22, ps_cm: 7, imc: 22 }),
  C.limites(Object.assign({}, lim, { ambito: 'consultorio', sobrenadante_ml: 2000, duracion_h: 9, superficie_pct: 50, lidocaina_mg: 5000, procedimientos: ['liposuccion', 'abdominoplastia', 'mama_aumento', 'mama_reduccion', 'contorno'] })),
  C.limites({ sexo: 'F', peso: 70, talla: 165, ambito: 'hospital', procedimientos: ['mama_aumento'], duracion_h: 2, lidocaina_mg: 500 }), C.limites({ sexo: 'F', peso: 70, talla: 165, ambito: 'hospital', procedimientos: ['mama_reduccion'], duracion_h: 3 }), C.limites({ sexo: 'F', peso: 70, talla: 165, ambito: 'hospital', procedimientos: ['liposuccion'], aspirado_ml: 2000, infiltrativa: true }),
  C.caprini(cap), C.caprini(Object.assign({}, cap, { peso: 140, edad: 76, factores: ['tev_previo'] })), C.caprini(Object.assign({}, cap, { factores: ['tih'], aclaramiento: 10 }))];
test('inglés: mismos números y sin textos en español', () => {
  const nums = o => JSON.stringify(o, (k, v) => typeof v === 'string' ? undefined : v);
  const es = todos(); C.setIdioma('en'); const en = todos();
  assert.equal(nums(es), nums(en));
  const txt = JSON.stringify(en.map(r => [r.avisos, (r.dosis || []).map(d => d.texto), (r.criterios || []).map(c => c.nombre)])); assert.doesNotMatch(txt, /[áéíóúñ¿¡]| (el|los|las|una|cada|para) /i);
});
test('todo id de fuente usado existe, y toda fuente tiene cita, enlace y nivel de lectura', () => {
  const ids = new Set(); JSON.stringify(todos(), (k, v) => { if (k === 'fuentes') v.forEach(i => ids.add(i)); return v; });
  assert.ok(ids.size > 15); ids.forEach(i => assert.ok(F[i], i));
  Object.keys(F).forEach(i => { assert.ok(F[i].cita && /^https:\/\//.test(F[i].url) && ['texto', 'resumen', 'web'].includes(F[i].leido) && F[i].respalda, i); assert.ok(ids.has(i), 'fuente sin usar: ' + i); });
});
test('README cita el enlace de cada fuente', () => {
  const t = fs.readFileSync(path.join(__dirname, 'README.md'), 'utf8'); Object.keys(F).forEach(i => assert.ok(t.includes(F[i].url), i));
});
