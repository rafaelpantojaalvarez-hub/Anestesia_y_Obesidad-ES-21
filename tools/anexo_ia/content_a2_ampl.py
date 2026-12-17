# -*- coding: utf-8 -*-
# Anexo IA, A2.13–A2.16 (v88, 14-dic-2026): criterios del analizador de imágenes v3 llevados al libro
# (ECG, radiografía de tórax ampliada, POCUS ampliado y ecografía abdominal). Mismo contenido que
# tools/agente/web/criterios_ampliados.py. Fuentes verificadas en PubMed el 14-dic-2026; umbrales no
# contrastados en el documento original llevan [PV]. Láminas de ECG: trazados sintéticos propios (laminas_ecg.py).
L = '<b>[L]</b>'; V = '<b>[V]</b>'; PV = '<b>[PV]</b>'; E = '<b>[E]</b>'

REFS_NEW = {
 'vgeld': ("Van Gelder IC, Rienstra M, Bunting KV et al.; ESC Scientific Document Group", "2024 ESC Guidelines for the management of atrial fibrillation developed in collaboration with the European Association for Cardio-Thoracic Surgery (EACTS). Eur Heart J. 2024;45(36):3314–414. doi:10.1093/eurheartj/ehae176"),
 'brug': ("Brugada J, Katritsis DG, Arbelo E et al.; ESC Scientific Document Group", "2019 ESC Guidelines for the management of patients with supraventricular tachycardia. Eur Heart J. 2020;41(5):655–720. doi:10.1093/eurheartj/ehz467"),
 'kusu': ("Kusumoto FM, Schoenfeld MH, Barrett C et al.", "2018 ACC/AHA/HRS guideline on the evaluation and management of patients with bradycardia and cardiac conduction delay. J Am Coll Cardiol. 2019;74(7):e51–156. doi:10.1016/j.jacc.2018.10.044"),
 'suraw': ("Surawicz B, Childers R, Deal BJ et al.", "AHA/ACCF/HRS recommendations for the standardization and interpretation of the electrocardiogram: part III: intraventricular conduction disturbances. J Am Coll Cardiol. 2009;53(11):976–81. doi:10.1016/j.jacc.2008.12.013"),
 'strau': ("Strauss DG, Selvester RH, Wagner GS", "Defining left bundle branch block in the era of cardiac resynchronization therapy. Am J Cardiol. 2011;107(6):927–34. doi:10.1016/j.amjcard.2010.11.010"),
 'stell': ("Stelling H, Kraus A, Grieb G et al.", "Artificial intelligence for biomedical diagnostics: diagnostic accuracy and reliability of multimodal large language models in electrocardiogram interpretation. Life (Basel). 2026;16(4):681. doi:10.3390/life16040681"),
 'jiangk': ("Jiang K, Adhikari J, Bernard GR", "Interpreting ECG images with multimodal large language models. Stud Health Technol Inform. 2026;336:959–63. doi:10.3233/SHTI260321"),
 'engel': ("Engelstein H, Ramon-Gonen R, Sabbag A et al.", "Effectiveness of the GPT-4o model in interpreting electrocardiogram images for cardiac diagnostics: diagnostic accuracy study. JMIR AI. 2025;4:e74426. doi:10.2196/74426"),
 'gille': ("Gillette J, Lu M, Heston TF", "Large language models perform at chance level in the diagnosis of pediatric pneumonia using chest radiographs. Cureus. 2025;17(9):e92596. doi:10.7759/cureus.92596"),
 'bank': ("Bankier AA, MacMahon H, Colby T et al.", "Fleischner Society: glossary of terms for thoracic imaging. Radiology. 2024;310(2):e232558. doi:10.1148/radiol.232558"),
 'robts': ("Roberts ME, Rahman NM, Maskell NA et al.", "British Thoracic Society guideline for pleural disease. Thorax. 2023;78(Suppl 3):s1–42. doi:10.1136/thorax-2022-219784"),
 'songd': ("Song DH, Choi JH, Lee JY", "Predicting acute aortic syndrome using aortic dissection detection risk score, D-dimer, and X-ray. Heliyon. 2023;9(10):e20578. doi:10.1016/j.heliyon.2023.e20578"),
 'volp': ("Volpicelli G, Gargani L, Zieleskiewicz L et al.", "International evidence-based recommendations for point-of-care lung ultrasound: 2025 focused update of the 2012 recommendations. Intensive Care Med. 2026;52(7):1415–46. doi:10.1007/s00134-026-08487-2"),
 'dhir': ("Dhir S et al.", "Point-of-care ultrasound: a vital tool for anesthesiologists in the perioperative and critical care settings. Cureus. 2024;16(8):e66908. doi:10.7759/cureus.66908"),
 'sivak': ("Sivakumar RK, Karmakar MK", "Spinal sonography and central neuraxial blocks. Best Pract Res Clin Anaesthesiol. 2023;37(2):209–42. doi:10.1016/j.bpa.2023.04.008"),
 'yokoe': ("Yokoe M, Hata J, Takada T et al.", "Tokyo Guidelines 2018: diagnostic criteria and severity grading of acute cholecystitis (with videos). J Hepatobiliary Pancreat Sci. 2018;25(1):41–54. doi:10.1002/jhbp.515"),
 'huangs': ("Huang SS, Lin KW, Liu KL et al.", "Diagnostic performance of ultrasound in acute cholecystitis: a systematic review and meta-analysis. World J Emerg Surg. 2023;18(1):54. doi:10.1186/s13017-023-00524-5"),
 'lucius': ("Lucius C et al.", "Ultrasound of bile ducts: an update on measurements, reference values, and their influencing factors. Diagnostics (Basel). 2025;15(7):919. doi:10.3390/diagnostics15070919"),
 'wanh': ("Wanhainen A, Van Herzeele I, Bastos Goncalves F et al.", "Editor's choice: European Society for Vascular Surgery (ESVS) 2024 clinical practice guidelines on the management of abdominal aorto-iliac artery aneurysms. Eur J Vasc Endovasc Surg. 2024;67(2):192–331. doi:10.1016/j.ejvs.2023.11.002"),
}

# ---------------------------------------------------------------- ESPAÑOL
SECS_ES = [
 ('pb',),
 ('h2', "A2.13.", "Electrocardiograma: lectura sistemática, arritmias supraventriculares y bloqueos"),
 ('p', "El analizador lee el ECG en el mismo orden que un cardiólogo y rellena cada paso antes de dar un diagnóstico (tabla A2.18); con esos datos la herramienta aplica reglas fijas y avisa cuando no coinciden con la lectura de la IA " + E + ". Los modelos multimodales de uso general aciertan solo el 52–65 % de las tareas de lectura del ECG, con su peor resultado en el ST-T y errores de 15–47 lpm al estimar la frecuencia {stell} " + V + "; mostrarles ejemplos rotulados mejora la exactitud {jiangk,engel} " + V + ". Por eso, con cada ECG la herramienta envía tres láminas de referencia sintéticas (figuras A2.17 a A2.19), dibujadas para este libro y rotuladas «no es el paciente» " + E + "."),
 ('tab', 'A2.18', "Lectura sistemática del ECG que sigue el analizador {suraw,kusu} " + V + ".",
  [["Paso", "Qué se mira", "Normal y alerta"],
   ["0. Calibración", "25 mm/s y 10 mm/mV; cuadro pequeño 40 ms, grande 200 ms; ¿tira de ritmo o 12 derivaciones?", "Con una sola derivación no se diagnostican bloqueos de rama, fasciculares ni el eje " + E + ". Sin cuadrícula, no dar milisegundos."],
   ["1. Frecuencia", "Regular: 300 / cuadros grandes entre dos R. Irregular: QRS en 10 s × 6.", "60–100 lpm. Contar, no estimar."],
   ["2. Ritmo R-R", "Regular; regularmente irregular (patrón que se repite); irregularmente irregular.", "Irregularmente irregular: FA, flutter con conducción variable o taquicardia auricular multifocal."],
   ["3. Ondas P", "¿Existen? Positivas en DII y negativas en aVR = sinusales. ¿Una por QRS? ¿P sin QRS? ¿Ocultas en la T?", "Más P que QRS = bloqueo; P ausentes con RR irregulares = FA."],
   ["4. PR", "Duración y si es constante, progresivo o sin relación.", "120–200 ms."],
   ["5. QRS", "Duración y morfología en V1 y V6.", "< 120 ms; 110–119 ms = incompleto; ≥ 120 ms = ancho."],
   ["6. Eje", "Polaridad del QRS en DI y aVF (y DII).", "DI + y aVF + = normal; rS profundo en DII, DIII y aVF orienta a < −45°."],
   ["7. ST-T y QT", "Solo si el hallazgo es evidente.", "Es donde más fallan los modelos: certeza baja {stell} " + V + "."],
  ], [70, 200, 165]),
 ('tab', 'A2.19', "Taquiarritmias supraventriculares y de QRS ancho {brug,vgeld} " + V + ".",
  [["Ritmo", "Criterios en el ECG", "No confundir con / conducta"],
   ["Taquicardia sinusal", "P sinusal antes de cada QRS, > 100 lpm, inicio y final graduales.", "Buscar la causa (dolor, hipovolemia, fiebre, anemia)."],
   ["Fibrilación auricular", "RR irregularmente irregulares, sin ondas P definidas (ondas f, mejor en V1); en la clínica, registro ≥ 30 s o ECG de 12 derivaciones.", "Artefacto. Con QRS ancho, rápido y cambiante: preexcitación, evitar bloqueantes del nodo AV. Con RR regulares y lentos: BAV completo."],
   ["Flutter auricular típico", "Ondas F en «dientes de sierra» a 250–350/min, negativas en DII, DIII y aVF, positivas en V1; con 2:1, QRS regular a ~150 lpm.", "Toda taquicardia regular estrecha a ~150 lpm es flutter 2:1 hasta buscar la segunda F."],
   ["TSV por reentrada", "Regular, QRS estrecho, 150–250 lpm, inicio y fin bruscos. TRNAV: P no visible o pseudo-r' en V1. TRAV: P retrógrada en el ST.", "RP largo: taquicardia auricular focal. Inestable: cardioversión."],
   ["Taquicardia auricular multifocal", "≥ 3 morfologías de P, PR variable, ritmo irregular.", "No es FA: hay P."],
   ["Taquicardia de QRS ancho", "QRS ≥ 120 ms, regular y rápida.", "Considerarla TV hasta demostrar lo contrario (disociación AV, capturas, fusiones, concordancia precordial)."],
  ], [85, 190, 160]),
 ('tab', 'A2.20', "Bloqueos auriculoventriculares {kusu} " + V + ".",
  [["Bloqueo", "Criterios en el ECG", "Importancia"],
   ["1.er grado", "PR > 200 ms constante; todas las P conducen.", "Habitualmente benigno."],
   ["2.º grado Mobitz I (Wenckebach)", "PR que se alarga latido a latido hasta una P bloqueada; el PR tras la pausa es el más corto; latidos agrupados.", "Suele ser nodal y benigno."],
   ["2.º grado Mobitz II", "PR constante en los latidos conducidos y una P bloqueada de repente, sin alargamiento previo; a menudo QRS ancho.", "Infrahisiano: riesgo de bloqueo completo; valorar marcapasos."],
   ["2:1", "Alterna una P conducida y otra bloqueada.", "No permite decir si es Mobitz I o II: «mecanismo indeterminado»; QRS ancho sugiere nivel bajo."],
   ["Avanzado o de alto grado", "≥ 2 P consecutivas bloqueadas con alguna conducción (3:1, 4:1).", "Alto riesgo."],
   ["3.er grado = completo", "Disociación AV: P regulares que «marchan» a través de los QRS; PR siempre distinto; escape regular estrecho (40–60 lpm) o ancho (20–40 lpm).", "Urgencia: marcapasos transcutáneo listo. No confundir con disociación isorrítmica (ventrículos ≥ aurículas)."],
  ], [95, 215, 125]),
 ('tab', 'A2.21', "Bloqueos de rama y fasciculares {suraw,strau} " + V + ".",
  [["Bloqueo", "Criterios en el ECG (12 derivaciones)", "Notas"],
   ["Rama izquierda (BRIHH)", "QRS ≥ 120 ms; R ancha con muesca o empastamiento en DI, aVL, V5–V6, sin q; QS o rS con S ancha en V1; ST-T opuesto.", "Strauss: QRS ≥ 140 ms (hombres) o ≥ 130 ms (mujeres) y muesca en ≥ 2 derivaciones. Enmascara la isquemia."],
   ["Rama derecha (BRDHH)", "QRS ≥ 120 ms; rsR' o rSR' («M») en V1–V2; S ancha y empastada en DI y V6.", "Incompleto: igual con QRS 110–119 ms."],
   ["Fascicular anterior izquierdo", "Eje −45° a −90°; qR en DI y aVL; rS en DII, DIII y aVF; QRS < 120 ms.", "Frecuente; aislado no exige estudio."],
   ["Fascicular posterior izquierdo", "Eje +90° a +180°; rS en DI y aVL; qR en DIII y aVF; QRS < 120 ms.", "Solo tras excluir sobrecarga del VD, TEP o biotipo delgado."],
   ["Bifascicular", "BRDHH más hemibloqueo anterior (o posterior) izquierdo.", "«Trifascicular» es un término desaconsejado: describir «bifascicular + BAV de 1.er grado»."],
  ], [95, 205, 135]),
 ('fig', ('img', 'ecg_ritmos.png', 300), "Lámina de referencia sintética del analizador: ritmo sinusal, taquicardia sinusal, fibrilación auricular, flutter 2:1, TSV por reentrada y taquicardia de QRS ancho (derivación DII, 25 mm/s, 10 mm/mV). Trazados generados para este libro; no son pacientes."),
 ('fig', ('img', 'ecg_bloqueos_av.png', 320), "Lámina de referencia sintética de los bloqueos auriculoventriculares: 1.er grado, Mobitz I, Mobitz II, 2:1 y completo; «P» marca las ondas P y «P×» las bloqueadas. Trazados generados para este libro."),
 ('fig', ('img', 'ecg_ramas.png', 435), "Lámina de referencia sintética de los bloqueos de rama y fasciculares (un latido en DI, aVF, V1 y V6): normal, rama izquierda, rama derecha, hemibloqueo anterior y posterior izquierdo y bifascicular. Trazados generados para este libro."),
 ('p', "En el paciente con obesidad el eje tiende a desviarse a la izquierda y el voltaje baja, y la FA es más frecuente con obesidad y SAOS " + E + ". Antes de anestesiar son alertas el Mobitz II, el 2:1 con QRS ancho, el bloqueo avanzado o completo, el bloqueo de rama alternante, la taquicardia de QRS ancho y la FA rápida o con preexcitación: avisar a cardiología y tener listos el marcapasos transcutáneo y los fármacos {kusu,brug} " + V + "."),

 ('h2', "A2.14.", "Radiografía de tórax: neumotórax, cardiomegalia, mediastino y masas"),
 ('p', "Esta sección amplía A2.8 a A2.11. La lectura sigue siempre el mismo orden: técnica (PA o AP, de pie o en decúbito, inspiración de 9–10 costillas posteriores, rotación), vía aérea y tubos, pulmones y pleura comparando ambos lados, corazón y mediastino, diafragmas y aire libre, y por último huesos, partes blandas y catéteres; las zonas que más se pasan por alto son los vértices, la región retrocardiaca, detrás de los diafragmas y los hilios " + E + ". Los modelos generales leen la placa con poca fiabilidad (en neumonía pediátrica, al nivel del azar {gille} " + V + "): por eso el analizador debe nombrar cada hallazgo y su localización (tabla A2.22)."),
 ('tab', 'A2.22', "Hallazgos de la radiografía de tórax que el analizador debe buscar activamente {bank,robts,songd} " + V + ".",
  [["Hallazgo", "Signos", "Trampas y conducta"],
   ["Neumotórax", "Línea pleural visceral fina sin trama pulmonar por fuera. En decúbito: seno costofrénico profundo e hiperlúcido, borde cardiaco o diafragma muy nítidos.", "Imitadores: pliegue cutáneo, borde escapular, bulla. La guía BTS 2023 decide más por síntomas y estabilidad que por tamaño (≥ 2 cm en el hilio = grande " + PV + ")."],
   ["Neumotórax a tensión", "Mediastino y tráquea desplazados al lado contrario, hemidiafragma aplanado, espacios intercostales anchos.", "Diagnóstico clínico: descomprimir sin esperar la placa."],
   ["Cardiomegalia", "Índice cardiotorácico > 0,50 en PA de pie con buena inspiración.", "En AP o decúbito el corazón se magnifica; la grasa pericárdica y la mala inspiración del obeso lo agrandan. Silueta en «garrafa»: pensar en derrame pericárdico y confirmar con ecografía."],
   ["Mediastino ensanchado o aorta anormal", "Mediastino superior > 8 cm en AP supino " + PV + ", botón aórtico grande, contorno aórtico ancho o irregular, acodamiento, tráquea o sonda desplazadas a la derecha, casquete apical izquierdo.", "En Song 2023 la placa tuvo sensibilidad del 89 % y especificidad del 81 % para síndrome aórtico agudo; una placa normal no descarta la disección: angio-TC."],
   ["Nódulo o masa", "Nódulo ≤ 3 cm; masa > 3 cm. Sospecha: bordes espiculados o lobulados, cavitación de pared gruesa, adenopatías, derrame, destrucción costal, «S» de Golden.", "Localizar con el signo de la silueta y el cervicotorácico. Imitadores: pezones, callos costales, cruces vasculares. Comparar con placas previas y TC."],
   ["Tubos y catéteres", "Punta del tubo endotraqueal unos 5 ± 2 cm sobre la carina " + PV + "; catéter central en vena cava superior; sonda gástrica bajo el diafragma.", "Tubo en el bronquio derecho: colapso izquierdo (A2.10)."],
  ], [80, 185, 170]),

 ('h2', "A2.15.", "POCUS: lectura sistemática ampliada"),
 ('p', "El analizador recorre cada estudio por pasos y compara con lo normal antes de clasificar (tabla A2.23). La actualización internacional de 2025 sobre ecografía pulmonar (83 enunciados de consenso) define los signos y sus límites como herramienta aislada {volp} " + V + "; las aplicaciones perioperatorias del anestesiólogo se resumen en Dhir 2024 {dhir} " + V + " y la ecografía del neuroeje en Sivakumar 2023 {sivak} " + V + ". Esta sección completa A2.2 a A2.6."),
 ('tab', 'A2.23', "Puntos de lectura que añade el analizador en cada tipo de POCUS {volp,dhir,sivak} " + V + ".",
  [["Estudio", "Lectura y signos clave", "Errores que se deben evitar"],
   ["Pulmonar", "Por zona: deslizamiento, líneas A, líneas B (≥ 3 por espacio = positivo), consolidación, derrame; modo M «orilla de mar» o «código de barras». Patrón B difuso con pleura fina = edema; con pleura irregular y zonas respetadas = SDRA o neumonía. Broncograma dinámico = neumonía.", "La sola falta de deslizamiento no es neumotórax (intubación selectiva, apnea, adherencias); el punto pulmonar lo confirma. Ver deslizamiento, líneas B o pulso pulmonar lo descarta bajo la sonda."],
   ["Cardiaco", "Ventana; contracción global del VI; tamaño del VD (< 2/3 del VI) y septo en «D»; pericardio; VCI.", "Derrame pericárdico: por delante de la aorta descendente; pleural: por detrás. La grasa epicárdica del obeso no es derrame. VCI < 2,1 cm con colapso > 50 % = presión baja " + PV + "."],
   ["Neuroeje", "Sacro (línea continua: el espacio craneal es L5–S1); paramediana oblicua con complejos posterior y anterior; transversa interlaminar («murciélago»).", "Sobre la apófisis espinosa solo hay sombra: mover la sonda. Profundidad solo con escala; en el obeso suele superar 6–7 cm " + PV + "."],
   ["Vía aérea", "Hioides, epiglotis, tiroides y cuerdas, membrana cricotiroidea, anillos en «collar de cuentas», esófago a la izquierda.", "Segunda interfaz brillante = tubo en el esófago. Deslizamiento unilateral tras intubar = intubación selectiva."],
   ["FAST / E-FAST", "Punta del hígado y receso subfrénico; en el lado izquierdo, entre bazo y diafragma; pelvis con vejiga llena; pericardio; pleura anterior y bases.", "Un FAST negativo no descarta sangrado; repetir si cambia la clínica. En el obeso baja la sensibilidad " + E + "."],
  ], [62, 205, 168]),

 ('h2', "A2.16.", "Ecografía abdominal: hígado, vías biliares, páncreas, aorta, vena cava, riñones y bazo"),
 ('p', "Para el anestesiólogo la ecografía abdominal responde preguntas concretas: ¿hay colecistitis, vía biliar dilatada, aneurisma, hidronefrosis, retención urinaria o líquido libre? La lectura identifica órgano y plano, tamaño, ecogenicidad comparada (hígado igual o más brillante que la corteza renal), contenido (anecoico, ecogénico con sombra o sólido) y Doppler (tabla A2.24) " + E + ". En la colecistitis, la ecografía tiene una sensibilidad del 71 % y una especificidad del 85 % {huangs} " + V + ". En la obesidad la penetración es pobre: sonda convexa de baja frecuencia, decúbito lateral y ventanas intercostales, y si el órgano no se ve, bajar la certeza y sugerir TC " + E + "."),
 ('tab', 'A2.24', "Ecografía abdominal: normal y patológico {yokoe,lucius,wanh} " + V + ".",
  [["Órgano", "Patológico", "Referencia y trampas"],
   ["Hígado", "Esteatosis: más brillante que la corteza renal, atenuación posterior, paredes portales y diafragma borrados. Cirrosis: superficie nodular, caudado grande, ascitis.", "Muy frecuente en el paciente bariátrico (MASLD); grados por visibilidad " + PV + "."],
   ["Vesícula", "Litiasis: foco móvil con sombra (vesícula llena de cálculos = pared-eco-sombra). Colecistitis (TG18): pared > 4 mm, distensión (> 8 × 4 cm), cálculo en el cuello, detritus, líquido pericolecístico, Murphy ecográfico.", "Barro: ecogénico sin sombra; pólipo: fijo y sin sombra. La pared gruesa aislada no es específica (ayuno corto, ascitis, insuficiencia cardiaca). La pérdida rápida de peso favorece la litiasis."],
   ["Vías biliares", "Colédoco dilatado («doble cañón», «demasiados tubos»); foco con sombra en su porción distal.", "Normal hasta ~6 mm (publicado 5–9 mm), mayor con la edad y tras colecistectomía; intrahepáticos < 2–3 mm {lucius} " + V + ". El gas oculta la coledocolitiasis."],
   ["Páncreas", "Aumentado e hipoecoico con líquido peripancreático; masa hipoecoica; conducto > 3 mm " + PV + ".", "A menudo tapado por gas, sobre todo en el obeso: TC si hay duda."],
   ["Aorta", "Aneurisma: diámetro ≥ 3,0 cm en corte transversal perpendicular; trombo mural; colgajo intimal = disección.", "Reparación electiva con ≥ 5,5 cm (hombres) o ≥ 5,0 cm (mujeres) {wanh} " + V + ". La ecografía no descarta rotura: angio-TC."],
   ["Vena cava inferior", "Dilatada sin colapso o colapsada.", "Interpretar con A2.5 y VExUS; poco fiable con neumoperitoneo y presión positiva " + L + "."],
   ["Riñones", "Hidronefrosis: pelvis y cálices dilatados que comunican (leve, moderada, grave con corteza adelgazada " + PV + "); litiasis con sombra; quiste anecoico con refuerzo.", "Longitud ~10–12 cm " + PV + ". No confundir con quistes parapiélicos ni con vejiga llena. Componente sólido: TC."],
   ["Bazo y vejiga", "Esplenomegalia (> 12–13 cm " + PV + "); hematoma o líquido perisplénico. Vejiga: volumen ≈ largo × ancho × alto × 0,52 " + PV + ".", "Retención urinaria posoperatoria con volumen alto (umbral habitual > 600 mL " + PV + ")."],
  ], [62, 200, 173]),
]
KEYS_ES = [
 "En el ECG, el analizador cuenta la frecuencia, mira la relación P-QRS y el PR antes de diagnosticar; BAV de 3.er grado y BAV completo son lo mismo; el 2:1 no se clasifica como Mobitz I ni II (tablas A2.18 a A2.21).",
 "Los bloqueos de rama, fasciculares y el eje necesitan 12 derivaciones; una tira de ritmo no basta.",
 "En la radiografía, buscar activamente neumotórax (también en decúbito), cardiomegalia real (PA de pie), mediastino ensanchado y masas; una placa normal no descarta disección (tabla A2.22).",
 "En la ecografía abdominal: litiasis con sombra, colecistitis por criterios TG18, colédoco según edad, aneurisma ≥ 3,0 cm y la hidronefrosis comunica cálices y pelvis (tabla A2.24).",
]

# ---------------------------------------------------------------- ENGLISH
SECS_EN = [
 ('pb',),
 ('h2', "A2.13.", "Electrocardiogram: systematic reading, supraventricular arrhythmias and blocks"),
 ('p', "The analyzer reads the ECG in the same order as a cardiologist and fills in each step before giving a diagnosis (table A2.18); with those data the tool applies fixed rules and warns when they do not match the AI reading " + E + ". General-purpose multimodal models get only 52–65% of ECG reading tasks right, with their worst result in the ST-T segment and errors of 15–47 bpm when estimating rate {stell} " + V + "; showing them labelled examples improves accuracy {jiangk,engel} " + V + ". For this reason, with each ECG the tool sends three synthetic reference plates (figures A2.17 to A2.19), drawn for this book and labelled \"not the patient\" " + E + "."),
 ('tab', 'A2.18', "Systematic ECG reading followed by the analyzer {suraw,kusu} " + V + ".",
  [["Step", "What is checked", "Normal and alert"],
   ["0. Calibration", "25 mm/s and 10 mm/mV; small box 40 ms, large box 200 ms; rhythm strip or 12 leads?", "Bundle-branch and fascicular blocks and the axis cannot be diagnosed from one lead " + E + ". No grid: give no milliseconds."],
   ["1. Rate", "Regular: 300 / large boxes between two R waves. Irregular: QRS in 10 s × 6.", "60–100 bpm. Count, do not estimate."],
   ["2. R-R rhythm", "Regular; regularly irregular (repeating pattern); irregularly irregular.", "Irregularly irregular: AF, flutter with variable conduction or multifocal atrial tachycardia."],
   ["3. P waves", "Present? Upright in II and inverted in aVR = sinus. One per QRS? P without QRS? Hidden in the T?", "More P than QRS = block; absent P with irregular RR = AF."],
   ["4. PR", "Duration and whether constant, progressive or unrelated.", "120–200 ms."],
   ["5. QRS", "Duration and morphology in V1 and V6.", "< 120 ms; 110–119 ms = incomplete; ≥ 120 ms = wide."],
   ["6. Axis", "QRS polarity in I and aVF (and II).", "I + and aVF + = normal; deep rS in II, III and aVF suggests < −45°."],
   ["7. ST-T and QT", "Only if the finding is obvious.", "Where models fail most: low certainty {stell} " + V + "."],
  ], [70, 200, 165]),
 ('tab', 'A2.19', "Supraventricular and wide-QRS tachyarrhythmias {brug,vgeld} " + V + ".",
  [["Rhythm", "ECG criteria", "Do not confuse with / action"],
   ["Sinus tachycardia", "Sinus P before every QRS, > 100 bpm, gradual onset and offset.", "Look for the cause (pain, hypovolemia, fever, anemia)."],
   ["Atrial fibrillation", "Irregularly irregular RR, no distinct P waves (f waves, best in V1); clinically, a ≥ 30 s strip or 12-lead ECG.", "Artifact. With fast, wide and changing QRS: pre-excitation, avoid AV-nodal blockers. With regular slow RR: complete AV block."],
   ["Typical atrial flutter", "\"Sawtooth\" F waves at 250–350/min, negative in II, III and aVF, positive in V1; with 2:1, regular QRS at ~150 bpm.", "Any regular narrow tachycardia at ~150 bpm is 2:1 flutter until the second F wave is sought."],
   ["Re-entrant SVT", "Regular, narrow QRS, 150–250 bpm, abrupt onset and offset. AVNRT: P not visible or pseudo-r' in V1. AVRT: retrograde P in the ST.", "Long RP: focal atrial tachycardia. Unstable: cardioversion."],
   ["Multifocal atrial tachycardia", "≥ 3 P morphologies, variable PR, irregular rhythm.", "Not AF: P waves are present."],
   ["Wide-QRS tachycardia", "QRS ≥ 120 ms, regular and fast.", "Treat as VT until proven otherwise (AV dissociation, capture, fusion, precordial concordance)."],
  ], [85, 190, 160]),
 ('tab', 'A2.20', "Atrioventricular blocks {kusu} " + V + ".",
  [["Block", "ECG criteria", "Significance"],
   ["First degree", "Constant PR > 200 ms; all P waves conducted.", "Usually benign."],
   ["Second degree Mobitz I (Wenckebach)", "PR lengthens beat by beat until a blocked P; the PR after the pause is the shortest; grouped beats.", "Usually nodal and benign."],
   ["Second degree Mobitz II", "Constant PR in conducted beats and a P that suddenly fails to conduct, without prior lengthening; often wide QRS.", "Infra-Hisian: risk of complete block; consider pacing."],
   ["2:1", "One conducted P alternates with one blocked P.", "Mobitz I vs II cannot be told: \"mechanism indeterminate\"; wide QRS suggests a low level."],
   ["Advanced or high grade", "≥ 2 consecutive blocked P waves with some conduction (3:1, 4:1).", "High risk."],
   ["Third degree = complete", "AV dissociation: regular P waves \"marching through\" the QRS; PR always different; regular narrow (40–60 bpm) or wide (20–40 bpm) escape.", "Emergency: transcutaneous pacing ready. Do not confuse with isorhythmic dissociation (ventricles ≥ atria)."],
  ], [95, 215, 125]),
 ('tab', 'A2.21', "Bundle-branch and fascicular blocks {suraw,strau} " + V + ".",
  [["Block", "ECG criteria (12 leads)", "Notes"],
   ["Left bundle branch (LBBB)", "QRS ≥ 120 ms; broad notched or slurred R in I, aVL, V5–V6, no q; QS or rS with broad S in V1; opposite ST-T.", "Strauss: QRS ≥ 140 ms (men) or ≥ 130 ms (women) and notching in ≥ 2 leads. Masks ischemia."],
   ["Right bundle branch (RBBB)", "QRS ≥ 120 ms; rsR' or rSR' (\"M\") in V1–V2; broad slurred S in I and V6.", "Incomplete: same with QRS 110–119 ms."],
   ["Left anterior fascicular", "Axis −45° to −90°; qR in I and aVL; rS in II, III and aVF; QRS < 120 ms.", "Common; isolated, needs no work-up."],
   ["Left posterior fascicular", "Axis +90° to +180°; rS in I and aVL; qR in III and aVF; QRS < 120 ms.", "Only after excluding RV strain, PE or slender build."],
   ["Bifascicular", "RBBB plus left anterior (or posterior) fascicular block.", "\"Trifascicular\" is discouraged: describe \"bifascicular + first-degree AV block\"."],
  ], [95, 205, 135]),
 ('fig', ('img', 'ecg_ritmos.png', 300), "Synthetic reference plate of the analyzer: sinus rhythm, sinus tachycardia, atrial fibrillation, 2:1 flutter, re-entrant SVT and wide-QRS tachycardia (lead II, 25 mm/s, 10 mm/mV). Tracings generated for this book; not patients."),
 ('fig', ('img', 'ecg_bloqueos_av.png', 320), "Synthetic reference plate of atrioventricular blocks: first degree, Mobitz I, Mobitz II, 2:1 and complete; \"P\" marks P waves and \"P×\" the blocked ones. Tracings generated for this book."),
 ('fig', ('img', 'ecg_ramas.png', 435), "Synthetic reference plate of bundle-branch and fascicular blocks (one beat in I, aVF, V1 and V6): normal, left bundle, right bundle, left anterior and posterior fascicular block and bifascicular block. Tracings generated for this book."),
 ('p', "In patients with obesity the axis tends to shift left and voltage drops, and AF is more frequent with obesity and OSA " + E + ". Before anesthesia, alerts are Mobitz II, 2:1 with wide QRS, advanced or complete block, alternating bundle-branch block, wide-QRS tachycardia and fast or pre-excited AF: inform cardiology and have transcutaneous pacing and drugs ready {kusu,brug} " + V + "."),

 ('h2', "A2.14.", "Chest radiograph: pneumothorax, cardiomegaly, mediastinum and masses"),
 ('p', "This section extends A2.8 to A2.11. Reading always follows the same order: technique (PA or AP, upright or supine, inspiration of 9–10 posterior ribs, rotation), airway and tubes, lungs and pleura comparing both sides, heart and mediastinum, diaphragms and free air, and finally bones, soft tissue and lines; the areas most often missed are the apices, the retrocardiac region, behind the diaphragms and the hila " + E + ". General models read the film with low reliability (in pediatric pneumonia, at chance level {gille} " + V + "): the analyzer must therefore name each finding and its location (table A2.22)."),
 ('tab', 'A2.22', "Chest radiograph findings the analyzer must actively look for {bank,robts,songd} " + V + ".",
  [["Finding", "Signs", "Pitfalls and action"],
   ["Pneumothorax", "Thin visceral pleural line with no lung markings beyond. Supine: deep lucent costophrenic sulcus, very sharp heart border or diaphragm.", "Mimics: skin fold, scapular border, bulla. BTS 2023 decides more by symptoms and stability than by size (≥ 2 cm at the hilum = large " + PV + ")."],
   ["Tension pneumothorax", "Mediastinum and trachea shifted to the opposite side, flattened hemidiaphragm, wide intercostal spaces.", "Clinical diagnosis: decompress without waiting for the film."],
   ["Cardiomegaly", "Cardiothoracic ratio > 0.50 on an upright PA film with good inspiration.", "On AP or supine films the heart is magnified; pericardial fat and poor inspiration in obesity enlarge it. \"Water-bottle\" silhouette: think of pericardial effusion and confirm with ultrasound."],
   ["Widened mediastinum or abnormal aorta", "Upper mediastinum > 8 cm on supine AP " + PV + ", large aortic knob, wide or irregular aortic contour, kinking, trachea or tube shifted right, left apical cap.", "In Song 2023 the film had 89% sensitivity and 81% specificity for acute aortic syndrome; a normal film does not exclude dissection: CT angiography."],
   ["Nodule or mass", "Nodule ≤ 3 cm; mass > 3 cm. Suspicion: spiculated or lobulated margins, thick-walled cavitation, lymph nodes, effusion, rib destruction, Golden \"S\".", "Localize with the silhouette and cervicothoracic signs. Mimics: nipples, rib callus, vessel crossings. Compare with prior films and CT."],
   ["Tubes and lines", "Endotracheal tube tip about 5 ± 2 cm above the carina " + PV + "; central line in the superior vena cava; gastric tube below the diaphragm.", "Tube in the right bronchus: left collapse (A2.10)."],
  ], [80, 185, 170]),

 ('h2', "A2.15.", "POCUS: extended systematic reading"),
 ('p', "The analyzer goes through each study step by step and compares it with normal before classifying (table A2.23). The 2025 international lung ultrasound update (83 consensus statements) defines the signs and their limits as a standalone tool {volp} " + V + "; the anesthesiologist's perioperative applications are summarized in Dhir 2024 {dhir} " + V + " and neuraxial ultrasound in Sivakumar 2023 {sivak} " + V + ". This section completes A2.2 to A2.6."),
 ('tab', 'A2.23', "Reading points the analyzer adds for each type of POCUS {volp,dhir,sivak} " + V + ".",
  [["Study", "Reading and key signs", "Errors to avoid"],
   ["Lung", "By zone: sliding, A-lines, B-lines (≥ 3 per space = positive), consolidation, effusion; M-mode \"seashore\" or \"barcode\". Diffuse B pattern with thin pleura = edema; with irregular pleura and spared areas = ARDS or pneumonia. Dynamic bronchogram = pneumonia.", "Absent sliding alone is not pneumothorax (selective intubation, apnea, adhesions); the lung point confirms it. Seeing sliding, B-lines or lung pulse rules it out under the probe."],
   ["Cardiac", "Window; global LV contraction; RV size (< 2/3 of LV) and \"D\" septum; pericardium; IVC.", "Pericardial effusion: in front of the descending aorta; pleural: behind it. Epicardial fat in obesity is not effusion. IVC < 2.1 cm with > 50% collapse = low pressure " + PV + "."],
   ["Neuraxis", "Sacrum (continuous line: the space above is L5–S1); paramedian oblique with posterior and anterior complexes; transverse interlaminar (\"flying bat\").", "Over the spinous process there is only shadow: move the probe. Depth only with a scale; in obesity often > 6–7 cm " + PV + "."],
   ["Airway", "Hyoid, epiglottis, thyroid and cords, cricothyroid membrane, rings as a \"string of beads\", esophagus on the left.", "Second bright interface = tube in the esophagus. Unilateral sliding after intubation = endobronchial intubation."],
   ["FAST / E-FAST", "Liver tip and subphrenic recess; on the left, between spleen and diaphragm; pelvis with full bladder; pericardium; anterior pleura and bases.", "A negative FAST does not exclude bleeding; repeat if the clinical picture changes. In obesity sensitivity drops " + E + "."],
  ], [62, 205, 168]),

 ('h2', "A2.16.", "Abdominal ultrasound: liver, bile ducts, pancreas, aorta, vena cava, kidneys and spleen"),
 ('p', "For the anesthesiologist, abdominal ultrasound answers concrete questions: is there cholecystitis, a dilated bile duct, an aneurysm, hydronephrosis, urinary retention or free fluid? Reading identifies organ and plane, size, comparative echogenicity (liver equal to or brighter than the renal cortex), content (anechoic, echogenic with shadow or solid) and Doppler (table A2.24) " + E + ". For cholecystitis, ultrasound has 71% sensitivity and 85% specificity {huangs} " + V + ". In obesity penetration is poor: low-frequency curvilinear probe, lateral decubitus and intercostal windows; if the organ is not seen, lower certainty and suggest CT " + E + "."),
 ('tab', 'A2.24', "Abdominal ultrasound: normal and pathological {yokoe,lucius,wanh} " + V + ".",
  [["Organ", "Pathological", "Reference and pitfalls"],
   ["Liver", "Steatosis: brighter than the renal cortex, posterior attenuation, blurred portal walls and diaphragm. Cirrhosis: nodular surface, large caudate, ascites.", "Very common in bariatric patients (MASLD); grades by visibility " + PV + "."],
   ["Gallbladder", "Stones: mobile focus with shadow (gallbladder full of stones = wall-echo-shadow). Cholecystitis (TG18): wall > 4 mm, distension (> 8 × 4 cm), stone in the neck, debris, pericholecystic fluid, sonographic Murphy.", "Sludge: echogenic without shadow; polyp: fixed, no shadow. Isolated thick wall is not specific (short fast, ascites, heart failure). Rapid weight loss favors stones."],
   ["Bile ducts", "Dilated common bile duct (\"double barrel\", \"too many tubes\"); shadowing focus in its distal part.", "Normal up to ~6 mm (published 5–9 mm), larger with age and after cholecystectomy; intrahepatic < 2–3 mm {lucius} " + V + ". Gas hides choledocholithiasis."],
   ["Pancreas", "Enlarged and hypoechoic with peripancreatic fluid; hypoechoic mass; duct > 3 mm " + PV + ".", "Often hidden by gas, especially in obesity: CT if in doubt."],
   ["Aorta", "Aneurysm: diameter ≥ 3.0 cm on a perpendicular transverse view; mural thrombus; intimal flap = dissection.", "Elective repair at ≥ 5.5 cm (men) or ≥ 5.0 cm (women) {wanh} " + V + ". Ultrasound does not exclude rupture: CT angiography."],
   ["Inferior vena cava", "Dilated without collapse or collapsed.", "Interpret with A2.5 and VExUS; unreliable with pneumoperitoneum and positive pressure " + L + "."],
   ["Kidneys", "Hydronephrosis: dilated pelvis and calyces that communicate (mild, moderate, severe with thin cortex " + PV + "); stone with shadow; anechoic cyst with enhancement.", "Length ~10–12 cm " + PV + ". Do not confuse with parapelvic cysts or a full bladder. Solid component: CT."],
   ["Spleen and bladder", "Splenomegaly (> 12–13 cm " + PV + "); hematoma or perisplenic fluid. Bladder: volume ≈ length × width × height × 0.52 " + PV + ".", "Postoperative urinary retention with a high volume (usual threshold > 600 mL " + PV + ")."],
  ], [62, 200, 173]),
]
KEYS_EN = [
 "On the ECG, the analyzer counts the rate and checks the P-QRS relation and PR before diagnosing; third-degree and complete AV block are the same; 2:1 is not classified as Mobitz I or II (tables A2.18 to A2.21).",
 "Bundle-branch and fascicular blocks and the axis need 12 leads; a rhythm strip is not enough.",
 "On the radiograph, actively look for pneumothorax (also supine), true cardiomegaly (upright PA), widened mediastinum and masses; a normal film does not exclude dissection (table A2.22).",
 "On abdominal ultrasound: stones cast a shadow, cholecystitis by TG18 criteria, bile duct by age, aneurysm ≥ 3.0 cm, and hydronephrosis connects calyces and pelvis (table A2.24).",
]

# A2.17 (v89): monitor multiparámetro y máquina de anestesia (content_a2_monitor.py)
from content_a2_monitor import REFS_MON, SECS_MON_ES, KEYS_MON_ES, SECS_MON_EN, KEYS_MON_EN
REFS_NEW.update(REFS_MON)
SECS_ES += SECS_MON_ES; KEYS_ES += KEYS_MON_ES
SECS_EN += SECS_MON_EN; KEYS_EN += KEYS_MON_EN

# A2.18 (v96): casos reales de referencia del autor (content_a2_fotos.py)
from content_a2_fotos import SECS_FOT_ES, KEYS_FOT_ES, SECS_FOT_EN, KEYS_FOT_EN
SECS_ES += SECS_FOT_ES; KEYS_ES += KEYS_FOT_ES
SECS_EN += SECS_FOT_EN; KEYS_EN += KEYS_FOT_EN

# A2.19 (v97): POCUS-VExUS, Doppler de la arteria renal normal (content_a2_vexus.py)
from content_a2_vexus import REFS_VEX, SECS_VEX_ES, KEYS_VEX_ES, SECS_VEX_EN, KEYS_VEX_EN
REFS_NEW.update(REFS_VEX)
SECS_ES += SECS_VEX_ES; KEYS_ES += KEYS_VEX_ES
SECS_EN += SECS_VEX_EN; KEYS_EN += KEYS_VEX_EN

# A2.20 (v98): más casos reales de monitoría del autor (content_a2_casos2.py)
from content_a2_casos2 import SECS_CAS2_ES, KEYS_CAS2_ES, SECS_CAS2_EN, KEYS_CAS2_EN
SECS_ES += SECS_CAS2_ES; KEYS_ES += KEYS_CAS2_ES
SECS_EN += SECS_CAS2_EN; KEYS_EN += KEYS_CAS2_EN
