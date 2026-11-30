# -*- coding: utf-8 -*-
# Sustituye el capitulo 18 (Seguridad en anestesia) de la v62 por la version nueva (SEIPS 2.0, Safety-II, etc.),
# renumera las Siglas, reescribe el indice general (pagina de continuacion) y la lista de tablas.
# Uso: python3 -I integrate18.py LANG v62.pdf cap18.pdf SALIDA.pdf
import sys, re, io, json, subprocess
SCR = '/tmp/claude-0/-home-user-Anestesia-y-Obesidad-ES-21/502ba37a-38d7-5840-85ea-e54864412c7c/scratchpad'
sys.path.insert(0, SCR)
from pypdf import PdfReader, PdfWriter
from reportlab.pdfgen import canvas
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
pdfmetrics.registerFont(TTFont('Pag', SCR + '/fonts/pagella-regular.ttf'))
H = 841.89
lang, src, chap, dst = sys.argv[1:5]
ES = lang == 'es'
if ES:
    C = dict(A=286, nold=10, ntail=2, off=38, first=249, x0=76.3, xs=92.9, xt=120.2, dots_end=483.1, pr=517.0,
             t18="Seguridad en anestesia en el paciente con obesidad", ref="Referencias", tail="Siglas", y_first=533.0,
             tabs16=["Cambios fisiológicos del embarazo con obesidad y su implicación anestésica.","Lista de planificación anestésica antenatal en la gestante con obesidad.","Resumen de las técnicas neuroaxiales de parto en la gestante con obesidad.","Vasopresores profilácticos tras la espinal para cesárea en los estudios revisados.","Plan de vía aérea en la cesárea con anestesia general en la gestante con obesidad.","Enoxaparina profiláctica según el peso, tal como la resume la revisión (guía del RCOG)."],
             pg16=[217,218,220,222,224,228],
             short={1: None, 2: "Adaptación de las medidas de seguridad a entornos de recursos limitados.", 3: None, 4: None},
             s18=["La obesidad como problema de seguridad del paciente y del sistema","Lo que enseñan las auditorías y los registros","Factores humanos, trabajo en equipo y cultura de seguridad","Infraestructura, equipamiento y seguridad del personal","Riesgos específicos y defensas del sistema","Situaciones especiales","Período posoperatorio: traspaso, vigilancia y fallo en el rescate","Medición, aprendizaje y acreditación","Ética, sesgo por peso, divulgación y participación del paciente","Lista de verificación de seguridad perioperatoria","Casos clínicos"])
else:
    C = dict(A=285, nold=10, ntail=2, off=41, first=245, x0=84.2, xs=100.8, xt=128.9, dots_end=491.0, pr=516.2,
             t18="Safety in Anesthesia for the Patient with Obesity", ref="References", tail="Abbreviations", y_first=494.5,
             tabs16=["Physiological changes of pregnancy with obesity and their anesthetic implications.","Antenatal anesthetic planning checklist in the pregnant patient with obesity.","Summary of neuraxial labor techniques in the pregnant patient with obesity.","Prophylactic vasopressors after spinal anesthesia for cesarean delivery in the studies reviewed.","Airway plan for cesarean delivery under general anesthesia in the pregnant patient with obesity.","Prophylactic enoxaparin by weight, as summarized by the review (RCOG guideline)."],
             pg16=[215,216,218,220,222,225],
             short={1: None, 2: "Adaptation of safety measures to low-resource settings.", 3: None, 4: None},
             s18=["Obesity as a Patient and System Safety Problem","What Audits and Registries Teach","Human Factors, Teamwork, and Safety Culture","Infrastructure, Equipment, and Staff Safety","Specific Risks and System Defenses","Special Situations","The Postoperative Period: Handover, Surveillance, and Failure to Rescue","Measurement, Learning, and Accreditation","Ethics, Weight Bias, Disclosure, and Patient Engagement","Perioperative Safety Checklist","Clinical Cases"])
A, NO, NT = C['A'], C['nold'], C['ntail']
chapr = PdfReader(chap); N = len(chapr.pages); assert N % 2 == 0
toc = json.load(open(chap.replace('.pdf', '_toc.json')))
shift = N - NO

def words_bbox(pdf, pageno):
    out = subprocess.run(['pdftotext', '-bbox', '-f', str(pageno), '-l', str(pageno), pdf, '-'], capture_output=True, text=True, timeout=120).stdout
    return [(float(a), float(b), float(c), float(d), e) for a, b, c, d, e in re.findall(r'<word xMin="([\d.]+)" yMin="([\d.]+)" xMax="([\d.]+)" yMax="([\d.]+)">([^<]*)</word>', out)]
def overlay_page(page, fn):
    buf = io.BytesIO(); c = canvas.Canvas(buf, pagesize=(595.28, H)); fn(c); c.showPage(); c.save(); buf.seek(0)
    page.merge_page(PdfReader(buf).pages[0])

w = PdfWriter(clone_from=src)
CONT = w.pages[15]; TL0 = w.pages[24]
tailidx = list(range(A + NO, A + NO + NT))
# 1) numeros de cabecera de las Siglas (antes de tocar nada)
hdr = {}
for idx in tailidx:
    ws = [x for x in words_bbox(src, idx + 1) if x[1] < 62 and re.fullmatch(r'\d{3}', x[4])]
    if not ws: continue
    hdr[idx] = (min(x[0] for x in ws) - 1.5, max(x[2] for x in ws) + 1.5)
for idx in sorted(hdr):
    old = idx + 1 - C['off']; new = old + shift; page = w.pages[idx]; x0, x1 = hdr[idx]
    def fn(c, x0=x0, x1=x1, new=new):
        c.setFillColorRGB(1, 1, 1); c.rect(x0, 779, x1 - x0, 20, stroke=0, fill=1)
        c.setFillColorRGB(0, 0, 0); c.setFont('Pag', 9.9626)
        if new % 2 == 1: c.drawRightString(519.2, 787, str(new))
        else: c.drawString(76.7, 787, str(new))
    overlay_page(page, fn); print('siglas', old, '->', new)
# 2) sustituir las paginas del capitulo
for i in range(N): w.insert_page(chapr.pages[i], A + i)
kids = w._root_object['/Pages']['/Kids']; K = list(kids)
order = K[:A] + K[A:A + N] + K[A + N + NO:]
kids.clear()
for k in order: kids.append(k)
from pypdf.generic import NumberObject, NameObject
w._root_object['/Pages'][NameObject('/Count')] = NumberObject(len(order))
print('paginas', len(w.pages))
# 3) indice general (pagina de continuacion)
f = lambda t, s=10.9091: pdfmetrics.stringWidth(t, 'Pag', s)
def dots(c, x1, x2, y):
    c.setFont('Pag', 10.9091); x = x1
    while x < x2: c.drawString(x, y, '.'); x += 4.35
def toc_cont(c):
    step = 14.3; y = 100.0
    c.setFillColorRGB(1, 1, 1); c.rect(C['x0'] - 8, H - 345, 480, 345 - 88, stroke=0, fill=1)
    c.setFillColorRGB(0, 0, 0); c.setFont('Pag', 10.9091)
    c.drawString(C['x0'], H - y, '18'); c.drawString(C['x0'] + 17.5, H - y, C['t18'])
    dots(c, C['x0'] + 17.5 + f(C['t18']) + 5, C['dots_end'], H - y); c.drawRightString(C['pr'], H - y, str(toc['18.1.']))
    for i, t in enumerate(C['s18']):
        lab = '18.%d.' % (i + 1); y += step; xt = max(C['xt'], C['xs'] + f(lab) + 3.5)
        assert xt + f(t) < C['dots_end'] - 4, (t, xt + f(t))
        c.drawString(C['xs'], H - y, lab); c.drawString(xt, H - y, t); dots(c, xt + f(t) + 5, C['dots_end'], H - y); c.drawRightString(C['pr'], H - y, str(toc[lab]))
    y += step; c.drawString(C['xs'], H - y, C['ref']); dots(c, C['xs'] + f(C['ref']) + 4, C['dots_end'], H - y); c.drawRightString(C['pr'], H - y, str(toc['REF']))
    y += 24.4; c.drawString(C['x0'], H - y, C['tail']); dots(c, C['x0'] + f(C['tail']) + 5, C['dots_end'], H - y)
    c.drawRightString(C['pr'], H - y, str(C['first'] + N))
overlay_page(CONT, toc_cont)
# 4) lista de tablas
tab18 = []
for n in range(1, 5):
    for pi in range(N):
        t = subprocess.run(['pdftotext', '-f', str(pi + 1), '-l', str(pi + 1), chap, '-'], capture_output=True, text=True, timeout=60).stdout
        if re.search(r'^(TABLA|TABLE) 18\.%d\.' % n, t, re.M | re.I): tab18.append(C['first'] + pi); break
assert len(tab18) == 4, tab18
caps18 = [C['short'][i + 1] or toc['_tabs'][i] for i in range(4)]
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
    for i, (t, pgn) in enumerate(zip(C['tabs16'], C['pg16'])): y = entry('16.%d.' % (i + 1), t, pgn, y)
    y += 14.2
    for i, (t, pgn) in enumerate(zip(caps18, tab18)): y = entry('18.%d.' % (i + 1), t, pgn, y)
overlay_page(TL0, tabs)
w.write(dst); print('ok', dst, len(w.pages))
