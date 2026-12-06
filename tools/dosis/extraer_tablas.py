# -*- coding: utf-8 -*-
"""Extrae las tablas de los capítulos 4, 7, 8, 14, 15, 16 y 17 de los PDF v78 (ES/EN), con su rótulo, páginas y filas lógicas.
Uso: python3 -I extraer_tablas.py LANG PDF SALIDA.json"""
import sys, os, re, json
sys.path.insert(0, '/home/user/Anestesia_y_Obesidad-ES-21/tools/corpus')
import pymupdf
import visible_text as V

lang, pdf, out = sys.argv[1:4]
RANGES = {'es': {4: (78, 90), 7: (140, 151), 8: (152, 162), 14: (210, 231), 15: (232, 252), 16: (253, 272), 17: (273, 286)},
          'en': {4: (79, 91), 7: (140, 150), 8: (151, 161), 14: (209, 231), 15: (232, 253), 16: (254, 273), 17: (274, 287)}}[lang]
OFFSET = {'es': 33, 'en': 34}[lang]     # página impresa = página PDF - desfase (aprox.; se verifica con la cabecera)
CAP = re.compile(r'^(TABLA|TABLE)\s+(\d{1,2}\.\d{1,2})\.?\s*(.*)$')
d = pymupdf.open(pdf)

def by_first_column(chars, t):
    """Filas lógicas a partir de las líneas de la 1.ª columna: empieza una fila cuando la línea comienza con mayúscula o dígito
    y la anterior no terminaba en guion. Devuelve None si no se puede (1.ª columna vacía)."""
    r0 = t.rows[0]
    cols = [cb for cb in r0.cells if cb]
    if len(cols) < 2: return None
    xb = [(c[0], c[2]) for c in cols]
    # pasar las celdas de la cabecera a límites contiguos
    edges = [xb[0][0] - 1] + [(xb[i][1] + xb[i + 1][0]) / 2 for i in range(len(xb) - 1)] + [xb[-1][1] + 1]
    ty0, ty1 = t.bbox[1], t.bbox[3]
    body = [c for c in chars if edges[0] <= (c[0] + c[2]) / 2 <= edges[-1] and ty0 - 1 <= (c[1] + c[3]) / 2 <= ty1 + 1]
    percol = []
    for k in range(len(xb)):
        sel = [c for c in body if edges[k] <= (c[0] + c[2]) / 2 < edges[k + 1]]
        percol.append(V.lines_from_chars(sel, colgap=1e9))
    hdr_bottom = r0.bbox[3]
    c1 = [l for l in percol[0] if l['y'] > hdr_bottom + 1]
    starts = []
    prev_text = ''
    for l in c1:
        tx = l['text']
        if (tx[0].isupper() or tx[0].isdigit()) and not prev_text.endswith('-') and not tx[0] in '(':
            starts.append(l['y'])
        prev_text = tx
    if not starts: return None
    rows = []
    header = [' '.join(l['text'] for l in col if l['y'] <= hdr_bottom + 1).strip() for col in percol]
    bounds = [s - 3.5 for s in starts] + [1e9]
    for i in range(len(starts)):
        cells = [' '.join(l['text'] for l in col if l['y'] > hdr_bottom + 1 and bounds[i] <= l['y'] < bounds[i + 1]).strip() for col in percol]
        rows.append(cells)
    return [header] + rows

def logical_rows(page, chars, t):
    res = by_first_column(chars, t)
    if res and len(res) >= 3: return [r for r in res if any(r)]
    return logical_rows_old(page, chars, t)

def logical_rows_old(page, chars, t):
    x0, y0, x1, y1 = t.bbox
    phys = []
    for r in t.rows:
        cells = [V._cell_text(chars, cb) if cb else '' for cb in r.cells]
        phys.append((r.bbox[1], r.bbox[3], cells))
    dr = [q for q in page.get_drawings() if q['rect'].height < 1.6 and q['rect'].width > 40]
    ruls = sorted({round(q['rect'].y0, 1) for q in dr if q['rect'].x0 < x1 and q['rect'].x1 > x0 and y0 - 3 <= q['rect'].y0 <= y1 + 3})
    inner = [ry for ry in ruls if phys and phys[0][1] + 1.5 < ry < phys[-1][0] - 1.5] if len(phys) > 2 else []
    logical = []
    for i, (ya, yb, cells) in enumerate(phys):
        if i == 0: logical.append(list(cells)); continue
        if inner:
            new = any(phys[i - 1][1] - 1.0 <= ry <= ya + 1.5 for ry in ruls)
        else:
            nonempty = [c for c in cells if c]
            # continuación: todas las celdas con texto empiezan en minúscula (línea envuelta de la fila anterior)
            new = not (nonempty and all(c[0].islower() or c[0] in '(),;:' for c in nonempty))
            if i == 1: new = True                      # primera fila tras la cabecera
        if new: logical.append(list(cells))
        else:
            for k, ct in enumerate(cells):
                if ct: logical[-1][k] = (logical[-1][k] + ' ' + ct).strip()
    return [r for r in logical if any(r)]

tables = []; last = None
for ch, (a, b) in RANGES.items():
    for pn in range(a, b + 1):
        page = d[pn - 1]
        chars, tot, hid = V.visible_chars(page)
        lines = V.lines_from_chars(chars)
        caps = [(l['y'], CAP.match(l['text'])) for l in lines if CAP.match(l['text'])]
        try: tf = page.find_tables()
        except Exception: continue
        for t in tf.tables:
            if len(t.rows) < 2 or t.col_count < 2: continue
            rows = logical_rows(page, chars, t)
            if len(rows) < 2: continue
            capm = [m for y, m in caps if t.bbox[1] - 80 <= y <= t.bbox[1] + 4]
            above = [l['text'] for l in lines if t.bbox[1] - 45 <= l['y'] <= t.bbox[1] and re.search(r'continuaci|continued', l['text'], re.I)]
            if capm:
                m = capm[0]; cap_y = [y for y, mm in caps if mm is m][0]
                capline = m.group(3)
                nxt = [l['text'] for l in lines if cap_y < l['y'] <= cap_y + 15 and l['y'] < t.bbox[1]]
                if nxt and not capline.rstrip().endswith('.'): capline += ' ' + ' '.join(nxt)
                tables.append(dict(lang=lang, capitulo=ch, tabla=m.group(2), titulo=capline.strip(), pdf_pags=[pn], cabecera=rows[0], filas=rows[1:]))
                last = tables[-1]
            elif last and (above or rows[0] == last['cabecera']) and last['capitulo'] == ch:
                body = rows[1:] if rows[0] == last['cabecera'] else rows
                last['filas'] += body; last['pdf_pags'].append(pn)
for t in tables:
    t['pags_impresas'] = [p - OFFSET for p in t['pdf_pags']]
json.dump(tables, open(out, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print(lang, len(tables), [(t['tabla'], len(t['filas'])) for t in tables])
