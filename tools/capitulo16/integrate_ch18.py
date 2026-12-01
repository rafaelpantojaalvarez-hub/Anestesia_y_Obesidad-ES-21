# -*- coding: utf-8 -*-
# Sustituye el capitulo 18 de un libro ya integrado (v71 o posterior) por una version con otro numero de paginas;
# reajusta la numeracion de Siglas, el indice general (pagina de continuacion) y el indice de tablas.
# Uso: python3 -I integrate_ch18.py LANG base.pdf cap18.pdf SALIDA.pdf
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
_t = open('/home/user/Anestesia_y_Obesidad-ES-21/tools/capitulo16/integrate_grow.py').read()
exec(_t[_t.index('if ES:'):_t.index("A16 = C['A16']")])      # define el diccionario C (titulos, listas, posiciones)
R16 = '/home/user/Anestesia_y_Obesidad-ES-21/tools/capitulo16/ch16_%s.pdf' % lang
chapr = PdfReader(chap); N = len(chapr.pages); assert N % 2 == 0
toc18 = json.load(open(chap.replace('.pdf', '_toc.json')))
total = len(PdfReader(src).pages); NT = 2
def starts18(idx):
    t = subprocess.run(['pdftotext', '-f', str(idx + 1), '-l', str(idx + 1), src, '-'], capture_output=True, text=True, timeout=60).stdout
    return re.match(r'\s*(CAP[IÍ]TULO|CHAPTER) 18', t) is not None
A18 = C['A16'] + 20
while not starts18(A18): A18 += 1
NO = total - NT - A18; delta = N - NO; AT = A18 + NO
first18 = (A18 + 1 - C['off']) if True else 0
print('cap18 antiguo', NO, 'nuevo', N, 'delta', delta, 'primera pag impresa', first18)
assert first18 <= int(toc18['18.1.'])  # v76: 18.1 puede empezar en la 2.ª página del capítulo (caja de evidencia en la apertura)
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
hdr = {}
for idx in range(AT, total):
    ws = [x for x in words_bbox(src, idx + 1) if x[1] < 62 and re.fullmatch(r'\d{3}', x[4])]
    if ws: hdr[idx] = (min(x[0] for x in ws) - 1.5, max(x[2] for x in ws) + 1.5)
w = PdfWriter(clone_from=src)
CONT = w.pages[15]; TL0 = w.pages[24]
for idx in sorted(hdr):
    new = idx + 1 - C['off'] + delta; x0, x1 = hdr[idx]
    def fn(c, x0=x0, x1=x1, new=new):
        c.setFillColorRGB(1, 1, 1); c.rect(x0, 779, x1 - x0, 20, stroke=0, fill=1)
        c.setFillColorRGB(0, 0, 0); c.setFont('Pag', 9.9626)
        if new % 2 == 1: c.drawRightString(519.2, 787, str(new))
        else: c.drawString(76.7, 787, str(new))
    overlay_page(w.pages[idx], fn); print('siglas ->', new)
for i in range(N): w.insert_page(chapr.pages[i], A18 + i)
kids = w._root_object['/Pages']['/Kids']; K = list(kids)
order = K[:A18 + N] + K[A18 + N + NO:]
kids.clear()
for k in order: kids.append(k)
w._root_object['/Pages'][NameObject('/Count')] = NumberObject(len(order))
def toc_cont(c):
    step = 14.3; y = 100.0
    c.setFillColorRGB(1, 1, 1); c.rect(C['x0'] - 8, H - 345, 480, 345 - 88, stroke=0, fill=1)
    c.setFillColorRGB(0, 0, 0); c.setFont('Pag', 10.9091)
    c.drawString(C['x0'], H - y, '18'); c.drawString(C['x0'] + 17.5, H - y, C['t18'])
    dots(c, C['x0'] + 17.5 + f(C['t18']) + 5, C['dots_end'], H - y); c.drawRightString(C['pr'], H - y, str(first18))
    for i, t in enumerate(C['s18']):
        lab = '18.%d.' % (i + 1); y += step; xt = max(C['xt'], C['xs'] + f(lab) + 3.5)
        c.drawString(C['xs'], H - y, lab); c.drawString(xt, H - y, t); dots(c, xt + f(t) + 5, C['dots_end'], H - y); c.drawRightString(C['pr'], H - y, str(toc18[lab]))
    y += step; c.drawString(C['xs'], H - y, C['ref']); dots(c, C['xs'] + f(C['ref']) + 4, C['dots_end'], H - y); c.drawRightString(C['pr'], H - y, str(toc18['REF']))
    y += 24.4; c.drawString(C['x0'], H - y, C['tail']); dots(c, C['x0'] + f(C['tail']) + 5, C['dots_end'], H - y)
    c.drawRightString(C['pr'], H - y, str(first18 + N))
overlay_page(CONT, toc_cont)
def tabpages(pdf, pat, n, first):
    out = []; pgs = len(PdfReader(pdf).pages)
    for k in range(1, n + 1):
        for pi in range(pgs):
            t = subprocess.run(['pdftotext', '-f', str(pi + 1), '-l', str(pi + 1), pdf, '-'], capture_output=True, text=True, timeout=60).stdout
            if re.search(r'^(TABLA|TABLE) %s\.%d\.' % (pat, k), t, re.M | re.I): out.append(first + pi); break
    assert len(out) == n, out
    return out
pg16 = tabpages(R16, '16', 6, C['first16']); pg18 = tabpages(chap, '18', 4, first18)
caps18 = [C['short18'].get(i + 1) or toc18['_tabs'][i] for i in range(4)]
def tabs(c):
    yf = C['y_first']
    c.setFillColorRGB(1, 1, 1); c.rect(70, H - 800, 460, 800 - (yf - 7), stroke=0, fill=1)  # v76: cubre también la última fila (y 760-771)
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
