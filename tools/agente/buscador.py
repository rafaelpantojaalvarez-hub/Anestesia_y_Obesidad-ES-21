# -*- coding: utf-8 -*-
"""Buscador con citas sobre el libro v101 (ES/EN, con Anexo IA). Índice SQLite FTS5 (BM25) sobre los fragmentos de corpus/v101
(generado con tools/anexo_ia/build_corpus_v90.py: v80 + A2.13–A2.17, numeración PDF +1 desde la pág. 6).
Uso: python3 -I buscador.py "pregunta" [--lang es|en|auto] [-k 5]  |  python3 -I buscador.py --indexar"""
import os, re, sys, json, sqlite3, unicodedata
AQUI = os.path.dirname(os.path.abspath(__file__))
CORPUS = os.path.join(AQUI, '..', '..', 'corpus', 'v101')
DB = os.path.join(CORPUS, 'indice.sqlite')

STOP = {'es': set('de la que el en y a los del se las por un para con no una su al lo como más pero sus le ya o este sí porque esta entre cuando muy sin sobre también me hasta hay donde quien desde todo nos durante todos uno les ni contra otros ese eso ante ellos e esto mí antes algunos qué unos yo otro otras otra él tanto esa estos mucho quienes nada muchos cual poco ella estar estas algunas algo nosotros cuál cuáles es son fue ser está están dosis'.split()),
        'en': set('the of and to in a is that for it as with was on be by this are at from or an which have has had not but what all were when we can there been if their one more will would who so no than them its only other into some could these two may then do such also how'.split())}
def sin_acentos(s): return ''.join(c for c in unicodedata.normalize('NFD', s) if unicodedata.category(c) != 'Mn')
def tokens(texto):
    return re.findall(r"[a-z0-9µ]+", sin_acentos(texto.lower()))
def stem(w, lang):
    if len(w) <= 4 or w.isdigit(): return w
    if lang == 'es':
        for suf in ('aciones', 'acion', 'amente', 'idades', 'idad', 'ores', 'icos', 'icas', 'ico', 'ica', 'es', 's'):
            if w.endswith(suf) and len(w) - len(suf) >= 4: return w[:-len(suf)]
    else:
        for suf in ('ations', 'ation', 'ings', 'ing', 'ies', 'ed', 'es', 's'):
            if w.endswith(suf) and len(w) - len(suf) >= 4: return w[:-len(suf)]
    return w
def prep(texto, lang):
    return ' '.join(stem(t, lang) for t in tokens(texto) if t not in STOP[lang])
def detectar(q):
    t = set(tokens(q))
    es = len(t & {sin_acentos(x) for x in STOP['es']}); en = len(t & STOP['en'])
    if re.search(r'[áéíóúñ¿¡]', q.lower()): es += 2
    return 'es' if es >= en else 'en'

# equivalencias mínimas ES<->EN para ampliar la consulta dentro del mismo idioma (vocabulario del libro)
SINON = [('obesidad', 'obesity'), ('via aerea', 'airway'), ('intubacion', 'intubation'), ('extubacion', 'extubation'), ('anticoagul', 'anticoag'),
         ('profilaxis', 'prophylaxis'), ('dosis', 'dose'), ('peso magro', 'lean'), ('peso ideal', 'ideal'), ('ayuno', 'fasting'), ('sedacion', 'sedation'),
         ('apnea del sueno', 'sleep apnea'), ('saos', 'osa'), ('gestante', 'pregnan'), ('embarazo', 'pregnan'), ('cesarea', 'cesarean')]

def indexar():
    if os.path.exists(DB): os.remove(DB)
    con = sqlite3.connect(DB)
    con.execute("CREATE VIRTUAL TABLE frag USING fts5(texto_prep, lang UNINDEXED, id UNINDEXED, tipo UNINDEXED, capitulo UNINDEXED, seccion UNINDEXED, "
                "titulo UNINDEXED, subseccion UNINDEXED, pdf_pags UNINDEXED, impr UNINDEXED, texto UNINDEXED, tokenize='unicode61 remove_diacritics 2')")
    n = 0
    for lang in ('es', 'en'):
        for ln in open(os.path.join(CORPUS, 'corpus_%s.jsonl' % lang), encoding='utf-8'):
            c = json.loads(ln)
            if c['tipo'] == 'indice': continue                       # índices: no son fuente clínica
            con.execute("INSERT INTO frag VALUES (?,?,?,?,?,?,?,?,?,?,?)", (prep(c['titulo_seccion'] + ' ' + c['subseccion'] + ' ' + c['texto'], lang), lang, c['id'], c['tipo'],
                        c['capitulo'], c['seccion'], c['titulo_seccion'], c['subseccion'], json.dumps(c['pdf_pags']), json.dumps(c['pags_impresas']), c['texto']))
            n += 1
    con.commit(); con.close(); return n

def cita(h):
    pp = json.loads(h['pdf_pags']); pi = json.loads(h['impr'])
    pag = ('p. %s' % pi[0]) if pi[0] == pi[1] or pi[1] is None else ('pp. %s–%s' % (pi[0], pi[1]))
    if pi[0] is None: pag = 'PDF %s' % pp[0]
    sec = ('§%s %s' % (h['seccion'], h['titulo'])) if h['seccion'] else (h['titulo'] or h['tipo'])
    sub = (' / ' + h['subseccion']) if h['subseccion'] else ''
    cap = ('cap. %s, ' % h['capitulo']) if h['capitulo'] else ''
    return 'Libro v101 (%s), %s%s%s, %s (PDF %s)' % (h['lang'].upper(), cap, sec, sub, pag, pp[0] if pp[0] == pp[-1] else '%s–%s' % (pp[0], pp[-1]))

def buscar(q, lang='auto', k=5, umbral=None):
    if not os.path.exists(DB): indexar()
    lang = detectar(q) if lang == 'auto' else lang
    toks = [stem(t, lang) for t in tokens(q) if t not in STOP[lang] and len(t) > 1]
    if not toks: return dict(lang=lang, cubierto=False, motivo='consulta sin términos', resultados=[])
    con = sqlite3.connect(DB); con.row_factory = sqlite3.Row
    expr = ' OR '.join('"%s"' % t.replace('"', '') for t in dict.fromkeys(toks))
    rows = con.execute("SELECT *, bm25(frag) AS s FROM frag WHERE frag MATCH ? AND lang = ? ORDER BY s LIMIT ?", (expr, lang, k * 4)).fetchall()
    import math
    N = con.execute("SELECT count(*) FROM frag WHERE lang=?", (lang,)).fetchone()[0]
    idf = {}; dfs = {}
    for t in set(toks):
        df = con.execute("SELECT count(*) FROM frag WHERE frag MATCH ? AND lang=?", ('"%s"' % t.replace('"', ''), lang)).fetchone()[0]
        idf[t] = math.log((N + 1) / (df + 0.5)); dfs[t] = df
    tot_idf = sum(idf.values()) or 1.0
    res = []
    for r in rows:
        h = dict(r); texto_prep = h['texto_prep'].split()
        cubiertos = sum(1 for t in set(toks) if t in texto_prep)
        h['cubiertos'] = cubiertos; h['frac'] = sum(idf[t] for t in set(toks) if t in texto_prep) / tot_idf
        h['score'] = -h['s'] * (0.5 + h['frac'])       # bm25 más negativo = mejor; se pondera por cobertura de términos
        if h['tipo'] == 'referencias': h['score'] *= 0.4
        res.append(h)
    res.sort(key=lambda h: -h['score'])
    res = res[:k]
    mejor = res[0]['frac'] if res else 0
    umbral = 0.34 if umbral is None else umbral
    return dict(lang=lang, cubierto=bool(res) and mejor >= umbral, mejor_cobertura=round(mejor, 2), ausentes=[t for t in dict.fromkeys(toks) if dfs[t] == 0], terminos=list(dict.fromkeys(toks)),
                resultados=[dict(id=h['id'], cita=cita(h), score=round(h['score'], 2), cobertura=round(h['frac'], 2), tipo=h['tipo'], texto=h['texto']) for h in res])

if __name__ == '__main__':
    a = sys.argv[1:]
    if '--indexar' in a: print('fragmentos indexados:', indexar()); sys.exit(0)
    k = int(a[a.index('-k') + 1]) if '-k' in a else 5
    lang = a[a.index('--lang') + 1] if '--lang' in a else 'auto'
    q = ' '.join(x for i, x in enumerate(a) if not x.startswith('-') and (i == 0 or a[i - 1] not in ('-k', '--lang')))
    r = buscar(q, lang, k)
    print('idioma:', r['lang'], '| cubierto por el libro:', r['cubierto'], '| cobertura:', r.get('mejor_cobertura'))
    for i, h in enumerate(r['resultados'], 1):
        print('\n[%d] %s  (score %s, cobertura %s)\n    %s' % (i, h['cita'], h['score'], h['cobertura'], h['texto'][:280].replace('\n', ' ⏎ ')))
