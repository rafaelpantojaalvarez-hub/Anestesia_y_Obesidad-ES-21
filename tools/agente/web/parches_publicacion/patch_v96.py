# -*- coding: utf-8 -*-
"""Libro v96 (16-dic-2026): Anexo IA A2.18 «Casos reales de referencia del autor» (5 fotos y 1 video de monitoría
de quirófano y excursión diafragmática). Cambios en la app:
 - etiquetas v95 -> v96;
 - láminas de referencia REALES del autor (ref/ref_monitor.jpg y ref/ref_diafragma.jpg, rotuladas «NO ES EL PACIENTE»):
   se adjuntan a la imagen del paciente en el tipo «monitor» y en «pulmón» si el texto habla de diafragma/excursión
   (misma lógica que las láminas sintéticas de ECG; respeta LIMI.maxCount y maxInputBytes);
 - criterios (criterios_ampliados.js): casos A2.21–A2.26 y tabla A2.30 en las secciones monitor y pulmón;
 - video nuevo «monitoria-hipotension» (categoría «Monitoría de quirófano») en el panel de videos.
Uso: python3 -I patch_v96.py in.html out.html"""
import re, sys
h = open(sys.argv[1], encoding='utf-8').read()
h, n = re.subn(r'(?<![A-Za-z0-9+/])v95\b', 'v96', h)
if n < 10: raise SystemExit('pocos v95: %d' % n)

def rep(a, b):
    global h
    if h.count(a) != 1: raise SystemExit('ancla no única (%d): %s' % (h.count(a), a[:70]))
    h = h.replace(a, b)

# 1) láminas de referencia genéricas
rep("async function refEcg() {",
    "var REF_GEN_C = {};\n"
    "async function refGen(us) {\n"
    "  var k = us.join('|'); if (REF_GEN_C[k]) return REF_GEN_C[k];\n"
    "  try { REF_GEN_C[k] = await Promise.all(us.map(function (u) { return fetch(u).then(function (r) { if (!r.ok) throw 0; return r.blob(); }); })); } catch (e) { REF_GEN_C[k] = []; }\n"
    "  return REF_GEN_C[k];\n"
    "}\n"
    "async function refEcg() {")
rep("  if (TP === 'ecg') { var lam = await refEcg(), lim = LIMI || {},",
    "  var lam0 = TP === 'ecg' ? await refEcg() : TP === 'monitor' ? await refGen(['ref/ref_monitor.jpg']) : (TP === 'pulmon' && /diafragm|excursi|diaphragm/i.test(String(texto || ''))) ? await refGen(['ref/ref_diafragma.jpg']) : null;\n"
    "  if (lam0) { var lam = lam0, lim = LIMI || {},")
rep("lámina(s) de referencia SINTÉTICA(S) rotuladas «NO ES EL PACIENTE»",
    "lámina(s) de referencia (esquemas sintéticos o casos reales del autor) rotuladas «NO ES EL PACIENTE»")

# 2) video nuevo y categoría
rep(" { id: 'bloqueo', es: 'Bloqueo paragástrico',",
    " { id: 'monitoria', es: 'Monitoría de quirófano', en: 'OR monitoring', k: /monitor[ií]a|monitoring|monitor multi|xmac|\\bcam baja|low mac|\\bpsi\\b|\\bbis\\b|masimo|sedline|dr[aä]ger|intellivue|philips/i },\n"
    " { id: 'bloqueo', es: 'Bloqueo paragástrico',")
rep(" { id: 'bloqueo-paragastrico', c: 'bloqueo',",
    " { id: 'monitoria-hipotension', c: 'monitoria', f: 'v_monitoria_hipotension', es: 'Monitoría en quirófano: hipotensión en el monitor, xMAC bajo en la máquina y PSI 52 en el Masimo', en: 'OR monitoring: hypotension on the monitor, low xMAC on the machine and PSI 52 on the Masimo', r: ['Anexo A2.18 · Fig. A2.26', 'Annex A2.18 · Fig. A2.26'] },\n"
    " { id: 'bloqueo-paragastrico', c: 'bloqueo',")
open(sys.argv[2], 'w', encoding='utf-8').write(h)
print('ok v95->v96: %d etiquetas' % n)
