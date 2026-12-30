/* Formularios de las calculadoras. El cálculo lo hace el módulo calculadoras/ (global CalcPlastica); aquí no hay ninguna fórmula ni dosis.
 * Los avisos y las fuentes que devuelve el módulo se muestran siempre con el resultado. */
(function (g) {
  'use strict';
  var N = g.Nucleo, L = 'es', actual = 'liposuccion', val = {};
  function t(es, en) { return L === 'en' ? en : es; }
  var SEXO = ['sexo', 'Sexo', 'Sex', [['F', 'Mujer', 'Female'], ['M', 'Hombre', 'Male']]];
  var PESO = ['peso', 'Peso (kg)', 'Weight (kg)'], TALLA = ['talla', 'Talla (cm)', 'Height (cm)'], HB = ['hb_pre', 'Hb preoperatoria (g/dL)', 'Preoperative Hb (g/dL)'];
  function sn(id, es, en, si) { return [id, es, en, 'sn', si]; }
  function conLipo(v) { return !!v['p_liposuccion']; }
  var C = {
    liposuccion: { es: 'Sangrado en liposucción', en: 'Liposuction bleeding', campos: [SEXO, PESO, TALLA, HB, ['hb_min', 'Hb mínima aceptable (g/dL)', 'Lowest acceptable Hb (g/dL)'], ['aspirado_ml', 'Aspirado total (mL)', 'Total aspirate (mL)'],
      ['tecnica', 'Técnica', 'Technique', [['superhumeda', 'Superhúmeda', 'Superwet'], ['humeda', 'Húmeda', 'Wet'], ['tumescente', 'Tumescente', 'Tumescent'], ['seca', 'Seca', 'Dry']]], sn('abdominoplastia', 'Con abdominoplastia', 'With abdominoplasty')] },
    perdidaPorHb: { es: 'Pérdida según la Hb', en: 'Blood loss from Hb', campos: [SEXO, PESO, TALLA, HB, ['hb_post', 'Hb posoperatoria (g/dL)', 'Postoperative Hb (g/dL)']] },
    mamaReduccion: { es: 'Reducción mamaria', en: 'Breast reduction', campos: [['nn_cm', 'Horquilla a pezón (cm)', 'Notch to nipple (cm)'], ['ps_cm', 'Pezón a surco (cm)', 'Nipple to fold (cm)'], ['imc', 'IMC (kg/m²)', 'BMI (kg/m²)']] },
    limites: { es: 'Límites de seguridad', en: 'Safety limits', campos: [SEXO, PESO, TALLA, ['ambito', 'Ámbito', 'Setting', [['hospital', 'Hospital', 'Hospital'], ['consultorio', 'Consultorio', 'Office']]],
      ['procedimientos', 'Procedimientos', 'Procedures', 'varios', [['liposuccion', 'Liposucción', 'Liposuction'], ['abdominoplastia', 'Abdominoplastia', 'Abdominoplasty'], ['mama_aumento', 'Aumento mamario', 'Breast augmentation'], ['mama_reduccion', 'Reducción mamaria', 'Breast reduction'], ['contorno', 'Otro contorno corporal', 'Other body contouring']]],
      ['aspirado_ml', 'Aspirado total (mL)', 'Total aspirate (mL)', null, conLipo], sn('infiltrativa', 'Técnica infiltrativa', 'Infiltrative technique', conLipo), ['sobrenadante_ml', 'Grasa sobrenadante (mL), opcional', 'Supernatant fat (mL), optional', null, conLipo], ['superficie_pct', 'Superficie tratada (%), opcional', 'Treated surface (%), optional', null, conLipo],
      ['duracion_h', 'Duración (horas), opcional', 'Duration (hours), optional'], ['lidocaina_mg', 'Lidocaína tumescente total (mg), opcional', 'Total tumescent lidocaine (mg), optional']] },
    caprini: { es: 'Caprini y profilaxis', en: 'Caprini and prophylaxis', campos: [SEXO, ['edad', 'Edad (años)', 'Age (years)'], PESO, TALLA, ['cirugia', 'Cirugía actual', 'Current surgery', [['mayor', 'Mayor, más de 45 min', 'Major, over 45 min'], ['menor', 'Menor', 'Minor'], ['laparoscopica', 'Laparoscópica, más de 45 min', 'Laparoscopic, over 45 min'], ['artroscopica', 'Artroscópica', 'Arthroscopic'], ['ninguna', 'Ninguna', 'None']]],
      sn('ag_mas_60', 'Anestesia general de más de 60 min', 'General anesthesia over 60 min'), sn('sangrado_alto', 'Riesgo alto de sangrado', 'High bleeding risk'), ['aclaramiento', 'Aclaramiento de creatinina (mL/min), opcional', 'Creatinine clearance (mL/min), optional'], ['factores', 'Otros factores', 'Other factors', 'factores']] },
  };
  function opciones(c) { return c[3] === 'factores' ? g.CalcPlastica.factores().filter(function (f) { return !f.solo_mujer || val.sexo === 'F'; }).map(function (f) { return [f.id, f.nombre + ' (' + f.puntos + ')', f.nombre + ' (' + f.puntos + ')']; }) : c[4]; }
  function visible(c) { return typeof c[4] !== 'function' || c[4](val); }
  var PRE = { procedimientos: 'p_', factores: 'f_' };

  function campo(c) {
    if (!visible(c)) return '';
    var et = N.esc(t(c[1], c[2])), id = 'c_' + c[0], tipo = c[3];
    if (tipo === 'varios' || tipo === 'factores') return '<fieldset><legend>' + et + '</legend><div class="chks">' + opciones(c).map(function (o) { var k = PRE[c[0]] + o[0]; return '<label class="chk"><input type="checkbox" data-c="' + k + '"' + (val[k] ? ' checked' : '') + '> ' + N.esc(t(o[1], o[2])) + '</label>'; }).join('') + '</div></fieldset>';
    var ops = tipo === 'sn' ? [['si', 'Sí', 'Yes'], ['no', 'No', 'No']] : tipo;
    if (ops) return '<div><label for="' + id + '">' + et + '</label><select id="' + id + '" data-c="' + c[0] + '"><option value="">' + t('Elija', 'Choose') + '</option>' + ops.map(function (o) { return '<option value="' + o[0] + '"' + (val[c[0]] === o[0] ? ' selected' : '') + '>' + N.esc(t(o[1], o[2])) + '</option>'; }).join('') + '</select></div>';
    return '<div><label for="' + id + '">' + et + '</label><input id="' + id + '" data-c="' + c[0] + '" inputmode="decimal" autocomplete="off" value="' + N.esc(val[c[0]] || '') + '"></div>';
  }
  function entrada() {
    var o = {};
    C[actual].campos.forEach(function (c) {
      if (!visible(c)) return;
      if (PRE[c[0]]) { o[c[0]] = opciones(c).filter(function (x) { return val[PRE[c[0]] + x[0]]; }).map(function (x) { return x[0]; }); return; }
      var v = val[c[0]] || '';
      if (Array.isArray(c[3]) && !v || c[3] === 'sn' && !v) throw new Error(t(c[1], c[2]) + t(': elija una opción.', ': choose an option.'));
      if (Array.isArray(c[3]) && !c[3].some(function (x) { return x[0] === v; })) throw new Error(t(c[1], c[2]) + ': ' + c[3].map(function (x) { return x[0]; }).join(', '));
      o[c[0]] = c[3] === 'sn' ? v === 'si' : v;
    });
    return o;
  }
  function n(x) { return x === null || x === undefined ? '' : x.toLocaleString(L === 'en' ? 'en-US' : 'es-CO'); }
  /* Filas [nombre, valor, ids de fuentes, alerta] a partir de lo que devuelve el módulo. */
  function filas(r) {
    var f = [];
    if (actual === 'liposuccion') {
      var NOM = { sanchez: 'Sanchez-Peña 2026', swanson: 'Swanson 2012', asps: t('ASPS, extremo alto', 'ASPS, upper end') };
      r.estimaciones.forEach(function (e) { f.push([t('Hb estimada, ', 'Estimated Hb, ') + (NOM[e.id] || e.id) + (e.validado ? '' : t(' (no validada para este caso)', ' (not validated for this case)')), n(e.hb_post) + ' g/dL (' + t('baja ', 'drop ') + n(e.caida) + ')' + (e.sangrado_ml ? t(', sangrado ', ', blood loss ') + (e.sangrado_min_ml ? n(e.sangrado_min_ml) + t(' a ', ' to ') : '') + n(e.sangrado_ml) + ' mL' : ''), e.fuentes, e.hb_post < Number(String(val.hb_min).replace(',', '.'))]); });
      if (r.aspirado_max_ml !== null) f.push([t('Aspirado que llevaría a la Hb mínima', 'Aspirate that would reach the lowest Hb'), n(r.aspirado_max_ml) + ' mL', ['sanchez2026']]);
      f.push([t('Pérdida sanguínea permisible', 'Allowable blood loss'), n(r.perdida_permisible_ml) + ' mL', []], [t('Volemia', 'Blood volume'), n(r.volemia_ml) + ' mL', []]);
    } else if (actual === 'perdidaPorHb') f.push([t('Pérdida estimada', 'Estimated loss'), n(r.perdida_ml) + ' mL', []], [t('Caída de Hb', 'Hb drop'), n(r.caida) + ' g/dL', []], [t('Volemia', 'Blood volume'), n(r.volemia_ml) + ' mL', []]);
    else if (actual === 'mamaReduccion') [['Appel 2010', r.appel_g, 'appel2010'], ['Descamps 2008', r.descamps_g, 'descamps2008']].forEach(function (x) { f.push([t('Resección por mama, ', 'Resection per breast, ') + x[0], x[1] === null ? t('no aplicable', 'not applicable') : n(x[1]) + ' g', [x[2]]]); });
    else if (actual === 'limites') {
      r.criterios.forEach(function (c) { f.push([c.nombre, n(c.valor) + t(' de ', ' of ') + n(c.limite) + ' ' + c.unidad + ': ' + (c.supera ? t('alcanza o supera', 'reached or exceeded') : t('por debajo', 'below')), c.fuentes, c.supera]); });
      if (r.tiempo) f.push([t('Riesgo de complicaciones por duración', 'Complication odds by duration'), 'OR ' + n(r.tiempo.or), r.tiempo.fuentes]);
      if (r.combinacion.complicaciones_pct !== null) f.push([t('Complicaciones mayores publicadas', 'Published major complications'), n(r.combinacion.complicaciones_pct) + ' %', r.combinacion.fuentes]);
    } else {
      var CON = { mecanica: t('Medidas mecánicas y deambulación', 'Mechanical measures and ambulation'), considerar: t('Considerar heparina posoperatoria', 'Consider postoperative heparin'), considerar_fuerte: t('Considerar con fuerza la profilaxis extendida', 'Strongly consider extended prophylaxis'), individualizar: t('Individualizar: sin dosis automática', 'Individualize: no automatic dose') };
      f.push([t('Puntaje de Caprini', 'Caprini score'), n(r.puntaje) + ' (' + r.desglose.map(function (d) { return d.nombre + ' ' + d.puntos; }).join('; ') + ')', ['asps_vte']], [t('Conducta', 'Conduct'), CON[r.conducta] || r.conducta, ['asps_vte']]);
      r.dosis.forEach(function (d) { f.push([d.farmaco, d.texto, d.fuentes]); });
      if (r.duracion_dias) f.push([t('Duración', 'Duration'), n(r.duracion_dias) + t(' días', ' days'), ['isaps2024']]);
    }
    return f;
  }
  function pinta(caja, alChat) {
    var F = g.FUENTES_PLASTICA || {};
    caja.innerHTML = '<div class="calcs" role="group" aria-label="' + t('Calculadoras', 'Calculators') + '">' + Object.keys(C).map(function (k) { return '<button type="button" class="suave" data-k="' + k + '" aria-pressed="' + (k === actual) + '">' + t(C[k].es, C[k].en) + '</button>'; }).join('') + '</div>'
      + '<form class="calcf" novalidate><h2>' + t(C[actual].es, C[actual].en) + '</h2><div class="rej">' + C[actual].campos.map(campo).join('') + '</div><button type="submit">' + t('Calcular', 'Calculate') + '</button></form><div id="res" aria-live="polite"></div>';
    var res = caja.querySelector('#res'), form = caja.querySelector('form');
    caja.querySelectorAll('[data-k]').forEach(function (b) { b.onclick = function () { actual = b.getAttribute('data-k'); pinta(caja, alChat); caja.querySelector('[data-k="' + actual + '"]').focus(); }; });
    form.oninput = function (e) {
      var k = e.target.getAttribute('data-c'); if (!k) return;
      val[k] = e.target.type === 'checkbox' ? e.target.checked : e.target.value; res.innerHTML = '';   // un resultado viejo nunca queda junto a datos nuevos
      if (k === 'p_liposuccion' || k === 'sexo') { pinta(caja, alChat); var x = caja.querySelector('[data-c="' + k + '"]'); if (x) x.focus(); }
    };
    form.onsubmit = function (e) {
      e.preventDefault();
      var r; try { g.CalcPlastica.setIdioma(L); r = g.CalcPlastica[actual](entrada()); } catch (x) { res.innerHTML = '<p class="error" role="alert">' + N.esc(x.message) + '</p>'; return; }
      var fs = filas(r), orden = [];
      fs.forEach(function (f) { f[2].forEach(function (i) { if (orden.indexOf(i) < 0) orden.push(i); }); }); r.fuentes.forEach(function (i) { if (orden.indexOf(i) < 0) orden.push(i); });
      res.innerHTML = '<h3>' + t('Resultado', 'Result') + '</h3><dl class="fil">' + fs.map(function (f) { return '<div' + (f[3] ? ' class="alerta"' : '') + '><dt>' + N.esc(f[0]) + f[2].map(function (i) { return '<sup class="cita">' + (orden.indexOf(i) + 1) + '</sup>'; }).join('<sup class="cita">,</sup>') + '</dt><dd>' + N.esc(f[1]) + '</dd></div>'; }).join('') + '</dl>'
        + (r.avisos.length ? '<h4>' + t('Tenga en cuenta', 'Keep in mind') + '</h4><ul class="avs">' + r.avisos.map(function (a) { return '<li>' + N.esc(a) + '</li>'; }).join('') + '</ul>' : '')
        + '<p class="frase">' + t('Este cálculo no reemplaza el criterio del médico especialista.', 'This calculation does not replace the judgment of the specialist physician.') + '</p><button type="button" class="suave" id="alchat">' + t('Llevar al chat', 'Take to chat') + '</button>'
        + '<h4>' + t('Fuentes', 'Sources') + '</h4><ol class="refs">' + orden.map(function (i) { var s = F[i]; return '<li>' + (s ? N.esc(s.cita) + '. <a href="' + N.esc(s.url) + '" target="_blank" rel="noopener">' + N.esc(s.url.replace('https://doi.org/', 'DOI ')) + '</a>' : N.esc(i)) + '</li>'; }).join('') + '</ol>';
      res.querySelector('#alchat').onclick = function () { alChat(t('Resultado de la calculadora «', 'Calculator result: «') + t(C[actual].es, C[actual].en) + '»\n' + fs.map(function (f) { return '- ' + f[0] + ': ' + f[1]; }).join('\n') + '\n\n'); };
    };
  }
  /* Cálculo pedido por el chat: pasa por los mismos campos, validaciones y módulo que el formulario, y no toca lo que el usuario escribió en él. */
  function calcula(k, datos, idioma) {
    var antes = [actual, val, L]; datos = datos || {};
    try {
      if (!C[k]) throw new Error('calculadora: ' + Object.keys(C).join(', '));
      actual = k; val = {}; L = idioma;
      Object.keys(datos).forEach(function (c) {
        var v = datos[c]; if (v === null || v === undefined) return;
        if (PRE[c]) (Array.isArray(v) ? v : []).forEach(function (x) { val[PRE[c] + x] = true; });
        else val[c] = typeof v === 'boolean' ? (v ? 'si' : 'no') : String(v);
      });
      C[k].campos.forEach(function (c) {   // un procedimiento o factor desconocido no se ignora en silencio
        if (!PRE[c[0]]) return; var ids = opciones(c).map(function (x) { return x[0]; });
        (datos[c[0]] || []).forEach(function (x) { if (ids.indexOf(x) < 0) throw new Error(c[0] + ' «' + x + '»: ' + opciones(c).map(function (y) { return y[0] + ' = ' + y[1]; }).join('; ')); });
      });
      g.CalcPlastica.setIdioma(L);
      var r = g.CalcPlastica[k](entrada()), fs = filas(r), F = g.FUENTES_PLASTICA || {}, ids = [];
      fs.forEach(function (f) { f[2].forEach(function (i) { if (ids.indexOf(i) < 0) ids.push(i); }); }); r.fuentes.forEach(function (i) { if (ids.indexOf(i) < 0) ids.push(i); });
      var usados = C[k].campos.filter(visible).map(function (c) {
        var ops = PRE[c[0]] ? opciones(c) : c[3] === 'sn' ? [['si', 'Sí', 'Yes'], ['no', 'No', 'No']] : c[3], v = PRE[c[0]] ? datos[c[0]] || [] : [val[c[0]]].filter(Boolean);
        return v.length ? t(c[1], c[2]).replace(/, (opcional|optional)$/, '') + ': ' + v.map(function (x) { var o = (ops || []).filter(function (y) { return y[0] === x; })[0]; return o ? t(o[1], o[2]) : x; }).join(', ') : '';
      }).filter(Boolean);
      return { titulo: t(C[k].es, C[k].en), usados: usados, filas: fs.map(function (f) { return { nombre: f[0], valor: f[1], alerta: !!f[3] }; }), avisos: r.avisos, fuentes: ids.map(function (i) { return F[i] ? { cita: F[i].cita, url: F[i].url } : { cita: i, url: '' }; }) };
    } finally { actual = antes[0]; val = antes[1]; L = antes[2]; g.CalcPlastica.setIdioma(L); }
  }
  g.PanelCalculadoras = { calcula: calcula, pinta: function (caja, idioma, alChat) { L = idioma; if (g.CalcPlastica.setIdioma) g.CalcPlastica.setIdioma(L); pinta(caja, alChat); } };
})(window);
