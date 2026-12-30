/* Ventana azul «Medicación habitual del paciente y recomendaciones perioperatorias» (pedido del autor por voz, 28-dic-2026).
 * Va justo después de «Ingrese comorbilidades». Al tocar la barra salen los GRUPOS; al tocar un grupo salen enseguida sus CLASES de fármacos
 * (no medicamentos sueltos), cada una con su cuadrito: suspender / continuar / opcional / decisión individual / no verificado, el tiempo y la fuente.
 * Unificado el 28-dic-2026 con OpenEvidence y otra IA médica (comparación en project-files/medicacion_habitual/); decisiones del autor: metformina = omitir el día de la cirugía; GLP-1 = mostrar ambas posturas.
 * Es texto FIJO: no consulta al modelo y NO calcula dosis (ninguna cifra en mg ni mg/kg). Decisión del autor: seguir libro v107 y guías, y marcar lo que
 * no se pudo verificar. Fuentes: libro v107 (tabla 3.5, cap. 4, cap. 5, A1.10); Stop-or-Not (JAMA 2024); consenso británico 2025 GLP-1/SGLT2 (Anaesthesia 2025,
 * doi 10.1111/anae.16541); guía multisociedad GLP-1 2024; ACCP 2022 (antitrombóticos); AHA/ACC 2024 (doi 10.1161/CIR.0000000000001285); ASRA 5.ª ed. 2025.
 * marca: L = libro v107; G = guía leída en la fuente; PV = por verificar (no confirmado por los autores). */
(function () {
  'use strict';
  var CON = { S: 'suspender', C: 'continuar', O: 'opcional', I: 'individual', N: 'noverificado' };

  var G = [
    { id: 'hta', es: 'Antihipertensivos', en: 'Antihypertensives', cl: [
      { es: 'ARA-II e IECA', en: 'ARBs and ACE inhibitors', x_es: 'ARA-II: losartán, valsartán, candesartán, irbesartán, telmisartán, olmesartán; IECA: captopril, enalapril, lisinopril, ramipril, perindopril', x_en: 'ARBs: losartan, valsartan, candesartan, irbesartan, telmisartan, olmesartan; ACE inhibitors: captopril, enalapril, lisinopril, ramipril, perindopril', c: 'O',
        t_es: 'Omitir la dosis de la mañana (≈ 24 h) o continuar: ambas son válidas', t_en: 'Skip the morning dose (≈ 24 h) or continue: both are acceptable',
        n_es: 'Stop-or-Not (JAMA 2024): sin diferencias en desenlaces mayores; SPACE (Eur Heart J 2024): suspender no redujo la lesión miocárdica y hubo más hipertensión. Omitir reduce la hipotensión en la inducción: favorecerlo en cirugía mayor con riesgo de hipotensión o lesión renal; continuar en insuficiencia cardíaca con fracción reducida o hipertensión de difícil control. Reiniciar cuando esté estable y euvolémico.',
        n_en: 'Stop-or-Not (JAMA 2024): no difference in major outcomes; SPACE (Eur Heart J 2024): stopping did not reduce myocardial injury and caused more hypertension. Skipping lowers hypotension at induction: favor it in major surgery with risk of hypotension or kidney injury; continue in heart failure with reduced ejection fraction or hard-to-control hypertension. Restart once stable and euvolemic.',
        f: 'Libro v107 3.5 y 4.1; Stop-or-Not 2024; SPACE 2024 (doi 10.1093/eurheartj/ehad716); Am J Med 2026', m: 'G' },
      { es: 'Sacubitrilo/valsartán (ARNI)', en: 'Sacubitril/valsartan (ARNI)', c: 'I', t_es: 'Decisión individual con cardiología', t_en: 'Individual decision with cardiology',
        n_es: 'Pocos datos específicos; se extrapola de los ARA-II. Riesgo de hipotensión y vasoplegia.', n_en: 'Few specific data; extrapolated from ARBs. Risk of hypotension and vasoplegia.', f: 'Am J Med 2026 (doi 10.1016/j.amjmed.2026.01.013)', m: 'G' },
      { es: 'Betabloqueadores', en: 'Beta-blockers', x_es: 'metoprolol, atenolol, bisoprolol, carvedilol, nebivolol, propranolol, labetalol', x_en: 'metoprolol, atenolol, bisoprolol, carvedilol, nebivolol, propranolol, labetalol', c: 'C', t_es: 'Continuar, incluida la mañana de la cirugía', t_en: 'Continue, including the morning of surgery',
        n_es: 'No iniciar uno nuevo el día previo ni sin titulación. Si el ayuno es prolongado, valorar la vía intravenosa.', n_en: 'Do not start a new one the day before or without titration. With prolonged fasting, consider the intravenous route.', f: 'Libro v107 3.5; coinciden las 3 fuentes', m: 'L' },
      { es: 'Calcioantagonistas', en: 'Calcium channel blockers', x_es: 'dihidropiridinas: amlodipino, nifedipino, felodipino; no dihidropiridinas: diltiazem, verapamilo', x_en: 'dihydropyridines: amlodipine, nifedipine, felodipine; non-dihydropyridines: diltiazem, verapamil', c: 'C', t_es: 'Continuar (pueden darse)', t_en: 'Continue (may be given)',
        n_es: 'Diltiazem y verapamilo: vigilar bradicardia y bloqueo AV, sobre todo con betabloqueador.', n_en: 'Diltiazem and verapamil: watch for bradycardia and AV block, especially with a beta-blocker.', f: 'Libro v107 cap. 4; coinciden las 3 fuentes', m: 'L' },
      { es: 'Clonidina (agonista α2 central)', en: 'Clonidine (central α2 agonist)', c: 'C', t_es: 'Continuar', t_en: 'Continue',
        n_es: 'Suspenderla de golpe causa hipertensión de rebote.', n_en: 'Stopping it abruptly causes rebound hypertension.', f: 'OpenEvidence (sin cita primaria)', m: 'PV' },
      { es: 'Diuréticos', en: 'Diuretics', x_es: 'furosemida, torasemida, hidroclorotiazida, clortalidona, indapamida', x_en: 'furosemide, torsemide, hydrochlorothiazide, chlorthalidone, indapamide', c: 'S', t_es: 'Omitir la mañana de la cirugía', t_en: 'Skip on the morning of surgery',
        n_es: 'Controlar el potasio. En insuficiencia cardíaca con congestión, individualizar y puede continuarse.', n_en: 'Check potassium. In heart failure with congestion, individualize; it may be continued.', f: 'Libro v107 3.5; OpenEvidence y tabla B', m: 'L' },
      { es: 'Antagonistas de la aldosterona (espironolactona, eplerenona)', en: 'Mineralocorticoid antagonists (spironolactone, eplerenone)', c: 'S', t_es: 'Omitir la mañana de la cirugía', t_en: 'Skip on the morning of surgery',
        n_es: 'Riesgo de hiperpotasemia e hipovolemia; controlar potasio y creatinina antes de reanudar.', n_en: 'Risk of hyperkalemia and hypovolemia; check potassium and creatinine before restarting.', f: 'OpenEvidence (sin cita primaria)', m: 'PV' }
    ] },
    { id: 'dm', es: 'Hipoglicemiantes e insulinas', en: 'Glucose-lowering drugs and insulins', cl: [
      { es: 'Metformina', en: 'Metformin', x_es: 'biguanida: metformina, sola o combinada con inhibidores de DPP-4 o de SGLT2', x_en: 'biguanide: metformin, alone or combined with DPP-4 or SGLT2 inhibitors', c: 'S', t_es: 'Omitir el día de la cirugía (decisión del autor)', t_en: 'Skip on the day of surgery (author’s decision)',
        n_es: 'Reiniciar con tolerancia oral y función renal estable. Si se usa contraste y la eGFR es menor de 60: omitir ese día y 48 h después. La guía británica CPOC la continúa; el libro y la ADA la omiten el día de la cirugía.',
        n_en: 'Restart with oral tolerance and stable kidney function. If contrast is used and eGFR is below 60: skip that day and the next 48 h. The UK CPOC guidance continues it; the book and ADA skip it on the day of surgery.',
        f: 'Libro v107 3.5; ADA/CPOC en BJA Education 2024 (PMC11293569)', m: 'G' },
      { es: 'Sulfonilureas y glinidas', en: 'Sulfonylureas and glinides', x_es: 'glibenclamida, glimepirida, glipizida, gliclazida; repaglinida, nateglinida', x_en: 'glibenclamide, glimepiride, glipizide, gliclazide; repaglinide, nateglinide', c: 'S', t_es: 'Omitir el día de la cirugía, incluida la dosis de la mañana', t_en: 'Skip on the day of surgery, including the morning dose',
        n_es: 'Riesgo de hipoglucemia con el ayuno. Considerar suspender desde la víspera si el ayuno será prolongado, hay insuficiencia renal o se usa glibenclamida.', n_en: 'Risk of hypoglycemia while fasting. Consider stopping from the day before if fasting will be prolonged, with kidney failure, or with glibenclamide.',
        f: 'ADA y CPOC en BJA Education 2024 (PMC11293569); tabla B', m: 'G' },
      { es: 'Inhibidores de DPP-4', en: 'DPP-4 inhibitors', x_es: 'sitagliptina, vildagliptina, linagliptina, saxagliptina, alogliptina', x_en: 'sitagliptin, vildagliptin, linagliptin, saxagliptin, alogliptin', c: 'O', t_es: 'Pueden continuarse u omitirse el día de la cirugía', t_en: 'May be continued or skipped on the day of surgery',
        n_es: 'La ADA los omite; la CPOC los continúa. Bajo riesgo de hipoglucemia.', n_en: 'ADA skips them; CPOC continues them. Low risk of hypoglycemia.', f: 'ADA y CPOC en BJA Education 2024 (PMC11293569)', m: 'G' },
      { es: 'Pioglitazona (tiazolidinedionas)', en: 'Pioglitazone (thiazolidinediones)', c: 'O', t_es: 'Pueden continuarse u omitirse el día de la cirugía', t_en: 'May be continued or skipped on the day of surgery',
        n_es: 'La ADA las omite; la CPOC las continúa. Retención de líquidos.', n_en: 'ADA skips them; CPOC continues them. Fluid retention.', f: 'ADA y CPOC en BJA Education 2024 (PMC11293569)', m: 'G' },
      { es: 'Inhibidores de SGLT2', en: 'SGLT2 inhibitors', x_es: 'empagliflozina, dapagliflozina, canagliflozina, ertugliflozina', x_en: 'empagliflozin, dapagliflozin, canagliflozin, ertugliflozin', c: 'S', t_es: 'Suspender 3 días antes (ertugliflozina: 4 días)', t_en: 'Stop 3 days before (ertugliflozin: 4 days)',
        n_es: 'Riesgo de cetoacidosis euglucémica. El consenso SPAQI 2026 adapta la pauta según diabetes y comorbilidad; el consenso británico 2025 acepta omitirlos el día previo y el de la cirugía; la ADA pide 72–96 h y la CPOC 48 h. Con dieta de reducción hepática, desde que empieza. Reiniciar con ingesta normal y sin cetosis.',
        n_en: 'Risk of euglycemic ketoacidosis. The 2026 SPAQI consensus adapts the plan to diabetes and comorbidity; the 2025 UK consensus accepts omitting them the day before and the day of surgery; ADA asks for 72–96 h and CPOC for 48 h. With a liver-reduction diet, stop when it starts. Restart with normal intake and no ketosis.',
        f: 'Libro v107 3.5 y A4.1; FDA; SPAQI 2026 (doi 10.1016/j.bja.2026.02.031); Anaesthesia 2025', m: 'G' },
      { es: 'Agonistas GLP-1 y GIP/GLP-1 (semaglutida, tirzepatida…)', en: 'GLP-1 and GIP/GLP-1 agonists (semaglutide, tirzepatide…)', x_es: 'GLP-1: semaglutida, liraglutida, dulaglutida, exenatida, lixisenatida; GIP/GLP-1: tirzepatida; retatrutida (en investigación, no aprobada)', x_en: 'GLP-1: semaglutide, liraglutide, dulaglutide, exenatide, lixisenatide; GIP/GLP-1: tirzepatide; retatrutide (investigational, not approved)', c: 'I',
        t_es: 'Dos posturas: no suspender y estratificar el riesgo, o suspender (semanales 1 semana antes, diarios el día previo)', t_en: 'Two positions: do not stop and stratify risk, or stop (weekly 1 week before, daily the day before)',
        n_es: 'Postura A (guía multisociedad 2024, consenso británico 2025, libro v107 cap. 5): no suspender de rutina; dieta líquida 24 h en dosis altas, ayuno estándar y ecografía gástrica si hay síntomas o sospecha de residuo; diferir la cirugía electiva en escalada de dosis (4–8 semanas) o con náuseas, vómito o dolor abdominal. Postura B (ASA 2023, citada por la AHA/ACC 2024): semanales 1 semana antes y diarios el día previo. La ADA omite el día de la cirugía; la CPOC continúa. Decide el especialista con el cirujano y el médico tratante.',
        n_en: 'Position A (2024 multisociety guidance, 2025 UK consensus, book v107 ch. 5): do not stop routinely; liquid diet for 24 h in high doses, standard fasting and gastric ultrasound if symptoms or suspected residue; defer elective surgery during dose escalation (4–8 weeks) or with nausea, vomiting or abdominal pain. Position B (ASA 2023, cited by AHA/ACC 2024): weekly 1 week before and daily the day before. ADA skips it on the day of surgery; CPOC continues. The specialist decides with the surgeon and the treating physician.',
        f: 'Libro v107 cap. 5; multisociedad 2024; Anaesthesia 2025; ASA 2023; BJA Education 2024', m: 'G' },
      { es: 'Insulina basal de acción prolongada', en: 'Long-acting basal insulin', x_es: 'glargina, detemir, degludec', x_en: 'glargine, detemir, degludec', c: 'I', t_es: 'Reducir a ≈ 75–80 % de la dosis (noche previa o mañana de la cirugía)', t_en: 'Reduce to ≈ 75–80% of the dose (night before or morning of surgery)',
        n_es: 'Equivale a la reducción de 20–25 % del libro. Nunca suspenderla del todo en diabetes tipo 1; con bomba de insulina mantener la basal. Ajustar según el protocolo institucional.', n_en: 'Equals the 20–25% reduction in the book. Never stop it completely in type 1 diabetes; with an insulin pump keep the basal rate. Adjust per institutional protocol.',
        f: 'Libro v107 3.5; BJA Education 2024 (PMC11293569)', m: 'G' },
      { es: 'Insulina NPH o mezclas', en: 'NPH or premixed insulin', x_es: 'NPH humana; mezclas 70/30', x_en: 'human NPH; 70/30 premixes', c: 'I', t_es: 'Dar la mitad (50 %) de la dosis de la mañana de la cirugía', t_en: 'Give half (50%) of the morning dose on the day of surgery',
        n_es: 'Las mezclas suelen requerir cambiar a un esquema basal ajustado o a infusión intravenosa en cirugía mayor. Vigilar la glucemia.', n_en: 'Premixes often need a switch to an adjusted basal regimen or an intravenous infusion in major surgery. Monitor glucose.',
        f: 'BJA Education 2024 (PMC11293569); indicado por el autor', m: 'G' },
      { es: 'Insulina regular, rápida o prandial', en: 'Regular, rapid-acting or prandial insulin', x_es: 'regular humana; análogos rápidos: lispro, aspart, glulisina', x_en: 'human regular; rapid-acting analogues: lispro, aspart, glulisine', c: 'S', t_es: 'No aplicarla mientras esté en ayuno', t_en: 'Do not give it while fasting',
        n_es: 'Corregir la hiperglucemia en quirófano según protocolo.', n_en: 'Correct hyperglycemia in the operating room per protocol.', f: 'Libro v107 3.5; coinciden las 3 fuentes', m: 'L' }
    ] },
    { id: 'ap', es: 'Antiagregantes plaquetarios', en: 'Antiplatelet drugs', cl: [
      { es: 'Aspirina', en: 'Aspirin', x_es: 'ácido acetilsalicílico', x_en: 'acetylsalicylic acid', c: 'C', t_es: 'Cirugía cardíaca: continuar. Cirugía no cardíaca: continuar; solo en neurocirugía, columna u ojo posterior (donde un sangrado mínimo es crítico), con riesgo trombótico bajo y sin stent: suspender 5–7 días antes', t_en: 'Cardiac surgery: continue. Noncardiac surgery: continue; only in neurosurgery, spine or posterior eye surgery (where minimal bleeding is critical), with low thrombotic risk and no stent: stop 5–7 days before',
        n_es: 'Solo en cirugía donde un sangrado mínimo es crítico (neurocirugía, columna, ojo posterior) y con riesgo trombótico bajo y sin stent reciente: suspender 5–7 días antes.', n_en: 'Only where minimal bleeding is critical (neurosurgery, spine, posterior eye) with low thrombotic risk and no recent stent: stop 5–7 days before.',
        f: 'ACCP 2022 (resumen); coinciden las 3 fuentes', m: 'G' },
      { es: 'Inhibidores P2Y12', en: 'P2Y12 inhibitors', x_es: 'clopidogrel, prasugrel, ticagrelor', x_en: 'clopidogrel, prasugrel, ticagrelor', c: 'I', t_es: 'Clopidogrel 5 días; ticagrelor 3–5 días; prasugrel 7 días antes',
        t_en: 'Clopidogrel 5 days; ticagrelor 3–5 days; prasugrel 7 days before',
        n_es: 'Solo con aval del cardiólogo. Con stent coronario reciente o síndrome coronario agudo no suspender sin cardiología; el plazo para cirugía electiva tras un stent lo define cardiología (las fuentes difieren). Reiniciar en 24 h si hay hemostasia.',
        n_en: 'Only with cardiologist approval. With a recent coronary stent or acute coronary syndrome do not stop without cardiology; the wait for elective surgery after a stent is set by cardiology (sources differ). Restart within 24 h if hemostasis is secure.',
        f: 'ACCP 2022 (resumen); OpenEvidence y tabla B', m: 'G' },
      { es: 'Dipiridamol y cilostazol', en: 'Dipyridamole and cilostazol', c: 'I', t_es: 'Individualizar: cilostazol ≈ 2 días antes; dipiridamol el día del procedimiento', t_en: 'Individualize: cilostazol ≈ 2 days before; dipyridamole on the day of the procedure',
        n_es: 'Evidencia limitada; pueden continuarse en procedimientos de bajo riesgo.', n_en: 'Limited evidence; may be continued in low-risk procedures.', f: 'Tabla B (sin cita primaria)', m: 'PV' }
    ] },
    { id: 'ac', es: 'Anticoagulantes', en: 'Anticoagulants', cl: [
      { es: 'Anticoagulantes orales directos (apixabán, rivaroxabán, edoxabán, dabigatrán)', en: 'Direct oral anticoagulants (apixaban, rivaroxaban, edoxaban, dabigatran)', c: 'S',
        t_es: 'Suspender 24–48 h según el riesgo de sangrado (1 día riesgo bajo o moderado, 2 días alto); con bloqueo neuroaxial, 72 h',
        t_en: 'Stop 24–48 h by bleeding risk (1 day low or moderate, 2 days high); with neuraxial block, 72 h',
        n_es: 'Sin terapia puente. Dabigatrán con filtrado menor de 50 mL/min: 3–4 días (otras fuentes: 2 días riesgo bajo, 4 alto; 4–6 días con neuroaxial). Reinicio: 24 h (riesgo bajo) o 48–72 h (alto). La cifra de 72 h para bloqueo neuroaxial viene de ASRA y no se pudo confirmar en el texto completo. En el posoperatorio bariátrico agudo el libro no usa ACOD en las primeras 4 semanas (A1.10).',
        n_en: 'No bridging. Dabigatran with filtration under 50 mL/min: 3–4 days (other sources: 2 days low risk, 4 high; 4–6 days with neuraxial). Restart: 24 h (low risk) or 48–72 h (high). The 72 h figure for neuraxial block comes from ASRA and could not be confirmed in the full text. In the acute bariatric postoperative period the book does not use DOACs in the first 4 weeks (A1.10).',
        f: 'ACCP 2022 y CHEST 2023 (doi 10.1016/j.chest.2022.11.032); PAUSE; ASRA 2025 (72 h por confirmar); libro v107 cap. 4 y A1.10', m: 'G' },
      { es: 'Heparinas de bajo peso molecular', en: 'Low-molecular-weight heparins', x_es: 'enoxaparina, nadroparina (fraxiparina), dalteparina, bemiparina', x_en: 'enoxaparin, nadroparin (Fraxiparine), dalteparin, bemiparin', c: 'S',
        t_es: 'Última dosis profiláctica ≥ 12 h antes y terapéutica ≥ 24 h antes', t_en: 'Last prophylactic dose ≥ 12 h and therapeutic dose ≥ 24 h before',
        n_es: 'Coinciden las tres fuentes y ASRA para el bloqueo neuroaxial. Con filtrado menor de 30 mL/min alargar el intervalo o usar heparina no fraccionada. Reinicio: profiláctica 6–12 h tras la cirugía; terapéutica 24 h (riesgo bajo) o 48–72 h (alto). La enoxaparina profiláctica por IMC está en el libro (cap. 17).',
        n_en: 'The three sources and ASRA agree for neuraxial block. With filtration under 30 mL/min lengthen the interval or use unfractionated heparin. Restart: prophylactic 6–12 h after surgery; therapeutic 24 h (low risk) or 48–72 h (high). Prophylactic enoxaparin by BMI is in the book (ch. 17).',
        f: 'ACCP 2022; OpenEvidence y tabla B (BJH 2024, sin abrir); ASRA 2025 (por confirmar)', m: 'PV' },
      { es: 'Heparina no fraccionada', en: 'Unfractionated heparin', x_es: 'heparina sódica', x_en: 'unfractionated (sodium) heparin', c: 'S', t_es: 'Intravenosa: suspender 4–6 h antes; subcutánea profiláctica: última dosis 8–12 h antes', t_en: 'Intravenous: stop 4–6 h before; prophylactic subcutaneous: last dose 8–12 h before',
        n_es: 'Confirmar el tiempo de tromboplastina parcial si fue dosis terapéutica. De elección en insuficiencia renal grave.', n_en: 'Confirm partial thromboplastin time if a therapeutic dose was used. Preferred in severe kidney failure.', f: 'OpenEvidence y tabla B (sin abrir la cita)', m: 'PV' },
      { es: 'Fondaparinux', en: 'Fondaparinux', c: 'S', t_es: 'Profiláctico 1–2 días antes; terapéutico ≥ 3 días antes', t_en: 'Prophylactic 1–2 days before; therapeutic ≥ 3 days before',
        n_es: 'Eliminación renal y vida media larga sin antídoto específico: alargar con filtrado bajo o cambiar a heparina no fraccionada.', n_en: 'Renal elimination and long half-life with no specific antidote: lengthen with low filtration or switch to unfractionated heparin.', f: 'OpenEvidence y tabla B (sin abrir la cita)', m: 'PV' },
      { es: 'Antagonistas de la vitamina K (warfarina)', en: 'Vitamin K antagonists (warfarin)', x_es: 'warfarina, acenocumarol', x_en: 'warfarin, acenocoumarol', c: 'S', t_es: 'Suspender al menos 5 días antes', t_en: 'Stop at least 5 days before',
        n_es: 'Meta de INR menor de 1,5 el día previo. Puente con heparina solo si el riesgo trombótico es muy alto (válvula mecánica mitral, trombosis o ictus reciente, fibrilación auricular de alto riesgo); el puente aumentó el sangrado mayor. Reiniciar a las 12–24 h si hay hemostasia. En procedimientos menores puede continuarse.',
        n_en: 'Target INR below 1.5 the day before. Heparin bridging only if thrombotic risk is very high (mechanical mitral valve, recent thrombosis or stroke, high-risk atrial fibrillation); bridging increased major bleeding. Restart at 12–24 h if hemostasis is secure. In minor procedures it may be continued.',
        f: 'ACCP 2022; CHEST 2023; coinciden las 3 fuentes', m: 'G' }
    ] },
    { id: 'br', es: 'Broncodilatadores y asma', en: 'Bronchodilators and asthma', cl: [
      { es: 'Broncodilatadores y corticoides inhalados (salbutamol, formoterol, salmeterol, budesonida, fluticasona, tiotropio)', en: 'Inhaled bronchodilators and corticosteroids (salbutamol, formoterol, salmeterol, budesonide, fluticasone, tiotropium)', c: 'C', t_es: 'Continuar, incluida la mañana de la cirugía',
        t_en: 'Continue, including the morning of surgery',
        n_es: 'Una dosis de salbutamol antes de la inducción si hay síntomas o hiperreactividad. Si el asma está mal controlada, valorar posponer la cirugía electiva.', n_en: 'A dose of salbutamol before induction if there are symptoms or hyperreactivity. If asthma is poorly controlled, consider postponing elective surgery.',
        f: 'Coinciden OpenEvidence y tabla B (sin cita primaria)', m: 'PV' },
      { es: 'Montelukast', en: 'Montelukast', x_es: 'antagonista del receptor de leucotrienos', x_en: 'leukotriene receptor antagonist', c: 'C', t_es: 'Continuar', t_en: 'Continue', n_es: 'Omitir solo si no hay vía oral.', n_en: 'Skip only if oral route is not possible.', f: 'Coinciden OpenEvidence y tabla B (sin cita primaria)', m: 'PV' },
      { es: 'Teofilina', en: 'Theophylline', c: 'I', t_es: 'Individualizar; puede omitirse el día de la cirugía', t_en: 'Individualize; may be skipped on the day of surgery',
        n_es: 'Margen terapéutico estrecho, taquiarritmias e interacciones (quinolonas, macrólidos). Valorar niveles.', n_en: 'Narrow therapeutic window, tachyarrhythmias and interactions (quinolones, macrolides). Consider levels.', f: 'Coinciden OpenEvidence y tabla B (sin cita primaria)', m: 'PV' }
    ] },
    { id: 'ca', es: 'Antiarrítmicos y digoxina', en: 'Antiarrhythmics and digoxin', cl: [
      { es: 'Antiarrítmicos', en: 'Antiarrhythmics', x_es: 'clase I: flecainida, propafenona; clase III: amiodarona, sotalol, dronedarona, dofetilida; también betabloqueadores (metoprolol, propranolol, bisoprolol) y calcioantagonistas no dihidropiridínicos (diltiazem, verapamilo)', x_en: 'class I: flecainide, propafenone; class III: amiodarone, sotalol, dronedarone, dofetilide; also beta-blockers (metoprolol, propranolol, bisoprolol) and non-dihydropyridine calcium channel blockers (diltiazem, verapamil)', c: 'C', t_es: 'Continuar con vigilancia', t_en: 'Continue with monitoring',
        n_es: 'Controlar QT, potasio, magnesio y función renal; sotalol y dofetilida con filtrado bajo. Flecainida y propafenona solo sin cardiopatía estructural. Amiodarona: bradicardia e hipotensión; suspenderla pocos días antes no sirve por su vida media larga.',
        n_en: 'Monitor QT, potassium, magnesium and kidney function; sotalol and dofetilide with low filtration. Flecainide and propafenone only without structural heart disease. Amiodarone: bradycardia and hypotension; stopping it a few days before is useless given its long half-life.',
        f: 'Coinciden OpenEvidence y tabla B (sin cita primaria)', m: 'PV' },
      { es: 'Digoxina', en: 'Digoxin', x_es: 'glucósido cardíaco: digoxina', x_en: 'cardiac glycoside: digoxin', c: 'C', t_es: 'Continuar con vigilancia', t_en: 'Continue with monitoring',
        n_es: 'Verificar potasio, función renal y niveles si se sospecha toxicidad.', n_en: 'Check potassium, kidney function and levels if toxicity is suspected.', f: 'Coinciden OpenEvidence y tabla B (sin cita primaria)', m: 'PV' }
    ] },
    { id: 'ot', es: 'Otros medicamentos', en: 'Other medications', cl: [
      { es: 'Estatinas', en: 'Statins', x_es: 'atorvastatina, rosuvastatina, simvastatina, pravastatina', x_en: 'atorvastatin, rosuvastatin, simvastatin, pravastatin', c: 'C', t_es: 'Continuar', t_en: 'Continue', n_es: '', n_en: '', f: 'AHA/ACC 2024 (detalle por confirmar); ninguna de las dos tablas lo cubre', m: 'PV' },
      { es: 'Corticoides sistémicos crónicos', en: 'Chronic systemic corticosteroids', x_es: 'prednisona, prednisolona, metilprednisolona, dexametasona, hidrocortisona', x_en: 'prednisone, prednisolone, methylprednisolone, dexamethasone, hydrocortisone', c: 'C', t_es: 'Continuar sin suspender de golpe; el especialista valora dosis de estrés', t_en: 'Continue without stopping abruptly; the specialist assesses stress dosing',
        n_es: 'Depende de la dosis, la duración, la supresión del eje suprarrenal y la magnitud de la cirugía.', n_en: 'Depends on dose, duration, adrenal axis suppression and the magnitude of surgery.', f: 'Coinciden OpenEvidence y tabla B (sin cita primaria)', m: 'PV' },
      { es: 'Levotiroxina', en: 'Levothyroxine', x_es: 'levotiroxina (hormona tiroidea)', x_en: 'levothyroxine (thyroid hormone)', c: 'O', t_es: 'Opcional: puede darse u omitirse la mañana de la cirugía', t_en: 'Optional: may be given or skipped on the morning of surgery', n_es: 'Su vida media es larga (unos 7 días): omitir una dosis suele no tener consecuencias. Reanudar al volver a la vía oral.', n_en: 'Its half-life is long (about 7 days): skipping one dose usually has no consequences. Resume when oral intake returns.', f: 'Decisión del autor (29-dic-2026); sin guía confirmada por los autores', m: 'PV' },
      { es: 'Antidepresivos y ansiolíticos', en: 'Antidepressants and anxiolytics', x_es: 'ISRS: fluoxetina, sertralina, escitalopram; IRSN: venlafaxina, duloxetina; amitriptilina; benzodiacepinas: alprazolam, clonazepam, lorazepam', x_en: 'SSRIs: fluoxetine, sertraline, escitalopram; SNRIs: venlafaxine, duloxetine; amitriptyline; benzodiazepines: alprazolam, clonazepam, lorazepam', c: 'C', t_es: 'Continuar', t_en: 'Continue',
        n_es: 'ISRS, IRSN, tricíclicos (vigilar QT), mirtazapina, bupropión y trazodona: continuar. Cuidado con la interacción de los serotoninérgicos con opioides (tramadol, meperidina, metadona) y azul de metileno. Los IMAO los decide el especialista con psiquiatría: no hay regla universal.',
        n_en: 'SSRIs, SNRIs, tricyclics (watch QT), mirtazapine, bupropion and trazodone: continue. Beware of serotonergic interactions with opioids (tramadol, meperidine, methadone) and methylene blue. MAOIs are decided by the specialist with psychiatry: there is no universal rule.',
        f: 'Libro v107 3.5; coinciden OpenEvidence y tabla B', m: 'L' },
      { es: 'Anticonvulsivantes', en: 'Anticonvulsants', x_es: 'fenitoína, carbamazepina, ácido valproico, levetiracetam, lamotrigina, gabapentina, pregabalina', x_en: 'phenytoin, carbamazepine, valproic acid, levetiracetam, lamotrigine, gabapentin, pregabalin', c: 'C', t_es: 'Continuar', t_en: 'Continue', n_es: '', n_en: '', f: 'Sin guía confirmada por los autores', m: 'PV' },
      { es: 'AINE', en: 'NSAIDs', x_es: 'ibuprofeno, naproxeno, diclofenaco, ketorolaco, celecoxib', x_en: 'ibuprofen, naproxen, diclofenac, ketorolac, celecoxib', c: 'S', t_es: 'Evitar o suspender antes de cirugía mayor, enfermedad renal o alto riesgo de sangrado (al menos 24–72 h según la vida media)', t_en: 'Avoid or stop before major surgery, kidney disease or high bleeding risk (at least 24–72 h depending on half-life)',
        n_es: 'Riesgo de lesión renal aguda y disfunción plaquetaria. Evidencia limitada sobre el tiempo exacto.', n_en: 'Risk of acute kidney injury and platelet dysfunction. Limited evidence on exact timing.', f: 'OpenEvidence y tabla B (sin cita primaria)', m: 'PV' },
      { es: 'Inmunosupresores de trasplante renal (tacrolimus, micofenolato)', en: 'Kidney transplant immunosuppressants (tacrolimus, mycophenolate)', c: 'C', t_es: 'Continuar', t_en: 'Continue', n_es: 'El rechazo es un riesgo mayor. Coordinar con nefrología y ajustar según niveles de tacrolimus.', n_en: 'Rejection is the greater risk. Coordinate with nephrology and adjust by tacrolimus levels.', f: 'OpenEvidence (sin cita primaria)', m: 'PV' },
      { es: 'Fármacos para bajar de peso (fentermina, topiramato)', en: 'Weight-loss drugs (phentermine, topiramate)', c: 'N',
        t_es: 'No hay evidencia verificada: decide el especialista', t_en: 'No verified evidence: the specialist decides',
        n_es: 'No se encontró guía perioperatoria publicada en PubMed ni en las dos tablas. Avisar al anestesiólogo.', n_en: 'No published perioperative guideline was found in PubMed or in the two tables. Inform the anesthesiologist.',
        f: 'Sin fuente', m: 'PV' }
    ] }
  ];
  window.__AO_MEDHAB = { grupos: G, conductas: CON };

  /* ---------- Buscador por nombre de fármaco (texto fijo, sin modelo, sin dosis) ---------- */
  var R = {
    'ARA-II e IECA': ['Pueden causar hipotensión al inducir; omitir o continuar es válido.', 'May cause hypotension at induction; skipping or continuing is valid.'],
    'Sacubitrilo': ['Riesgo de hipotensión y vasoplegia; decide el especialista.', 'Risk of hypotension and vasoplegia; the specialist decides.'],
    'Betabloqueadores': ['Suspenderlos de golpe causa taquicardia e isquemia de rebote.', 'Stopping them abruptly causes rebound tachycardia and ischemia.'],
    'Calcioantagonistas': ['Controlan la presión; vigilar bradicardia con diltiazem o verapamilo.', 'They control blood pressure; watch for bradycardia with diltiazem or verapamil.'],
    'Clonidina': ['Suspenderla causa hipertensión de rebote.', 'Stopping it causes rebound hypertension.'],
    'Diuréticos': ['Riesgo de hipovolemia y alteración del potasio.', 'Risk of hypovolemia and potassium disturbance.'],
    'Antagonistas de la aldosterona': ['Riesgo de hiperpotasemia e hipovolemia.', 'Risk of hyperkalemia and hypovolemia.'],
    'Metformina': ['Riesgo de acidosis láctica si hay hipoperfusión o falla renal.', 'Risk of lactic acidosis with hypoperfusion or kidney failure.'],
    'Sulfonilureas': ['Riesgo de hipoglucemia con el ayuno.', 'Risk of hypoglycemia while fasting.'],
    'Inhibidores de DPP-4': ['Bajo riesgo de hipoglucemia; las guías difieren.', 'Low risk of hypoglycemia; guidelines differ.'],
    'Pioglitazona': ['Retención de líquidos; las guías difieren.', 'Fluid retention; guidelines differ.'],
    'Inhibidores de SGLT2': ['Riesgo de cetoacidosis euglucémica.', 'Risk of euglycemic ketoacidosis.'],
    'Agonistas GLP-1': ['Retrasan el vaciado gástrico (residuo y aspiración); las guías difieren.', 'They delay gastric emptying (residue and aspiration); guidelines differ.'],
    'Insulina basal': ['Evita hipoglucemia en ayuno sin dejar al paciente sin insulina.', 'Avoids fasting hypoglycemia without leaving the patient without insulin.'],
    'Insulina NPH': ['Evita hipoglucemia en ayuno.', 'Avoids fasting hypoglycemia.'],
    'Insulina regular': ['En ayuno causa hipoglucemia; se corrige en quirófano.', 'It causes hypoglycemia while fasting; correct in the operating room.'],
    'Aspirina': ['El riesgo trombótico suele superar el de sangrado.', 'Thrombotic risk usually outweighs bleeding risk.'],
    'Inhibidores P2Y12': ['Protegen contra trombosis del stent; decide cardiología.', 'They protect against stent thrombosis; cardiology decides.'],
    'Dipiridamol': ['Evidencia limitada; individualizar.', 'Limited evidence; individualize.'],
    'Anticoagulantes orales directos': ['Riesgo de sangrado y de hematoma neuroaxial.', 'Risk of bleeding and neuraxial hematoma.'],
    'Heparinas de bajo': ['Riesgo de hematoma espinal con bloqueo neuroaxial.', 'Risk of spinal hematoma with neuraxial block.'],
    'Heparina no fraccionada': ['Efecto corto; reiniciar cuando haya hemostasia.', 'Short effect; restart once hemostasis is secure.'],
    'Fondaparinux': ['Vida media larga y sin antídoto específico.', 'Long half-life and no specific antidote.'],
    'Antagonistas de la vitamina K': ['Efecto prolongado: el INR debe normalizarse antes.', 'Prolonged effect: the INR must normalize first.'],
    'Broncodilatadores': ['Previenen el broncoespasmo perioperatorio.', 'They prevent perioperative bronchospasm.'],
    'Montelukast': ['Mantiene el control del asma.', 'Keeps asthma under control.'],
    'Teofilina': ['Margen terapéutico estrecho; riesgo de arritmias.', 'Narrow therapeutic window; risk of arrhythmias.'],
    'Antiarrítmicos': ['Mantienen el ritmo; vigilar QT, potasio y magnesio.', 'They maintain rhythm; monitor QT, potassium and magnesium.'],
    'Digoxina': ['Control de la frecuencia; vigilar potasio y función renal.', 'Rate control; monitor potassium and kidney function.'],
    'Estatinas': ['Estabilizan la placa y reducen eventos cardiovasculares.', 'They stabilize plaque and reduce cardiovascular events.'],
    'Corticoides sistémicos': ['Suspenderlos de golpe puede causar insuficiencia suprarrenal.', 'Stopping them abruptly may cause adrenal insufficiency.'],
    'Levotiroxina': ['Mantiene el eje tiroideo; vida media larga.', 'Maintains the thyroid axis; long half-life.'],
    'Antidepresivos': ['Suspender causa abstinencia o recaída; ojo con interacciones serotoninérgicas.', 'Stopping causes withdrawal or relapse; beware of serotonergic interactions.'],
    'Anticonvulsivantes': ['Suspender puede provocar convulsiones.', 'Stopping may provoke seizures.'],
    'AINE': ['Riesgo de lesión renal y de sangrado.', 'Risk of kidney injury and bleeding.'],
    'Inmunosupresores': ['Suspender arriesga el rechazo del injerto.', 'Stopping risks graft rejection.'],
    'Fármacos para bajar': ['Sin evidencia perioperatoria verificada.', 'No verified perioperative evidence.']
  };
  var ALIAS = { fraxiparina: 'nadroparina', clexane: 'enoxaparina', lovenox: 'enoxaparina', fragmin: 'dalteparina', ozempic: 'semaglutida', wegovy: 'semaglutida', rybelsus: 'semaglutida', mounjaro: 'tirzepatida', zepbound: 'tirzepatida', victoza: 'liraglutida', saxenda: 'liraglutida', trulicity: 'dulaglutida', aspirina: 'acido acetilsalicilico', aas: 'acido acetilsalicilico', asa: 'acido acetilsalicilico', aspirin: 'acido acetilsalicilico', plavix: 'clopidogrel', brilinta: 'ticagrelor', eliquis: 'apixaban', xarelto: 'rivaroxaban', pradaxa: 'dabigatran', lixiana: 'edoxaban', coumadin: 'warfarina', sintrom: 'acenocumarol', lasix: 'furosemida', norvasc: 'amlodipino', glucophage: 'metformina', januvia: 'sitagliptina', jardiance: 'empagliflozina', forxiga: 'dapagliflozina', farxiga: 'dapagliflozina', lantus: 'glargina', tresiba: 'degludec', levemir: 'detemir', novorapid: 'aspart', humalog: 'lispro', eutirox: 'levotiroxina', synthroid: 'levotiroxina', cordarone: 'amiodarona', lanoxin: 'digoxina', ventolin: 'salbutamol', singulair: 'montelukast', dipirona: null };
  var TERMCLASE = { ieca: 'ARA-II e IECA', iecas: 'ARA-II e IECA', 'ara ii': 'ARA-II e IECA', 'ara-ii': 'ARA-II e IECA', ara2: 'ARA-II e IECA', araii: 'ARA-II e IECA', insulina: ['Insulina basal', 'Insulina NPH', 'Insulina regular'], insulinas: ['Insulina basal', 'Insulina NPH', 'Insulina regular'], heparina: ['Heparinas de bajo', 'Heparina no fraccionada'], heparinas: ['Heparinas de bajo', 'Heparina no fraccionada'], aine: 'AINE', aines: 'AINE', estatina: 'Estatinas', 'warfarina': 'Antagonistas de la vitamina K', acod: 'Anticoagulantes orales directos', doac: 'Anticoagulantes orales directos', hbpm: 'Heparinas de bajo', lmwh: 'Heparinas de bajo' };
  var STOP = ['acido', 'clase', 'tambien', 'antagonistas', 'calcioantagonistas', 'dihidropiridinas', 'dihidropiridinicos', 'betabloqueadores', 'humana', 'mezclas', 'glucosido', 'cardiaco', 'analogos', 'rapidos', 'biguanida', 'sola', 'combinada', 'inhibidores', 'receptor', 'leucotrienos', 'antagonista', 'ibrs', 'isrs', 'irsn', 'benzodiacepinas', 'gip', 'glp', 'investigacion', 'aprobada', 'sodica', 'heparina', 'fraccionada', 'fraccionado', 'insulina', 'dpp'];
  function norm(x) { return String(x).toLowerCase().normalize('NFD').replace(/[\u0300-\u036f]/g, '').replace(/[^a-z0-9\s\-\/]/g, ' ').replace(/\s+/g, ' ').trim(); }
  function fon(x) { return String(x).replace(/ph/g, 'f').replace(/qu/g, 'k').replace(/c(?=[aou]|$)/g, 'k').replace(/ll/g, 'y').replace(/[vw]/g, 'b').replace(/z/g, 's').replace(/h/g, '').replace(/(.)\1+/g, '$1'); }
  function dam(a, b) { var d = [], i, j; for (i = 0; i <= a.length; i++) { d[i] = [i]; } for (j = 1; j <= b.length; j++) d[0][j] = j;
    for (i = 1; i <= a.length; i++) for (j = 1; j <= b.length; j++) { var c = a[i - 1] === b[j - 1] ? 0 : 1; d[i][j] = Math.min(d[i - 1][j] + 1, d[i][j - 1] + 1, d[i - 1][j - 1] + c); if (i > 1 && j > 1 && a[i - 1] === b[j - 2] && a[i - 2] === b[j - 1]) d[i][j] = Math.min(d[i][j], d[i - 2][j - 2] + 1); }
    return d[a.length][b.length]; }
  function parecido(u, t) { var x = fon(u), y = fon(t), m = Math.min(x.length, y.length); if (m < 6) return false; var lim = m < 10 ? 1 : m < 13 ? 2 : 3; return dam(x, y) <= lim; }
  function claseDe(pref) { var r = null; G.forEach(function (g) { g.cl.forEach(function (c) { if (!r && c.es.indexOf(pref) === 0) r = c; }); }); return r; }
  var INDICE = null;
  function indice() {
    if (INDICE) return INDICE; var ix = [];
    function add(t, c) { var d = String(t).trim(); t = norm(t); if (t.length >= 4 && STOP.indexOf(t) < 0) ix.push({ t: t, c: c, d: d }); }
    G.forEach(function (g) {
      g.cl.forEach(function (c) {
        var par = c.es.match(/\(([^)]*)\)/); if (par) par[1].split(/[,;\/]/).forEach(function (s) { add(s, c); });
        if (c.es.split(/\s+/).length === 1) add(c.es, c);
        String(c.x_es || '').replace(/\(([^)]*)\)/g, function (m, d) { d.split(/[,;]/).forEach(function (s) { add(s, c); }); return ' '; }).split(/[;,:]/).forEach(function (s) { norm(s).split(' ').forEach(function (w) { add(w, c); }); });
        String(c.x_es || '').replace(/[;:()]/g, ',').split(',').forEach(function (s) { add(s, c); });
        if (c.es === 'Fármacos para bajar de peso (fentermina, topiramato)') { add('fentermina', c); add('topiramato', c); }
      });
    }); INDICE = ix; return ix;
  }
  function buscaTermino(q) {
    var n = norm(q); if (!n) return [];
    if (Object.prototype.hasOwnProperty.call(ALIAS, n) && ALIAS[n]) n = ALIAS[n];
    if (TERMCLASE[n]) { var p = [].concat(TERMCLASE[n]); var o = []; p.forEach(function (x) { var c = claseDe(x); if (c) o.push({ c: c, como: '' }); }); if (o.length) return o; }
    var hits = [], ix = indice();
    function ya(c) { return hits.some(function (h) { return h.c === c; }); }
    function prueba(u, fuzzy) {
      if (Object.prototype.hasOwnProperty.call(ALIAS, u) && ALIAS[u]) u = ALIAS[u];
      ix.forEach(function (e) {
        var ex = e.t === u || (u.length >= 5 && e.t.length >= 5 && (e.t.indexOf(u) === 0 || u.indexOf(e.t) === 0));
        if (ex) { if (!ya(e.c)) hits.push({ c: e.c, como: '' }); }
        else if (fuzzy && parecido(u, e.t) && !ya(e.c)) hits.push({ c: e.c, como: e.d });
      });
    }
    prueba(n, false); if (!hits.length) n.split(' ').forEach(function (w) { if (w.length >= 4) prueba(w, false); });
    if (!hits.length) { var best = null; ix.forEach(function (e) { if (parecido(n, e.t)) { var dd = dam(fon(n), fon(e.t)); if (!best || dd < best.dd) best = { dd: dd, e: e }; } });
      if (!best) n.split(' ').forEach(function (w) { if (w.length >= 5) ix.forEach(function (e) { if (parecido(w, e.t)) { var dd = dam(fon(w), fon(e.t)); if (!best || dd < best.dd) best = { dd: dd, e: e }; } }); });
      if (best) { ix.forEach(function (e) { if (e.t === best.e.t && !ya(e.c)) hits.push({ c: e.c, como: best.e.d }); }); } }
    return hits;
  }
  function buscar(texto, idioma) {
    var L = idioma === 'en' ? 'en' : 'es';
    return String(texto || '').split(/[,;\n+]|\sy\s|\sand\s/i).map(function (s) { return s.trim(); }).filter(Boolean).map(function (it) {
      var hs = buscaTermino(it), vistas = {}, out = [];
      hs.forEach(function (h) { var c = h.c, k = c.c; if (hs.length > 1 && vistas[k] && c.es.indexOf('Antiarrítmicos') === 0) return; vistas[k] = 1; var rk = Object.keys(R).filter(function (p) { return c.es.indexOf(p) === 0; })[0]; out.push({ como: h.como, clase: c[L], x: c['x_' + L] || '', conducta: c.c, tiempo: c['t_' + L], razon: rk ? R[rk][L === 'en' ? 1 : 0] : '', fuente: c.f, marca: c.m }); });
      return { texto: it, resultados: out };
    });
  }
  window.__AO_MEDHAB.buscar = buscar;
  var COLOR = { S: 'rojo', C: 'verde', O: 'amarillo', I: 'amarillo', N: 'gris' };
  window.__AO_MEDHAB.semaforo = COLOR;

  var TX = {
    es: { barra: '💊 Medicación habitual del paciente y recomendaciones perioperatorias', S: 'SUSPENDER', C: 'CONTINUAR', O: 'OPCIONAL', I: 'PRECAUCIÓN', N: 'NO VERIFICADO',
      L: 'Libro v107', G: 'Guía / fuente verificada', PV: 'Por verificar', fuente: 'Fuente', razon: 'Razón', fuera: 'Consultar en PubMed y fuentes:', como: 'Se leyó como',
      bus: 'Escriba el medicamento o los medicamentos que recibe el paciente', ph: 'Ej.: captopril, metformina, enoxaparina', copiar: 'Copiar', copiado: 'Copiado ✓', limpiar: 'Limpiar', cerrar: 'Cerrar', verg: 'Ver recomendaciones de grupos de medicamentos', ocg: 'Ocultar recomendaciones de grupos de medicamentos',
      noenc: 'no está en la lista de la ventana. Revise el escrito o consúltelo en el chat; la decisión es del especialista.', leyenda: '🟢 se puede continuar · 🟡 opcional o con precaución, a juicio del especialista · 🔴 debe suspenderse',
      aviso: 'Referencia general; no calcula dosis. La decisión final es del especialista, junto con el cirujano y el médico tratante.' },
    en: { barra: '💊 Patient’s usual medication and perioperative recommendations', S: 'STOP', C: 'CONTINUE', O: 'OPTIONAL', I: 'CAUTION', N: 'NOT VERIFIED',
      L: 'Book v107', G: 'Guideline', PV: 'To verify', fuente: 'Source', razon: 'Reason', fuera: 'Look up in PubMed and sources:', como: 'Read as',
      bus: 'Type the drug or drugs the patient takes', ph: 'E.g.: captopril, metformin, enoxaparin', copiar: 'Copy', copiado: 'Copied ✓', limpiar: 'Clear', cerrar: 'Close', verg: 'See recommendations by drug group', ocg: 'Hide recommendations by drug group',
      noenc: 'is not in the window’s list. Check the spelling or ask in the chat; the decision belongs to the specialist.', leyenda: '🟢 may be continued · 🟡 optional or with caution, at the specialist’s judgment · 🔴 must be stopped',
      aviso: 'General reference; it does not calculate doses. The final decision belongs to the specialist, with the surgeon and the treating physician.' }
  };
  function en() { try { return document.documentElement.lang === 'en' || (window.S && window.S.IDIOMA === 'en') || (typeof LANG !== 'undefined' && LANG === 'en'); } catch (e) { return false; } }
  function esc(x) { return String(x).replace(/[&<>"]/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]; }); }

  var abiertoBarra = false, abiertoGrupo = null, abiertoGrupos = false, idiomaPintado = null;
  function textoResultados(L, T) {
    var q = document.getElementById('ao_med_q'); var rs = buscar(q ? q.value : '', L), t = [];
    rs.forEach(function (r) { if (!r.resultados.length) t.push(r.texto + ': ' + T.noenc); r.resultados.forEach(function (x) { t.push(r.texto + ' → ' + x.clase + (x.como ? ' (' + T.como + ' «' + x.como + '»)' : '') + ': ' + T[x.conducta] + ' — ' + x.tiempo + (x.razon ? '. ' + T.razon + ': ' + x.razon : '')); }); });
    return t.join('\n');
  }
  function consultaFuera(f) {
    var e = en(), q = e
      ? 'Drug «' + f + '» in obesity: stop, continue or optional before surgery? First buscar_memoria; if none, PubMed, JAMA, Cochrane, ClinicalTrials (2022+), in OUTSIDE THE BOOK, NOT VERIFIED. No doses. Do not mention earlier images or cases.'
      : 'Fármaco «' + f + '» en obesidad: ¿suspender, continuar u opcional antes de cirugía? Primero buscar_memoria; si no hay, PubMed, JAMA, Cochrane, ClinicalTrials (2022+), en FUERA DEL LIBRO, NO verificado. Sin dosis. Sin mencionar imágenes ni casos previos.';
    try { var s = document.getElementById('ch_side'), vis = s && s.getBoundingClientRect().height > 0 && getComputedStyle(s).display !== 'none'; if (!vis) { var t = document.getElementById('ch_tog'); if (t) t.click(); } } catch (er) {}
    setTimeout(function () {
      var inp = document.getElementById('ch_q'); if (!inp) return;
      window.__AO_SIN_MEM = true; /* esta consulta no usa ni comenta imágenes ni casos anteriores (autor, 29-dic-2026) */
      inp.value = q; inp.dispatchEvent(new Event('input', { bubbles: true }));
      var b = document.getElementById('ch_send') || document.getElementById('ch_go'); if (b) b.click(); else inp.focus();
    }, 450);
  }
  function pintaResultados() {
    var e = en(), T = TX[e ? 'en' : 'es'], L = e ? 'en' : 'es', q = document.getElementById('ao_med_q'), res = document.getElementById('ao_med_res'); if (!q || !res) return;
    var rs = buscar(q.value, L), h = '';
    rs.forEach(function (r) {
      if (!r.resultados.length) { h += '<div class="aomed-r aomed-rN"><span class="aomed-dot aomed-dN"></span><b>' + esc(r.texto) + '</b> ' + esc(T.noenc) + '<button type="button" class="aomed-fu" data-f="' + esc(r.texto) + '">' + esc(T.fuera) + ' «' + esc(r.texto) + '»</button></div>'; return; }
      r.resultados.forEach(function (x) {
        h += '<div class="aomed-r aomed-r' + x.conducta + '"><div><span class="aomed-dot aomed-d' + x.conducta + '"></span><b>' + esc(r.texto) + '</b> → ' + esc(x.clase) + ' <span class="aomed-pill">' + T[x.conducta] + '</span></div>' +
          '<div class="aomed-rt">' + esc(x.tiempo) + '</div>' + (x.razon ? '<div class="aomed-rz">' + T.razon + ': ' + esc(x.razon) + '</div>' : '') +
          '<div class="aomed-cf">' + T.fuente + ': ' + esc(x.fuente) + ' · <span class="aomed-m aomed-m' + x.marca + '">' + T[x.marca] + '</span></div></div>';
      });
    });
    res.innerHTML = h;
    Array.prototype.forEach.call(res.querySelectorAll('.aomed-fu'), function (b) { b.onclick = function () { consultaFuera(b.getAttribute('data-f')); }; });
  }

  function pinta() {
    var raiz = document.getElementById('ao_med'); if (!raiz) return;
    var e = en(), T = TX[e ? 'en' : 'es'], L = e ? 'en' : 'es';
    var btn = document.getElementById('ao_med_btn');
    btn.textContent = T.barra; btn.setAttribute('aria-expanded', abiertoBarra ? 'true' : 'false');
    var cuerpo = document.getElementById('ao_med_cuerpo'); cuerpo.hidden = !abiertoBarra;
    if (!abiertoBarra) { idiomaPintado = null; return; }
    var q = document.getElementById('ao_med_q');
    document.getElementById('ao_med_lb').textContent = T.bus; q.placeholder = T.ph;
    document.getElementById('ao_med_cp').textContent = T.copiar; document.getElementById('ao_med_lm').textContent = T.limpiar; document.getElementById('ao_med_ce').textContent = T.cerrar;
    document.getElementById('ao_med_ley').textContent = T.leyenda;
    var vg = document.getElementById('ao_med_vg'); vg.textContent = abiertoGrupos ? T.ocg : T.verg; vg.setAttribute('aria-expanded', abiertoGrupos ? 'true' : 'false');
    pintaResultados();
    var gr = document.getElementById('ao_med_grupos'); gr.hidden = !abiertoGrupos;
    if (!abiertoGrupos) { gr.innerHTML = ''; idiomaPintado = L; return; }
    var h = '<div class="aomed-grupos">';
    G.forEach(function (g) {
      var ab = abiertoGrupo === g.id;
      h += '<div class="aomed-g"><button type="button" class="aomed-gb" data-g="' + g.id + '" aria-expanded="' + ab + '">' + esc(g[L]) + '<span class="aomed-fl">' + (ab ? ' ▲' : ' ▼') + '</span></button>';
      if (ab) {
        h += '<div class="aomed-cls">';
        g.cl.forEach(function (c) {
          var nota = c['n_' + L];
          h += '<div class="aomed-c aomed-' + c.c + '"><div class="aomed-ct"><span class="aomed-dot aomed-d' + c.c + '"></span><b>' + esc(c[L]) + '</b>' + (c['x_' + L] ? ' <span class="aomed-x">(' + esc(c['x_' + L]) + ')</span>' : '') + '</div>' +
            '<div class="aomed-cc"><span class="aomed-pill">' + T[c.c] + '</span> ' + esc(c['t_' + L]) + '</div>' +
            (nota ? '<div class="aomed-cn">' + esc(nota) + '</div>' : '') +
            '<div class="aomed-cf">' + T.fuente + ': ' + esc(c.f) + (c.m === 'PV' ? '' : ' · <span class="aomed-m aomed-m' + c.m + '">' + T[c.m] + '</span>') + '</div></div>';
        });
        h += '</div>';
      }
      h += '</div>';
    });
    h += '</div><div class="aomed-av">' + esc(T.aviso) + '</div>';
    gr.innerHTML = h; idiomaPintado = L;
    Array.prototype.forEach.call(gr.querySelectorAll('.aomed-gb'), function (b) {
      b.onclick = function () { var id = b.getAttribute('data-g'); abiertoGrupo = abiertoGrupo === id ? null : id; pinta(); };
    });
  }

  function crea() {
    if (document.getElementById('ao_med')) return true;
    var ref = document.getElementById('ao_buch_btn') || document.getElementById('ao_buch'); if (!ref || !ref.parentNode) return false;
    var d = document.createElement('div'); d.id = 'ao_med';
    var b = document.createElement('button'); b.type = 'button'; b.id = 'ao_med_btn'; b.onclick = function () { abiertoBarra = !abiertoBarra; pinta(); };
    var c = document.createElement('div'); c.id = 'ao_med_cuerpo'; c.hidden = true;
    c.innerHTML = '<div id="ao_med_bus"><label id="ao_med_lb" for="ao_med_q"></label>' +
      '<input id="ao_med_q" type="text" autocomplete="off" autocapitalize="none" spellcheck="false">' +
      '<div id="ao_med_ley"></div><div id="ao_med_res" aria-live="polite"></div>' +
      '<div class="aomed-bt"><button type="button" id="ao_med_cp"></button><button type="button" id="ao_med_lm"></button><button type="button" id="ao_med_ce"></button></div></div>' +
      '<button type="button" id="ao_med_vg" class="aomed-vg"></button><div id="ao_med_grupos" hidden></div>';
    d.appendChild(b); d.appendChild(c);
    var buch = document.getElementById('ao_buch');
    // justo después de «Ingrese comorbilidades» (y antes de la barra del algoritmo de Buchwald)
    if (buch && buch.parentNode) buch.parentNode.insertBefore(d, buch.nextSibling); else ref.parentNode.insertBefore(d, ref);
    var q = c.querySelector('#ao_med_q'), t0 = null;
    q.addEventListener('input', function () { clearTimeout(t0); t0 = setTimeout(pintaResultados, 120); });
    c.querySelector('#ao_med_lm').onclick = function () { q.value = ''; pintaResultados(); q.focus(); };
    c.querySelector('#ao_med_ce').onclick = function () { abiertoBarra = false; pinta(); };
    c.querySelector('#ao_med_vg').onclick = function () { abiertoGrupos = !abiertoGrupos; pinta(); };
    c.querySelector('#ao_med_cp').onclick = function () {
      var e = en(), T = TX[e ? 'en' : 'es'], tx = textoResultados(e ? 'en' : 'es', T), bt = this; if (!tx) return;
      function ok() { var o = bt.textContent; bt.textContent = T.copiado; setTimeout(function () { bt.textContent = T.copiar; }, 1500); }
      function viejo() { var ta = document.createElement('textarea'); ta.value = tx; ta.style.position = 'fixed'; ta.style.opacity = '0'; document.body.appendChild(ta); ta.select(); try { document.execCommand('copy'); ok(); } catch (er) {} document.body.removeChild(ta); }
      try { if (navigator.clipboard && navigator.clipboard.writeText) navigator.clipboard.writeText(tx).then(ok, viejo); else viejo(); } catch (er) { viejo(); }
    };
    pinta(); return true;
  }
  /* Fármacos consultados por conectores y guardados por el autor (30-dic-2026): se agregan a «Otros medicamentos» (solo app propia; sin dosis; sin conducta clasificada). */
  function aplicaOtros(items) {
    if (!items || !items.length) return;
    var ot = null; G.forEach(function (g) { if (g.id === 'ot') ot = g; }); if (!ot) return;
    ot.cl = ot.cl.filter(function (c) { return !c.guardado; });
    items.forEach(function (it) {
      var nom = it.farmaco.charAt(0).toUpperCase() + it.farmaco.slice(1), nota = it.resumen + (it.pmids && it.pmids.length ? ' (PMID ' + it.pmids.join(', ') + ')' : '');
      ot.cl.push({ es: nom, en: nom, c: 'N', t_es: 'Consulta guardada por el autor (sin conducta clasificada): decide el especialista', t_en: 'Consultation saved by the author (no classified conduct): the specialist decides', n_es: nota, n_en: nota,
        f: 'PubMed y fuentes consultadas; guardada por el autor ' + it.fecha, m: 'PV', guardado: true });
    });
    INDICE = null; if (abiertoBarra) pinta();
  }
  function cargaOtros() {
    /* Artefacto de Claude (sin servidor): la lista viene fija en window.__AO_OTROS_FIJOS, copiada de la app propia al publicar (autor, 30-dic-2026). */
    try { if (Array.isArray(window.__AO_OTROS_FIJOS)) aplicaOtros(window.__AO_OTROS_FIJOS); } catch (e) {}
    try {
      fetch('/api/medhab/otros').then(function (r) { return r.ok ? r.json() : null; }).then(function (j) { if (j && j.items) aplicaOtros(j.items); }).catch(function () {});
    } catch (e) {}
  }
  cargaOtros();
  function vigila() {
    if (!crea()) return;
    var buch = document.getElementById('ao_buch'), med = document.getElementById('ao_med');
    if (buch && med && buch.nextSibling !== med) buch.parentNode.insertBefore(med, buch.nextSibling);
    var L = en() ? 'en' : 'es'; if (abiertoBarra && idiomaPintado !== L) pinta(); else if (!abiertoBarra) { var bt = document.getElementById('ao_med_btn'); if (bt) bt.textContent = TX[L].barra; }
  }
  var st = document.createElement('style');
  st.textContent = '#ao_med{margin:10px 0 0}' +
    '#ao_med_btn{display:block;width:100%;box-sizing:border-box;padding:11px 14px;border:0;border-radius:10px;background:var(--ac,#0b5cab);color:var(--on-ac,#fff);font:inherit;font-size:1.05rem;font-weight:700;line-height:1.3;text-align:center;cursor:pointer}' +
    '#ao_med_cuerpo{margin-top:8px}.aomed-g{margin:6px 0}' +
    '#ao_med_bus{padding:10px;border:2px solid var(--ac,#0b5cab);border-radius:10px;background:var(--card,#fff);color:var(--tx,#1b2430)}' +
    '#ao_med_lb{display:block;font-weight:700;margin-bottom:6px}' +
    '#libre{border:2px solid var(--ac,#0b5cab);border-radius:8px}' +
    '#ao_med_q{display:block;width:100%;box-sizing:border-box;padding:10px;border:2px solid var(--ac,#0b5cab);border-radius:8px;font:inherit;font-size:1rem;background:var(--card,#fff);color:var(--tx,#1b2430)}' +
    '#ao_med_q:focus{outline:2px solid var(--ac,#0b5cab);outline-offset:1px}#ao_med_ley{margin-top:6px;font-size:.78rem;opacity:.85}#ao_med_res{margin-top:8px}' +
    '.aomed-r{margin:6px 0;padding:9px 11px;border:1px solid var(--hair,#c9d3e0);border-left:6px solid #888;border-radius:8px;font-size:.92rem;line-height:1.35}' +
    '.aomed-rS{border-left-color:#d32f2f}.aomed-rC{border-left-color:#2e7d32}.aomed-rO,.aomed-rI{border-left-color:#f2c200}.aomed-rN{border-left-color:#6d6d6d}' +
    '.aomed-fu{display:block;width:100%;box-sizing:border-box;margin-top:8px;padding:9px 10px;border:1px solid var(--ac,#0b5cab);border-radius:8px;background:var(--card,#fff);color:var(--ac,#0b5cab);font:inherit;font-weight:700;cursor:pointer}.aomed-como{margin-top:2px;font-size:.82rem;font-style:italic;opacity:.85}.aomed-rt{margin-top:3px;font-weight:600}.aomed-rz{margin-top:2px}' +
    '.aomed-bt{display:flex;gap:8px;margin-top:8px}.aomed-bt button{flex:1;padding:9px 6px;border:1px solid var(--ac,#0b5cab);border-radius:8px;background:var(--card,#fff);color:var(--ac,#0b5cab);font:inherit;font-weight:700;cursor:pointer}' +
    '#ao_med_ce{background:var(--ac,#0b5cab)!important;color:var(--on-ac,#fff)!important}' +
    '.aomed-vg{display:block;width:100%;box-sizing:border-box;margin-top:10px;padding:10px 12px;border:1px solid var(--ac,#0b5cab);border-radius:10px;background:var(--card,#fff);color:var(--ac,#0b5cab);font:inherit;font-weight:700;cursor:pointer}' +
    '.aomed-dot{display:inline-block;width:14px;height:14px;border-radius:50%;margin-right:6px;vertical-align:-2px;background:#6d6d6d;border:1px solid rgba(0,0,0,.25)}' +
    '.aomed-dS{background:#d32f2f}.aomed-dC{background:#2e7d32}.aomed-dO,.aomed-dI{background:#f2c200}.aomed-dN{background:#6d6d6d}' +
    '.aomed-gb{display:block;width:100%;box-sizing:border-box;text-align:left;padding:10px 12px;border:1px solid var(--hair,#c9d3e0);border-radius:10px;background:var(--card,#fff);color:var(--tx,#1b2430);font:inherit;font-weight:700;cursor:pointer}' +
    '.aomed-fl{color:#e00000}' +
    '.aomed-c{margin:6px 0 0 8px;padding:9px 11px;border:1px solid var(--hair,#c9d3e0);border-left:6px solid #888;border-radius:8px;background:var(--card,#fff);color:var(--tx,#1b2430);font-size:.92rem;line-height:1.35}' +
    '.aomed-S{border-left-color:#d32f2f}.aomed-C{border-left-color:#2e7d32}.aomed-O,.aomed-I{border-left-color:#f2c200}.aomed-N{border-left-color:#6d6d6d}' +
    '.aomed-pill{display:inline-block;padding:1px 8px;border-radius:999px;font-size:.75rem;font-weight:800;color:#fff;background:#6d6d6d;letter-spacing:.02em}' +
    '.aomed-S .aomed-pill,.aomed-rS .aomed-pill{background:#d32f2f}.aomed-C .aomed-pill,.aomed-rC .aomed-pill{background:#2e7d32}.aomed-O .aomed-pill,.aomed-I .aomed-pill,.aomed-rO .aomed-pill,.aomed-rI .aomed-pill{background:#f2c200;color:#1b1b1b}' +
    '.aomed-x{font-weight:400;opacity:.85}.aomed-cn{margin-top:4px}.aomed-cf{margin-top:4px;font-size:.78rem;opacity:.8}.aomed-mPV{font-weight:700;color:#b85400}.aomed-av{margin-top:10px;font-size:.82rem;opacity:.85}';
  document.head.appendChild(st);
  setInterval(vigila, 700); vigila();
})();
