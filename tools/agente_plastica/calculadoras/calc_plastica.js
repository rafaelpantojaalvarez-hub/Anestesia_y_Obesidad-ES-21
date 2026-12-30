// Calculadoras de cirugía plástica: módulo independiente de la app de anestesia y obesidad. El código calcula; el modelo de IA nunca.
// Las fórmulas, sus fuentes y sus límites están en README.md y fuentes.js. Pruebas: node --test test_calc_plastica.js
var CalcPlastica = (function () {
  'use strict';
  var LANG = 'es';
  function L(es, en) { return LANG === 'en' ? en : es; }
  function setIdioma(l) { LANG = l === 'en' ? 'en' : 'es'; }
  function red(x, d) { var f = Math.pow(10, d || 0); return Math.floor(parseFloat((x * f).toPrecision(12)) + 0.5) / f; }   // mitad hacia arriba, como calc.js
  function n1(x) { var s = String(red(x, 1)); return LANG === 'en' ? s : s.replace('.', ','); }

  // ---- validación: ningún dato se corrige ni se supone; si falta o no es plausible, error ----
  function num(v, nombre, min, max, unidad) {
    var s = typeof v === 'number' ? v : typeof v === 'string' && v.trim() !== '' ? Number(v.trim().replace(',', '.')) : NaN;
    if (!isFinite(s)) throw new Error(nombre + L(': indique un número (', ': enter a number (') + unidad + ').');
    if (s < min || s > max) throw new Error(nombre + L(' fuera de rango (', ' out of range (') + min + '–' + max + ' ' + unidad + L('). Revise la unidad.', '). Check the unit.'));
    return s;
  }
  function vacio(v) { return v === undefined || v === null || v === ''; }
  function opcional(v, nombre, min, max, unidad) { return vacio(v) ? null : num(v, nombre, min, max, unidad); }
  function siNo(v, nombre) { if (v !== true && v !== false) throw new Error(nombre + L(': indique sí o no.', ': answer yes or no.')); return v; }
  function uno(v, lista, nombre) { if (lista.indexOf(v) < 0) throw new Error(nombre + L(': opción no válida (', ': invalid option (') + v + ').'); return v; }
  function paciente(o) {
    var s = uno(o.sexo, ['F', 'M'], L('Sexo', 'Sex'));
    var p = num(o.peso, L('Peso', 'Weight'), 30, 400, 'kg'), t = num(o.talla, L('Talla', 'Height'), 120, 230, 'cm');
    return { sexo: s, peso: p, talla: t, imc: parseFloat((p / Math.pow(t / 100, 2)).toPrecision(12)) };   // sin el ruido binario que cambia de tramo en 25,00 o 40,00
  }
  function hb(v, nombre) { return num(v, nombre, 5, 22, 'g/dL'); }

  // ---- volemia: Nadler; con IMC ≥ 30, Lemmens (Nadler sobrestima en obesidad) ----
  function vol(p) {
    if (p.imc >= 30) return { ml: 70 / Math.sqrt(p.imc / 22) * p.peso, formula: 'lemmens', fuentes: ['lemmens2006'] };
    var h3 = Math.pow(p.talla / 100, 3);
    return { ml: 1000 * (p.sexo === 'M' ? 0.3669 * h3 + 0.03219 * p.peso + 0.6041 : 0.3561 * h3 + 0.03308 * p.peso + 0.1833), formula: 'nadler', fuentes: ['nadler'] };
  }
  function volemia(o) { var p = paciente(o), v = vol(p); return { volemia_ml: red(v.ml), formula: v.formula, imc: red(p.imc, 1), avisos: [], fuentes: v.fuentes }; }

  // ---- 1. sangrado y caída de hemoglobina en liposucción ----
  function constanteHb(imc) { return imc < 20 ? 0.80 : imc < 26 ? 0.75 : imc < 30 ? 0.70 : 0.60; }
  var PCT_SANGRE = { seca: [20, 45], humeda: [4, 30] };   // % del aspirado que es sangre (ASPS)
  function liposuccion(o) {
    var p = paciente(o), v = vol(p), asp = num(o.aspirado_ml, L('Aspirado total', 'Total aspirate'), 100, 20000, 'mL'), lit = asp / 1000;
    var h0 = hb(o.hb_pre, L('Hb preoperatoria', 'Preoperative Hb')), meta = num(o.hb_min, L('Hb mínima aceptable', 'Lowest acceptable Hb'), 7, 14, 'g/dL');
    var tec = uno(o.tecnica, ['seca', 'humeda', 'superhumeda', 'tumescente'], L('Técnica', 'Technique')), abd = siNo(o.abdominoplastia, L('Abdominoplastia', 'Abdominoplasty'));
    if (meta >= h0) throw new Error(L('La Hb mínima aceptable debe ser menor que la preoperatoria.', 'The lowest acceptable Hb must be below the preoperative Hb.'));
    var est = [], avisos = [], c = constanteHb(p.imc);
    function agrega(id, caida, validado, fuentes, extra) {
      var e = { id: id, caida: red(caida, 1), hb_post: red(h0 - caida, 1), validado: validado, fuentes: fuentes, _c: caida };
      Object.keys(extra || {}).forEach(function (k) { e[k] = extra[k]; }); est.push(e);
    }
    var porSangrado = function (ml) { return ml * h0 / v.ml; };
    if (tec !== 'seca') {
      agrega('sanchez', c * lit, p.sexo === 'F' && !abd && p.imc >= 18 && p.imc <= 35 && tec !== 'tumescente' && lit >= 2 && lit <= 10 && h0 >= 10.4, ['sanchez2026'], { constante: c });
      var ebl = 217.5 + 187 * lit + (abd ? 290 : 0);
      agrega('swanson', porSangrado(ebl), tec === 'superhumeda', ['swanson2012', 'gao2015'].concat(v.fuentes), { sangrado_ml: red(ebl) });
    }
    if (PCT_SANGRE[tec]) {
      var q = PCT_SANGRE[tec], alto = asp * q[1] / 100;
      agrega('asps', porSangrado(alto), true, ['asps_lipo', 'gao2015'].concat(v.fuentes), { sangrado_min_ml: red(asp * q[0] / 100), sangrado_ml: red(alto) });
    }
    var peor = h0 - Math.max.apply(null, est.map(function (e) { return e._c; }));
    est.forEach(function (e) { delete e._c; });
    if (peor < meta) avisos.push(L('Alguna estimación deja la Hb por debajo de la mínima que usted fijó.', 'At least one estimate takes the Hb below the minimum you set.'));
    if (peor <= 0) avisos.push(L('La estimación más alta no es fisiológica con este volumen: no la use como cifra de Hb.', 'The highest estimate is not physiological at this volume: do not use it as an Hb value.'));
    if (tec === 'seca') avisos.push(L('Técnica seca: la ASPS la limita a 100 mL de aspirado total.', 'Dry technique: ASPS limits it to 100 mL of total aspirate.'));
    if (est.some(function (e) { return !e.validado; })) avisos.push(L('Alguna fórmula se aplica fuera de la población o la técnica en que se estudió (marcada como no validada). Sanchez-Peña: mujeres, IMC 18–35, húmeda o superhúmeda, 2–10 L, sin otra cirugía. Swanson: superhúmeda.', 'At least one formula is applied outside the population or technique studied (flagged as not validated). Sanchez-Peña: women, BMI 18–35, wet or superwet, 2–10 L, no other surgery. Swanson: superwet.'));
    if (tec !== 'seca') avisos.push(L('Las series difieren: en Pereira (2025) la Hb bajó 3,8 g/dL a las 24 h con 3,9 L de media, casi siempre con otros procedimientos; con ultrasonido (Kandulu 2024) bajó 0,53 ± 0,36 g/dL por litro. Mida la Hb.', 'Series disagree: in Pereira (2025) Hb fell 3.8 g/dL at 24 h with a mean of 3.9 L, mostly with other procedures; with ultrasound (Kandulu 2024) it fell 0.53 ± 0.36 g/dL per litre. Measure the Hb.'));
    var max = tec === 'seca' ? null : red((h0 - meta) / c * 1000);
    if (max !== null) avisos.push(L('El aspirado máximo por Hb no autoriza ese volumen: compárelo con los límites de seguridad.', 'The Hb-based maximum aspirate does not authorise that volume: compare it with the safety limits.'));
    return { imc: red(p.imc, 1), volemia_ml: red(v.ml), estimaciones: est, hb_mas_baja: red(peor, 1), bajo_meta: peor < meta, aspirado_max_ml: max, perdida_permisible_ml: red(v.ml * (h0 - meta) / h0), avisos: avisos,
      fuentes: (tec === 'seca' ? ['asps_lipo'] : ['sanchez2026', 'swanson2012', 'zuluaga2025', 'kandulu2024']).concat('gao2015', v.fuentes) };
  }
  // pérdida deducida de la Hb medida; sirve para cualquier cirugía, incluida la de mama
  function perdidaPorHb(o) {
    var p = paciente(o), v = vol(p), a = hb(o.hb_pre, L('Hb preoperatoria', 'Preoperative Hb')), b = hb(o.hb_post, L('Hb posoperatoria', 'Postoperative Hb'));
    if (b > a) throw new Error(L('La Hb posoperatoria es mayor que la preoperatoria: revise los datos.', 'Postoperative Hb is higher than preoperative: check the data.'));
    return { perdida_ml: red(v.ml * (a - b) / a), caida: red(a - b, 1), volemia_ml: red(v.ml), fuentes: ['gao2015'].concat(v.fuentes),
      avisos: [L('Aproximada: los líquidos diluyen la Hb, la fórmula puede quedarse corta más de 30 % y no vale si hubo transfusión.', 'Approximate: fluids dilute the Hb, the formula may fall short by more than 30% and it is not valid after transfusion.')] };
  }

  // ---- 2. cirugía de mama ----
  function mamaReduccion(o) {
    var hn = num(o.nn_cm, L('Distancia horquilla–pezón', 'Notch-to-nipple distance'), 15, 60, 'cm'), ns = num(o.ps_cm, L('Distancia pezón–surco', 'Nipple-to-fold distance'), 3, 40, 'cm'), imc = num(o.imc, L('IMC', 'BMI'), 15, 70, 'kg/m²');
    var ap = 40.0 * hn + 24.7 * ns + 17.7 * imc - 1443, de = 35.4 * hn + 60.66 * ns - 1239.64, poco = ap < 500 || de < 500, avisos = [];
    if (ap <= 0 || de <= 0) avisos.push(L('Una fórmula da un valor nulo o negativo: no es aplicable a estas medidas.', 'A formula gives a zero or negative value: it does not apply to these measurements.'));
    if (poco) avisos.push(L('Por debajo de 500 g ninguna escala fue exacta (Yan 2022).', 'Below 500 g no scale was accurate (Yan 2022).'));
    avisos.push(L('Solo orienta: una revisión con 1128 pacientes (Gupta 2024) halló estas fórmulas poco fiables para planear la resección.', 'Guidance only: a review with 1128 patients (Gupta 2024) found these formulas unreliable for planning the resection.'));
    return { appel_g: ap > 0 ? red(ap) : null, descamps_g: de > 0 ? red(de) : null, poco_fiable: poco, avisos: avisos, fuentes: ['appel2010', 'descamps2008', 'yan2022', 'gupta2024'] };
  }

  // ---- 3. límites de seguridad ----
  var PROC = ['liposuccion', 'abdominoplastia', 'mama_aumento', 'mama_reduccion', 'contorno'];
  function limites(o) {
    var p = paciente(o), cr = [], avisos = [], amb = uno(o.ambito, ['hospital', 'consultorio'], L('Ámbito', 'Setting')), ps = o.procedimientos;
    if (!Array.isArray(ps) || !ps.length) throw new Error(L('Procedimientos: elija al menos uno.', 'Procedures: choose at least one.'));
    ps.forEach(function (x, i) { uno(x, PROC, L('Procedimiento', 'Procedure')); if (ps.indexOf(x) !== i) throw new Error(L('Procedimiento repetido: ', 'Repeated procedure: ') + x); });
    var tiene = function (x) { return ps.indexOf(x) >= 0; }, lipo = tiene('liposuccion'), combo = ps.length > 1;
    var h = opcional(o.duracion_h, L('Duración', 'Duration'), 0.25, 24, 'h'), lido = opcional(o.lidocaina_mg, L('Lidocaína', 'Lidocaine'), 1, 30000, 'mg');
    function agrega(id, nombre, valor, limite, unidad, fuentes, igual) { cr.push({ id: id, nombre: nombre, valor: red(valor, 1), limite: red(limite, unidad === 'mL' || unidad === 'mg' ? 0 : 1), unidad: unidad, supera: igual ? valor >= limite : valor > limite, fuentes: fuentes }); }
    var estricto = null;
    if (lipo) {
      var asp = num(o.aspirado_ml, L('Aspirado total', 'Total aspirate'), 100, 20000, 'mL'), inf = siNo(o.infiltrativa, L('Técnica infiltrativa', 'Infiltrative technique'));
      var sob = opcional(o.sobrenadante_ml, L('Grasa sobrenadante', 'Supernatant fat'), 0, 20000, 'mL'), sup = opcional(o.superficie_pct, L('Superficie tratada', 'Treated surface'), 0, 100, '%');
      if (sob !== null && sob > asp) throw new Error(L('La grasa sobrenadante no puede superar el aspirado total.', 'Supernatant fat cannot exceed the total aspirate.'));
      // los límites por peso toman 1 mL de aspirado ≈ 1 g, igual que el estudio de Cantarelli
      agrega('chow', L('100 mL por unidad de IMC (OR 4,58 si se supera)', '100 mL per BMI unit (OR 4.58 if exceeded)'), asp, 100 * p.imc, 'mL', ['chow2015']);
      if (inf) agrega('cantarelli', L('5 % del peso, técnica húmeda (30 pacientes)', '5% of body weight, wet technique (30 patients)'), asp, 50 * p.peso, 'mL', ['cantarelli2009']);
      agrega('cfm_peso', inf ? L('Brasil: 7 % del peso, infiltrativa', 'Brazil: 7% of body weight, infiltrative') : L('Brasil: 5 % del peso, no infiltrativa', 'Brazil: 5% of body weight, non-infiltrative'), asp, (inf ? 70 : 50) * p.peso, 'mL', ['cfm2003']);
      agrega('asps_volumen', L('ASPS: gran volumen desde 5000 mL (centro acreditado y vigilancia nocturna)', 'ASPS: large volume from 5000 mL (accredited facility and overnight monitoring)'), asp, 5000, 'mL', ['asps_lipo'], true);
      estricto = Math.min.apply(null, cr.map(function (x) { return x.limite; }));
      if (sup !== null) agrega('cfm_area', L('Brasil: 40 % de la superficie corporal', 'Brazil: 40% of body surface'), sup, 40, '%', ['cfm2003']);
      if (amb === 'consultorio') {
        if (sob !== null) agrega('florida_grasa', combo ? L('Florida, consultorio: 1000 cc de grasa sobrenadante si se combina', 'Florida, office: 1000 cc of supernatant fat when combined') : L('Florida, consultorio: 4000 cc de grasa sobrenadante', 'Florida, office: 4000 cc of supernatant fat'), sob, combo ? 1000 : 4000, 'mL', ['florida']);
        else avisos.push(L('Consultorio: indique la grasa sobrenadante para aplicar el límite de Florida (no es lo mismo que el aspirado total).', 'Office: enter the supernatant fat to apply the Florida limit (it is not the same as total aspirate).'));
      }
      if (combo) avisos.push(L('Brasil pide evitar otra cirugía asociada cuando el volumen o la superficie están cerca del máximo; no fija cuánto es «cerca».', 'Brazil asks to avoid associated surgery when volume or surface is near the maximum; it does not define “near”.'));
    }
    var tiempo = null;
    if (h !== null) {
      tiempo = { horas: h, or: h > 6.8 ? 4.7 : h > 4.5 ? 3.1 : h > 3.1 ? 1.6 : 1, fuentes: ['hardy2014'] };
      agrega('asps_horas', L('ASPS: cirugía electiva idealmente hasta 6 h', 'ASPS: elective surgery ideally up to 6 h'), h, 6, 'h', ['asps_ambulatoria']);
      if (amb === 'consultorio') agrega('florida_horas', L('Florida, consultorio: 8 h planeadas en total', 'Florida, office: 8 h planned in total'), h, 8, 'h', ['florida']);
      if (!combo && tiene('mama_aumento')) agrega('tiempo_aumento', L('Aumento con implantes: más complicaciones tras 91 min', 'Implant augmentation: more complications after 91 min'), h * 60, 91, 'min', ['knoedler_aumento']);
      if (!combo && tiene('mama_reduccion')) agrega('tiempo_reduccion', L('Reducción: más complicaciones médicas tras 156 min', 'Reduction: more medical complications after 156 min'), h * 60, 156, 'min', ['knoedler_reduccion']);
    }
    if (lido !== null) {
      agrega('lidocaina', lipo ? L('Lidocaína tumescente con liposucción: 35 mg/kg (ASPS)', 'Tumescent lidocaine with liposuction: 35 mg/kg (ASPS)') : L('Lidocaína tumescente sin liposucción: 28 mg/kg (Klein)', 'Tumescent lidocaine without liposuction: 28 mg/kg (Klein)'), lido, (lipo ? 35 : 28) * p.peso, 'mg', lipo ? ['asps_lipo'] : ['klein2016']);
      avisos.push(L('Lidocaína: solo para solución tumescente diluida con epinefrina y peso total. Con liposucción las fuentes difieren: 35 (ASPS), 45 (Klein) y 50 mg/kg (Florida, consultorio); se usa la menor.', 'Lidocaine: only for dilute tumescent solution with epinephrine, by total weight. With liposuction the sources differ: 35 (ASPS), 45 (Klein) and 50 mg/kg (Florida, office); the lowest is used.'));
    }
    var comb = combinacion(tiene, lipo, combo, avisos);
    avisos.push(L('No se encontró un límite colombiano verificable de volumen ni de horas: los de aquí son de Brasil, Florida, la ASPS y series publicadas (Colombia: pendiente de los autores).', 'No verifiable Colombian limit for volume or hours was found: those shown come from Brazil, Florida, ASPS and published series (Colombia: pending from the authors).'));
    avisos.push(L('No superar ningún límite no significa que sea seguro para este paciente.', 'Not exceeding any limit does not mean it is safe for this patient.'));
    return { imc: red(p.imc, 1), criterios: cr, superados: cr.filter(function (x) { return x.supera; }).length, volumen_mas_estricto_ml: estricto, tiempo: tiempo, combinacion: comb, avisos: avisos,
      fuentes: comb.fuentes.concat(lido !== null && lipo ? ['klein2016', 'florida'] : []) };
  }
  // complicaciones mayores de la abdominoplastia según lo asociado (Winocour 2015, CosmetAssure 2008–2013)
  var TASA_ABD = { '': 3.1, 'lipo': 3.8, 'mama': 4.3, 'lipo+mama': 4.6, 'contorno': 6.8, 'lipo+contorno': 10.4 };
  function combinacion(tiene, lipo, combo, avisos) {
    var r = { combinada: combo, complicaciones_pct: null, fuentes: [] };
    if (tiene('abdominoplastia')) {
      var k = [lipo ? 'lipo' : '', tiene('mama_aumento') || tiene('mama_reduccion') ? 'mama' : '', tiene('contorno') ? 'contorno' : ''].filter(Boolean).join('+');
      if (TASA_ABD[k] !== undefined) r.complicaciones_pct = TASA_ABD[k];
      else avisos.push(L('Esta combinación no tiene tasa publicada en la fuente: no se estima.', 'This combination has no published rate in the source: it is not estimated.'));
      r.fuentes.push('winocour2015');
      if (combo) { r.fuentes.push('chaker2024'); avisos.push(L('Las fuentes difieren: Winocour 2015 halló más complicaciones al combinar con abdominoplastia (RR 1,5) y Chaker 2024 no halló riesgo añadido.', 'Sources disagree: Winocour 2015 found more complications when combining with abdominoplasty (RR 1.5) and Chaker 2024 found no added risk.')); }
    } else if (lipo) {
      r.fuentes.push('kaoutzanis2017');
      if (combo) avisos.push(L('Liposucción combinada: RR 4,81 de complicaciones mayores frente a sola (Kaoutzanis 2017).', 'Combined liposuction: RR 4.81 for major complications versus alone (Kaoutzanis 2017).'));
      else r.complicaciones_pct = 0.7;
    }
    if (combo) { r.fuentes.push('tev_combinados'); avisos.push(L('Tromboembolia: 0,20 % en combinados frente a 0,04 % en procedimiento único (129 007 pacientes). Calcule el Caprini.', 'Thromboembolism: 0.20% in combined versus 0.04% in single procedures (129,007 patients). Calculate the Caprini score.')); }
    return r;
  }

  // ---- 4. Caprini 2005 y profilaxis ----
  var FACTORES = {   // id: [puntos, español, inglés, solo mujer]
    cirugia_mayor_mes: [1, 'Cirugía mayor en el último mes', 'Major surgery within the past month'], varices: [1, 'Várices', 'Varicose veins'], eii: [1, 'Enfermedad inflamatoria intestinal', 'Inflammatory bowel disease'],
    edema_piernas: [1, 'Edema de piernas actual', 'Current leg swelling'], infarto: [1, 'Infarto agudo de miocardio', 'Acute myocardial infarction'], falla_cardiaca: [1, 'Falla cardiaca en el último mes', 'Heart failure within the past month'],
    sepsis: [1, 'Sepsis en el último mes', 'Sepsis within the past month'], pulmonar_grave: [1, 'Enfermedad pulmonar grave o neumonía en el último mes', 'Serious lung disease or pneumonia within the past month'], epoc: [1, 'EPOC', 'COPD'], reposo_medico: [1, 'Paciente médico en reposo en cama', 'Medical patient at bed rest'],
    anticonceptivos: [1, 'Anticonceptivos orales o terapia hormonal', 'Oral contraceptives or hormone therapy', true], embarazo: [1, 'Embarazo o posparto menor de 1 mes', 'Pregnancy or postpartum under 1 month', true], perdidas_obstetricas: [1, 'Mortinato inexplicado, abortos a repetición o parto prematuro con toxemia', 'Unexplained stillbirth, recurrent miscarriage or premature birth with toxaemia', true],
    cancer: [2, 'Cáncer actual o previo', 'Present or previous cancer'], cama_72h: [2, 'Confinado a cama más de 72 h', 'Confined to bed over 72 h'], yeso: [2, 'Yeso inmovilizador en el último mes', 'Immobilising cast within the past month'], cateter_central: [2, 'Acceso venoso central', 'Central venous access'],
    tev_previo: [3, 'Trombosis venosa o embolia pulmonar previa', 'Previous DVT or PE'], familia_tev: [3, 'Trombosis en la familia', 'Family history of thrombosis'], factor_v: [3, 'Factor V Leiden', 'Factor V Leiden'], protrombina: [3, 'Protrombina 20210A', 'Prothrombin 20210A'], homocisteina: [3, 'Homocisteína elevada', 'Elevated homocysteine'],
    anticoagulante_lupico: [3, 'Anticoagulante lúpico', 'Lupus anticoagulant'], anticardiolipina: [3, 'Anticardiolipina elevada', 'Elevated anticardiolipin'], tih: [3, 'Trombocitopenia inducida por heparina', 'Heparin-induced thrombocytopenia'], otra_trombofilia: [3, 'Otra trombofilia', 'Other thrombophilia'],
    artroplastia: [5, 'Artroplastia mayor de miembro inferior', 'Major lower limb arthroplasty'], fractura: [5, 'Fractura de cadera, pelvis o pierna en el último mes', 'Hip, pelvis or leg fracture within the past month'], acv: [5, 'ACV en el último mes', 'Stroke within the past month'], politrauma: [5, 'Politrauma en el último mes', 'Multiple trauma within the past month'], lesion_medular: [5, 'Lesión medular aguda en el último mes', 'Acute spinal cord injury within the past month']
  };
  var CIRUGIA = { ninguna: 0, menor: 1, mayor: 2, laparoscopica: 2, artroscopica: 2 };   // mayor y laparoscópica: más de 45 min
  function factores() { return Object.keys(FACTORES).map(function (k) { var f = FACTORES[k]; return { id: k, puntos: f[0], nombre: L(f[1], f[2]), solo_mujer: !!f[3] }; }); }
  function caprini(o) {
    var p = paciente(o), edad = num(o.edad, L('Edad', 'Age'), 18, 110, L('años', 'years')), cir = uno(o.cirugia, Object.keys(CIRUGIA), L('Cirugía', 'Surgery')), fs = o.factores;
    if (edad !== Math.floor(edad)) throw new Error(L('Edad: use años cumplidos.', 'Age: use completed years.'));
    if (!Array.isArray(fs)) throw new Error(L('Factores: debe ser una lista (puede estar vacía).', 'Factors: must be a list (it may be empty).'));
    var ag = siNo(o.ag_mas_60, L('Anestesia general de más de 60 min', 'General anaesthesia over 60 min')), sang = siNo(o.sangrado_alto, L('Riesgo alto de sangrado', 'High bleeding risk')), acl = opcional(o.aclaramiento, L('Aclaramiento de creatinina', 'Creatinine clearance'), 1, 250, 'mL/min');
    var des = [], avisos = [], add = function (id, n, nombre) { if (n) des.push({ id: id, puntos: n, nombre: nombre }); };
    add('edad', edad >= 75 ? 3 : edad >= 61 ? 2 : edad >= 41 ? 1 : 0, L('Edad', 'Age'));
    add('imc', p.imc > 25 ? 1 : 0, L('IMC mayor de 25', 'BMI over 25'));
    add('cirugia', CIRUGIA[cir], L('Cirugía actual', 'Current surgery'));
    fs.forEach(function (k, i) {
      var f = Object.prototype.hasOwnProperty.call(FACTORES, k) ? FACTORES[k] : null;
      if (!f) throw new Error(L('Factor desconocido: ', 'Unknown factor: ') + k);
      if (fs.indexOf(k) !== i) throw new Error(L('Factor repetido: ', 'Repeated factor: ') + k);
      if (f[3] && p.sexo !== 'F') throw new Error(L('Factor solo para mujer: ', 'Factor for women only: ') + k);
      add(k, f[0], L(f[1], f[2]));
    });
    var pts = des.reduce(function (a, x) { return a + x.puntos; }, 0), tih = fs.indexOf('tih') >= 0;
    var nivel = pts >= 7 ? '>=7' : pts >= 3 ? '3-6' : '0-2', cond = pts >= 7 ? 'considerar_fuerte' : pts >= 3 ? 'considerar' : 'mecanica', dosis = [], dias = pts >= 7 ? 28 : pts >= 3 ? 7 : null;
    var fuentes = ['asps_vte', 'pannucci2017', 'isaps2024', 'swanson2026'];
    if (edad === 60) avisos.push(L('60 años: el formulario lo incluye en 41–60 y en 60–74; aquí suma 1 punto.', 'Age 60: the form lists it in both 41–60 and 60–74; here it scores 1 point.'));
    if (pts < 3) avisos.push(L('Deambulación temprana; la guía ACCP citada por la ISAPS usa compresión neumática con 1–2 puntos.', 'Early ambulation; the ACCP guidance cited by ISAPS uses pneumatic compression with 1–2 points.'));
    else {
      avisos.push(pts >= 7 ? L('ASPS: considerar con fuerza la HBPM extendida y reducir el riesgo antes de una cirugía electiva (menos tiempo quirúrgico, bajar de peso, suspender hormonas).', 'ASPS: strongly consider extended LMWH and lower the risk before elective surgery (less operative time, weight loss, stopping hormones).')
        : L('ASPS: considerar la opción de HBPM o heparina posoperatoria. Un metaanálisis (Pannucci 2017) solo halló beneficio con 7 puntos o más: decida caso por caso.', 'ASPS: consider the option of postoperative LMWH or heparin. A meta-analysis (Pannucci 2017) found benefit only with 7 points or more: decide case by case.'));
      avisos.push(L('En abdominoplastia, Swanson 2026 halló hematoma en 4,7 % con quimioprofilaxis y 0,6 % sin ella, sin reducción significativa de tromboembolia; con compresión neumática hubo 0,9 % de tromboembolia y sin ella 0,5 %.', 'In abdominoplasty, Swanson 2026 found haematoma in 4.7% with chemoprophylaxis and 0.6% without, with no significant reduction in thromboembolism; with pneumatic compression thromboembolism was 0.9% and without it 0.5%.'));
      avisos.push(L('Si usa ácido tranexámico en abdominoplastia: una serie (Mess 2024) informó tromboembolia en 4 de 98 casos; no prueba causalidad.', 'If using tranexamic acid in abdominoplasty: one series (Mess 2024) reported thromboembolism in 4 of 98 cases; it does not prove causality.'));
      fuentes.push('mess2024');
      if (!ag) avisos.push(L('La recomendación de la ASPS se limita a cirugía mayor con anestesia general de más de 60 min.', 'The ASPS recommendation is limited to major surgery under general anaesthesia over 60 min.'));
      if (pts > 8) { avisos.push(L('Más de 8 puntos: tromboembolia en 11,3 % a 60 días sin quimioprofilaxis (Pannucci 2011). La ISAPS aconseja evitar la cirugía.', 'Over 8 points: thromboembolism in 11.3% at 60 days without chemoprophylaxis (Pannucci 2011). ISAPS advises avoiding surgery.')); fuentes.push('pannucci2011'); }
      if (tih) avisos.push(L('Antecedente de TIH: no se muestra enoxaparina. Consulte hematología.', 'History of HIT: enoxaparin is not shown. Consult haematology.'));
      if (sang) avisos.push(L('Riesgo alto de sangrado: no se muestra dosis; compresión neumática e individualizar.', 'High bleeding risk: no dose shown; pneumatic compression and individualise.'));
      if (acl !== null && acl < 15) avisos.push(L('Aclaramiento menor de 15 mL/min: enoxaparina no recomendada (ficha técnica).', 'Clearance below 15 mL/min: enoxaparin not recommended (label).'));
      if (tih || sang || (acl !== null && acl < 15)) { cond = 'individualizar'; dias = null; }
      else {
        dosis = enoxaparina(p.imc, acl);
        dosis.forEach(function (d) { d.fuentes.forEach(function (f) { if (fuentes.indexOf(f) < 0) fuentes.push(f); }); });
        if (pts === 3 || pts === 7) avisos.push(pts === 7 ? L('Duración: la ISAPS da las 4 semanas con más de 7 puntos; con 7 justos la ASPS ya sugiere pauta extendida.', 'Duration: ISAPS gives 4 weeks for more than 7 points; at exactly 7 ASPS already suggests an extended course.') : L('Duración: la ISAPS da la semana con más de 3 puntos; con 3 justos es una extensión de esa pauta.', 'Duration: ISAPS gives one week for more than 3 points; at exactly 3 this extends that schedule.'));
        if (acl === null) avisos.push(L('Falta el aclaramiento de creatinina: confírmelo; de 15 a 29 mL/min la dosis es 20 mg al día.', 'Creatinine clearance is missing: confirm it; from 15 to 29 mL/min the dose is 20 mg daily.'));
        if (p.peso < (p.sexo === 'F' ? 45 : 57)) avisos.push(L('Bajo peso: mayor exposición y riesgo de sangrado con la dosis habitual (ficha técnica).', 'Low weight: higher exposure and bleeding risk at the usual dose (label).'));
        if (dosis.length > 1) avisos.push(L('Con IMC de 40 o más las fuentes difieren; se muestran las dos pautas y ninguna es la elegida por el código.', 'With BMI 40 or more the sources differ; both regimens are shown and the code does not choose.'));
        avisos.push(L('Inicio posoperatorio con hemostasia segura: 6–8 h o 12 h según la fuente (ISAPS). Punción neuroaxial o retiro de catéter: al menos 12 h después de la última dosis (ficha técnica).', 'Start after surgery once haemostasis is secure: 6–8 h or 12 h depending on the source (ISAPS). Neuraxial puncture or catheter removal: at least 12 h after the last dose (label).'));
      }
    }
    return { puntaje: pts, nivel: nivel, desglose: des, imc: red(p.imc, 1), conducta: cond, dosis: dosis, duracion_dias: dias, avisos: avisos, fuentes: fuentes };
  }
  function enoxaparina(imc, acl) {
    var d = function (mg, hh, f) { return { farmaco: L('Enoxaparina', 'Enoxaparin'), mg: mg, cada_h: hh, texto: mg + L(' mg SC cada ', ' mg SC every ') + hh + ' h', fuentes: f }; };
    if (acl !== null && acl < 30) return [d(20, 24, ['cima_enoxaparina'])];
    if (imc >= 40) return [d(imc >= 50 ? 60 : 40, 12, ['libro_v105']), d(30, 12, ['isaps2024'])];   // 60 mg c/12 h: sin respaldo en desenlaces clínicos
    return [d(40, 24, ['isaps2024', 'cima_enoxaparina'])];
  }
  return { setIdioma: setIdioma, volemia: volemia, constanteHb: constanteHb, liposuccion: liposuccion, perdidaPorHb: perdidaPorHb, mamaReduccion: mamaReduccion, limites: limites, caprini: caprini, factores: factores };
})();
if (typeof module !== 'undefined') module.exports = CalcPlastica;
