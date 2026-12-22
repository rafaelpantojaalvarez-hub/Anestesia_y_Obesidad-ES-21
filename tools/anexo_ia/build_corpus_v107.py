# -*- coding: utf-8 -*-
"""Corpus v107 (22-dic-2026) = corpus v106 + ondansetrón NVPO: 4 mg, hasta 8 mg a elección del anestesiólogo, IV, dosis única antes de la inducción
(§7.2.6, §7.5, tablas A1.1 y A1.5). Mismas páginas que la v106.
Uso (raíz del repo): python3 -I tools/anexo_ia/build_corpus_v107.py ES_v107.pdf EN_v107.pdf ; luego python3 -I tools/agente/buscador.py --indexar"""
import json, os, sys, subprocess
RAIZ = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..')
SRC = os.path.join(RAIZ, 'corpus', 'v106'); DST = os.path.join(RAIZ, 'corpus', 'v107'); os.makedirs(DST, exist_ok=True)
PDF = {'es': sys.argv[1], 'en': sys.argv[2]}
PAGS = {'es': (145, 149, 320, 323), 'en': (145, 147, 321, 324)}
SUB = {'es': [
 ('el ondansetrón (8 mg, dosis única antes de la inducción) hace parte de la profilaxis de náuseas y vómitos, no de la de aspiración.',
  'ondansetrón 4 mg (hasta 8 mg, a elección del anestesiólogo) IV, dosis única antes de la inducción; es profilaxis de náuseas y vómitos, no de aspiración.'),
 ('y ondansetrón 8 mg antes de la inducción), y tres', 'y ondansetrón 4 mg, hasta 8 mg a elección del anestesiólogo, antes de la inducción), y tres'),
 ('Dosis orientativa: 8 mg IV, dosis única antes de la inducción.', 'Dosis orientativa: 4 mg IV; hasta 8 mg a elección del anestesiólogo. Dosis única antes de la inducción.'),
 ('Fármaco: Ondansetrón | Dosis orientativa: 8 mg IV. |', 'Fármaco: Ondansetrón | Dosis orientativa: 4 mg IV (hasta 8 mg). |')],
 'en': [
 ('ondansetron is now given as a single 8 mg dose before induction, as part of nausea and vomiting prophylaxis, not as aspiration prophylaxis.',
  'ondansetron 4 mg (up to 8 mg, at the anesthesiologist\u2019s discretion) IV, single dose before induction; it is nausea and vomiting prophylaxis, not aspiration prophylaxis.'),
 ('and ondansetron 8 mg before induction), and three', 'and ondansetron 4 mg, up to 8 mg at the anesthesiologist\u2019s discretion, before induction), and three'),
 ('Suggested dose: 8 mg IV, single dose before induction.', 'Suggested dose: 4 mg IV; up to 8 mg at the anesthesiologist\u2019s discretion. Single dose before induction.'),
 ('Drug: Ondansetron | Suggested dose: 8 mg IV. |', 'Drug: Ondansetron | Suggested dose: 4 mg IV (up to 8 mg). |')]}
n = {}
for lang in ('es', 'en'):
    pt = {p: subprocess.run(['pdftotext', '-f', str(p), '-l', str(p), '-layout', PDF[lang], '-'], capture_output=True, text=True, timeout=120).stdout.strip() for p in PAGS[lang]}
    for fn in ('corpus_%s.jsonl' % lang, 'paginas_%s.jsonl' % lang):
        out = []
        for l in open(os.path.join(SRC, fn), encoding='utf-8'):
            d = json.loads(l)
            if 'id' in d: d['id'] = d['id'].replace('-v106-', '-v107-'); d['libro'] = 'v107'
            t = d['texto']
            if fn.startswith('corpus'):
                for a, b in SUB[lang]:
                    if a in t: t = t.replace(a, b); n[(fn, a[:25])] = n.get((fn, a[:25]), 0) + 1
            elif d.get('pdf_pag') in pt:
                t = pt[d['pdf_pag']]; n[(fn, d['pdf_pag'])] = 1
            d['texto'] = t
            out.append(json.dumps(d, ensure_ascii=False))
        open(os.path.join(DST, fn), 'w', encoding='utf-8').write('\n'.join(out) + '\n')
for k, v in sorted(n.items(), key=str): print(k, v)
