"""Libro v92 (15-dic-2026): correcciones de dosis de la revisión. Etiqueta v91 -> v92 y ajustes de DATA
(lidocaína en perfusión ≤1,5 mg/kg/h; magnesio solo peso ideal; huecos de peso en enoxaparina del embarazo).
Los archivos corpus_v79.js, anexo_a1.js, criterios_*.js se regeneran aparte. Uso: python3 -I patch_v92_dosis.py in.html out.html"""
import re, sys
h = open(sys.argv[1], encoding='utf-8').read()
h, n = re.subn(r'(?<![A-Za-z0-9+/])v91\b', 'v92', h)
if n < 10: raise SystemExit('pocos v91: %d' % n)
REP = [
 ('{"tipo": "infusion", "min": 1.5, "max": 2, "unidad": "mg/kg/h"}', '{"tipo": "infusion", "valor": 1.5, "unidad": "mg/kg/h", "nota": "máximo; no más de 24 h"}'),
 ('"peso": ["ideal", "total*"]', '"peso": ["ideal"]'),
 ('"peso_min": 50, "peso_max": 90}', '"peso_min": 50, "peso_max": 90.99}'),
 ('"peso_min": 91, "peso_max": 130}', '"peso_min": 91, "peso_max": 130.99}'),
]
for a, b in REP:
    if h.count(a) != 1: raise SystemExit('no único: ' + a)
    h = h.replace(a, b)
open(sys.argv[2], 'w', encoding='utf-8').write(h)
print('v91->v92:', n, 'reemplazos DATA:', len(REP))
