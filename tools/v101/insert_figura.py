import sys, io, copy
from pypdf import PdfReader, PdfWriter, Transformation, PageObject
from pypdf.generic import DecodedStreamObject, NameObject
from reportlab.pdfgen import canvas
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
lang, src, fig, dst, fonts = sys.argv[1:6]
_fp = PdfReader(fig).pages[0]; _w, _h = float(_fp.mediabox.width), float(_fp.mediabox.height)
S = min(720 / _w, 525 / _h); FW, FH = _w * S, _h * S   # figura del autor (v101), sin modificar su diseño
pdfmetrics.registerFont(TTFont('Pag', fonts + '/pagella-regular.ttf'))
LABEL = 'FIGURA' if lang == 'es' else 'FIGURE'
NUM = '1.14.'
BODY = {
 'es': "Algoritmo de Buchwald modificado 2026 para la selección de procedimientos bariátricos y metabólicos según el fenotipo: categoría de IMC, adiposidad (IMG), carga metabólica y necesidad de pérdida de peso; el reflujo grave o el esófago de Barrett se resuelve aparte (RYGB preferido).",
 'en': "Modified Buchwald algorithm 2026 for phenotype-based selection of bariatric and metabolic procedures: BMI category, adiposity (FMI), metabolic burden, and need for weight loss; severe reflux or Barrett's esophagus is handled separately (RYGB preferred).",
}[lang]
FS, SC, LH, TW = 9.0, 7.2, 11.2, 720
UB = (842 - FW) / 2 - 15   # u (page y) of figure left edge
VB = 62                    # v (distance from right edge) of figure bottom
PW = 595.28

def caption_overlay():
    buf = io.BytesIO(); c = canvas.Canvas(buf, pagesize=(PW, 841.89))
    c.translate(PW, 0); c.rotate(90)          # (u,v) -> page (PW - v, u)
    sp = pdfmetrics.stringWidth(' ', 'Pag', FS)
    lw = pdfmetrics.stringWidth(LABEL[0], 'Pag', FS) + pdfmetrics.stringWidth(LABEL[1:], 'Pag', SC) + pdfmetrics.stringWidth(' ' + NUM, 'Pag', FS)
    lines = []; cur = []; curw = lw; first = True
    for w in BODY.split(' '):
        ww = pdfmetrics.stringWidth(w, 'Pag', FS)
        if cur and curw + sp + ww > TW: lines.append((cur, first)); cur = [w]; curw = ww; first = False
        else: curw += sp + ww; cur.append(w)
    lines.append((cur, first))
    cx = UB + FW / 2; v = VB - 16
    for i, (ws, isf) in enumerate(lines):
        last = i == len(lines) - 1
        tw = sum(pdfmetrics.stringWidth(w, 'Pag', FS) for w in ws) + (lw if isf else 0)
        gaps = len(ws) - 1 + (1 if isf else 0)
        gap = (TW - tw) / gaps if (not last and gaps > 0) else sp
        x = cx - TW / 2 if not last else cx - (tw + gap * gaps) / 2
        if isf:
            c.setFont('Pag', FS); c.drawString(x, v, LABEL[0]); x += pdfmetrics.stringWidth(LABEL[0], 'Pag', FS)
            c.setFont('Pag', SC); c.drawString(x, v, LABEL[1:]); x += pdfmetrics.stringWidth(LABEL[1:], 'Pag', SC)
            c.setFont('Pag', FS); c.drawString(x, v, ' ' + NUM); x += pdfmetrics.stringWidth(' ' + NUM, 'Pag', FS) + gap
        for w in ws:
            c.setFont('Pag', FS); c.drawString(x, v, w); x += pdfmetrics.stringWidth(w, 'Pag', FS) + gap
        v -= LH
    c.showPage(); c.save(); buf.seek(0); return PdfReader(buf).pages[0]

IDX = 43  # pdf page 44 = printed page 18 (table 1.6); the figure page goes right after it
w = PdfWriter(clone_from=src)
r2 = PdfReader(src)
hdr = r2.pages[IDX]
orig = hdr.get_contents().get_data()
st = DecodedStreamObject(); st.set_data(b"q 112 772 483 70 re W n\n" + orig + b"\nQ")
hdr[NameObject('/Contents')] = st
page = caption_overlay()
page.merge_page(hdr)
fp = PdfReader(fig).pages[0]
page.merge_transformed_page(fp, Transformation().scale(S).rotate(90).translate(PW - VB, UB))
w.insert_page(page, IDX + 1)
w.write(dst); print(lang, 'pages', len(w.pages))
