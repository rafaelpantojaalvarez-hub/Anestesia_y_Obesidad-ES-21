# -*- coding: utf-8 -*-
"""v107 (22-dic-2026, decisión del autor): ondansetrón NVPO 4 mg, hasta 8 mg a elección del anestesiólogo, IV dosis única antes de la inducción (v106 -> v107). Usa: python3 -I fix_body107.py es|en entrada.pdf salida.pdf [dir_fuentes]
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
     S(145, 'Tj', [('Antiem\u00e9tico: el ondansetr\u00f3n (8 mg, dosis \u00fanica antes de la inducci\u00f3n) hace parte de la', 95.0, 525.72),
                  ('profilaxis de n\u00e1useas y v\u00f3mitos, no de la de aspiraci\u00f3n.', 95.0, 511.50)],
       'Antiem\u00e9tico: ondansetr\u00f3n 4 mg IV cerca del final de la cirug\u00eda (m\u00e1ximo 8 mg a criterio del especialista); es profilaxis de n\u00e1useas y v\u00f3mitos, no de aspiraci\u00f3n.',
       [(95.0, 416.0, 525.72), (95.0, 416.0, 511.50)], 10.9091, 9.8, True),
     S(149, 'Tj', [('ondansetr\u00f3n 8 mg antes de la inducci\u00f3n), y tres o cuatro intervenciones cuando hay', 95.0, 618.06),
                  ('tres o m\u00e1s factores de riesgo, como a\u00f1adir droperidol o usar anestesia total', 95.0, 603.83),
                  ('intravenosa con propofol [19].', 95.0, 589.60)],
       'ondansetr\u00f3n 4 mg cerca del final, m\u00e1ximo 8 mg), y tres o cuatro intervenciones cuando hay tres o m\u00e1s factores de riesgo, como a\u00f1adir droperidol o usar anestesia total intravenosa con propofol [19].',
       [(95.0, 416.0, 618.06), (95.0, 416.0, 603.83), (95.0, 416.0, 589.60)], 10.9091, 10.0, True),
     S(320, 'Tj', [('8 mg IV, dosis \u00fanica antes de', 141.0, 444.0), ('la inducci\u00f3n.', 141.0, 433.9)],
       '4 mg IV cerca del final de la cirug\u00eda; m\u00e1ximo 8 mg a criterio del especialista.',
       [(141.0, 112.0, 444.00), (141.0, 112.0, 433.90), (141.0, 112.0, 423.80)], 8.2, 8.0),
     S(323, 'Tj', [('8 mg IV.', 157.0, 212.7892)], '4 mg IV (m\u00e1x. 8 mg).', [(157.0, 90.0, 212.7892)], 8.2, 8.0),
     S(323, 'Tj', [('Preinducci\u00f3n', 252.0, 212.7892)], 'Final', [(252.0, 60.0, 212.7892)], 8.2, 7.0),
     S(323, 'Tj', [], 'Ondansetr\u00f3n en obesidad: dosis inicial de 4 mg IV cerca del final de la cirug\u00eda; m\u00e1ximo 8 mg seg\u00fan la respuesta del paciente y la decisi\u00f3n del especialista; sin ajuste por peso (si el riesgo es alto, profilaxis multimodal). Precauci\u00f3n con QT largo, bradiarritmias, insuficiencia cardiaca y K o Mg alterados. Ces\u00e1rea con raquianestesia: 4 mg IV 5\u201310 min antes del bloqueo para prevenir la hipotensi\u00f3n, no como rescate; 8 mg no ha mostrado ventaja (PMID 27537930; 27020487).',
       [(84.0, 435.0, 111.0 - 10.8 * i) for i in range(5)], 9.0, 8.4, True),
    ]
else:
    SP = [
     S(145, 'Tj', [(': ondansetron is now given as a single 8 mg dose before induction, as part of', 148.0, 724.1),
                   ('nausea and vomiting prophylaxis, not as aspiration prophylaxis.', 99.7, 710.6)],
       ': ondansetron 4 mg IV near the end of surgery (maximum 8 mg at the specialist\u2019s discretion); it is nausea and vomiting prophylaxis, not aspiration prophylaxis.', [(148.0, 371.0, 724.1), (99.7, 419.3, 710.6)], 10.9091, 9.8, True),
     S(147, 'Tj', [('risk (for example, dexamethasone 4\u20138 mg at the start and ondansetron 8 mg before', 99.7, 159.0),
                   ('induction), and three to four interventions when there are three or more risk factors,', 99.7, 145.4),
                   ('such as adding droperidol or using total intravenous anesthesia with propofol [19].', 99.7, 131.9)],
       'risk (for example, dexamethasone 4\u20138 mg at the start and ondansetron 4 mg near the end, maximum 8 mg), and three to four interventions when there are three or more risk factors, such as adding droperidol or using total intravenous anesthesia with propofol [19].',
       [(99.7, 419.3, y) for y in (159.0, 145.4, 131.9, 118.3)], 10.9091, 10.0, True),
     S(321, 'Tj', [('8 mg IV, single dose before', 141.0, 408.2), ('induction.', 141.0, 398.1)],
       '4 mg IV near the end of surgery; maximum 8 mg at the specialist\u2019s discretion.',
       [(141.0, 112.0, 408.20), (141.0, 112.0, 398.10), (141.0, 112.0, 388.00)], 8.2, 8.0),
     S(324, 'Tj', [('8 mg IV.', 157.0, 232.9892)], '4 mg IV (max. 8 mg).', [(157.0, 90.0, 232.9892)], 8.2, 8.0),
     S(324, 'Tj', [('Before induction', 252.0, 232.9892)], 'End', [(252.0, 62.0, 232.9892)], 8.2, 7.0),
     S(324, 'Tj', [], 'Ondansetron in obesity: initial dose of 4 mg IV near the end of surgery; maximum 8 mg according to the patient\u2019s response and the specialist\u2019s decision; no weight adjustment (if risk is high, use multimodal prophylaxis). Caution with long QT, bradyarrhythmias, heart failure, and abnormal K or Mg. Cesarean under spinal anesthesia: 4 mg IV 5\u201310 min before the block to prevent hypotension, not as rescue; 8 mg has shown no advantage (PMID 27537930; 27020487).',
       [(76.0, 435.0, 131.0 - 10.8 * i) for i in range(5)], 9.0, 8.4, True),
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
