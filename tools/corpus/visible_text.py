# -*- coding: utf-8 -*-
"""Extrae SOLO el texto visible de una página de los PDF del libro.
Base: el texto de MuPDF (stext), que ya respeta los recortes de las «tiras» del libro, con Unicode y espacios correctos.
Además se descartan los caracteres tapados por rectángulos blancos dibujados DESPUÉS (restos de ediciones por superposición),
usando el orden de dibujo (seqno) de PyMuPDF get_texttrace/get_drawings. Requiere PyMuPDF."""
import re
import numpy as np
import pymupdf

LIG = {'ﬀ': 'ff', 'ﬁ': 'fi', 'ﬂ': 'fl', 'ﬃ': 'ffi', 'ﬄ': 'ffl', '­': ''}
def _norm(ch):
    return LIG.get(ch, ch)

def visible_chars(page):
    """Devuelve ([(x0,y0,x1,y1,origin_y,size,italic,bold,char)], n_total, n_descartados)."""
    tt = page.get_texttrace()
    dr = page.get_drawings()
    occ = [(d['seqno'], d['rect']) for d in dr
           if d.get('fill') is not None and all(c >= 0.985 for c in d['fill']) and (d.get('fill_opacity') or 1) >= 0.99
           and d['rect'].width > 0.5 and d['rect'].height > 0.5]
    if occ:
        oseq = np.array([o[0] for o in occ]); orect = np.array([[o[1].x0, o[1].y0, o[1].x1, o[1].y1] for o in occ])
    # índice del texto con orden de dibujo, por posición de origen
    idx = {}
    for sp in tt:
        if sp['type'] != 0: continue
        col = sp.get('color') or (0, 0, 0)
        white = all(c >= 0.985 for c in col) or sp.get('opacity', 1) == 0
        for c in sp['chars']:
            idx.setdefault((round(c[2][0] / 0.6), round(c[2][1] / 0.6)), []).append((sp['seqno'], chr(c[0]), white, c[3]))
    raw = page.get_text('rawdict', flags=pymupdf.TEXTFLAGS_RAWDICT | pymupdf.TEXT_PRESERVE_LIGATURES)
    out = []; total = 0; hidden = 0
    for blk in raw['blocks']:
        for ln in blk.get('lines', []):
            for spn in ln['spans']:
                font = spn['font']; italic = 'Italic' in font or 'Oblique' in font; bold = 'Bold' in font
                for ch in spn['chars']:
                    c = ch['c']
                    ox, oy = ch['origin']; bb = ch['bbox']
                    if c == ' ':
                        out.append((bb[0], bb[1], bb[2], bb[3], oy, spn['size'], italic, bold, ' ')); continue
                    total += 1
                    kx, ky = round(ox / 0.6), round(oy / 0.6)
                    cands = [t for i in (-1, 0, 1) for j in (-1, 0, 1) for t in idx.get((kx + i, ky + j), [])]
                    if not cands: hidden += 1; continue   # carácter sintético de MuPDF sin dibujo real
                    if cands:
                        same = [t for t in cands if t[1] == c or _norm(c).startswith(t[1])]
                        top = max(same or cands, key=lambda t: t[0])
                        if top[2]: hidden += 1; continue
                        if occ:
                            sel = oseq > top[0]
                            if sel.any():
                                r = orect[sel]
                                area = max((bb[2] - bb[0]) * (bb[3] - bb[1]), 1e-6)
                                ix = np.clip(np.minimum(r[:, 2], bb[2]) - np.maximum(r[:, 0], bb[0]), 0, None)
                                iy = np.clip(np.minimum(r[:, 3], bb[3]) - np.maximum(r[:, 1], bb[1]), 0, None)
                                if (ix * iy).max() >= 0.5 * area: hidden += 1; continue
                    out.append((bb[0], bb[1], bb[2], bb[3], oy, spn['size'], italic, bold, _norm(c)))
    # capas idénticas apiladas (mismo texto redibujado casi en el mismo sitio): conservar una copia
    uniq = []; seen = {}
    for c in sorted(out, key=lambda c: (round(c[4], 1), c[0])):
        if c[8] != ' ':
            k = (round(c[0]), round(c[4]), c[8])
            dup = False
            for i in (-1, 0, 1):
                for j in (-3, -2, -1, 0, 1, 2, 3):
                    for q in seen.get((k[0] + i, k[1] + j, c[8]), ()):
                        if abs(q[0] - c[0]) < 1.0 and abs(q[4] - c[4]) < 3.0: dup = True
            if dup: hidden += 1; continue
            seen.setdefault(k, []).append(c)
        uniq.append(c)
    return uniq, total, hidden

def lines_from_chars(chars, colgap=14.0):
    """Agrupa caracteres en líneas (por línea base). Columnas separadas por ' | '. [dict(y,x0,x1,size,italic,bold,text)]."""
    if not chars: return []
    sizes_all = [c[5] for c in chars if c[8] != ' ']
    med = float(np.median(sizes_all)) if sizes_all else 10.0
    main = [c for c in chars if c[5] >= 0.86 * med or c[8] == ' ']
    small = [c for c in chars if not (c[5] >= 0.86 * med or c[8] == ' ')]
    main = sorted(main, key=lambda c: (round(c[4] / 1.8), c[0]))
    rows = []
    for c in main:
        if rows and abs(rows[-1][0][4] - c[4]) < 2.6: rows[-1].append(c)
        else: rows.append([c])
    # subíndices/superíndices y letra pequeña: se unen a la fila principal más cercana
    for c in small:
        best = None; bd = 1e9
        for r in rows:
            dy = abs(r[0][4] - c[4])
            xs0 = min(q[0] for q in r) - 3; xs1 = max(q[2] for q in r) + 3
            if dy < 7.5 and xs0 <= c[0] <= xs1 and dy < bd: best, bd = r, dy
        if best is not None: best.append(c)
        else: rows.append([c])
    rows.sort(key=lambda r: (r[0][4]))
    lines = []
    for r in rows:
        r.sort(key=lambda c: c[0])
        txt = ''; last = None; sizes = []; it = 0; bd = 0
        for c in r:
            ch = c[8]
            if last is not None and ch != ' ':
                gap = c[0] - last[2]
                if gap > colgap and txt.strip() not in ('–', '•', '-') and not re.fullmatch(r'\d{1,2}\.', txt.strip()): txt = txt.rstrip() + ' | '
                elif gap > colgap: txt = txt.rstrip() + ' '
                elif gap > 0.16 * c[5] and not txt.endswith(' '): txt += ' '
            if ch == ' ' and last is not None and (c[2] - last[2] > colgap) : txt = txt.rstrip() + ' | '; last = c; continue
            txt += ch
            if ch != ' ': last = c
            sizes.append(c[5]); it += c[6]; bd += c[7]
        txt = re.sub(r' {2,}', ' ', txt).strip(' ')
        if not txt: continue
        lines.append(dict(y=r[0][4], x0=r[0][0], x1=r[-1][2], size=float(np.median(sizes)), italic=it > len(r) / 2,
                          bold=bd > len(r) / 2, text=txt))
    return lines

def _cell_text(chars, bb):
    sel = [c for c in chars if bb[0] - 1 <= (c[0] + c[2]) / 2 <= bb[2] + 1 and bb[1] - 1 <= (c[1] + c[3]) / 2 <= bb[3] + 1]
    ls = lines_from_chars(sel, colgap=1e9)
    return re.sub(r'\s+', ' ', ' '.join(l['text'] for l in ls)).strip()

def page_tables(page, chars):
    """Tablas del libro (con rótulo cercano) como filas lógicas: las filas físicas se agrupan por las líneas separadoras."""
    try:
        tf = page.find_tables()
    except Exception:
        return []
    out = []
    dr = None
    for t in tf.tables:
        x0, y0, x1, y1 = t.bbox
        rows = t.rows
        if len(rows) < 3 or t.col_count < 2: continue
        if dr is None:
            dr = [d for d in page.get_drawings() if d['rect'].height < 1.6 and d['rect'].width > 40]
        ruls = sorted({round(d['rect'].y0, 1) for d in dr if d['rect'].x0 < x1 and d['rect'].x1 > x0 and y0 - 3 <= d['rect'].y0 <= y1 + 3})
        # filas físicas con su texto por celda
        phys = []
        for r in rows:
            cells = []
            for cb in r.cells:
                cells.append(_cell_text(chars, cb) if cb else '')
            phys.append((r.bbox[1], r.bbox[3], cells))
        # agrupar: nueva fila lógica si hay una línea separadora entre el fin de la física anterior y el inicio de esta
        logical = []
        for i, (ya, yb, cells) in enumerate(phys):
            newrow = i == 0 or any(phys[i - 1][1] - 1.0 <= ry <= ya + 1.5 for ry in ruls)
            if i == 1 and not any(phys[0][1] - 1.0 <= ry <= ya + 1.5 for ry in ruls): newrow = True   # cabecera
            if newrow or not logical: logical.append(list(cells))
            else:
                for k, ct in enumerate(cells):
                    if ct: logical[-1][k] = (logical[-1][k] + ' ' + ct).strip()
        logical = [r for r in logical if any(r)]
        if len(logical) >= 2: out.append(dict(bbox=(x0, y0, x1, y1), rows=logical))
    return out
