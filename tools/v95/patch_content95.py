# -*- coding: utf-8 -*-
"""v95 (16-dic-2026): añade al Anexo IA la sección A1.9 «Bupivacaína epidural en la obesidad» (tabla A1.8), ES y EN.
Corrige el error de la IA que daba 15–20 mg como dosis epidural (esa cifra es del orden de la raquianestesia).
Decisiones del autor (16-dic-2026): 50–100 mg habituales (10–20 mL de 0,5 %), tope 125 mg (25 mL).
Uso: python3 -I tools/v95/patch_content95.py   (idempotente)"""
import os
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'anexo_ia')

REF_ES = ''' 'bupi': ("U.S. Food and Drug Administration (DailyMed)", "Bupivacaine hydrochloride injection, prescribing information (set id ffecf450-1f01-4721-8e10-251385852612). dailymed.nlm.nih.gov. Consultada el 16 de diciembre de 2026"),
'''
REF_EN = '''REFS['bupi'] = ("U.S. Food and Drug Administration (DailyMed)", "Bupivacaine hydrochloride injection, prescribing information (set id ffecf450-1f01-4721-8e10-251385852612). dailymed.nlm.nih.gov. Accessed 16 December 2026")
'''

SEC_ES = ''' ('h2', "A1.9.", "Bupivacaína epidural en la obesidad"),
 ('p', "La bupivacaína por vía epidural se dosifica en mililitros y en miligramos totales mucho mayores que los de la raquianestesia. Una cifra de 15–20 mg corresponde al orden de la vía espinal (intratecal) y no debe usarse como dosis epidural " + E + "; la solución epidural, además, no es para uso intratecal {bupi} " + V + ". En el adulto con obesidad el volumen no se aumenta por el peso: depende del nivel y del objetivo del bloqueo, mientras que la seguridad depende de los miligramos totales y de la absorción sistémica " + E + "."),
 ('tab', 'A1.8', "Bupivacaína al 0,5 % (5 mg/mL; 0,25 % = 2,5 mg/mL) por vía epidural lumbar en el adulto con obesidad. Convertir siempre los mL a mg y sumar la dosis acumulada. Equivalencias: 10 mL = 50 mg; 15 mL = 75 mg; 20 mL = 100 mg; 25 mL = 125 mg.",
  [["Fármaco y situación", "Dosis orientativa", "Comentario", "Fuente"],
   ["Bupivacaína epidural: bolo de referencia", "10–20 mL de 0,5 % = 50–100 mg; máximo 25 mL = 125 mg.", "La ficha indica 50–100 mg; el tope de 125 mg es decisión del autor " + E + ". Preferir el bolo titulado por catéter.", "Ficha {bupi} " + V + "; tope " + E],
   ["Bupivacaína epidural: forma de administrar", "Fracciones de 3–5 mL, aspirando antes de cada una y con tiempo entre ellas para detectar una inyección intravascular o intratecal.", "Equipo de reanimación a mano; formulación sin conservantes.", "Ficha {bupi} " + V + "; sin conservantes " + E],
   ["Bupivacaína epidural: dosis de prueba", "2–3 mL con adrenalina.", "Ficha: 3 mL de 0,5 % con adrenalina 1:200 000.", "Ficha {bupi} " + V + "; 2 mL " + E],
   ["Bupivacaína epidural: mantenimiento por catéter", "5–6 mL cada 90–120 min, según el nivel y la calidad del bloqueo.", "No figura en la ficha. Cada reinyección suma a la dosis acumulada.", "Autor " + E],
   ["Bupivacaína epidural en obesidad: volumen", "Titular hasta el dermatoma objetivo; no escalar por el peso real.", "El exceso de grasa no justifica subir la dosis.", E],
   ["Bupivacaína epidural en obesidad: límite de toxicidad", "Calcular el tope con el peso ideal o magro, las comorbilidades y la dosis acumulada.", "El libro da ≈ 2–2,5 mg/kg de peso ideal para la bupivacaína (sección 11.3).", "Libro 11.3 " + L + "; " + E],
   ["Bupivacaína epidural en obesidad: inicio prudente", "Sin otros factores de riesgo: 10–15 mL (50–75 mg) fraccionados, mejor que 20–25 mL directos; ajustar al nivel y a la respuesta.", "El volumen final se decide por el nivel requerido.", E],
   ["Bupivacaína epidural: cuándo cambia la dosis", "Analgesia obstétrica, infusión continua, cirugía extensa, hepatopatía, cardiopatía, edad avanzada, embarazo o combinación con otros anestésicos locales: reducir y vigilar más.", "Obstetricia: la ficha admite solo 0,5 % y 0,25 %, en fracciones de 3–5 mL sin pasar de 50–100 mg por intervalo.", "Ficha {bupi} " + V + "; resto " + E],
  ], [70, 124, 124, 82]),

'''
SEC_EN = ''' ('h2', "A1.9.", "Epidural bupivacaine in obesity"),
 ('p', "Epidural bupivacaine is dosed in milliliters and in total milligrams much larger than those of spinal anesthesia. A figure of 15–20 mg is of the order of the spinal (intrathecal) route and must not be used as an epidural dose " + E + "; the epidural solution, moreover, is not for intrathecal use {bupi} " + V + ". In the adult with obesity the volume is not increased for weight: it depends on the level and goal of the block, whereas safety depends on the total milligrams and on systemic absorption " + E + "."),
 ('tab', 'A1.8', "Bupivacaine 0.5% (5 mg/mL; 0.25% = 2.5 mg/mL) by the lumbar epidural route in the adult with obesity. Always convert mL to mg and add up the cumulative dose. Equivalents: 10 mL = 50 mg; 15 mL = 75 mg; 20 mL = 100 mg; 25 mL = 125 mg.",
  [["Drug and setting", "Suggested dose", "Comment", "Source"],
   ["Epidural bupivacaine: reference bolus", "10–20 mL of 0.5% = 50–100 mg; maximum 25 mL = 125 mg.", "The label gives 50–100 mg; the 125 mg ceiling is the author's decision " + E + ". Prefer a titrated bolus through the catheter.", "Label {bupi} " + V + "; ceiling " + E],
   ["Epidural bupivacaine: how to give it", "Fractions of 3–5 mL, aspirating before each and allowing time between them to detect intravascular or intrathecal injection.", "Resuscitation equipment at hand; preservative-free formulation.", "Label {bupi} " + V + "; preservative-free " + E],
   ["Epidural bupivacaine: test dose", "2–3 mL with epinephrine.", "Label: 3 mL of 0.5% with epinephrine 1:200,000.", "Label {bupi} " + V + "; 2 mL " + E],
   ["Epidural bupivacaine: catheter maintenance", "5–6 mL every 90–120 min, according to the level and quality of the block.", "Not in the label. Every reinjection adds to the cumulative dose.", "Author " + E],
   ["Epidural bupivacaine in obesity: volume", "Titrate to the target dermatome; do not scale by actual weight.", "Excess fat does not justify raising the dose.", E],
   ["Epidural bupivacaine in obesity: toxicity limit", "Calculate the ceiling with ideal or lean weight, comorbidities and the cumulative dose.", "The book gives ≈ 2–2.5 mg/kg of ideal weight for bupivacaine (section 11.3).", "Book 11.3 " + L + "; " + E],
   ["Epidural bupivacaine in obesity: prudent start", "With no other risk factors: 10–15 mL (50–75 mg) in fractions, rather than 20–25 mL at once; adjust to the level and the response.", "The final volume is set by the level required.", E],
   ["Epidural bupivacaine: when the dose changes", "Obstetric analgesia, continuous infusion, extensive surgery, liver disease, heart disease, advanced age, pregnancy or combination with other local anesthetics: reduce and monitor more closely.", "Obstetrics: the label allows only 0.5% and 0.25%, in fractions of 3–5 mL not exceeding 50–100 mg per interval.", "Label {bupi} " + V + "; rest " + E],
  ], [70, 124, 124, 82]),

'''
KEY_ES = '   "La bupivacaína epidural se dosifica en mL y mg totales (50–100 mg habituales, tope de 125 mg), titulada al dermatoma; 15–20 mg es dosis de raquianestesia, no epidural.",\n'
KEY_EN = '   "Epidural bupivacaine is dosed in mL and total mg (50–100 mg usual, 125 mg ceiling), titrated to the dermatome; 15–20 mg is a spinal dose, not an epidural one.",\n'

def patch(fn, sec, key, ref_after, ref_txt, marker):
    p = os.path.join(R, fn); s = open(p, encoding='utf-8').read()
    if "'A1.8', \"Bupivacaína al 0,5" in s or "'A1.8', \"Bupivacaine 0.5%" in s:
        print(fn, 'ya aplicado'); return
    # la sección va después de A1.8 (antibióticos), justo antes de los puntos clave de A1
    i = s.index(marker, s.index("'A1.7', \""))
    s = s[:i] + sec + s[i:]
    k = s.index("('keys', [", s.index(sec) + len(sec))
    e = s.index(' ]),', k)
    s = s[:e] + key + s[e:]
    a = s.index(ref_after); a = s.index('\n', a) + 1
    s = s[:a] + ref_txt + s[a:]
    open(p, 'w', encoding='utf-8').write(s); print(fn, 'ok')

patch('content_es.py', SEC_ES, KEY_ES, " 'unas':", REF_ES, " ('keys', [")
patch('content_en.py', SEC_EN, KEY_EN, "REFS['unas']", REF_EN, " ('keys', [")
