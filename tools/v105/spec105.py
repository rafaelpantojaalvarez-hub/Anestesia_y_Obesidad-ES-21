# -*- coding: utf-8 -*-
"""Especificaciones del cuerpo v105 (enoxaparina unificada). Ver S() en fix_body105.py."""
ES = []
EN = []
def add(L, *a, **k): L.append((a, k))

# ---- tabla 4.2 (ES pdf 88 / EN pdf 89): 5 escenarios en el mismo espacio ----
LX, VX, LW, VW = 84.7, 259.0, 170.0, 259.0
def rows(L, pg, old, new):
    for (o, n) in zip(old, new):
        add(L, pg, 'tj', o, n[0], n[1], size=10.0, minsize=9.0)
# ES: y originales 249.3, 235.3, 221.2/208.7 (renal), 194.6/182.0 (alto riesgo)
add(ES, 88, 'tj', [('IMC 40–50 kg/m²', LX, 249.3)], 'IMC < 40 kg/m²', [(LX, LW, 249.3)], size=10.0)
add(ES, 88, 'tj', [('40 mg SC cada 12 horas', VX, 249.3)], '40 mg SC una vez al día', [(VX, VW, 249.3)], size=10.0)
add(ES, 88, 'tj', [('IMC > 50 kg/m²', LX, 235.3)], 'IMC 40–49,9 kg/m²', [(LX, LW, 235.3)], size=10.0)
add(ES, 88, 'tj', [('60 mg SC cada 12 horas', VX, 235.3)], '40 mg SC cada 12 horas', [(VX, VW, 235.3)], size=10.0)
add(ES, 88, 'tj', [('Insuficiencia renal (ClCr < 30', LX, 221.2), ('mL/min)', LX, 208.7)], 'IMC ≥ 50 kg/m²', [(LX, LW, 221.3)], size=10.0)
add(ES, 88, 'tj', [('Reducir la dosis o usar heparina no fraccionada; conside-', VX, 221.2), ('rar anti-Xa', VX, 208.7)],
    '60 mg SC cada 12 horas (sin respaldo en desenlaces clínicos)', [(VX, VW, 221.3)], size=10.0, minsize=8.8)
add(ES, 88, 'tj', [('Pacientes de muy alto riesgo', LX, 194.6)], 'Insuficiencia renal (ClCr < 30 mL/min)', [(LX, LW, 207.3), (LX, LW, 194.7)], size=10.0)
add(ES, 88, 'tj', [('Dosis ajustada por anti-Xa (meta profiláctica ≈0,2–0,5', VX, 194.6), ('UI/mL)', VX, 182.0)],
    'Reducir la dosis o usar heparina no fraccionada; considerar anti-Xa', [(VX, VW, 207.3), (VX, VW, 194.7)], size=10.0)
add(ES, 88, 'tj', [], 'Pacientes de muy alto riesgo', [(LX, LW, 180.7)], size=10.0)
add(ES, 88, 'tj', [], 'Dosis ajustada por anti-Xa (meta ≈0,2–0,5 UI/mL)', [(VX, VW, 180.7)], size=10.0, minsize=9.0)

add(EN, 89, 'tj', [('BMI 40–50 kg/m²', LX, 420.9)], 'BMI < 40 kg/m²', [(LX, LW, 420.9)], size=10.0)
add(EN, 89, 'tj', [('40 mg SC every 12 hours', VX, 420.9)], '40 mg SC once daily', [(VX, VW, 420.9)], size=10.0)
add(EN, 89, 'tj', [('BMI > 50 kg/m²', LX, 406.8)], 'BMI 40–49.9 kg/m²', [(LX, LW, 406.8)], size=10.0)
add(EN, 89, 'tj', [('60 mg SC every 12 hours', VX, 406.8)], '40 mg SC every 12 hours', [(VX, VW, 406.8)], size=10.0)
add(EN, 89, 'tj', [('Renal failure (CrCl < 30 mL/min) Reduce the dose or use unfractionated heparin; consider', LX, 392.8), ('anti-Xa', VX, 380.2)],
    'BMI ≥ 50 kg/m²', [(LX, LW, 392.8)], size=10.0)
add(EN, 89, 'tj', [], '60 mg SC every 12 hours (no support from clinical outcomes)', [(VX, VW, 392.8)], size=10.0, minsize=8.8)
add(EN, 89, 'tj', [('Very-high-risk patients', LX, 366.2)], 'Renal failure (CrCl < 30 mL/min)', [(LX, LW, 379.0)], size=10.0)
add(EN, 89, 'tj', [('Anti-Xa-adjusted dose (prophylactic target ≈0.2–0.5', VX, 366.2), ('IU/mL)', VX, 353.6)],
    'Reduce the dose or use unfractionated heparin; consider anti-Xa', [(VX, VW, 379.0), (VX, VW, 366.4)], size=10.0)
add(EN, 89, 'tj', [], 'Very-high-risk patients', [(LX, LW, 352.4)], size=10.0)
add(EN, 89, 'tj', [], 'Anti-Xa-adjusted dose (target ≈0.2–0.5 IU/mL)', [(VX, VW, 352.4)], size=10.0, minsize=9.0)

# ---- tabla 17.4 (ES pdf 282 / EN pdf 283, Tj) ----
add(ES, 282, 'Tj', [('IMC ≥ 40 kg/m²', 80.0, 389.1)], 'IMC 40–49,9 kg/m²', [(80.0, 100.0, 389.1)], size=8.7, minsize=7.5)
add(ES, 282, 'Tj', [('Puede considerarse 60 mg cada 12 h. En pacientes de alto riesgo se propone 40', 185.0, 371.8),
                    ('mg/12 h con IMC < 50 y 60 mg/12 h con IMC > 50 [25,26].', 185.0, 361.0)],
    '60 mg cada 12 h. Ningún esquema ha mostrado ventaja en TVP, TEP ni sangrado: sin respaldo en desenlaces clínicos [25–27].',
    [(185.0, 326.0, 371.8), (185.0, 326.0, 361.0)], size=8.7, minsize=7.5)
add(EN, 283, 'Tj', [('BMI ≥ 40 kg/m²', 80.0, 553.8)], 'BMI 40–49.9 kg/m²', [(80.0, 100.0, 553.8)], size=8.7, minsize=7.5)
add(EN, 283, 'Tj', [('60 mg every 12 h may be considered. In high-risk patients, 40 mg/12 h is proposed', 185.0, 536.5),
                    ('for BMI < 50 and 60 mg/12 h for BMI > 50 [25,26].', 185.0, 525.7)],
    '60 mg every 12 h. No regimen has shown an advantage in DVT, PE, or bleeding: no support from clinical outcomes [25–27].',
    [(185.0, 326.0, 536.5), (185.0, 326.0, 525.7)], size=8.7, minsize=7.5)
