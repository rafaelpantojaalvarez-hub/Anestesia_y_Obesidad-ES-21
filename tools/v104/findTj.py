import sys, re
from pypdf import PdfReader
from pypdf.generic import ContentStream
pdf = sys.argv[1]; pat = re.compile(sys.argv[2] if len(sys.argv) > 2 else '.', re.I)
for pg in [int(x) for x in sys.argv[3:]]:
    page = PdfReader(pdf).pages[pg - 1]
    c = ContentStream(page.get_contents(), page.pdf)
    ctm = [0.0, 0.0]; st = []; tx = ty = 0.0; tl = 0.0
    for o, op in c.operations:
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
            t = str(o[0])
            if t.strip() and pat.search(t): print('p%d %6.1f %6.1f | %s' % (pg, ctm[0] + tx, ctm[1] + ty, t[:110]))
