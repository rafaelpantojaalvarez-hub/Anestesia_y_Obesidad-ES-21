"""Parche (14-dic-2026, pedido del autor): registro de ensayo SIEMPRE activado y
regla del chat «responder siempre» (libro primero; si no lo cubre, Claude/PubMed).

Uso: python3 -I patch_ensayo_reglas.py entrada.html salida.html
"""
import sys

src, dst = sys.argv[1], sys.argv[2]
s = open(src, encoding='utf-8').read()

CAMBIOS = [
    # 1) registro de ensayo visible siempre (antes: oculto en la «versión definitiva»)
    ("function ensSync() { $('censayo').hidden = true; }   // versión definitiva: registro de ensayo desactivado",
     "function ensSync() { $('censayo').hidden = false; }   // registro de ensayo SIEMPRE activado (autor, 14-dic-2026)"),
    ("$('censayo').hidden = true;\n", "$('censayo').hidden = false;\n"),
    ("ENS_VER = 'ensayo 2.0 · libro v78 · firmas 2026-12-05'",
     "ENS_VER = 'ensayo 2.1 · libro v87 · 2026-12-14'"),
    ("e_p: ['Para las dos semanas de prueba. Guarda", "e_p: ['Registro de casos de la calculadora. Guarda"),
    ("'For the two-week trial. Saves", "'Calculator case log. Saves"),
    # 2) el chat responde siempre
    ("Si no la cubren, dilo: «El libro (v87) no cubre este punto». No inventes citas, capítulos ni páginas.\\n",
     "Si no la cubren, dilo: «El libro (v87) no cubre este punto». No inventes citas, capítulos ni páginas. "
     "Después sigue SIEMPRE con la regla 2b: toda pregunta se responde; nunca te quedes solo en que el libro no la cubre.\\n"),
]
for a, b in CAMBIOS:
    n = s.count(a)
    if n != 1:
        sys.exit('No se encontró exactamente una vez (%d): %r' % (n, a[:70]))
    s = s.replace(a, b)
open(dst, 'w', encoding='utf-8').write(s)
print('ok', dst)
