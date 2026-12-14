"""Quita por completo el «Registro de ensayo» (tarjeta, preguntas, CSV) de la app.
Pedido del autor (14-dic-2026): la herramienta ya no está en ensayo; validada por 5
especialistas y autorizada. Uso: python3 -I patch_quitar_ensayo.py entrada.html salida.html
"""
import sys

s = open(sys.argv[1], encoding='utf-8').read()

def cortar(s, ini, fin, incluir_fin=False):
    a = s.find(ini)
    assert a >= 0, 'no encontrado: ' + ini[:40]
    b = s.find(fin, a)
    assert b > a, 'fin no encontrado: ' + fin[:40]
    if incluir_fin:
        b += len(fin)
    return s[:a] + s[b:]

# 1) tarjeta HTML del registro
s = cortar(s, '<div class="card noprint" id="censayo">', '\n\n<p class="pie" data-t="pie">')
# 2) textos ES/EN del registro
s = cortar(s, '  /* registro de ensayo */\n', '};\nvar LANG_KEY')
# 3) lógica JS del registro (guardar, CSV, descargas, mostrar siempre)
s = cortar(s, 'var ENS_KEY', '/* v87: citas de la calculadora')
for k in ('censayo', 'ENS_KEY', 'e_save', 'Registro de ensayo', 'Trial log'):
    assert k not in s, k
open(sys.argv[2], 'w', encoding='utf-8').write(s)
print('ok', len(s))
