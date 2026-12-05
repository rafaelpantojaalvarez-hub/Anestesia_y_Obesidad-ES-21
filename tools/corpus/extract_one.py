# -*- coding: utf-8 -*-
"""Extrae una página en modo 'exact' (orden de dibujo, restos tapados) o 'ink' (comprobación de tinta en el render, para páginas
con capas apiladas gigantes). Uso: python3 -I extract_one.py PDF PAGINA MODO SALIDA.pkl"""
import sys, os, pickle, resource
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import pymupdf
import visible_text as V
pdf, pn, mode, out = sys.argv[1], int(sys.argv[2]), sys.argv[3], sys.argv[4]
INDEX_PAGES = range(11, 26)
if mode == 'exact':
    resource.setrlimit(resource.RLIMIT_AS, (3_500_000_000, 3_500_000_000))
doc = pymupdf.open(pdf); pg = doc[pn - 1]

def ink_chars(page):
    raw = page.get_text('rawdict', flags=pymupdf.TEXTFLAGS_RAWDICT | pymupdf.TEXT_PRESERVE_LIGATURES)
    zoom = 110 / 72.0
    pix = page.get_pixmap(matrix=pymupdf.Matrix(zoom, zoom), colorspace=pymupdf.csGRAY, alpha=False)
    img = np.frombuffer(pix.samples, dtype=np.uint8).reshape(pix.height, pix.width)
    out = []; total = 0; hidden = 0
    for blk in raw['blocks']:
        for ln in blk.get('lines', []):
            for spn in ln['spans']:
                font = spn['font']; it = 'Italic' in font or 'Oblique' in font; bd = 'Bold' in font
                for ch in spn['chars']:
                    c = ch['c']; bb = ch['bbox']; oy = ch['origin'][1]
                    if c == ' ':
                        out.append((bb[0], bb[1], bb[2], bb[3], oy, spn['size'], it, bd, ' ')); continue
                    total += 1
                    x0, y0, x1, y1 = int(bb[0] * zoom), int(bb[1] * zoom), int(np.ceil(bb[2] * zoom)), int(np.ceil(bb[3] * zoom))
                    x0 = max(x0, 0); y0 = max(y0, 0)
                    reg = img[y0:max(y1, y0 + 1), x0:max(x1, x0 + 1)]
                    if reg.size == 0 or (reg < 170).mean() < 0.035:
                        hidden += 1; continue
                    out.append((bb[0], bb[1], bb[2], bb[3], oy, spn['size'], it, bd, V._norm(c)))
    uniq = []; seen = {}
    for c in sorted(out, key=lambda c: (round(c[4], 1), c[0])):
        if c[8] != ' ':
            k = (round(c[0]), round(c[4]), c[8]); dup = False
            for i in (-1, 0, 1):
                for j in (-3, -2, -1, 0, 1, 2, 3):
                    for q in seen.get((k[0] + i, k[1] + j, c[8]), ()):
                        if abs(q[0] - c[0]) < 1.0 and abs(q[4] - c[4]) < 3.0: dup = True
            if dup: hidden += 1; continue
            seen.setdefault(k, []).append(c)
        uniq.append(c)
    return uniq, total, hidden

def ocr_lines(page, lang):
    import subprocess, tempfile, re as _re
    dpi = 250; zoom = dpi / 72.0
    with tempfile.TemporaryDirectory() as td:
        png = os.path.join(td, 'p.png')
        try:
            pix = page.get_pixmap(matrix=pymupdf.Matrix(zoom, zoom), colorspace=pymupdf.csGRAY, alpha=False); pix.save(png)
        except Exception:      # páginas con capas gigantes: renderizar con poppler
            subprocess.run(['pdftoppm', '-r', str(dpi), '-f', str(pn), '-l', str(pn), '-gray', '-singlefile', '-png', pdf, os.path.join(td, 'q')],
                           check=True, timeout=300)
            os.replace(os.path.join(td, 'q.png'), png)
        r = subprocess.run(['tesseract', png, 'stdout', '-l', lang, '--psm', '4', '-c', 'preserve_interword_spaces=1', 'tsv'],
                           capture_output=True, text=True, timeout=180)
    rows = {}
    for ln in r.stdout.splitlines()[1:]:
        f = ln.split('\t')
        if len(f) < 12 or f[0] != '5': continue
        try: conf = float(f[10])
        except ValueError: continue
        txt = f[11].strip()
        if not txt or conf < 25: continue
        key = (int(f[2]), int(f[3]), int(f[4]))
        l, t, w, h = int(f[6]), int(f[7]), int(f[8]), int(f[9])
        rows.setdefault(key, []).append((l, t, w, h, txt))
    lines = []
    for key, ws in rows.items():
        ws.sort()
        text = ' '.join(w[4] for w in ws)
        top = min(w[1] for w in ws); bot = max(w[1] + w[3] for w in ws)
        hh = float(np.median([w[3] for w in ws])) / zoom
        lines.append(dict(y=(top + 0.78 * (bot - top)) / zoom, x0=ws[0][0] / zoom, x1=(ws[-1][0] + ws[-1][2]) / zoom,
                          size=round(hh * 1.35, 1), italic=False, bold=False, text=text, ocr=True))
    lines.sort(key=lambda l: (round(l['y'] / 3), l['x0']))
    return lines

if mode == 'ocr':
    lines = ocr_lines(pg, os.environ.get('OCR_LANG', 'spa'))
    pickle.dump((pn, lines, sum(len(l['text']) for l in lines), 0, [], '', 'ocr'), open(out, 'wb'))
    sys.exit(0)

try:
    ch, tot, hid = V.visible_chars(pg) if mode == 'exact' else ink_chars(pg)
    tabs = [] if pn in INDEX_PAGES else V.page_tables(pg, ch)
    if tabs:
        def intab(c):
            cx, cy = (c[0] + c[2]) / 2, (c[1] + c[3]) / 2
            return any(t['bbox'][0] - 1 <= cx <= t['bbox'][2] + 1 and t['bbox'][1] - 1 <= cy <= t['bbox'][3] + 1 for t in tabs)
        ch = [c for c in ch if not intab(c)]
    r = (pn, V.lines_from_chars(ch), tot, hid, tabs, '', mode)
except MemoryError:
    sys.exit(3)
pickle.dump(r, open(out, 'wb'))
