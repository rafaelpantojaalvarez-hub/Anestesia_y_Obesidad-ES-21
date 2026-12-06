# -*- coding: utf-8 -*-
"""Genera calculadora_dosis.html (página única, sin internet, sin servidor) a partir de tools/dosis/dosis_v78.json + calc.js.
Uso: python3 -I generar_web.py"""
import json, os, re, sys
AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(AQUI, '..'))
import flujo_dosis as F          # catálogo, alias, limpieza de texto (cambia el directorio a tools/dosis)
C = F.C
def limpia(x): return F._limpia(x)
def nota(e): return limpia(e['fuente']['es'][3]) if e.get('tabla') == '8.2' and len(e['fuente']['es']) > 3 else ''
def cita(e): return 'Libro v78, cap. %s, tabla %s, pág. %s' % (e['capitulo'], e['tabla'], ','.join(map(str, e['pags_impresas']['es'])))
DRUGS = []
for cat, lst in F.CAT.items():
    for i, nom, al in lst:
        e = C.DATOS[i]
        DRUGS.append(dict(id=i, nombre=nom, cat=cat, alias=al, peso=e['peso'], regimenes=e['regimenes'], calc=bool(e.get('calc')), nota=nota(e),
                          txt=limpia(e['fuente']['es'][1]) if not e.get('calc') and len(e['fuente']['es']) > 1 else '', cita=cita(e)))
ENOX = {i: dict(nombre=e['farmaco']['es'], regimenes=e['regimenes'], cita=cita(e)) for i, e in C.DATOS.items() if 'enoxaparina' in i and e.get('calc')}
DRUGS.append(dict(id='ENOX', nombre='Enoxaparina', cat='Profilaxis', alias=['enoxaparina', 'enoxaparin'], peso=[], regimenes=[], calc=True, nota='', txt='', cita='cap. 4, 16 y 17'))
data = json.dumps(dict(drugs=DRUGS, enox=ENOX, aviso=(C.AVISO_VALIDADO if C.todo_validado() else C.AVISO)), ensure_ascii=False)
calcjs = open(os.path.join(AQUI, 'calc.js'), encoding='utf-8').read()
html = open(os.path.join(AQUI, 'plantilla.html'), encoding='utf-8').read().replace('/*DATA*/', 'var DATA = ' + data + ';').replace('/*CALC*/', calcjs)
open(os.path.join(AQUI, 'calculadora_dosis.html'), 'w', encoding='utf-8').write(html)
print('calculadora_dosis.html: %d KB, %d fármacos' % (len(html) // 1024, len(DRUGS)))

# versión para publicar como Artifact: sin doctype/html/head/body (los pone la plataforma), sin botón de impresión (window.print no funciona allí)
m_style = re.search(r'<style>.*?</style>', html, re.S).group(0)
body = re.search(r'<body>(.*)</body>', html, re.S).group(1)
body = re.sub(r'<div class="noprint" style="margin-top:10px"><button class="sec" onclick="window.print\(\)">.*?</button></div>', '', body)
art = '<title>Calculadora Anestesia y Obesidad</title>\n<meta name="claude:viewport-fit-sides" content="cover">\n' + m_style + '\n' + body
open(os.path.join(AQUI, 'calculadora_dosis_artifact.html'), 'w', encoding='utf-8').write(art)
print('artifact: %d KB' % (len(art) // 1024))
