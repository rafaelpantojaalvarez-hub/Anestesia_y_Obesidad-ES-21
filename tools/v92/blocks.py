# Lista los bloques BT..ET de una pagina con su texto decodificado (ToUnicode) y posicion (x,y) en pt desde abajo.
import sys, re
from pypdf import PdfReader
from pypdf.generic import ContentStream

def cmap_for(fobj):
    tu = fobj['/ToUnicode'].get_object().get_data().decode('latin1')
    m = {}
    for blk in re.findall(r'beginbfchar(.*?)endbfchar', tu, re.S):
        for a, b in re.findall(r'<([0-9A-Fa-f]+)>\s*<([0-9A-Fa-f]+)>', blk):
            m[int(a, 16)] = bytes.fromhex(b).decode('utf-16-be', 'replace')
    for blk in re.findall(r'beginbfrange(.*?)endbfrange', tu, re.S):
        for a, b, c in re.findall(r'<([0-9A-Fa-f]+)>\s*<([0-9A-Fa-f]+)>\s*<([0-9A-Fa-f]+)>', blk):
            for i in range(int(a, 16), int(b, 16) + 1):
                m[i] = chr(int(c, 16) + i - int(a, 16))
    return m

def blocks(page):
    fonts = {k: cmap_for(v.get_object()) for k, v in page['/Resources']['/Font'].items()}
    cs = ContentStream(page.get_contents(), page.pdf)
    out = []; cur = None; ctm = None
    for i, (ops, op) in enumerate(cs.operations):
        if op == b'cm': ctm = [float(x) for x in ops]
        if op == b'BT': cur = {'start': i, 'text': '', 'font': None, 'xy': None}
        elif cur is not None:
            if op == b'Tf': cur['font'] = ops[0]; cur['size'] = float(ops[1])
            elif op in (b'Td', b'TD'): cur['xy'] = (float(ops[0]), float(ops[1]))
            elif op == b'Tm': cur['xy'] = (float(ops[4]), float(ops[5]))
            elif op == b'TJ':
                cm = fonts.get(cur['font'], {})
                for it in ops[0]:
                    if isinstance(it, (bytes, str)) or hasattr(it, 'original_bytes'):
                        b = it.original_bytes if hasattr(it, 'original_bytes') else it
                        for j in range(0, len(b), 2): cur['text'] += cm.get(int.from_bytes(b[j:j+2], 'big'), '?')
                    elif isinstance(it, (int, float)) or hasattr(it, 'as_numeric') or True:
                        try:
                            if float(it) < -150: cur['text'] += ' '
                        except Exception: pass
            elif op == b'ET':
                cur['end'] = i; cur['ctm'] = ctm; out.append(cur); cur = None
    return out, cs

if __name__ == '__main__':
    r = PdfReader(sys.argv[1]); pg = int(sys.argv[2])
    bl, cs = blocks(r.pages[pg - 1])
    for b in bl:
        x, y = b['xy'] if b['xy'] else (0, 0); c = b['ctm'] or [1, 0, 0, 1, 0, 0]
        print('%3d-%3d  x=%6.1f y=%6.1f  %s' % (b['start'], b['end'], x + c[4], y + c[5], b['text']))
