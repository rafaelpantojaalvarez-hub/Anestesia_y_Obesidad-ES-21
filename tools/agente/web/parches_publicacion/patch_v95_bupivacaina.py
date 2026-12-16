# -*- coding: utf-8 -*-
"""Libro v95 (16-dic-2026): bupivacaína epidural en obesidad (Anexo IA A1.9, tabla A1.8).
Corrige el error de la IA («15–20 mg» epidurales: es dosis de raquianestesia):
 - calculadora: categoría nueva «Anestésicos locales» con la entrada A1.8/bupivacaina_epidural (50–100 mg = 10–20 mL de 0,5 %, tope 125 mg);
 - chat: regla 4b (anestésicos locales neuroaxiales) en el prompt;
 - etiquetas v94 -> v95 y páginas del atlas A2 +1 (el anexo A1 crece 1 pág.: ES A2 287, EN A2 285).
Uso: python3 -I patch_v95_bupivacaina.py in.html out.html"""
import re, sys, json
h = open(sys.argv[1], encoding='utf-8').read()
h, n = re.subn(r'(?<![A-Za-z0-9+/])v94\b', 'v95', h)
if n < 10: raise SystemExit('pocos v94: %d' % n)

def sh(m):  # A2 y siguientes: +1 (ES desde la 286, EN desde la 284)
    lab, a, sep, b = m.group(1), int(m.group(2)), m.group(3), m.group(4)
    thr = 286 if lab.startswith('pág') else 284
    out = lab + ' ' + str(a + 1 if a >= thr else a)
    if b: out += sep + str(int(b) + 1 if int(b) >= thr else int(b))
    return out
h, k = re.subn(r'(págs?\.|pp?\.) (\d{3})(?:([–-]|\\u2013)(\d{3}))?', sh, h)

ENT = {"id": "A1.8/bupivacaina_epidural", "nombre": {"es": "Bupivacaína epidural 0,5 %", "en": "Epidural bupivacaine 0.5%"},
       "cat": "Anestésicos locales",
       "alias": ["bupivacaína", "bupivacaina", "bupivacaina epidural", "bupivacaína epidural", "bupivacaine", "epidural bupivacaine", "Bupivacaine"],
       "peso": ["fija"],
       "regimenes": [
           {"tipo": "dosis_fija", "condicion": "10 mL de bupivacaína 0,5 % (mínimo habitual; inicio prudente en obesidad: 10–15 mL fraccionados)", "valor": 50, "unidad": "mg"},
           {"tipo": "dosis_fija", "condicion": "15 mL de bupivacaína 0,5 % (inicio prudente en obesidad)", "valor": 75, "unidad": "mg"},
           {"tipo": "dosis_fija", "condicion": "20 mL de bupivacaína 0,5 % (máximo habitual: 10–20 mL = 50–100 mg)", "valor": 100, "unidad": "mg"},
           {"tipo": "dosis_fija", "condicion": "25 mL de bupivacaína 0,5 % (tope del autor)", "valor": 125, "unidad": "mg"}],
       "calc": True,
       "nota": {"es": "Se dosifica en mL y mg totales, no por kg: no escalar por el peso real; titular el volumen hasta el dermatoma objetivo. Dosis de prueba: 2–3 mL con adrenalina. Mantenimiento por catéter: 5–6 mL cada 90–120 min según el nivel y la calidad del bloqueo [E]. Para el límite de toxicidad usar peso ideal o magro, comorbilidades y dosis acumulada (libro 11.3: ≈ 2–2,5 mg/kg de peso ideal). Cambia en analgesia obstétrica, infusión continua, cirugía extensa, hepatopatía y combinación con otros anestésicos locales. Una cifra de 15–20 mg es de raquianestesia, no epidural.",
                "en": "Dosed in mL and total mg, not per kg: do not scale by actual weight; titrate the volume to the target dermatome. Test dose: 2–3 mL with epinephrine. Catheter maintenance: 5–6 mL every 90–120 min according to the level and quality of the block [E]. For the toxicity limit use ideal or lean weight, comorbidities and cumulative dose (book 11.3: ≈ 2–2.5 mg/kg of ideal weight). It changes in obstetric analgesia, continuous infusion, extensive surgery, liver disease and combination with other local anesthetics. A figure of 15–20 mg is a spinal dose, not an epidural one."},
       "nocalc": None,
       "cita": {"es": "Libro v95, Anexo IA, tabla A1.8, pág. 286", "en": "Book v95, AI Annex, table A1.8, p. 284"}}
a = '"cita": {"es": "cap. 4, 16 y 17", "en": "ch. 4, 16 and 17"}}'
if h.count(a) != 1: raise SystemExit('ancla ENOX no única (%d)' % h.count(a))
h = h.replace(a, a + ', ' + json.dumps(ENT, ensure_ascii=False))

REP = [
 ("sum_otros: ['Otros fármacos de quirófano (opioides, relajantes, reversión, adyuvantes, profilaxis, antibióticos)', 'Other operating-room drugs (opioids, neuromuscular blockers, reversal, adjuvants, prophylaxis, antibiotics)'],",
  "sum_otros: ['Otros fármacos de quirófano (opioides, relajantes, reversión, adyuvantes, profilaxis, antibióticos, anestésicos locales)', 'Other operating-room drugs (opioids, neuromuscular blockers, reversal, adjuvants, prophylaxis, antibiotics, local anesthetics)'],"),
 ("c_Antibióticos: ['Antibióticos (tratamiento)', 'Antibiotics (treatment)'],",
  "c_Antibióticos: ['Antibióticos (tratamiento)', 'Antibiotics (treatment)'], 'c_Anestésicos locales': ['Anestésicos locales', 'Local anesthetics'],"),
 ("'cada 6 h': 'every 6 h',",
  "'cada 6 h': 'every 6 h', '10 mL de bupivacaína 0,5 % (mínimo habitual; inicio prudente en obesidad: 10–15 mL fraccionados)': '10 mL of bupivacaine 0.5% (usual minimum; prudent start in obesity: 10–15 mL in fractions)', '15 mL de bupivacaína 0,5 % (inicio prudente en obesidad)': '15 mL of bupivacaine 0.5% (prudent start in obesity)', '20 mL de bupivacaína 0,5 % (máximo habitual: 10–20 mL = 50–100 mg)': '20 mL of bupivacaine 0.5% (usual maximum: 10–20 mL = 50–100 mg)', '25 mL de bupivacaína 0,5 % (tope del autor)': '25 mL of bupivacaine 0.5% (author\\'s ceiling)',"),
]
for x, y in REP:
    if h.count(x) != 1: raise SystemExit('no único (%d): %s' % (h.count(x), x[:60]))
    h = h.replace(x, y)

# regla 4b del chat (orden del autor, 16-dic-2026)
R4 = "Nunca mezcles datos externos con los del libro.\\n' +\n"
if h.count(R4) != 1: raise SystemExit('regla 4 no única (%d)' % h.count(R4))
R4B = (" '4b. ANESTÉSICOS LOCALES POR VÍA NEUROAXIAL (orden del autor, 16-dic-2026; prevalece sobre tu conocimiento general): la bupivacaína EPIDURAL se dosifica en mL y mg totales, NO por kg: bolo epidural lumbar de 10–20 mL de bupivacaína al 0,5 % (5 mg/mL) = 50–100 mg, tope 25 mL = 125 mg, titulado de preferencia por catéter, en fracciones de 3–5 mL con aspiración previa; dosis de prueba 2–3 mL con adrenalina; mantenimiento por catéter 5–6 mL cada 90–120 min. NUNCA des 15–20 mg como dosis epidural: esa cifra es del orden de la raquianestesia (vía intratecal). En obesidad no escales por el peso real: titula el volumen hasta el dermatoma objetivo; la seguridad depende de los mg totales y de la absorción sistémica, y el límite de toxicidad se calcula con peso ideal o magro y la dosis acumulada; inicio prudente de 10–15 mL (50–75 mg) fraccionados antes que 20–25 mL directos. Cita la tabla A1.8 del Anexo IA (sección A1.9). Para levobupivacaína, ropivacaína o lidocaína por vía epidural no hay dosis en el libro: responde solo en el bloque FUERA DEL LIBRO y no extrapoles los mg de la bupivacaína.\\n' +\n")
h = h.replace(R4, R4 + R4B)
open(sys.argv[2], 'w', encoding='utf-8').write(h)
print('ok v94->v95: %d etiquetas, %d páginas ajustadas (patrones %d)' % (n, 0, k))
