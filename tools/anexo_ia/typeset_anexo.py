# -*- coding: utf-8 -*-
# Compone el Anexo IA con el estilo del libro (adaptado de tools/capitulo18/typeset.py).
# Uso: python3 -I typeset_anexo.py es SALIDA.pdf [primera_pagina_impresa] [dir_fuentes]
import sys, re, os, json, io
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.enums import TA_JUSTIFY, TA_LEFT
from reportlab.lib import colors
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (BaseDocTemplate, PageTemplate, Frame, Paragraph, Spacer, Table, TableStyle,
                                KeepTogether, NextPageTemplate, CondPageBreak, PageBreak, Image as RLImage)
from reportlab.graphics import renderPDF
from reportlab.platypus import Flowable
from PIL import Image as PILImage

lang = sys.argv[1]; OUT = sys.argv[2]
FIRST_PRINTED = int(sys.argv[3]) if len(sys.argv) > 3 else 277
FD = sys.argv[4] if len(sys.argv) > 4 else '/tmp/w/fonts/'
for n, f in (('Pag', 'regular'), ('PagB', 'bold'), ('PagI', 'italic'), ('PagBI', 'bolditalic')):
    pdfmetrics.registerFont(TTFont(n, FD + 'pagella-%s.ttf' % f))
pdfmetrics.registerFontFamily('Pag', normal='Pag', bold='PagB', italic='PagI', boldItalic='PagBI')
import figs_anexo as figs
if lang == 'en':
    import content_en as content
else:
    import content_es as content
IMGDIR = os.path.join(HERE, 'img') + '/'

BLUE = colors.Color(.106, .184, .271); AUTH = colors.HexColor('#3A6EA5')
H = 841.89; W = 595.28; TW = 435.0
OX, EX = 84.0, 76.0
TOPY, BOTY = 765.0, 94.0
L = content.ES
hy = 'en_US' if lang == 'en' else 'es_ES'

# --- citas numeradas por orden de aparición
order = []
def scan(s):
    if not isinstance(s, str): return
    for m in re.finditer(r'\{([a-z0-9,]+)\}', s):
        for k in m.group(1).split(','):
            if k not in order: order.append(k)
def walk(x):
    if isinstance(x, str): scan(x)
    elif isinstance(x, (list, tuple)):
        for y in x: walk(y)
walk(L['sections'])
missing = [k for k in order if k not in content.REFS]; assert not missing, missing
num = {k: i + 1 for i, k in enumerate(order)}
def cite(s):
    def rep(m):
        ns = sorted(set(num[k] for k in m.group(1).split(',')))
        parts = []; i = 0
        while i < len(ns):
            j = i
            while j + 1 < len(ns) and ns[j + 1] == ns[j] + 1: j += 1
            if j - i >= 2: parts.append('%d–%d' % (ns[i], ns[j]))
            else: parts.extend(str(x) for x in ns[i:j + 1])
            i = j + 1
        return '[' + ','.join(parts) + ']'
    s = re.sub(r'\{([a-z0-9,]+)\}', rep, s)
    return s.replace('₂', '<sub>2</sub>')

def sc(txt, small):
    out = ''
    for wi, w in enumerate(txt.split(' ')):
        if wi: out += ' '
        if not w: continue
        out += w[0].upper()
        if len(w) > 1: out += '<font size="%s">%s</font>' % (small, w[1:].upper())
    return out

base = dict(fontName='Pag', hyphenationLang=hy, embeddedHyphenation=0, uriWasteReduce=0.0)
S = {}
S['p'] = ParagraphStyle('p', fontSize=10.9091, leading=14.2262, alignment=TA_JUSTIFY, firstLineIndent=15, **base)
S['p0'] = ParagraphStyle('p0', parent=S['p'], firstLineIndent=0)
S['li'] = ParagraphStyle('li', parent=S['p'], firstLineIndent=0, leftIndent=19, bulletIndent=5, spaceAfter=3)
S['h1'] = ParagraphStyle('h1', fontName='Pag', fontSize=14.3462, leading=17.5, spaceBefore=22, spaceAfter=11, keepWithNext=1)
S['h2'] = ParagraphStyle('h2', fontName='PagI', fontSize=10.9091, leading=14.2, spaceBefore=13, spaceAfter=7, keepWithNext=1)
S['cap'] = ParagraphStyle('cap', fontSize=9.9626, leading=12.553, alignment=TA_JUSTIFY, spaceBefore=6, spaceAfter=4, **base)
S['capL'] = ParagraphStyle('capL', parent=S['cap'], alignment=TA_LEFT, spaceBefore=8, spaceAfter=5, keepWithNext=1)
S['cell'] = ParagraphStyle('cell', fontName='Pag', fontSize=8.2, leading=10.1, alignment=TA_LEFT, hyphenationLang=hy)
S['cellH'] = ParagraphStyle('cellH', parent=S['cell'], fontName='PagB')
S['sm'] = ParagraphStyle('sm', fontSize=9.9626, leading=12.553, alignment=TA_JUSTIFY, **base)
S['smli'] = ParagraphStyle('smli', parent=S['sm'], leftIndent=19, bulletIndent=5, spaceAfter=4)
S['ref'] = ParagraphStyle('ref', parent=S['sm'], leftIndent=22, bulletIndent=0, spaceAfter=3.5, alignment=TA_LEFT)
S['obj'] = ParagraphStyle('obj', parent=S['sm'], leftIndent=20, bulletIndent=10, spaceAfter=3.49)

class Drw(Flowable):
    def __init__(self, d): Flowable.__init__(self); self.d = d; self.width = d.width; self.height = d.height
    def wrap(self, aw, ah): return self.d.width, self.d.height
    def draw(self): renderPDF.draw(self.d, self.canv, 0, 0)

# --- apertura
items = [Paragraph(cite(t), S['obj']) for t in L['objectives']]
ow = 519.2 - 104.6; wraps = []; obj_h = 0
for p_ in items:
    _, h_ = p_.wrap(ow - 10, 1000); wraps.append(h_); obj_h += h_
box_top = 514.88; items_top = 499.26 - 9
box_bottom = items_top - obj_h - 3.49 * len(items) - 3
first_frame_top = box_bottom - 18
PAGES = {}; SECMAP = {}

def deco(c, doc):
    pg = doc.page; printed = FIRST_PRINTED + pg - 1
    if pg == 1: return
    c.saveState(); c.setFillColor(colors.black)
    if printed % 2 == 1:
        sec = SECMAP.get(pg)
        if sec:
            c.setFont('Pag', 7.9); c.drawString(OX + 0.7, 787, sec[0] + '  ')
            x = OX + 0.7 + pdfmetrics.stringWidth(sec[0] + '  ', 'Pag', 7.9); c.drawString(x, 787, sec[1].upper())
        c.setFont('Pag', 9.9626); c.drawRightString(OX + TW, 787, str(printed))
    else:
        c.setFont('Pag', 9.9626); c.drawString(EX + 0.7, 787, str(printed))
        c.setFont('Pag', 7.9); c.drawRightString(EX + TW, 787, L['running'].upper())
    c.restoreState()

def opener(c, doc):
    c.saveState(); x0 = OX + 0.68
    c.setFont('Pag', 9.4); c.drawString(x0, 667.84, L['label'])
    c.setFont('Pag', 20.6625); c.drawString(x0, 623.75, L['title'][0]); c.drawString(x0, 623.75 - 26.152, L['title'][1])
    c.setFillColor(AUTH); c.setFont('Pag', 11); c.drawString(x0, 623.75 - 26.152 - 17, L['author'])
    c.setFillColor(colors.black); c.setLineWidth(.3985); c.line(x0, 557.0, x0 + 173.55, 557.0)
    c.setStrokeColor(BLUE); c.setLineWidth(.797); c.line(x0, box_top, OX + TW, box_top)
    c.setFillColor(BLUE); c.setFont('Pag', 10.9091); lab = L['objlabel']
    c.drawString(x0 + 3, 499.26, lab[0].upper()); xx = x0 + 3 + pdfmetrics.stringWidth(lab[0].upper(), 'Pag', 10.9091)
    c.setFont('Pag', 8.6); c.drawString(xx, 499.26, lab[1:].upper())
    c.setFillColor(colors.black); y = items_top
    for p_, h_ in zip(items, wraps):
        c.setFont('Pag', 9.9626); c.drawString(x0 + 9.5, y - 9.2, '–')
        p_.wrapOn(c, ow - 10, 1000); p_.drawOn(c, x0 + 20, y - h_); y -= h_ + 3.49
    c.setStrokeColor(BLUE); c.setLineWidth(.3985); c.line(x0, box_bottom, OX + TW, box_bottom)
    c.restoreState()

def build(out):
    class Doc(BaseDocTemplate):
        def afterFlowable(self, fl):
            if getattr(fl, '_sec', None): PAGES.setdefault(self.page, []).append(fl._sec)
    doc = Doc(out, pagesize=A4, title='Anexo IA', author='Rafael Pantoja Álvarez')
    odd_first = FIRST_PRINTED % 2 == 1
    fr0 = Frame(OX if odd_first else EX, BOTY, TW, first_frame_top - BOTY, 0, 0, 0, 0, id='f0')
    fro = Frame(OX, BOTY, TW, TOPY - BOTY, 0, 0, 0, 0, id='fo'); fre = Frame(EX, BOTY, TW, TOPY - BOTY, 0, 0, 0, 0, id='fe')
    doc.addPageTemplates([PageTemplate(id='open', frames=[fr0], onPage=opener),
                          PageTemplate(id='odd', frames=[fro], onPage=deco), PageTemplate(id='even', frames=[fre], onPage=deco)])
    story = [NextPageTemplate(['even', 'odd'] if odd_first else ['odd', 'even'])]
    figc = {'A1': 0, 'A2': 0}; cur = ['A1']; after_head = True
    def lab(word, ident): return '%s %s.' % (sc(word.lower(), 7.5), ident)
    for b in L['sections']:
        t = b[0]
        if t == 'h1':
            cur[0] = b[1].rstrip('.')
            p = Paragraph('%s&nbsp;&nbsp;&nbsp;&nbsp;%s' % (b[1], b[2]), S['h1']); p._sec = (b[1], b[2]); story.append(p); after_head = True
        elif t == 'sp':  # espacio vertical en pt (ajuste de paginación)
            story.append(Spacer(1, b[1]))
        elif t == 'pb':  # salto de página (deja libre el pie de página con QR anterior)
            story.append(PageBreak())
        elif t == 'h2':
            story.append(Paragraph('%s&nbsp;&nbsp;&nbsp;&nbsp;%s' % (b[1], b[2]), S['h2'])); after_head = True
        elif t == 'p':
            story.append(Paragraph(cite(b[1]), S['p0'] if after_head else S['p'])); after_head = False
        elif t == 'bul':
            for it in b[1]: story.append(Paragraph(cite(it), S['li'], bulletText='–'))
            after_head = False
        elif t == 'tab':
            cap = Paragraph(lab(L['tabla'], b[1]) + '&nbsp; ' + cite(b[2]), S['capL'])
            data = [[Paragraph(cite(c), S['cellH'] if ri == 0 else S['cell']) for c in row] for ri, row in enumerate(b[3])]
            tb = Table(data, colWidths=b[4], repeatRows=1)
            tb.setStyle(TableStyle([('LINEABOVE', (0, 0), (-1, 0), .8, BLUE), ('LINEBELOW', (0, 0), (-1, 0), .4, BLUE),
                                    ('LINEBELOW', (0, -1), (-1, -1), .8, BLUE), ('LINEBELOW', (0, 1), (-1, -2), .25, colors.Color(.75, .78, .82)),
                                    ('VALIGN', (0, 0), (-1, -1), 'TOP'), ('LEFTPADDING', (0, 0), (-1, -1), 3), ('RIGHTPADDING', (0, 0), (-1, -1), 3),
                                    ('TOPPADDING', (0, 0), (-1, -1), 2.5), ('BOTTOMPADDING', (0, 0), (-1, -1), 3)]))
            story.extend([CondPageBreak(90), cap, tb, Spacer(1, 8)]); after_head = False
        elif t == 'fig':
            figc[cur[0]] += 1; ident = '%s.%d' % (cur[0], figc[cur[0]])
            if isinstance(b[1], tuple):
                _, fn, wd = b[1]; pth = IMGDIR + fn; iw, ih = PILImage.open(pth).size
                fl = RLImage(pth, wd, wd * ih / iw); fl.hAlign = 'CENTER'
            else:
                fl = Drw(figs.make(b[1], lang, TW))
            cap = Paragraph(lab(L['figura'], ident) + '&nbsp; ' + cite(b[2]), S['cap'])
            story.append(KeepTogether([Spacer(1, 6), fl, cap, Spacer(1, 6)])); after_head = False
        elif t == 'box':
            rows = [[Paragraph(cite(b[1]), ParagraphStyle('bt', fontName='PagB', fontSize=10.2, leading=13, textColor=BLUE))]]
            for it in b[2]:
                rows.append([Paragraph(cite(it[2:]), S['smli'], bulletText='–')] if it.startswith('- ') else [Paragraph(cite(it), S['sm'])])
            tb = Table(rows, colWidths=[TW])
            tb.setStyle(TableStyle([('BACKGROUND', (0, 0), (-1, -1), colors.Color(.935, .953, .972)),
                                    ('LINEABOVE', (0, 0), (-1, 0), .8, BLUE), ('LINEBELOW', (0, -1), (-1, -1), .8, BLUE),
                                    ('LEFTPADDING', (0, 0), (-1, -1), 8), ('RIGHTPADDING', (0, 0), (-1, -1), 8),
                                    ('TOPPADDING', (0, 0), (-1, 0), 8), ('TOPPADDING', (0, 1), (-1, -1), 1),
                                    ('BOTTOMPADDING', (0, 0), (-1, -2), 1), ('BOTTOMPADDING', (0, -1), (-1, -1), 8)]))
            story.extend([Spacer(1, 6), tb, Spacer(1, 8)]); after_head = False
        elif t == 'keys':
            story.append(Paragraph(L['keyh'] + ' (' + cur[0] + ')', S['h1']))
            cells = [Paragraph(sc(L['keylabel'].lower(), 8.6), ParagraphStyle('kl', fontName='Pag', fontSize=10.9091, leading=14, textColor=BLUE))]
            cells += [Paragraph(cite(it), S['smli'], bulletText='–') for it in b[1]]
            tb = Table([[c_] for c_ in cells], colWidths=[TW - 8])
            tb.setStyle(TableStyle([('LINEABOVE', (0, 0), (-1, 0), .8, BLUE), ('LINEBELOW', (0, -1), (-1, -1), .8, BLUE),
                                    ('LEFTPADDING', (0, 0), (-1, -1), 4), ('TOPPADDING', (0, 0), (-1, 0), 12), ('TOPPADDING', (0, 1), (-1, -1), 2),
                                    ('BOTTOMPADDING', (0, 0), (-1, -2), 2), ('BOTTOMPADDING', (0, -1), (-1, -1), 14)]))
            story.append(tb)
    rp = Paragraph(L['refs'], ParagraphStyle('rh', parent=S['h1'], spaceBefore=30)); rp._sec = ('', L['refs']); story.append(rp)
    for k in order:
        au, rest = content.REFS[k]
        story.append(Paragraph(('%s %s.' if au.endswith('.') else '%s. %s.') % (au, rest.replace('&', '&amp;')), S['ref'], bulletText='%d.' % num[k]))
    doc.build(story)
    return doc

d0 = build(io.BytesIO())
cur = None
for pg in range(1, d0.page + 1):
    if pg in PAGES: cur = PAGES[pg][-1]
    if cur: SECMAP[pg] = cur
first = {}
for pg in sorted(PAGES):
    for lb, tt in PAGES[pg]: first.setdefault(lb or 'REF', FIRST_PRINTED + pg - 1)
PAGES.clear()
d = build(OUT)
json.dump({'paginas': d.page, 'primera': FIRST_PRINTED, 'secciones': first, 'refs': {k: num[k] for k in order}},
          open(OUT.replace('.pdf', '_toc.json'), 'w'), ensure_ascii=False, indent=1)
print('ok', OUT, d.page, first)
