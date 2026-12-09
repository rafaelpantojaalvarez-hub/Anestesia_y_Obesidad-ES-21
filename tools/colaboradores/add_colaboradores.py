"""Inserta la página «Colaboradores» / «Contributors» después de Agradecimientos (pdf pág. 5).
Uso: python3 -I add_colaboradores.py es|en in.pdf out.pdf  (página sin número impreso)."""
import sys, io
from pypdf import PdfReader, PdfWriter
from reportlab.pdfgen import canvas
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.colors import black
F = '/home/user/fonts/'
pdfmetrics.registerFont(TTFont('Pag', F + 'pagella-regular.ttf'))
pdfmetrics.registerFont(TTFont('PagB', F + 'pagella-bold.ttf'))
pdfmetrics.registerFont(TTFont('PagI', F + 'pagella-italic.ttf'))
NOMBRES = [('Dr. Carlos Alberto León', 'Colombia', 'Colombia'), ('Dra. Claudia Ruiz', 'Panamá', 'Panama'),
           ('Dra. Claudia Paola Gómez', 'Canadá', 'Canada'), ('Dr. Roberto Larios', 'EE. UU.', 'USA'),
           ('Dr. Ricardo Alejandrino', 'Brasil', 'Brazil'), ('Dr. Ashish Sinha', 'EE. UU.', 'USA'),
           ('Dr. Paul Barach', 'EE. UU.', 'USA'), ('Dr. Henry Burgos', 'Colombia', 'Colombia'),
           ('Dr. Pedro Lopier', 'Colombia', 'Colombia'), ('Dr. Juan Insignares', 'Colombia', 'Colombia'),
           ('Dra. Lilia Esther Ramírez', 'México', 'Mexico')]
TXT = {'es': ('Colaboradores', 'A los colegas que revisaron capítulos de esta edición, mi sincero agradecimiento:'),
       'en': ('Contributors', 'My sincere thanks to the colleagues who reviewed chapters of this edition:')}
lang, src, dst = sys.argv[1:4]
r = PdfReader(src); W, H = (float(x) for x in r.pages[4].mediabox[2:])
buf = io.BytesIO(); c = canvas.Canvas(buf, pagesize=(W, H))
x = 85; tit, intro = TXT[lang]
c.setFont('Pag', 21); c.drawString(x, 636, tit)
c.setLineWidth(0.6); c.line(x, 607, 258, 607)
c.setFont('Pag', 10.5); c.drawString(x, 575, intro)
y = 538
for n, pe, pn in NOMBRES:
    nm = n if lang == 'es' else n.replace('Dra. ', 'Dr. ')
    c.setFont('PagB', 11.5); c.drawString(x + 18, y, nm)
    c.setFont('PagI', 11.5); c.drawString(x + 18 + pdfmetrics.stringWidth(nm, 'PagB', 11.5) + 6, y, '(' + (pe if lang == 'es' else pn) + ')')
    y -= 26
c.showPage(); c.save(); buf.seek(0)
w = PdfWriter(clone_from=r)
w.insert_page(PdfReader(buf).pages[0], 5)
w.write(dst)
print(lang, len(r.pages), '->', len(w.pages))
