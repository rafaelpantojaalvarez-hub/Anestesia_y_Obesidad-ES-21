# -*- coding: utf-8 -*-
"""v99 (18-dic-2026): reaplica TODO lo de fix_body93 (las v96-v98 se construyeron sin él y perdieron esas correcciones del cuerpo) y añade:
 - tabla 8.2: propofol inducción 1,5–2,5 mg/kg de peso magro; ketamina inducción 1–2 mg/kg (antes 0,5–1);
 - tabla 14.2: propofol inducción 1,5–2,5 mg/kg (antes 2–3).
Original v93 (15-dic-2026; incluye todo lo de la v92): corrige en el cuerpo del libro (ES y EN) las tablas 14.2 y 14.7 segun la revision de dosis:
 - magnesio: peso ideal (Clanet 2024 dosifico todo en mg/kg por peso ideal), nota al pie 14.2 corregida;
 - ketamina de la tabla 14.7: 0,5 mg/kg (no 25 mg fijos);
 - lidocaina IV en infusion: maximo 1,5 mg/kg/h de peso ideal y 24 h (consenso Foo 2021, Anaesthesia 76:238-50).
Metodo: se vacian los TJ de las lineas a cambiar (las posiciones TD no se tocan) y el texto nuevo se dibuja encima con
TeX Gyre Pagella (fuente completa) en la misma posicion y tamano.
Uso: python3 -I fix_body93.py es|en entrada.pdf salida.pdf [dir_fuentes]"""
import sys, io
sys.path.insert(0, __import__('os').path.join(__import__('os').path.dirname(__import__('os').path.abspath(__file__)), '..', 'v92'))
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
ES += [(162, '0,5–1 mg/kg (induc-', 180.3, 579.2, '1–2 mg/kg (induc-', 100),
       (215, '2-3 mg/kg, titulado;', 216.8, 697.0, '1,5-2,5 mg/kg, titulado;', 100)]
EN += [(161, '0.5–1 mg/kg (induc-', 180.3, 518.2, '1–2 mg/kg (induc-', 100),
       (214, '2-3 mg/kg, titrated;', 216.8, 697.0, '1.5-2.5 mg/kg, titrated;', 100)]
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


# ---- v93: decisiones del autor (15-dic-2026) ----
# bloque = (pagina, [(x, y, texto viejo)...], texto nuevo, x destino, ancho, [y de las lineas nuevas], tamano maximo)
# y dy: desplazamiento de las tiras de la pagina (EN pag. 161 usa formularios y suma 12.553 pt a las filas de la tabla)
if lang == 'es':
    BLOCKS = [
     (162, [(180.3, 685.6, '1–2 mg/kg')], '1,5–2,5 mg/kg', 180.3, 100, [685.6], 10),
     (162, [(289.9, 659.0, 'Total o'), (289.9, 646.5, 'ajustado')], 'Total', 289.9, 60, [659.0], 10),
     (162, [(359.7, 659.0, 'En TCI preferir modelos validados'), (359.7, 646.5, 'en obesidad (Eleveld); evitar'),
            (359.2, 633.9, 'Schnider con la fórmula de James'), (359.7, 621.4, 'en IMC muy alto')],
      'Vigilancia hemodinámica estricta y siempre monitoría cerebral (BIS, Masimo o EEG). En TCI, modelo de Eleveld; evitar Schnider con la fórmula de James en IMC muy alto',
      359.7, 150, [659.0, 646.5, 633.9, 621.4], 9),
     (162, [(180.3, 366.3, '0,5–2 mg en total,'), (180.3, 353.7, 'titulado')], 'Bolos de 0,5–1 mg, máx. 3 mg en total', 180.3, 105, [366.3, 353.7], 9),
     (162, [(359.7, 366.3, 'Evitar o minimizar en SAOS grave')],
      'Reevaluar cada 3 min. Evitar en SAOS grave; vía aérea y O2 a mano', 359.7, 150, [366.3, 353.7], 8.5),
     (215, [(155.3, 633.2, 'Ajustado'), (154.8, 620.7, '(manual)'), (155.3, 608.1, 'o total'), (154.8, 595.6, '(Eleveld)')], 'Total', 155.3, 60, [633.2], 10),
     (215, [], 'Vigilar la hemodinamia; usar BIS o EEG', 322.3, 160, [595.6], 9),
     (215, [(322.3, 476.6, 'Mantenimiento no establecido en'), (322.3, 464.0, 'obesidad')],
      'Tope orientativo de 12 mg/min. Mantenimiento no establecido en obesidad', 322.3, 150, [476.6, 464.0, 451.5], 10),
    ]
    DY = {}
else:
    BLOCKS = [
     (161, [(180.3, 624.7, '1–2 mg/kg')], '1.5–2.5 mg/kg', 180.3, 100, [624.7], 10),
     (161, [(289.9, 598.1, 'Total or'), (289.9, 585.5, 'adjusted')], 'Total', 289.9, 60, [598.1], 10),
     (161, [(359.7, 598.1, 'In TCI prefer models validated in'), (359.7, 585.5, 'obesity (Eleveld); avoid Schnider'),
            (359.2, 573.0, 'with the James formula at very high'), (359.7, 560.4, 'BMI')],
      'Strict hemodynamic monitoring and always brain monitoring (BIS, Masimo or EEG). In TCI, Eleveld model; avoid Schnider with the James formula at very high BMI',
      359.7, 150, [598.1, 585.5, 573.0, 560.4], 9),
     (161, [(180.3, 317.9, '0.5–2 mg total,'), (180.3, 305.3, 'titrated')], 'Boluses of 0.5–1 mg, max. 3 mg in total', 180.3, 105, [317.9, 305.3], 9),
     (161, [(359.7, 317.9, 'Avoid or minimize in severe OSA')],
      'Reassess every 3 min. Avoid in severe OSA; airway kit and O2 at hand', 359.7, 150, [317.9, 305.3], 8.5),
     (214, [(155.3, 645.8, 'Adjusted'), (154.8, 633.2, '(manual)'), (155.3, 620.7, 'or total'), (154.8, 608.1, '(Eleveld)')], 'Total', 155.3, 60, [645.8], 10),
     (214, [], 'Monitor hemodynamics; use BIS or EEG', 322.3, 160, [608.1], 9),
     (214, [(322.3, 489.1, 'Maintenance not established in'), (322.3, 476.6, 'obesity')],
      'Suggested cap of 12 mg/min. Maintenance not established in obesity', 322.3, 150, [489.1, 476.6, 464.0], 10),
    ]
    DY = {161: 12.553}

def fitwrap(text, width, nlines, maxsz):
    sz = maxsz
    while sz >= 7.5:
        lines = wrap(text, sz, width)
        if len(lines) <= nlines: return sz, lines
        sz -= 0.5
    sys.exit('no cabe: ' + text)

def strip_text_obj(page):
    """Devuelve (objeto de flujo que contiene el texto, shim) para paginas de tiras (formularios fzFrm)."""
    xo = page['/Resources']['/XObject']
    f0 = xo['/fzFrm0'].get_object()
    return f0['/Resources']['/XObject'].raw_get('/fullpage').get_object()

class Shim:
    def __init__(s, o, pdf): s.o = o; s.pdf = pdf
    def __getitem__(s, k): return s.o[k]
    def get_contents(s): return s.o

w = PdfWriter(clone_from=SRC)
bypage = {}
for e in EDITS: bypage.setdefault(e[0], []).append(('E',) + e)
for b in BLOCKS: bypage.setdefault(b[0], []).append(('B',) + b)
for pg, eds in bypage.items():
    page = w.pages[pg - 1]
    strips = '/Font' not in page['/Resources']
    if strips:
        fp = strip_text_obj(page); bl, cs = LN.page_lines(Shim(fp, w))
    else:
        bl, cs = LN.page_lines(page)
    dy = DY.get(pg, 0.0)
    draws = []
    def blank(old, x, y):
        hit = [(b, ln) for b in bl for ln in b['lines'] if ln['text'].strip() == old and abs(ln['x'] - x) < 2.5 and abs(ln['y'] - y) < 2.5]
        if len(hit) != 1: sys.exit('p%d: %d coincidencias para %r' % (pg, len(hit), old))
        b, ln = hit[0]
        cs.operations[ln['op']] = ([ArrayObject([])], b'TJ')
        sz = ln['size'] if ln['size'] else 9.9626
        return 9.9626 if abs(sz - 10.0) < 0.2 else sz
    for ed in eds:
        if ed[0] == 'E':
            (_, _, old, x, y, new, maxw) = ed
            sz = blank(old, x, y)
            if new is None: continue
            if new == '@FOOT':
                for k, t in enumerate(wrap(FOOT, 9.0, maxw)): draws.append((x, y + dy - 11.0 * k, t, 9.0))
                continue
            while W(new, sz) > maxw and sz > 8.0: sz -= 0.25
            if W(new, sz) > maxw: sys.exit('p%d: demasiado ancho (%.0f > %d): %s' % (pg, W(new, sz), maxw, new))
            draws.append((x, y + dy, new, sz))
        else:
            (_, _, olds, new, x, width, ys, maxsz) = ed
            for (ox, oy, ot) in olds: blank(ot, ox, oy)
            sz, ls = fitwrap(new, width, len(ys), maxsz)
            for t, y in zip(ls, ys): draws.append((x, y + dy, t, sz))
    if strips: fp.set_data(cs.get_data())
    else: page.replace_contents(cs)
    mb = page.mediabox; buf = io.BytesIO()
    c = canvas.Canvas(buf, pagesize=(float(mb.width), float(mb.height)))
    for (x, y, t, sz) in draws:
        c.setFont('Pag', sz); c.drawString(x, y, t)
    c.save(); buf.seek(0)
    page.merge_page(PdfReader(buf).pages[0])
w.write(DST); print(lang, 'ok', DST)
