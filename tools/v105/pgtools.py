# -*- coding: utf-8 -*-
"""Utilidades v102: localizar líneas de texto de una página del libro (páginas normales o «de tiras») con posición FINAL (pt desde abajo)."""
import sys, os, re
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'v92'))
import lines as LN, blocks as BL
_orig = BL.cmap_for
def _safe(f):
    try: return _orig(f)
    except KeyError: return {}
BL.cmap_for = _safe; LN.cmap_for = _safe

class Shim:
    def __init__(s, o, pdf): s.o = o; s._pdf = pdf
    def __getitem__(s, k): return s.o[k]
    def get_contents(s): return s.o
    @property
    def pdf(s): return s._pdf

def objects(page):
    """Devuelve lista de dicts: {key, shim, setdata(cs), frames:[(bbox_final, dy)], dy_page} para cada flujo con texto de la página."""
    out = []
    res = page['/Resources']
    if '/Font' in res:
        out.append(dict(key='page', obj=page, frames=None, kind='page'))
    xo = res.get('/XObject', {})
    seen = {}
    c = page.get_contents().get_data().decode('latin1')
    mm = re.search(r'1 0 0 1 0 ([\-\d\.]+) cm', c); shift = float(mm.group(1)) if mm else 0.0
    for k in xo.keys():
        o = xo[k].get_object()
        r2 = o.get('/Resources')
        if r2 is None: continue
        fx = r2.get('/XObject', {})
        if '/fullpage' in fx:
            fp = fx.raw_get('/fullpage'); idn = fp.idnum
            b = [float(x) for x in o['/BBox']]; mt = [float(x) for x in o['/Matrix']]
            sh = 0.0 if k == '/fzFrm0' else shift
            fr = (b[0] + mt[4], b[1] + mt[5] + sh, b[2] + mt[4], b[3] + mt[5] + sh, mt[4], mt[5] + sh)
            d = seen.setdefault(idn, dict(key='fp%d' % idn, obj=fp.get_object(), frames=[], kind='fp'))
            d['frames'].append(fr)
    out += list(seen.values())
    return out

def find(page, text, x=None, y=None, tol=3.0):
    """Busca líneas cuyo texto (strip) == text; devuelve lista de (objeto, bloque, linea, x_final, y_final)."""
    hits = []
    for d in objects(page):
        o = d['obj']
        if d['kind'] == 'page':
            bl, cs = LN.page_lines(o)
        else:
            if '/Resources' not in o or '/Font' not in o['/Resources']: continue
            bl, cs = LN.page_lines(Shim(o, page.pdf))
        for b in bl:
            for ln in b['lines']:
                if ln['text'].strip() != text.strip(): continue
                xf, yf = ln['x'], ln['y']
                if d['frames']:
                    ok = None
                    for (x0, y0, x1, y1, dx, dy) in d['frames']:
                        if y0 - 1 <= ln['y'] + dy <= y1 + 1: ok = (ln['x'] + dx, ln['y'] + dy); break
                    if ok is None: continue
                    xf, yf = ok
                if (x is None or abs(xf - x) < tol) and (y is None or abs(yf - y) < tol):
                    hits.append((d, cs, b, ln, xf, yf))
    return hits

class _SH:
    def __getitem__(s, k): return {'/Resources': s.res}[k]
    def get_contents(s): return s.obj

# ---- recorrido recursivo (formularios anidados) ----
from pypdf.generic import ContentStream as _CS
def _compose(p, c):   # p: matriz del padre (a, d, e, f); c: matriz del hijo
    return (p[0] * c[0], p[1] * c[1], p[0] * c[2] + p[2], p[1] * c[3] + p[3])

def walk(page):  # cada flujo rinde también 'clips': rectángulos (x0,y0,x1,y1) de las BBox de los formularios que lo contienen
    """Rinde dicts {obj, res, M, cs, bl, path} de todos los flujos con texto alcanzables desde la página (M = matriz a, d, e, f al sistema de la página)."""
    pdf = page.pdf
    seen = set()
    def rec(obj, res, M, path, clips):
        # obj: flujo (o página); res: recursos
        try:
            cs = _CS(obj.get_contents() if hasattr(obj, 'get_contents') else obj, pdf)
        except Exception: return
        ops = cs.operations
        fonts = res.get('/Font') if res is not None else None
        if fonts:
            if hasattr(obj, 'get_contents'): sh = obj
            else:
                sh = _SH(); sh.res = res; sh.obj = obj; sh.pdf = pdf
            bl, cs2 = LN.page_lines(sh)
            yield dict(obj=obj, res=res, M=M, cs=cs2, bl=bl, path=path, clips=clips)
        # recorrer Do
        ctm = (1, 1, 0, 0); stack = []
        xo = res.get('/XObject') if res is not None else None
        for ops_, op in ops:
            if op == b'q': stack.append(ctm)
            elif op == b'Q': ctm = stack.pop() if stack else (1, 1, 0, 0)
            elif op == b'cm':
                a, b, c, d, e, f = [float(x) for x in ops_]; ctm = _compose(ctm, (a, d, e, f))
            elif op == b'Do' and xo is not None and str(ops_[0]) in xo:
                fo = xo[str(ops_[0])]; fid = fo.idnum if hasattr(fo, 'idnum') else id(fo); f = fo.get_object()
                if f.get('/Subtype') != '/Form': continue
                mt = [float(x) for x in f.get('/Matrix', [1, 0, 0, 1, 0, 0])]
                m = _compose(_compose(M, ctm), (mt[0], mt[3], mt[4], mt[5]))
                key = (fid, tuple(round(v, 3) for v in m))
                if key in seen: continue
                seen.add(key)
                bb = f.get('/BBox'); cl = clips
                if bb is not None:
                    bx = [float(v) for v in bb]
                    cl = clips + [(bx[0] * m[0] + m[2], bx[1] * m[1] + m[3], bx[2] * m[0] + m[2], bx[3] * m[1] + m[3])]
                yield from rec(f, f.get('/Resources'), m, path + [str(ops_[0])], cl)
    pres = page['/Resources']
    yield from rec(page, pres, (1, 1, 0, 0), [], [])


def visible(clips, x, y, slack=2.0):
    for (x0, y0, x1, y1) in clips:
        lo, hi = min(y0, y1), max(y0, y1)
        if not (lo - slack <= y <= hi + slack): return False
        if not (min(x0, x1) - 1 <= x <= max(x0, x1) + 1): return False
    return True
