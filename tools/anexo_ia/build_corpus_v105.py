# -*- coding: utf-8 -*-
"""Corpus v105 (21-dic-2026) = corpus v104 + enoxaparina unificada por IMC (tablas 4.2 y 17.4): <40 = 40 mg/día; 40–49,9 = 40 mg c/12 h; ≥50 = 60 mg c/12 h (sin respaldo en desenlaces clínicos).
Mismas páginas que la v104. Uso (raíz del repo): python3 -I tools/anexo_ia/build_corpus_v105.py ; luego python3 -I tools/agente/buscador.py --indexar"""
import json, os, re, shutil
RAIZ = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..')
SRC = os.path.join(RAIZ, 'corpus', 'v104'); DST = os.path.join(RAIZ, 'corpus', 'v105'); os.makedirs(DST, exist_ok=True)
T42 = {'es': '\n| Escenario | Esquema usado con frecuencia (enoxaparina) |\n| IMC < 40 kg/m² | 40 mg SC una vez al día |\n| IMC 40–49,9 kg/m² | 40 mg SC cada 12 horas |\n| IMC ≥ 50 kg/m² | 60 mg SC cada 12 horas (sin respaldo en desenlaces clínicos) |\n| Insuficiencia renal (ClCr < 30 mL/min) | Reducir la dosis o usar heparina no fraccionada; considerar anti-Xa |\n| Pacientes de muy alto riesgo | Dosis ajustada por anti-Xa (meta ≈0,2–0,5 UI/mL) |',
       'en': '\n| Scenario | Regimen frequently used (enoxaparin) |\n| BMI < 40 kg/m² | 40 mg SC once daily |\n| BMI 40–49.9 kg/m² | 40 mg SC every 12 hours |\n| BMI ≥ 50 kg/m² | 60 mg SC every 12 hours (no support from clinical outcomes) |\n| Renal failure (CrCl < 30 mL/min) | Reduce the dose or use unfractionated heparin; consider anti-Xa |\n| Very-high-risk patients | Anti-Xa-adjusted dose (target ≈0.2–0.5 IU/mL) |'}
SUB = {'es': [('| IMC ≥ 40 kg/m² | Enoxaparina 40 mg cada 12 h [24,25]. |', '| IMC 40–49,9 kg/m² | Enoxaparina 40 mg cada 12 h [24,25]. |'),
              ('| IMC ≥ 50 kg/m² | Puede considerarse 60 mg cada 12 h. En pacientes de alto riesgo se propone 40 mg/12 h con IMC < 50 y 60 mg/12 h con IMC > 50 [25,26]. |',
               '| IMC ≥ 50 kg/m² | 60 mg cada 12 h. Ningún esquema ha mostrado ventaja en TVP, TEP ni sangrado: sin respaldo en desenlaces clínicos [25–27]. |')],
       'en': [('| BMI ≥ 40 kg/m² | Enoxaparin 40 mg every 12 h [24,25]. |', '| BMI 40–49.9 kg/m² | Enoxaparin 40 mg every 12 h [24,25]. |'),
              ('| BMI ≥ 50 kg/m² | 60 mg every 12 h may be considered. In high-risk patients, 40 mg/12 h is proposed for BMI < 50 and 60 mg/12 h for BMI > 50 [25,26]. |',
               '| BMI ≥ 50 kg/m² | 60 mg every 12 h. No regimen has shown an advantage in DVT, PE, or bleeding: no support from clinical outcomes [25–27]. |')]}
CAP42 = {'es': 'seguir el protocolo institucional.', 'en': 'follow the institutional protocol.'}
n = {}
for lang in ('es', 'en'):
    for fn in ('corpus_%s.jsonl' % lang, 'paginas_%s.jsonl' % lang):
        out = []
        for l in open(os.path.join(SRC, fn), encoding='utf-8'):
            d = json.loads(l)
            if 'id' in d: d['id'] = d['id'].replace('-v104-', '-v105-'); d['libro'] = 'v105'
            t = d['texto']
            for a, b in SUB[lang]:
                if a in t: t = t.replace(a, b); n[(fn, 'sub')] = n.get((fn, 'sub'), 0) + 1
            if d.get('tipo') != 'indice' and re.search(r'(TABLA|TABLE) 4\.2\.', t) and 'Escenario' not in t and 'Scenario' not in t:
                m = re.search(r'((?:TABLA|TABLE) 4\.2\.[^\n]*)', t)
                t = t[:m.end()] + T42[lang] + t[m.end():]; n[(fn, 't42')] = n.get((fn, 't42'), 0) + 1
            d['texto'] = t
            out.append(json.dumps(d, ensure_ascii=False))
        open(os.path.join(DST, fn), 'w', encoding='utf-8').write('\n'.join(out) + '\n')
print(n)
