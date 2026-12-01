# -*- coding: utf-8 -*-
# Sustituye el capitulo 16 de un libro ya integrado (v65 o posterior) por una version con distinto numero de paginas
# y reajusta: cabeceras de los capitulos 17, 18 y Siglas, indice general (pag. 15 y continuacion) e indice de tablas.
# Uso: python3 -I integrate_grow.py LANG base.pdf cap16.pdf SALIDA.pdf
import sys, re, io, json, subprocess
SCR = '/tmp/claude-0/-home-user-Anestesia-y-Obesidad-ES-21/502ba37a-38d7-5840-85ea-e54864412c7c/scratchpad'
sys.path.insert(0, SCR)
from pypdf import PdfReader, PdfWriter
from pypdf.generic import NumberObject, NameObject
from reportlab.pdfgen import canvas
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
pdfmetrics.registerFont(TTFont('Pag', SCR + '/fonts/pagella-regular.ttf'))
H = 841.89
lang, src, chap, dst = sys.argv[1:5]
ES = lang == 'es'
R18 = '/home/user/Anestesia_y_Obesidad-ES-21/tools/capitulo18/out/ch18_%s' % lang
if ES:
    C = dict(A16=252, off=38, first16=215, first17=235, x0=76.3, xs=92.9, xt=120.2, dots_end=483.1, pr=517.0, ref15_top=280.55,
             t16="La paciente obstétrica con obesidad", t17=["Cuidados posanestésicos, criterios de alta y tromboprofilaxis", "en el paciente con obesidad"],
             t18="Seguridad en anestesia en el paciente con obesidad",
             s16=["Por qué un capítulo obstétrico","Fisiología: embarazo más obesidad","Evaluación preanestésica y planificación","Analgesia del trabajo de parto","Anestesia para cesárea","Anestesia general y vía aérea obstétrica","Fármacos de uso obstétrico: uterotónicos y antibióticos","Analgesia posoperatoria y recuperación","Tromboprofilaxis posparto","Situaciones especiales","Caso clínico"],
             s17=["Principios generales","Estratificación del riesgo antes del alta de la URPA","Consideraciones ventilatorias","Consideraciones cardiovasculares","Consideraciones analgésicas y quirúrgicas","Criterios de alta de la URPA a la sala","Alta el mismo día","Tromboprofilaxis tras la cirugía bariátrica","Trombosis portomesentérica","Caso clínico"],
             s18=["La obesidad como problema de seguridad del paciente y del sistema","Lo que enseñan las auditorías y los registros","Factores humanos, trabajo en equipo y cultura de seguridad","Infraestructura, equipamiento y seguridad del personal","Riesgos específicos y defensas del sistema","Situaciones especiales","Período posoperatorio: traspaso, vigilancia y fallo en el rescate","Medición, aprendizaje y acreditación","Ética, sesgo por peso, divulgación y participación del paciente","Lista de verificación de seguridad perioperatoria","Casos clínicos"],
             ref="Referencias", tail="Siglas", idx_title="ÍNDICE GENERAL (CONTINUACIÓN)", y_first=533.0,
             tabs16=["Cambios fisiológicos del embarazo con obesidad y su implicación anestésica.","Lista de planificación anestésica antenatal en la gestante con obesidad.","Resumen de las técnicas neuroaxiales de parto en la gestante con obesidad.","Vasopresores profilácticos tras la espinal para cesárea en los estudios revisados.","Plan de vía aérea en la cesárea con anestesia general en la gestante con obesidad.","Enoxaparina profiláctica según el peso, tal como la resume la revisión (guía del RCOG)."],
             short18={2: "Adaptación de las medidas de seguridad a entornos de recursos limitados."})
else:
    C = dict(A16=253, off=41, first16=213, first17=231, x0=84.2, xs=100.8, xt=128.9, dots_end=491.0, pr=516.2, ref15_top=302.67,
             t16="The Obstetric Patient with Obesity", t17=["Postanesthesia Care, Discharge Criteria, and", "Thromboprophylaxis in the Patient with Obesity"],
             t18="Safety in Anesthesia for the Patient with Obesity",
             s16=["Why an Obstetric Chapter","Physiology: Pregnancy Plus Obesity","Preanesthetic Assessment and Planning","Labor Analgesia","Anesthesia for Cesarean Delivery","General Anesthesia and the Obstetric Airway","Obstetric Drugs: Uterotonics and Antibiotics","Postoperative Analgesia and Recovery","Postpartum Thromboprophylaxis","Special Situations","Clinical Case"],
             s17=["General Principles","Risk Stratification Before PACU Discharge","Ventilatory Considerations","Cardiovascular Considerations","Analgesic and Surgical Considerations","Criteria for Discharge from the PACU to the Ward","Same-Day Discharge","Thromboprophylaxis After Bariatric Surgery","Portomesenteric Vein Thrombosis","Clinical Case"],
             s18=["Obesity as a Patient and System Safety Problem","What Audits and Registries Teach","Human Factors, Teamwork, and Safety Culture","Infrastructure, Equipment, and Staff Safety","Specific Risks and System Defenses","Special Situations","The Postoperative Period: Handover, Surveillance, and Failure to Rescue","Measurement, Learning, and Accreditation","Ethics, Weight Bias, Disclosure, and Patient Engagement","Perioperative Safety Checklist","Clinical Cases"],
             ref="References", tail="Abbreviations", idx_title="CONTENTS (CONTINUED)", y_first=494.5,
             tabs16=["Physiological changes of pregnancy with obesity and their anesthetic implications.","Antenatal anesthetic planning checklist in the pregnant patient with obesity.","Summary of neuraxial labor techniques in the pregnant patient with obesity.","Prophylactic vasopressors after spinal anesthesia for cesarean delivery in the studies reviewed.","Airway plan for cesarean delivery under general anesthesia in the pregnant patient with obesity.","Prophylactic enoxaparin by weight, as summarized by the review (RCOG guideline)."],
             short18={2: "Adaptation of safety measures to low-resource settings."})
A16 = C['A16']; N17 = 14; N18 = 18; NT = 2
chapr = PdfReader(chap); N16 = len(chapr.pages); assert N16 % 2 == 0
w0 = PdfReader(src); total = len(w0.pages)
# paginas actuales del capitulo 16 en el libro base: hasta la apertura del capitulo 17
def starts17(idx):
    t = subprocess.run(['pdftotext', '-f', str(idx + 1), '-l', str(idx + 1), src, '-'], capture_output=True, text=True, timeout=60).stdout
    return re.match(r'\s*(CAP[IÍ]TULO|CHAPTER) 17', t) is not None
A17 = A16 + 1
while not starts17(A17): A17 += 1
N16old = A17 - A16; delta = N16 - N16old
print('cap16 antiguo', N16old, 'nuevo', N16, 'delta', delta)
assert A17 + N17 + N18 + NT == total, (A17, total)
A18 = A17 + N17; AT = A18 + N18
toc16 = json.load(open(chap.replace('.pdf', '_toc.json'))); toc18 = json.load(open(R18 + '_toc.json'))

def words_bbox(pdf, pageno):
    out = subprocess.run(['pdftotext', '-bbox', '-f', str(pageno), '-l', str(pageno), pdf, '-'], capture_output=True, text=True, timeout=120).stdout
    return [(float(a), float(b), float(c), float(d), e) for a, b, c, d, e in re.findall(r'<word xMin="([\d.]+)" yMin="([\d.]+)" xMax="([\d.]+)" yMax="([\d.]+)">([^<]*)</word>', out)]
def overlay_page(page, fn):
    buf = io.BytesIO(); c = canvas.Canvas(buf, pagesize=(595.28, H)); fn(c); c.showPage(); c.save(); buf.seek(0)
    page.merge_page(PdfReader(buf).pages[0])
f = lambda t, s=10.9091: pdfmetrics.stringWidth(t, 'Pag', s)
def dots(c, x1, x2, y):
    c.setFont('Pag', 10.9091); x = x1
    while x < x2: c.drawString(x, y, '.'); x += 4.35

# --- datos de paginas antes de tocar nada
hdr = {}
for idx in range(A17, total):
    ws = [x for x in words_bbox(src, idx + 1) if x[1] < 62 and re.fullmatch(r'\d{3}', x[4])]
    if ws: hdr[idx] = (min(x[0] for x in ws) - 1.5, max(x[2] for x in ws) + 1.5)
def pages17():
    pages = []
    for k in range(1, 11):
        for idx in range(A17, A17 + N17):
            t = subprocess.run(['pdftotext', '-layout', '-f', str(idx + 1), '-l', str(idx + 1), src, '-'], capture_output=True, text=True, timeout=60).stdout
            if re.search(r'(^|\s)17\.%d\.\s+[A-ZÁÉÍÓÚ][a-záéíóúñ]' % k, t): pages.append(idx + 1 - C['off']); break
        else: pages.append(None)
    ref = None
    for idx in range(A17, A17 + N17):
        t = subprocess.run(['pdftotext', '-layout', '-f', str(idx + 1), '-l', str(idx + 1), src, '-'], capture_output=True, text=True, timeout=60).stdout
        if re.search(r'^\s*(Referencias|References)\s*$', t, re.M): ref = idx + 1 - C['off']; break
    return pages, ref
p17, r17 = pages17(); print('cap17 actual', p17, r17)
assert None not in p17 and r17
w = PdfWriter(clone_from=src)
TOC0 = w.pages[14]; CONT = w.pages[15]; TL0 = w.pages[24]
# --- renumerar cabeceras de caps 17, 18 y Siglas
for idx in sorted(hdr):
    old = idx + 1 - C['off']; new = old + delta; x0, x1 = hdr[idx]
    def fn(c, x0=x0, x1=x1, new=new):
        c.setFillColorRGB(1, 1, 1); c.rect(x0, 779, x1 - x0, 20, stroke=0, fill=1)
        c.setFillColorRGB(0, 0, 0); c.setFont('Pag', 9.9626)
        if new % 2 == 1: c.drawRightString(519.2, 787, str(new))
        else: c.drawString(76.7, 787, str(new))
    overlay_page(w.pages[idx], fn)
print('cabeceras renumeradas', len(hdr))
# --- sustituir el capitulo 16
if delta or True:
    for i in range(N16): w.insert_page(chapr.pages[i], A16 + i)
    kids = w._root_object['/Pages']['/Kids']; K = list(kids)
    order = K[:A16 + N16] + K[A16 + N16 + N16old:]
    kids.clear()
    for k in order: kids.append(k)
    w._root_object['/Pages'][NameObject('/Count')] = NumberObject(len(order))
# --- indice general, pagina 15: capitulos 16 y 17
def chapter(c, y, num, titles, labs, secs, pages, refpage):
    step = 14.3
    c.setFont('Pag', 10.9091); c.setFillColorRGB(0, 0, 0)
    c.drawString(C['x0'], H - y, num); c.drawString(C['x0'] + 17.5, H - y, titles[0])
    if len(titles) == 2:
        y += step; c.drawString(C['x0'] + 17.5, H - y, titles[1]); xe = C['x0'] + 17.5 + f(titles[1])
    else: xe = C['x0'] + 17.5 + f(titles[0])
    dots(c, xe + 5, C['dots_end'], H - y); c.drawRightString(C['pr'], H - y, str(pages[0]))
    for lab, t, pgn in zip(labs, secs, pages):
        y += step; xt = max(C['xt'], C['xs'] + f(lab) + 3.5)
        c.drawString(C['xs'], H - y, lab); c.drawString(xt, H - y, t); dots(c, xt + f(t) + 5, C['dots_end'], H - y); c.drawRightString(C['pr'], H - y, str(pgn))
    y += step; c.drawString(C['xs'], H - y, C['ref']); dots(c, C['xs'] + f(C['ref']) + 4, C['dots_end'], H - y); c.drawRightString(C['pr'], H - y, str(refpage))
    return y
p16n = [toc16['16.%d.' % (i + 1)] for i in range(11)]; r16n = toc16['REF']
p17n = [x + delta for x in p17]; r17n = r17 + delta
y0 = C['ref15_top'] + 8.2 + 24.4
def toc15(c):
    c.setFillColorRGB(1, 1, 1); c.rect(C['x0'] - 8, H - 800, 480, 800 - (C['ref15_top'] + 14), stroke=0, fill=1)
    yy = chapter(c, y0, '16', [C['t16']], ['16.%d.' % (i + 1) for i in range(11)], C['s16'], p16n, r16n)
    chapter(c, yy + 24.4, '17', C['t17'], ['17.%d.' % (i + 1) for i in range(10)], C['s17'], p17n, r17n)
overlay_page(TOC0, toc15)
# --- continuacion: capitulo 18 y Siglas
def toc_cont(c):
    step = 14.3; y = 100.0
    c.setFillColorRGB(1, 1, 1); c.rect(C['x0'] - 8, H - 345, 480, 345 - 88, stroke=0, fill=1)
    c.setFillColorRGB(0, 0, 0); c.setFont('Pag', 10.9091)
    c.drawString(C['x0'], H - y, '18'); c.drawString(C['x0'] + 17.5, H - y, C['t18'])
    dots(c, C['x0'] + 17.5 + f(C['t18']) + 5, C['dots_end'], H - y); c.drawRightString(C['pr'], H - y, str(toc18['18.1.'] + delta))
    for i, t in enumerate(C['s18']):
        lab = '18.%d.' % (i + 1); y += step; xt = max(C['xt'], C['xs'] + f(lab) + 3.5)
        c.drawString(C['xs'], H - y, lab); c.drawString(xt, H - y, t); dots(c, xt + f(t) + 5, C['dots_end'], H - y); c.drawRightString(C['pr'], H - y, str(toc18[lab] + delta))
    y += step; c.drawString(C['xs'], H - y, C['ref']); dots(c, C['xs'] + f(C['ref']) + 4, C['dots_end'], H - y); c.drawRightString(C['pr'], H - y, str(toc18['REF'] + delta))
    y += 24.4; c.drawString(C['x0'], H - y, C['tail']); dots(c, C['x0'] + f(C['tail']) + 5, C['dots_end'], H - y)
    c.drawRightString(C['pr'], H - y, str(AT + 1 - C['off'] + delta))
overlay_page(CONT, toc_cont)
# --- indice de tablas
def tabpages(pdf, pat, n, first):
    out = []
    pgs = len(PdfReader(pdf).pages)
    for k in range(1, n + 1):
        for pi in range(pgs):
            t = subprocess.run(['pdftotext', '-f', str(pi + 1), '-l', str(pi + 1), pdf, '-'], capture_output=True, text=True, timeout=60).stdout
            if re.search(r'^(TABLA|TABLE) %s\.%d\.' % (pat, k), t, re.M | re.I): out.append(first + pi); break
    assert len(out) == n, out
    return out
pg16 = tabpages(chap, '16', 6, C['first16']); pg18 = [x + delta for x in tabpages(R18 + '.pdf', '18', 4, 249 if ES else 245)]
caps18 = [C['short18'].get(i + 1) or toc18['_tabs'][i] for i in range(4)]
def tabs(c):
    yf = C['y_first']
    c.setFillColorRGB(1, 1, 1); c.rect(70, H - 760, 460, 760 - (yf - 7), stroke=0, fill=1)
    c.setFillColorRGB(0, 0, 0); y = yf + 8.2
    def entry(lab, text, pgn, y):
        words = text.split(); lines = []; cur = ''
        for wd in words:
            t = (cur + ' ' + wd).strip()
            if f(t) > 365 and cur: lines.append(cur); cur = wd
            else: cur = t
        lines.append(cur)
        c.setFont('Pag', 10.9091); c.drawString(76.4, H - y, lab)
        for i, ln in enumerate(lines):
            if i: y += 14.2
            c.drawString(104.7, H - y, ln)
        dots(c, 104.7 + f(lines[-1]) + 4, 492.0, H - y); c.drawRightString(510.3, H - y, str(pgn))
        return y + 14.2
    for i, (t, pgn) in enumerate(zip(C['tabs16'], pg16)): y = entry('16.%d.' % (i + 1), t, pgn, y)
    y += 14.2
    for i, (t, pgn) in enumerate(zip(caps18, pg18)): y = entry('18.%d.' % (i + 1), t, pgn, y)
overlay_page(TL0, tabs)
w.write(dst); print('ok', dst, len(order))
