# -*- coding: utf-8 -*-
"""Corpus v103 (20-dic-2026) = corpus v102 reetiquetado + decisión del autor: ondansetrón profiláctico (NVPO) 8 mg IV en dosis única ANTES de la inducción
(antes 4 mg al final de la cirugía). Cambia: 7.2.6 (antiemético), 7.5 (NVPO), A1.1 (fila ondansetrón) y A1.5 (fila ondansetrón). Páginas sin cambio (385 ES / 386 EN).
Mismos cambios que tools/v103/fix_body103.py en los PDF. Uso (raíz del repo): python3 -I tools/anexo_ia/build_corpus_v103.py ; luego buscador.py --indexar y generar_corpus_js.py / generar_anexo_js.py"""
import json, os, re, sys
AQUI = os.path.dirname(os.path.abspath(__file__)); RAIZ = os.path.join(AQUI, '..', '..')
SRC = os.path.join(RAIZ, 'corpus', 'v102'); DST = os.path.join(RAIZ, 'corpus', 'v103')
os.makedirs(DST, exist_ok=True)
D = re.DOTALL
ES = [
 (r'Antiemético: el ondansetrón se administra hoy al final de la cirugía como parte de la\s+profilaxis de náuseas y vómitos, no como profilaxis de aspiración\.',
  'Antiemético: el ondansetrón (8 mg, dosis única antes de la inducción) hace parte de la profilaxis de náuseas y vómitos, no de la de aspiración.'),
 (r'ondansetrón 4 mg al final\)', 'ondansetrón 8 mg antes de la inducción)'),
 (r'(Fármaco: Ondansetrón \| Dosis orientativa: )4 mg IV al final de la cirugía\.', r'\g<1>8 mg IV, dosis única antes de la inducción.'),
 (r'(Fármaco: Ondansetrón \| Dosis orientativa: )4 mg IV\. \| Momento: Final', r'\g<1>8 mg IV. | Momento: Preinducción'),
]
EN = [
 (r'Antiemetic: ondansetron is now given at the end of surgery as part of nausea and vom-?\s*iting prophylaxis, not as aspiration prophylaxis\.',
  'Antiemetic: ondansetron is now given as a single 8 mg dose before induction, as part of nausea and vomiting prophylaxis, not as aspiration prophylaxis.'),
 (r'ondansetron 4 mg at the\s+end\)', 'ondansetron 8 mg before induction)'),
 (r'(Drug: Ondansetron \| Suggested dose: )4 mg IV at the end of surgery\.', r'\g<1>8 mg IV, single dose before induction.'),
 (r'(Drug: Ondansetron \| Suggested dose: )4 mg IV\. \| Timing: End', r'\g<1>8 mg IV. | Timing: Before induction'),
]
tot = {}
for lang, REP in (('es', ES), ('en', EN)):
    for nom in ('corpus', 'paginas'):
        out = []
        for ln in open(os.path.join(SRC, '%s_%s.jsonl' % (nom, lang)), encoding='utf-8'):
            c = json.loads(ln)
            if nom == 'corpus': c['libro'] = 'v103'; c['id'] = c['id'].replace('-v102-', '-v103-')
            t = c['texto']
            for i, (pat, rep) in enumerate(REP):
                t, n = re.subn(pat, rep, t, flags=D)
                if n: tot[(lang, nom, i)] = tot.get((lang, nom, i), 0) + n
            c['texto'] = t; out.append(c)
        with open(os.path.join(DST, '%s_%s.jsonl' % (nom, lang)), 'w', encoding='utf-8') as fh:
            for c in out: fh.write(json.dumps(c, ensure_ascii=False) + '\n')
falta = [(l, i) for l in ('es', 'en') for i in range(4) if (l, 'corpus', i) not in tot]
for k in sorted(tot): print(k, tot[k])
if falta: print('SIN COINCIDENCIAS en corpus:', falta); sys.exit(1)
print('corpus v103 listo')
