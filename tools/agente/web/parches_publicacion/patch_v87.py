"""Etiqueta la app como libro v87. Verificado el 14-dic-2026: el texto del corpus
(v80) coincide con los PDF v87; las páginas impresas no cambian; la numeración PDF
sube 1 desde la pág. 6 por la página «Colaboradores» (v86).
Uso: python3 -I patch_v87.py entrada.html salida.html"""
import sys, re

src, dst = sys.argv[1], sys.argv[2]
h = open(src, encoding='utf-8').read()


def rep(old, new, count=None):
    global h
    c = h.count(old)
    if c == 0 or (count is not None and c != count):
        raise SystemExit('cuenta %d: %s' % (c, old[:80]))
    h = h.replace(old, new)


# Aviso de la calculadora (frase histórica de la revisión del 5-dic)
rep('"es": "Dosis del libro v78 transcritas y revisadas por dos anestesiólogos (5-dic-2026).',
    '"es": "Dosis del libro (tablas iguales de la v78 a la v87) transcritas y revisadas por dos anestesiólogos (5-dic-2026).', 1)
rep('"en": "Book v78 doses transcribed and reviewed by two anesthesiologists (Dec 5, 2026).',
    '"en": "Book doses (tables unchanged from v78 to v87) transcribed and reviewed by two anesthesiologists (Dec 5, 2026).', 1)

# Reescritura en tiempo de ejecución de las citas v78 de la calculadora -> v87
rep("/* v80: citas de la calculadora (capítulos, tablas y páginas iguales que en v78) */",
    "/* v87: citas de la calculadora (capítulos, tablas y páginas impresas iguales que en v78) */", 1)
rep("rp = function (s) { return s.replace(g, '$1 v80'); };",
    "rp = function (s) { return s.replace(g, '$1 v87'); };", 1)

# Resto de menciones visibles y del prompt: v80 -> v87
n = len(re.findall(r'v80', h))
h = h.replace('/* v80: fármacos del Anexo IA (vademécum A1) = LIBRO v80, no fuente externa */',
              '/* fármacos del Anexo IA (vademécum A1) = LIBRO v87, no fuente externa */')
h = re.sub(r'\bv80\b', 'v87', h)
print('v80 reemplazados:', n, '| quedan:', len(re.findall(r'v80', h)))

# Corpus: etiquetas «Libro v80 … (PDF n)» -> «Libro v87 … (PDF n+1)» desde la pág. 6.
# Solo actúa si la etiqueta aún dice v80: con corpus_v79.js generado desde corpus/v87 no cambia nada.
rep("var CORPUS = (window.CORPUS_V79 && window.CORPUS_V79.length) ? window.CORPUS_V79 : [];",
    "var CORPUS = (window.CORPUS_V79 && window.CORPUS_V79.length) ? window.CORPUS_V79 : [];\n"
    "/* v87: mismo texto que la v80 (cotejado con los PDF v87, 14-dic-2026); páginas impresas iguales;\n"
    "   la numeración PDF sube 1 desde la pág. 6 por la página «Colaboradores». */\n"
    "CORPUS.forEach(function (c) { if (typeof c[2] !== 'string' || !/\\b(Libro|Book) v80\\b/.test(c[2])) return; var f = function (n) { n = +n; return n >= 6 ? n + 1 : n; };\n"
    "  c[2] = c[2].replace(/\\b(Libro|Book) v80\\b/g, '$1 v87').replace(/PDF (\\d+)(?:–(\\d+))?/g, function (m, a, b) { return 'PDF ' + f(a) + (b ? '–' + f(b) : ''); }); });", 1)

for a, b in (('(libro v78, tabla 7.2)', '(libro v87, tabla 7.2)'), ('(book v78, table 7.2)', '(book v87, table 7.2)')):
    rep(a, b, 1)

open(dst, 'w', encoding='utf-8').write(h)
