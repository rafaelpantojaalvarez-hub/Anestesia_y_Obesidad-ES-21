// Puerto en JavaScript de tools/dosis/pesos.py y calculadora.py (mismas fórmulas del libro v78). Probado contra Python en test_equivalencia.py.
var RANGO_PESO = [30, 400], RANGO_TALLA = [120, 230];
var LANG = 'es';   // la página lo cambia a 'en'
function L(es, en) { return LANG === 'en' ? en : es; }
function r1(x) { return Math.floor(parseFloat((x * 10).toPrecision(12)) + 0.5) / 10; }   // mitad hacia arriba, igual que pesos.r1 en Python
function fmt1(x) { return r1(x).toFixed(1); }
function validar(sexo, peso, talla) {
  var s = String(sexo).trim().toUpperCase().charAt(0);
  if (s !== 'M' && s !== 'F') throw new Error(L('Indique el sexo (varón/mujer).', 'Select the sex (male/female).'));
  var p = Number(peso), t = Number(talla);
  if (!isFinite(p) || !isFinite(t) || String(peso).trim() === '' || String(talla).trim() === '') throw new Error(L('Peso y talla deben ser números (kg y cm).', 'Weight and height must be numbers (kg and cm).'));
  if (p < RANGO_PESO[0] || p > RANGO_PESO[1]) throw new Error(L('Peso fuera de rango plausible (', 'Weight outside the plausible range (') + RANGO_PESO[0] + '–' + RANGO_PESO[1] + L(' kg). ¿Está en kg?', ' kg). Is it in kg?'));
  if (t < RANGO_TALLA[0] || t > RANGO_TALLA[1]) throw new Error(L('Talla fuera de rango plausible (', 'Height outside the plausible range (') + RANGO_TALLA[0] + '–' + RANGO_TALLA[1] + L(' cm). ¿Está en cm?', ' cm). Is it in cm?'));
  return { s: s, p: p, t: t };
}
function descriptores(s, p, t) {
  var imc = p / Math.pow(t / 100, 2);
  var pi = (s === 'M' ? 50.0 : 45.5) + 0.91 * (t - 152.4);
  var pm = s === 'M' ? 9270.0 * p / (6680.0 + 216.0 * imc) : 9270.0 * p / (8780.0 + 244.0 * imc);
  var pa = pi + 0.4 * (p - pi);
  return { IMC: imc, PT: p, PI: pi, PM: pm, PA: pa };
}
function tablaPesos(sexo, peso, talla) {
  var v = validar(sexo, peso, talla), d = descriptores(v.s, v.p, v.t), avisos = [], i = d.IMC;
  if (v.t < 152.4) avisos.push(L('Talla < 152,4 cm: la fórmula de Devine se definió para talla mayor; el peso ideal es una extrapolación. Verifique con el clínico.', 'Height < 152.4 cm: the Devine formula was defined for taller patients; the ideal weight is an extrapolation. Verify clinically.'));
  if (d.PI >= d.PT) avisos.push(L('Peso real ≤ peso ideal: el peso ajustado no aplica (use el peso real).', 'Actual weight ≤ ideal weight: adjusted weight does not apply (use actual weight).'));
  if (i < 30) avisos.push(L('IMC < 30: el libro trata la obesidad; las reglas de peso del libro pueden no ser aplicables.', 'BMI < 30: the book addresses obesity; its weight rules may not apply.'));
  var cat = i < 18.5 ? L('bajo peso', 'underweight') : i < 25 ? L('normopeso', 'normal weight') : i < 30 ? L('sobrepeso', 'overweight') : i < 35 ? L('obesidad clase I', 'class I obesity') : i < 40 ? L('obesidad clase II', 'class II obesity') :
            i < 50 ? L('obesidad clase III', 'class III obesity') : i < 60 ? L('obesidad clase IV (IMC ≥ 50)', 'class IV obesity (BMI ≥ 50)') : L('obesidad clase V (IMC ≥ 60)', 'class V obesity (BMI ≥ 60)');
  return { s: v.s, p: v.p, t: v.t, d: d, avisos: avisos, categoria: cat };
}
var MAPA = { magro: 'PM', ideal: 'PI', total: 'PT', ajustado: 'PA' };
function descPara(lista) {
  var out = [];
  lista.forEach(function (x) {
    var base = x.split(' ')[0].replace('*', '').replace('(', '').trim().toLowerCase();
    if (MAPA[base]) out.push(MAPA[base]);
  });
  return out;
}
function g(x) { return String(parseFloat(x.toPrecision(12))); }   // equivalente a '%g' para los valores del libro
// e: entrada del libro {peso:[...], regimenes:[...]}; devuelve la lista de resultados igual que calculadora.calcular
function calcular(e, s, p, t) {
  var d = descriptores(s, p, t), out = [];
  var descs = descPara(e.peso); if (!descs.length) descs = ['PT'];
  if (e.id === '8.2/sugammadex' && d.PI >= d.PT) d.PA = d.PT;   // v102: peso corregido solo con exceso de peso; si PT <= PI se usa el peso real
  e.regimenes.forEach(function (rg) {
    var tp = rg.tipo;
    if ((tp === 'bolo' || tp === 'infusion') && rg.unidad && rg.unidad.indexOf('/kg') >= 0) {
      descs.forEach(function (dk) {
        var w = d[dk], lo = rg.min !== undefined ? rg.min : rg.valor, hi = rg.max !== undefined ? rg.max : rg.valor;
        var ua = rg.unidad.replace('/kg', '');
        var item = { regimen: rg.uso || rg.condicion || tp, tipo: tp, nota: rg.nota || '', descriptor: dk, peso_usado_kg: fmt1(w),
          dosis_libro: lo !== hi ? g(lo) + '–' + g(hi) + ' ' + rg.unidad : g(lo) + ' ' + rg.unidad,
          resultado: lo !== hi ? fmt1(lo * w) + '–' + fmt1(hi * w) + ' ' + ua : fmt1(lo * w) + ' ' + ua };
        if (rg.tope !== undefined && rg.tope !== null) {
          item.tope_libro = g(rg.tope) + ' ' + (rg.tope_unidad || '');
          if ((rg.tope_unidad || 'mg') === ua && hi * w > rg.tope) item.aviso_tope = 'el resultado supera el tope indicado por el libro';
        }
        out.push(item);
      });
    } else if (tp === 'dosis_fija') {
      var v = rg.valor !== undefined ? rg.valor : rg.min;
      out.push({ regimen: rg.condicion || 'dosis fija', tipo: tp, nota: rg.nota || '', resultado: g(v) + ' ' + rg.unidad, aplica: rg.condicion === 'peso ≥ 120 kg' ? p >= 120 : true });
    } else if (tp === 'repetir') {
      out.push({ regimen: 'repetir', tipo: tp, cada_h: rg.cada_h, resultado: 'cada ' + g(rg.cada_h) + ' h' });
    } else {
      out.push({ regimen: tp, tipo: tp, dosis_libro: rg.texto || rg.nota || '', rg: rg });
    }
  });
  return out;
}
// Dosis ingresada por el operador (fuera del libro): solo multiplica por el peso elegido. unidad: 'mg/kg', 'µg/kg/h', ...
function calcularLibre(lo, hi, unidad, w) {
  var ua = unidad.replace('/kg', '');
  return hi === null || hi === undefined || hi === lo ? fmt1(lo * w) + ' ' + ua : fmt1(lo * w) + '–' + fmt1(hi * w) + ' ' + ua;
}
// enoxaparina: devuelve las ids de todas las pautas aplicables (igual que calculadora.enoxaparina); la elección es clínica
function enoxaparinaIds(imc, peso, embarazo, ENOX) {
  var ids = [];
  if (imc < 40) ids.push('17.4/enoxaparina_imc_menor_40');
  if (imc >= 40) ids.push('17.4/enoxaparina_imc_40_o_mas');
  if (imc >= 50) ids.push('17.4/enoxaparina_imc_50_o_mas');
  if (imc >= 40 && imc <= 50) ids.push('4.2/enoxaparina_imc_40_50');
  if (imc > 50) ids.push('4.2/enoxaparina_imc_mayor_50');
  if (embarazo) {
    ['16.6/enoxaparina_menos_50', '16.6/enoxaparina_50_90', '16.6/enoxaparina_91_130', '16.6/enoxaparina_131_170', '16.6/enoxaparina_mas_170'].forEach(function (i) {
      var rg = ENOX[i].regimenes[0], lo = rg.peso_min, hi = rg.peso_max, menos = i.indexOf('menos_50') >= 0;
      if ((peso < 50 && menos) || (hi !== null && lo <= peso && peso <= hi && !menos) || (hi === null && peso > lo)) ids.push(i);
    });
  }
  return ids;
}
if (typeof module !== 'undefined') module.exports = { validar: validar, descriptores: descriptores, tablaPesos: tablaPesos, calcular: calcular, enoxaparinaIds: enoxaparinaIds, calcularLibre: calcularLibre };
