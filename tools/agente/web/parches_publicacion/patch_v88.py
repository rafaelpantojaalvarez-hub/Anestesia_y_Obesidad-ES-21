"""Etiqueta la app como libro v88 (14-dic-2026): v87 + Anexo IA A2.13–A2.16 (criterios del analizador
de imágenes v3: ECG, radiografía de tórax ampliada, POCUS ampliado y ecografía abdominal).
Cambia cada «v87» visible o de cita por «v88» (no toca cadenas base64: exige límite de palabra
a la izquierda). Los archivos de datos (corpus_v79.js, criterios_imagen.js, criterios_ampliados.js)
se regeneran aparte desde corpus/v88 y los .py de tools/agente/web.
Uso: python3 -I patch_v88.py entrada.html salida.html"""
import re, sys

src, dst = sys.argv[1], sys.argv[2]
h = open(src, encoding='utf-8').read()
pat = re.compile(r'(?<![A-Za-z0-9+/])v87\b')
n = len(pat.findall(h))
if n < 20:
    raise SystemExit('se esperaban más de 20 «v87», hay %d' % n)
h = pat.sub('v88', h)
# el comentario del ajuste de corpus v80 sigue siendo válido; solo se actualiza la etiqueta
open(dst, 'w', encoding='utf-8').write(h)
print('reemplazos v87 -> v88:', n)
