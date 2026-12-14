"""Libro v91 (14-dic-2026, pedido del autor):
1) Labetalol: bolo inicial 20 mg IV (no 50 mg). La calculadora toma la fila del Anexo A1.1 desde
   anexo_a1.js (regenerado desde corpus/v91); aquí se ajusta la regla del analizador de monitor.
2) El chat usa los datos de la calculadora: en cada consulta recibe el bloque «DATOS DE LA CALCULADORA»
   (sexo, edad, peso, talla y los pesos IMC/ideal/magro/ajustado calculados por el código de la página,
   más los fármacos marcados y los de «Otros medicamentos»); una barra visible en el chat muestra esos
   datos; herramienta nueva cargar_paciente_en_calculadora para pasar a la calculadora los datos que el
   usuario escriba en el chat. Las dosis siguen saliendo SOLO de calcular_dosis / calcular_externo.
3) «v90» -> «v91» (sin tocar base64).
Uso: python3 -I patch_v91_chat_calculadora.py entrada.html salida.html"""
import re, sys

src, dst = sys.argv[1], sys.argv[2]
h = open(src, encoding='utf-8').read()
pat = re.compile(r'(?<![A-Za-z0-9+/])v90\b')
n = len(pat.findall(h))
if n < 20:
    raise SystemExit('se esperaban más de 20 «v90», hay %d' % n)
h = pat.sub('v91', h)

CSS = ("#ch_pac{margin:0 12px 6px;padding:6px 10px;border:1px dashed var(--ac);border-radius:10px;font-size:.8em;line-height:1.35;"
       "color:inherit;background:transparent;cursor:pointer}#ch_pac b{color:var(--ac)}#ch_pac.vacio{opacity:.8}\n")

JS_CTX = r'''/* v91: el chat usa los datos de la calculadora (pedido del autor, 14-dic-2026) */
function calcEstado() {
  var p = paciente(), o = { sexo: p.sexo || '', edad: p.edad || '', peso_kg: p.peso_kg || '', talla_cm: p.talla_cm || '', embarazo: p.embarazo };
  var mk = []; try { mk = DATA.drugs.filter(function (x) { return sel[x.id]; }).map(function (x) { return x.nombre[S.IDIOMA]; }); } catch (e) {}
  var ot = []; try { ot = ext.map(function (x) { return x.consultado; }); } catch (e) {}
  try { (extra || []).forEach(function (x) { if (x && x.nom) ot.push(x.nom); }); } catch (e) {}
  o.farmacos_marcados = mk; o.otros_medicamentos = ot;
  if (!o.sexo || o.peso_kg === '' || o.talla_cm === '') { o.completo = false; return o; }
  try {
    LANG = S.IDIOMA; var tp = tablaPesos(o.sexo, o.peso_kg, o.talla_cm);
    o.completo = true; o.pesos = { IMC: fmt1(tp.d.IMC), categoria: tp.categoria, peso_real_kg: fmt1(tp.d.PT), peso_ideal_kg: fmt1(tp.d.PI), peso_magro_kg: fmt1(tp.d.PM), peso_ajustado_kg: fmt1(tp.d.PA), avisos: tp.avisos };
  } catch (e) { o.completo = false; o.error = String(e && e.message || e); }
  return o;
}
function ctxCalcTxt() {
  var o = calcEstado(), en = S.IDIOMA === 'en';
  if (!o.completo) return '\n\nDATOS DE LA CALCULADORA: ' + (o.error ? 'datos no válidos (' + o.error + ').' : 'el operador aún no ha ingresado sexo, peso y talla.') +
    ' Si la pregunta necesita dosis o pesos, pide esos datos o, si el usuario los escribe en el chat, cárgalos con cargar_paciente_en_calculadora.';
  var w = o.pesos;
  return '\n\nDATOS DE LA CALCULADORA (ingresados por el operador en esta página y calculados por su código; úsalos SIN volver a pedirlos): sexo ' + o.sexo +
    (o.edad !== '' ? ', edad ' + o.edad + ' años' : ', edad no ingresada') + ', peso real ' + w.peso_real_kg + ' kg, talla ' + o.talla_cm + ' cm' + (o.embarazo ? ', embarazo' : '') +
    '. IMC ' + w.IMC + ' (' + w.categoria + '); peso ideal ' + w.peso_ideal_kg + ' kg; peso magro ' + w.peso_magro_kg + ' kg; peso ajustado ' + w.peso_ajustado_kg + ' kg.' +
    (w.avisos && w.avisos.length ? ' Avisos: ' + w.avisos.join(' · ') + '.' : '') +
    (o.farmacos_marcados.length ? ' Fármacos marcados en la calculadora: ' + o.farmacos_marcados.join(', ') + '.' : '') +
    (o.otros_medicamentos.length ? ' Otros medicamentos consultados: ' + o.otros_medicamentos.join(', ') + '.' : '') +
    ' Toda dosis numérica sale de calcular_dosis (libro) o calcular_externo (fuera del libro) con estos datos; nunca hagas la cuenta tú.';
}
function pintaPac() {
  var b = $('ch_pac'); if (!b) return; var o = calcEstado(), en = S.IDIOMA === 'en';
  if (!o.completo) { b.className = 'vacio'; b.innerHTML = '🧮 ' + (en ? 'No patient data in the calculator yet: enter sex, weight and height, or type them here and the chat will load them.' : 'Aún no hay datos del paciente en la calculadora: ingrese sexo, peso y talla, o escríbalos aquí y el chat los cargará.'); return; }
  var w = o.pesos, sx = o.sexo === 'M' ? (en ? 'Male' : 'Varón') : (en ? 'Female' : 'Mujer');
  b.className = ''; b.innerHTML = '🧮 <b>' + (en ? 'Calculator patient' : 'Paciente de la calculadora') + ':</b> ' + sx + (o.edad !== '' ? ' · ' + esc(o.edad) + (en ? ' y' : ' a') : '') + ' · ' + w.peso_real_kg + ' kg · ' + esc(o.talla_cm) + ' cm · ' + (en ? 'BMI ' : 'IMC ') + w.IMC +
    '<br>' + (en ? 'IBW ' : 'PI ') + w.peso_ideal_kg + ' · ' + (en ? 'LBW ' : 'PM ') + w.peso_magro_kg + ' · ' + (en ? 'AdjBW ' : 'PA ') + w.peso_ajustado_kg + ' kg' +
    (o.farmacos_marcados.length ? '<br>' + (en ? 'Selected: ' : 'Marcados: ') + esc(o.farmacos_marcados.join(', ')) : '') +
    '<br><small>' + (en ? 'The chat uses these data; doses are computed by the calculator code.' : 'El chat usa estos datos; las dosis las calcula el código de la calculadora.') + '</small>';
}
function tool_cargar(inp) {
  var m = { sexo: 'sexo', edad: 'edad', peso_kg: 'peso', talla_cm: 'talla' }, puesto = [];
  Object.keys(m).forEach(function (k) {
    var v = inp[k]; if (v === undefined || v === null || v === '') return; var el = $(m[k]); if (!el) return;
    if (k === 'sexo') { v = String(v).toUpperCase().charAt(0) === 'F' ? 'F' : 'M'; }
    el.value = String(v); el.dispatchEvent(new Event('input', { bubbles: true })); el.dispatchEvent(new Event('change', { bubbles: true })); puesto.push(k);
  });
  if (inp.embarazo !== undefined && $('emb')) { $('emb').checked = !!inp.embarazo; $('emb').dispatchEvent(new Event('change', { bubbles: true })); }
  pintaPac(); var o = calcEstado();
  return { cargado_en_la_calculadora: puesto, estado: o, nota: o.completo ? 'Datos cargados y pesos calculados por la calculadora; dígaselo al usuario.' : 'Faltan datos o no son válidos: pídalos.' };
}
setTimeout(function () {
  var f = $('ch_f'); if (f && !$('ch_pac')) { var d = document.createElement('div'); d.id = 'ch_pac'; d.setAttribute('role', 'button'); d.tabIndex = 0; f.parentNode.insertBefore(d, $('ch_adj') || f); d.onclick = function () { var x = $('peso'); if (x) { x.scrollIntoView({ block: 'center', behavior: 'smooth' }); try { x.focus({ preventScroll: true }); } catch (e) {} } }; }
  ['sexo', 'edad', 'peso', 'talla', 'emb'].forEach(function (i) { var el = $(i); if (el) { el.addEventListener('input', pintaPac); el.addEventListener('change', pintaPac); } });
  document.addEventListener('click', function () { setTimeout(pintaPac, 0); }, true);
  pintaPac();
}, 0);
'''

TOOL = ("  { name: 'cargar_paciente_en_calculadora', description: 'Escribe en la calculadora de esta página los datos del paciente que el usuario dio en el chat (sexo M/F, edad, peso kg, talla cm, embarazo) y devuelve los pesos que calcula su código. Úsala cuando el usuario escriba esos datos en el chat y la calculadora esté vacía o tenga otros; si ya tenía otros datos, dilo al usuario.',\n"
        "    inputSchema: { type: 'object', properties: { sexo: { type: 'string', enum: ['M', 'F'] }, edad: { type: 'number' }, peso_kg: { type: 'number' }, talla_cm: { type: 'number' }, embarazo: { type: 'boolean' } } }, execute: function (i) { return tool_cargar(i); } },\n")

REGLA3_A = "llama primero a leer_paciente, que trae los datos ya ingresados en la calculadora; si faltan, pídelos)"
REGLA3_B = ("usa los DATOS DE LA CALCULADORA que llegan en este mensaje, o llama a leer_paciente; si faltan y el usuario los escribe en el chat, cárgalos con cargar_paciente_en_calculadora; si no, pídelos). "
            "Cuando haya datos en la calculadora, empieza la parte de dosis con «Paciente de la calculadora: …» (sexo, edad, peso, talla, IMC y pesos) y aclara qué peso usa cada dosis. "
            "Nunca hagas aritmética de dosis ni conviertas mg/kg a mg tú: el número sale siempre de calcular_dosis o calcular_externo (o de la fila del Anexo tal cual)")

REP = [
 ("labetalol en bolos de 5–20 mg IV (libro A1.1)", "labetalol 20 mg IV en bolo inicial lento (2 min), titulable con bolos menores de 5–20 mg (libro A1.1; AHA/ACC 2025: máx. 20 mg por dosis)"),
 ("labetalol 5–20 mg IV boluses (book A1.1)", "labetalol 20 mg IV as a slow initial bolus (2 min), titratable with smaller 5–20 mg boluses (book A1.1; AHA/ACC 2025: max 20 mg per dose)"),
 (REGLA3_A, REGLA3_B),
 ("+ '.\\n\\n(A continuación, la conversación.)'", "+ '.' + ctxCalcTxt() + '\\n\\n(A continuación, la conversación.)'"),
 ("var TOOLS = [\n", JS_CTX + "var TOOLS = [\n" + TOOL),
 ("</style>\n<button id=\"ch_tog\"", CSS + "</style>\n<button id=\"ch_tog\""),
]
for a, b in REP:
    if h.count(a) != 1:
        raise SystemExit('no encontrado (%d): %s' % (h.count(a), a[:80]))
    h = h.replace(a, b)
open(dst, 'w', encoding='utf-8').write(h)
print('reemplazos v90 -> v91:', n, '; cambios:', len(REP))
