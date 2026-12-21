# -*- coding: utf-8 -*-
"""Página adicional sin número (A1.10, anticoagulantes orales directos tras cirugía bariátrica), ampliada en la v106 (nuevas filas: selección y momento de inicio, metaanálisis, datos poblacionales; ISTH sin límite de IMC/peso).
Genera el anexo con A1.10 inyectado tras A1, extrae esa página, borra el número impreso y la guarda.
Uso: python3 -I doac_page.py es|en salida_1pagina.pdf DIR_FUENTES"""
import sys, os, re, shutil, subprocess, tempfile
lang, OUT, FD = sys.argv[1:4]
HERE = os.path.dirname(os.path.abspath(__file__)); AI = os.path.join(HERE, '..', 'anexo_ia')
ES = {
 'h': 'Anticoagulantes orales directos tras la cirugía bariátrica',
 'p': "Criterio de esta edición " + "<b>[E]</b>" + ": no usar anticoagulantes orales directos (ACOD) durante las primeras 4 semanas después de la cirugía bariátrica. Si el paciente necesita profilaxis antitrombótica prolongada por riesgo alto de TVP y TEP, se administra HBPM subcutánea las primeras 4 semanas y, pasadas estas, puede cambiarse a un ACOD: rivaroxabán 10 mg una vez al día o apixabán 2,5 mg cada 12 h, con la dosis de la ficha técnica y el peso real, sin calcular por kilogramo. El cambio a los 28 días es criterio experto: los estudios inician el ACOD al alta o a las 72 h, y las guías de la ISTH y de la ASMBS no recomiendan los ACOD en el posoperatorio agudo.",
 'cap': "Resumen de la evidencia sobre los ACOD en la obesidad y tras la cirugía bariátrica. La calidad de la evidencia es muy baja; lo marcado [NV] no se pudo verificar.",
 'hdr': ["Tema", "Qué se sabe", "Fuente"],
 'rows': [
  ["Obesidad (tratamiento)", "La ISTH (2021) acepta rivaroxabán y apixabán a dosis estándar sin límite de IMC ni de peso. Dosis de tratamiento de ficha: rivaroxabán 15 mg c/12 h 21 días y luego 20 mg/día; apixabán 10 mg c/12 h 7 días y luego 5 mg c/12 h [NV].", "ISTH 2021 (doi 10.1111/jth.15358), vía Kröll 2026 (doi 10.1016/j.rpth.2026.106799)"],
  ["Profilaxis tras bariátrica: a favor", "Rivaroxabán 10 mg/día: ensayo BARIVA (n = 269; 7 frente a 28 días; sangrado mayor 0,7 %). Apixabán 2,5 mg c/12 h: ensayo en manga (n = 100; 15 días; sin TEV), serie de 2737 pacientes (14 días; TEV 0,1 %) y serie de 540 (30 días). Duración usada: 14–30 días.", "BARIVA; series de apixabán (revisión del autor)"],
  ["Profilaxis tras bariátrica: en contra", "Cohorte de 5921 manga gástrica: más trombosis con apixabán 2,5 mg c/12 h que con enoxaparina 40 mg c/12 h (1,9 % frente a 0,1 %). El consenso Delphi 2026 prefiere la HBPM. La ISTH y la ASMBS no recomiendan los ACOD en las primeras 4 semanas.", "SOARD 2026 (doi 10.1016/j.soard.2026.02.005); Delphi 2026"],
  ["Cuándo y a quién", "No se halló (PubMed, 2022 en adelante) ninguna guía que fije cuándo cambiar de HBPM a ACOD. Los estudios iniciaron el ACOD al alta, a las 72 h o 6–8 h tras la última HBPM, con hemoglobina estable el día 1 y sin sospecha de sangrado (hipotensión, taquicardia, caída del hematocrito > 6 puntos); excluyeron a quienes ya recibían anticoagulante o antiagregante (salvo aspirina).", "BARIVA (Kröll 2026); Guzmán-Pruneda 2024 (doi 10.1007/s11695-024-07100-z)"],
  ["Metaanálisis", "Rivaroxabán (9 estudios): eficacia similar a los controles; más sangrado, no significativo; sin diferencia entre cursos largos y cortos, aunque los cortos sangraron menos. ACOD (7 estudios, 7706 pacientes): trombosis 0,23 %, sangrado mayor 0,33 %.", "Obes Surg 2026 (doi 10.1007/s11695-026-08774-3); SOARD 2025 (doi 10.1016/j.soard.2025.05.004)"],
  ["Datos poblacionales", "275 843 pacientes: tras el alta, rivaroxabán 10 mg/día (OR 0,55), apixabán 2,5 mg c/12 h (OR 0,62) y enoxaparina 40 mg c/12 h (OR 0,72) se asociaron a menos TEV a 90 días que no dar profilaxis, sin más sangrado (observacional).", "Surg Endosc 2026 (doi 10.1007/s00464-026-12954-8)"],
  ["Absorción", "Similar antes y después de manga o bypass; pero el anti-Xa de rivaroxabán fue subterapéutico tras bypass en 9 de 14 pacientes. El dabigatrán no sirve tras el bypass.", "Kok 2022"],
  ["Cuándo no usarlos", "Síndrome antifosfolípido con triple positividad o trombosis arterial: warfarina, no ACOD [NV]. Evidencia mínima con IMC > 50, banda gástrica y derivación biliopancreática; no hay datos de edoxabán.", "TRAPS, por cita secundaria [NV]"],
  ["Duración", "Más de 14 días: no hay esquema validado de ACOD. Con TEV previo o trombofilia, la indicación pasa a ser de tratamiento (mínimo 3 meses) [NV].", "Revisión del autor"],
 ],
 'w': [78, 262, 90],
}
EN = {
 'h': 'Direct oral anticoagulants after bariatric surgery',
 'p': "Criterion of this edition " + "<b>[E]</b>" + ": do not use direct oral anticoagulants (DOACs) during the first 4 weeks after bariatric surgery. If the patient needs prolonged antithrombotic prophylaxis because of a high risk of DVT and PE, give subcutaneous LMWH for the first 4 weeks and, after that, the patient may be switched to a DOAC: rivaroxaban 10 mg once daily or apixaban 2.5 mg every 12 h, at the prescribing-information dose and actual weight, without a per-kilogram calculation. Switching at 28 days is an expert criterion: the studies start the DOAC at discharge or at 72 h, and the ISTH and ASMBS guidance does not recommend DOACs in the acute postoperative period.",
 'cap': "Summary of the evidence on DOACs in obesity and after bariatric surgery. The quality of the evidence is very low; items marked [NV] could not be verified.",
 'hdr': ["Topic", "What is known", "Source"],
 'rows': [
  ["Obesity (treatment)", "ISTH (2021) accepts rivaroxaban and apixaban at standard doses with no BMI or weight limit. Treatment doses from the label: rivaroxaban 15 mg every 12 h for 21 days and then 20 mg/day; apixaban 10 mg every 12 h for 7 days and then 5 mg every 12 h [NV].", "ISTH 2021 (doi 10.1111/jth.15358), via Kröll 2026 (doi 10.1016/j.rpth.2026.106799)"],
  ["Prophylaxis after bariatric surgery: in favor", "Rivaroxaban 10 mg/day: BARIVA trial (n = 269; 7 versus 28 days; major bleeding 0.7%). Apixaban 2.5 mg every 12 h: sleeve trial (n = 100; 15 days; no VTE), a 2737-patient series (14 days; VTE 0.1%) and a 540-patient series (30 days). Duration used: 14–30 days.", "BARIVA; apixaban series (author's review)"],
  ["Prophylaxis after bariatric surgery: against", "Cohort of 5921 sleeve gastrectomies: more thrombosis with apixaban 2.5 mg every 12 h than with enoxaparin 40 mg every 12 h (1.9% versus 0.1%). The 2026 Delphi consensus prefers LMWH. ISTH and ASMBS do not recommend DOACs in the first 4 weeks.", "SOARD 2026 (doi 10.1016/j.soard.2026.02.005); Delphi 2026"],
  ["When and in whom", "No guideline was found (PubMed, 2022 onward) that sets when to switch from LMWH to a DOAC. The studies started the DOAC at discharge, at 72 h, or 6–8 h after the last LMWH dose, with stable hemoglobin on day 1 and no suspected bleeding (hypotension, tachycardia, hematocrit drop > 6 points); they excluded patients already on an anticoagulant or antiplatelet (except aspirin).", "BARIVA (Kröll 2026); Guzman-Pruneda 2024 (doi 10.1007/s11695-024-07100-z)"],
  ["Meta-analyses", "Rivaroxaban (9 studies): efficacy similar to controls; more bleeding, not significant; no difference between long and short courses, although short courses bled less. DOACs (7 studies, 7706 patients): thrombosis 0.23%, major bleeding 0.33%.", "Obes Surg 2026 (doi 10.1007/s11695-026-08774-3); SOARD 2025 (doi 10.1016/j.soard.2025.05.004)"],
  ["Population data", "275,843 patients: after discharge, rivaroxaban 10 mg/day (OR 0.55), apixaban 2.5 mg every 12 h (OR 0.62), and enoxaparin 40 mg every 12 h (OR 0.72) were associated with less VTE at 90 days than no prophylaxis, without more bleeding (observational).", "Surg Endosc 2026 (doi 10.1007/s00464-026-12954-8)"],
  ["Absorption", "Similar before and after sleeve or bypass; however, rivaroxaban anti-Xa was subtherapeutic after bypass in 9 of 14 patients. Dabigatran is not suitable after bypass.", "Kok 2022"],
  ["When not to use them", "Triple-positive antiphospholipid syndrome or arterial thrombosis: warfarin, not a DOAC [NV]. Minimal evidence with BMI > 50, gastric banding, and biliopancreatic diversion; no edoxaban data.", "TRAPS, by secondary citation [NV]"],
  ["Duration", "Beyond 14 days there is no validated DOAC regimen. With previous VTE or thrombophilia the indication becomes treatment (minimum 3 months) [NV].", "Author's review"],
 ],
 'w': [78, 262, 90],
}
D = ES if lang == 'es' else EN
def esc(s): return s.replace('\\', '\\\\').replace('"', '\\"')
tab = repr([D['hdr']] + D['rows'])
num = 'A1.10' if False else 'A1.9'
block = ("\n ('pb',),\n ('h2', \"A1.10.\", " + repr(D['h']) + "),\n ('p', " + repr(D['p']) + "),\n ('tab', 'A1.9', " + repr(D['cap']) + ",\n  " + tab + ", " + repr(D['w']) + "),\n ('pb',),\n")
tmp = tempfile.mkdtemp(); shutil.copytree(AI, tmp + '/ai')
f = tmp + '/ai/content_%s.py' % lang; s = open(f, encoding='utf-8').read()
if lang == 'es': mark = "# ------------------------------------------------------------------ A2"
else: mark = " ('h1', \"A2.\","
i = s.index(mark); s = s[:i] + block + s[i:]
open(f, 'w', encoding='utf-8').write(s)
FIRST = 277 if lang == 'es' else 275
subprocess.run([sys.executable, '-I', tmp + '/ai/typeset_anexo.py', lang, tmp + '/o.pdf', str(FIRST), FD], check=True)
from pypdf import PdfReader, PdfWriter
r = PdfReader(tmp + '/o.pdf')
for k, p in enumerate(r.pages):
    t = p.extract_text() or ''
    if 'A1.10' in t and ('ACOD' in t or 'DOAC' in t): idx = k; break
print('página', idx + 1, 'de', len(r.pages))
w = PdfWriter(); w.add_page(r.pages[idx]); w.write(OUT)
