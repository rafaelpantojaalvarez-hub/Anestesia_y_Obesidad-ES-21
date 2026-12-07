# -*- coding: utf-8 -*-
"""Genera chat_artifact.html (Fase A): chat con el libro incrustado + calculadoras como herramientas. No modifica la calculadora.
Uso: python3 -I generar_chat.py   (requiere haber corrido generar_web.py antes para tener el DATA vigente: se reconstruye igual aquí)"""
import json, os, re, subprocess, sys
AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(AQUI, '..'))
import buscador as B
# DATA de la calculadora (mismo que generar_web.py): se toma de la página ya generada
cal = open(os.path.join(AQUI, 'calculadora_dosis.html'), encoding='utf-8').read()
m = re.search(r'var DATA = (\{.*?\});\n', cal, re.S)
assert m, 'no se encontró DATA en calculadora_dosis.html'
DATA = m.group(1)
corpus = []
for l in ('es', 'en'):
    for ln in open(os.path.join(B.CORPUS, 'corpus_%s.jsonl' % l), encoding='utf-8'):
        c = json.loads(ln)
        if c['tipo'] == 'indice': continue
        h = dict(lang=l, capitulo=c['capitulo'], seccion=c['seccion'], titulo=c['titulo_seccion'], subseccion=c['subseccion'], pdf_pags=json.dumps(c['pdf_pags']), impr=json.dumps(c['pags_impresas']), tipo=c['tipo'])
        corpus.append([c['id'], l, B.cita(h), c['tipo'], c['texto']])
calc = open(os.path.join(AQUI, 'calc.js'), encoding='utf-8').read()
js = open(os.path.join(AQUI, 'chat.js'), encoding='utf-8').read()
html = (open(os.path.join(AQUI, 'plantilla_chat.html'), encoding='utf-8').read()
        .replace('/*DATA*/', 'var DATA = ' + DATA + ';\nvar CORPUS = ' + json.dumps(corpus, ensure_ascii=False, separators=(',', ':')) + ';')
        .replace('/*CALC*/', calc).replace('/*CHATJS*/', js))
open(os.path.join(AQUI, 'chat_artifact.html'), 'w', encoding='utf-8').write(html)
print('chat_artifact.html: %d KB, %d fragmentos' % (len(html) // 1024, len(corpus)))
