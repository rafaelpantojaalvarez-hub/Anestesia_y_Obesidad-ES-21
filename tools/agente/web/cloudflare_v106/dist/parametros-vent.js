/* Parámetros ventilatorios automáticos (pedido del autor, 26-dic-2026).
 * Barra azul debajo de los pesos calculados (IMC): al tocarla calcula, con el sexo y la talla ya ingresados, los parámetros
 * ventilatorios iniciales. REGLA DEL AUTOR: se calculan SIEMPRE con el peso predicho (ideal), nunca con peso total, magro ni corregido;
 * el peso real no entra en ninguna cuenta.
 *  - Peso predicho (kg): hombre 50 + 0,91 × (talla − 152,4); mujer 45,5 + 0,91 × (talla − 152,4); talla en cm.
 *  - Volumen corriente: 6 a 8 mL/kg de peso predicho (decisión del autor).
 *  - Volumen minuto: 4 × superficie corporal (hombre) o 3,5 × superficie corporal (mujer), L/min. La superficie corporal (Mosteller)
 *    se calcula con el peso predicho y la talla (no con el peso real: en obesidad daría un volumen minuto excesivo).
 *  - Frecuencia respiratoria = volumen minuto ÷ volumen corriente.   - Flujo inspiratorio ≈ 4 × volumen minuto.
 *  - Tiempo inspiratorio 0,8–1,2 s; relación I:E de 1:2 a 1:3; PEEP 5 a 10 cmH2O.
 * Fuente de las fórmulas: SATI, Ventilación mecánica, 2.ª ed., 2010, cap. 1; Pilbeam, 6.ª ed., cap. 6 (capturas del autor). Es una guía inicial: el médico ajusta. */
(function () {
  'use strict';
  var TALLA_MIN = 120, TALLA_MAX = 230;

  function pesoPredicho(sexo, talla) { return (sexo === 'M' ? 50 : 45.5) + 0.91 * (talla - 152.4); }
  function calcular(sexo, talla) {
    var s = String(sexo || '').trim().toUpperCase().charAt(0), t = Number(talla);
    if (s !== 'M' && s !== 'F') throw new Error('sexo');
    if (!isFinite(t) || t < TALLA_MIN || t > TALLA_MAX) throw new Error('talla');
    var pbw = pesoPredicho(s, t);
    var bsa = Math.sqrt(t * pbw / 3600);                 // Mosteller con peso predicho
    var vm = (s === 'M' ? 4 : 3.5) * bsa;                 // L/min
    var vt6 = 6 * pbw, vt8 = 8 * pbw;                     // mL
    return {
      sexo: s, talla: t, pbw: pbw, bsa: bsa, vm: vm, vt6: vt6, vt8: vt8,
      fr_vt8: vm * 1000 / vt8, fr_vt6: vm * 1000 / vt6,   // la frecuencia baja con el volumen corriente más alto
      flujo: 4 * vm, ti: [0.8, 1.2], ie: ['1:2', '1:3'], peep: [5, 10]
    };
  }
  window.__AO_PARAMVENT = { calcular: calcular, pesoPredicho: pesoPredicho };

  function en() { try { return typeof LANG !== 'undefined' && LANG === 'en'; } catch (e) { return false; } }
  function esc(x) { return String(x).replace(/[&<>"]/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]; }); }
  function n1(x) { return (Math.round(x * 10) / 10).toFixed(1).replace('.', en() ? '.' : ','); }
  function n0(x) { return String(Math.round(x)); }
  function n10(x) { return String(Math.round(x / 10) * 10); }
  function d1(x) { return String(x).replace('.', en() ? '.' : ','); }

  var TXT = {
    es: { barra: '🫁 Parámetros ventilatorios automáticos', cerrar: '✕ Cerrar', t_pbw: 'Peso predicho', t_vt: 'Volumen corriente', t_vm: 'Volumen minuto', t_fr: 'Frecuencia respiratoria',
      t_flujo: 'Flujo inspiratorio', t_ti: 'Tiempo inspiratorio', t_ie: 'Relación I:E', t_peep: 'PEEP',
      nota: 'Se calcula con el peso predicho (sexo y talla); nunca con peso total, magro ni corregido. Guía inicial: el médico ajusta según la mecánica pulmonar, la gasometría y la capnografía.',
      f: 'Fórmulas: peso predicho = 50 (hombre) o 45,5 (mujer) + 0,91 × (talla − 152,4); volumen corriente 6–8 mL/kg; volumen minuto = 4 × (hombre) o 3,5 × (mujer) × superficie corporal (Mosteller con peso predicho); frecuencia = volumen minuto ÷ volumen corriente; flujo ≈ 4 × volumen minuto. Fuentes: SATI, Ventilación mecánica, 2.ª ed., 2010, cap. 1; Pilbeam, 6.ª ed., cap. 6.',
      rec_t: 'Maniobras de reclutamiento',
      rec: ['Cuándo: tras la intubación o desconexiones, o ante atelectasias o hipoxemia. No de rutina ni repetidas en todos los pacientes.', 'Cómo: aumentos escalonados de PEEP en modo controlado por presión, o insuflación sostenida.', 'Antes: paciente euvolémico y vigilar la presión arterial, porque producen hipotensión transitoria.', 'Después: bajar la PEEP de forma escalonada y elegir el nivel de mejor distensibilidad (o menor presión de conducción), sumando 1–2 cmH₂O.', 'Terminar siempre con una PEEP suficiente para mantener el pulmón abierto.'],
      rec_f: 'Fuente: libro Anestesia y obesidad, secciones 9.7.3 a 9.7.5 (ensayo PROBESE, Bluth y cols., JAMA 2019).',
      corto: 'Talla < 152,4 cm: la fórmula del peso predicho es una extrapolación. Verifique con el clínico.',
      falta: 'Ingrese primero el sexo y la talla del paciente en los datos demográficos.', pac: 'Paciente', cm: 'cm', vm_u: 'L/min', fr_u: 'resp/min', a: 'a', hombre: 'varón', mujer: 'mujer' },
    en: { barra: '🫁 Automatic ventilator parameters', cerrar: '✕ Close', t_pbw: 'Predicted body weight', t_vt: 'Tidal volume', t_vm: 'Minute ventilation', t_fr: 'Respiratory rate',
      t_flujo: 'Inspiratory flow', t_ti: 'Inspiratory time', t_ie: 'I:E ratio', t_peep: 'PEEP',
      nota: 'Calculated with predicted body weight (sex and height); never with total, lean or corrected weight. Starting guide: the physician adjusts according to lung mechanics, blood gases and capnography.',
      f: 'Formulas: predicted weight = 50 (male) or 45.5 (female) + 0.91 × (height − 152.4); tidal volume 6–8 mL/kg; minute ventilation = 4 × (male) or 3.5 × (female) × body surface area (Mosteller with predicted weight); rate = minute ventilation ÷ tidal volume; flow ≈ 4 × minute ventilation. Sources: SATI, Ventilación mecánica, 2nd ed., 2010, ch. 1; Pilbeam, 6th ed., ch. 6.',
      rec_t: 'Recruitment maneuvers',
      rec: ['When: after intubation or disconnections, or with atelectasis or hypoxemia. Not routinely, nor repeated in every patient.', 'How: stepwise PEEP increases in pressure-controlled mode, or a sustained inflation.', 'Before: euvolemic patient and monitor blood pressure, because they cause transient hypotension.', 'After: lower PEEP stepwise and choose the level with the best compliance (or lowest driving pressure), adding 1–2 cmH₂O.', 'Always finish with enough PEEP to keep the lung open.'],
      rec_f: 'Source: the book Anestesia y obesidad / Anesthesia and Obesity, sections 9.7.3 to 9.7.5 (PROBESE trial, Bluth et al., JAMA 2019).',
      corto: 'Height < 152.4 cm: the predicted-weight formula is an extrapolation. Verify clinically.',
      falta: 'First enter the patient\'s sex and height in the demographic data.', pac: 'Patient', cm: 'cm', vm_u: 'L/min', fr_u: 'breaths/min', a: 'to', hombre: 'male', mujer: 'female' }
  };
  function T(k) { return (TXT[en() ? 'en' : 'es'])[k]; }

  function fila(nombre, valor) { return '<tr><th>' + esc(nombre) + '</th><td>' + valor + '</td></tr>'; }
  function pinta(r) {
    var tp = r.talla < 152.4 ? '<div class="aviso">⚠️ ' + esc(T('corto')) + '</div>' : '';
    return '<table class="ao_pv_t">' +
      fila(T('t_pbw'), n1(r.pbw) + ' kg') +
      fila(T('t_vt'), n10(r.vt6) + ' ' + T('a') + ' ' + n10(r.vt8) + ' mL <small>(6–8 mL/kg)</small>') +
      fila(T('t_vm'), n1(r.vm) + ' ' + T('vm_u') + ' <small>(' + (r.sexo === 'M' ? '4' : d1('3.5')) + ' × ' + (Math.round(r.bsa * 100) / 100).toFixed(2).replace('.', en() ? '.' : ',') + ' m²)</small>') +
      fila(T('t_fr'), n0(r.fr_vt8) + ' ' + T('a') + ' ' + n0(r.fr_vt6) + ' ' + T('fr_u') + ' <small>(' + (en() ? 'at 8 / 6 mL/kg' : 'con 8 / 6 mL/kg') + ')</small>') +
      fila(T('t_flujo'), '≈ ' + n0(r.flujo) + ' ' + T('vm_u')) +
      fila(T('t_ti'), d1('0.8') + '–' + d1('1.2') + ' s') +
      fila(T('t_ie'), '1:2 ' + T('a') + ' 1:3') +
      fila(T('t_peep'), '5 ' + T('a') + ' 10 cmH₂O') +
      '</table>' + tp + '<p class="mut" style="margin:.5rem 0 0">' + esc(T('nota')) + '</p>' +
      '<details id="ao_pv_rec" style="margin-top:6px"><summary class="mut">' + esc(T('rec_t')) + '</summary><ul class="mut" style="margin:.4rem 0 0;padding-left:1.1rem">' + T('rec').map(function (x) { return '<li>' + esc(x) + '</li>'; }).join('') + '</ul><p class="mut" style="margin:.3rem 0 0"><small>' + esc(T('rec_f')) + '</small></p></details>' +
      '<details style="margin-top:6px"><summary class="mut">' + (en() ? 'Formulas and sources' : 'Fórmulas y fuentes') + '</summary><p class="mut" style="margin:.4rem 0 0">' + esc(T('f')) + '</p></details>';
  }

  var caja, barra, res;
  function limpiar() { if (res) { res.hidden = true; res.innerHTML = ''; } if (barra) barra.setAttribute('aria-expanded', 'false'); }
  function leer() { var s = document.getElementById('sexo'), t = document.getElementById('talla'); return { s: s ? s.value : '', t: t ? t.value : '' }; }
  function alternar() {
    if (res && !res.hidden) { limpiar(); return; }
    var d = leer(), r;
    try { r = calcular(d.s, d.t); } catch (e) { res.hidden = false; res.innerHTML = '<div class="err">' + esc(T('falta')) + '</div>'; return; }
    res.hidden = false; barra.setAttribute('aria-expanded', 'true');
    res.innerHTML = '<p class="mut" style="margin:0 0 .5rem">' + esc(T('pac')) + ': ' + esc(r.sexo === 'M' ? T('hombre') : T('mujer')) + ', ' + esc(String(r.talla).replace('.', en() ? '.' : ',')) + ' ' + T('cm') + '</p>' + pinta(r) +
      '<button type="button" class="sec" id="ao_pv_x" style="margin-top:10px">' + esc(T('cerrar')) + '</button>';
    var x = document.getElementById('ao_pv_x'); if (x) x.onclick = limpiar;
  }
  function textos() { if (barra) barra.textContent = T('barra'); }
  function sincroniza() {
    var cp = document.getElementById('cpesos');
    if (cp && cp.hidden) limpiar();
  }
  function crear() {
    var cp = document.getElementById('cpesos');
    if (!cp || document.getElementById('ao_pv')) return !!cp;
    caja = document.createElement('div'); caja.id = 'ao_pv'; caja.className = 'noprint';
    barra = document.createElement('button'); barra.type = 'button'; barra.id = 'ao_pv_btn'; barra.setAttribute('aria-expanded', 'false'); barra.onclick = alternar;
    res = document.createElement('div'); res.id = 'ao_pv_res'; res.className = 'card'; res.hidden = true; res.setAttribute('aria-live', 'polite');
    caja.appendChild(barra); caja.appendChild(res);
    cp.parentNode.insertBefore(caja, cp.nextSibling);
    var st = document.createElement('style');
    st.textContent = '#ao_pv_btn{display:block;width:100%;box-sizing:border-box;margin:10px 0 0;padding:11px 14px;border:0;border-radius:10px;background:var(--ac,#0b5cab);color:var(--on-ac,#fff);font:inherit;font-size:1.05rem;font-weight:700;line-height:1.3;text-align:center;cursor:pointer}' +
      '#ao_pv_res{margin:8px 0 64px}#ao_pv_res .ao_pv_t th{width:42%;font-size:.85rem}#ao_pv_res .ao_pv_t td{font-weight:600}#ao_pv_res small{font-weight:400;color:var(--mut,#5b6675)}';
    document.head.appendChild(st);
    textos();
    new MutationObserver(sincroniza).observe(cp, { attributes: true, attributeFilter: ['hidden'] });
    ['sexo', 'talla', 'peso', 'edad'].forEach(function (i) { var el = document.getElementById(i); if (el) { el.addEventListener('input', limpiar); el.addEventListener('change', limpiar); } });
    document.addEventListener('click', function (e) { var t = e.target; if (t && t.closest && t.closest('[data-lang],#lang,.lang')) setTimeout(function () { textos(); limpiar(); }, 60); });
    return true;
  }
  function iniciar() { if (!crear()) setTimeout(iniciar, 400); }
  if (document.readyState === 'complete') iniciar(); else window.addEventListener('load', iniciar);
})();
