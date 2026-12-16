# -*- coding: utf-8 -*-
"""v94 (16-dic-2026): añade al Anexo IA la sección A1.8 «Antibióticos terapéuticos en la obesidad» (tabla A1.7), ES y EN.
Uso: python3 -I tools/v94/patch_content94.py   (idempotente: no hace nada si ya está aplicado)"""
import os
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'anexo_ia')

REF_ES = '''
 'meng': ("Meng L, Mui E, Ha DR et al.", "Comprehensive guidance for antibiotic dosing in obese adults: 2022 update. Pharmacotherapy. 2023;43(3):226–46. doi:10.1002/phar.2769"),
 'anna': ("Annane G, Crevier B, Ouyahia A, Marsot A", "β-Lactam antibiotics in obese adults: a review of population pharmacokinetic analyses. Clin Pharmacokinet. 2026;65(3):347–76. doi:10.1007/s40262-025-01592-3"),
 'ryb': ("Rybak MJ, Le J, Lodise TP et al.", "Therapeutic monitoring of vancomycin for serious methicillin-resistant Staphylococcus aureus infections: a revised consensus guideline and review by ASHP, IDSA, PIDS and SIDP. Am J Health Syst Pharm. 2020;77(11):835–64. doi:10.1093/ajhp/zxaa036"),
 'shc': ("Stanford Health Care, Antimicrobial Safety and Sustainability Program", "SHC antimicrobial dosing guide for obesity (basada en la guía de Meng y cols.). med.stanford.edu/bugsanddrugs. Consultada el 16 de diciembre de 2026"),
 'merr': ("U.S. Food and Drug Administration", "Merrem IV (meropenem for injection), prescribing information. accessdata.fda.gov, NDA 050706. Consultada el 16 de diciembre de 2026"),
 'zos': ("U.S. Food and Drug Administration", "Zosyn (piperacillin and tazobactam), prescribing information. accessdata.fda.gov, NDA 050684. Consultada el 16 de diciembre de 2026"),
 'unas': ("U.S. Food and Drug Administration", "Unasyn (ampicillin sodium/sulbactam sodium), prescribing information. accessdata.fda.gov, NDA 050608. Consultada el 16 de diciembre de 2026"),
'''
REF_EN = '''
REFS['meng'] = _REFS_ES['meng']; REFS['anna'] = _REFS_ES['anna']; REFS['ryb'] = _REFS_ES['ryb']
REFS['shc'] = ("Stanford Health Care, Antimicrobial Safety and Sustainability Program", "SHC antimicrobial dosing guide for obesity (based on the guidance by Meng et al.). med.stanford.edu/bugsanddrugs. Accessed 16 December 2026")
REFS['merr'] = ("U.S. Food and Drug Administration", "Merrem IV (meropenem for injection), prescribing information. accessdata.fda.gov, NDA 050706. Accessed 16 December 2026")
REFS['zos'] = ("U.S. Food and Drug Administration", "Zosyn (piperacillin and tazobactam), prescribing information. accessdata.fda.gov, NDA 050684. Accessed 16 December 2026")
REFS['unas'] = ("U.S. Food and Drug Administration", "Unasyn (ampicillin sodium/sulbactam sodium), prescribing information. accessdata.fda.gov, NDA 050608. Accessed 16 December 2026")
'''

SEC_ES = ''' ('h2', "A1.8.", "Antibióticos para tratar infecciones en la obesidad"),
 ('p', "La tabla A1.4 cubre la profilaxis quirúrgica; esta trata infecciones ya establecidas. Una revisión sistemática con consenso internacional (2025) concluyó que la obesidad altera poco la farmacocinética de los betalactámicos y que la evidencia no respalda ajustarlos de forma rutinaria, mientras que para los glucopéptidos sí recomienda dosificar por peso {mart} " + V + ". La certeza de la evidencia es baja: son estudios farmacocinéticos pequeños. Una revisión de 24 modelos poblacionales de betalactámicos en obesos encontró que el peso total y el aclaramiento de creatinina eran las covariables más usadas, pero el efecto de la obesidad sigue siendo incierto {anna} " + V + ". Las medidas que más se repiten son dosis altas, infusión extendida y monitorización de niveles {meng} " + V + ". La dosis fija de los betalactámicos no depende del peso: el peso total solo entra en el cálculo de la vancomicina."),
 ('tab', 'A1.7', "Antibióticos terapéuticos en el adulto con obesidad, función renal normal y sin terapia de reemplazo renal. Ajustar al aclaramiento, al foco y a la CMI.",
  [["Fármaco", "Dosis orientativa", "Peso", "Comentario", "Fuente"],
   ["Meropenem", "1 g IV cada 8 h, en bolo de 3–5 min o infusión de 15–30 min. En sepsis, <i>Pseudomonas</i> o CMI elevada: hasta 2 g cada 8 h en infusión extendida (3–4 h).", "Fija", "No se calcula por kg. Reducir si el aclaramiento baja de 50 mL/min. La pauta de 2 g es de las guías de obesidad, no de la ficha.", "Ficha {merr} " + V + "; 2 g {shc} " + V],
   ["Piperacilina-tazobactam", "3,375 g IV cada 6 h; 4,5 g cada 6 h en neumonía nosocomial. Con obesidad, sepsis o aclaramiento > 100 mL/min: hasta 4,5 g cada 8 h en infusión extendida de 4 h.", "Fija", "Prefieren dosis alta e infusión extendida el paciente crítico y la CMI ≥ 8 mg/L. Un bolo inicial de 4,5 g en 30 min no figura en las fuentes consultadas " + PV + ".", "Ficha {zos} " + V + "; extendida {shc} " + V],
   ["Ampicilina-sulbactam", "3 g (2 g + 1 g) IV cada 6 h; la ficha admite 1,5–3 g cada 6 h. Sulbactam máximo 4 g/día (12 g de la combinación). Infusión de 15–30 min.", "Fija", "No hay datos propios de obesidad en la guía de Stanford; se usa la dosis estándar " + PV + ". Ajustar si el aclaramiento baja de 30 mL/min.", "Ficha {unas} " + V + "; obesidad " + PV],
   ["Vancomicina (tratamiento)", "Carga 20–25 mg/kg IV con peso total, máximo 3 g (el crítico admite hasta 35 mg/kg con el mismo tope). Mantenimiento inicial 15–20 mg/kg cada 8–12 h, con tope orientativo de 2 g por dosis y 4,5 g/día al empezar. Objetivo AUC/CMI 400–600.", "PT", "Siempre en infusión, no en bolo (≤ 10 mg/min " + PV + "). Ajustar con niveles en las primeras 24–48 h. Con la profilaxis (tabla A1.4) la dosis es otra: 15 mg/kg.", "{ryb} " + V + "; tope de mantenimiento {shc} " + V],
   ["Clindamicina", "600 mg IV cada 6 h o 900 mg cada 8 h. Infección grave: hasta 2,7 g/día; máximo de ficha 4,8 g/día solo en infección potencialmente mortal.", "Fija", "No hay respaldo para bajarla con el peso ideal. El tope de 4,8 g/día es el de la ficha, no es propio de la obesidad.", "{shc} " + V],
   ["Metronidazol", "500 mg IV cada 8 h (cada 12 h en algunas indicaciones), infusión de unos 60 min.", "Fija", "La pauta por kg de la ficha estadounidense (15 mg/kg y luego 7,5 mg/kg cada 6 h, máx. 4 g/día) con el peso total superaría los 3 g/día: no usarla con el peso total " + E + ". En la profilaxis bariátrica puede necesitar más dosis (tabla A1.4).", "{shc} " + V + "; carga por kg " + PV],
  ], [58, 128, 32, 118, 64]),
 ('bul', [
   "La primera dosis se da completa: no se reduce por la función renal en las primeras 24–48 h " + E + ".",
   "En obesidad el aclaramiento estimado con fórmulas es poco fiable: seguir la tendencia de la creatinina, la diuresis y, si se puede, un aclaramiento medido " + E + ".",
   "Tras una derivación gástrica, la absorción de los antibióticos orales puede ser impredecible: para tratar una infección se prefiere la vía intravenosa " + PV + ". La dosis IV no cambia por la cirugía bariátrica.",
   "La vancomicina o el metronidazol no se añaden de rutina a la profilaxis sin una indicación microbiológica o quirúrgica " + E + ".",
 ]),

'''
SEC_EN = ''' ('h2', "A1.8.", "Antibiotics to treat infections in obesity"),
 ('p', "Table A1.4 covers surgical prophylaxis; this one covers established infections. A 2025 systematic review with international consensus concluded that obesity changes the pharmacokinetics of beta-lactams only modestly and that the evidence does not support routine dose adjustment, whereas for glycopeptides it does recommend weight-based dosing {mart} " + V + ". Certainty of evidence is low: the studies are small and pharmacokinetic. A review of 24 population models of beta-lactams in obese adults found total weight and creatinine clearance to be the most used covariates, yet the effect of obesity remains uncertain {anna} " + V + ". The measures most often repeated are high doses, extended infusion and level monitoring {meng} " + V + ". Beta-lactam doses are fixed and do not depend on weight: total weight only enters the vancomycin calculation."),
 ('tab', 'A1.7', "Therapeutic antibiotics in the adult with obesity, normal renal function and no renal replacement therapy. Adjust to clearance, infection site and MIC.",
  [["Drug", "Suggested dose", "Weight", "Comment", "Source"],
   ["Meropenem", "1 g IV every 8 h, as a 3–5 min bolus or a 15–30 min infusion. In sepsis, <i>Pseudomonas</i> or high MIC: up to 2 g every 8 h as an extended infusion (3–4 h).", "Fixed", "Not calculated per kg. Reduce if clearance falls below 50 mL/min. The 2 g regimen comes from obesity guidance, not from the label.", "Label {merr} " + V + "; 2 g {shc} " + V],
   ["Piperacillin-tazobactam", "3.375 g IV every 6 h; 4.5 g every 6 h in nosocomial pneumonia. With obesity, sepsis or clearance > 100 mL/min: up to 4.5 g every 8 h as a 4 h extended infusion.", "Fixed", "High dose and extended infusion are preferred in the critically ill and with MIC ≥ 8 mg/L. An initial 4.5 g bolus over 30 min is not in the sources consulted " + PV + ".", "Label {zos} " + V + "; extended {shc} " + V],
   ["Ampicillin-sulbactam", "3 g (2 g + 1 g) IV every 6 h; the label allows 1.5–3 g every 6 h. Sulbactam maximum 4 g/day (12 g of the combination). 15–30 min infusion.", "Fixed", "The Stanford guide has no obesity data for it; the standard dose is used " + PV + ". Adjust if clearance falls below 30 mL/min.", "Label {unas} " + V + "; obesity " + PV],
   ["Vancomycin (treatment)", "Loading dose 20–25 mg/kg IV on total weight, maximum 3 g (the critically ill may receive up to 35 mg/kg with the same cap). Initial maintenance 15–20 mg/kg every 8–12 h, with a suggested cap of 2 g per dose and 4.5 g/day at the start. Target AUC/MIC 400–600.", "TBW", "Always as an infusion, never a bolus (≤ 10 mg/min " + PV + "). Adjust with levels in the first 24–48 h. For prophylaxis (table A1.4) the dose is different: 15 mg/kg.", "{ryb} " + V + "; maintenance cap {shc} " + V],
   ["Clindamycin", "600 mg IV every 6 h or 900 mg every 8 h. Severe infection: up to 2.7 g/day; label maximum 4.8 g/day only in life-threatening infection.", "Fixed", "There is no support for lowering it to ideal weight. The 4.8 g/day ceiling is the label's, not specific to obesity.", "{shc} " + V],
   ["Metronidazole", "500 mg IV every 8 h (every 12 h for some indications), infused over about 60 min.", "Fixed", "The per-kg regimen of the US label (15 mg/kg, then 7.5 mg/kg every 6 h, max. 4 g/day) on total weight would exceed 3 g/day: do not use it with total weight " + E + ". In bariatric prophylaxis it may need a higher dose (table A1.4).", "{shc} " + V + "; per-kg load " + PV],
  ], [58, 128, 32, 118, 64]),
 ('bul', [
   "The first dose is given in full: it is not reduced for renal function in the first 24–48 h " + E + ".",
   "In obesity, formula-estimated clearance is unreliable: follow the creatinine trend, urine output and, if possible, a measured clearance " + E + ".",
   "After gastric bypass, oral antibiotic absorption can be unpredictable: the intravenous route is preferred to treat an infection " + PV + ". The IV dose does not change because of bariatric surgery.",
   "Vancomycin or metronidazole are not added routinely to prophylaxis without a microbiological or surgical indication " + E + ".",
 ]),

'''
KEY_ES = '   "Los betalactámicos y la clindamicina se dan en dosis fija alta (con infusión extendida en los primeros); solo la vancomicina se calcula con el peso total, con carga máxima de 3 g y niveles precoces.",\n'
KEY_EN = '   "Beta-lactams and clindamycin are given as high fixed doses (extended infusion for the former); only vancomycin is calculated on total weight, with a 3 g maximum loading dose and early levels.",\n'

def patch(fn, sec, key, ref_after, ref_txt, marker):
    p = os.path.join(R, fn); s = open(p, encoding='utf-8').read()
    if "'A1.7', \"Antibióticos terapéuticos" in s or "'A1.7', \"Therapeutic antibiotics" in s:
        print(fn, 'ya aplicado'); return
    i = s.index(marker); s = s[:i] + sec + s[i:]
    j = s.index(' ]),', s.index("'keys'", i)) if False else None
    # añade punto clave al final de la lista 'keys' de A1
    k = s.index("('keys', [", s.index(sec) + len(sec))
    e = s.index(' ]),', k)
    s = s[:e] + key + s[e:]
    a = s.index(ref_after); a = s.index('\n', a) + 1
    s = s[:a] + ref_txt.lstrip('\n') + s[a:] if fn == 'content_es.py' else s[:a] + ref_txt + s[a:]
    open(p, 'w', encoding='utf-8').write(s); print(fn, 'ok')

patch('content_es.py', SEC_ES, KEY_ES, " 'rou':", REF_ES, " ('keys', [")
patch('content_en.py', SEC_EN, KEY_EN, "REFS = dict(_REFS_ES)", REF_EN, " ('keys', [")
