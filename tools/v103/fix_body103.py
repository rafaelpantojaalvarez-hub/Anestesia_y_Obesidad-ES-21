# -*- coding: utf-8 -*-
"""v102 (19-dic-2026, decisión del autor): el sugammadex SIEMPRE se calcula con el peso corregido (peso ideal + 40 % del exceso de peso).
Edita ES y EN (v101 -> v102) en: 8.6 (resumen), 8.8 (puntos clave), tabla 8.2, tabla 12.1 y párrafo siguiente, 15.5.4, A1.2 (tabla de urgencias) y A5.2 (preguntas).
Método (como fix_body93/99): se vacían los TJ/Tj del texto viejo (en TODAS las copias de la página, también en formularios anidados) y el texto nuevo se dibuja
encima con TeX Gyre Pagella en la misma posición. Uso: python3 -I fix_body102.py es|en entrada.pdf salida.pdf [dir_fuentes]"""
import sys, io, os, re
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pgtools as T
from pypdf import PdfReader, PdfWriter
from pypdf.generic import ArrayObject, ContentStream, TextStringObject
from reportlab.pdfgen import canvas
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
import lines as LN

lang, SRC, DST = sys.argv[1:4]
FD = sys.argv[4] if len(sys.argv) > 4 else '/tmp/w/fonts/'
pdfmetrics.registerFont(TTFont('Pag', FD + 'pagella-regular.ttf'))
pdfmetrics.registerFont(TTFont('PagB', FD + 'pagella-bold.ttf'))
def W(t, sz, f='Pag'): return pdfmetrics.stringWidth(t, f, sz)
norm = lambda s: re.sub(r'\s+', ' ', s).strip()

# ---------------- especificaciones ----------------
# kind 'tj'  : líneas TJ (páginas del libro). old = [(texto, x, y)]
# kind 'Tj'  : cadenas Tj simples (páginas del anexo, generadas con reportlab). old = [(texto, x, y)]
# slots: lista de (x, ancho, y) por línea de salida; size = tamaño máximo; justify = justificar la línea (menos la última)
def S(page, kind, old, new, slots, size=10.0, minsize=8.0, justify=False, bold=False):
    return dict(page=page, kind=kind, old=old, new=new, slots=slots, size=size, minsize=minsize, justify=justify, bold=bold)

def sl(x1, x2, right, ys):   # primera línea en x1, las demás en x2
    return [((x1 if i == 0 else x2), right - (x1 if i == 0 else x2), y) for i, y in enumerate(ys)]

if lang == 'es':
    SP = [
     S(145, 'Tj', [('Antiem\u00e9tico: el ondansetr\u00f3n se administra hoy al final de la cirug\u00eda como parte de la', 95.0, 525.72),
                  ('profilaxis de n\u00e1useas y v\u00f3mitos, no como profilaxis de aspiraci\u00f3n.', 95.0, 511.50)],
       'Antiem\u00e9tico: el ondansetr\u00f3n (8 mg, dosis \u00fanica antes de la inducci\u00f3n) hace parte de la profilaxis de n\u00e1useas y v\u00f3mitos, no de la de aspiraci\u00f3n.',
       [(95.0, 416.0, 525.72), (95.0, 416.0, 511.50)], 10.9091, 10.9, True),
     S(149, 'Tj', [('ondansetr\u00f3n 4 mg al final), y tres o cuatro intervenciones cuando hay tres o m\u00e1s', 95.0, 618.06),
                  ('factores de riesgo, como a\u00f1adir aprepitant o droperidol, o usar anestesia total', 95.0, 603.83),
                  ('intravenosa con propofol [19].', 95.0, 589.60)],
       'ondansetr\u00f3n 8 mg antes de la inducci\u00f3n), y tres o cuatro intervenciones cuando hay tres o m\u00e1s factores de riesgo, como a\u00f1adir aprepitant o droperidol, o usar anestesia total intravenosa con propofol [19].',
       [(95.0, 416.0, 618.06), (95.0, 416.0, 603.83), (95.0, 416.0, 589.60)], 10.9091, 10.0, True),
     S(320, 'Tj', [('4 mg IV al final de la cirug\u00eda.', 141.0, 464.20)], '8 mg IV, dosis \u00fanica antes de la inducci\u00f3n.',
       [(141.0, 112.0, 464.20), (141.0, 112.0, 454.10)], 8.2, 8.0),
     S(323, 'Tj', [('4 mg IV.', 157.0, 212.79)], '8 mg IV.', [(157.0, 90.0, 212.79)], 8.2, 8.0),
     S(323, 'Tj', [('Final', 252.0, 212.79)], 'Preinducci\u00f3n', [(252.0, 60.0, 212.79)], 8.2, 7.0),
    ]
else:
    SP = [
     S(145, 'tj', [(': ondansetron is now given at the end of surgery as part of nausea and vom-', 148.0, 724.1),
                   ('iting prophylaxis, not as aspiration prophylaxis.', 99.7, 710.6)],
       ': ondansetron is now given as a single 8 mg dose before induction, as part of nausea and vomiting prophylaxis, not as aspiration prophylaxis.', [(148.0, 371.0, 724.1), (99.7, 419.3, 710.6)], 10.9091, 10.0, True),
     S(147, 'tj', [('risk (for example, dexamethasone 4\u20138 mg at the start and ondansetron 4 mg at the', 99.7, 159.0),
                   ('end), and three to four interventions when there are three or more risk factors, such as', 99.7, 145.4),
                   ('adding aprepitant or droperidol, or using total intravenous anesthesia with propofol', 99.7, 131.9),
                   ('[19].', 99.7, 118.3)],
       'risk (for example, dexamethasone 4\u20138 mg at the start and ondansetron 8 mg before induction), and three to four interventions when there are three or more risk factors, such as adding aprepitant or droperidol, or using total intravenous anesthesia with propofol [19].',
       [(99.7, 419.3, y) for y in (159.0, 145.4, 131.9, 118.3)], 10.9091, 10.0, True),
     S(321, 'Tj', [('4 mg IV at the end of surgery.', 141.0, 418.30)], '8 mg IV, single dose before induction.',
       [(141.0, 112.0, 418.30), (141.0, 112.0, 408.20)], 8.2, 8.0),
     S(324, 'Tj', [('4 mg IV.', 157.0, 243.09)], '8 mg IV.', [(157.0, 90.0, 243.09)], 8.2, 8.0),
     S(324, 'Tj', [('End', 252.0, 243.09)], 'Before induction', [(252.0, 62.0, 243.09)], 8.2, 8.0),
    ]

ALT = (0.0, 12.553, -12.553)   # copias de las tiras desplazadas 12,553 pt (ver fix_body99)

# ---------------- motor ----------------
def layout(spec):
    words = spec['new'].split(' '); font = 'PagB' if spec['bold'] else 'Pag'
    sz = spec['size']
    while sz >= spec['minsize'] - 1e-6:
        out = []; cur = []; i = 0; ok = True
        for (x, wid, y) in spec['slots']:
            line = []
            while i < len(words):
                t = ' '.join(line + [words[i]])
                if W(t, sz, font) <= wid + 0.5 or not line and False: line.append(words[i]); i += 1
                else: break
            out.append((x, wid, y, ' '.join(line), line))
            if i >= len(words): break
        if i >= len(words): return sz, out, font
        sz -= 0.25
    sys.exit('p%d: no cabe en %d líneas: %s' % (spec['page'], len(spec['slots']), spec['new'][:60]))

def gather(page):
    """Flujos distintos de la página con todas sus apariciones (bl, M) y un único ContentStream editable."""
    holders = {}
    for s in T.walk(page):
        o = s['obj']; key = getattr(o, 'idnum', None) if not hasattr(o, 'get_contents') else 'page'
        if key is None: key = id(o)
        h = holders.get(key)
        if h is None: h = holders[key] = dict(obj=o, cs=s['cs'], occ=[], page=hasattr(o, 'get_contents'))
        h['occ'].append((s['bl'], s['M']))
    return holders

def blank_tj(page, spec, holders):
    n = 0
    for (txt, x, y) in spec['old']:
        k = 0
        for h in holders.values():
            for bl, M in h['occ']:
                for b in bl:
                    for ln in b['lines']:
                        xf = ln['x'] * M[0] + M[2]; yf = ln['y'] * M[1] + M[3]
                        if abs(xf - x) < 3.0 and any(abs(yf - (y + a)) < 1.2 for a in ALT) and norm(ln['text']) == norm(txt):
                            h['cs'].operations[ln['op']] = ([ArrayObject([])], b'TJ'); k += 1
        if k == 0: sys.exit('p%d: no se halló %r en (%.1f,%.1f)' % (spec['page'], txt[:50], x, y))
        n += k
    return n

def blank_Tj(page, spec):
    """Vacía cadenas Tj del anexo (reportlab); simula Tm/TL/T*/Td para hallar la posición real. Devuelve las posiciones halladas."""
    c = ContentStream(page.get_contents(), page.pdf); ops = c.operations; found = []
    for (txt, x, y) in spec['old']:
        ctm = [0.0, 0.0]; st = []; tx = ty = 0.0; tl = 0.0; k = 0
        for i, (o, op) in enumerate(ops):
            if op == b'q': st.append(list(ctm))
            elif op == b'Q': ctm = st.pop() if st else [0.0, 0.0]
            elif op == b'cm': ctm = [ctm[0] + float(o[4]), ctm[1] + float(o[5])]
            elif op == b'BT': tx = ty = 0.0; tl = 0.0
            elif op == b'Tm': tx, ty = float(o[4]), float(o[5])
            elif op == b'TL': tl = float(o[0])
            elif op == b'T*': ty -= tl
            elif op in (b'Td', b'TD'):
                tx += float(o[0]); ty += float(o[1])
                if op == b'TD': tl = -float(o[1])
            elif op == b'Tj':
                if norm(re.sub(r'[^\x20-\x7e]', '', str(o[0]))) == norm(re.sub(r'[^\x20-\x7e]', '', txt)):
                    xf = ctm[0] + tx; yf = ctm[1] + ty
                    if abs(xf - x) < 3 and abs(yf - y) < 1.5 :
                        ops[i] = ([TextStringObject('')], b'Tj'); k += 1; found.append((xf, yf))
                if True: pass   # (el Tj no cambia Tm; T* ya movió la línea)
        if k != 1: sys.exit('p%d: Tj %r: %d coincidencias' % (spec['page'], txt, k))
    page.replace_contents(c)
    return found

w = PdfWriter(clone_from=SRC)
bypage = {}
for sp in SP: bypage.setdefault(sp['page'], []).append(sp)
for pg, specs in sorted(bypage.items()):
    page = w.pages[pg - 1]; draws = []
    tj = [s for s in specs if s['kind'] == 'tj']; Tj = [s for s in specs if s['kind'] == 'Tj']
    if tj:
        holders = gather(page); nb = 0
        for s in tj: nb += blank_tj(page, s, holders)
        for h in holders.values():
            if h['page']: page.replace_contents(h['cs'])
            else: h['obj'].set_data(h['cs'].get_data())
        print('p%d: %d líneas vaciadas' % (pg, nb))
    for s in Tj:
        fnd = blank_Tj(page, s); print('p%d: Tj vaciadas en %s' % (pg, fnd))
        pass
    for s in specs:
        sz, out, font = layout(s)
        for idx, (x, wid, y, text, wl) in enumerate(out):
            draws.append((x, y, text, sz, font, wl, wid if (s['justify'] and idx < len(out) - 1) else None))
    mb = page.mediabox; buf = io.BytesIO()
    c = canvas.Canvas(buf, pagesize=(float(mb.width), float(mb.height)))
    for (x, y, text, sz, font, wl, jw) in draws:
        t = c.beginText(x, y); t.setFont(font, sz)
        if jw and len(wl) > 1:
            extra = jw - W(text, sz, font); t.setWordSpace(extra / (len(wl) - 1))
        else: t.setWordSpace(0)
        t.textOut(text); c.drawText(t)
    c.save(); buf.seek(0)
    page.merge_page(PdfReader(buf).pages[0])
w.write(DST); print(lang, 'ok', DST)
