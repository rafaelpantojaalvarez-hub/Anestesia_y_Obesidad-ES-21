# Borra el número impreso (cabecera, y≈787) de una página de 1 página generada con typeset_anexo e inserta la página en el PDF.
# Uso: python3 -I unnumber.py entrada.pdf pagina_nueva.pdf salida.pdf despues_de_pagina_pdf
import sys, re
from pypdf import PdfReader, PdfWriter
from pypdf.generic import ContentStream, TextStringObject
src, new, dst, after = sys.argv[1], sys.argv[2], sys.argv[3], int(sys.argv[4])
w = PdfWriter(clone_from=src)
pg = PdfReader(new).pages[0]
c = ContentStream(pg.get_contents(), pg.pdf); ops = c.operations; n = 0
ty = tx = 0.0; ctm = [0.0, 0.0]; st = []
for i, (o, op) in enumerate(ops):
    if op == b'q': st.append(list(ctm))
    elif op == b'Q': ctm = st.pop() if st else [0.0, 0.0]
    elif op == b'cm': ctm = [ctm[0] + float(o[4]), ctm[1] + float(o[5])]
    elif op == b'BT': tx = ty = 0.0
    elif op == b'Tm': tx, ty = float(o[4]), float(o[5])
    elif op in (b'Td', b'TD'): tx += float(o[0]); ty += float(o[1])
    elif op == b'Tj' and abs(ctm[1] + ty - 787) < 2 and re.fullmatch(r'\d{3}', str(o[0]).strip()):
        ops[i] = ([TextStringObject('')], b'Tj'); n += 1
assert n == 1, n
pg.replace_contents(c)
w.insert_page(pg, after)   # índice 0-based = tras la página pdf `after`
w.write(dst); print('insertada tras pdf', after, 'páginas', len(w.pages))
