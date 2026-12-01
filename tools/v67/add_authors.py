# -*- coding: utf-8 -*-
# Anade bajo el titulo de cada capitulo los autores (azul medio), midiendo la posicion de la ultima linea del titulo
# en cada pagina de apertura. Uso: python3 -I add_authors.py LANG src.pdf openers.json dst.pdf
import sys, io, json, glob, os, subprocess
import numpy as np
from PIL import Image
from pypdf import PdfReader, PdfWriter
from reportlab.pdfgen import canvas
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
SCR = '/tmp/claude-0/-home-user-Anestesia-y-Obesidad-ES-21/502ba37a-38d7-5840-85ea-e54864412c7c/scratchpad'
pdfmetrics.registerFont(TTFont('Pag', SCR + '/fonts/pagella-regular.ttf'))
H = 841.89
lang, src, ojson, dst = sys.argv[1:5]
openers = json.load(open(ojson))
AU = {1: ["Dr. Andrés Hassen"], 2: ["Dr. Henry Burgos", "Dr. Rafael Pantoja"], 3: ["Dr. Ashish Sinha"],
      4: ["Dr. Juan Insignares", "Dr. Rafael Pantoja"], 5: ["Dra. Laura Ruiz", "Dr. Pedro Lopier"],
      6: ["Dr. Ricardo Alejandrino", "Dr. Rafael Pantoja"], 7: ["Dra. Claudia Gómez", "Dr. Rafael Pantoja"],
      8: ["Dr. Juan Insignares", "Dr. Ashish Sinha"], 9: ["Dr. Ashish Sinha", "Dr. Henry Burgos"],
      10: ["Dr. Rafael Pantoja"], 11: ["Dr. Rafael Pantoja", "Dr. Andrés Hassen"],
      12: ["Dr. Juan Insignares", "Dr. Pedro Lopier"], 13: ["Dr. Rafael Pantoja"],
      14: ["Dra. Lilia Esther Ramírez", "Dr. Rafael Pantoja"], 15: ["Dra. Lilia Esther Ramírez", "Dr. Rafael Pantoja"],
      16: ["Dr. Rafael Pantoja", "Dr. Carlos A. León"], 17: ["Dr. Rafael Pantoja"], 18: ["Dr. Paul Barach"]}
if lang == 'en':
    AU = {k: [x.replace('Dra.', 'Dr.') for x in v] for k, v in AU.items()}
COL = (0.227, 0.431, 0.647)
SIZE = 11.0
def measure(pdf, page):
    for g in glob.glob('/tmp/s18/op/mm-*.png'): os.remove(g)
    subprocess.run(['pdftoppm', '-r', '100', '-f', str(page), '-l', str(page), '-png', pdf, '/tmp/s18/op/mm'], check=True)
    im = np.array(Image.open(sorted(glob.glob('/tmp/s18/op/mm-*.png'))[-1]).convert('L')); os.remove(sorted(glob.glob('/tmp/s18/op/mm-*.png'))[-1])
    dark = im < 150
    rows = dark[:int(im.shape[0] * 0.60)].sum(axis=1)
    ink = [y for y in range(60, len(rows)) if rows[y] > 0]
    cl = []; s = ink[0]; p = ink[0]
    for y in ink[1:]:
        if y - p > 5: cl.append((s, p)); s = y
        p = y
    cl.append((s, p))
    # lineas de titulo: grupos de entre 15 y 45 px de alto (excluye la etiqueta CAPITULO, reglas e imagenes)
    tl = [c for c in cl if 15 <= c[1] - c[0] + 1 <= 45]
    assert tl, (page, cl[:6])
    # primera linea de titulo y las consecutivas (separacion < 40 px)
    group = [tl[0]]
    for c in tl[1:]:
        if c[0] - group[-1][1] < 40: group.append(c)
        else: break
    last = group[-1]
    prof = rows_all = dark[last[0]:last[1] + 1].sum(axis=1)
    base = last[0] + max(i for i, v in enumerate(prof) if v >= 0.35 * prof.max())   # fila de la linea base
    cols = np.where(dark[group[0][0]:last[1] + 1].sum(axis=0) > 0)[0]
    return base * 0.72, cols.min() * 0.72, len(group)
w = PdfWriter(clone_from=src)
for page, ch in openers:
    bottom, x0, ng = measure(src, page)
    y = H - (bottom + 19.0)
    txt = ' · '.join(AU[ch]) if False else ',  '.join(AU[ch])
    buf = io.BytesIO(); c = canvas.Canvas(buf, pagesize=(595.28, H))
    c.setFillColorRGB(*COL); c.setFont('Pag', SIZE); c.drawString(x0, y, txt); c.showPage(); c.save(); buf.seek(0)
    w.pages[page - 1].merge_page(PdfReader(buf).pages[0])
    print(page, ch, 'lineas', ng, 'x0', round(x0, 1), 'y', round(bottom, 1), txt)
w.write(dst); print('ok', dst)
