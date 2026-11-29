# -*- coding: utf-8 -*-
# Integra el capítulo 16 nuevo (paciente obstétrica con obesidad) entre el 15 y el 17,
# mueve «Seguridad en anestesia» al final como capítulo 18 y renumera todo.
# Uso: python3 -I integrate16.py LANG v52.pdf cap16.pdf SALIDA.pdf
import sys, re, io, json, subprocess
SCR = '/tmp/claude-0/-home-user-Anestesia-y-Obesidad-ES-21/502ba37a-38d7-5840-85ea-e54864412c7c/scratchpad'
sys.path.insert(0, SCR)
from eng import Page, PdfWriter, tchars, tparse, temit
from pypdf import PdfReader
from pypdf.generic import ArrayObject
from reportlab.pdfgen import canvas
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
pdfmetrics.registerFont(TTFont('Pag', SCR + '/fonts/pagella-regular.ttf'))
H = 841.89
lang, src, chap, dst = sys.argv[1:5]
ES = lang == 'es'
if ES:
    C = dict(A=251, nsaf=10, n17=14, ntail=2, off=37, first16=215, x0=76.3, xs=92.9, xt=120.2, dots_end=483.1, pr=517.0, ref15_top=280.55,
             saf_old=[215,216,217,217,218,219,220,221,222,222,222], saf_ref_old=223, saf_tab_old=[217,220,221],
             tab16_pages=[217,218,220,221,223,226],
             t16="La paciente obstétrica con obesidad", t17=["Cuidados posanestésicos, criterios de alta y tromboprofilaxis", "en el paciente con obesidad"],
             t18="Seguridad en anestesia en el paciente con obesidad",
             s16=["Por qué un capítulo obstétrico","Fisiología: embarazo más obesidad","Evaluación preanestésica y planificación","Analgesia del trabajo de parto","Anestesia para cesárea","Anestesia general y vía aérea obstétrica","Fármacos de uso obstétrico: uterotónicos y antibióticos","Analgesia posoperatoria y recuperación","Tromboprofilaxis posparto","Situaciones especiales","Caso clínico"],
             s17=["Principios generales","Estratificación del riesgo antes del alta de la URPA","Consideraciones ventilatorias","Consideraciones cardiovasculares","Consideraciones analgésicas y quirúrgicas","Criterios de alta de la URPA a la sala","Alta el mismo día","Tromboprofilaxis tras la cirugía bariátrica","Trombosis portomesentérica","Caso clínico"],
             s18=["La obesidad como problema de seguridad del paciente","Lo que enseñan las auditorías y los registros","Cultura de seguridad y factores humanos","Infraestructura y equipamiento","Riesgos específicos y estrategias de mitigación","Situaciones especiales","Período posoperatorio seguro","Calidad, auditoría y acreditación","Ética, estigma y sesgo por peso","Lista de verificación de seguridad perioperatoria","Caso clínico"],
             ref="Referencias", tail="Siglas", idx_title="ÍNDICE GENERAL (CONTINUACIÓN)",
             tabs16=["Cambios fisiológicos del embarazo con obesidad y su implicación anestésica.","Lista de planificación anestésica antenatal en la gestante con obesidad.","Resumen de las técnicas neuroaxiales de parto en la gestante con obesidad.","Vasopresores profilácticos tras la espinal para cesárea en los estudios revisados.","Plan de vía aérea en la cesárea con anestesia general en la gestante con obesidad.","Enoxaparina profiláctica según el peso, tal como la resume la revisión (guía del RCOG)."],
             tabs18=["Equipamiento mínimo para la atención anestésica del paciente con obesidad [2,3,12].","Riesgos principales en el paciente con obesidad y estrategias de prevención.","Lista de verificación de seguridad perioperatoria para el paciente con obesidad."])
else:
    C = dict(A=252, nsaf=10, n17=14, ntail=2, off=40, first16=213, x0=84.2, xs=100.8, xt=128.9, dots_end=491.0, pr=516.2, ref15_top=302.67,
             saf_old=[213,214,215,215,215,217,218,219,219,220,220], saf_ref_old=221, saf_tab_old=[215,217,219],
             tab16_pages=[215,216,218,219,221,224],
             t16="The Obstetric Patient with Obesity", t17=["Postanesthesia Care, Discharge Criteria, and", "Thromboprophylaxis in the Patient with Obesity"],
             t18="Safety in Anesthesia for the Patient with Obesity",
             s16=["Why an Obstetric Chapter","Physiology: Pregnancy Plus Obesity","Preanesthetic Assessment and Planning","Labor Analgesia","Anesthesia for Cesarean Delivery","General Anesthesia and the Obstetric Airway","Obstetric Drugs: Uterotonics and Antibiotics","Postoperative Analgesia and Recovery","Postpartum Thromboprophylaxis","Special Situations","Clinical Case"],
             s17=["General Principles","Risk Stratification Before PACU Discharge","Ventilatory Considerations","Cardiovascular Considerations","Analgesic and Surgical Considerations","Criteria for Discharge from the PACU to the Ward","Same-Day Discharge","Thromboprophylaxis After Bariatric Surgery","Portomesenteric Vein Thrombosis","Clinical Case"],
             s18=["Obesity as a Patient Safety Problem","What Audits and Registries Teach","Safety Culture and Human Factors","Infrastructure and Equipment","Specific Risks and Mitigation Strategies","Special Situations","Safe Postoperative Period","Quality, Audit, and Accreditation","Ethics, Stigma, and Weight Bias","Perioperative Safety Checklist","Clinical Case"],
             ref="References", tail="Abbreviations", idx_title="CONTENTS (CONTINUED)",
             tabs16=["Physiological changes of pregnancy with obesity and their anesthetic implications.","Antenatal anesthetic planning checklist in the pregnant patient with obesity.","Summary of neuraxial labor techniques in the pregnant patient with obesity.","Prophylactic vasopressors after spinal anesthesia for cesarean delivery in the studies reviewed.","Airway plan for cesarean delivery under general anesthesia in the pregnant patient with obesity.","Prophylactic enoxaparin by weight, as summarized by the review (RCOG guideline)."],
             tabs18=["Minimum equipment for the anesthetic care of the patient with obesity [2,3,12].","Main risks in the patient with obesity and prevention strategies.","Perioperative safety checklist for the patient with obesity."])
A, NS, N17, NT = C['A'], C['nsaf'], C['n17'], C['ntail']
chapr = PdfReader(chap); N16 = len(chapr.pages)
assert N16 % 2 == 0
saf = list(range(A, A + NS)); c17 = list(range(A + NS, A + NS + N17)); tail = list(range(A + NS + N17, A + NS + N17 + NT))
shift = {**{i: N16 - NS for i in c17}, **{i: N16 + N17 for i in saf}, **{i: N16 for i in tail}}
# poscion nueva del capitulo 17: A+N16 ; seguridad: A+N16+N17 ; Siglas: A+N16+N17+NS
shift17 = N16 + 0 - NS + NS - NS  # (se calcula abajo explicitamente)
sh17 = N16 - NS      # +8
sh18 = N16 + N17     # +32
sht = N16            # +18

def words_bbox(pdf, pageno):
    out = subprocess.run(['pdftotext', '-bbox', '-f', str(pageno), '-l', str(pageno), pdf, '-'], capture_output=True, text=True, timeout=120).stdout
    ws = []
    for m in re.finditer(r'<word xMin="([\d.]+)" yMin="([\d.]+)" xMax="([\d.]+)" yMax="([\d.]+)">([^<]*)</word>', out):
        ws.append((float(m.group(1)), float(m.group(2)), float(m.group(3)), float(m.group(4)), m.group(5)))
    return ws

def overlay_page(page, fn):
    buf = io.BytesIO(); c = canvas.Canvas(buf, pagesize=(595.28, H)); fn(c); c.showPage(); c.save(); buf.seek(0)
    page.merge_page(PdfReader(buf).pages[0])

w = PdfWriter(clone_from=src)
TOC0 = w.pages[14]; TL0 = w.pages[23]   # referencias tomadas antes de insertar/reordenar (pypdf cachea el orden)
# ---------- 1) numeros de cabecera de capitulos 17, seguridad y tail (se detectan antes de tocar nada)
hdr = {}
for idx in c17 + saf + tail:
    ws = [x for x in words_bbox(src, idx + 1) if x[1] < 62 and re.fullmatch(r'\d{3}', x[4])]
    if ws: hdr[idx] = (min(x[0] for x in ws) - 1.5, max(x[2] for x in ws) + 1.5)
print('paginas con numero:', len(hdr))
def fixnum(idx):
    sh = shift[idx]; old = idx + 1 - C['off']; new = old + sh
    page = w.pages[idx]; x0, x1 = hdr[idx]
    def fn(c):
        c.setFillColorRGB(1, 1, 1); c.rect(x0, 779, x1 - x0, 20, stroke=0, fill=1)
        c.setFillColorRGB(0, 0, 0); c.setFont('Pag', 9.9626)
        if new % 2 == 1: c.drawRightString(519.2, 787, str(new))
        else: c.drawString(76.7, 787, str(new))
    overlay_page(page, fn)
    return new
# ---------- 2) glifos «16» -> «18» en las paginas del capitulo de seguridad
P1 = re.compile(r'^(?P<n>16)(?=\.|\s|$)')
P2 = re.compile(r'(?:TABLA|TABLE|[Tt]abla|[Tt]able) (?P<n>16)(?=\.\d)')
P3 = re.compile(r'(?:CAP[IÍ]TULO|CHAPTER) (?P<n>16)$')
nrep = 0
for idx in saf:
    pg = Page(w, idx)
    for it in pg.items:
        if it['kind'] != 'txt': continue
        f = it['font'][1:]; toks = tparse(it['arr']); s, ix = tchars(toks, pg.cm[f])
        txt = s
        if txt.strip() == '16.' and it['size'] < 10.5: continue   # numero de referencia bibliografica
        hit = False
        for P in (P1, P2, P3):
            for m in P.finditer(txt):
                pos = m.start('n') + 1                     # el '6'
                if pg.cm[f].get(toks[ix[pos]][1]) != '6': continue
                assert '8' in pg.rev[f], 'sin glifo 8'
                toks[ix[pos]] = ('g', pg.rev[f]['8']); hit = True; nrep += 1
        if hit: it['arr'] = temit(toks)
    pg.save()
print('glifos 16->18:', nrep)
# ---------- 3) referencia «capitulo 16» dentro del capitulo 17 (flujo reportlab con Tj)
n17ref = 0
for idx in c17:
    p = w.pages[idx]; ct = p['/Contents'].get_object()
    st = ct[0].get_object() if isinstance(ct, list) else ct
    d = st.get_data().decode('latin1')
    d2, n = re.subn(r'(seguridad del paciente en el |patient safety in Chapter )16', r'\g<1>18', d)
    if n:
        from pypdf.generic import DecodedStreamObject, NameObject
        ns = DecodedStreamObject(); ns.set_data(d2.encode('latin1')); p[NameObject('/Contents')] = w._add_object(ns); n17ref += n
print('referencias capitulo 16 -> 18 en cap. 17:', n17ref)
# ---------- 4) renumerar cabeceras
for idx in hdr: fixnum(idx)
# ---------- 5) insertar capitulo nuevo y reordenar
for i in range(N16): w.insert_page(chapr.pages[i], A + i)
kids = w._root_object['/Pages']['/Kids']
K = list(kids)
new16 = K[A:A + N16]; s_saf = K[A + N16:A + N16 + NS]; s_17 = K[A + N16 + NS:A + N16 + NS + N17]; s_tail = K[A + N16 + NS + N17:]
order = K[:A] + new16 + s_17 + s_saf + s_tail
kids.clear()
for k in order: kids.append(k)
print('paginas totales', len(w.pages))
# ---------- 6) indice general (pagina 15) y pagina de continuacion; indice de tablas (pagina 24)
f = lambda t, s=10.9091: pdfmetrics.stringWidth(t, 'Pag', s)
def dots(c, x1, x2, y):
    c.setFont('Pag', 10.9091); x = x1
    while x < x2: c.drawString(x, y, '.'); x += 4.35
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
# paginas de cada seccion del cap. 17 (antiguas, por texto) y nuevas
def first_pages17():
    pages = []
    for k in range(1, 11):
        for idx in c17:
            t = subprocess.run(['pdftotext', '-layout', '-f', str(idx + 1), '-l', str(idx + 1), src, '-'], capture_output=True, text=True, timeout=60).stdout
            if re.search(r'(^|\s)17\.%d\.\s+[A-ZÁÉÍÓÚ][a-záéíóúñ]' % k, t): pages.append(idx + 1 - C['off']); break
        else: pages.append(None)
    ref = None
    for idx in c17:
        t = subprocess.run(['pdftotext', '-layout', '-f', str(idx + 1), '-l', str(idx + 1), src, '-'], capture_output=True, text=True, timeout=60).stdout
        if re.search(r'^\s*(Referencias|References)\s*$', t, re.M): ref = idx + 1 - C['off']; break
    return pages, ref
p17, r17 = first_pages17(); print('cap17 antiguas', p17, r17)
p17n = [x + sh17 for x in p17]; r17n = r17 + sh17
toc16 = json.load(open(chap.replace('.pdf', '_toc.json')))
p16n = [toc16['16.%d.' % (i + 1)] for i in range(11)]
r16n = toc16['REF']
C['tab16_pages'] = []
for n in range(1, 7):
    for pi in range(N16):
        t = subprocess.run(['pdftotext', '-f', str(pi + 1), '-l', str(pi + 1), chap, '-'], capture_output=True, text=True, timeout=60).stdout
        if re.search(r'^(TABLA|TABLE) 16\.%d\.' % n, t, re.M | re.I): C['tab16_pages'].append(C['first16'] + pi); break
p18n = [x + sh18 for x in C['saf_old']]; r18n = C['saf_ref_old'] + sh18
y0 = C['ref15_top'] + 8.2 + 24.4
def toc15(c):
    c.setFillColorRGB(1, 1, 1); c.rect(C['x0'] - 8, H - 800, 480, 800 - (C['ref15_top'] + 14), stroke=0, fill=1)
    yy = chapter(c, y0, '16', [C['t16']], ['16.%d.' % (i + 1) for i in range(11)], C['s16'], p16n, r16n)
    chapter(c, yy + 24.4, '17', C['t17'], ['17.%d.' % (i + 1) for i in range(10)], C['s17'], p17n, r17n)
overlay_page(TOC0, toc15)
# pagina de continuacion del indice (sin numero impreso)
cont = w.add_blank_page(width=595.28, height=H)
def toc_cont(c):
    c.setFillColorRGB(0, 0, 0); c.setFont('Pag', 7.9); c.drawString(C['x0'] - 0.5, 787, C['idx_title'])
    yy = chapter(c, 100.0, '18', [C['t18']], ['18.%d.' % (i + 1) for i in range(11)], C['s18'], p18n, r18n)
    yy += 24.4; c.setFont('Pag', 10.9091); c.drawString(C['x0'], H - yy, C['tail'])
    dots(c, C['x0'] + f(C['tail']) + 5, C['dots_end'], H - yy)
    tail_first = {'es': 239, 'en': 237}[lang] + sht
    c.drawRightString(C['pr'], H - yy, str(tail_first))
overlay_page(cont, toc_cont)
# mover la pagina de continuacion detras de la 15 (indice 15)
kids = w._root_object['/Pages']['/Kids']; K = list(kids); last = K.pop(); K.insert(15, last); kids.clear()
for k in K: kids.append(k)
# indice de tablas: pagina 24 (ahora 25 por la pagina insertada)
tp = TL0
y_first, y_last = (533.0, 588.0) if ES else (494.5, 535.0)
print('lista de tablas: entradas 16.x entre', y_first, y_last)
def tabs(c):
    c.setFillColorRGB(1, 1, 1); c.rect(70, H - (y_last + 34), 460, (y_last + 34) - (y_first - 7), stroke=0, fill=1)
    c.setFillColorRGB(0, 0, 0); y = y_first + 8.2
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
    for i, (t, pgn) in enumerate(zip(C['tabs16'], C['tab16_pages'])): y = entry('16.%d.' % (i + 1), t, pgn, y)
    y += 14.2
    for i, (t, pgn) in enumerate(zip(C['tabs18'], C['saf_tab_old'])): y = entry('18.%d.' % (i + 1), t, pgn + sh18, y)
overlay_page(tp, tabs)
w.write(dst); print('ok', dst, len(w.pages))
