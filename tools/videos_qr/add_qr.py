"""v81: QR + enlace a la videoteca POCUS en el margen exterior junto a las figuras.
Uso: python3 -I add_qr.py es|en entrada.pdf salida.pdf"""
import sys, io
from pypdf import PdfReader, PdfWriter
from pypdf.generic import ArrayObject, DictionaryObject, NameObject, NumberObject, FloatObject, TextStringObject
from reportlab.pdfgen import canvas
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.graphics.barcode import qr
from reportlab.graphics.shapes import Drawing
from reportlab.graphics import renderPDF
from reportlab.lib.colors import HexColor, black

BASE = 'https://claude.ai/artifact/436LCvQgMeAT5GFKdt17Ed'
pdfmetrics.registerFont(TTFont('Pag', '/home/user/fonts/pagella-regular.ttf'))
pdfmetrics.registerFont(TTFont('PagB', '/home/user/fonts/pagella-bold.ttf'))
pdfmetrics.registerFont(TTFont('PagI', '/home/user/fonts/pagella-italic.ttf'))

T = {  # id: (es, en)
 'va-lengua': ('Video: lengua en plano sagital', 'Video: tongue in the sagittal plane'),
 'va-traquea-esofago': ('Video: tráquea y esófago', 'Video: trachea and esophagus'),
 'pulmon-excursion': ('Video: excursión con sonda convexa', 'Video: excursion with convex probe'),
 'pulmon-excursion-costofrenica': ('Video: excursión, ventana costofrénica derecha (modo M)', 'Video: excursion, right costophrenic window (M-mode)'),
 'pulmon-excursion-metodo': ('Video: método para medir la excursión (modo M)', 'Video: how to measure excursion (M-mode)'),
 'pulmon-lineas-a': ('Video: líneas A y deslizamiento', 'Video: A-lines and lung sliding'),
 'pulmon-costofrenico': ('Video: deslizamiento costofrénico', 'Video: costophrenic sliding'),
 'cardio-tapse': ('Video: TAPSE, apical 4 cámaras', 'Video: TAPSE, apical 4-chamber'),
 'cardio-induccion': ('Video: eco en la inducción', 'Video: echo at induction'),
 'fast-ventanas': ('Video: ventanas FAST y E-FAST', 'Video: FAST and E-FAST windows'),
 'fast-subxifoidea': ('Video: FAST, ventana subxifoidea', 'Video: FAST, subxiphoid window'),
 'cardio-falla-doppler-mitral': ('Video: jet mitral al Doppler color', 'Video: mitral jet on color Doppler'),
 'cardio-falla-global': ('Video: contractilidad global muy reducida', 'Video: severely reduced global contractility'),
 'cardio-falla-aortica': ('Video: eje corto basal, válvula aórtica', 'Video: basal short axis, aortic valve'),
 'cardio-falla-eje-largo': ('Video: eje largo paraesternal', 'Video: parasternal long axis'),
 'cardio-eje-largo-sano': ('Video: eje largo paraesternal, corazón sano', 'Video: parasternal long axis, healthy heart'),
 'cardio-eje-largo-paraesternal': ('Video: eje largo paraesternal en quirófano', 'Video: parasternal long axis in the OR'),
 'cardio-hipertension-pulmonar': ('Video: hipertensión pulmonar, VD dilatado', 'Video: pulmonary hypertension, dilated RV'),
 'antro-semilleno': ('Imagen: antro semilleno con algo de contenido gástrico', 'Image: half-full antrum with some gastric content'),
 'antro-decubito-lateral': ('Video: antro gástrico en decúbito lateral', 'Video: gastric antrum, lateral decubitus'),
 'antro-medicion-residuo': ('Imagen: medición del antro con residuo alimentario', 'Image: antrum measurement with food residue'),
 'antro-camara-llena': ('Video: cámara gástrica llena', 'Video: full gastric chamber'),
 'antro-vacio-1': ('Video: antro vacío, corte parasagital', 'Video: empty antrum, parasagittal view'),
 'antro-vacio-2': ('Video: antro vacío, vista ampliada', 'Video: empty antrum, close-up view'),
 'antro-sonoanatomia': ('Video: sonoanatomía y método para localizar el antro y medir el volumen gástrico', 'Video: sonoanatomy and how to locate the antrum and measure gastric volume'),
 'neuro-sagital': ('Video: neuroeje, vista sagital (sonda convexa)', 'Video: neuraxis, sagittal view (convex probe)'),
 'neuro-transverso': ('Video: neuroeje, plano transverso (sonda convexa)', 'Video: neuraxis, transverse plane (convex probe)'),
 'bloqueo-paragastrico': ('Video: bloqueo paragástrico (PG-ANB)', 'Video: paragastric block (PG-ANB)'),
 'va-mento-hioidea': ('Video: distancia mentón-hioides', 'Video: hyomental distance'),
 'va-piel-epiglotis': ('Video: distancia piel-epiglotis', 'Video: skin-to-epiglottis distance'),
 'va-piel-epiglotis-medicion': ('Video: medición piel-epiglotis', 'Video: measuring skin-to-epiglottis'),
 'va-cricotiroidea': ('Video: membrana cricotiroidea y anillos traqueales', 'Video: cricothyroid membrane and tracheal rings'),
 'monitoria-hipotension': ('Video: monitoria en quirófano (hipotensión, xMAC bajo, PSI 52)', 'Video: OR monitoring (hypotension, low xMAC, PSI 52)'),
 'vexus-sonda-renal-izquierda': ('Video: colocación de la sonda, arteria renal izquierda', 'Video: probe placement, left renal artery'),
 'vexus-renal-derecha': ('Video: arteria renal derecha, ventana costofrénica', 'Video: right renal artery, costophrenic window'),
 'vexus-doppler-normal': ('Video: Doppler color y pulsado, patrón normal (VExUS)', 'Video: color and pulsed Doppler, normal pattern (VExUS)'),
 'fast-hepatorrenal': ('Video: hepatorrenal, esplenorrenal y suprapúbica', 'Video: hepatorenal, splenorenal, suprapubic'),
}
NOTE = {'es': 'Abrir enlace o escanear QR para ver video', 'en': 'Open link or scan QR to watch video'}
# (página pdf 1-based, y superior del bloque, [ids])
JOBS = {
 'es': [(115, 785, ['va-lengua', 'va-mento-hioidea']), (115, 380, ['va-piel-epiglotis', 'va-piel-epiglotis-medicion']), (117, 645, ['va-traquea-esofago', 'va-cricotiroidea']), (121, 430, ['pulmon-lineas-a', 'pulmon-costofrenico'], 'row'),
        (124, 738, ['pulmon-excursion', 'pulmon-excursion-costofrenica', 'pulmon-excursion-metodo']), (124, 372, ['cardio-eje-largo-sano', 'cardio-tapse', 'cardio-induccion']),
        (129, 612, ['fast-ventanas', 'fast-subxifoidea', 'fast-hepatorrenal']),
        (184, 720, ['bloqueo-paragastrico']), (103, 640, ['antro-semilleno', 'antro-decubito-lateral', 'antro-medicion-residuo', 'antro-camara-llena', 'antro-sonoanatomia']), (329, 748, ['antro-semilleno', 'antro-decubito-lateral', 'antro-medicion-residuo', 'antro-camara-llena', 'antro-sonoanatomia']), (133, 640, ['neuro-sagital']), (135, 600, ['neuro-transverso']), (259, 752, ['neuro-sagital', 'neuro-transverso']), (336, 562, ['neuro-sagital', 'neuro-transverso']),
        (328, 748, ['va-traquea-esofago', 'va-cricotiroidea', 'va-piel-epiglotis-medicion']), (330, 748, ['pulmon-lineas-a', 'pulmon-costofrenico']),
        (331, 772, ['pulmon-excursion', 'pulmon-excursion-costofrenica', 'pulmon-excursion-metodo']), (332, 748, ['cardio-eje-largo-sano', 'cardio-eje-largo-paraesternal']), (333, 748, ['cardio-tapse', 'cardio-induccion', 'cardio-hipertension-pulmonar']),
        (333, 300, ['cardio-falla-doppler-mitral', 'cardio-falla-global', 'cardio-falla-aortica', 'cardio-falla-eje-largo'], 'row', 'Videos: paciente con falla cardiaca global, FE severamente reducida e insuficiencia aórtica y mitral'),
        (346, 315, ['antro-vacio-1', 'antro-vacio-2'], 'row', 'Videos: antro gástrico vacío (grado 0), casos del autor'),
        (361, 745, ['monitoria-hipotension']),
        (364, 128, ['vexus-sonda-renal-izquierda', 'vexus-renal-derecha', 'vexus-doppler-normal'], 'row', 'Videos: POCUS-VExUS, arteria renal (colocación, lado derecho y Doppler normal)')],
 'en': [(115, 785, ['va-lengua', 'va-mento-hioidea']), (115, 380, ['va-piel-epiglotis', 'va-piel-epiglotis-medicion']), (117, 645, ['va-traquea-esofago', 'va-cricotiroidea']), (121, 430, ['pulmon-lineas-a', 'pulmon-costofrenico'], 'row'),
        (124, 728, ['pulmon-excursion', 'pulmon-excursion-costofrenica', 'pulmon-excursion-metodo']), (124, 352, ['cardio-eje-largo-sano', 'cardio-tapse', 'cardio-induccion']),
        (129, 622, ['fast-ventanas', 'fast-subxifoidea', 'fast-hepatorrenal']),
        (183, 720, ['bloqueo-paragastrico']), (104, 760, ['antro-semilleno', 'antro-decubito-lateral', 'antro-medicion-residuo', 'antro-camara-llena', 'antro-sonoanatomia']), (330, 748, ['antro-semilleno', 'antro-decubito-lateral', 'antro-medicion-residuo', 'antro-camara-llena', 'antro-sonoanatomia']), (133, 650, ['neuro-sagital']), (135, 600, ['neuro-transverso']), (260, 752, ['neuro-sagital', 'neuro-transverso']), (337, 562, ['neuro-sagital', 'neuro-transverso']),
        (329, 748, ['va-traquea-esofago', 'va-cricotiroidea', 'va-piel-epiglotis-medicion']), (331, 748, ['pulmon-lineas-a', 'pulmon-costofrenico']),
        (332, 772, ['pulmon-excursion', 'pulmon-excursion-costofrenica', 'pulmon-excursion-metodo']), (333, 748, ['cardio-eje-largo-sano', 'cardio-eje-largo-paraesternal']), (334, 748, ['cardio-tapse', 'cardio-induccion', 'cardio-hipertension-pulmonar']),
        (334, 300, ['cardio-falla-doppler-mitral', 'cardio-falla-global', 'cardio-falla-aortica', 'cardio-falla-eje-largo'], 'row', 'Videos: patient with global heart failure, severely reduced EF, and aortic and mitral regurgitation'),
        (347, 315, ['antro-vacio-1', 'antro-vacio-2'], 'row', 'Videos: empty gastric antrum (grade 0), author\'s cases'),
        (362, 745, ['monitoria-hipotension']),
        (365, 128, ['vexus-sonda-renal-izquierda', 'vexus-renal-derecha', 'vexus-doppler-normal'], 'row', 'Videos: POCUS-VExUS, renal artery (probe placement, right side and normal Doppler)')],
}
W = 54          # ancho del bloque (= lado del QR)
ACC = HexColor('#127f80')

def wrap(text, font, size, width):
    lines, cur = [], ''
    for w in text.split():
        t = (cur + ' ' + w).strip()
        if pdfmetrics.stringWidth(t, font, size) <= width: cur = t
        else: lines.append(cur); cur = w
    if cur: lines.append(cur)
    return lines

def side_x(page):
    """margen exterior: según dónde empieza el texto de la página."""
    import pypdfium2 as p
    return None

def draw_block(c, x, ytop, vid, lang, min_lines=0):
    url = f'{BASE}#{vid}' + ('-en' if lang == 'en' else '')
    title = T[vid][0 if lang == 'es' else 1]
    y = ytop
    tl = wrap(title, 'PagB', 6, W)
    for ln in tl:
        y -= 6.6; c.setFont('PagB', 6); c.setFillColor(ACC); c.drawString(x, y, ln)
    y -= 6.6 * max(0, min_lines - len(tl))
    y -= 2 + W
    q = qr.QrCodeWidget(url, barLevel='M'); b = q.getBounds()
    bw, bh = b[2] - b[0], b[3] - b[1]
    d = Drawing(W, W, transform=[W / bw, 0, 0, W / bh, 0, 0]); d.add(q)
    renderPDF.draw(d, c, x, y)
    qr_rect = (x, y, x + W, ytop)
    y -= 1
    c.setFillColor(black)
    for ln in wrap(NOTE[lang], 'PagI', 5.4, W):
        y -= 6; c.setFont('PagI', 5.4); c.drawString(x, y, ln)
    return url, (x - 1, y - 1, x + W + 1, ytop + 1), y

def main(lang, src, dst):
    import pypdfium2 as pdfium
    import numpy as np
    pd = pdfium.PdfDocument(src)
    w = PdfWriter(clone_from=src)
    pages = {}
    for j in JOBS[lang]: pages.setdefault(j[0], []).append((j[1], j[2], j[3] if len(j) > 3 else '', j[4] if len(j) > 4 else ''))
    for pg, blocks in pages.items():
        img = pd[pg - 1].render(scale=1).to_numpy()[:, :, :3]
        cols = np.where((img.mean(axis=2) < 235)[60:780].any(axis=0))[0]  # sin cabecera
        left_outer = cols.min() < 80
        pw = float(w.pages[pg - 1].mediabox.width); ph = float(w.pages[pg - 1].mediabox.height)
        x = (cols.min() - 10 - W) if left_outer else (cols.max() + 10)
        x = max(8, min(x, pw - 8 - W))
        buf = io.BytesIO(); c = canvas.Canvas(buf, pagesize=(pw, ph)); links = []
        for ytop, ids, mode, hdr in blocks:
            if hdr:
                c.setFont('PagB', 7); c.setFillColor(ACC); c.drawString(76 if left_outer else 84, ytop + 6, hdr)
            y = ytop
            for k, vid in enumerate(ids):
                if mode == 'row':  # bajo el pie de figura, en fila dentro de la caja de texto
                    tx = (76 if left_outer else 84) + k * 90
                    url, rect, _ = draw_block(c, tx, ytop, vid, lang, min_lines=4)
                else:
                    url, rect, y = draw_block(c, x, y, vid, lang); y -= 8
                links.append((url, rect))
        c.save(); buf.seek(0)
        page = w.pages[pg - 1]; page.merge_page(PdfReader(buf).pages[0])
        annots = page.get('/Annots')
        annots = annots.get_object() if annots is not None else ArrayObject()
        for url, r in links:
            a = DictionaryObject({NameObject('/Type'): NameObject('/Annot'), NameObject('/Subtype'): NameObject('/Link'),
                NameObject('/Rect'): ArrayObject([FloatObject(v) for v in r]),
                NameObject('/Border'): ArrayObject([NumberObject(0)] * 3),
                NameObject('/A'): DictionaryObject({NameObject('/S'): NameObject('/URI'), NameObject('/URI'): TextStringObject(url)})})
            annots.append(w._add_object(a))
        page[NameObject('/Annots')] = annots
        print(lang, pg, 'x', round(x), 'izq' if left_outer else 'der', [u.split('#')[1] for u, _ in links])
    w.write(dst)

if __name__ == '__main__':
    main(*sys.argv[1:4])
