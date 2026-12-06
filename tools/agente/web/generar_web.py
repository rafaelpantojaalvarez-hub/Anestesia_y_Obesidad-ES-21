# -*- coding: utf-8 -*-
"""Genera calculadora_dosis.html (página única, sin internet, sin servidor) a partir de tools/dosis/dosis_v78.json + calc.js.
Uso: python3 -I generar_web.py"""
import json, os, re, sys
AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(AQUI, '..'))
import flujo_dosis as F          # catálogo, alias, limpieza de texto (cambia el directorio a tools/dosis)
C = F.C
def limpia(x): return F._limpia(x)
def nota(e, l): return limpia(e['fuente'][l][3]) if e.get('tabla') == '8.2' and len(e['fuente'][l]) > 3 else ''
def cita(e, l):
    p = ','.join(map(str, e['pags_impresas'][l]))
    return ('Libro v78, cap. %s, tabla %s, pág. %s' if l == 'es' else 'Book v78, ch. %s, table %s, p. %s') % (e['capitulo'], e['tabla'], p)
EN_NOMBRE = {'14.2/lidocaina': 'Lidocaine (IV)', '14.2/remimazolam_induccion': 'Remimazolam (induction)'}
NOCALC = {   # fármacos sin cálculo por peso: texto del libro por columna (bolo / mantenimiento)
    '8.2/midazolam': lambda e, l: (limpia(e['fuente'][l][1]), '—'),
    '14.2/remimazolam_induccion': lambda e, l: (limpia(e['fuente'][l][2]), limpia(e['fuente'][l][3])),
}
DRUGS = []
for cat, lst in F.CAT.items():
    for i, nom, al in lst:
        e = C.DATOS[i]
        nc = None
        if not e.get('calc'):
            nc = {'bolo': {}, 'mant': {}}
            for l in ('es', 'en'): nc['bolo'][l], nc['mant'][l] = NOCALC[i](e, l)
        DRUGS.append(dict(id=i, nombre=dict(es=nom, en=EN_NOMBRE.get(i, e['farmaco']['en'])), cat=cat, alias=al + [e['farmaco']['en']], peso=e['peso'], regimenes=e['regimenes'], calc=bool(e.get('calc')),
                          nota=dict(es=nota(e, 'es'), en=nota(e, 'en')), nocalc=nc, cita=dict(es=cita(e, 'es'), en=cita(e, 'en'))))
ENOX = {i: dict(nombre=dict(es=e['farmaco']['es'], en=e['farmaco']['en']), regimenes=e['regimenes'], cita=dict(es=cita(e, 'es'), en=cita(e, 'en'))) for i, e in C.DATOS.items() if 'enoxaparina' in i and e.get('calc')}
DRUGS.append(dict(id='ENOX', nombre=dict(es='Enoxaparina', en='Enoxaparin'), cat='Profilaxis', alias=['enoxaparina', 'enoxaparin'], peso=[], regimenes=[], calc=True, nota=dict(es='', en=''), nocalc=None, cita=dict(es='cap. 4, 16 y 17', en='ch. 4, 16 and 17')))
AVISO_EN = ('Book v78 doses transcribed and reviewed by two anesthesiologists (Dec 5, 2026). Quick guidance, always under operator verification: the anesthetic-surgical event is dynamic. Confirm with the prescribing information and clinical judgment.'
            if C.todo_validado() else 'NOT CLINICALLY VALIDATED: transcription of book v78 pending review by two anesthesiologists. Confirm with the prescribing information and clinical judgment.')
data = json.dumps(dict(drugs=DRUGS, enox=ENOX, aviso=dict(es=(C.AVISO_VALIDADO if C.todo_validado() else C.AVISO), en=AVISO_EN)), ensure_ascii=False)
calcjs = open(os.path.join(AQUI, 'calc.js'), encoding='utf-8').read()
base = open(os.path.join(AQUI, 'plantilla.html'), encoding='utf-8').read().replace('/*DATA*/', 'var DATA = ' + data + ';').replace('/*CALC*/', calcjs)
def limpiar(h): return h.replace('<!--ENSAYO_BANNER-->', '').replace('<!--ENSAYO_HTML-->', '').replace('<!--ENSAYO_HEAD-->', '').replace('/*ENSAYO_JS*/', '')
html = limpiar(base)
open(os.path.join(AQUI, 'calculadora_dosis.html'), 'w', encoding='utf-8').write(html)
print('calculadora_dosis.html: %d KB, %d fármacos' % (len(html) // 1024, len(DRUGS)))

# versión para publicar como Artifact: sin doctype/html/head/body (los pone la plataforma), sin botón de impresión (window.print no funciona allí)
m_style = re.search(r'<style>.*?</style>', html, re.S).group(0)
body = re.search(r'<body>(.*)</body>', html, re.S).group(1)
body = re.sub(r'<div class="noprint" style="margin-top:10px"><button class="sec" onclick="window.print\(\)">.*?</button></div>', '', body)
art = '<title>Calculadora Anestesia y Obesidad</title>\n<meta name="claude:viewport-fit-sides" content="cover">\n' + m_style + '\n' + body
open(os.path.join(AQUI, 'calculadora_dosis_artifact.html'), 'w', encoding='utf-8').write(art)
print('artifact: %d KB' % (len(art) // 1024))

# ---- versión de ENSAYO PERSONAL (descargable: Mac / iPhone): con registro de casos, banner de "no pública" y metadatos de app web ----
ens_head = ('<meta name="apple-mobile-web-app-capable" content="yes"><meta name="mobile-web-app-capable" content="yes">'
            '<meta name="apple-mobile-web-app-title" content="Calc. Anestesia"><meta name="apple-mobile-web-app-status-bar-style" content="default">'
            '<meta name="theme-color" content="#0b5cab"><meta name="robots" content="noindex,nofollow">')
import base64
def b64(n): return 'data:image/png;base64,' + base64.b64encode(open(os.path.join(AQUI, 'assets_privados', n), 'rb').read()).decode()
ens_head += ('<link rel="icon" type="image/png" sizes="32x32" href="%s"><link rel="icon" type="image/png" sizes="64x64" href="%s">'
             '<link rel="apple-touch-icon" sizes="180x180" href="%s"><link rel="icon" type="image/png" sizes="512x512" href="%s">') % (b64('icono_32.png'), b64('icono_64.png'), b64('icono_180.png'), b64('icono_512.png'))
ens_logo = '<div style="background:#fff;border-radius:14px;padding:8px 12px;margin-bottom:10px;text-align:center"><img src="%s" alt="AI Anesthesia &amp; Obesity · Calculadora médica" style="max-width:min(100%%,420px);height:auto"></div>' % b64('logo_encabezado.png')
ens_banner = ens_logo + '<div class="aviso">VERSIÓN DE ENSAYO PERSONAL — no es pública. Uso exclusivo del autor y colaboradores mientras no se obtengan los permisos regulatorios.</div>'
ens = (base.replace('<!--ENSAYO_HEAD-->', ens_head).replace('<!--ENSAYO_BANNER-->', ens_banner)
           .replace('<!--ENSAYO_HTML-->', open(os.path.join(AQUI, 'ensayo_html.txt'), encoding='utf-8').read())
           .replace('/*ENSAYO_JS*/', open(os.path.join(AQUI, 'ensayo_js.txt'), encoding='utf-8').read())
           
           .replace('<h1 data-t="h1">IA de Anestesia y Obesidad · Calculadora de dosis</h1>', '<h1 style="position:absolute;left:-9999px">Calculadora IA de Anestesia y Obesidad</h1>')
           .replace('<title>IA de Anestesia y Obesidad · Calculadora de dosis</title>', '<title>Calculadora IA de Anestesia y Obesidad</title>'))
open(os.path.join(AQUI, 'Calculadora_IA_Anestesia_y_Obesidad.html'), 'w', encoding='utf-8').write(ens)
print('ensayo: %d KB' % (len(ens) // 1024))

# ---- versión de ensayo PERSONAL para publicar como Artifact PRIVADO (con logo): se guarda en assets_privados/ (no se versiona) ----
m_style2 = re.search(r'<style>.*?</style>', ens, re.S).group(0)
body2 = re.search(r'<body>(.*)</body>', ens, re.S).group(1)
body2 = re.sub(r'<div class="noprint" style="margin-top:10px"><button class="sec" onclick="window.print\(\)">.*?</button></div>', '', body2)
body2 = body2.replace('<button class="sec" id="e_csv" type="button">Descargar CSV</button>', '<button class="sec" id="e_csv" type="button" hidden>Descargar CSV</button>')   # en Artifact las descargas están bloqueadas: se usa «Copiar CSV»
art2 = '<title>Calculadora IA Anestesia y Obesidad</title>\n<meta name="claude:viewport-fit-sides" content="cover">\n' + m_style2 + '\n' + body2
open(os.path.join(AQUI, 'assets_privados', 'calculadora_ensayo_artifact.html'), 'w', encoding='utf-8').write(art2)
print('artifact ensayo: %d KB' % (len(art2) // 1024))
