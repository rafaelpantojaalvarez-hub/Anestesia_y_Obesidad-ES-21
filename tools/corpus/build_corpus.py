# -*- coding: utf-8 -*-
"""Construye el corpus limpio (solo texto visible) de los PDF v78 para el agente «IA de Anestesia y Obesidad».
Uso: python3 -I build_corpus.py LANG PDF SALIDA_DIR [pagina_ini pagina_fin]
Salidas: SALIDA_DIR/corpus_LANG.jsonl (fragmentos), paginas_LANG.jsonl (texto limpio por página), informe_LANG.json"""
import sys, os, re, json, statistics, collections
from multiprocessing import Pool
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pymupdf
import visible_text as V

lang, pdf, outdir = sys.argv[1:4]
P0 = int(sys.argv[4]) if len(sys.argv) > 4 else 1
P1 = int(sys.argv[5]) if len(sys.argv) > 5 else None
os.makedirs(outdir, exist_ok=True)

# páginas de apertura de capítulo (páginas del PDF, 1-based; verificadas en el libro v78)
OPEN = {'es': {1: 26, 2: 48, 3: 59, 4: 78, 5: 91, 6: 111, 7: 140, 8: 152, 9: 163, 10: 171, 11: 180, 12: 192, 13: 200, 14: 210,
               15: 232, 16: 253, 17: 273, 18: 287},
        'en': {1: 26, 2: 48, 3: 59, 4: 79, 5: 92, 6: 111, 7: 140, 8: 151, 9: 162, 10: 170, 11: 179, 12: 191, 13: 199, 14: 209,
               15: 232, 16: 254, 17: 274, 18: 288}}[lang]
BACK = {'es': 313, 'en': 314}[lang]          # siglas
INDEX_PAGES = range(11, 26)                  # índice general, lista de tablas
_doc = None
CACHE = os.path.join(outdir, '_cache_' + lang)
def _page_lines(pn):
    import pickle
    cp = os.path.join(CACHE, '%03d.pkl' % pn)
    if not os.path.exists(cp): return (pn, [], 0, 0, [], 'FALTA: no se pudo extraer (página con capas apiladas gigantes)', 'falta')
    return pickle.load(open(cp, 'rb'))

def chapter_of(pn):
    ch = 0
    for c, p in sorted(OPEN.items()):
        if pn >= p: ch = c
    return ch if pn < BACK and pn >= OPEN[1] else 0

HDR_Y = 62.0
RE_H1 = re.compile(r'^(\d{1,2}\.\d{1,2}\.)\s*\|?\s*(\S.*)$')
RE_H2 = re.compile(r'^(\d{1,2}\.\d{1,2}\.\d{1,2}\.)\s*\|?\s*(\S.*)$')
RE_CAP = re.compile(r'^(FIGURA|FIGURE|TABLA|TABLE)\s+(\d{1,2}\.\d{1,2})\.?\s*(.*)$')
RE_BUL = re.compile(r'^([–•\-]|\d{1,2}\.)\s')

def parse_printed(lines):
    for l in lines:
        t = l['text']
        m = re.match(r'^(\d{1,3})\s*\|', t) or re.search(r'\|\s*(\d{1,3})$', t)
        if m: return int(m.group(1))
    return None

def blocks_for_page(pn, lines, tables=()):
    """Divide la página en bloques (heading1/2, caption, para, list, tableline)."""
    hdr = [l for l in lines if l['y'] < HDR_Y]
    body = sorted([l for l in lines if l['y'] >= HDR_Y], key=lambda l: (l['y'], l['x0']))
    printed = parse_printed(hdr)
    run_title = ' '.join(l['text'] for l in hdr)
    if not body and not tables: return printed, run_title, []
    xs = [l['x0'] for l in body if len(l['text']) > 20] or [80]
    xm = statistics.mode([round(x) for x in xs]) if xs else 80
    pitches = [b['y'] - a['y'] for a, b in zip(body, body[1:]) if 9 < b['y'] - a['y'] < 20]
    pitch = statistics.median(pitches) if pitches else 13.5
    out = []; cur = None; prev = None
    def flush():
        nonlocal cur
        if cur: out.append(cur); cur = None
    for l in body:
        t = l['text']
        m2 = RE_H2.match(t); m1 = RE_H1.match(t) if not m2 else None
        mc = RE_CAP.match(t)
        kind = None
        if m2 and l['size'] <= 12.5 and l['italic']: kind = 'h2'
        elif m1 and l['size'] >= 13: kind = 'h1'
        elif mc: kind = 'caption'
        elif ' | ' in t and (sum(len(s.split()) for s in t.split(' | ')) / len(t.split(' | '))) >= 1.5: kind = 'tablerow'
        elif ' | ' in t: l = dict(l, text=t.replace(' | ', ' ')); t = l['text']      # huecos de justificación, no columnas
        elif RE_BUL.match(t) and l['size'] <= 12: kind = 'item'
        gap = (l['y'] - prev['y']) if prev else 99
        newp = kind in ('h1', 'h2', 'caption', 'item', 'tablerow') or cur is None or cur['kind'] in ('h1', 'h2') \
            or gap > 1.55 * pitch or (l['x0'] > xm + 8 and cur['kind'] == 'para' and cur['text'].rstrip().endswith(('.', ':', ';', ')', ']')))
        if cur and cur['kind'] == 'caption' and kind is None and gap <= 1.4 * pitch and l['size'] < 11: newp = False
        if cur and cur['kind'] == 'item' and kind is None and gap <= 1.3 * pitch and l['x0'] > xm + 5: newp = False
        if newp:
            flush(); cur = {'kind': kind or 'para', 'text': t, 'y': l['y'], 'size': l['size'], 'page': pn}
            if kind in ('h1', 'h2'):
                cur['sec'] = (m1 or m2).group(1); cur['title'] = (m1 or m2).group(2); cur['text'] = cur['sec'] + ' ' + cur['title']
        else:
            if cur['text'].endswith('-') and t[:1].islower():
                cur['text'] = cur['text'][:-1] + '\u00ad' + t          # guion de fin de línea (se decide luego)
            else:
                cur['text'] += ('' if cur['text'].endswith('-') else ' ') + t
        prev = l
    flush()
    for t in tables:
        txt = '\n'.join('| ' + ' | '.join(r) + ' |' for r in t['rows'])
        out.append({'kind': 'table', 'text': txt, 'y': t['bbox'][1], 'size': 8.7, 'page': pn})
    out.sort(key=lambda b: b['y'])
    # una fila de tabla es 'tablerow' sólo si hay varias seguidas
    for i, b in enumerate(out):
        if b['kind'] == 'tablerow':
            nb = (i > 0 and out[i - 1]['kind'] == 'tablerow') or (i + 1 < len(out) and out[i + 1]['kind'] == 'tablerow')
            if not nb: b['kind'] = 'para'
    return printed, run_title, out

if __name__ == '__main__':
    n = len(pymupdf.open(pdf))
    pages = list(range(P0, (P1 or n) + 1))
    res = [_page_lines(pn) for pn in pages]
    pagelines = {r[0]: (r[1], r[2], r[3], r[4]) for r in res}
    failed = [r[0] for r in res if r[5]]
    modo = {r[0]: r[6] for r in res}
    # 1) bloques por página + números impresos
    per = {}; printed_of = {}; tabhdr = {}
    for pn in pages:
        lines, tot, hid, tabs = pagelines[pn]
        tabs = [t for t in tabs if len(t['rows']) >= 3 and (any(RE_CAP.match(l['text']) and t['bbox'][1] - 75 <= l['y'] <= t['bbox'][1] + 4 for l in lines)
                or any(re.search(r'continuaci|continued', l['text'], re.I) and t['bbox'][1] - 40 <= l['y'] <= t['bbox'][1] for l in lines)
                or pn - 1 in tabhdr and tabhdr[pn - 1] == t['rows'][0])]
        if tabs: tabhdr[pn] = tabs[-1]['rows'][0]
        pr, run, blocks = blocks_for_page(pn, lines, tabs)
        per[pn] = (run, blocks); printed_of[pn] = pr
    # número impreso que falta: inferir con el desfase del capítulo
    offs = collections.defaultdict(list)
    for pn in pages:
        if printed_of[pn] and chapter_of(pn): offs[chapter_of(pn)].append(pn - printed_of[pn])
    for pn in pages:
        c = chapter_of(pn)
        if not printed_of[pn] and c and offs[c]:
            printed_of[pn] = pn - statistics.mode(offs[c])
    # 2) vocabulario para unir guiones de fin de línea
    alltext = ' '.join(b['text'] for pn in pages for _, bl in [per[pn]] for b in bl if b['kind'] != 'table')
    vocab = collections.Counter(w.lower() for w in re.findall(r"[^\W\d_]{3,}", alltext.replace('\u00ad', ' ')))
    hyph = collections.Counter(w.lower() for w in re.findall(r"[^\W\d_]{2,}-[^\W\d_]{2,}", alltext))
    def dehyph(txt, stats):
        def rep(m):
            a, c = m.group(1), m.group(2)
            j = (a + c).lower(); h = (a + '-' + c).lower()
            stats['dehyph'] += 1
            if vocab[j] > 0: return a + c
            if hyph[h] > 0: return a + '-' + c
            if vocab[a.lower()] > 0 and vocab[c.lower()] > 0 and len(a) > 2 and len(c) > 3:
                stats['dehyph_dudosa'] += 1; return a + '-' + c
            return a + c
        return re.sub(r'([^\W\d_]+)\u00ad([^\W\d_]+)', rep, txt).replace('\u00ad', '')
    # 3) fragmentos
    chunks = []; pages_out = []; report = {'paginas': {}, 'avisos': []}
    stats = collections.Counter()
    state = dict(chap=0, sec='', sectitle='', sub='', kind='front')
    buf = []; buf_pages = []
    def kind_for_page(pn):
        if pn in INDEX_PAGES: return 'indice'
        if pn >= BACK: return 'siglas'
        if chapter_of(pn) == 0: return 'preliminar'
        return 'capitulo'
    def emit():
        global buf, buf_pages
        if not buf: return
        text = '\n'.join(buf).strip()
        if text:
            pg = sorted(set(buf_pages))
            chunks.append(dict(id=None, lang=lang, libro='v78', capitulo=state['chap'], seccion=state['sec'], titulo_seccion=state['sectitle'],
                               subseccion=state['sub'], pdf_pags=[pg[0], pg[-1]],
                               pags_impresas=[printed_of.get(pg[0]), printed_of.get(pg[-1])], tipo=state['kind'], texto=text))
        buf = []; buf_pages = []
    MAXC = 1700
    for pn in pages:
        run, blocks = per[pn]
        kind = kind_for_page(pn)
        txts = []
        for b in blocks:
            t = dehyph(b['text'], stats)
            t = t.strip() if b['kind'] == 'table' else re.sub(r'\s+', ' ', t).strip()
            if not t: continue
            if kind == 'indice': state.update(kind='indice', chap=0)
            if pn == OPEN.get(chapter_of(pn)) and b['kind'] == 'para' and re.match(r'^(CAP[IÍ]TULO|CHAPTER) \d+', t):
                emit(); state.update(chap=chapter_of(pn), sec='', sectitle='', sub='', kind='capitulo'); continue
            if b['kind'] in ('h1', 'h2'):
                emit()
                if b['kind'] == 'h1': state.update(sec=b['sec'], sectitle=b['title'], sub='')
                else: state.update(sub=b['sec'] + ' ' + b['title'])
                buf.append(t); buf_pages.append(pn); txts.append(t); continue
            if kind in ('indice', 'siglas', 'preliminar'): state.update(kind=kind)
            elif re.match(r'^(REFERENCIAS|REFERENCES|Referencias|References)$', t): emit(); state.update(kind='referencias', sec='', sectitle=t, sub='')
            elif state['kind'] == 'referencias' and not re.match(r'^\d+\.\s', t) and chapter_of(pn) != state['chap']: state['kind'] = 'capitulo'
            if kind == 'capitulo' and state['chap'] != chapter_of(pn): emit(); state.update(chap=chapter_of(pn), kind='capitulo')
            line = t
            if sum(len(x) for x in buf) + len(line) > MAXC and b['kind'] in ('para', 'item', 'caption', 'tablerow', 'table'): emit()
            buf.append(line); buf_pages.append(pn); txts.append(line)
        pages_out.append(dict(lang=lang, pdf_pag=pn, pag_impresa=printed_of.get(pn), cabecera=run, tipo=kind, texto='\n'.join(txts)))
        lines, tot, hid, _t = pagelines[pn]
        rp = dict(modo=modo.get(pn), chars=tot, descartados=hid, pct_desc=round(100 * hid / max(tot, 1), 1), texto_len=sum(len(x) for x in txts))
        report['paginas'][pn] = rp
    emit()
    for i, c in enumerate(chunks): c['id'] = '%s-v78-%04d' % (lang, i + 1)
    with open(os.path.join(outdir, 'corpus_%s.jsonl' % lang), 'w', encoding='utf-8') as f:
        for c in chunks: f.write(json.dumps(c, ensure_ascii=False) + '\n')
    with open(os.path.join(outdir, 'paginas_%s.jsonl' % lang), 'w', encoding='utf-8') as f:
        for c in pages_out: f.write(json.dumps(c, ensure_ascii=False) + '\n')
    report['paginas_con_error'] = failed
    report['resumen'] = dict(paginas=len(pages), fragmentos=len(chunks), guiones_unidos=stats['dehyph'], guiones_dudosos=stats['dehyph_dudosa'])
    json.dump(report, open(os.path.join(outdir, 'informe_%s.json' % lang), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print(lang, report['resumen'])
