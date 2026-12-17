# -*- coding: utf-8 -*-
"""Libro v97 (17-dic-2026): Anexo IA A2.19 «POCUS-VExUS: Doppler de la arteria renal con patrón normal» (1 foto y 3 videos
del autor). Cambios en la app:
 - etiquetas v96 -> v97;
 - ventana/categoría de videos «POCUS-VExUS» con 3 videos (ids vexus-sonda-renal-izquierda, vexus-renal-derecha, vexus-doppler-normal);
 - tipo de imagen «vexus»: lámina de referencia real del autor (ref/ref_vexus.jpg, rotulada «NO ES EL PACIENTE») adjunta a la imagen,
   códigos arteria_renal_normal / arteria_renal_alterada y criterios (criterios_ampliados.js, sección vexus).
Uso: python3 -I patch_v97.py in.html out.html"""
import re, sys
h = open(sys.argv[1], encoding='utf-8').read()
h, n = re.subn(r'(?<![A-Za-z0-9+/])v96\b', 'v97', h)
if n < 10: raise SystemExit('pocos v96: %d' % n)

def rep(a, b):
    global h
    if h.count(a) != 1: raise SystemExit('ancla no única (%d): %s' % (h.count(a), a[:70]))
    h = h.replace(a, b)

rep("(TP === 'pulmon' && /diafragm|excursi|diaphragm/i.test(String(texto || ''))) ? await refGen(['ref/ref_diafragma.jpg']) : null;",
    "(TP === 'pulmon' && /diafragm|excursi|diaphragm/i.test(String(texto || ''))) ? await refGen(['ref/ref_diafragma.jpg']) : TP === 'vexus' ? await refGen(['ref/ref_vexus.jpg']) : null;")
rep("'intrarrenal_normal', 'intrarrenal_leve', 'intrarrenal_grave', 'vexus_grado_0',",
    "'intrarrenal_normal', 'intrarrenal_leve', 'intrarrenal_grave', 'arteria_renal_normal', 'arteria_renal_alterada', 'vexus_grado_0',")
rep("Doppler venoso intrarrenal) y clasifica cada uno",
    "Doppler venoso intrarrenal; también el Doppler de la arteria renal, solo como patrón normal e IR, sin grado) y clasifica cada uno")
rep(" { id: 'monitoria', es: 'Monitoría de quirófano',",
    " { id: 'vexus', es: 'POCUS-VExUS', en: 'POCUS-VExUS', k: /vexus|doppler renal|arteria renal|renal artery|[ií]ndice de resistencia|resistive index|congesti[oó]n venosa|venous congestion/i },\n"
    " { id: 'monitoria', es: 'Monitoría de quirófano',")
rep(" { id: 'monitoria-hipotension', c: 'monitoria',",
    " { id: 'vexus-sonda-renal-izquierda', c: 'vexus', f: 'v_vexus_sonda_izq', es: 'Colocación de la sonda para la ecografía de la arteria renal izquierda', en: 'Probe placement for left renal artery ultrasound', r: ['Anexo A2.19 · Fig. A2.27', 'Annex A2.19 · Fig. A2.27'] },\n"
    " { id: 'vexus-renal-derecha', c: 'vexus', f: 'v_vexus_renal_der', es: 'Arteria renal derecha: ventana costofrénica derecha, línea axilar media', en: 'Right renal artery: right costophrenic window, mid-axillary line', r: ['Anexo A2.19 · Fig. A2.28', 'Annex A2.19 · Fig. A2.28'] },\n"
    " { id: 'vexus-doppler-normal', c: 'vexus', f: 'v_vexus_doppler_normal', es: 'Doppler color y Doppler pulsado de la arteria renal con patrón normal (protocolo VExUS)', en: 'Color and pulsed Doppler of the renal artery with a normal pattern (VExUS protocol)', r: ['Anexo A2.19 · Fig. A2.28', 'Annex A2.19 · Fig. A2.28'] },\n"
    " { id: 'monitoria-hipotension', c: 'monitoria',")
open(sys.argv[2], 'w', encoding='utf-8').write(h)
print('ok v96->v97: %d etiquetas' % n)
