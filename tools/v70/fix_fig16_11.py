# -*- coding: utf-8 -*-
# Corrige los textos con errores de la figura 16.11 (imagen del autor, 2000x1332): borra el texto erroneo (inpainting)
# y lo vuelve a escribir con Inter. Uso: python3 -I fix_fig16_11.py entrada.jpg salida.jpg [vista.png]
import sys, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
src, dst = sys.argv[1], sys.argv[2]
FD = '/usr/share/fonts/opentype/inter/Inter-%s.otf'
a = np.array(Image.open(src).convert('RGB'))
def erase(rect, mode='dark', thr=120, it=2):
    global a
    x0, y0, x1, y1 = rect; reg = a[y0:y1, x0:x1].astype(int)
    m = ((reg.max(2) < thr) if mode == 'dark' else (reg.min(2) > thr)).astype(np.uint8) * 255
    m = cv2.dilate(m, np.ones((3, 3), np.uint8), iterations=it)
    full = np.zeros(a.shape[:2], np.uint8); full[y0:y1, x0:x1] = m
    a = cv2.inpaint(a, full, 5, cv2.INPAINT_TELEA)
pil = None
jobs = []
def put(rect, lines, weight='Regular', color=(25, 25, 25), size=24, align='l', mode='dark', thr=120, it=2, lead=None, fit=True):
    """rect: zona del texto antiguo (se borra); lines: lineas nuevas; size en px; alineacion l/c dentro del rect"""
    jobs.append((rect, lines, weight, color, size, align, lead, fit)); erase(rect, mode, thr, it)
# ---- tarjetas y viales (texto oscuro sobre fondo claro)
put((505, 487, 590, 512), ['intratecal'], 'Regular', (60, 60, 60), 17, 'c', thr=150)                   # «Intvotece°»
put((1050, 420, 1137, 442), ['Ketorolaco'], 'Regular', (60, 60, 60), 17, 'c', thr=150)                  # «Ketorolacs»
put((1018, 596, 1162, 628), ['cada 6–8 h'], 'Bold', (25, 25, 25), 25, 'c', thr=150)                      # «coda 6–6 h»
put((722, 610, 896, 644), ['(máx. 4 g/24 h)'], 'Regular', (25, 25, 25), 22, 'c', thr=150)               # «(mzs, 4 g/24 h)»
put((962, 626, 1228, 652), ['(si no hay contraindicaciones)'], 'Italic', (25, 25, 25), 19, 'c', thr=130)  # italica
put((1316, 420, 1432, 452), ['Dexametasona'], 'Regular', (60, 60, 60), 18, 'c', thr=150)                # «Dexametlicona»
put((1312, 576, 1450, 599), ['(dosis única'], 'Regular', (25, 25, 25), 22, 'c', thr=150)                 # «(dosis onica»
put((1268, 628, 1492, 654), ['(analgésico y antiemético)'], 'Regular', (25, 25, 25), 19, 'c', thr=130)   # «(analgests y entlemético)»
# ---- TC: etiquetas blancas sobre fondo oscuro
put((1572, 356, 1612, 378), ['Piel'], 'Regular', (240, 240, 240), 17, 'l', mode='light', thr=150)
put((1536, 388, 1624, 434), ['Tejido', 'subcutáneo'], 'Regular', (240, 240, 240), 17, 'l', mode='light', thr=150, lead=20)
put((1852, 360, 1972, 384), ['Oblicuo externo'], 'Regular', (240, 240, 240), 17, 'l', mode='light', thr=150)
put((1852, 402, 1972, 428), ['Oblicuo interno'], 'Regular', (240, 240, 240), 17, 'l', mode='light', thr=150)
put((1540, 480, 1640, 522), ['Transverso', 'del abdomen'], 'Regular', (240, 240, 240), 17, 'l', mode='light', thr=150, lead=20)
# ---- banda inferior (texto blanco sobre azul oscuro, y negro sobre gris)
put((198, 700, 262, 726), ['Alerta'], 'Regular', (240, 240, 240), 22, 'l', mode='light', thr=170)
put((52, 1050, 248, 1092), ['Parámetros'], 'Bold', (245, 245, 245), 31, 'c', mode='light', thr=175, it=2)
put((60, 1118, 240, 1158), ['cada hora'], 'Bold', (245, 245, 245), 31, 'c', mode='light', thr=175, it=2)
put((474, 1252, 596, 1290), ['opioides,'], 'Regular', (25, 25, 25), 28, 'l', thr=130)
put((590, 1104, 726, 1134), ['Frecuencia'], 'Regular', (25, 25, 25), 24, 'c', thr=130)
put((598, 1134, 730, 1162), ['respiratoria'], 'Regular', (25, 25, 25), 24, 'c', thr=130)
put((630, 1163, 700, 1190), ['(FR)'], 'Regular', (25, 25, 25), 24, 'c', thr=130)
put((412, 1160, 492, 1190), ['(SpO₂)'], 'Regular', (25, 25, 25), 24, 'c', thr=130)
pil = Image.fromarray(a)
for rect, lines, weight, color, size, align, lead, fit in jobs:
    x0, y0, x1, y1 = rect; S = 4; f = ImageFont.truetype(FD % weight, size * S)
    lead = lead or size * 1.25
    for i, t in enumerate(lines):
        w = int(f.getlength(t)) + 40; h = int(size * S * 1.6)
        m = Image.new('L', (w, h), 0); ImageDraw.Draw(m).text((20, int(h * 0.72)), t, font=f, fill=255, anchor='ls')
        bb = m.getbbox(); m = m.crop(bb); tw = m.width / S; th = m.height / S
        m = m.resize((max(1, int(round(m.width / S))), max(1, int(round(m.height / S)))), Image.LANCZOS)
        maxw = x1 - x0
        if fit and m.width > maxw: m = m.resize((maxw, m.height), Image.LANCZOS)
        px = x0 + (maxw - m.width) // 2 if align == 'c' else x0
        # linea base: base del rect para una linea; con varias, distribuidas desde el centro vertical
        yc = (y0 + y1) / 2 + (i - (len(lines) - 1) / 2) * lead
        py = int(yc - m.height / 2)
        pil.paste(Image.new('RGB', m.size, color), (px, py), m)
pil.save(dst, quality=95)
if len(sys.argv) > 3: pil.save(sys.argv[3])
print('ok', dst)
