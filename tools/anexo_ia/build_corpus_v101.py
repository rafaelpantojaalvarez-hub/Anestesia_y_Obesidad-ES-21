# -*- coding: utf-8 -*-
"""Corpus v101 (19-dic-2026) = corpus v100 reetiquetado, con la Figura 1.14 sustituida por la figura propia del autor
(sin rediseño; mismas páginas: pdf 45, sin número impreso). Cambia el texto del fragmento de la figura:
ES usa IMG/IMM/PTP (como la figura del autor), EN FMI/LMI/TBWL; BPD/DS 35–45 %+.
Uso (raíz del repo): python3 -I tools/anexo_ia/build_corpus_v101.py ; luego buscador.py --indexar y generar_corpus_js.py"""
import json, os, re
AQUI = os.path.dirname(os.path.abspath(__file__)); RAIZ = os.path.join(AQUI, '..', '..')
SRC = os.path.join(RAIZ, 'corpus', 'v100'); DST = os.path.join(RAIZ, 'corpus', 'v101')
os.makedirs(DST, exist_ok=True)
def fix(l, t):
    t = t.replace('figura rediseñada, ', '').replace('redrawn figure, ', '')
    t = t.replace('contenido clínico tomado de la figura original aportada por el autor; la referencia original no está verificada', 'figura del autor; la referencia original no está verificada')
    t = t.replace('clinical content taken from the original figure supplied by the author; the original reference is not verified', 'figure by the author; the original reference is not verified')
    if l == 'es':
        t = t.replace('FMI*', 'IMG*').replace('el FMI es muy alto', 'el IMG es muy alto').replace('LMI bajo*', 'IMM bajo*').replace('(TBWL)', '(PTP)')
        t = t.replace('BPD/DS: valor no legible en la imagen original (por confirmar; no inventarlo).', 'BPD/DS 35–45 %+.')
        t = t.replace('*FMI = índice de masa grasa', '*IMG = índice de masa grasa').replace('*LMI = índice de masa magra', '*IMM = índice de masa magra').replace('TBWL = pérdida total de peso corporal', 'PTP = pérdida total de peso corporal')
    else:
        t = t.replace('BPD/DS: value not legible in the source image (to be confirmed; do not invent it).', 'BPD/DS 35–45%+.')
    return t
for lang in ('es', 'en'):
    n = 0
    for nom in ('corpus', 'paginas'):
        out = []
        for ln in open(os.path.join(SRC, '%s_%s.jsonl' % (nom, lang)), encoding='utf-8'):
            c = json.loads(ln)
            if nom == 'corpus':
                c['libro'] = 'v101'; c['id'] = c['id'].replace('-v100-', '-v101-')
                if c['id'].endswith('figura-1-14'): c['texto'] = fix(lang, c['texto']); n += 1
            elif c['pdf_pag'] == 45: c['texto'] = fix(lang, c['texto']); n += 1
            out.append(c)
        with open(os.path.join(DST, '%s_%s.jsonl' % (nom, lang)), 'w', encoding='utf-8') as fh:
            for c in out: fh.write(json.dumps(c, ensure_ascii=False) + '\n')
    print(lang, 'figura actualizada en', n, 'registros')
