# -*- coding: utf-8 -*-
"""Compara numéricamente las tablas ES y EN (misma tabla, mismos números). Uso: python3 -I comparar.py > comparacion.md"""
import json, re, collections
es = {t['tabla']: t for t in json.load(open('tablas_es.json', encoding='utf-8'))}
en = {t['tabla']: t for t in json.load(open('tablas_en.json', encoding='utf-8'))}
NUM = re.compile(r'\d+(?:[.,]\d+)*')
def nums(text):
    out = []
    for m in NUM.findall(text):
        # miles (9.270 / 9,270) -> 9270 ; decimales (0,25 / 0.25) -> 0.25
        if re.fullmatch(r'\d{1,3}([.,]\d{3})+', m): m = re.sub(r'[.,]', '', m)
        else: m = m.replace(',', '.')
        out.append(m)
    return out
def rowtext(r): return ' | '.join(r)
lines = ['# Comparación numérica ES/EN de las tablas de dosis (v78)', '',
         'Misma tabla en los dos libros: los números deben coincidir. Esta comprobación es automática y NO sustituye la revisión clínica.', '']
tot_ok = tot_bad = 0
for tid in sorted(set(es) | set(en), key=lambda x: [int(p) for p in x.split('.')]):
    a, b = es.get(tid), en.get(tid)
    if not a or not b:
        lines.append('- **%s**: solo en %s' % (tid, 'ES' if a else 'EN')); tot_bad += 1; continue
    na = collections.Counter(sum((nums(rowtext(r)) for r in [a['cabecera']] + a['filas']), []))
    nb = collections.Counter(sum((nums(rowtext(r)) for r in [b['cabecera']] + b['filas']), []))
    dif_a = na - nb; dif_b = nb - na
    estado = 'OK' if not dif_a and not dif_b else 'REVISAR'
    if estado == 'OK': tot_ok += 1
    else: tot_bad += 1
    lines.append('- **%s** (ES %d filas, EN %d filas, págs ES %s / EN %s): %s%s' % (tid, len(a['filas']), len(b['filas']), a['pdf_pags'], b['pdf_pags'], estado,
                 '' if estado == 'OK' else ' — sólo en ES: %s; sólo en EN: %s' % (dict(dif_a) or '–', dict(dif_b) or '–')))
lines += ['', 'Resumen: %d tablas coinciden en todos sus números; %d requieren revisión.' % (tot_ok, tot_bad)]
print('\n'.join(lines))
