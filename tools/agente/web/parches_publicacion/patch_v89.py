"""Etiqueta la app como libro v89 (14-dic-2026): v88 + Anexo IA A2.17 (monitor multiparámetro y máquina de anestesia; analizador
tipo «monitor», patch_monitor.py).
Cambia cada «v88» visible o de cita por «v89» (no toca cadenas base64: exige límite de palabra
a la izquierda). Los archivos de datos (corpus_v79.js, criterios_imagen.js, criterios_ampliados.js)
se regeneran aparte desde corpus/v89 y los .py de tools/agente/web.
Uso: python3 -I patch_v89.py entrada.html salida.html"""
import re, sys

src, dst = sys.argv[1], sys.argv[2]
h = open(src, encoding='utf-8').read()
pat = re.compile(r'(?<![A-Za-z0-9+/])v88\b')
n = len(pat.findall(h))
if n < 20:
    raise SystemExit('se esperaban más de 20 «v88», hay %d' % n)
h = pat.sub('v89', h)
# fuente del informe del monitor: ahora cita el libro (A2.17)
for a, b in (("'author\\u2019s monitoring rules (14-Dec-2026); ", "'Book v89, Annex A2.17, pp. 313\\u2013316 (table A2.29, author\\u2019s monitoring rules); "),
             ("'reglas de monitoría del autor (14-dic-2026); ", "'Libro v89, Anexo A2.17, págs. 315–318 (tabla A2.29, reglas de monitoría del autor); ")):
    if h.count(a) != 1:
        raise SystemExit('fuente del monitor no encontrada: ' + a)
    h = h.replace(a, b)
# el comentario del ajuste de corpus v80 sigue siendo válido; solo se actualiza la etiqueta
open(dst, 'w', encoding='utf-8').write(h)
print('reemplazos v88 -> v89:', n)
