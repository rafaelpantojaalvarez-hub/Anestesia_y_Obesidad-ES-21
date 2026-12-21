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
