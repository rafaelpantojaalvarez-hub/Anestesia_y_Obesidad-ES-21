# Lineas (TJ) de cada bloque BT..ET con texto y posicion absoluta (pt, desde abajo) para una pagina del libro.
import sys, re
from pypdf import PdfReader
from pypdf.generic import ContentStream
sys.path.insert(0, __import__('os').path.dirname(__import__('os').path.abspath(__file__)))
from blocks import cmap_for

def page_lines(page):
    fonts = {k: cmap_for(v.get_object()) for k, v in page['/Resources']['/Font'].items()}
    cs = ContentStream(page.get_contents(), page.pdf)
    out = []; stack = []; ctm = [1, 0, 0, 1, 0, 0]; cur = None
    for i, (ops, op) in enumerate(cs.operations):
        if op == b'q': stack.append(list(ctm))
        elif op == b'Q': ctm = stack.pop() if stack else [1, 0, 0, 1, 0, 0]
        elif op == b'cm':
            m = [float(x) for x in ops]; ctm = [ctm[0]*m[0], 0, 0, ctm[3]*m[3], ctm[4]+m[4]*ctm[0], ctm[5]+m[5]*ctm[3]] if False else [1, 0, 0, 1, ctm[4]+m[4], ctm[5]+m[5]]
        elif op == b'BT': cur = {'start': i, 'tl': 0.0, 'x': 0.0, 'y': 0.0, 'font': None, 'size': 0, 'lines': [], 'ctm': list(ctm)}
        elif cur is not None:
            if op == b'Tf': cur['font'] = str(ops[0]); cur['size'] = float(ops[1])
            elif op in (b'Td', b'TD'):
                cur['x'] += float(ops[0]); cur['y'] += float(ops[1])
                if op == b'TD': cur['tl'] = -float(ops[1])
            elif op == b'TL': cur['tl'] = float(ops[0])
            elif op == b'T*': cur['y'] -= cur['tl']
            elif op == b'Tm': cur['x'] = float(ops[4]); cur['y'] = float(ops[5])
            elif op == b'TJ':
                cm = fonts.get(cur['font'], {}); t = ''; lastgap = 0
                for it in ops[0]:
                    if hasattr(it, 'original_bytes') or isinstance(it, (bytes, str)):
                        b = it.original_bytes if hasattr(it, 'original_bytes') else it
                        for j in range(0, len(b), 2): t += cm.get(int.from_bytes(b[j:j+2], 'big'), '?')
                    else:
                        try:
                            if float(it) < -150: t += ' '
                        except Exception: pass
                cur['lines'].append({'op': i, 'x': cur['x'] + cur['ctm'][4], 'y': cur['y'] + cur['ctm'][5], 'font': cur['font'], 'size': cur['size'], 'text': t})
            elif op == b'ET':
                cur['end'] = i; out.append(cur); cur = None
    return out, cs

if __name__ == '__main__':
    r = PdfReader(sys.argv[1]); pg = int(sys.argv[2])
    bl, cs = page_lines(r.pages[pg - 1])
    for b in bl:
        for ln in b['lines']:
            print('[%d-%d] %s %.1f  x=%6.1f y=%6.1f  %s' % (b['start'], b['end'], ln['font'], ln['size'], ln['x'], ln['y'], ln['text']))
