# -*- coding: utf-8 -*-
"""Analizador de MONITORES (autor, 14-dic-2026): tipo de imagen nuevo «Monitor multiparámetro / máquina de anestesia».
La IA lee los valores y ondas (objeto "monitor" del JSON, mediana de las 3 lecturas) y la APP aplica las reglas de acción
del autor (puntos 1–16 de su pedido) con esos valores: hipotensión según profundidad (BIS/PSI), hipertensión, bradicardia
con hipotensión, desaturación (revisar del paciente a la máquina), capnografía anormal, presiones altas, hipercapnia,
artefacto de ECG, supresión, etc. Además: adjuntar VIDEOS (se extraen 3 fotogramas en el navegador).
Criterios de lectura: criterios_ampliados.py, sección «monitor».
Uso: python3 -I patch_monitor.py index_entrada.html index_salida.html"""
import sys
src, dst = sys.argv[1], sys.argv[2]
s = open(src, encoding='utf-8').read()


def rep(old, new, n=1):
    global s
    c = s.count(old)
    assert c == n, (c, old[:90])
    s = s.replace(old, new)


# 1) tipo nuevo
rep("  ['doc', 'Documento o resultado clínico', 'Clinical document or result', 'Documento clínico (laboratorio, informe escrito de ECG,",
    "  ['monitor', 'Monitor de signos vitales / máquina de anestesia', 'Vital-signs monitor / anesthesia machine', 'Foto, captura o fotogramas de video del monitor multiparámetro (ECG continuo, PA invasiva y no invasiva, SpO2 y pletismografía, respiración, capnografía, temperatura, BIS o SedLine/Masimo) o de la pantalla de la máquina de anestesia (presiones en vía aérea, PEEP, Vt, FR, FiO2/FeO2, halogenado Fi/Et y CAM, flujos, bucles). Lee cada canal por su rótulo, rellena el objeto monitor con los valores que se leen y prioriza las ACCIONES para estabilizar al paciente.'],\n"
    "  ['doc', 'Documento o resultado clínico', 'Clinical document or result', 'Documento clínico (laboratorio, informe escrito de ECG,")
rep("aplica el enfoque correspondiente. También electrocardiograma",
    "aplica el enfoque correspondiente. También monitor de signos vitales o pantalla de la máquina de anestesia, electrocardiograma")
rep("  doc: ['documento'],",
    "  monitor: ['estable_en_rangos', 'hipotension', 'hipertension', 'bradicardia', 'taquicardia', 'arritmia', 'artefacto_ecg', 'desaturacion', 'hipercapnia', 'capnografia_anormal', 'presion_via_aerea_alta', 'plano_superficial', 'plano_profundo_o_supresion', 'multiples_alteraciones', 'otro'],\n"
    "  doc: ['documento'],")

# 2) esquema JSON del monitor
rep("function aimgModa(arr)",
    "var MON_ESQ = ',\"monitor\":{\"fc\":null,\"ritmo\":\"sinusal|irregular|QRS_ancho_rapido|bradiarritmia|asistolia_o_FV_aparente|artefacto|no_visible\",\"ecg_artefacto\":false,\"pa_tipo\":\"invasiva|no_invasiva|ambas|no_visible\",\"pas\":null,\"pad\":null,\"pam\":null,\"spo2\":null,\"pleth\":\"normal|artefacto|plana_o_baja_perfusion|muesca_baja_o_ausente|muesca_alta|variacion_respiratoria|no_visible\",\"curva_arterial\":\"normal|muesca_baja_o_ausente|muesca_alta|sobreamortiguada|subamortiguada|variacion_respiratoria|no_visible\",\"pi\":null,\"etco2\":null,\"fico2\":null,\"capno\":\"normal|ausente_plana|aleta_tiburon|hendidura_curare|linea_base_elevada|ascenso_progresivo|caida_brusca|fuga_irregular|no_visible\",\"fr\":null,\"onda_resp_ausente\":false,\"vt_ml\":null,\"ppico\":null,\"pplat\":null,\"peep\":null,\"fio2\":null,\"feo2\":null,\"agente\":\"sevo|des|iso|ninguno|no_visible\",\"fi_agente\":null,\"et_agente\":null,\"cam\":null,\"bis\":null,\"psi\":null,\"sr\":null,\"eeg\":\"normal|supresion|isoelectrico|alta_frecuencia_o_emg|artefacto|no_visible\",\"temp\":null,\"neumoperitoneo\":\"si|no|desconocido\",\"pneumo_mmHg\":null}';\n"
    "function aimgModa(arr)")
rep("ms solo si la cuadrícula es visible.' : '}');",
    "ms solo si la cuadrícula es visible.' : '}') + (tp === 'monitor' || tp === 'auto' ? '\\nEl objeto monitor es OBLIGATORIO si la imagen es un monitor o una máquina de anestesia (si no lo es, \"monitor\":null). Números tal como se leen (FiO2 en %, temperatura en °C); null si no se lee con seguridad; NO inventes. En conducta escribe las acciones concretas por prioridad.' : '');")
rep("\"vistas_sugeridas\":[\"...\"],\"respuesta_pregunta\":\"\"' + (tp === 'ecg' || tp === 'auto' ? ECG_ESQ",
    "\"vistas_sugeridas\":[\"...\"],\"respuesta_pregunta\":\"\"' + (tp === 'monitor' || tp === 'auto' ? MON_ESQ : '') + (tp === 'ecg' || tp === 'auto' ? ECG_ESQ")
rep("Eres un anestesiólogo experto en ecografía perioperatoria, vía aérea, electrocardiografía,",
    "Eres un anestesiólogo experto en monitoría intraoperatoria (monitor multiparámetro, máquina de anestesia, BIS/SedLine), ecografía perioperatoria, vía aérea, electrocardiografía,")
# fotogramas de video
rep("'. Tipo indicado por el usuario: ' + (TIPOS.filter(function (x) { return x[0] === tp; })[0] || TIPOS[0])[1] + '.\\n' +",
    "'. Tipo indicado por el usuario: ' + (TIPOS.filter(function (x) { return x[0] === tp; })[0] || TIPOS[0])[1] + '.\\n' + (AIMG_VID ? 'Las imágenes del paciente son FOTOGRAMAS consecutivos de un mismo video: compáralos para ver ondas, tendencias y artefactos.\\n' : '') +")
rep("var AIMG_N = 3, AIMG_CACHE = { gcTime: 86400000 }, AIMG_ULT = null;",
    "var AIMG_N = 3, AIMG_CACHE = { gcTime: 86400000 }, AIMG_ULT = null, AIMG_VID = false;")
rep("  var imgs = IM.map(function (a) { return a.blob; }), sig = ctl.signal;\n  var refs = await casosRef(TP), nRef = 0;",
    "  var imgs = IM.map(function (a) { return a.blob; }), sig = ctl.signal;\n  AIMG_VID = IM.some(function (a) { return a.vid; });\n  var refs = await casosRef(TP), nRef = 0;")

# 3) reglas de acción del monitor (determinísticas, con los valores leídos)
REGLAS = r"""
function monMediana(rs) {
  // valores numéricos: mediana de las lecturas que los leyeron; categóricos: moda
  var ms = rs.map(function (r) { return r && r.monitor && typeof r.monitor === 'object' ? r.monitor : null; }).filter(Boolean);
  if (!ms.length) return null;
  var o = {}, ks = {};
  ms.forEach(function (m) { Object.keys(m).forEach(function (k) { ks[k] = 1; }); });
  Object.keys(ks).forEach(function (k) {
    var nums = ms.map(function (m) { var v = m[k]; if (v === null || v === undefined || v === '' || typeof v === 'boolean') return null; v = Number(String(v).replace(',', '.')); return isFinite(v) ? v : null; }).filter(function (v) { return v !== null; });
    if (nums.length) { nums.sort(function (a, b) { return a - b; }); var h = Math.floor(nums.length / 2); var md = nums.length % 2 ? nums[h] : (nums[h - 1] + nums[h]) / 2; o[k] = /^(fc|pas|pad|pam|spo2|etco2|fico2|fr|vt_ml|ppico|pplat|peep|fio2|feo2|bis|psi|sr|pneumo_mmHg)$/.test(k) ? Math.round(md) : Math.round(md * 10) / 10; return; }
    var cat = ms.map(function (m) { return m[k]; }).filter(function (v) { return v !== null && v !== undefined && v !== ''; });
    if (cat.length) o[k] = aimgModa(cat.map(String)).v;
  });
  ['ecg_artefacto', 'onda_resp_ausente'].forEach(function (k) { if (k in o) o[k] = o[k] === 'true'; });
  return o;
}
function monReglas(m, texto, L) {
  // Reglas del autor (pedido del 14-dic-2026) + guías. Devuelve alertas y acciones sugeridas a partir de lo LEÍDO.
  if (!m) return null;
  var en = L === 'en', T = function (es, e) { return en ? e : es; };
  var n = function (k) { var v = m[k]; return typeof v === 'number' && isFinite(v) && v > 0 ? v : null; };
  var fc = n('fc'), pas = n('pas'), pad = n('pad'), pam = n('pam'), spo2 = n('spo2'), et = n('etco2'), fico2 = typeof m.fico2 === 'number' ? m.fico2 : null;
  var bis = n('bis'), psi = n('psi'), sr = n('sr'), vt = n('vt_ml'), pp = n('ppico'), pl = n('pplat'), peep = n('peep'), fio2 = n('fio2'), temp = n('temp'), fr = n('fr'), cam = n('cam'), pneu = n('pneumo_mmHg');
  if (fio2 && fio2 <= 1) fio2 = fio2 * 100;
  if (!pam && pas && pad) pam = Math.round((pas + 2 * pad) / 3);
  var tx = String(texto || '').toLowerCase(), lap = m.neumoperitoneo === 'si' || /laparosc|neumoperit|pneumoperit|bari[aá]tric|sleeve|manga|bypass/.test(tx) || !!pneu;
  var p = paciente(), pbw = null, tl = Number(p.talla_cm);
  if (tl > 120 && tl < 230 && /^[mfMF]/.test(String(p.sexo || ''))) pbw = (/^[mM]/.test(p.sexo) ? 50 : 45.5) + 0.91 * (tl - 152.4);
  var A = [], S2 = [], add = function (a, s) { if (a) A.push(a); (s || []).forEach(function (x) { if (S2.indexOf(x) < 0) S2.push(x); }); };
  // profundidad (BIS 40–60 / PSI 25–50 del autor)
  var supr = (sr && sr > 0) || m.eeg === 'supresion' || m.eeg === 'isoelectrico';
  var prof = null;
  if (supr || (bis && bis < 40) || (psi && psi < 25)) prof = 'profunda';
  else if ((bis && bis > 60) || (psi && psi > 50)) prof = 'superficial';
  else if (bis || psi) prof = 'adecuada';
  var muySup = (bis ? bis > 65 : true) && (psi ? psi > 55 : true) && (bis || psi);
  var dTxt = (bis ? 'BIS ' + bis : '') + (bis && psi ? ' · ' : '') + (psi ? 'PSI ' + psi : '') + (sr ? ' · SR ' + sr + ' %' : '');
  if (prof === 'profunda') add(T('Plano anestésico PROFUNDO', 'DEEP anesthetic plane') + (dTxt ? ' (' + dTxt + ')' : '') + (supr ? T(' con supresión (estallido-supresión)', ' with suppression (burst suppression)') : ''));
  if (prof === 'superficial') add(T('Plano anestésico SUPERFICIAL, riesgo de despertar', 'LIGHT anesthetic plane, awareness risk') + ' (' + dTxt + ')');
  if (m.eeg === 'alta_frecuencia_o_emg') add(T('EEG con alta frecuencia o EMG: el índice puede estar falsamente alto (dolor, relajación insuficiente, electrobisturí)', 'High-frequency EEG or EMG: the index may be falsely high (pain, inadequate relaxation, diathermy)'));
  // artefacto de ECG
  if (m.ecg_artefacto || m.ritmo === 'artefacto' || m.ritmo === 'asistolia_o_FV_aparente') add(T('Trazo de ECG compatible con ARTEFACTO o arritmia grave aparente', 'ECG trace compatible with ARTIFACT or apparent severe arrhythmia'),
    [T('Mire la pletismografía y la curva arterial: si siguen regulares con la misma frecuencia es artefacto (electrobisturí, movimiento, electrodo suelto); si se pierden, es real: palpe pulso e inicie el protocolo de paro/arritmia.', 'Look at the pleth and arterial trace: if they stay regular at the same rate it is artifact (diathermy, movement, loose electrode); if lost, it is real: check pulse and start the arrest/arrhythmia protocol.'),
     T('Revise electrodos, cables y filtro del monitor; cambie la derivación mostrada.', 'Check electrodes, leads and monitor filter; change the displayed lead.')]);
  if (m.ritmo === 'QRS_ancho_rapido') add(T('Taquicardia de QRS ancho regular (sospecha de TV)', 'Regular wide-QRS tachycardia (suspected VT)'), [T('Confirme pulso y PA. Sin pulso: protocolo de paro. Con pulso e inestable: cardioversión sincronizada. Corrija K+, Mg2+, hipoxemia, hipercapnia.', 'Confirm pulse and BP. Pulseless: arrest protocol. With pulse and unstable: synchronized cardioversion. Correct K+, Mg2+, hypoxemia, hypercapnia.')]);
  if (m.ritmo === 'irregular') add(T('Ritmo irregular (descartar FA o extrasístoles)', 'Irregular rhythm (rule out AF or ectopics)'), [T('Confirme con un ECG de 12 derivaciones; con FA rápida e inestable, cardioversión sincronizada; estable, control de frecuencia.', 'Confirm with a 12-lead ECG; fast unstable AF: synchronized cardioversion; stable: rate control.')]);
  // presión arterial
  var hipo = (pas && pas < 85) || (pad && pad < 40) || (pam && pam < 65);
  var hipoG = (pas && pas < 80) || (pad && pad < 40);
  var hiper = (pas && pas >= 140) || (pad && pad >= 90);
  var hiperG = (pas && pas >= 180) || (pad && pad >= 110);
  var paTxt = (pas ? pas : '?') + '/' + (pad ? pad : '?') + (pam ? ' (' + pam + ')' : '') + ' mmHg' + (m.pa_tipo === 'invasiva' ? T(' invasiva', ' invasive') : m.pa_tipo === 'no_invasiva' ? T(' no invasiva', ' non-invasive') : '');
  if (fc && fc < 50 && hipoG) add(T('BRADICARDIA con HIPOTENSIÓN', 'BRADYCARDIA with HYPOTENSION') + ' (FC ' + fc + ', PA ' + paTxt + ')',
    [T('Suspenda el estímulo vagal (desinsuflar o bajar el neumoperitoneo, soltar la tracción visceral).', 'Stop the vagal stimulus (deflate or lower the pneumoperitoneum, release visceral traction).'),
     T('Atropina 0,6 mg IV inicial (pauta del autor); la guía AHA 2025 indica 1 mg IV cada 3–5 min, máximo 3 mg (libro, Anexo A1.2, pág. 281).', 'Atropine 0.6 mg IV initially (author’s regimen); AHA 2025 recommends 1 mg IV every 3–5 min, maximum 3 mg (book, Annex A1.2, p. 281).'),
     T('Alternativa: butilbromuro de hioscina 20 mg IV (dosis de la ficha técnica; máximo 100 mg/día).', 'Alternative: hyoscine butylbromide 20 mg IV (label dose; maximum 100 mg/day).'),
     T('Si además sigue hipotenso: efedrina 5–10 mg IV (libro, A1.1). Sin respuesta: adrenalina o marcapasos según el algoritmo de bradicardia.', 'If still hypotensive: ephedrine 5–10 mg IV (book, A1.1). No response: epinephrine or pacing per the bradycardia algorithm.')]);
  else if (fc && fc < 50) add(T('Bradicardia', 'Bradycardia') + ' (FC ' + fc + T(') con PA aceptable', ') with acceptable BP'), [T('Busque estímulo vagal (neumoperitoneo, tracción, laringoscopia, dexmedetomidina, remifentanilo) y tenga atropina preparada; trate si cae la PA.', 'Look for a vagal stimulus (pneumoperitoneum, traction, laryngoscopy, dexmedetomidine, remifentanil) and have atropine ready; treat if BP falls.')]);
  if (fc && fc > 100 && m.ritmo !== 'QRS_ancho_rapido') add(T('Taquicardia', 'Tachycardia') + ' (FC ' + fc + ')', [T('Descarte plano superficial o dolor, hipovolemia o sangrado, hipercapnia, hipoxemia, fiebre o hipertermia maligna, anafilaxia y arritmia; trate la causa.', 'Rule out light plane or pain, hypovolemia or bleeding, hypercapnia, hypoxemia, fever or malignant hyperthermia, anaphylaxis and arrhythmia; treat the cause.')]);
  if (hipo) {
    add(T('HIPOTENSIÓN', 'HYPOTENSION') + ' (PA ' + paTxt + T('; umbral del autor < 85/40, PAM < 65)', '; author’s threshold < 85/40, MAP < 65)'));
    if (prof === 'profunda') add(null, [T('Plano profundo con hipotensión: DISMINUYA la dosis de hipnóticos, opioides o halogenado (regla del autor: BIS < 40 / PSI < 25).', 'Deep plane with hypotension: REDUCE hypnotic, opioid or volatile dose (author’s rule: BIS < 40 / PSI < 25).'),
      T('Bolo IV de vasopresor: efedrina 5–10 mg (de elección si la FC es baja) o etilefrina según la tabla A1.1 del libro (pág. 279).', 'IV vasopressor bolus: ephedrine 5–10 mg (preferred if HR is low) or etilefrine per book table A1.1 (p. 279).')]);
    else if (prof === 'adecuada') add(null, [T('Profundidad adecuada (BIS 40–60 / PSI 25–50) con hipotensión: BOLO DE LÍQUIDOS (cristaloide 250–500 mL, guiado por respuesta a volumen) y VASOPRESOR (fenilefrina 50–100 µg IV o efedrina 5–10 mg IV si la FC es baja; libro A1.1–A1.3). Si persiste: perfusión de noradrenalina.', 'Adequate depth (BIS 40–60 / PSI 25–50) with hypotension: FLUID BOLUS (crystalloid 250–500 mL, guided by fluid responsiveness) and VASOPRESSOR (phenylephrine 50–100 µg IV, or ephedrine 5–10 mg IV if HR is low; book A1.1–A1.3). If it persists: norepinephrine infusion.')]);
    else add(null, [T('Sin BIS/PSI legible: compruebe la profundidad; trate con bolo de líquidos y vasopresor (fenilefrina 50–100 µg o efedrina 5–10 mg) y reduzca el anestésico si está profundo.', 'No readable BIS/PSI: check depth; treat with fluid bolus and vasopressor (phenylephrine 50–100 µg or ephedrine 5–10 mg) and reduce anesthetic if deep.')]);
    add(null, [T('Busque la causa: sangrado, presión de neumoperitoneo alta (> 15 mmHg) o anti-Trendelenburg que reducen el retorno venoso, arritmia, anafilaxia, embolia (si cae la EtCO2), neumotórax. Con PA no invasiva, confirme con otra toma y un manguito de tamaño adecuado.', 'Look for the cause: bleeding, high pneumoperitoneum pressure (> 15 mmHg) or reverse Trendelenburg reducing venous return, arrhythmia, anaphylaxis, embolism (if EtCO2 falls), pneumothorax. With NIBP, confirm with another cycle and a properly sized cuff.')]);
  }
  if (hiper) {
    add(T('HIPERTENSIÓN', 'HYPERTENSION') + (hiperG ? T(' GRAVE', ' SEVERE') : T(' leve o moderada', ' mild or moderate')) + ' (PA ' + paTxt + ')');
    if (muySup) add(null, [T('Plano superficial (BIS > 65 / PSI > 55): AUMENTE la infusión o concentración del hipnótico (propofol o halogenado) y descarte despertar intraoperatorio.', 'Light plane (BIS > 65 / PSI > 55): INCREASE hypnotic infusion or concentration (propofol or volatile) and rule out intraoperative awareness.')]);
    else if (prof === 'adecuada' || prof === 'superficial') add(null, [T('Profundidad adecuada con hipertensión: AUMENTE la infusión de opioide (analgesia) y MANTENGA la del hipnótico o halogenado.', 'Adequate depth with hypertension: INCREASE the opioid infusion (analgesia) and KEEP the hypnotic or volatile unchanged.'),
      T(lap ? 'Laparoscopia: revise la RELAJACIÓN NEUROMUSCULAR (TOF; redosifique si hay respuesta) y la presión del neumoperitoneo (12–15 mmHg): la falta de relajación con neumoperitoneo eleva la presión intraabdominal y el estímulo simpático.' : 'Si es laparoscopia: revise la relajación neuromuscular (TOF) y la presión del neumoperitoneo.', lap ? 'Laparoscopy: check NEUROMUSCULAR BLOCKADE (TOF; redose if there is a response) and pneumoperitoneum pressure (12–15 mmHg): poor relaxation under pneumoperitoneum raises intra-abdominal pressure and sympathetic drive.' : 'If laparoscopic: check neuromuscular blockade (TOF) and pneumoperitoneum pressure.'),
      T('Si no baja: vasodilatador (nitroglicerina en perfusión desde 10–20 µg/min, libro A1.1; o nitroprusiato en perfusión, titulado) o labetalol en bolos de 5–20 mg IV (libro A1.1).', 'If it does not fall: vasodilator (nitroglycerin infusion from 10–20 µg/min, book A1.1; or titrated nitroprusside infusion) or labetalol 5–20 mg IV boluses (book A1.1).')]);
    else if (prof === 'profunda') add(null, [T('Hipertensión con plano profundo: no profundice más; trate con analgesia, vasodilatador o labetalol y compruebe la medida (manguito pequeño en el obeso sobrestima la PA).', 'Hypertension with a deep plane: do not deepen further; treat with analgesia, vasodilator or labetalol and verify the reading (a small cuff in obesity overestimates BP).')]);
    else add(null, [T('Sin BIS/PSI legible: valore profundidad y analgesia; revise relajación y neumoperitoneo; si persiste, vasodilatador o labetalol (libro A1.1).', 'No readable BIS/PSI: assess depth and analgesia; check relaxation and pneumoperitoneum; if it persists, vasodilator or labetalol (book A1.1).')]);
    add(null, [T('Descarte hipercapnia, hipoxemia, vejiga llena y error de medida (tamaño del manguito, transductor mal nivelado).', 'Rule out hypercapnia, hypoxemia, full bladder and measurement error (cuff size, transducer level).')]);
  }
  // oxigenación
  if (spo2 && spo2 < 93) {
    add(T('DESATURACIÓN', 'DESATURATION') + ' (SpO2 ' + spo2 + ' %)', [
      T('Revise SIEMPRE desde el PACIENTE hacia la MÁQUINA: tubo (¿extubado, acodado, obstruido por secreciones, mordido?), ¿intubación SELECTIVA al instaurar el neumoperitoneo o el Trendelenburg? (ausculte ambos campos y mire la marca del tubo), circuito (desconexión, fuga, filtro), ventilador, analizador de gases y fuente de O2.', 'ALWAYS check from the PATIENT to the MACHINE: tube (extubated, kinked, blocked by secretions, bitten?), ENDOBRONCHIAL intubation after pneumoperitoneum or Trendelenburg? (auscultate both sides and check the tube mark), circuit (disconnection, leak, filter), ventilator, gas analyzer and O2 supply.'),
      T('Si no hay causa clínica (capnografía normal, ambos campos ventilados sin sibilancias, roncus ni estertores): revise el SENSOR de pulsioximetría y la onda de pulso (artefacto, frío, PI bajo) y la FiO2/FeO2 del analizador de la máquina.', 'If there is no clinical cause (normal capnography, both lungs ventilated without wheeze, rhonchi or crackles): check the pulse-oximetry SENSOR and pleth (artifact, cold, low PI) and FiO2/FeO2 on the machine analyzer.'),
      T('Descartado el problema del paciente: AUMENTE la FiO2, aumente la PEEP (en bariátrica laparoscópica ≥ 10 cmH2O) y considere maniobra de reclutamiento si la PA lo permite.', 'Once a patient problem is excluded: INCREASE FiO2, increase PEEP (≥ 10 cmH2O in laparoscopic bariatric surgery) and consider a recruitment maneuver if BP allows.')]);
    if ((et && et > 45) || (vt && pbw && vt < 6 * pbw) || (vt && !pbw && vt < 350)) add(null, [T('Con EtCO2 > 45 mmHg o Vt bajo: aumente el volumen corriente (6–8 mL/kg de peso predicho) y la frecuencia respiratoria.', 'With EtCO2 > 45 mmHg or low Vt: increase tidal volume (6–8 mL/kg predicted weight) and respiratory rate.')]);
  }
  if (m.pleth === 'artefacto' || m.pleth === 'plana_o_baja_perfusion') add(T('Pletismografía con artefacto o baja perfusión: la SpO2 puede no ser fiable', 'Pleth with artifact or low perfusion: SpO2 may be unreliable'), [T('Recoloque o cambie el sensor, caliente la extremidad, aléjelo del manguito de PA.', 'Reposition or change the sensor, warm the limb, move it away from the BP cuff.')]);
  var notch = m.curva_arterial && m.curva_arterial !== 'no_visible' && m.curva_arterial !== 'normal' ? m.curva_arterial : m.pleth;
  if (notch === 'muesca_baja_o_ausente') add(T('Muesca dícrota baja o ausente: sugiere vasodilatación / resistencias bajas', 'Low or absent dicrotic notch: suggests vasodilation / low resistance'), [T('Valore plano profundo, anafilaxia o sepsis; si hay hipotensión, vasopresor (fenilefrina o noradrenalina).', 'Consider deep plane, anaphylaxis or sepsis; if hypotensive, vasopressor (phenylephrine or norepinephrine).')]);
  if (notch === 'muesca_alta') add(T('Muesca dícrota alta: sugiere vasoconstricción / resistencias altas', 'High dicrotic notch: suggests vasoconstriction / high resistance'), [T('Valore dolor o plano superficial, exceso de vasopresor, hipotermia o bajo gasto.', 'Consider pain or light plane, excess vasopressor, hypothermia or low output.')]);
  if (m.pleth === 'variacion_respiratoria' || m.curva_arterial === 'variacion_respiratoria') add(T('Variación respiratoria marcada de la onda: posible respuesta a volumen', 'Marked respiratory variation: possible fluid responsiveness'), [T('Considere un bolo de líquidos si hay hipotensión (poco fiable con neumoperitoneo o Vt bajo).', 'Consider a fluid bolus if hypotensive (unreliable with pneumoperitoneum or low Vt).')]);
  if (m.curva_arterial === 'sobreamortiguada' || m.curva_arterial === 'subamortiguada') add(T('Curva arterial ', 'Arterial trace ') + (m.curva_arterial === 'sobreamortiguada' ? T('sobreamortiguada (PAS falsamente baja)', 'overdamped (falsely low SBP)') : T('subamortiguada (PAS falsamente alta)', 'underdamped (falsely high SBP)')), [T('Lave la línea, retire burbujas o coágulos, revise el catéter y haga la prueba de onda cuadrada; nivele el transductor en el eje flebostático.', 'Flush the line, remove bubbles or clots, check the catheter and run a square-wave test; level the transducer at the phlebostatic axis.')]);
  // capnografía y ventilación
  var CAP = {
    ausente_plana: [T('Capnografía AUSENTE o plana', 'ABSENT or flat capnography'), T('«Sin curva = tubo en el lugar equivocado»: descarte intubación esofágica o extubación, desconexión, obstrucción total y paro (palpe pulso). Ventile con bolsa y O2 al 100 %; si hay duda, reintube con videolaringoscopio.', '"No trace = wrong place": rule out esophageal intubation or extubation, disconnection, total obstruction and arrest (check pulse). Bag-ventilate with 100% O2; if in doubt, reintubate with a videolaryngoscope.')],
    aleta_tiburon: [T('Capnografía en «aleta de tiburón» (obstrucción espiratoria)', '"Shark-fin" capnography (expiratory obstruction)'), T('Descarte broncoespasmo (ausculte; profundice, broncodilatador inhalado), tubo acodado o mordido y secreciones (aspire).', 'Rule out bronchospasm (auscultate; deepen, inhaled bronchodilator), kinked or bitten tube and secretions (suction).')],
    hendidura_curare: [T('Hendidura en la meseta («de curare»): esfuerzo respiratorio del paciente', 'Plateau cleft ("curare cleft"): patient respiratory effort'), T('Relajación o profundidad insuficientes: revise TOF y redosifique el bloqueante, o profundice.', 'Inadequate relaxation or depth: check TOF and redose blocker, or deepen.')],
    linea_base_elevada: [T('Línea de base de CO2 elevada: REINHALACIÓN', 'Raised CO2 baseline: REBREATHING'), T('Cambie la cal sodada, revise las válvulas unidireccionales y aumente el flujo de gas fresco.', 'Change soda lime, check unidirectional valves and increase fresh gas flow.')],
    ascenso_progresivo: [T('EtCO2 en ascenso progresivo', 'Progressively rising EtCO2'), T('Aumente la ventilación minuto (FR, luego Vt); descarte absorción de CO2 del neumoperitoneo, enfisema subcutáneo y, si sube rápido con taquicardia, rigidez y temperatura en ascenso, HIPERTERMIA MALIGNA (dantroleno, suspender halogenado).', 'Increase minute ventilation (RR, then Vt); rule out pneumoperitoneum CO2 absorption, subcutaneous emphysema and, if rising fast with tachycardia, rigidity and rising temperature, MALIGNANT HYPERTHERMIA (dantrolene, stop volatile).')],
    caida_brusca: [T('Caída BRUSCA de la EtCO2', 'SUDDEN fall in EtCO2'), T('Con hipotensión: piense en embolia (CO2, aire, TEP) o caída del gasto/paro: suspenda la insuflación, O2 al 100 %, apoyo hemodinámico. Sin hipotensión: fuga o desconexión parcial.', 'With hypotension: think embolism (CO2, air, PE) or low output/arrest: stop insufflation, 100% O2, haemodynamic support. Without hypotension: leak or partial disconnection.')],
    fuga_irregular: [T('Capnografía baja, irregular o triangular: fuga o muestreo diluido', 'Low, irregular or triangular capnogram: leak or diluted sampling'), T('Revise el manguito del tubo (presión 20–30 cmH2O), conexiones y la línea de muestreo.', 'Check the tube cuff (20–30 cmH2O), connections and sampling line.')]
  };
  if (CAP[m.capno]) add(CAP[m.capno][0], [CAP[m.capno][1]]);
  if (et && et > 45 && m.capno !== 'ascenso_progresivo') add(T('HIPERCAPNIA', 'HYPERCAPNIA') + ' (EtCO2 ' + et + ' mmHg)', [T('Aumente la frecuencia respiratoria y/o el Vt (6–8 mL/kg de peso predicho) cuidando la Pplat; en laparoscopia es esperable cierto ascenso por el CO2 insuflado.', 'Increase respiratory rate and/or Vt (6–8 mL/kg predicted weight) watching Pplat; some rise is expected in laparoscopy from insufflated CO2.')]);
  if (et && et < 30 && m.capno !== 'caida_brusca') add(T('EtCO2 baja', 'Low EtCO2') + ' (' + et + ' mmHg)', [T('Hiperventilación (reduzca FR), fuga, o bajo gasto/embolia si se acompaña de hipotensión.', 'Hyperventilation (reduce RR), leak, or low output/embolism if with hypotension.')]);
  if (fico2 && fico2 > 2) add(T('FiCO2 > 0: reinhalación', 'FiCO2 > 0: rebreathing'), [T('Cambie la cal sodada y revise las válvulas.', 'Change soda lime and check valves.')]);
  if (m.onda_resp_ausente) add(T('ONDA RESPIRATORIA AUSENTE', 'ABSENT RESPIRATORY WAVE'), [T('Apnea, desconexión o ventilador detenido: compruebe la conexión al paciente y ventile manualmente si es necesario.', 'Apnea, disconnection or ventilator stopped: check the patient connection and hand-ventilate if needed.')]);
  var dp = pl && peep ? pl - peep : null;
  if ((pp && pp > 35) || (pl && pl > 30) || (dp && dp > 15)) {
    var res = pp && pl && pp - pl > 10;
    add(T('PRESIONES EN VÍA AÉREA ALTAS', 'HIGH AIRWAY PRESSURES') + ' (' + (pp ? 'Ppico ' + pp : '') + (pl ? ' · Pplat ' + pl : '') + (dp ? ' · ΔP ' + dp : '') + ' cmH2O)', [
      res ? T('Ppico alta con Pplat normal = RESISTENCIA: tubo acodado, obstruido o mordido, secreciones (aspire), broncoespasmo (broncodilatador, profundizar), filtro húmedo.', 'High Ppeak with normal Pplat = RESISTANCE: kinked, blocked or bitten tube, secretions (suction), bronchospasm (bronchodilator, deepen), wet filter.')
          : T('Ppico y Pplat altas = DISTENSIBILIDAD baja: revise relajación neuromuscular (TOF), presión del neumoperitoneo (pida bajarla a 12–15 mmHg) y Trendelenburg, intubación selectiva (ausculte, marca del tubo), neumotórax, atelectasia, Vt o PEEP excesivos, auto-PEEP.', 'High Ppeak and Pplat = low COMPLIANCE: check neuromuscular blockade (TOF), pneumoperitoneum pressure (ask to lower to 12–15 mmHg) and Trendelenburg, endobronchial intubation (auscultate, tube mark), pneumothorax, atelectasis, excessive Vt or PEEP, auto-PEEP.'),
      T('Mantenga Vt 6–8 mL/kg de peso predicho, Pplat ≤ 30 y presión de conducción ≤ 15 cmH2O.', 'Keep Vt 6–8 mL/kg predicted weight, Pplat ≤ 30 and driving pressure ≤ 15 cmH2O.')]);
  }
  if (vt && pbw && vt > 8 * pbw) add(T('Volumen corriente alto', 'High tidal volume') + ' (' + vt + ' mL ≈ ' + (Math.round(vt / pbw * 10) / 10) + T(' mL/kg de peso predicho)', ' mL/kg predicted weight)'), [T('Ajuste a 6–8 mL/kg de peso predicho (' + Math.round(6 * pbw) + '–' + Math.round(8 * pbw) + ' mL).', 'Adjust to 6–8 mL/kg predicted weight (' + Math.round(6 * pbw) + '–' + Math.round(8 * pbw) + ' mL).')]);
  if (lap && peep !== null && peep < 10 && (!spo2 || spo2 < 97)) add(null, [T('PEEP < 10 cmH2O en laparoscopia del obeso: la evidencia favorece ≥ 10 cmH2O para reducir complicaciones pulmonares (individualizar).', 'PEEP < 10 cmH2O in laparoscopy in obesity: evidence favors ≥ 10 cmH2O to reduce pulmonary complications (individualize).')]);
  if (fio2 && fio2 < 30) add(T('FiO2 < 30 %', 'FiO2 < 30%'), [T('Mezcla hipóxica: revise flujos (O2 verde, aire amarillo, N2O azul) y el analizador de O2.', 'Hypoxic mix: check flows (O2 green, air yellow, N2O blue) and the O2 analyzer.')]);
  if (cam && cam < 0.7 && prof === 'superficial') add(null, [T('CAM < 0,7 con índice superficial: aumente el halogenado.', 'MAC < 0.7 with a light index: increase the volatile.')]);
  if (cam && cam > 1.3 && (hipo || prof === 'profunda')) add(null, [T('CAM > 1,3 con hipotensión o plano profundo: reduzca el halogenado.', 'MAC > 1.3 with hypotension or deep plane: reduce the volatile.')]);
  if (temp && temp < 36) add(T('Hipotermia', 'Hypothermia') + ' (' + temp + ' °C)', [T('Calentamiento activo (manta de aire forzado, líquidos tibios).', 'Active warming (forced-air blanket, warmed fluids).')]);
  if (temp && temp > 38.5) add(T('Hipertermia', 'Hyperthermia') + ' (' + temp + ' °C)', [T('Si se acompaña de EtCO2 en ascenso y taquicardia, descarte hipertermia maligna.', 'If with rising EtCO2 and tachycardia, rule out malignant hyperthermia.')]);
  if (!A.length) add(T('Valores leídos dentro de los rangos de referencia', 'Values read within reference ranges'), [T('Mantenga la vigilancia; confirme en el monitor real los datos que la imagen no mostró.', 'Keep monitoring; confirm on the real monitor any data the image did not show.')]);
  var lei = [];
  if (fc) lei.push('FC ' + fc); if (pas || pad) lei.push('PA ' + paTxt); if (spo2) lei.push('SpO2 ' + spo2 + ' %'); if (et) lei.push('EtCO2 ' + et); if (fr) lei.push('FR ' + fr);
  if (vt) lei.push('Vt ' + vt + ' mL'); if (pp) lei.push('Ppico ' + pp); if (pl) lei.push('Pplat ' + pl); if (peep) lei.push('PEEP ' + peep); if (fio2) lei.push('FiO2 ' + fio2 + ' %');
  if (m.et_agente) lei.push((m.agente && m.agente !== 'no_visible' ? m.agente : T('agente', 'agent')) + ' Et ' + m.et_agente + ' %'); if (cam) lei.push(T('CAM ', 'MAC ') + cam); if (dTxt) lei.push(dTxt); if (temp) lei.push(temp + ' °C');
  return { alertas: A, acciones: S2, leidos: lei.join(' · '), urgente: !!(hipoG || (spo2 && spo2 < 90) || m.capno === 'ausente_plana' || m.capno === 'caida_brusca' || m.ritmo === 'QRS_ancho_rapido' || (fc && fc < 50 && hipoG)) };
}
// ---- Memoria de imágenes en la conversación"""
rep("// ---- Memoria de imágenes en la conversación", REGLAS.lstrip('\n'))

# 4) informe: valores leídos, alertas y acciones (antes de la conducta de la IA)
rep("  var ER = tipo === 'ecg' ? ecgReglas(R.ecg) : null, erTxt = '';",
    "  var MR = tipo === 'monitor' ? monReglas(monMediana(gan.length ? gan : rt), texto, L) : null;\n"
    "  if (MR && MR.urgente && nivel === 'baja') nivel = 'moderada';\n"
    "  var ER = tipo === 'ecg' ? ecgReglas(R.ecg) : null, erTxt = '';")
rep("  var con = aimgLista(R.conducta).slice(0, 4); if (con.length) { o.push('**' + X.con + ':**'); con.forEach(function (c) { o.push('- ' + c); }); }",
    "  if (MR) {\n"
    "    if (MR.leidos) o.push('**' + (L === 'en' ? 'Values read (median of the readings)' : 'Valores leídos (mediana de las lecturas)') + ':** ' + MR.leidos);\n"
    "    o.push('**' + (L === 'en' ? (MR.urgente ? '⚠ Problems detected (act now)' : 'Problems detected') : (MR.urgente ? '⚠ Problemas detectados (actuar ya)' : 'Problemas detectados')) + ':**'); MR.alertas.forEach(function (a) { o.push('- ' + a); });\n"
    "    o.push('**' + (L === 'en' ? 'SUGGESTED ACTIONS for the operator (author\\u2019s rules + guidelines, computed by the app from the values read)' : 'ACCIONES SUGERIDAS al operador (reglas del autor + guías, calculadas por la app con los valores leídos)') + ':**'); MR.acciones.forEach(function (a, i) { o.push((i + 1) + '. ' + a); });\n"
    "  }\n"
    "  var con = aimgLista(R.conducta).slice(0, MR ? 6 : 4); if (con.length) { o.push('**' + (MR ? (L === 'en' ? 'Additional AI suggestions' : 'Sugerencias adicionales de la IA') : X.con) + ':**'); con.forEach(function (c) { o.push('- ' + c); }); }")
rep("  if (R.cita_atlas) o.push('**' + X.atl + ':** ' + R.cita_atlas);",
    "  if (MR) o.push('**' + X.atl + ':** ' + (L === 'en' ? 'author\\u2019s monitoring rules (14-Dec-2026); Joosten 2026 (PMID 41701325); Obert 2023 (PMID 36727845); Chen 2024 (PMID 39123102); Chrimes 2022 PUMA (PMID 35977431); Mittal 2022 (PMID 36654892); AHA 2025 bradycardia; doses from book Annex A1 and product labels.' : 'reglas de monitoría del autor (14-dic-2026); Joosten 2026 (PMID 41701325); Obert 2023 (PMID 36727845); Chen 2024 (PMID 39123102); Chrimes 2022 PUMA (PMID 35977431); Mittal 2022 (PMID 36654892); AHA 2025 bradicardia; dosis del Anexo A1 del libro y de fichas técnicas.'));\n"
    "  else if (R.cita_atlas) o.push('**' + X.atl + ':** ' + R.cita_atlas);")

# 5) botones de acceso rápido y texto
rep("var ACI_T = ['ecg', 'rx',", "var ACI_T = ['monitor', 'ecg', 'rx',")
rep("q: '📷 ¿Quieres que analice una imagen (ECG, radiografía, ecografía o un POCUS en específico)?'", "q: '📷 ¿Quieres que analice una imagen (monitor de signos vitales, máquina de anestesia, ECG, radiografía, ecografía o un POCUS en específico)?'")
rep("q: '📷 Do you want me to analyze an image (ECG, X-ray, ultrasound or a specific POCUS)?'", "q: '📷 Do you want me to analyze an image (vital-signs monitor, anesthesia machine, ECG, X-ray, ultrasound or a specific POCUS)?'")

# 6) videos: 3 fotogramas extraídos en el navegador
rep('accept="image/*,application/pdf"', 'accept="image/*,video/*,application/pdf"')
rep("$('ch_add').onkeydown = function (e)",
    "async function fotogramasVideo(f, k) {\n"
    "  // extrae k fotogramas (20 %, 50 %, 80 % de la duración) como JPEG; falla si el navegador no decodifica el video (p. ej. HEVC)\n"
    "  var u = URL.createObjectURL(f), v = document.createElement('video'); v.muted = true; v.playsInline = true; v.preload = 'auto'; v.src = u;\n"
    "  try {\n"
    "    await new Promise(function (ok, ko) { var t = setTimeout(function () { ko(new Error('video')); }, 15000); v.onloadeddata = function () { clearTimeout(t); ok(); }; v.onerror = function () { clearTimeout(t); ko(new Error('video')); }; });\n"
    "    var d = isFinite(v.duration) && v.duration > 0 ? v.duration : 0, out = [], fr = k === 1 ? [0.5] : k === 2 ? [0.3, 0.7] : [0.2, 0.5, 0.8];\n"
    "    for (var i = 0; i < fr.length; i++) {\n"
    "      if (d) await new Promise(function (ok) { var t = setTimeout(ok, 4000); v.onseeked = function () { clearTimeout(t); ok(); }; v.currentTime = d * fr[i]; });\n"
    "      var c = document.createElement('canvas'); c.width = v.videoWidth; c.height = v.videoHeight; if (!c.width) throw new Error('video');\n"
    "      c.getContext('2d').drawImage(v, 0, 0); out.push(await new Promise(function (ok) { c.toBlob(ok, 'image/jpeg', 0.9); }));\n"
    "    }\n"
    "    return out.filter(Boolean);\n"
    "  } finally { URL.revokeObjectURL(u); }\n"
    "}\n"
    "$('ch_add').onkeydown = function (e)")
rep("    if (ADJ.length >= maxN) { agrega('a', '<div class=\"err\">' + esc(tx('max') + maxN) + '</div>'); break; }\n",
    "    if (ADJ.length >= maxN) { agrega('a', '<div class=\"err\">' + esc(tx('max') + maxN) + '</div>'); break; }\n"
    "    if (/^video\\//i.test(f.type) || /\\.(mov|mp4|m4v|webm)$/i.test(f.name)) {\n"
    "      try { var fsv = await fotogramasVideo(f, Math.min(3, maxN - ADJ.length)); if (!fsv.length) throw 0;\n"
    "        for (var j = 0; j < fsv.length; j++) { var bv = await aJpeg(fsv[j], maxB); ADJ.push({ blob: bv, url: URL.createObjectURL(bv), vid: true }); } }\n"
    "      catch (e) { agrega('a', '<div class=\"err\">' + esc(S.IDIOMA === 'en' ? 'Could not read the video on this device (unsupported format, e.g. HEVC .MOV). Attach a screenshot or photo of the monitor: ' + f.name : 'No se pudo leer el video en este dispositivo (formato no compatible, p. ej. .MOV HEVC). Adjunte una captura o foto del monitor: ' + f.name) + '</div>'); }\n"
    "      continue;\n"
    "    }\n")

rep('análisis de imágenes y videos POCUS (cardíaco, pulmonar, FAST, vía aérea).', 'análisis de imágenes y videos POCUS (cardíaco, pulmonar, FAST, vía aérea) y de fotos del monitor de signos vitales o de la máquina de anestesia con acciones sugeridas.')

open(dst, 'w', encoding='utf-8').write(s)
print('ok', len(s))
