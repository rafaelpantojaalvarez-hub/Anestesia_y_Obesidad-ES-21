# -*- coding: utf-8 -*-
"""Rellena la caché de páginas: modo exacto con límite de memoria/tiempo y, si falla, modo 'ink'. Uso: run_pages.py PDF CACHE_DIR [p_ini p_fin]"""
import sys, os, subprocess, time
from concurrent.futures import ThreadPoolExecutor
pdf, cache = sys.argv[1], sys.argv[2]
import pymupdf
n = len(pymupdf.open(pdf))
p0 = int(sys.argv[3]) if len(sys.argv) > 3 else 1
p1 = int(sys.argv[4]) if len(sys.argv) > 4 else n
os.makedirs(cache, exist_ok=True)
here = os.path.dirname(os.path.abspath(__file__))
def one(pn):
    cp = os.path.join(cache, '%03d.pkl' % pn)
    if os.path.exists(cp): return pn, 'cache'
    for mode, tmo in (('exact', 100), ('ink', 200)):
        try:
            r = subprocess.run([sys.executable, '-I', os.path.join(here, 'extract_one.py'), pdf, str(pn), mode, cp], timeout=tmo,
                               capture_output=True)
            if r.returncode == 0 and os.path.exists(cp): return pn, mode
        except subprocess.TimeoutExpired:
            pass
    return pn, 'FALLO'
t0 = time.time(); k = 0; modes = {}
with ThreadPoolExecutor(3) as ex:
    for pn, m in ex.map(one, range(p0, p1 + 1)):
        k += 1; modes[pn] = m
        if m in ('ink', 'FALLO'): print('pág', pn, m, flush=True)
        if k % 20 == 0: print('listas', k, '/', p1 - p0 + 1, round(time.time() - t0), 's', flush=True)
print('modos:', {m: sum(1 for v in modes.values() if v == m) for m in set(modes.values())})
