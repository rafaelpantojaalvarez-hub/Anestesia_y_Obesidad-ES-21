# -*- coding: utf-8 -*-
"""Corpus v90 = corpus intermedio (v78 + Anexo IA con A2.13–A2.17, generado con build_corpus_v80.py y
CORPUS_DST=/tmp/w/c80 sobre los PDF intermedios es1/en1 de build.sh) reetiquetado para el libro v90.
Copia de build_corpus_v89.py (14-dic-2026; v90 = v89 con dosis de atropina, hioscina y nitroprusiato de la tabla A2.29 confirmadas por el autor):

(Texto original de la v87:) Corpus v87 = corpus v80 reetiquetado para el libro v87 (ES/EN).

Comprobado el 14-dic-2026 contra los PDF v87: el texto de los fragmentos es el mismo
(1586 de 1769 fragmentos de la app coinciden página a página; el resto son tablas y pies
de figura que pdftotext lee en otro orden); las páginas IMPRESAS no cambian; la numeración
PDF sube 1 desde la pág. 6 por la página «Colaboradores» (v86, sin número impreso).

Qué hace: libro 'v80' -> 'v87', ids '-v80-' -> '-v87-', pdf_pags/pdf_pag +1 desde la 6 e
inserta la página 6 «Colaboradores» en paginas_*.jsonl (texto extraído del PDF v87).
Uso (desde la raíz del repo):
  python3 -I tools/anexo_ia/build_corpus_v90.py Anestesia_y_Obesidad_ES_v90.pdf Anesthesia_and_Obesity_EN_v90.pdf
Después: python3 -I tools/agente/buscador.py --indexar   (crea corpus/v87/indice.sqlite)
"""
import json, os, subprocess, sys

AQUI = os.path.dirname(os.path.abspath(__file__))
RAIZ = os.path.join(AQUI, '..', '..')
SRC = os.environ.get('CORPUS_SRC', '/tmp/w/c80')
DST = os.path.join(RAIZ, 'corpus', 'v90')
PAG_COLAB = 6   # página pdf insertada en v86 («Colaboradores» / «Contributors»)


def mover(n):
    return n + 1 if isinstance(n, int) and n >= PAG_COLAB else n


def texto_pagina(pdf, p):
    r = subprocess.run(['pdftotext', '-f', str(p), '-l', str(p), pdf, '-'], capture_output=True, text=True, timeout=120)
    return r.stdout.strip()


def main(pdf_es, pdf_en):
    os.makedirs(DST, exist_ok=True)
    for lang, pdf in (('es', pdf_es), ('en', pdf_en)):
        n = 0
        with open(os.path.join(DST, 'corpus_%s.jsonl' % lang), 'w', encoding='utf-8') as out:
            for ln in open(os.path.join(SRC, 'corpus_%s.jsonl' % lang), encoding='utf-8'):
                c = json.loads(ln)
                c['libro'] = 'v90'
                c['id'] = c['id'].replace('-v80-', '-v90-')
                c['pdf_pags'] = [mover(x) for x in c['pdf_pags']]
                out.write(json.dumps(c, ensure_ascii=False) + '\n'); n += 1
        paginas = [json.loads(ln) for ln in open(os.path.join(SRC, 'paginas_%s.jsonl' % lang), encoding='utf-8')]
        for pg in paginas:
            pg['pdf_pag'] = mover(pg['pdf_pag'])
        colab = {'lang': lang, 'pdf_pag': PAG_COLAB, 'pag_impresa': None, 'cabecera': '', 'tipo': 'preliminar',
                 'texto': texto_pagina(pdf, PAG_COLAB)}
        paginas.insert(next(i for i, pg in enumerate(paginas) if pg['pdf_pag'] > PAG_COLAB), colab)
        with open(os.path.join(DST, 'paginas_%s.jsonl' % lang), 'w', encoding='utf-8') as out:
            for pg in paginas:
                out.write(json.dumps(pg, ensure_ascii=False) + '\n')
        print('%s: %d fragmentos, %d páginas (pág. 6: %s)' % (lang, n, len(paginas), colab['texto'].splitlines()[0] if colab['texto'] else '¿vacía?'))


if __name__ == '__main__':
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    main(sys.argv[1], sys.argv[2])
