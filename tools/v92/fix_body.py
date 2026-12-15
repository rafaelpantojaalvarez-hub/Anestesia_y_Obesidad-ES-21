# -*- coding: utf-8 -*-
"""v92 (15-dic-2026): corrige en el cuerpo del libro (ES y EN) las tablas 14.2 y 14.7 segun la revision de dosis:
 - magnesio: peso ideal (Clanet 2024 dosifico todo en mg/kg por peso ideal), nota al pie 14.2 corregida;
 - ketamina de la tabla 14.7: 0,5 mg/kg (no 25 mg fijos);
 - lidocaina IV en infusion: maximo 1,5 mg/kg/h de peso ideal y 24 h (consenso Foo 2021, Anaesthesia 76:238-50).
Metodo: se vacian los TJ de las lineas a cambiar (las posiciones TD no se tocan) y el texto nuevo se dibuja encima con
TeX Gyre Pagella (fuente completa) en la misma posicion y tamano.
Uso: python3 -I fix_body.py es|en entrada.pdf salida.pdf [dir_fuentes]"""
import sys, io
sys.path.insert(0, '/home/user/Anestesia_y_Obesidad-ES-21/tools/v92')
from pypdf import PdfReader, PdfWriter
from pypdf.generic import ArrayObject, ContentStream
from reportlab.pdfgen import canvas
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
import lines as LN

lang, SRC, DST = sys.argv[1:4]
FD = sys.argv[4] if len(sys.argv) > 4 else '/tmp/w/fonts/'
pdfmetrics.registerFont(TTFont('Pag', FD + 'pagella-regular.ttf'))
W = lambda t, sz: pdfmetrics.stringWidth(t, 'Pag', sz)

# (pagina pdf 1-based, texto actual, x, y, texto nuevo o None para borrar, ancho maximo en pt)
ES = [
 (215, 'Ideal o', 155.2, 502.7, 'Ideal*', 60), (215, 'total*', 155.2, 490.1, None, 0),
 (215, '1,5-2 mg/kg/h', 322.3, 516.2, '≤1,5 mg/kg/h (≤24 h)', 150),
 (226, 'magnesio 40-50 mg/kg en 10-30 min (por peso total en el ensayo de Clanet);', 173.7, 684.0,
  'magnesio 40-50 mg/kg de peso ideal en 10-30 min (ensayo de Clanet);', 338),
 (226, '0,2-0,5 mg/kg de peso ideal (25 mg en dosis fija en el ensayo de Clanet)', 173.7, 632.5,
  '0,2-0,5 mg/kg de peso ideal (0,5 mg/kg en el ensayo de Clanet)', 338),
 (226, 'Clanet); dexmedetomidina 0,2-0,5 µg/kg/h; lidocaína 1,5-2 mg/kg/h;', 173.7, 606.2,
  'Clanet); dexmedetomidina 0,2-0,5 µg/kg/h; lidocaína ≤1,5 mg/kg/h;', 338),
 (226, 'ketamina 0,15 mg/kg/h; magnesio 8 mg/kg/h', 173.7, 593.6,
  'ketamina 0,15 mg/kg/h; magnesio 8 mg/kg/h; lidocaína ≤24 h', 338),
]
FOOT_ES = ('*Todas las dosis en mg/kg del ensayo de Clanet se calcularon con el peso ideal [10]. '
           'Con el peso total solo hay datos con IMC de 47 o menos y 40 mg/kg.')
EN = [
 (214, 'Ideal or', 155.2, 515.2, 'Ideal*', 60), (214, 'total*', 155.2, 502.7, None, 0),
 (214, '1.5-2 mg/kg/h', 322.3, 528.8, '≤1.5 mg/kg/h (≤24 h)', 150),
 (225, 'magnesium sulfate 40-50 mg/kg over 10-30 min (by total weight in the', 173.7, 443.7,
  'magnesium sulfate 40-50 mg/kg of ideal weight over 10-30 min (as', 338),
 (225, 'Clanet trial); dexamethasone 8 mg', 173.7, 431.1, 'in the Clanet trial); dexamethasone 8 mg', 338),
 (225, 'ketamine 0.2-0.5 mg/kg of ideal weight (fixed dose of 25 mg in the Clanet', 173.7, 392.2,
  'ketamine 0.2-0.5 mg/kg of ideal weight (0.5 mg/kg in the Clanet', 338),
 (225, 'dexmedetomidine 0.2-0.5 µg/kg/h; lidocaine 1.5-2 mg/kg/h; ketamine 0.15', 173.5, 353.3,
  'dexmedetomidine 0.2-0.5 µg/kg/h; lidocaine ≤1.5 mg/kg/h; ketamine 0.15', 338),
 (225, 'mg/kg/h; magnesium 8 mg/kg/h', 173.7, 340.8, 'mg/kg/h; magnesium 8 mg/kg/h; lidocaine for ≤24 h', 338),
]
FOOT_EN = ('*In the Clanet trial, all doses in mg/kg were calculated on ideal body weight [10]. '
           'With total weight there are data only up to a BMI of 47 and 40 mg/kg.')
EDITS = ES if lang == 'es' else EN
FOOT = FOOT_ES if lang == 'es' else FOOT_EN
FOOT_OLD = ('*En el ensayo de Clanet, el magnesio se dosificó por peso total [10].' if lang == 'es'
            else '*In the Clanet trial, magnesium was dosed by total body weight [10].')
FOOT_POS = (215, 76.0, 370.0) if lang == 'es' else (214, 76.0, 407.7)
EDITS = EDITS + [(FOOT_POS[0], FOOT_OLD, FOOT_POS[1], FOOT_POS[2], '@FOOT', 435)]

def wrap(text, sz, width):
    out, cur = [], ''
    for w in text.split(' '):
        t = (cur + ' ' + w).strip()
        if W(t, sz) <= width: cur = t
        else: out.append(cur); cur = w
    out.append(cur); return out

w = PdfWriter(clone_from=SRC)
bypage = {}
for e in EDITS: bypage.setdefault(e[0], []).append(e)
for pg, eds in bypage.items():
    page = w.pages[pg - 1]
    bl, cs = LN.page_lines(page)
    draws = []
    for (_, old, x, y, new, maxw) in eds:
        hit = [(b, ln) for b in bl for ln in b['lines'] if ln['text'].strip() == old and abs(ln['x'] - x) < 2.5 and abs(ln['y'] - y) < 2.5]
        if len(hit) != 1: sys.exit('p%d: %d coincidencias para %r' % (pg, len(hit), old))
        b, ln = hit[0]
        cs.operations[ln['op']] = ([ArrayObject([])], b'TJ')
        sz = ln['size'] if ln['size'] else 9.9626
        sz = 9.9626 if abs(sz - 10.0) < 0.2 else sz
        if new is None: continue
        if new == '@FOOT':
            for k, t in enumerate(wrap(FOOT, 9.0, maxw)): draws.append((x, y - 11.0 * k, t, 9.0))
            continue
        if W(new, sz) > maxw: sys.exit('p%d: demasiado ancho (%.0f > %d): %s' % (pg, W(new, sz), maxw, new))
        draws.append((x, y, new, sz))
    page.replace_contents(cs)
    mb = page.mediabox; buf = io.BytesIO()
    c = canvas.Canvas(buf, pagesize=(float(mb.width), float(mb.height)))
    for (x, y, t, sz) in draws:
        c.setFont('Pag', sz); c.drawString(x, y, t)
    c.save(); buf.seek(0)
    page.merge_page(PdfReader(buf).pages[0])
w.write(DST); print(lang, 'ok', DST)
