# -*- coding: utf-8 -*-
"""Fig. A2.20 (v89): ocho formas de capnograma, esquema propio (no copiado), ES y EN.
Uso: python3 -I capnogramas.py DIR_FUENTES DIR_SALIDA"""
import sys, math
from PIL import Image, ImageDraw, ImageFont
FD, OUT = sys.argv[1], sys.argv[2]
W, H, S = 2362, 1300, 3  # 800x433 pt a 3x
F = lambda sz, b=False: ImageFont.truetype(FD + ('pagella-bold.ttf' if b else 'pagella-regular.ttf'), sz)
AZ, AC, GR, RJ = (21, 61, 107), (16, 128, 140), (150, 155, 165), (190, 40, 40)

def onda(x, base=0, amp=1.0, sube=0.12, mes=0.0, curare=False, tib=False):
    # x en [0,1) dentro de un ciclo: espiración 0–0.62, inspiración 0.62–1
    if x < 0.05: return base
    if x < 0.62:
        t = (x - 0.05) / 0.57
        if tib: return base + amp * (1 - math.exp(-t * 2.2)) / (1 - math.exp(-2.2))
        v = base + amp * min(1, t / sube) * (1 + mes * t)
        if curare and 0.55 < t < 0.68: v -= amp * 0.35 * math.sin((t - 0.55) / 0.13 * math.pi)
        return v
    if x < 0.68: return base + (amp * (1 + mes)) * (1 - (x - 0.62) / 0.06) if not tib else base + amp * (1 - (x - 0.62) / 0.06)
    return base

CASOS = {
 'es': [('Normal', 'meseta casi plana;\nbase en 0 mmHg'), ('Ausente / plana', '¿esófago, desconexión,\nextubación o paro?'),
        ('Aleta de tiburón', 'obstrucción: broncoespasmo,\ntubo acodado, secreciones'), ('Hendidura de curare', 'esfuerzo del paciente:\nfalta relajación o profundidad'),
        ('Base elevada', 'reinhalación: cal sodada,\nválvulas, flujo bajo'), ('EtCO2 en ascenso', 'hipoventilación, CO2 del\nneumoperitoneo, ¿hipertermia maligna?'),
        ('Caída brusca', 'con hipotensión: embolia\no bajo gasto'), ('Baja e irregular', 'fuga del manguito o\nmuestreo diluido')],
 'en': [('Normal', 'near-flat plateau;\nbaseline at 0 mmHg'), ('Absent / flat', 'oesophagus, disconnection,\nextubation or arrest?'),
        ('Shark fin', 'obstruction: bronchospasm,\nkinked tube, secretions'), ('Curare cleft', 'patient effort: inadequate\nrelaxation or depth'),
        ('Raised baseline', 'rebreathing: soda lime,\nvalves, low flow'), ('Rising EtCO2', 'hypoventilation, insufflated\nCO2, malignant hyperthermia?'),
        ('Sudden fall', 'with hypotension: embolism\nor low output'), ('Low and irregular', 'cuff leak or\ndiluted sampling')]}

def panel(d, x0, y0, w, h, k):
    d.rectangle([x0, y0, x0 + w, y0 + h], outline=(205, 210, 218), width=3)
    pts = []
    for i in range(0, w - 40):
        xx = i / (w - 40) * 3; c = int(xx); f = xx - c
        if k == 0: v = onda(f, mes=0.04)
        elif k == 1: v = 0.0
        elif k == 2: v = onda(f, tib=True, amp=0.95)
        elif k == 3: v = onda(f, mes=0.04, curare=(c == 1))
        elif k == 4: v = onda(f, base=0.22, amp=0.8, mes=0.04)
        elif k == 5: v = onda(f, amp=0.6 + 0.17 * c, mes=0.04)
        elif k == 6: v = onda(f, amp=[1, 0.55, 0.22][c], mes=0.04)
        else: v = onda(f, amp=0.45 + 0.1 * math.sin(c * 2.3), sube=0.35, mes=-0.35) if True else 0
        pts.append((x0 + 20 + i, y0 + h - 40 - v * (h - 230)))
    d.line([(x0 + 20, y0 + h - 40), (x0 + w - 20, y0 + h - 40)], fill=GR, width=2)
    d.line(pts, fill=AZ if k == 0 else AC, width=7, joint='curve')

for L in ('es', 'en'):
    im = Image.new('RGB', (W, H), 'white'); d = ImageDraw.Draw(im)
    pw, ph = 560, 590
    for k, (t, s) in enumerate(CASOS[L]):
        r, c = divmod(k, 4); x0 = 20 + c * (pw + 26); y0 = 20 + r * (ph + 40)
        panel(d, x0, y0, pw, ph, k)
        d.text((x0 + 22, y0 + 16), t, font=F(50, True), fill=AZ if k == 0 else (25, 25, 25))
        d.multiline_text((x0 + 22, y0 + 76), s, font=F(33), fill=(60, 60, 60), spacing=14)
    im.save(OUT + '/capnogramas_%s.png' % L, dpi=(300, 300))
print('ok')
