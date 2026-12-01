# Sustituye N paginas consecutivas (desde el indice A, base 0) de un libro por las paginas de un PDF de capitulo.
# Uso: python3 -I swap_chapter.py SRC.pdf CAP.pdf A DST.pdf
import sys
from pypdf import PdfReader, PdfWriter
from pypdf.generic import NumberObject, NameObject
src, cap, A, dst = sys.argv[1], sys.argv[2], int(sys.argv[3]), sys.argv[4]
cr = PdfReader(cap); N = len(cr.pages)
w = PdfWriter(clone_from=src); tot = len(w.pages)
for i in range(N): w.insert_page(cr.pages[i], A + i)
kids = w._root_object['/Pages']['/Kids']; K = list(kids)
order = K[:A + N] + K[A + 2 * N:]
kids.clear()
for k in order: kids.append(k)
w._root_object['/Pages'][NameObject('/Count')] = NumberObject(len(order))
w.write(dst); print(dst, tot, '->', len(order))
