# -*- coding: utf-8 -*-
"""Corpus v106 (21-dic-2026) = corpus v105 + ACOD ampliado: página A1.10 con 3 filas nuevas (cuándo y a quién, metaanálisis, datos poblacionales),
§17.8.4 corregido (la ISTH 2021 ya no limita rivaroxabán/apixabán por IMC o peso). Mismas páginas que la v105.
Uso (raíz del repo): python3 -I tools/anexo_ia/build_corpus_v106.py ES_v106.pdf EN_v106.pdf ; luego python3 -I tools/agente/buscador.py --indexar"""
import json, os, re, sys, subprocess
RAIZ = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..')
SRC = os.path.join(RAIZ, 'corpus', 'v105'); DST = os.path.join(RAIZ, 'corpus', 'v106'); os.makedirs(DST, exist_ok=True)
PDF = {'es': sys.argv[1], 'en': sys.argv[2]}; PG = {'es': 327, 'en': 328}
# filas nuevas: se leen de tools/v106/doac_page.py (fuente única)
src = open(os.path.join(RAIZ, 'tools', 'v106', 'doac_page.py'), encoding='utf-8').read().split('D = ES if')[0]
sys.argv = ['x', 'es', 'o', 'f']; ns = {'__file__': os.path.join(RAIZ, 'tools', 'v106', 'doac_page.py')}; exec(src, ns)
NEW = {'es': [r for r in ns['ES']['rows'] if r[0] in ('Cuándo y a quién', 'Metaanálisis', 'Datos poblacionales')],
       'en': [r for r in ns['EN']['rows'] if r[0] in ('When and in whom', 'Meta-analyses', 'Population data')]}
LBL = {'es': ('Tema', 'Qué se sabe', 'Fuente'), 'en': ('Topic', 'What is known', 'Source')}
SUB = {'es': [('sobre todo tras el bypass gástrico; la ISTH tampoco los recomienda con IMC > 40 o peso > 120 kg y exige medir niveles si se usan [28].',
               'sobre todo tras el bypass gástrico [28]. La ISTH (2021) ya no limita el rivaroxabán ni el apixabán por IMC o peso, pero no los recomienda en el posoperatorio agudo.'),
              ('si se requiere profilaxis prolongada por riesgo alto de TVP y TEP, HBPM subcutánea esas 4 semanas', 'si se requiere profilaxis prolongada, HBPM esas 4 semanas')],
       'en': [('especially after gastric bypass; ISTH guidelines also do not recommend them with BMI > 40 or weight > 120 kg and require measuring levels if they are used [28].',
               'especially after gastric bypass [28]. ISTH (2021) no longer limits rivaroxaban or apixaban by BMI or weight, but does not recommend them in the acute postoperative period.'),
              ('if prolonged prophylaxis is needed because of high risk of DVT and PE, give subcutaneous LMWH for those 4 weeks', 'if prolonged prophylaxis is needed, give LMWH for those 4 weeks')]}
n = {}
for lang in ('es', 'en'):
    pt = subprocess.run(['pdftotext', '-f', str(PG[lang]), '-l', str(PG[lang]), '-layout', PDF[lang], '-'], capture_output=True, text=True, timeout=120).stdout.strip()
    for fn in ('corpus_%s.jsonl' % lang, 'paginas_%s.jsonl' % lang):
        out = []
        for l in open(os.path.join(SRC, fn), encoding='utf-8'):
            d = json.loads(l)
            if 'id' in d: d['id'] = d['id'].replace('-v105-', '-v106-'); d['libro'] = 'v106'
            t = d['texto']
            for a, b in SUB[lang]:
                if a in t: t = t.replace(a, b); n[(fn, 'sub')] = n.get((fn, 'sub'), 0) + 1
            if fn.startswith('paginas') and d.get('pdf_pag') == PG[lang]:
                t = pt; n[(fn, 'pag')] = 1
            d['texto'] = t
            if fn.startswith('corpus') and d['id'].endswith('anexo-a110-05'):
                pre = t.split('\nTema:' if lang == 'es' else '\nTopic:')[0]
                for k, row in enumerate(NEW[lang]):
                    e = dict(d); e['id'] = d['id'].replace('a110-05', 'a110-04%s' % 'bcd'[k])
                    e['texto'] = '%s\n%s: %s | %s: %s | %s: %s' % (pre, LBL[lang][0], row[0], LBL[lang][1], row[1], LBL[lang][2], row[2])
                    out.append(json.dumps(e, ensure_ascii=False)); n[(fn, 'fila')] = n.get((fn, 'fila'), 0) + 1
            out.append(json.dumps(d, ensure_ascii=False))
        open(os.path.join(DST, fn), 'w', encoding='utf-8').write('\n'.join(out) + '\n')
print(n)
