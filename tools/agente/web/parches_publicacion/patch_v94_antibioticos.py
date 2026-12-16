# -*- coding: utf-8 -*-
"""Libro v94 (16-dic-2026): antibióticos terapéuticos en obesidad (Anexo IA A1.8, tabla A1.7) en la calculadora:
categoría nueva «Antibióticos» dentro de «Otros fármacos de quirófano» (meropenem, piperacilina-tazobactam,
ampicilina-sulbactam, vancomicina [tratamiento], clindamicina, metronidazol) y etiquetas v93 -> v94.
Uso: python3 -I patch_v94_antibioticos.py in.html out.html"""
import re, sys, json
h = open(sys.argv[1], encoding='utf-8').read()
h, n = re.subn(r'(?<![A-Za-z0-9+/])v93\b', 'v94', h)
if n < 10: raise SystemExit('pocos v93: %d' % n)

def cita(pg_es, pg_en):
    return {"es": "Libro v94, Anexo IA, tabla A1.7, pág. %d" % pg_es, "en": "Book v94, AI Annex, table A1.7, p. %d" % pg_en}
def ent(i, es, en, alias, regs, nota_es, nota_en, peso=("fija",)):
    return {"id": "A1.7/" + i, "nombre": {"es": es, "en": en}, "cat": "Antibióticos", "alias": alias, "peso": list(peso),
            "regimenes": regs, "calc": True, "nota": {"es": nota_es, "en": nota_en}, "nocalc": None, "cita": cita(285, 283)}
F = lambda v, u, cond=None: dict({"tipo": "dosis_fija", "valor": v, "unidad": u}, **({"condicion": cond} if cond else {}))
R = lambda h_: {"tipo": "repetir", "cada_h": h_}
ENTS = [
 ent("meropenem", "Meropenem", "Meropenem", ["meropenem", "Meropenem"],
     [F(1, "g"), F(2, "g", "sepsis, Pseudomonas o CMI alta: infusión extendida de 3–4 h"), R(8)],
     "Bolo de 3–5 min o infusión de 15–30 min. Dosis fija, no por kg. Reducir si el aclaramiento es < 50 mL/min. La pauta de 2 g sale de las guías de obesidad, no de la ficha.",
     "3–5 min bolus or 15–30 min infusion. Fixed dose, not per kg. Reduce if clearance is < 50 mL/min. The 2 g regimen comes from obesity guidance, not from the label."),
 ent("pip_tazo", "Piperacilina + tazobactam", "Piperacillin + tazobactam", ["piperacilina", "tazobactam", "tazocin", "piperacillin", "Piperacillin-tazobactam"],
     [F(3.375, "g"), F(4.5, "g", "neumonía nosocomial, obesidad o sepsis: 4,5 g cada 8 h en infusión extendida de 4 h"), R(6)],
     "Dosis fija, no por kg. Con 4,5 g también cada 6 h en infusión de 30 min. Un bolo inicial de 4,5 g en 30 min no está respaldado en las fuentes consultadas [PV].",
     "Fixed dose, not per kg. 4.5 g may also be given every 6 h over 30 min. An initial 4.5 g bolus over 30 min is not supported in the sources consulted [PV]."),
 ent("ampicilina_sulbactam", "Ampicilina + sulbactam", "Ampicillin + sulbactam", ["ampicilina sulbactam", "ampicilina", "sulbactam", "unasyn", "ampicillin sulbactam", "ampicillin"],
     [F(3, "g"), R(6)],
     "3 g = 2 g + 1 g; la ficha admite 1,5–3 g. Sulbactam máximo 4 g/día (12 g de la combinación; la ficha española lo expresa como 8 g + 4 g [PV]). Infusión de 15–30 min. Sin datos propios de obesidad: dosis estándar [PV].",
     "3 g = 2 g + 1 g; the label allows 1.5–3 g. Sulbactam maximum 4 g/day (12 g of the combination; the Spanish label states it as 8 g + 4 g [PV]). 15–30 min infusion. No obesity-specific data: standard dose [PV]."),
 ent("vancomicina", "Vancomicina (tratamiento)", "Vancomycin (treatment)", ["vancomicina", "vancomycin", "Vancomycin"],
     [{"tipo": "bolo", "min": 20, "max": 25, "unidad": "mg/kg", "tope": 3000, "tope_unidad": "mg", "nota": "carga; máximo 3 g (el crítico admite hasta 35 mg/kg con el mismo tope)"},
      {"tipo": "infusion", "min": 15, "max": 20, "unidad": "mg/kg", "tope": 2000, "tope_unidad": "mg", "nota": "mantenimiento inicial cada 8–12 h; tope orientativo de 2 g por dosis y 4,5 g/día; luego por AUC 400–600"}],
     "Siempre en infusión, no en bolo (≤ 10 mg/min [PV]); niveles en las primeras 24–48 h. Para profilaxis quirúrgica la dosis es otra: 15 mg/kg, máximo 3 g (tabla A1.4).",
     "Always as an infusion, never a bolus (≤ 10 mg/min [PV]); levels in the first 24–48 h. For surgical prophylaxis the dose is different: 15 mg/kg, maximum 3 g (table A1.4).",
     peso=("total",)),
 ent("clindamicina", "Clindamicina", "Clindamycin", ["clindamicina", "clindamycin", "Clindamycin"],
     [F(600, "mg", "cada 6 h"), F(900, "mg", "cada 8 h")],
     "Infección grave: hasta 2,7 g/día; el máximo de 4,8 g/día es el de la ficha estadounidense (solo infección potencialmente mortal), no es propio de la obesidad y no está confirmado en la ficha española [PV]. Profilaxis: 900 mg (tabla A1.4).",
     "Severe infection: up to 2.7 g/day; the 4.8 g/day maximum is the US label's (life-threatening infection only), is not specific to obesity and is not confirmed in the Spanish label [PV]. Prophylaxis: 900 mg (table A1.4)."),
 ent("metronidazol", "Metronidazol", "Metronidazole", ["metronidazol", "metronidazole", "Metronidazole"],
     [F(500, "mg"), R(8)],
     "Cada 12 h en algunas indicaciones; infusión de unos 60 min. No usar la pauta por kg de la ficha estadounidense (15 mg/kg y 7,5 mg/kg cada 6 h) con el peso total [E]. Profilaxis bariátrica: ver tabla A1.4.",
     "Every 12 h for some indications; infused over about 60 min. Do not use the US label per-kg regimen (15 mg/kg then 7.5 mg/kg every 6 h) with total weight [E]. Bariatric prophylaxis: see table A1.4."),
]
# EN: páginas distintas no existen para el mismo id; la cita ya lleva ambas.
ins = ', '.join(json.dumps(e, ensure_ascii=False) for e in ENTS)
a = '"cita": {"es": "cap. 4, 16 y 17", "en": "ch. 4, 16 and 17"}}]'
if h.count(a) != 1: raise SystemExit('ancla ENOX no única (%d)' % h.count(a))
h = h.replace(a, a[:-1] + ', ' + ins + ']')
REP = [
 ("sum_otros: ['Otros fármacos de quirófano (opioides, relajantes, reversión, adyuvantes, profilaxis)', 'Other operating-room drugs (opioids, neuromuscular blockers, reversal, adjuvants, prophylaxis)'],",
  "sum_otros: ['Otros fármacos de quirófano (opioides, relajantes, reversión, adyuvantes, profilaxis, antibióticos)', 'Other operating-room drugs (opioids, neuromuscular blockers, reversal, adjuvants, prophylaxis, antibiotics)'],"),
 ("c_Profilaxis: ['Profilaxis', 'Prophylaxis'],", "c_Profilaxis: ['Profilaxis', 'Prophylaxis'], c_Antibióticos: ['Antibióticos (tratamiento)', 'Antibiotics (treatment)'],"),
 ("'puede considerarse': 'may be considered',",
  "'puede considerarse': 'may be considered', 'cada 6 h': 'every 6 h', 'cada 8 h': 'every 8 h', 'sepsis, Pseudomonas o CMI alta: infusión extendida de 3–4 h': 'sepsis, Pseudomonas or high MIC: extended infusion over 3–4 h', 'neumonía nosocomial, obesidad o sepsis: 4,5 g cada 8 h en infusión extendida de 4 h': 'nosocomial pneumonia, obesity or sepsis: 4.5 g every 8 h as a 4 h extended infusion', 'carga; máximo 3 g (el crítico admite hasta 35 mg/kg con el mismo tope)': 'loading dose; maximum 3 g (the critically ill may receive up to 35 mg/kg with the same cap)', 'mantenimiento inicial cada 8–12 h; tope orientativo de 2 g por dosis y 4,5 g/día; luego por AUC 400–600': 'initial maintenance every 8–12 h; suggested cap of 2 g per dose and 4.5 g/day; then by AUC 400–600',"),
]
for x, y in REP:
    if h.count(x) != 1: raise SystemExit('no único (%d): %s' % (h.count(x), x[:60]))
    h = h.replace(x, y)
open(sys.argv[2], 'w', encoding='utf-8').write(h)
print('v93->v94:', n, 'entradas:', len(ENTS))
