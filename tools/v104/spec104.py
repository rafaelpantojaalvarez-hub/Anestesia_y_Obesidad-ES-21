# -*- coding: utf-8 -*-
"""Especificaciones del cuerpo v104: lista de (args, kwargs) por idioma (ver S() en fix_body104.py)."""
ES = []
EN = []
def add(L, *a, **k): L.append((a, k))

# ---- tabla 8.2 (ES pdf 163 / EN pdf 162) ----
# remifentanilo: peso ideal (decisión 4)
add(ES, 163, 'tj', [('0,05–0,25 µg/kg/min Magro', 180.3, 407.0)], '0,05–0,25 µg/kg/min', [(180.3, 105, 407.0)])
add(ES, 163, 'tj', [], 'Ideal', [(289.9, 60, 407.0)])
add(EN, 162, 'tj', [('0.05–0.25 µg/kg/min Lean', 180.3, 371.1)], '0.05–0.25 µg/kg/min', [(180.3, 105, 371.1)])
add(EN, 162, 'tj', [], 'Ideal', [(289.9, 60, 371.1)])
# neostigmina: peso ajustado (decisión 7)
add(ES, 163, 'tj', [('Ideal o', 289.9, 339.7), ('ajustado', 289.9, 327.1)], 'Ajustado', [(289.9, 60, 339.7)])
add(EN, 162, 'tj', [('Ideal or', 289.9, 303.8), ('adjusted', 289.9, 291.3)], 'Adjusted', [(289.9, 60, 303.8)])
# cefazolina: repetir a las 4 h o si el sangrado supera 1500 mL (decisión 20)
add(ES, 163, 'tj', [('Dosis fija Repetir cada 4 h', 289.9, 236.3)], 'Dosis fija', [(289.9, 60, 236.3)])
add(ES, 163, 'tj', [], 'Repetir cada 4 h o si el sangrado supera 1500 mL', [(359.7, 150, 236.3), (359.7, 150, 223.7)])
add(EN, 162, 'tj', [('Fixed dose Repeat every 4 h', 289.9, 200.4)], 'Fixed dose', [(289.9, 60, 200.4)])
add(EN, 162, 'tj', [], 'Repeat every 4 h or if blood loss exceeds 1,500 mL', [(359.7, 150, 200.4), (359.7, 150, 187.8)])
# rocuronio: aviso sobre el peso ideal en secuencia rápida (decisión 6)
add(ES, 163, 'tj', [('Algunos autores usan el peso', 359.7, 500.9), ('magro para la secuencia rápida', 359.7, 488.3)],
    'Algunos autores usan el peso magro para la secuencia rápida; la ventaja del peso ideal frente al total no está demostrada',
    [(359.7, 150, 500.9), (359.7, 150, 488.3), (359.7, 150, 475.8)])
add(EN, 162, 'tj', [('Some authors use lean weight for', 359.7, 465.0), ('rapid-sequence induction', 359.7, 452.5)],
    'Some authors use lean weight for rapid-sequence induction; the advantage of ideal over total weight is not proven',
    [(359.7, 150, 465.0), (359.7, 150, 452.5), (359.7, 150, 439.9)])

# ---- tabla 14.2 (ES pdf 216 / EN pdf 215) y párrafo remifentanilo (ES 215 / EN 214) ----
# propofol inducción: 100–150 mg/kg/h de peso magro, parar al perder la conciencia (decisión 1; el 150 no está verificado)
add(ES, 216, 'tj', [('o infusión de 100', 216.8, 684.4), ('mg/kg/h hasta la', 216.8, 671.9), ('pérdida de', 216.8, 659.3), ('conciencia', 216.8, 646.8)],
    'o infusión de 100–150 mg/kg/h hasta la pérdida de conciencia', [(216.8, 100, 684.4), (216.8, 100, 671.9), (216.8, 100, 659.3), (216.8, 100, 646.8)], size=10.0)
add(ES, 216, 'tj', [('–', 322.3, 697.0)], 'Detener al perder la conciencia; el límite de 150 mg/kg/h no está verificado',
    [(322.3, 150, 697.0), (322.3, 150, 684.4), (322.3, 150, 671.9)])
add(EN, 215, 'tj', [('or infusion of 100', 216.8, 684.4), ('mg/kg/h until loss', 216.8, 671.9), ('of consciousness', 216.8, 659.3)],
    'or infusion of 100–150 mg/kg/h until loss of consciousness', [(216.8, 100, 684.4), (216.8, 100, 671.9), (216.8, 100, 659.3), (216.8, 100, 646.8)], size=10.0)
add(EN, 215, 'tj', [('–', 322.3, 697.0)], 'Stop at loss of consciousness; the 150 mg/kg/h upper limit has not been verified',
    [(322.3, 150, 697.0), (322.3, 150, 684.4), (322.3, 150, 671.9)])
# remifentanilo: peso ideal; TCI 3–8 ng/mL (decisiones 4 y 5)
add(ES, 216, 'tj', [('Remifentanilo Ideal o', 76.7, 582.0), ('magro', 155.2, 569.5),
                    ('Opcional 0,5-1 µg/kg 0,08-0,25 µg/kg/min; Cp/Ce 2-6', 216.8, 582.0), ('ng/mL', 322.3, 569.5)],
    'Remifentanilo', [(76.7, 78, 582.0)])
add(ES, 216, 'tj', [], 'Ideal', [(155.2, 55, 582.0)])
add(ES, 216, 'tj', [], 'Opcional 0,5–1 µg/kg', [(216.8, 100, 582.0), (216.8, 100, 569.5)])
add(ES, 216, 'tj', [], '0,08–0,25 µg/kg/min; TCI Cp/Ce 3–8 ng/mL', [(322.3, 150, 582.0), (322.3, 150, 569.5)])
add(EN, 215, 'tj', [('Remifentanil Ideal or', 76.7, 594.6), ('lean', 155.2, 582.0),
                    ('Optional 0.5-1 µg/kg 0.08-0.25 µg/kg/min; Cp/Ce 2-6', 216.8, 594.6), ('ng/mL', 322.3, 582.0)],
    'Remifentanil', [(76.7, 78, 594.6)])
add(EN, 215, 'tj', [], 'Ideal', [(155.2, 55, 594.6)])
add(EN, 215, 'tj', [], 'Optional 0.5–1 µg/kg', [(216.8, 100, 594.6), (216.8, 100, 582.0)])
add(EN, 215, 'tj', [], '0.08–0.25 µg/kg/min; TCI Cp/Ce 3–8 ng/mL', [(322.3, 150, 594.6), (322.3, 150, 582.0)])
add(ES, 215, 'tj', [('Remifentanilo: peso ideal o peso magro. Dosificarlo por peso total produce concentraciones', 102.0, 378.2),
                    ('excesivas. En el estudio de lazo cerrado, los pacientes con obesidad recibieron la mitad', 102.0, 364.0),
                    ('de remifentanilo por kilogramo de peso total que los delgados [8].', 101.9, 349.8)],
    'Remifentanilo: peso ideal. Dosificarlo por peso total produce concentraciones excesivas. En el estudio de lazo cerrado, los pacientes con obesidad recibieron la mitad de remifentanilo por kilogramo de peso total que los delgados [8].',
    [(102.0, 409, 378.2), (102.0, 409, 364.0), (102.0, 409, 349.8)], size=10.9, minsize=10.0, justify=True)
add(EN, 214, 'tj', [('Remifentanil: ideal or lean body weight. Dosing it by total weight produces excessive', 102.0, 460.1),
                    ('concentrations. In the closed-loop study, patients with obesity received half as much', 102.0, 445.9),
                    ('remifentanil per kilogram of total weight as lean patients [8].', 102.0, 431.7)],
    'Remifentanil: ideal body weight. Dosing it by total weight produces excessive concentrations. In the closed-loop study, patients with obesity received half as much remifentanil per kilogram of total weight as lean patients [8].',
    [(102.0, 417, 460.1), (102.0, 417, 445.9), (102.0, 417, 431.7)], size=10.9, minsize=10.0, justify=True)

# ---- aprepitant fuera del libro (decisión 35): cap. 3 (pdf 40) y §7.5 (ES 149 / EN 147) ----
add(ES, 40, 'tj', [('dexametasona, antagonista 5-HT3 y, en muchos protocolos, un antagonista NK1 (aprepitant);', 96.5, 162.2),
                   ('considerar anestesia total intravenosa con propofol.', 96.6, 149.6)],
    'dexametasona, antagonista 5-HT3 y, en muchos protocolos, un tercer antiemético; considerar anestesia total intravenosa con propofol.',
    [(96.5, 414.5, 162.2), (96.6, 414.4, 149.6)], size=10.9091, minsize=10.0, justify=True)
add(EN, 40, 'tj', [('prophylaxis: dexamethasone, a 5-HT3 antagonist and, in many protocols, an NK1 antagonist', 96.6, 108.0),
                   ('(aprepitant); consider total intravenous anesthesia with propofol.', 96.2, 95.4)],
    'prophylaxis: dexamethasone, a 5-HT3 antagonist and, in many protocols, a third antiemetic; consider total intravenous anesthesia with propofol.',
    [(96.6, 414.4, 108.0), (96.2, 414.8, 95.4)], size=10.9091, minsize=10.0, justify=True)
add(ES, 149, 'Tj', [('ondansetrón 8 mg antes de la inducción), y tres o cuatro intervenciones cuando hay', 95.0, 618.06),
                    ('tres o más factores de riesgo, como añadir aprepitant o droperidol, o usar anestesia', 95.0, 603.83),
                    ('total intravenosa con propofol [19].', 95.0, 589.60)],
    'ondansetrón 8 mg antes de la inducción), y tres o cuatro intervenciones cuando hay tres o más factores de riesgo, como añadir droperidol o usar anestesia total intravenosa con propofol [19].',
    [(95.0, 416.0, 618.06), (95.0, 416.0, 603.83), (95.0, 416.0, 589.60)], size=10.9091, minsize=10.0, justify=True)
add(EN, 147, 'Tj', [('risk (for example, dexamethasone 4–8 mg at the start and ondansetron 8 mg before', 99.7, 159.0),
                    ('induction), and three to four interventions when there are three or more risk factors,', 99.7, 145.4),
                    ('such as adding aprepitant or droperidol, or using total intravenous anesthesia with', 99.7, 131.9),
                    ('propofol [19].', 99.7, 118.3)],
    'risk (for example, dexamethasone 4–8 mg at the start and ondansetron 8 mg before induction), and three to four interventions when there are three or more risk factors, such as adding droperidol or using total intravenous anesthesia with propofol [19].',
    [(99.7, 419.3, y) for y in (159.0, 145.4, 131.9, 118.3)], size=10.9091, minsize=10.0, justify=True)

# ---- 7.2.6: omeprazol fuera de ficha y metoclopramida máx. 30 mg/día (decisiones 32, 33) ----
add(ES, 145, 'Tj', [('Antisecretor: famotidina 20 mg IV o un inhibidor de la bomba de protones IV', 95.0, 633.3),
                    ('(omeprazol o esomeprazol 40 mg; la disponibilidad varía según el país), idealmente', 95.0, 619.1),
                    ('con suficiente antelación para que actúe. En pacientes que ya toman un inhibidor de la', 95.0, 604.9),
                    ('bomba de protones, mantener la dosis de la mañana.', 95.0, 590.6)],
    'Antisecretor: famotidina 20 mg IV o un inhibidor de la bomba de protones IV (omeprazol 40 mg, fuera de ficha, en perfusión de 20–30 min, o esomeprazol 40 mg; la disponibilidad varía según el país), idealmente con suficiente antelación para que actúe. En pacientes que ya toman un inhibidor de la bomba de protones, mantener la dosis de la mañana.',
    [(95.0, 416.0, y) for y in (633.3, 619.1, 604.9, 590.6)], size=10.9091, minsize=9.8, justify=True)
add(ES, 145, 'Tj', [('pacientes tratados con AR-GLP-1 no está demostrado.', 95.0, 544.0)],
    'pacientes tratados con AR-GLP-1 no está demostrado. Dosis máxima: 30 mg al día.', [(95.0, 416.0, 544.0)], size=10.9091, minsize=10.0)
add(EN, 144, 'tj', [(': famotidine 20 mg IV or an IV proton pump inhibitor (omeprazole or', 159.1, 144.9),
                    ('esomeprazole 40 mg; availability varies by country), ideally with enough lead time for', 99.7, 131.3),
                    ('it to act. In patients who already take a proton pump inhibitor, maintain the morning', 99.7, 117.8),
                    ('dose.', 99.5, 104.2)],
    ': famotidine 20 mg IV or an IV proton pump inhibitor (omeprazole 40 mg, off-label, infused over 20–30 min, or esomeprazole 40 mg; availability varies by country), ideally with enough lead time for it to act. In patients who already take a proton pump inhibitor, maintain the morning dose.',
    [(159.1, 359.9, 144.9), (99.7, 419.3, 131.3), (99.7, 419.3, 117.8), (99.5, 419.5, 104.2)], size=10.9091, minsize=9.8, justify=True)
add(EN, 145, 'tj', [('RAs has not been demonstrated.', 99.7, 743.7)], 'RAs has not been demonstrated. Maximum dose: 30 mg/day.', [(99.7, 419.3, 743.7)], size=10.9091, minsize=10.0)

# ---- paracetamol 11.3.1 (decisión 31): ES 184; EN 182-183 ----
add(ES, 184, 'tj', [('Base de cualquier esquema: 1 g cada 6 horas por vía intravenosa u oral, sin superar 4 g', 97.8, 702.9),
                    ('al día (3 g al día si hay hepatopatía, consumo de alcohol o desnutrición). En el paciente', 84.7, 688.7),
                    ('con obesidad no se aumenta la dosis por el peso. La primera dosis se administra antes de la', 84.7, 674.5),
                    ('incisión o durante la cirugía.', 84.7, 660.3)],
    'Base de cualquier esquema: 1 g cada 6 horas por vía intravenosa u oral, sin superar 4 g al día (3 g con hepatopatía, alcohol, desnutrición, deshidratación, síndrome de Gilbert o peso < 50 kg). Si el aclaramiento de creatinina es de 10–50 mL/min, cada 6 h; < 10, cada 8 h. En la obesidad la dosis es fija, sin aumentar por el peso. Primera dosis antes de la incisión o durante la cirugía.',
    [(97.8, 413.2, 702.9), (84.7, 426.3, 688.7), (84.7, 426.3, 674.5), (84.7, 426.3, 660.3)], size=10.9091, minsize=9.5, justify=True)
add(EN, 182, 'tj', [('day (3 g per day if there is liver disease, alcohol use, or malnutrition). In the patient with', 76.5, 100.8)],
    'day (3 g per day with liver disease, alcohol use, malnutrition, dehydration,', [(76.5, 434.5, 100.8)], size=10.9091, minsize=10.0, justify=True)
add(EN, 183, 'tj', [('obesity the dose is not increased for weight. The first dose is given before incision or during', 84.7, 752.2),
                    ('surgery.', 84.7, 738.0)],
    'Gilbert syndrome, or weight < 50 kg). In the patient with obesity the dose is fixed. First dose before incision or during surgery. If CrCl is 10–50 mL/min, every 6 h; < 10, every 8 h.',
    [(84.7, 434.3, 752.2), (84.7, 434.3, 738.0)], size=10.9091, minsize=9.8, justify=True)

# ---- eritromicina 5.8.2 (decisión 38) ----
add(ES, 102, 'tj', [('Procinético opcional: eritromicina 3 mg/kg una a dos horas antes de la inducción, según', 102.1, 752.2),
                    ('el consenso británico [10].', 102.1, 738.0)],
    'Procinético opcional: eritromicina 3 mg/kg de peso ideal una a dos horas antes de la inducción, según el consenso británico [10]; vía de administración no verificada.',
    [(102.1, 408.9, 752.2), (102.1, 408.9, 738.0)], size=10.9091, minsize=10.0, justify=True)
add(EN, 102, 'tj', [('Optional prokinetic: erythromycin 3 mg/kg one to two hours before induction, accord-', 93.9, 116.9),
                    ('ing to the British consensus [10].', 94.2, 102.7)],
    'Optional prokinetic: erythromycin 3 mg/kg of ideal weight one to two hours before induction, according to the British consensus [10]; route not verified.',
    [(93.9, 417.1, 116.9), (94.2, 416.8, 102.7)], size=10.9091, minsize=10.0, justify=True)

# ---- OCULUS (decisión 39) y discordancia de aspiración (decisión 40) ----
add(ES, 108, 'tj', [('OCULUS, el primer ensayo aleatorizado en este terreno, asignó a 60 pacientes en trata-', 97.4, 110.4),
                    ('miento estable a omitir una dosis o continuarla antes de una endoscopia alta electiva: el', 84.4, 96.2)],
    'OCULUS, el primer ensayo aleatorizado en este terreno, asignó a 60 pacientes en tratamiento estable a omitir una dosis (semanal o diaria) o continuarla antes de una endoscopia alta: el',
    [(97.4, 413.6, 110.4), (84.4, 426.6, 96.2)], size=10.9091, minsize=9.8, justify=True)
add(ES, 109, 'tj', [('contenido gástrico clínicamente significativo bajó del 25 % al 3,1 % al omitirla, sin eventos', 76.4, 749.8),
                    ('adversos atribuibles a la pausa [31]. Es un estudio pequeño, de endoscopia y detenido de', 76.4, 735.6),
                    ('forma precoz, pero es el primer dato experimental a favor de omitir una sola dosis semanal.', 76.4, 721.5)],
    'contenido gástrico significativo bajó del 25 % al 3,1 % al omitirla, sin eventos adversos atribuibles [31]. Con líquidos claros el día previo no hubo casos en colonoscopia. Es un estudio pequeño y detenido de forma precoz, y el artículo tiene dos correcciones publicadas.',
    [(76.4, 434.6, 749.8), (76.4, 434.6, 735.6), (76.4, 434.6, 721.5)], size=10.9091, minsize=9.8, justify=True)
add(ES, 109, 'tj', [('go relativo de 1,00 en cirugía electiva y de 1,10 en endoscopia, sin significación estadística', 76.4, 650.8),
                    ('[36, 37].', 76.4, 636.6)],
    'go relativo de 1,00 en cirugía electiva y de 1,10 en endoscopia, sin significación estadística [36, 37]. Discordante: un metaanálisis de endoscopia (39 estudios) halló OR 2,29 (1,36–3,87); sin verificar.',
    [(76.4, 434.6, 650.8), (76.4, 434.6, 636.6)], size=10.9091, minsize=9.5, justify=True)
add(EN, 109, 'tj', [('OCULUS, the first randomized trial in this area, assigned 60 patients on stable treatment', 97.8, 141.6),
                    ('to omit one dose or continue it before an elective upper endoscopy: clinically significant', 84.7, 127.3),
                    ('gastric content fell from 25% to 3.1% when the dose was omitted, with no adverse events', 84.7, 113.1)],
    'OCULUS, the first randomized trial in this area, assigned 60 patients on stable treatment to omit one dose (weekly or daily) or continue it before an upper endoscopy: clinically significant gastric content fell from 25% to 3.1% when the dose was omitted, with no adverse events',
    [(97.8, 421.2, 141.6), (84.7, 434.3, 127.3), (84.7, 434.3, 113.1)], size=10.9091, minsize=9.8, justify=True)
add(EN, 110, 'tj', [('attributable to the pause [31]. It is a small endoscopy study that was stopped early, but it is', 76.7, 752.2),
                    ('the first experimental evidence in favor of omitting a single weekly dose.', 76.7, 738.0)],
    'attributable to the pause [31]. With clear liquids the day before there were no cases in colonoscopy. It is a small study that was stopped early, and the article has two published corrections.',
    [(76.7, 442.3, 752.2), (76.7, 442.3, 738.0)], size=10.9091, minsize=9.8, justify=True)
add(EN, 110, 'tj', [('increase demonstrably: OR 1.04 across all studies, and relative risk of 1.00 in elective surgery', 76.7, 681.1),
                    ('and 1.10 in endoscopy, without statistical significance [36, 37].', 76.7, 666.9)],
    'increase demonstrably: OR 1.04 across all studies, and RR 1.00 in elective surgery and 1.10 in endoscopy, not significant [36, 37]. One endoscopy meta-analysis (39 studies): OR 2.29 (1.36–3.87), unverified.',
    [(76.7, 442.3, 681.1), (76.7, 442.3, 666.9)], size=10.9091, minsize=9.2, justify=True)

# ---- modelo de Perlas (decisión 41) ----
add(ES, 121, 'tj', [('siguen en estudio [14,15].', 76.7, 129.6)], 'siguen en estudio [14,15]. Validado con IMC < 40, 0–500 mL, adultas no embarazadas.',
    [(76.7, 434.3, 129.6)], size=10.0, minsize=9.0)
add(EN, 121, 'tj', [('in patients with severe obesity (Kruisselbrink et al.), although weight-adjusted reference', 84.7, 134.7),
                    ('values in this population are still under study [14,15].', 84.2, 120.4)],
    'in patients with severe obesity (Kruisselbrink et al.), although weight-adjusted reference values in this population are still under study [14,15]. Validated: BMI < 40, 0–500 mL, non-pregnant adults.',
    [(84.7, 434.3, 134.7), (84.2, 434.8, 120.4)], size=10.0, minsize=9.0, justify=True)

# ---- tromboprofilaxis: cap. 4.9 (ES 88 / EN 89), tabla 17.4 HNF y §17.8.4 ACOD (ES 282-283 / EN 283-284) ----
add(ES, 88, 'tj', [('Profilaxis extendida tras el alta (habitualmente 2–4 semanas) en pacientes de alto', 102.1, 380.4),
                   ('riesgo: TEV previo, IMC muy elevado, SHO, movilidad limitada, cirugía revisional o', 102.1, 366.2),
                   ('prolongada.', 102.1, 352.0)],
    'Profilaxis extendida tras el alta en pacientes de alto riesgo (TEV previo, IMC muy elevado, SHO, movilidad limitada, cirugía revisional o prolongada): HBPM las primeras 4 semanas y, si hay que prolongarla, un anticoagulante oral directo después [E] (capítulo 17).',
    [(102.1, 408.9, 380.4), (102.1, 408.9, 366.2), (102.1, 408.9, 352.0)], size=10.9091, minsize=9.8, justify=True)
add(EN, 89, 'tj', [('Extended prophylaxis after discharge (usually 2–4 weeks) in high-risk patients: previ-', 102.1, 538.8),
                   ('ous VTE, very high BMI, OHS, limited mobility, revision or prolonged surgery.', 102.1, 524.6),
                   ('–', 91.2, 504.9), ('Do not use vena cava filters prophylactically as a routine.', 102.1, 504.9)],
    'Extended prophylaxis after discharge in high-risk patients (previous VTE, very high BMI, OHS, limited mobility, revision or prolonged surgery): LMWH for the first 4 weeks and then, if longer cover is needed, a direct oral anticoagulant [E] (chapter 17).',
    [(102.1, 416.9, 538.8), (102.1, 416.9, 524.6), (102.1, 416.9, 510.4)], size=10.9091, minsize=9.8, justify=True)
add(EN, 89, 'tj', [], '–', [(91.2, 10, 496.2)])
add(EN, 89, 'tj', [], 'Do not use vena cava filters prophylactically as a routine.', [(102.1, 416.9, 496.2)], size=10.9091, minsize=10.0)
add(ES, 282, 'Tj', [('5.000 U por vía subcutánea cada 8 h si el peso es < 100 kg. Hay pocos datos con', 185.0, 304.8),
                    ('IMC ≥ 40, y 7.500 U cada 8 h puede aumentar el sangrado sin mayor protección con', 185.0, 294.0),
                    ('peso ≥ 100 kg [24].', 185.0, 283.2)],
    '5.000 U por vía subcutánea cada 8 o 12 h si el peso es < 100 kg; 7.500 U cada 8 o 12 h si es ≥ 100 kg, a criterio del médico tratante. Hay pocos datos con IMC ≥ 40; 7.500 U cada 12 h: sin verificar [24].',
    [(185.0, 326.0, 304.8), (185.0, 326.0, 294.0), (185.0, 326.0, 283.2)], size=8.2, minsize=7.2)
add(EN, 283, 'Tj', [('5,000 U subcutaneously every 8 h if weight is < 100 kg. There are few data with BMI', 185.0, 480.3),
                    ('≥ 40, and 7,500 U every 8 h may increase bleeding without greater protection at', 185.0, 469.5),
                    ('weight ≥ 100 kg [24].', 185.0, 458.7)],
    '5,000 U subcutaneously every 8 or 12 h if weight is < 100 kg; 7,500 U every 8 or 12 h if ≥ 100 kg, at the treating physician’s discretion. Few data with BMI ≥ 40; 7,500 U every 12 h: unverified [24].',
    [(185.0, 326.0, 480.3), (185.0, 326.0, 469.5), (185.0, 326.0, 458.7)], size=8.2, minsize=7.2)
ES_DOAC_OLD = [('La guía europea de 2024 no recomienda los anticoagulantes orales directos por la eviden-', 349.7),
 ('cia limitada y el riesgo de malabsorción, sobre todo tras el bypass gástrico; las guías de la', 335.5),
 ('ISTH tampoco los recomiendan con IMC > 40 o peso > 120 kg y exigen medir niveles pico', 321.3),
 ('y valle si se usan [28]. El apixabán se absorbe en el intestino delgado proximal, que se con-', 307.1),
 ('serva en la gastrectomía vertical, y se ha estudiado durante 14 días tras ella [23]. La farma-', 292.8),
 ('cocinética del rivaroxabán no se alteró de forma significativa tras la gastrectomía vertical', 278.6),
 ('ni el bypass gástrico, pero faltan datos de eficacia, dosis y duración [3,28].', 264.4)]
add(ES, 283, 'Tj', [(t, 84.0, y) for t, y in ES_DOAC_OLD],
    'La guía europea de 2024 no recomienda los anticoagulantes orales directos (ACOD) por la evidencia limitada y el riesgo de malabsorción, sobre todo tras el bypass gástrico; la ISTH tampoco los recomienda con IMC > 40 o peso > 120 kg y exige medir niveles si se usan [28]. La absorción del apixabán se conserva tras la gastrectomía vertical [23] y la del rivaroxabán no cambió de forma significativa tras ella ni tras el bypass [3,28], pero faltan datos de eficacia. Criterio de esta edición [E]: ningún ACOD en las primeras 4 semanas; si se requiere profilaxis prolongada por riesgo alto de TVP y TEP, HBPM subcutánea esas 4 semanas y después rivaroxabán 10 mg al día o apixabán 2,5 mg cada 12 h (ficha técnica, peso real). Detalle y fuentes: página adicional tras el anexo A1.',
    [(84.0, 427.0, y) for y in (349.7, 335.5, 321.3, 307.1, 292.8, 278.6, 264.4, 250.2)], size=10.9091, minsize=9.5, justify=True)
EN_DOAC_OLD = [('The 2024 European guideline does not recommend direct oral anticoagulants because of', 630.5),
 ('limited evidence and the risk of malabsorption, especially after gastric bypass; ISTH', 616.3),
 ('guidelines also do not recommend them with BMI > 40 or weight > 120 kg and require', 602.1),
 ('measuring peak and trough levels if they are used [28]. Apixaban is absorbed in the proxi-', 587.9),
 ('mal small intestine, which is preserved in sleeve gastrectomy, and has been studied for 14', 573.6),
 ('days after it [23]. The pharmacokinetics of rivaroxaban were not significantly altered after', 559.4),
 ('sleeve gastrectomy or gastric bypass, but data on efficacy, dose, and duration are lacking', 545.2),
 ('[3,28].', 531.0)]
add(EN, 284, 'Tj', [(t, 84.0, y) for t, y in EN_DOAC_OLD],
    'The 2024 European guideline does not recommend direct oral anticoagulants (DOACs) because of limited evidence and the risk of malabsorption, especially after gastric bypass; ISTH guidelines also do not recommend them with BMI > 40 or weight > 120 kg and require measuring levels if they are used [28]. Apixaban absorption is preserved after sleeve gastrectomy [23], and rivaroxaban pharmacokinetics were not significantly altered after sleeve or bypass [3,28], but efficacy data are lacking. Criterion of this edition [E]: no DOAC during the first 4 weeks; if prolonged prophylaxis is needed because of high risk of DVT and PE, give subcutaneous LMWH for those 4 weeks and then rivaroxaban 10 mg daily or apixaban 2.5 mg every 12 h (prescribing information, actual weight). Details and sources: additional page after Annex A1.',
    [(84.0, 435.0, y) for y in (630.5, 616.3, 602.1, 587.9, 573.6, 559.4, 545.2, 531.0, 516.8)], size=10.9091, minsize=9.5, justify=True)

# ---- A2.17 tabla A2.29: hioscina con dos alternativas (decisión 18) ----
add(ES, 359, 'Tj', [('Suspender el estímulo vagal; atropina 0,6 mg IV inicial, titulada hasta 1 mg', 237.0, 437.0),
                    ('por dosis según la respuesta y repetida cada 3–5 min hasta un máximo de 3', 237.0, 426.9),
                    ('mg (pauta del autor; AHA 2025: 1 mg cada 3–5 min, máximo 3 mg [120]', 237.0, 416.8),
                    ('[V]', 237.0, 406.7),
                    ('), o butilbromuro de hioscina 5 mg IV en bolo inicial, titulado hasta 20', 237.0, 406.7),
                    ('mg IV (pauta del autor; la ficha técnica indica 20 mg por dosis y máximo 100', 237.0, 396.6),
                    ('mg/día [121] ', 237.0, 386.5), ('[V]', 237.0, 386.5), (').', 237.0, 386.5)],
    'Suspender el estímulo vagal; atropina 0,6 mg IV inicial, titulada hasta 1 mg por dosis según la respuesta y repetida cada 3–5 min hasta un máximo de 3 mg (pauta del autor; AHA 2025: 1 mg cada 3–5 min, máximo 3 mg [120] [V]), o butilbromuro de hioscina: 0,05–0,15 mg/kg de peso ideal IV o, en su defecto, 5 → 10 → 20 mg fijos en bolo titulado (pauta del autor [E]; la ficha técnica indica 20 mg por dosis y máximo 100 mg/día [121] [V]; el respaldo de la dosis por kg no está verificado).',
    [(237.0, 330.0, y) for y in (437.0, 426.9, 416.8, 406.7, 396.6, 386.5)], size=8.2, minsize=7.0)
add(EN, 360, 'Tj', [('Stop the vagal stimulus; atropine 0.6 mg IV initially, titrated up to 1 mg per', 237.0, 426.9),
                    ('dose according to response and repeated every 3–5 min to a maximum of 3', 237.0, 416.8),
                    ("mg (author's regimen; AHA 2025: 1 mg every 3–5 min, maximum 3 mg [120]", 237.0, 406.7),
                    ('[V]', 237.0, 396.6),
                    ('), or hyoscine butylbromide 5 mg IV as an initial bolus, titrated up to 20', 237.0, 396.6),
                    ("mg IV (author's regimen; the label gives 20 mg per dose and a maximum of", 237.0, 386.5),
                    ('100 mg/day [121] ', 237.0, 376.4), ('[V]', 237.0, 376.4), (').', 237.0, 376.4)],
    "Stop the vagal stimulus; atropine 0.6 mg IV initially, titrated up to 1 mg per dose according to response and repeated every 3–5 min to a maximum of 3 mg (author's regimen; AHA 2025: 1 mg every 3–5 min, maximum 3 mg [120] [V]), or hyoscine butylbromide: 0.05–0.15 mg/kg of ideal weight IV or, failing that, fixed 5 → 10 → 20 mg as a titrated bolus (author's regimen [E]; the label gives 20 mg per dose and a maximum of 100 mg/day [121] [V]; support for the per-kg dose is unverified).",
    [(237.0, 330.0, y) for y in (426.9, 416.8, 406.7, 396.6, 386.5, 376.4)], size=8.2, minsize=7.0)
