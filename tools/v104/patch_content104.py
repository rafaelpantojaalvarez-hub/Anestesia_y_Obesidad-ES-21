# -*- coding: utf-8 -*-
"""v104 (21-dic-2026): decisiones del autor sobre los «42 puntos» aplicadas a las TABLAS del anexo A1 (fuente: content_es.py / content_en.py).
Uso (raíz del repo): python3 -I tools/v104/patch_content104.py   (edita content_es.py y content_en.py en su sitio; falla si un texto no aparece exactamente una vez)."""
import os, sys
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'anexo_ia')
ES = [
 ('Ver anafilaxia en la tabla A1.2. Hipotensión refractaria: bolos IV pequeños de 10–20 µg tras descartar otras causas.", "Fija"',
  'Anafilaxia: tabla A1.2. Hipotensión refractaria: bolos IV de 5–20 µg o perfusión de 2–10 µg/min.", "Fija"'),
 ('"{anzca} " + V],\n   ["Dexketoprofeno"', '"{anzca} " + V + "; bolos " + E],\n   ["Dexketoprofeno"'),
 ('"5–10 mg IV, repetir según la respuesta.", "Fija", "De elección', '"5–10 mg IV, repetir según la respuesta; máximo total 50 mg.", "Fija", "De elección'),
 ('Intoxicación por betabloqueantes o antagonistas del calcio: 3–5 mg IV en 1–2 min y perfusión de 3–5 mg/h. Hipoglucemia',
  'Betabloqueantes (rescate en calcioantagonistas): 5 mg IV en 3–5 min, hasta 10 mg; perfusión de 2–5 mg/h, máx. 10. Hipoglucemia'),
 ('Produce náuseas y vómitos: proteger la vía aérea.', 'Produce náuseas y vómitos: antiemético antes del bolo; proteger la vía aérea.'),
 ('["Metoclopramida", "10 mg IV.", "Fija"', '["Metoclopramida", "10 mg IV; máximo 30 mg/día.", "Fija"'),
 ('con antelación suficiente para que actúe.", "Fija", "Profilaxis de aspiración en reflujo',
  'con antelación suficiente para que actúe. Fuera de ficha; perfusión de 20–30 min.", "Fija", "Profilaxis de aspiración en reflujo'),
 ('máximo 4 g/día (3 g/día si hay hepatopatía, alcohol o desnutrición).", "Fija"',
  'máximo 4 g/día (3 g/día con hepatopatía, alcohol, desnutrición, deshidratación, Gilbert o peso < 50 kg). Renal: aclaramiento 10–50, cada 6 h; < 10, cada 8 h.", "Fija"'),
 ('["Hidralazina", "5–10 mg IV cada 20–30 min.", "Fija", "Inicio lento y efecto prolongado; taquicardia refleja.", PV],',
  '["Hidralazina", "5–10 mg IV cada 20–30 min.", "Fija", "Inicio lento y efecto prolongado; taquicardia refleja. Preeclampsia: sin respuesta con 20–30 mg o FC > 100, cambiar de fármaco.", PV],'),
 ('["Gentamicina", "5 mg/kg IV en dosis única.", "PA", "Ajuste por peso recomendado; nefrotoxicidad.",',
  '["Gentamicina", "5 mg/kg IV en dosis única.", "PA", "Nefrotoxicidad. PA solo si el PT supera al PI en > 20 %; si no, PT.",'),
 ('["Metronidazol", "500 mg IV.", "Fija"', '["Metronidazol", "500 mg IV (o 1 g " + PV + ").", "Fija"'),
 ('"1 g IV en 10 min (o 10–15 mg/kg con tope de 1 g por dosis).", "Fija o PI"', '"1 g IV en 10 min (o 10–15 mg/kg de peso ideal con tope de 1 g por dosis).", "Fija o PI"'),
 ('   ["Aprepitant", "40 mg VO.", "Antes de la inducción", "Útil en el riesgo muy alto (sección 7.5).", PV],\n', ''),
 ('(tabla 8.2) " + L + ". La evidencia sigue dividida:', '(tabla 8.2) " + L + "; repetir a las 4 h o si el sangrado supera 1500 mL. La evidencia sigue dividida:'),
]
EN = [
 ('See anaphylaxis in table A1.2. Refractory hypotension: small IV boluses of 10–20 µg after excluding other causes.", "Fixed"',
  'Anaphylaxis: table A1.2. Refractory hypotension: IV boluses of 5–20 µg or infusion of 2–10 µg/min.", "Fixed"'),
 ('"{anzca} " + V],\n   ["Etilefrine"', '"{anzca} " + V + "; boluses " + E],\n   ["Etilefrine"'),
 ('"5–10 mg IV, repeat according to response.", "Fixed"', '"5–10 mg IV, repeat according to response; total maximum 50 mg.", "Fixed"'),
 ('Beta-blocker or calcium-channel-blocker poisoning: 3–5 mg IV over 1–2 min and infusion of 3–5 mg/h. Severe hypoglycemia',
  'Beta-blockers (rescue in calcium-channel blockers): 5 mg IV over 3–5 min, up to 10 mg; infusion 2–5 mg/h, max. 10. Severe hypoglycemia'),
 ('Causes nausea and vomiting: protect the airway.', 'Causes nausea and vomiting: antiemetic before the bolus; protect the airway.'),
 ('["Metoclopramide", "10 mg IV.", "Fixed"', '["Metoclopramide", "10 mg IV; maximum 30 mg/day.", "Fixed"'),
 ('early enough to act.", "Fixed", "Aspiration prophylaxis', 'early enough to act. Off-label; infuse over 20–30 min.", "Fixed", "Aspiration prophylaxis'),
 ('maximum 4 g/day (3 g/day with liver disease, alcohol or malnutrition).", "Fixed"',
  'maximum 4 g/day (3 g/day with liver disease, alcohol, malnutrition, dehydration, Gilbert or weight < 50 kg). Renal: clearance 10–50, every 6 h; < 10, every 8 h.", "Fixed"'),
 ('["Hydralazine", "5–10 mg IV every 20–30 min.", "Fixed", "Slow onset and prolonged effect; reflex tachycardia.", PV],',
  '["Hydralazine", "5–10 mg IV every 20–30 min.", "Fixed", "Slow onset and prolonged effect; reflex tachycardia. Preeclampsia: no response at 20–30 mg or HR > 100, switch drugs.", PV],'),
 ('["Gentamicin", "5 mg/kg IV as a single dose.", "AdjBW", "Weight adjustment recommended; nephrotoxicity.",',
  '["Gentamicin", "5 mg/kg IV as a single dose.", "AdjBW", "Nephrotoxicity. AdjBW only if TBW exceeds IBW by > 20 %; otherwise TBW.",'),
 ('["Metronidazole", "500 mg IV.", "Fixed"', '["Metronidazole", "500 mg IV (or 1 g " + PV + ").", "Fixed"'),
 ('"1 g IV over 10 min (or 10–15 mg/kg capped at 1 g per dose).", "Fixed or IBW"', '"1 g IV over 10 min (or 10–15 mg/kg of ideal body weight capped at 1 g per dose).", "Fixed or IBW"'),
 ('   ["Aprepitant", "40 mg orally.", "Before induction", "Useful at very high risk (section 7.5).", PV],\n', ''),
 ('(table 8.2) " + L + ". The evidence remains divided:', '(table 8.2) " + L + "; repeat at 4 h or if blood loss exceeds 1500 mL. The evidence remains divided:'),
]
def patch(fn, reps):
    p = os.path.join(R, fn); s = open(p, encoding='utf-8').read()
    for old, new in reps:
        n = s.count(old)
        if n != 1: sys.exit('%s: %d coincidencias para %r' % (fn, n, old[:70]))
        s = s.replace(old, new)
    open(p, 'w', encoding='utf-8').write(s); print(fn, len(reps), 'cambios')
patch('content_es.py', ES); patch('content_en.py', EN)
