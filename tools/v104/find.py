import sys, os, re
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pypdf import PdfReader
import pgtools as T
pdf = sys.argv[1]; pat = re.compile(sys.argv[2], re.I); pages = [int(x) for x in sys.argv[3:]]
r = PdfReader(pdf)
for pg in pages:
    p = r.pages[pg - 1]
    for s in T.walk(p):
        M = s['M']
        for b in s['bl']:
            for ln in b['lines']:
                x = ln['x'] * M[0] + M[2]; y = ln['y'] * M[1] + M[3]
                if pat.search(ln['text']) and T.visible(s['clips'], x, y):
                    print('p%d %6.1f %6.1f %4.1f | %s' % (pg, x, y, ln['size'], ln['text'][:120]))
