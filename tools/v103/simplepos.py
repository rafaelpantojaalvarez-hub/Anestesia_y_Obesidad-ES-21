# -*- coding: utf-8 -*-
"""v103: lista las cadenas Tj de páginas «simples» (sin formularios) con su posición final (x, y) en pt."""
import sys
from pypdf import PdfReader
from pypdf.generic import ContentStream
def tjs(page):
    ops = ContentStream(page.get_contents(), page.pdf).operations
    st = []; cm = [0.0, 0.0]; out = []; tx = ty = tl = 0.0; font = None; sz = 0
    for i, (o, op) in enumerate(ops):
        if op == b'q': st.append(list(cm))
        elif op == b'Q': cm = st.pop() if st else [0.0, 0.0]
        elif op == b'cm': cm = [cm[0] + float(o[4]), cm[1] + float(o[5])]
        elif op == b'BT': tx = ty = 0.0
        elif op == b'Tm': tx, ty = float(o[4]), float(o[5])
        elif op == b'TL': tl = float(o[0])
        elif op == b'Tf': font = str(o[0]); sz = float(o[1])
        elif op == b'T*': ty -= tl
        elif op == b'Tj':
            out.append(dict(i=i, x=cm[0] + tx, y=cm[1] + ty, raw=o[0].original_bytes if hasattr(o[0], 'original_bytes') else bytes(o[0]), font=font, size=sz))
    return ops, out
if __name__ == '__main__':
    pdf, pg, pat = sys.argv[1], int(sys.argv[2]), sys.argv[3].encode('latin1') if len(sys.argv) > 3 else b''
    r = PdfReader(pdf); ops, L = tjs(r.pages[pg - 1])
    for t in L:
        if pat in t['raw']: print('%d %.2f %.2f %s %.2f %r' % (t['i'], t['x'], t['y'], t['font'], t['size'], t['raw']))
