# -*- coding: utf-8 -*-
# Anexo IA, A2.19 (v97, 17-dic-2026): POCUS-VExUS, Doppler de la arteria renal con patron normal (fotos y videos del autor).
# Privacidad: en los fotogramas se recortó la franja superior de la pantalla (nombre, documento, edad gestacional) y las
# miniaturas laterales; en los videos de la videoteca y la app esa franja está pixelada. Lecturas "por ojo" = [PV].
# Mismo contenido que REF_VEXUS de tools/agente/web/criterios_ampliados.py.
L = '<b>[L]</b>'; V = '<b>[V]</b>'; PV = '<b>[PV]</b>'; E = '<b>[E]</b>'

REFS_VEX = {
 'beau': ("Beaubien-Souligny W, Rola P, Haycock K et al.", "Quantifying systemic congestion with point-of-care ultrasound: development of the venous excess ultrasound grading system. Ultrasound J. 2020;12(1):16. doi:10.1186/s13089-020-00163-w. PMID 32270297"),
 'bitar': ("Bitar ZI, Maadarani OS, Bitar M", "Ultrasound indicators of organ venous congestion: a narrative review. Ann Intensive Care. 2025;15(1):184. doi:10.1186/s13613-025-01609-x. PMID 41251929"),
 'zach': ("Zachrisson K, Herlitz H, Lönn L, Falkenberg M, Eklöf H", "Duplex ultrasound for identifying renal artery stenosis: direct criteria re-evaluated. Acta Radiol. 2017;58(2):176–82. doi:10.1177/0284185116641345. PMID 27069093"),
 'ohu': ("Ohuchi H, Negishi J, Hayama Y et al.", "Renal resistive index reflects Fontan pathophysiology and predicts mortality. Heart. 2017;103(20):1631–7. doi:10.1136/heartjnl-2016-310812. PMID 28465331"),
 'abe': ("Abe M, Akaishi T, Miki T et al.", "Influence of renal function and demographic data on intrarenal Doppler ultrasonography. PLoS One. 2019;14(8):e0221244. doi:10.1371/journal.pone.0221244. PMID 31454365"),
 'dinic': ("Di Nicolò P, Granata A", "Renal resistive index: not only kidney. Clin Exp Nephrol. 2017;21(3):359–66. doi:10.1007/s10157-016-1323-3. PMID 27530995"),
 'bodd': ("Boddi M, Bonizzoli M, Chiostri M et al.", "Renal resistive index and mortality in critical patients with acute kidney injury. Eur J Clin Invest. 2016;46(3):242–51. doi:10.1111/eci.12590. PMID 26728776"),
}

# ---------------------------------------------------------------- ESPAÑOL
SECS_VEX_ES = [
 ('pb',),
 ('h2', "A2.19.", "POCUS-VExUS: Doppler de la arteria renal con patrón normal (casos del autor)"),
 ('p', "Las imágenes siguientes son una fotografía y tres videos reales tomados por el autor el 16 de diciembre de 2026 con un ecógrafo GE Voluson S8 y sonda convex. Cada pie conserva el nombre que el autor dio a la imagen. La herramienta las usa como referencia del patrón normal de Doppler de la arteria renal y las compara con las imágenes que se adjunten en el chat (tipo de imagen «VExUS»). En la videoteca están en la ventana «POCUS-VExUS» (códigos QR al final de la sección). Se recortó de cada imagen la franja superior de la pantalla con datos de la paciente. " + PV),
 ('p', "Contexto: el protocolo VExUS gradúa la congestión venosa sistémica combinando la vena cava inferior con el Doppler de la vena hepática, la vena porta y la vena intrarrenal {beau,bitar} " + V + ". El Doppler de la arteria renal que se muestra aquí no forma parte de esa graduación: sirve como patrón arterial normal de comparación y para el índice de resistencia (IR) " + E + ". La herramienta no emite un grado VExUS a partir de la arteria renal."),
 ('fig', ('img', 'ref_vexus_sonda.jpg', 270), "Izquierda: «colocación adecuada de sonda convex para ultrasonido de riñón y arteria renal». Derecha: fotograma del video «colocación de sonda para ultrasonido de arteria renal izquierda». Sonda convex sobre el flanco, con gel. Lado de la fotografía de la izquierda no indicado por el autor " + PV + "."),
 ('fig', ('img', 'ref_vexus_doppler.jpg', 340), "Izquierda: «ultrasonido de arteria renal derecha, ventana costofrénica derecha, línea axilar media»: Doppler color sobre el hilio y espectro pulsado (volumen de muestra 3,0 mm, ángulo 0, PRF 4,4 kHz, profundidad 90,8 mm; escala −40 a 100 cm/s). Derecha: «Doppler color y Doppler pulsado de arteria renal con patrón normal. Protocolo VExUS» (profundidad 67,6 mm; espectro por encima y por debajo de la línea de base). Lectura de valores por ojo desde el video " + PV + "."),
 ('tab', 'A2.31', "Patrón normal de Doppler renal según los casos del autor, por lado {zach,ohu,abe} " + E + ".",
  [["Parámetro", "Derecho (fig. A2.28 izquierda)", "Izquierdo (fig. A2.27 derecha) y fig. A2.28 derecha"],
   ["Ventana", "Costofrénica derecha, línea axilar media.", "Izquierda: solo se dispone de la colocación de la sonda en el flanco; la imagen A2.28 derecha no tiene el lado indicado " + PV + "."],
   ["Doppler color", "Caja sobre el hilio renal: flujo rojo y azul en el seno, sin mosaico (aliasing) amplio ni vacíos.", "Flujo rojo y azul hilar, sin zonas sin señal " + PV + "."],
   ["Espectro pulsado", "Picos sistólicos agudos hacia ~55–60 cm/s y flujo diastólico continuo (~20 cm/s) por encima de la línea de base; señal pequeña por debajo de ella (flujo venoso en la misma muestra) " + PV + ".", "Espectro pulsátil por encima y por debajo de la línea de base (arteria y vena hiliar en el mismo volumen de muestra) " + PV + "."],
   ["IR (Pourcelot)", "Por ojo ≈ (60 − 20) / 60 ≈ 0,67; medir con calibradores en la máquina antes de usarlo " + PV + ".", "No se puede leer en el fotograma " + PV + "."],
   ["Referencias externas", "IR en controles sanos 0,60 ± 0,04 {ohu} " + V + "; el IR sube con la edad y baja con la TFG {abe} " + V + "; con lesión renal aguda en UCI 0,77–0,85 {bodd} " + V + "; refleja la hemodinamia sistémica {dinic} " + V + ". Estenosis: VPS ≥ 180 cm/s y relación renal-aórtica ≥ 3,5 {zach} " + V + ".", "Igual. Un IR ≥ 0,70 se suele considerar elevado " + E + "."],
   ["Conclusión", "Patrón arterial normal, según el autor " + E + ": picos sistólicos definidos, diástole continua, IR cercano al límite superior de lo normal.", "Patrón normal, según el autor " + E + ". Comparar siempre con el lado contralateral."],
  ], [62, 168, 205]),
]
KEYS_VEX_ES = [
 "POCUS-VExUS (A2.19): el Doppler de la arteria renal normal muestra picos sistólicos definidos y diástole continua, con IR cercano a 0,6–0,7; el IR sube con la edad, la lesión renal aguda y la congestión. El grado VExUS usa la vena cava, las venas hepática, porta e intrarrenal, no la arteria.",
]

# ---------------------------------------------------------------- ENGLISH
SECS_VEX_EN = [
 ('pb',),
 ('h2', "A2.19.", "POCUS-VExUS: renal artery Doppler with a normal pattern (author's cases)"),
 ('p', "The following images are one photograph and three real videos taken by the author on 16 December 2026 with a GE Voluson S8 and a convex probe. Each caption keeps the name the author gave the image. The tool uses them as the reference for the normal renal artery Doppler pattern and compares them with images attached in the chat (image type \"VExUS\"). In the video library they are in the \"POCUS-VExUS\" window (QR codes at the end of the section). The top band of each screen, with the patient's data, was cropped out. " + PV),
 ('p', "Context: the VExUS protocol grades systemic venous congestion by combining the inferior vena cava with Doppler of the hepatic vein, portal vein and intrarenal vein {beau,bitar} " + V + ". The renal artery Doppler shown here is not part of that grading: it serves as the normal arterial reference and for the resistive index (RI) " + E + ". The tool does not give a VExUS grade from the renal artery."),
 ('fig', ('img', 'ref_vexus_sonda.jpg', 270), "Left: \"correct placement of a convex probe for kidney and renal artery ultrasound\". Right: frame from the video \"probe placement for left renal artery ultrasound\". Convex probe on the flank, with gel. The side of the left photograph was not stated by the author " + PV + "."),
 ('fig', ('img', 'ref_vexus_doppler.jpg', 340), "Left: \"right renal artery ultrasound, right costophrenic window, mid-axillary line\": color Doppler over the hilum and pulsed spectrum (sample volume 3.0 mm, angle 0, PRF 4.4 kHz, depth 90.8 mm; scale −40 to 100 cm/s). Right: \"color and pulsed Doppler of the renal artery with a normal pattern. VExUS protocol\" (depth 67.6 mm; spectrum above and below the baseline). Values read by eye from the video " + PV + "."),
 ('tab', 'A2.31', "Normal renal Doppler pattern in the author's cases, by side {zach,ohu,abe} " + E + ".",
  [["Parameter", "Right (fig. A2.28 left)", "Left (fig. A2.27 right) and fig. A2.28 right"],
   ["Window", "Right costophrenic, mid-axillary line.", "Left: only the probe placement on the flank is available; the side of image A2.28 right is not stated " + PV + "."],
   ["Color Doppler", "Box over the renal hilum: red and blue flow in the sinus, without wide aliasing or voids.", "Red and blue hilar flow, no signal-free areas " + PV + "."],
   ["Pulsed spectrum", "Sharp systolic peaks to ~55–60 cm/s and continuous diastolic flow (~20 cm/s) above the baseline; small signal below it (venous flow in the same sample) " + PV + ".", "Pulsatile spectrum above and below the baseline (hilar artery and vein in the same sample volume) " + PV + "."],
   ["RI (Pourcelot)", "By eye ≈ (60 − 20) / 60 ≈ 0.67; measure with calipers on the machine before using it " + PV + ".", "Cannot be read from the frame " + PV + "."],
   ["External references", "RI in healthy controls 0.60 ± 0.04 {ohu} " + V + "; RI rises with age and falls with GFR {abe} " + V + "; with acute kidney injury in ICU 0.77–0.85 {bodd} " + V + "; it reflects systemic hemodynamics {dinic} " + V + ". Stenosis: PSV ≥ 180 cm/s and renal-aortic ratio ≥ 3.5 {zach} " + V + ".", "Same. An RI ≥ 0.70 is usually considered elevated " + E + "."],
   ["Conclusion", "Normal arterial pattern, according to the author " + E + ": defined systolic peaks, continuous diastole, RI near the upper limit of normal.", "Normal pattern, according to the author " + E + ". Always compare with the contralateral side."],
  ], [62, 168, 205]),
]
KEYS_VEX_EN = [
 "POCUS-VExUS (A2.19): a normal renal artery Doppler shows defined systolic peaks and continuous diastole, with an RI near 0.6–0.7; RI rises with age, acute kidney injury and congestion. The VExUS grade uses the vena cava and the hepatic, portal and intrarenal veins, not the artery.",
]
