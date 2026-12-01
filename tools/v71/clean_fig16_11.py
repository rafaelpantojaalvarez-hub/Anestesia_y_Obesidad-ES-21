# -*- coding: utf-8 -*-
# Figura 16.11: quita las cifras sin respaldo en el texto (dosis, duracion, escala RVA) y la marca de agua.
# Uso: python3 -I clean_fig16_11.py entrada.jpg salida.jpg [vista.png]
import sys, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
src, dst = sys.argv[1], sys.argv[2]
FD = '/usr/share/fonts/opentype/inter/Inter-%s.otf'
a = np.array(Image.open(src).convert('RGB'))
def wipe(rect, r=6):           # borra toda la zona (fondo plano)
    global a
    x0, y0, x1, y1 = rect; m = np.zeros(a.shape[:2], np.uint8); m[y0:y1, x0:x1] = 255
    a = cv2.inpaint(a, m, r, cv2.INPAINT_TELEA)
def erase_dark(rect, thr=150, it=2):   # borra solo los pixeles oscuros (texto) de la zona
    global a
    x0, y0, x1, y1 = rect; reg = a[y0:y1, x0:x1].astype(int)
    m = (reg.max(2) < thr).astype(np.uint8) * 255; m = cv2.dilate(m, np.ones((3, 3), np.uint8), iterations=it)
    full = np.zeros(a.shape[:2], np.uint8); full[y0:y1, x0:x1] = m
    a = cv2.inpaint(a, full, 5, cv2.INPAINT_TELEA)
# --- cifras en los viales
erase_dark((492, 458, 598, 486))      # «0,1–0,2 mg»
erase_dark((790, 440, 828, 468))      # «1 g»
erase_dark((1060, 442, 1118, 468))    # «30 mg»
erase_dark((1344, 452, 1430, 484), 170, 2)    # «4–8 mg»
erase_dark((572, 468, 598, 490), 150, 1)       # resto de «mg» en el vial de morfina
# --- cifras en las tarjetas
wipe((440, 555, 668, 650)); wipe((700, 550, 925, 650)); wipe((950, 545, 1235, 626))
wipe((1262, 545, 1500, 625)); wipe((1530, 545, 1965, 655))
# --- escala «RVA 0-10» y marca de agua
erase_dark((1168, 1154, 1274, 1180), 160)
a[1202:1262, 1858:1982] = cv2.resize(a[1202:1262, 1772:1850], (124, 60), interpolation=cv2.INTER_LINEAR)   # marca de agua: se rellena con el fondo de la banda
pil = Image.fromarray(a)
def text(cx, cy, t, size, weight, color=(25, 25, 25), maxw=None):
    S = 4; f = ImageFont.truetype(FD % weight, size * S); w = int(f.getlength(t)) + 40; h = int(size * S * 1.6)
    m = Image.new('L', (w, h), 0); ImageDraw.Draw(m).text((20, int(h * 0.72)), t, font=f, fill=255, anchor='ls')
    m = m.crop(m.getbbox()); m = m.resize((max(1, m.width // S), max(1, m.height // S)), Image.LANCZOS)
    if maxw and m.width > maxw: m = m.resize((maxw, m.height), Image.LANCZOS)
    pil.paste(Image.new('RGB', m.size, color), (int(cx - m.width / 2), int(cy - m.height / 2)), m)
text(545, 570, 'Morfina', 25, 'Regular'); text(545, 598, 'intratecal', 25, 'Bold')
text(812, 582, 'Vía intravenosa', 25, 'Bold', maxw=200)
text(1090, 556, 'Ketorolaco', 25, 'Regular'); text(1090, 584, 'vía intravenosa', 25, 'Bold', maxw=200)
text(1380, 580, 'vía intravenosa', 25, 'Bold', maxw=215)
text(1747, 572, 'Técnica locorregional', 25, 'Regular', maxw=400); text(1747, 602, 'de pared abdominal', 25, 'Regular', maxw=400)
pil.save(dst, quality=95)
if len(sys.argv) > 3: pil.save(sys.argv[3])
print('ok', dst)
