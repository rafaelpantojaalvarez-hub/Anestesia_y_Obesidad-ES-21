# -*- coding: utf-8 -*-
"""v104: sustituye en el PDF del libro páginas completas (contenido y recursos) por las de otro PDF, conservando el objeto de página original
(marcadores, enlaces y numeración no cambian). Uso: python3 -I splice_pages.py entrada.pdf nuevo.pdf salida.pdf pdf_pag:nuevo_pag [pdf_pag:nuevo_pag ...]  (páginas desde 1)"""
import sys
from pypdf import PdfReader, PdfWriter
from pypdf.generic import NameObject
src, new, dst = sys.argv[1:4]; pairs = [tuple(int(x) for x in a.split(':')) for a in sys.argv[4:]]
w = PdfWriter(clone_from=src); nr = PdfReader(new)
for (po, pn) in pairs:
    old = w.pages[po - 1]; tmp = w.add_page(nr.pages[pn - 1])
    for k in ('/Contents', '/Resources'): old[NameObject(k)] = tmp.raw_get(k)
    # quitar la página temporal (la última) del árbol de páginas
    w.remove_page(len(w.pages) - 1)
    print('pdf p%d <- nuevo p%d' % (po, pn))
w.write(dst); print('ok', dst)
