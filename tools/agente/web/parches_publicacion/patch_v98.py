# -*- coding: utf-8 -*-
"""Libro v98 (17-dic-2026): Anexo IA A2.20 «Más casos reales de monitoría del autor» (monitor Philips normal, Dräger espontáneo
al despertar, Dräger VC-CMV y Masimo PSi 64). Cambios en la app:
 - etiquetas v97 -> v98;
 - tipo de imagen «monitor»: se adjuntan DOS láminas reales rotuladas «NO ES EL PACIENTE» (ref/ref_monitor.jpg REF-1..4 y
   ref/ref_monitor2.jpg REF-5..8; criterios REF-5..8 en criterios_ampliados.js, sección monitor);
 - las 4 imágenes de la ventana «Monitoría de quirófano» citan ahora el Anexo A2.20 (figs. A2.29–A2.32).
Uso: python3 -I patch_v98.py in.html out.html"""
import re, sys
h = open(sys.argv[1], encoding='utf-8').read()
h, n = re.subn(r'(?<![A-Za-z0-9+/])v97\b', 'v98', h)
if n < 10: raise SystemExit('pocos v97: %d' % n)

def rep(a, b):
    global h
    if h.count(a) != 1: raise SystemExit('ancla no única (%d): %s' % (h.count(a), a[:70]))
    h = h.replace(a, b)

rep("TP === 'monitor' ? await refGen(['ref/ref_monitor.jpg'])", "TP === 'monitor' ? await refGen(['ref/ref_monitor.jpg', 'ref/ref_monitor2.jpg'])")
for idv, fig in (('monitoria-monitor-normal', '29'), ('monitoria-maq-espontanea', '30'), ('monitoria-maq-vc', '31'), ('monitoria-masimo-despertar', '32')):
    i = h.index("id: '%s'" % idv); j = h.index('\n', i)
    ln = h[i:j]
    nl = ln.replace("r: ['Caso del autor, 16-dic-2026', \"Author's case, 16 Dec 2026\"]", "r: ['Anexo A2.20 · Fig. A2.%s', 'Annex A2.20 · Fig. A2.%s']" % (fig, fig))
    if nl == ln: raise SystemExit('r no encontrado: ' + idv)
    h = h[:i] + nl + h[j:]
open(sys.argv[2], 'w', encoding='utf-8').write(h)
print('ok v97->v98: %d etiquetas' % n)
