# -*- coding: utf-8 -*-
"""Analizador de imágenes v3 (autor, 14-dic-2026): ECG y ecografía abdominal como tipos nuevos, códigos ampliados de RX
(neumotórax a tensión, cardiomegalia, mediastino/aorta, masas) y POCUS, criterios ampliados por tipo (criterios_ampliados.js),
láminas de referencia sintéticas de ECG (ref/ecg_*.png) enviadas junto a la imagen, comprobación por reglas del ECG
(calculada por la app) y arreglo de tipo_detectado en modo automático (antes solo listaba 8 tipos).
Uso: python3 -I patch_analizador_v3.py index_entrada.html index_salida.html"""
import sys
src, dst = sys.argv[1], sys.argv[2]
s = open(src, encoding='utf-8').read()

def rep(old, new, n=1):
    global s
    c = s.count(old)
    assert c == n, (c, old[:90])
    s = s.replace(old, new)

# 1) cargar criterios ampliados
rep('<script src="criterios_imagen.js"></script>', '<script src="criterios_imagen.js"></script>\n<script src="criterios_ampliados.js"></script>')

# 2) tipos nuevos
rep("aplica el enfoque correspondiente.'],", "aplica el enfoque correspondiente. También electrocardiograma (tira de ritmo o 12 derivaciones) y ecografía abdominal (hígado, vías biliares, páncreas, aorta, VCI, riñones, bazo, vejiga).'],")
rep("  ['doc', 'Documento o resultado clínico', 'Clinical document or result', 'Documento clínico (laboratorio, ECG, informe,",
    "  ['ecg', 'Electrocardiograma (ECG)', 'Electrocardiogram (ECG)', 'Electrocardiograma (foto o captura de una tira de ritmo o de 12 derivaciones). Lee con el método sistemático (calibración, frecuencia contada, regularidad R-R, ondas P y su relación con el QRS, PR, QRS, eje en DI y aVF, morfología en V1 y V6) y rellena el objeto ecg. Identifica ritmo sinusal, taquicardia sinusal, fibrilación y flutter auricular, TSV, taquicardia de QRS ancho, extrasístoles, BAV de 1.er grado, Mobitz I, Mobitz II, 2:1, avanzado y completo (3.er grado), BRIHH, BRDHH, hemibloqueos anterior y posterior, bloqueo bifascicular y ritmo de marcapasos. Si solo hay una derivación, no diagnostiques bloqueos de rama ni eje.'],\n"
    "  ['abdomen', 'Ecografía abdominal', 'Abdominal ultrasound', 'Ecografía de abdomen: hígado (esteatosis), vesícula y vías biliares (litiasis, colecistitis, dilatación), páncreas, vena cava inferior, aorta abdominal (aneurisma, disección), riñones (hidronefrosis, litiasis, quistes), bazo (esplenomegalia), vejiga (retención) y líquido libre. Identifica órgano y plano, tamaño, ecogenicidad comparada, contenido y sombra acústica.'],\n"
    "  ['doc', 'Documento o resultado clínico', 'Clinical document or result', 'Documento clínico (laboratorio, informe escrito de ECG,")

# 3) códigos
rep("  doc: ['documento'],",
    "  ecg: ['ritmo_sinusal_normal', 'taquicardia_sinusal', 'bradicardia_sinusal', 'fibrilacion_auricular', 'flutter_auricular', 'taquicardia_supraventricular_reentrada', 'taquicardia_auricular_focal_o_multifocal', 'extrasistoles_supraventriculares', 'extrasistoles_ventriculares', 'taquicardia_QRS_ancho_sospecha_TV', 'BAV_1er_grado', 'BAV_2o_Mobitz_I', 'BAV_2o_Mobitz_II', 'BAV_2_1', 'BAV_avanzado_alto_grado', 'BAV_3er_grado_completo', 'BRIHH', 'BRDHH', 'BRDHH_incompleto', 'hemibloqueo_anterior_izquierdo', 'hemibloqueo_posterior_izquierdo', 'bloqueo_bifascicular', 'ritmo_marcapasos', 'sospecha_isquemia_ST', 'artefacto', 'otro'],\n"
    "  abdomen: ['abdomen_sin_hallazgos', 'esteatosis_hepatica', 'colelitiasis', 'barro_biliar', 'colecistitis_aguda_sospecha', 'via_biliar_dilatada', 'pancreas_alterado_o_no_visible', 'aneurisma_aorta_abdominal', 'diseccion_aortica_sospecha', 'vci_pletorica', 'vci_colapsada', 'hidronefrosis', 'litiasis_renal', 'quiste_o_masa_renal', 'esplenomegalia', 'liquido_libre_ascitis', 'retencion_urinaria', 'otro'],\n"
    "  doc: ['documento'],")
rep("'derrame_pleural', 'patron_mixto_coexistencia', 'neumotorax_probable', 'otro'],",
    "'derrame_pleural', 'patron_mixto_coexistencia', 'neumotorax_probable', 'neumotorax_a_tension_sospecha', 'cardiomegalia', 'mediastino_ensanchado_sospecha_aortica', 'masa_o_nodulo_pulmonar', 'tubo_o_cateter_mal_posicionado', 'otro'],")
rep("'derrame_pleural', 'neumotorax_probable', 'excursion_diafragmatica_normal',",
    "'derrame_pleural', 'neumotorax_probable', 'neumotorax_punto_pulmonar', 'sindrome_intersticial_difuso', 'excursion_diafragmatica_normal',")

# 4) criterios ampliados por tipo + láminas + esquema ecg
rep("function aimgModa(arr)",
    "function amplTxt(tp, L) {\n"
    "  var C = window.CRITERIOS_AMPL && window.CRITERIOS_AMPL[L]; if (!C) return '';\n"
    "  var ks = tp === 'auto' ? Object.keys(C).filter(function (k) { return k !== 'comun'; }) : (C[tp] ? [tp] : []);\n"
    "  return C.comun + '\\n' + ks.map(function (k) { return C[k]; }).join('\\n') + '\\n\\n';\n"
    "}\n"
    "var REF_ECG = ['ref/ecg_ritmos.png', 'ref/ecg_bloqueos_av.png', 'ref/ecg_ramas.png'], REF_ECG_B = null;\n"
    "async function refEcg() {\n"
    "  if (REF_ECG_B) return REF_ECG_B;\n"
    "  try { REF_ECG_B = await Promise.all(REF_ECG.map(function (u) { return fetch(u).then(function (r) { if (!r.ok) throw 0; return r.blob(); }); })); } catch (e) { REF_ECG_B = []; }\n"
    "  return REF_ECG_B;\n"
    "}\n"
    "var ECG_ESQ = ',\"ecg\":{\"derivaciones\":\"tira_unica|12_derivaciones\",\"cuadricula_visible\":true,\"fc_lpm\":null,\"rr\":\"regular|regularmente_irregular|irregularmente_irregular\",\"p\":\"sinusales|ausentes_ondas_f|ondas_F_flutter|retrogradas_o_no_visibles|otra_morfologia\",\"relacion_p_qrs\":\"1:1|algunas_P_bloqueadas|2:1|disociadas_mas_P_que_QRS\",\"pr_ms\":null,\"pr_patron\":\"constante|progresivo_hasta_bloqueo|variable_sin_relacion|no_aplica\",\"qrs_ms\":null,\"v1\":\"rS|QS|rsR_prima|R_dominante|no_visible\",\"v6_DI\":\"R_ancha_con_muesca_sin_q|S_ancha_empastada|normal|no_visible\",\"eje\":\"normal|izquierdo|izquierdo_menor_-45|derecho|indeterminado\"}';\n"
    "function aimgModa(arr)")
rep("Eres un anestesiólogo experto en ecografía perioperatoria y vía aérea del paciente obeso,",
    "Eres un anestesiólogo experto en ecografía perioperatoria, vía aérea, electrocardiografía, radiografía de tórax y ecografía abdominal del paciente obeso,")
rep("'Se adjunta(n) ' + n + ' imagen(es). Tipo indicado",
    "'Se adjunta(n) ' + n + ' imagen(es) del paciente' + (nRef ? ' y DESPUÉS ' + nRef + ' lámina(s) de referencia SINTÉTICA(S) rotuladas «NO ES EL PACIENTE»: analiza solo las primeras ' + n + '; usa las láminas solo para comparar patrones' : '') + '. Tipo indicado")
rep("function aimgPrompt(tp, texto, n, k, refs) {", "function aimgPrompt(tp, texto, n, k, refs, nRef) {")
rep("(window.CRITERIOS_IMG ? window.CRITERIOS_IMG[L] + '\\n\\n' : '') + CRIT_EXTRA[L] + '\\n\\n' + (refs || '') +",
    "(window.CRITERIOS_IMG ? window.CRITERIOS_IMG[L] + '\\n\\n' : '') + CRIT_EXTRA[L] + '\\n\\n' + amplTxt(tp, L) + (refs || '') +")
rep("'{\"tipo_detectado\":\"via|usva|antro|pulmon|neuro|corazon|doc|otro\",",
    "'{\"tipo_detectado\":\"' + Object.keys(AIMG_COD).join('|') + '\",")
rep("\"vistas_sugeridas\":[\"...\"],\"respuesta_pregunta\":\"\"}';",
    "\"vistas_sugeridas\":[\"...\"],\"respuesta_pregunta\":\"\"' + (tp === 'ecg' || tp === 'auto' ? ECG_ESQ + '}\\nEl objeto ecg es OBLIGATORIO si la imagen es un ECG (si no lo es, pon \"ecg\":null). Rellénalo con lo que lees, no con el diagnóstico que esperas; fc_lpm contada con cuadros; ms solo si la cuadrícula es visible.' : '}');")

# 5) láminas en las lecturas
rep("  var imgs = IM.map(function (a) { return a.blob; }), sig = ctl.signal;\n  var refs = await casosRef(TP);",
    "  var imgs = IM.map(function (a) { return a.blob; }), sig = ctl.signal;\n  var refs = await casosRef(TP), nRef = 0;\n"
    "  if (TP === 'ecg') { var lam = await refEcg(), lim = LIMI || {}, cab = Math.max(0, (lim.maxCount || 4) - imgs.length), byt = imgs.reduce(function (a, x) { return a + (x.size || 0); }, 0);\n"
    "    lam = lam.slice(0, cab).filter(function (x) { if (lim.maxInputBytes && byt + x.size > lim.maxInputBytes) return false; byt += x.size; return true; });\n"
    "    if (lam.length) { imgs = imgs.concat(lam); nRef = lam.length; } }")
rep("SAMPLE.json(aimgPrompt(TP, texto, IM.length, k, refs),", "SAMPLE.json(aimgPrompt(TP, texto, IM.length, k, refs, nRef),")

# 6) comprobación por reglas del ECG
rep("// ---- Memoria de imágenes en la conversación",
    "function ecgReglas(e) {\n"
    "  // Reglas determinísticas sobre lo que la IA LEYÓ (no sobre la imagen): códigos compatibles con los criterios ESC/AHA.\n"
    "  if (!e || typeof e !== 'object') return null;\n"
    "  var c = [], n = function (x) { x = Number(x); return isFinite(x) && x > 0 ? x : null; }, fc = n(e.fc_lpm), pr = n(e.pr_ms), qrs = n(e.qrs_ms), rel = String(e.relacion_p_qrs || ''), pp = String(e.pr_patron || ''), p = String(e.p || ''), rr = String(e.rr || ''), uno = e.derivaciones === 'tira_unica';\n"
    "  if (rel === 'disociadas_mas_P_que_QRS' || (pp === 'variable_sin_relacion' && rr === 'regular' && fc && fc < 60)) c.push('BAV_3er_grado_completo');\n"
    "  else if (rel === '2:1') c.push('BAV_2_1');\n"
    "  else if (rel === 'algunas_P_bloqueadas') c.push(pp === 'progresivo_hasta_bloqueo' ? 'BAV_2o_Mobitz_I' : pp === 'constante' ? 'BAV_2o_Mobitz_II' : 'BAV_avanzado_alto_grado');\n"
    "  else if (pp === 'progresivo_hasta_bloqueo') c.push('BAV_2o_Mobitz_I');\n"
    "  if (rr === 'irregularmente_irregular' && /ausentes/.test(p)) c.push('fibrilacion_auricular');\n"
    "  if (/flutter/.test(p)) c.push('flutter_auricular');\n"
    "  if (fc && fc > 100 && rr === 'regular' && qrs && qrs >= 120 && !/sinusales/.test(p)) c.push('taquicardia_QRS_ancho_sospecha_TV');\n"
    "  if (fc && fc >= 150 && rr === 'regular' && (!qrs || qrs < 120) && /retrogradas/.test(p)) c.push('taquicardia_supraventricular_reentrada');\n"
    "  if (/sinusales/.test(p) && rel === '1:1') { if (pr && pr > 200) c.push('BAV_1er_grado'); if (fc && fc > 100) c.push('taquicardia_sinusal'); else if (fc && fc < 60) c.push('bradicardia_sinusal'); }\n"
    "  if (!uno && qrs && qrs >= 120) { if (/QS|rS/.test(e.v1) && /R_ancha/.test(e.v6_DI)) c.push('BRIHH'); else if (/rsR/.test(e.v1) && /S_ancha/.test(e.v6_DI)) c.push(e.eje === 'izquierdo_menor_-45' ? 'bloqueo_bifascicular' : 'BRDHH'); }\n"
    "  if (!uno && qrs && qrs >= 110 && qrs < 120 && /rsR/.test(e.v1)) c.push('BRDHH_incompleto');\n"
    "  if (!uno && (!qrs || qrs < 120) && e.eje === 'izquierdo_menor_-45') c.push('hemibloqueo_anterior_izquierdo');\n"
    "  if (!uno && (!qrs || qrs < 120) && e.eje === 'derecho') c.push('hemibloqueo_posterior_izquierdo');\n"
    "  if (!c.length && /sinusales/.test(p) && rel === '1:1' && fc && fc >= 60 && fc <= 100 && (!pr || pr <= 200) && (!qrs || qrs < 120)) c.push('ritmo_sinusal_normal');\n"
    "  return { cods: c, uno: uno, sinGrid: e.cuadricula_visible === false, fc: fc, pr: pr, qrs: qrs };\n"
    "}\n"
    "// ---- Memoria de imágenes en la conversación")
rep("  var otras = rt.filter(function (r) { return String(r.codigo || 'otro') !== mo.v; }).map(function (r) { return String(r.diagnostico || r.codigo); });",
    "  var otras = rt.filter(function (r) { return String(r.codigo || 'otro') !== mo.v; }).map(function (r) { return String(r.diagnostico || r.codigo); });\n"
    "  var ER = tipo === 'ecg' ? ecgReglas(R.ecg) : null, erTxt = '';\n"
    "  if (ER) {\n"
    "    var esp = { BRIHH: 1, BRDHH: 1, BRDHH_incompleto: 1, hemibloqueo_anterior_izquierdo: 1, hemibloqueo_posterior_izquierdo: 1, bloqueo_bifascicular: 1 };\n"
    "    var dat = (ER.fc ? 'FC ' + ER.fc + ' lpm' : '') + (ER.pr ? ' · PR ' + ER.pr + ' ms' : '') + (ER.qrs ? ' · QRS ' + ER.qrs + ' ms' : '');\n"
    "    var acuerdo = !ER.cods.length || ER.cods.indexOf(mo.v) >= 0 || mo.v === 'otro' || mo.v === 'artefacto';\n"
    "    erTxt = (L === 'en' ? 'Rule check (computed by the app from the readings' : 'Comprobación por criterios (calculada por la app con lo leído') + (dat ? ': ' + dat : '') + '): ' + (ER.cods.length ? ER.cods.join(', ') : (L === 'en' ? 'no rule met' : 'ningún criterio cumplido')) +\n"
    "      (acuerdo ? (L === 'en' ? ' — consistent.' : ' — coherente.') : (L === 'en' ? ' — ⚠ does NOT match the AI diagnosis: review the tracing.' : ' — ⚠ NO coincide con el diagnóstico de la IA: revise el trazado.'));\n"
    "    if (ER.uno && esp[mo.v]) erTxt += L === 'en' ? ' ⚠ Single lead: bundle-branch/fascicular blocks need 12 leads.' : ' ⚠ Una sola derivación: los bloqueos de rama o fasciculares requieren 12 derivaciones.';\n"
    "    if (ER.sinGrid) erTxt += L === 'en' ? ' Grid not visible: intervals are approximate.' : ' Cuadrícula no visible: intervalos aproximados.';\n"
    "    if (!acuerdo || (ER.uno && esp[mo.v])) nivel = nivel === 'alta' ? 'moderada' : 'baja';\n"
    "  }")
rep("  o.push('**' + X.conf + ': ' + X.nivel[nivel] + '**'",
    "  if (erTxt) o.push('**' + (L === 'en' ? 'ECG criteria' : 'Criterios ECG') + ':** ' + erTxt);\n  o.push('**' + X.conf + ': ' + X.nivel[nivel] + '**'")

# 7) botones de acceso rápido
rep("var ACI_T = ['corazon', 'pulmon', 'rx', 'antro', 'usva', 'via', 'neuro', 'vasc', 'fast', 'vexus', 'auto'];",
    "var ACI_T = ['ecg', 'rx', 'corazon', 'pulmon', 'abdomen', 'antro', 'usva', 'via', 'neuro', 'vasc', 'fast', 'vexus', 'auto'];")
rep("q: '📷 ¿Quieres que analice una imagen (de ultrasonido o un POCUS en específico)?'", "q: '📷 ¿Quieres que analice una imagen (ECG, radiografía, ecografía o un POCUS en específico)?'")
rep("q: '📷 Do you want me to analyze an image (an ultrasound or a specific POCUS)?'", "q: '📷 Do you want me to analyze an image (ECG, X-ray, ultrasound or a specific POCUS)?'")

# 8) camino de respaldo (chat) también con criterios ampliados
rep("instrImg(TP, texto, IM.length) + (window.CRITERIOS_IMG ? '\\n\\n' + window.CRITERIOS_IMG[S.IDIOMA === 'en' ? 'en' : 'es'] : '')",
    "instrImg(TP, texto, IM.length) + (window.CRITERIOS_IMG ? '\\n\\n' + window.CRITERIOS_IMG[S.IDIOMA === 'en' ? 'en' : 'es'] : '') + '\\n\\n' + amplTxt(TP, S.IDIOMA === 'en' ? 'en' : 'es')")

open(dst, 'w', encoding='utf-8').write(s)
print('ok', len(s))
