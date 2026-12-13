"""Añade QR nuevos a un PDF que YA tiene QR (p. ej. la versión vigente), sin reconstruir desde v80.
Uso: python3 -I add_qr_incremental.py es|en in.pdf out.pdf
JOBS_INC: (página pdf del PDF de entrada, x fija, ytop de la columna, [ids ya dibujados], [ids nuevos])."""
import sys, io
sys.path.insert(0, __file__.rsplit('/', 1)[0])
import add_qr as A
from pypdf import PdfReader, PdfWriter
from pypdf.generic import ArrayObject, DictionaryObject, NameObject, FloatObject, NumberObject, TextStringObject
from reportlab.pdfgen import canvas
OLD = ['antro-semilleno', 'antro-decubito-lateral', 'antro-medicion-residuo', 'antro-camara-llena']
JOBS_INC = {'es': [(104, 13, 640, OLD, ['antro-sonoanatomia']), (328, 529, 748, OLD, ['antro-sonoanatomia'])],
            'en': [(105, 12, 760, OLD, ['antro-sonoanatomia']), (329, 529, 748, OLD, ['antro-sonoanatomia'])]}
lang, src, dst = sys.argv[1:4]
w = PdfWriter(clone_from=src)
for pg, x, ytop, old, new in JOBS_INC[lang]:
    page = w.pages[pg - 1]; pw = float(page.mediabox.width); ph = float(page.mediabox.height)
    dummy = canvas.Canvas(io.BytesIO(), pagesize=(pw, ph)); y = ytop
    for vid in old: _, _, y = A.draw_block(dummy, x, y, vid, lang); y -= 8
    buf = io.BytesIO(); c = canvas.Canvas(buf, pagesize=(pw, ph)); links = []
    for vid in new:
        url, rect, y = A.draw_block(c, x, y, vid, lang); y -= 8; links.append((url, rect))
    c.save(); buf.seek(0); page.merge_page(PdfReader(buf).pages[0])
    annots = page.get('/Annots'); annots = annots.get_object() if annots is not None else ArrayObject()
    for url, r in links:
        a = DictionaryObject({NameObject('/Type'): NameObject('/Annot'), NameObject('/Subtype'): NameObject('/Link'),
            NameObject('/Rect'): ArrayObject([FloatObject(v) for v in r]), NameObject('/Border'): ArrayObject([NumberObject(0)] * 3),
            NameObject('/A'): DictionaryObject({NameObject('/S'): NameObject('/URI'), NameObject('/URI'): TextStringObject(url)})})
        annots.append(w._add_object(a))
    page[NameObject('/Annots')] = annots
    print(lang, pg, 'y final', round(y), [u.split('#')[1] for u, _ in links])
w.write(dst)
