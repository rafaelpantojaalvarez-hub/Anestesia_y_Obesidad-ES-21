# -*- coding: utf-8 -*-
# Añade el Anexo IA al final del libro (tras Siglas/Abbreviations) y su entrada en el índice general
# (página de continuación, PDF pág. 16). Uso: python3 -I integrate_anexo.py es|en LIBRO_vNN.pdf ANEXO.pdf SALIDA.pdf [dir_fuentes]
import sys, io, json
from pypdf import PdfReader, PdfWriter
from reportlab.pdfgen import canvas
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
lang, src, anx, dst = sys.argv[1:5]
FD = sys.argv[5] if len(sys.argv) > 5 else '/tmp/w/fonts/'
pdfmetrics.registerFont(TTFont('Pag', FD + 'pagella-regular.ttf'))
H = 841.89; S = 10.9091
if lang == 'es':
    C = dict(x0=76.3, xs=92.9, xt=120.2, dots_end=483.1, pr=517.0,
             title="Anexo IA. Banco de conocimiento clínico para la herramienta",
             subs=[("A1.", "Vademécum perioperatorio del paciente con obesidad"), ("A2.", "Atlas de imágenes de referencia"),
                   ("A3.", "Escalas y fórmulas"), ("A4.", "Mapa de actualizaciones del libro"), ("A5.", "Glosario y preguntas frecuentes")],
             ref="Referencias del anexo")
else:
    C = dict(x0=84.2, xs=100.8, xt=128.9, dots_end=491.0, pr=516.2,
             title="AI Annex. Clinical knowledge base for the tool",
             subs=[("A1.", "Perioperative drug handbook for the patient with obesity"), ("A2.", "Atlas of reference images"),
                   ("A3.", "Scores and formulas"), ("A4.", "Map of the book's updates"), ("A5.", "Glossary and frequently asked questions")],
             ref="Annex references")
toc = json.load(open(anx.replace('.pdf', '_toc.json')))
sec = toc['secciones']
f = lambda t: pdfmetrics.stringWidth(t, 'Pag', S)
def dots(c, x1, x2, y):
    x = x1
    while x < x2: c.drawString(x, y, '.'); x += 4.35
def draw(c):
    c.setFillColorRGB(0, 0, 0); c.setFont('Pag', S)
    y = 296.0 + 24.4; step = 14.3
    assert C['x0'] + f(C['title']) + 10 < C['dots_end'], f(C['title'])
    c.drawString(C['x0'], H - y, C['title']); dots(c, C['x0'] + f(C['title']) + 5, C['dots_end'], H - y)
    c.drawRightString(C['pr'], H - y, str(toc['primera']))
    for lab, t in C['subs']:
        y += step; c.drawString(C['xs'], H - y, lab); c.drawString(C['xt'] - 9, H - y, t)
        assert C['xt'] - 9 + f(t) < C['dots_end'] - 4, t
        dots(c, C['xt'] - 9 + f(t) + 5, C['dots_end'], H - y); c.drawRightString(C['pr'], H - y, str(sec[lab]))
    y += step; c.drawString(C['xs'], H - y, C['ref']); dots(c, C['xs'] + f(C['ref']) + 4, C['dots_end'], H - y)
    c.drawRightString(C['pr'], H - y, str(sec['REF']))
w = PdfWriter(clone_from=src)
buf = io.BytesIO(); cv = canvas.Canvas(buf, pagesize=(595.28, H)); draw(cv); cv.showPage(); cv.save(); buf.seek(0)
w.pages[15].merge_page(PdfReader(buf).pages[0])
for p in PdfReader(anx).pages: w.add_page(p)
w.write(dst); print('ok', dst, len(w.pages))
