# -*- coding: utf-8 -*-
# v78: actualiza en el índice general y en el índice de tablas las entradas del capítulo 7
# (números de página y rótulos de las tablas 7.1-7.5), con rectángulo blanco + texto nuevo.
# Uso: python3 -I patch_front7.py LANG src.pdf dst.pdf config.json
#   config.json: {"toc": {"7.5.": 111, ...}, "tabs": [[cap1, pag1], ... 5 entradas], "toc_pages": {...}}
import sys, io, json
from pypdf import PdfReader, PdfWriter
from reportlab.pdfgen import canvas
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
SCR = '/tmp/claude-0/-home-user-Anestesia-y-Obesidad-ES-21/502ba37a-38d7-5840-85ea-e54864412c7c/scratchpad'
pdfmetrics.registerFont(TTFont('Pag', SCR + '/fonts/pagella-regular.ttf'))
H = 841.89
lang, src, dst, cfgp = sys.argv[1:5]
cfg = json.load(open(cfgp, encoding='utf-8'))
f = lambda t, s=10.9091: pdfmetrics.stringWidth(t, 'Pag', s)
BASE = 8.75   # línea base = yMin + BASE (coordenadas desde arriba)
def overlay(page, fn):
    buf = io.BytesIO(); c = canvas.Canvas(buf, pagesize=(595.28, H)); fn(c); c.showPage(); c.save(); buf.seek(0)
    page.merge_page(PdfReader(buf).pages[0])
def white(c, x0, x1, ytop, ybot):
    c.setFillColorRGB(1, 1, 1); c.rect(x0, H - ybot, x1 - x0, ybot - ytop, stroke=0, fill=1); c.setFillColorRGB(0, 0, 0)
def dots(c, x1, x2, y):
    # puntos con el paso y la fase de los índices originales (8,2 pt; último en x = 488,3)
    c.setFont('Pag', 10.9091); k = int((488.3 - x1) // 8.2)
    x = 488.3 - 8.2 * k
    while x <= 488.4:
        c.drawString(x, y, '.'); x += 8.2
w = PdfWriter(clone_from=src)
# --- índice general: sólo números
def toc(c):
    for lab, (ytop, new) in cfg['toc'].items():
        white(c, 494, 524, ytop - 1.0, ytop + 13.0)
        c.setFont('Pag', 10.9091); c.drawRightString(518.3, H - (ytop + BASE), str(new))
overlay(w.pages[cfg['toc_page']], toc)
# --- índice de tablas: entradas 7.1-7.5 completas
def tabs(c):
    y0 = cfg['tabs_top']
    white(c, 78, 525, y0 - 2.5, cfg['tabs_bottom'])
    y = y0
    for i, (cap, pg) in enumerate(cfg['tabs']):
        words = cap.split(); lines = []; cur = ''
        for wd in words:
            t = (cur + ' ' + wd).strip()
            if f(t) > 372 and cur: lines.append(cur); cur = wd
            else: cur = t
        lines.append(cur)
        c.setFont('Pag', 10.9091); c.drawString(84.7, H - (y + BASE), '7.%d.' % (i + 1))
        for j, ln in enumerate(lines):
            if j: y += 14.2
            c.drawString(113.0, H - (y + BASE), ln)
        dots(c, 113.0 + f(lines[-1]) + 4, 491.0, H - (y + BASE)); c.drawRightString(518.3, H - (y + BASE), str(pg))
        y += 14.2
overlay(w.pages[cfg['list_page']], tabs)
w.write(dst); print('ok', dst, len(w.pages))
