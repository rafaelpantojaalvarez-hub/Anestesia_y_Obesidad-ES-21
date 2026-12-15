"""Libro v93 (15-dic-2026, decisiones del autor): etiqueta v92 -> v93 y ajustes de la calculadora:
propofol inducción 2–3 mg/kg PM; midazolam en bolos titulados (máx. 3 mg); remimazolam con tope orientativo de 12 mg/min;
peso ideal y ajustado nunca por encima del peso real (PT ≤ PI); aviso de extrapolación (PT > 216 kg o IMC > 70).
Uso: python3 -I patch_v93_dosis.py in.html out.html"""
import re, sys
h = open(sys.argv[1], encoding='utf-8').read()
h, n = re.subn(r'(?<![A-Za-z0-9+/])v92\b', 'v93', h)
if n < 10: raise SystemExit('pocos v92: %d' % n)
REP = [
 ('"regimenes": [{"tipo": "bolo", "min": 1, "max": 2, "unidad": "mg/kg"}], "calc": true, "nota": {"es": "Titular lentamente; hipotensión frecuente"',
  '"regimenes": [{"tipo": "bolo", "min": 2, "max": 3, "unidad": "mg/kg"}], "calc": true, "nota": {"es": "Titular lentamente; hipotensión frecuente"'),
 ('"bolo": {"es": "0,5–2 mg en total, titulado", "en": "0.5–2 mg total, titrated"}',
  '"bolo": {"es": "Bolos de 0,5–1 mg cada 3 min según la respuesta; máximo 3 mg en total. Tener siempre a mano el equipo de vía aérea y una fuente de oxígeno o la máquina de anestesia preparada", "en": "Boluses of 0.5–1 mg every 3 min according to response; maximum 3 mg in total. Always keep airway equipment and an oxygen source or a prepared anesthesia machine at hand"}'),
 ('"bolo": {"es": "Infusión de 12 mg/kg/h hasta la pérdida de conciencia (media 0,47 mg/kg)", "en": "Infusion of 12 mg/kg/h until loss of consciousness (mean 0.47 mg/kg)"}',
  '"bolo": {"es": "Infusión de 12 mg/kg/h de peso magro hasta la pérdida de conciencia (media 0,47 mg/kg; Ni 2026, PMID 42225960); tope orientativo de 12 mg/min", "en": "Infusion of 12 mg/kg/h of lean weight until loss of consciousness (mean 0.47 mg/kg; Ni 2026, PMID 42225960); suggested cap of 12 mg/min"}'),
 ("  var pi = (s === 'M' ? 50.0 : 45.5) + 0.91 * (t - 152.4);\n",
  "  var pi = (s === 'M' ? 50.0 : 45.5) + 0.91 * (t - 152.4);\n  if (pi > p) pi = p;   // v93: el peso ideal (y el ajustado) nunca superan el peso real\n"),
 ("  if (i < 30) avisos.push(L('IMC < 30:",
  "  if (v.p > 216 || i > 70) avisos.push(L('Extrapolación: el peso magro (Janmahasatian) se validó con 40,7–216,5 kg e IMC 17,1–69,9; por encima de ese rango las dosis por peso son una extrapolación. Confirme con el clínico y use tope.', 'Extrapolation: lean weight (Janmahasatian) was validated for 40.7–216.5 kg and BMI 17.1–69.9; above that range weight-based doses are an extrapolation. Confirm clinically and apply a cap.'));\n  if (i < 30) avisos.push(L('IMC < 30:"),
]
for a, b in REP:
    if h.count(a) != 1: raise SystemExit('no único (%d): %s' % (h.count(a), a[:70]))
    h = h.replace(a, b)
open(sys.argv[2], 'w', encoding='utf-8').write(h)
print('v92->v93:', n, 'reemplazos:', len(REP))
