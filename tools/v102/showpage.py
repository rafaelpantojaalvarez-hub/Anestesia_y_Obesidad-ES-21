import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pypdf import PdfReader
import pgtools as T
pdf, pg = sys.argv[1], int(sys.argv[2]); ylo = float(sys.argv[3]) if len(sys.argv) > 3 else -1e9; yhi = float(sys.argv[4]) if len(sys.argv) > 4 else 1e9
pat = sys.argv[5] if len(sys.argv) > 5 else ''
r = PdfReader(pdf); p = r.pages[pg - 1]
for s in T.walk(p):
    M = s['M']
    for b in s['bl']:
        for ln in b['lines']:
            x = ln['x'] * M[0] + M[2]; y = ln['y'] * M[1] + M[3]
            if ylo <= y <= yhi and pat in ln['text'] and T.visible(s['clips'], x, y):
                print('%-34s %6.1f %6.1f %4.1f | %s' % ('/'.join(s['path'])[-34:], x, y, ln['size'], ln['text'][:110]))
