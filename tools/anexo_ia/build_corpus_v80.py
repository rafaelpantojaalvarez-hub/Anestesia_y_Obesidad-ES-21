# -*- coding: utf-8 -*-
# Corpus v80 = corpus v78 (págs. del libro sin cambios de texto) + fragmentos del Anexo IA generados desde content_es/en.py.
# Uso (desde la raíz del repo): python3 -I tools/anexo_ia/build_corpus_v80.py ES_v80.pdf EN_v80.pdf
import os, re, sys, json, subprocess, html
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, AQUI)
RAIZ = os.path.join(AQUI, '..', '..'); SRC = os.path.join(RAIZ, 'corpus', 'v78'); DST = os.environ.get('CORPUS_DST') or os.path.join(RAIZ, 'corpus', 'v80')  # v88: CORPUS_DST=/tmp/w/c80 (intermedio)
os.makedirs(DST, exist_ok=True)
pdfs = {'es': sys.argv[1], 'en': sys.argv[2]}
import content_es, content_en
def plain(s): return html.unescape(re.sub(r'</?(?:b|i|u|br|sup|sub|super|font|strike|a|span|para|greek)(?:\s[^>]*)?/?>', '', s))
def norm(s): return re.sub(r'\s+', ' ', re.sub(r'[^\w]', ' ', s.lower())).strip()
for lang, mod in (('es', content_es), ('en', content_en)):
    # 1) libro: copiar y reetiquetar
    out = []
    for ln in open(os.path.join(SRC, 'corpus_%s.jsonl' % lang), encoding='utf-8'):
        c = json.loads(ln); c['libro'] = 'v80'; c['id'] = c['id'].replace('-v78-', '-v80-'); out.append(c)
    pags = [json.loads(l) for l in open(os.path.join(SRC, 'paginas_%s.jsonl' % lang), encoding='utf-8')]
    nbook = len(pags)
    toc = json.load(open(os.path.join('/tmp/w', 'anexo80_%s_toc.json' % lang)))
    first = toc['primera']; npg = toc['paginas']
    # texto por página del anexo (para ubicar cada bloque)
    ptxt = {}
    for i in range(npg):
        p = nbook + 1 + i
        t = subprocess.run(['pdftotext', '-f', str(p), '-l', str(p), '-layout', pdfs[lang], '-'], capture_output=True, text=True, timeout=60).stdout
        ptxt[p] = norm(t)
        pags.append({'lang': lang, 'pdf_pag': p, 'pag_impresa': first + i, 'cabecera': 'ANEXO IA' if lang == 'es' else 'AI ANNEX', 'tipo': 'anexo', 'texto': t.strip()})
    def where(text):
        key = norm(plain(text))[:60]
        for p in sorted(ptxt):
            if key[:40] and key[:40] in ptxt[p]: return p
        return None
    L = mod.ES; refs = mod.REFS
    h1 = ('', ''); h2 = ('', ''); n = 0; lastp = nbook + 1
    def cite(s):
        def rep(m): return '(' + '; '.join(refs[k][0].split(',')[0] + ' — ' + refs[k][1] for k in m.group(1).split(',')) + ')'
        return re.sub(r'\{([a-z0-9,]+)\}', rep, s)
    def add(texto, tipo='anexo'):
        global n, lastp
        p = where(texto) or lastp; lastp = p; n += 1
        out.append({'id': '%s-v80-anexo-%03d' % (lang, n), 'lang': lang, 'libro': 'v80', 'capitulo': 'Anexo IA' if lang == 'es' else 'AI Annex',
                    'seccion': h2[0] or h1[0], 'titulo_seccion': h1[1], 'subseccion': ('%s %s' % h2).strip(), 'pdf_pags': [p, p],
                    'pags_impresas': [first + p - nbook - 1] * 2, 'tipo': tipo, 'texto': plain(cite(texto))})
    add(L['label'] + '. ' + ' '.join(L['title']) + '\n' + '\n'.join(L['objectives']))
    for b in L['sections']:
        k = b[0]
        if k == 'h1': h1 = (b[1], b[2]); h2 = ('', '')
        elif k == 'h2': h2 = (b[1], b[2])
        elif k == 'p': add(('%s %s\n' % h2 if h2[0] else '') + b[1])
        elif k == 'bul': add('\n'.join('- ' + x for x in b[1]))
        elif k == 'box': add(b[1] + '\n' + '\n'.join(b[2]))
        elif k == 'keys': add(L['keyh'] + ' (' + h1[0].rstrip('.') + ')\n' + '\n'.join('- ' + x for x in b[1]))
        elif k == 'fig':
            add((L['figura'].capitalize()) + ' (' + h1[0] + '): ' + b[2])
        elif k == 'tab':
            rows = b[3]; hdr = rows[0]; cap = '%s %s. %s' % (L['tabla'].capitalize(), b[1], b[2])
            for r in rows[1:]:
                add(cap + '\n' + ' | '.join('%s: %s' % (h, c) for h, c in zip(hdr, r) if c))
    # referencias
    rd = json.load(open(os.path.join('/tmp/w', 'anexo80_%s_toc.json' % lang))).get('refs') or {}; order = sorted(rd, key=rd.get)
    reftxt = '\n'.join('%d. %s. %s' % (i + 1, refs[k][0], refs[k][1]) for i, k in enumerate(order)) if order else '\n'.join('%s. %s' % v for v in refs.values())
    h1 = ('REF', L['refs']); h2 = ('', ''); lastp = nbook + npg - 1
    for i in range(0, len(reftxt.split('\n')), 12):
        add('\n'.join(reftxt.split('\n')[i:i + 12]), 'referencias')
    with open(os.path.join(DST, 'corpus_%s.jsonl' % lang), 'w', encoding='utf-8') as f:
        for c in out: f.write(json.dumps(c, ensure_ascii=False) + '\n')
    with open(os.path.join(DST, 'paginas_%s.jsonl' % lang), 'w', encoding='utf-8') as f:
        for c in pags: f.write(json.dumps(c, ensure_ascii=False) + '\n')
    print(lang, 'fragmentos', len(out), 'anexo', n, 'paginas', len(pags))
