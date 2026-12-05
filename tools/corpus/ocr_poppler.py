# -*- coding: utf-8 -*-
"""OCR de una página renderizada con poppler (sin PyMuPDF), para páginas con capas apiladas gigantes.
Uso: OCR_LANG=spa python3 -I ocr_poppler.py PDF PAGINA SALIDA.pkl"""
import sys, os, subprocess, tempfile, pickle
import numpy as np
pdf, pn, out = sys.argv[1], int(sys.argv[2]), sys.argv[3]
lang = os.environ.get('OCR_LANG', 'spa'); dpi = 250; zoom = dpi / 72.0
with tempfile.TemporaryDirectory() as td:
    subprocess.run(['pdftoppm', '-r', str(dpi), '-f', str(pn), '-l', str(pn), '-gray', '-singlefile', '-png', pdf, os.path.join(td, 'q')],
                   check=True, timeout=2400)
    r = subprocess.run(['tesseract', os.path.join(td, 'q.png'), 'stdout', '-l', lang, '--psm', '4', '-c', 'preserve_interword_spaces=1', 'tsv'],
                       capture_output=True, text=True, timeout=300)
rows = {}
for ln in r.stdout.splitlines()[1:]:
    f = ln.split('\t')
    if len(f) < 12 or f[0] != '5': continue
    try: conf = float(f[10])
    except ValueError: continue
    txt = f[11].strip()
    if not txt or conf < 25: continue
    rows.setdefault((int(f[2]), int(f[3]), int(f[4])), []).append((int(f[6]), int(f[7]), int(f[8]), int(f[9]), txt))
lines = []
for key, ws in rows.items():
    ws.sort()
    top = min(w[1] for w in ws); bot = max(w[1] + w[3] for w in ws)
    hh = float(np.median([w[3] for w in ws])) / zoom
    lines.append(dict(y=(top + 0.78 * (bot - top)) / zoom, x0=ws[0][0] / zoom, x1=(ws[-1][0] + ws[-1][2]) / zoom,
                      size=round(hh * 1.35, 1), italic=False, bold=False, text=' '.join(w[4] for w in ws), ocr=True))
lines.sort(key=lambda l: (round(l['y'] / 3), l['x0']))
pickle.dump((pn, lines, sum(len(l['text']) for l in lines), 0, [], '', 'ocr'), open(out, 'wb'))
print('ok', pn, len(lines))
