import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'v92'))
from pypdf import PdfReader
import lines as LN, blocks as BL
_orig = BL.cmap_for
def _safe(f):
    try: return _orig(f)
    except KeyError: return {}
BL.cmap_for = _safe; LN.cmap_for = _safe
pdf, pages = sys.argv[1], [int(x) for x in sys.argv[2:]]
r = PdfReader(pdf)
for pg in pages:
    page = r.pages[pg - 1]
    if '/Font' not in page['/Resources']:
        xo = page['/Resources']['/XObject']; f0 = xo['/fzFrm0'].get_object()
        fp = f0['/Resources']['/XObject'].raw_get('/fullpage').get_object()
        class S:
            def __init__(s): s.pdf = r
            def __getitem__(s, k): return fp[k]
            def get_contents(s): return fp
        bl, cs = LN.page_lines(S())
    else:
        bl, cs = LN.page_lines(page)
    print('=== p', pg)
    for b in bl:
        for ln in b['lines']:
            print('%6.1f %6.1f %4.1f | %s' % (ln['x'], ln['y'], ln['size'], ln['text']))
