# -*- coding: utf-8 -*-
"""Genera corpus_v79.js (window.CORPUS_V79; nombre histórico, contenido = libro v105 desde corpus/v105) para la app publicada (archivo aparte, cargado antes del script principal).
Uso: python3 -I generar_corpus_js.py"""
import json, os, sys
AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(AQUI, '..'))
import buscador as B
corpus = []
for l in ('es', 'en'):
    for ln in open(os.path.join(B.CORPUS, 'corpus_%s.jsonl' % l), encoding='utf-8'):
        c = json.loads(ln)
        if c['tipo'] == 'indice': continue
        h = dict(lang=l, capitulo=c['capitulo'], seccion=c['seccion'], titulo=c['titulo_seccion'], subseccion=c['subseccion'], pdf_pags=json.dumps(c['pdf_pags']), impr=json.dumps(c['pags_impresas']), tipo=c['tipo'])
        corpus.append([c['id'], l, B.cita(h), c['tipo'], c['texto']])
s = json.dumps(corpus, ensure_ascii=False, separators=(',', ':')).replace('<', '\\u003c')
open(os.path.join(AQUI, 'corpus_v79.js'), 'w', encoding='utf-8').write('window.CORPUS_V79=' + s + ';\n')
print('corpus_v79.js: %d KB, %d fragmentos' % (len(s.encode()) // 1024, len(corpus)))
