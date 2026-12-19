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
     S(161, 'tj', [(': las dosis se basan en el peso total según la ficha técnica. La experiencia del autor', 158.2, 723.6),
                   ('con dosis menores bajo monitorización con TOF se mantiene como observación clínica, no como', 104.6, 711.1),
                   ('recomendación.', 104.6, 698.5)],
       ': la dosis se calcula siempre con el peso corregido (peso ideal + 40 % del exceso de peso); la ficha técnica indica el peso total. '
       'La experiencia del autor con dosis menores bajo monitorización con TOF se mantiene como observación clínica, no como recomendación.',
       sl(158.2, 104.6, 519.0, [723.6, 711.1, 698.5, 686.0]), 10.0, 9.0, True),
     S(162, 'tj', [('Inducción por peso magro, relajantes no despolarizantes por peso ideal, succinilcolina y sugam-', 96.6, 217.2 + 12.553),
                   ('madex por peso total.', 96.6, 204.7 + 12.553)],
       'Inducción por peso magro, relajantes no despolarizantes por peso ideal, succinilcolina por peso total y sugammadex por peso corregido (peso ideal + 40 %).',
       sl(96.6, 96.6, 511.0, [217.2 + 12.553, 204.7 + 12.553]), 10.0, 9.0, True),   # copia visible: +12,553 (tiras)
     S(163, 'tj', [('Total (ficha', 289.9, 288.0), ('técnica)', 289.9, 275.4)], 'Corregido (ideal + 40 %)',
       [(289.9, 66.0, 288.0), (289.9, 66.0, 275.4)], 10.0, 8.5),
     S(163, 'tj', [('Dosis con peso ajustado se han', 359.7, 288.0), ('estudiado; con monitorización', 359.7, 275.4), ('cuantitativa obligatoria', 359.7, 262.9)],
       'Siempre con peso corregido; la ficha técnica indica el peso total. Monitorización cuantitativa obligatoria',
       [(359.7, 151.0, y) for y in (288.0, 275.4, 262.9, 250.3)], 10.0, 8.5),
     S(195, 'tj', [('Sugammadex (ficha técnica, peso', 346.2, 550.7), ('total)', 346.2, 538.2)], 'Sugammadex (peso corregido, ideal + 40 %)',
       [(346.2, 150.0, 550.7), (346.2, 150.0, 538.2)], 10.0, 9.0, False, True),
     S(195, 'tj', [('Nuestro grupo ha descrito su experiencia con dosis de sugammadex menores que las de', 89.8, 458.7),
                   ('la ficha técnica, guiadas por el TOF. Varios estudios han evaluado dosis calculadas con el', 76.2, 444.5),
                   ('peso ajustado (peso ideal + 40 %) con buenos resultados en bloqueos moderados, pero con', 76.2, 430.3),
                   ('casos de recurarización. Si se usan dosis inferiores a las de la ficha técnica, la monitorización', 76.2, 416.0),
                   ('cuantitativa debe mantenerse durante la recuperación. Deben recordarse también las inter-', 76.2, 401.8),
                   ('acciones del sugammadex con los anticonceptivos hormonales (equivale a omitir una dosis;', 76.2, 387.6),
                   ('usar un método adicional durante 7 días) y el riesgo raro de anafilaxia y bradicardia.', 76.2, 373.4)],
       'La dosis de sugammadex se calcula siempre con el peso corregido (peso ideal + 40 % del exceso de peso), mostrando el peso usado. '
       'Un metaanálisis de 2022 (5 ensayos, 444 pacientes con obesidad mórbida) halló que con el peso corregido el tiempo de reversión fue comparable al del peso total, '
       'y más lento con el peso ideal; una revisión sistemática de 2024 respalda 2 mg/kg y 4 mg/kg de peso corregido en el bloqueo moderado y profundo. '
       'La ficha técnica indica el peso total; con dosis menores, debe mantenerse la monitorización cuantitativa durante la recuperación. '
       'Recordar las interacciones con los anticonceptivos hormonales (equivale a omitir una dosis; método adicional durante 7 días) y el riesgo raro de anafilaxia y bradicardia.',
       sl(89.8, 76.2, 511.0, [458.7, 444.5, 430.3, 416.0, 401.8, 387.6, 373.4, 359.2]), 10.9, 10.0, True),
     S(241, 'tj', [('extubar (nivel experto). Para el sugammadex, la dosis por peso total frente a peso ideal más', 75.0, 310.3),
                   ('40 % en adultos con obesidad no está resuelta; en el niño debe verificarse la aprobación y el', 75.0, 296.2),
                   ('rango de edad de la ficha técnica vigente en el país (sección 15.12).', 75.0, 282.1)],
       'extubar (nivel experto). Para el sugammadex en adultos con obesidad se usa siempre el peso corregido (peso ideal + 40 %); '
       'en el niño debe verificarse la aprobación y el rango de edad de la ficha técnica vigente en el país (sección 15.12).',
       sl(75.0, 75.0, 511.0, [310.3, 296.2, 282.1]), 10.9, 10.2, True),
     S(321, 'Tj', [('PT', 300.0, 152.85)], 'PA', [(300.0, 20.0, 152.85)], 8.2, 8.0),
     S(376, 'Tj', [('ideal; sugammadex con peso total. Titular siempre.', 199.0, 379.0)], 'ideal; sugammadex con peso corregido. Titular siempre.',
       [(199.0, 236.0, 379.0)], 8.2, 7.5),
    ]
else:
    SP = [
     S(160, 'tj', [(': doses are based on total weight according to the prescribing information. The', 158.2, 612.7),
                   ('author’s experience with lower doses under TOF monitoring is retained as a clinical observation,', 104.6, 600.2),
                   ('not as a recommendation.', 104.6, 587.6)],
       ': doses are always calculated with corrected weight (ideal weight + 40% of the excess weight); the prescribing information indicates total weight. '
       'The author’s experience with lower doses under TOF monitoring is retained as a clinical observation, not as a recommendation.',
       sl(158.2, 104.6, 519.0, [612.7, 600.2, 587.6, 575.1]), 10.0, 9.0, True),
     S(161, 'tj', [('Induction by lean weight, nondepolarizing relaxants by ideal weight, succinylcholine and', 96.6, 151.3),
                   ('sugammadex by total weight.', 96.6, 138.7)],
       'Induction by lean weight, nondepolarizing relaxants by ideal weight, succinylcholine by total weight, and sugammadex by corrected weight (ideal weight + 40%).',
       sl(96.6, 96.6, 511.0, [151.3, 138.7]), 10.0, 9.0, True),
     S(162, 'tj', [('Total', 289.9, 252.1), ('(prescribing', 289.5, 239.6), ('information)', 289.9, 227.0)], 'Corrected (ideal + 40%)',
       [(289.9, 66.0, 252.1), (289.9, 66.0, 239.6)], 10.0, 8.5),
     S(162, 'tj', [('Doses with adjusted weight', 359.7, 252.1), ('have been studied; quantitative', 359.7, 239.6), ('monitoring mandatory', 359.7, 227.0)],
       'Always corrected weight; the prescribing information indicates total weight. Quantitative monitoring mandatory',
       [(359.7, 151.0, y) for y in (252.1, 239.6, 227.0, 214.4)], 10.0, 8.5),
     S(194, 'tj', [('Sugammadex (prescribing informa-', 346.2, 585.1), ('tion, total weight)', 346.2, 572.6)], 'Sugammadex (corrected weight, ideal + 40%)',
       [(346.2, 150.0, 585.1), (346.2, 150.0, 572.6)], 10.0, 9.0, False, True),
     S(194, 'tj', [('Our group has described its experience with sugammadex doses lower than those in', 89.8, 493.2),
                   ('the prescribing information, guided by TOF. Several studies have evaluated doses calcu-', 76.5, 478.9),
                   ('lated with adjusted weight (ideal weight + 40%) with good results in moderate blockade,', 76.5, 464.7),
                   ('but with cases of recurarization. If doses below those in the prescribing information are', 76.5, 450.5),
                   ('used, quantitative monitoring must be maintained during recovery. The interactions of', 76.5, 436.3),
                   ('sugammadex with hormonal contraceptives (equivalent to omitting a dose; use an addi-', 76.5, 422.0),
                   ('tional method for 7 days) and the rare risk of anaphylaxis and bradycardia must also be', 76.5, 407.8),
                   ('remembered.', 76.5, 393.6)],
       'Sugammadex is always dosed with corrected weight (ideal weight + 40% of the excess weight), and the weight used is displayed. '
       'A 2022 meta-analysis (5 trials, 444 patients with morbid obesity) found that with corrected weight the reversal time was comparable to that of total weight, '
       'and slower with ideal weight; a 2024 systematic review supports 2 mg/kg and 4 mg/kg of corrected weight for moderate and deep blockade. '
       'The prescribing information indicates total weight; with lower doses, quantitative monitoring must be maintained during recovery. '
       'Remember the interactions with hormonal contraceptives (equivalent to omitting a dose; use an additional method for 7 days) and the rare risk of anaphylaxis and bradycardia.',
       sl(89.8, 76.5, 511.0, [493.2, 478.9, 464.7, 450.5, 436.3, 422.0, 407.8, 393.6]), 10.9, 10.0, True),
     S(242, 'tj', [('tubation (expert level). For sugammadex, dosing by total weight versus ideal weight plus', 85.0, 548.4),
                   ('40% in adults with obesity is unresolved; in children the approval and age range in the label', 85.0, 534.3),
                   ('current in the country must be checked (Section 15.12).', 85.0, 520.2)],
       'tubation (expert level). For sugammadex in adults with obesity, corrected weight (ideal weight + 40%) is always used; '
       'in children the approval and age range in the label current in the country must be checked (Section 15.12).',
       sl(85.0, 85.0, 519.0, [548.4, 534.3, 520.2]), 10.9, 10.2, True),
     S(322, 'Tj', [('TBW', 300.0, 173.05)], 'AdjBW', [(300.0, 30.0, 173.05)], 8.2, 8.0),
     S(377, 'Tj', [('ideal weight; sugammadex with total weight. Always titrate.', 199.0, 389.1)], 'ideal weight; sugammadex with corrected weight. Always titrate.',
       [(199.0, 224.0, 389.1)], 8.2, 7.0),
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
                if norm(str(o[0])) == norm(txt):
                    xf = ctm[0] + tx; yf = ctm[1] + ty
                    if abs(xf - x) < 3 and abs(yf - y) < 1.5 + 300:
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
        s['slots'] = [(fnd[0][0], s['slots'][0][1], fnd[0][1])]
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
