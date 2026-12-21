# -*- coding: utf-8 -*-
"""Genera anexo_a1.js (window.ANEXO_A1): filas de dosis del vademécum A1 del Anexo IA (libro v105), ES y EN,
para que la calculadora publicada las reconozca como LIBRO v95 y no como fuente externa.
Uso: python3 -I generar_anexo_js.py"""
import json, os, re
AQUI = os.path.dirname(os.path.abspath(__file__))
RAIZ = os.path.join(AQUI, '..', '..', '..')
DOSIS = ('Dosis orientativa', 'Suggested dose')
out = {'es': [], 'en': []}
for l in ('es', 'en'):
    for ln in open(os.path.join(RAIZ, 'corpus', 'v105', 'corpus_%s.jsonl' % l), encoding='utf-8'):
        c = json.loads(ln)
        if '-anexo-' not in c['id']: continue
        t = c['texto']
        m = re.match(r'(Tabla|Table) (A1\.\d+)\.[^\n]*\n(.*)$', t, re.S)
        if not m: continue
        f = {}
        for p in m.group(3).split(' | '):
            k, _, v = p.partition(': ')
            f[k.strip()] = v.strip()
        ks = list(f)
        dk = [k for k in ks if k in DOSIS]
        if not dk: continue
        out[l].append({'tabla': m.group(2), 'pag': c['pags_impresas'][0], 'nombre': f[ks[0]], 'dosis': f[dk[0]],
                       'campos': [[k, f[k]] for k in ks[1:] if k not in DOSIS]})
s = json.dumps(out, ensure_ascii=False, separators=(',', ':')).replace('<', '\\u003c')
open(os.path.join(AQUI, 'anexo_a1.js'), 'w', encoding='utf-8').write('window.ANEXO_A1=' + s + ';\n')
print('anexo_a1.js: ES %d filas, EN %d filas' % (len(out['es']), len(out['en'])))
for l in out: print(l, sorted(set(r['tabla'] for r in out[l])), [r['nombre'] for r in out[l]])
