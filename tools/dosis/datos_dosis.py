# -*- coding: utf-8 -*-
"""Transcripción ESTRUCTURADA de las tablas de dosis del libro v78 (capítulos 4, 7, 8, 14, 16 y 17).
Cada entrada se transcribe a mano desde la tabla y se verifica automáticamente contra las dos ediciones (ES y EN) con verificar.py.
Estado de revisión: 'pendiente' hasta que DOS anestesiólogos firmen (ver REVISION_DOSIS.md). Nada de aquí es una recomendación nueva:
es la transcripción de lo que dice el libro."""
# claves: texto con el que empieza la 1.ª celda de la fila (ES / EN); 'celdas' = índices de las columnas con dosis (0 = 1.ª columna)
# num = números declarados que deben aparecer en las celdas de dosis (conjunto, ya normalizado); ign = números que se ignoran
E = []
def add(**k): E.append(k)

# ---------- Tabla 8.2 (capítulo 8): dosis orientativas de fármacos anestésicos ----------
T82 = dict(tabla='8.2', capitulo=8, celdas=[1])
add(id='8.2/propofol_induccion', farmaco=dict(es='Propofol (inducción)', en='Propofol (induction)'), clave=dict(es='Propofol (induc', en='Propofol (induc'),
    peso=['magro'], regimenes=[dict(tipo='bolo', min=1.5, max=2.5, unidad='mg/kg')], num={'1.5', '2.5'}, calc=True, **T82)
add(id='8.2/propofol_mantenimiento', farmaco=dict(es='Propofol (mantenimiento)', en='Propofol (maintenance)'), clave=dict(es='Propofol (manteni', en='Propofol (mainte'),
    peso=['total', 'ajustado'], regimenes=[dict(tipo='infusion', texto='según EEG procesado (sin dosis numérica en la tabla)')], num=set(), calc=False, **T82)
add(id='8.2/etomidato', farmaco=dict(es='Etomidato', en='Etomidate'), clave=dict(es='Etomidato', en='Etomidate'),
    peso=['magro'], regimenes=[dict(tipo='bolo', min=0.2, max=0.3, unidad='mg/kg')], num={'0.2', '0.3'}, calc=True, **T82)
add(id='8.2/tiopental', farmaco=dict(es='Tiopental', en='Thiopental'), clave=dict(es='Tiopental', en='Thiopental'),
    peso=['magro'], regimenes=[dict(tipo='bolo', min=3, max=5, unidad='mg/kg')], num={'3', '5'}, calc=True, **T82)
add(id='8.2/ketamina', farmaco=dict(es='Ketamina', en='Ketamine'), clave=dict(es='Ketamina', en='Ketamine'),
    peso=['magro', 'ideal'], regimenes=[dict(tipo='bolo', uso='inducción', min=1, max=2, unidad='mg/kg'), dict(tipo='bolo', uso='analgesia', min=0.1, max=0.3, unidad='mg/kg')],
    num={'1', '2', '0.1', '0.3'}, calc=True, **T82)
add(id='8.2/succinilcolina', farmaco=dict(es='Succinilcolina', en='Succinylcholine'), clave=dict(es='Succinilcolina', en='Succinylcholine'),
    peso=['total'], regimenes=[dict(tipo='bolo', min=1, max=1, unidad='mg/kg')], num={'1'}, calc=True, **T82)
add(id='8.2/rocuronio', farmaco=dict(es='Rocuronio', en='Rocuronium'), clave=dict(es='Rocuronio', en='Rocuronium'),
    peso=['ideal'], regimenes=[dict(tipo='bolo', uso='intubación', min=0.6, max=0.6, unidad='mg/kg'), dict(tipo='bolo', uso='secuencia rápida', min=1, max=1.2, unidad='mg/kg')],
    num={'0.6', '1', '1.2'}, calc=True, **T82)
add(id='8.2/cisatracurio', farmaco=dict(es='Cisatracurio', en='Cisatracurium'), clave=dict(es='Cisatracurio', en='Cisatracurium'),
    peso=['ideal'], regimenes=[dict(tipo='bolo', min=0.15, max=0.2, unidad='mg/kg')], num={'0.15', '0.2'}, calc=True, **T82)
add(id='8.2/vecuronio', farmaco=dict(es='Vecuronio', en='Vecuronium'), clave=dict(es='Vecuronio', en='Vecuronium'),
    peso=['ideal'], regimenes=[dict(tipo='bolo', min=0.1, max=0.1, unidad='mg/kg')], num={'0.1'}, calc=True, **T82)
add(id='8.2/fentanilo', farmaco=dict(es='Fentanilo', en='Fentanyl'), clave=dict(es='Fentanilo', en='Fentanyl'),
    peso=['magro'], regimenes=[dict(tipo='bolo', min=1, max=3, unidad='µg/kg')], num={'1', '3'}, calc=True, **T82)
add(id='8.2/remifentanilo', farmaco=dict(es='Remifentanilo', en='Remifentanil'), clave=dict(es='Remifentanilo', en='Remifentanil'),
    peso=['magro'], regimenes=[dict(tipo='infusion', min=0.05, max=0.25, unidad='µg/kg/min')], num={'0.05', '0.25'}, calc=True, **T82)
add(id='8.2/dexmedetomidina', farmaco=dict(es='Dexmedetomidina', en='Dexmedetomidine'), clave=dict(es='Dexmedetomidina', en='Dexmedetomidine'),
    peso=['ideal', 'ajustado'], regimenes=[dict(tipo='infusion', min=0.2, max=0.5, unidad='µg/kg/h', nota='sin bolo o bolo lento')], num={'0.2', '0.5'}, calc=True, **T82)
add(id='8.2/midazolam', farmaco=dict(es='Midazolam', en='Midazolam'), clave=dict(es='Midazolam', en='Midazolam'),
    peso=[], regimenes=[dict(tipo='bolo', min=0.5, max=2, unidad='mg', nota='dosis total, titulada')], num={'0.5', '2'}, calc=False, **T82)
add(id='8.2/neostigmina', farmaco=dict(es='Neostigmina', en='Neostigmine'), clave=dict(es='Neostigmina', en='Neostigmine'),
    peso=['ideal', 'ajustado'], regimenes=[dict(tipo='bolo', min=0.03, max=0.05, unidad='mg/kg', tope=5, tope_unidad='mg')], num={'0.03', '0.05', '5'}, calc=True, **T82)
add(id='8.2/sugammadex', farmaco=dict(es='Sugammadex', en='Sugammadex'), clave=dict(es='Sugammadex', en='Sugammadex'),
    peso=['ajustado'],   # v102 (autor, 19-dic-2026): SIEMPRE peso corregido = peso ideal + 40 % del exceso (antes: total, ficha técnica) regimenes=[dict(tipo='bolo', condicion='TOF ≥ 2', min=2, max=2, unidad='mg/kg'), dict(tipo='bolo', condicion='PTC 1–2', min=4, max=4, unidad='mg/kg'),
                              dict(tipo='bolo', condicion='rescate inmediato', min=16, max=16, unidad='mg/kg')], num={'2', '4', '1', '16'}, calc=True, **T82)
add(id='8.2/cefazolina', farmaco=dict(es='Cefazolina', en='Cefazolin'), clave=dict(es='Cefazolina', en='Cefazolin'),
    peso=['fija'], regimenes=[dict(tipo='dosis_fija', min=2, max=2, unidad='g'), dict(tipo='dosis_fija', condicion='peso ≥ 120 kg', min=3, max=3, unidad='g'),
                             dict(tipo='repetir', cada_h=4)], num={'2', '3', '120', '4'}, calc=True, **dict(T82, celdas=[1, 3]))

# ---------- Tabla 14.2 (capítulo 14): TIVA ----------
T142 = dict(tabla='14.2', capitulo=14, celdas=[2, 3])
add(id='14.2/propofol_induccion', farmaco=dict(es='Propofol, inducción', en='Propofol, induction'), clave=dict(es='Propofol, inducción', en='Propofol, induction'),
    peso=['magro'], regimenes=[dict(tipo='bolo', min=2, max=3, unidad='mg/kg', nota='titulado'), dict(tipo='infusion', valor=100, unidad='mg/kg/h', nota='hasta la pérdida de conciencia')],
    num={'2', '3', '100'}, calc=True, **T142)
add(id='14.2/propofol_mantenimiento', farmaco=dict(es='Propofol, mantenimiento', en='Propofol, maintenance'), clave=dict(es='Propofol, mantenimiento', en='Propofol, maintenance'),
    peso=['ajustado (manual)', 'total (Eleveld)'], regimenes=[dict(tipo='tci', objetivo='Ce inicial', min=3, max=4, unidad='µg/mL', nota='titular a BIS 40-60'),
                                                              dict(tipo='referencia', texto='en lazo cerrado: mediana 5,2 mg/kg/h de peso total')], num={'3', '4', '40', '60', '5.2'}, calc=False, **T142)
add(id='14.2/remifentanilo', farmaco=dict(es='Remifentanilo', en='Remifentanil'), clave=dict(es='Remifentanilo', en='Remifentanil'),
    peso=['ideal', 'magro'], regimenes=[dict(tipo='bolo', min=0.5, max=1, unidad='µg/kg', nota='opcional'), dict(tipo='infusion', min=0.08, max=0.25, unidad='µg/kg/min'),
                                       dict(tipo='tci', objetivo='Cp/Ce', min=2, max=6, unidad='ng/mL')], num={'0.5', '1', '0.08', '0.25', '2', '6'}, calc=True, **T142)
add(id='14.2/dexmedetomidina', farmaco=dict(es='Dexmedetomidina', en='Dexmedetomidine'), clave=dict(es='Dexmedetomidi', en='Dexmedetomidin'),
    peso=['ideal'], regimenes=[dict(tipo='bolo', min=0, max=0.5, unidad='µg/kg', nota='en 10 min'), dict(tipo='infusion', min=0.2, max=0.5, unidad='µg/kg/h', tope=0.8, tope_unidad='µg/kg/h')],
    num={'0', '0.5', '10', '0.2', '0.8'}, calc=True, **T142)
add(id='14.2/ketamina', farmaco=dict(es='Ketamina', en='Ketamine'), clave=dict(es='Ketamina', en='Ketamine'),
    peso=['ideal'], regimenes=[dict(tipo='bolo', min=0.2, max=0.5, unidad='mg/kg'), dict(tipo='infusion', valor=0.15, unidad='mg/kg/h')], num={'0.2', '0.5', '0.15'}, calc=True, **T142)
add(id='14.2/lidocaina', farmaco=dict(es='Lidocaína', en='Lidocaine'), clave=dict(es='Lidocaína', en='Lidocaine'),
    peso=['ideal'], regimenes=[dict(tipo='bolo', valor=1.5, unidad='mg/kg'), dict(tipo='infusion', min=1.5, max=2, unidad='mg/kg/h')], num={'1.5', '2'}, calc=True, **T142)
add(id='14.2/sulfato_magnesio', farmaco=dict(es='Sulfato de magnesio', en='Magnesium sulfate'), clave=dict(es='Sulfato de magnesio', en='Magnesium sulfate'),
    peso=['ideal', 'total*'], regimenes=[dict(tipo='bolo', min=40, max=50, unidad='mg/kg', nota='en 10-30 min'), dict(tipo='infusion', valor=8, unidad='mg/kg/h')],
    num={'40', '50', '10', '30', '8'}, calc=True, **T142)
add(id='14.2/remimazolam_induccion', farmaco=dict(es='Remimazolam, inducción', en='Remimazolam, induction'), clave=dict(es='Remimazolam, inducción', en='Remimazolam, induction'),
    peso=['magro'], regimenes=[dict(tipo='infusion', valor=12, unidad='mg/kg/h', nota='hasta la pérdida de conciencia (media 0,47 mg/kg)')], num={'12', '0.47'}, calc=False, **T142)
add(id='14.2/dexametasona', farmaco=dict(es='Dexametasona', en='Dexamethasone'), clave=dict(es='Dexametasona', en='Dexamethasone'),
    peso=['fija'], regimenes=[dict(tipo='dosis_fija', valor=8, unidad='mg', nota='IV, idealmente 90 min antes de la inducción')], num={'8', '90'}, calc=True, **T142)

# ---------- Tabla 4.2 (capítulo 4), 16.6 (cap. 16) y 17.4 (cap. 17): anticoagulantes ----------
# v105 (21-dic-2026, decisión del autor): enoxaparina unificada por IMC en 4.2 y 17.4: <40 = 40 mg/día; 40–49,9 = 40 mg c/12 h; ≥50 = 60 mg c/12 h (sin respaldo en desenlaces clínicos)
add(id='4.2/enoxaparina_imc_40_50', farmaco=dict(es='Enoxaparina, IMC 40–49,9', en='Enoxaparin, BMI 40–49.9'), clave=dict(es='IMC 40–49,9', en='BMI 40–49.9'),
    peso=[], regimenes=[dict(tipo='sc', valor=40, unidad='mg', cada_h=12)], num={'40', '49.9', '12'}, calc=True, tabla='4.2', capitulo=4, celdas=[0, 1], ign={'2'})
add(id='4.2/enoxaparina_imc_mayor_50', farmaco=dict(es='Enoxaparina, IMC ≥ 50', en='Enoxaparin, BMI ≥ 50'), clave=dict(es='IMC ≥ 50', en='BMI ≥ 50'),
    peso=[], regimenes=[dict(tipo='sc', valor=60, unidad='mg', cada_h=12, nota='sin respaldo en desenlaces clínicos')], num={'50', '60', '12'}, calc=True, tabla='4.2', capitulo=4, celdas=[0, 1], ign={'2'})
add(id='4.2/enoxaparina_renal', farmaco=dict(es='Enoxaparina, insuficiencia renal', en='Enoxaparin, renal failure'), clave=dict(es='Insuficiencia renal', en='Renal failure'),
    peso=[], regimenes=[dict(tipo='texto', texto='reducir la dosis o usar heparina no fraccionada; considerar anti-Xa (ClCr < 30 mL/min)')], num={'30'}, calc=False, tabla='4.2', capitulo=4, celdas=[0, 1])
add(id='4.2/enoxaparina_antiXa', farmaco=dict(es='Enoxaparina, muy alto riesgo', en='Enoxaparin, very high risk'), clave=dict(es='Pacientes de muy alto riesgo', en='Very-high-risk patients'),
    peso=[], regimenes=[dict(tipo='objetivo_antiXa', min=0.2, max=0.5, unidad='UI/mL')], num={'0.2', '0.5'}, calc=False, tabla='4.2', capitulo=4, celdas=[1])
T166 = dict(tabla='16.6', capitulo=16, celdas=[0, 1])
add(id='16.6/enoxaparina_menos_50', farmaco=dict(es='Enoxaparina profiláctica, < 50 kg', en='Prophylactic enoxaparin, < 50 kg'), clave=dict(es='Menos de 50', en='Less than 50'),
    peso=['total'], regimenes=[dict(tipo='sc_diaria', valor=20, unidad='mg/día', peso_min=0, peso_max=50)], num={'50', '20'}, derivados=['peso_min'], calc=True, **T166)
add(id='16.6/enoxaparina_50_90', farmaco=dict(es='Enoxaparina profiláctica, 50–90 kg', en='Prophylactic enoxaparin, 50–90 kg'), clave=dict(es='50 a 90', en='50 to 90'),
    peso=['total'], regimenes=[dict(tipo='sc_diaria', valor=40, unidad='mg/día', peso_min=50, peso_max=90)], num={'50', '90', '40'}, calc=True, **T166)
add(id='16.6/enoxaparina_91_130', farmaco=dict(es='Enoxaparina profiláctica, 91–130 kg', en='Prophylactic enoxaparin, 91–130 kg'), clave=dict(es='91 a 130', en='91 to 130'),
    peso=['total'], regimenes=[dict(tipo='sc_diaria', valor=60, unidad='mg/día', peso_min=91, peso_max=130)], num={'91', '130', '60'}, calc=True, **T166)
add(id='16.6/enoxaparina_131_170', farmaco=dict(es='Enoxaparina profiláctica, 131–170 kg', en='Prophylactic enoxaparin, 131–170 kg'), clave=dict(es='131 a 170', en='131 to 170'),
    peso=['total'], regimenes=[dict(tipo='sc_diaria', valor=80, unidad='mg/día', peso_min=131, peso_max=170)], num={'131', '170', '80'}, calc=True, **T166)
add(id='16.6/enoxaparina_mas_170', farmaco=dict(es='Enoxaparina profiláctica, > 170 kg', en='Prophylactic enoxaparin, > 170 kg'), clave=dict(es='Más de 170', en='More than 170'),
    peso=['total'], regimenes=[dict(tipo='sc_diaria', valor=0.6, unidad='mg/kg/día', peso_min=170, peso_max=None)], num={'170', '0.6'}, calc=True, **T166)
T174 = dict(tabla='17.4', capitulo=17, celdas=[0, 1])
add(id='17.4/enoxaparina_imc_menor_40', farmaco=dict(es='Enoxaparina, IMC < 40', en='Enoxaparin, BMI < 40'), clave=dict(es='IMC < 40', en='BMI < 40'),
    peso=[], regimenes=[dict(tipo='sc', valor=40, unidad='mg', cada_h=24)], num={'40'}, derivados=['cada_h'], calc=True, **T174)
add(id='17.4/enoxaparina_imc_40_o_mas', farmaco=dict(es='Enoxaparina, IMC 40–49,9', en='Enoxaparin, BMI 40–49.9'), clave=dict(es='IMC 40–49,9', en='BMI 40–49.9'),
    peso=[], regimenes=[dict(tipo='sc', valor=40, unidad='mg', cada_h=12)], num={'40', '49.9', '12'}, calc=True, **T174)
add(id='17.4/enoxaparina_imc_50_o_mas', farmaco=dict(es='Enoxaparina, IMC ≥ 50', en='Enoxaparin, BMI ≥ 50'), clave=dict(es='IMC ≥ 50', en='BMI ≥ 50'),
    peso=[], regimenes=[dict(tipo='sc', valor=60, unidad='mg', cada_h=12, nota='sin respaldo en desenlaces clínicos')], num={'50', '60', '12'}, calc=True, **T174)
add(id='17.4/enoxaparina_por_peso', farmaco=dict(es='Enoxaparina según el peso total', en='Enoxaparin by total weight'), clave=dict(es='Según el peso total', en='By total weight'),
    peso=['total'], regimenes=[dict(tipo='texto', texto='esquema por tramos durante 14-28 días: de 60 mg/día hasta 100 kg a 80-100 mg cada 12 h por encima de 200 kg; lo propone un solo grupo, sin validación amplia')],
    num={'14', '28', '60', '100', '80', '12', '200'}, calc=False, **T174)
add(id='17.4/heparina_no_fraccionada', farmaco=dict(es='Heparina no fraccionada', en='Unfractionated heparin'), clave=dict(es='Heparina no fraccionada', en='Unfractionated heparin'),
    peso=['total'], regimenes=[dict(tipo='sc', valor=5000, unidad='U', cada_h=8, condicion='peso < 100 kg')], num={'5000', '8', '100', '7500'}, ign={'40'}, calc=True, **T174)

# ---------- Otras tablas con dosis ----------
add(id='16.4/noradrenalina', farmaco=dict(es='Noradrenalina (profilaxis tras espinal)', en='Norepinephrine (prophylaxis after spinal)'), clave=dict(es='Noradrenalina', en='Norepinephrine'),
    peso=['total'], regimenes=[dict(tipo='infusion', valor=0.07, unidad='µg/kg/min', nota='inicio sugerido; ED50 0,046 y ED95 0,2 µg/kg/min')], num={'0.046', '0.2', '0.07'}, calc=False, tabla='16.4', capitulo=16, celdas=[1])
add(id='16.4/fenilefrina', farmaco=dict(es='Fenilefrina (profilaxis tras espinal)', en='Phenylephrine (prophylaxis after spinal)'), clave=dict(es='Fenilefrina', en='Phenylephrine'),
    peso=[], regimenes=[dict(tipo='infusion', valor=50, unidad='µg/min')], num={'50'}, calc=False, tabla='16.4', capitulo=16, celdas=[1])
add(id='7.1/pregabalina_practica_previa', farmaco=dict(es='Pregabalina (práctica previa 2015)', en='Pregabalin (previous practice 2015)'), clave=dict(es='Gabapentinoides', en='Gabapentinoids'),
    peso=[], regimenes=[dict(tipo='oral', valor=150, unidad='mg', nota='la noche previa; YA NO se recomienda de rutina')], num={'150'}, calc=False, tabla='7.1', capitulo=7, celdas=[1], vigente=False)
add(id='7.1/midazolam_practica_previa', farmaco=dict(es='Midazolam premedicación (práctica previa 2015)', en='Midazolam premedication (previous practice 2015)'), clave=dict(es='Benzodiacepinas', en='Benzodiazepines'),
    peso=[], regimenes=[dict(tipo='bolo', min=0.01, max=0.02, unidad='mg/kg', nota='IV antes de entrar a quirófano si no hay SAOS grave; hoy: dosis pequeñas tituladas, monitorizado')], num={'0.01', '0.02'}, calc=False, tabla='7.1', capitulo=7, celdas=[1], vigente=False)

# ---------- Fórmulas de descriptores de peso (tablas 7.2 y 14.1) ----------
add(id='7.2/devine', farmaco=dict(es='Peso ideal (Devine)', en='Ideal weight (Devine)'), clave=dict(es='Peso ideal', en='Ideal body weight'),
    peso=[], regimenes=[dict(tipo='formula', texto='H: 50 + 0,91 × (talla cm − 152,4); M: 45,5 + 0,91 × (talla cm − 152,4)')], num={'50', '0.91', '152.4', '45.5'}, calc=True, tabla='7.2', capitulo=7, celdas=[1])
add(id='7.2/janmahasatian', farmaco=dict(es='Peso magro (Janmahasatian)', en='Lean body weight (Janmahasatian)'), clave=dict(es='Peso magro', en='Lean body weight'),
    peso=[], regimenes=[dict(tipo='formula', texto='H: 9270 × PT / (6680 + 216 × IMC); M: 9270 × PT / (8780 + 244 × IMC)')], num={'9270', '6680', '216', '8780', '244'}, calc=True, tabla='7.2', capitulo=7, celdas=[1])
add(id='7.2/peso_ajustado', farmaco=dict(es='Peso ajustado', en='Adjusted body weight'), clave=dict(es='Peso ajustado', en='Adjusted body weight'),
    peso=[], regimenes=[dict(tipo='formula', texto='PI + 0,4 × (PT − PI)')], num={'0.4'}, calc=True, tabla='7.2', capitulo=7, celdas=[1])

# ---------- Tabla 14.3: concentración de remifentanilo en estado estacionario (modelo Minto; hombre de 40 años, 70 kg, 170 cm) ----------
add(id='14.3/remifentanilo_css', farmaco=dict(es='Remifentanilo: concentración en estado estacionario (Minto)', en='Remifentanil: steady-state concentration (Minto)'),
    clave=dict(es='Concentración', en='Concentration'), peso=[], incluir_cabecera=True,
    regimenes=[dict(tipo='tabla', pares=[dict(infusion_ug_kg_min=0.05, conc_ng_mL=1.3), dict(infusion_ug_kg_min=0.10, conc_ng_mL=2.6),
                                         dict(infusion_ug_kg_min=0.25, conc_ng_mL=6.3), dict(infusion_ug_kg_min=0.40, conc_ng_mL=10.4)])],
    num={'0.05', '0.1', '0.25', '0.4', '1.3', '2.6', '6.3', '10.4'}, calc=False, tabla='14.3', capitulo=14, celdas=[1, 2, 3, 4], derivados=[])
# ---------- Tabla 14.7: protocolo de anestesia libre de opioides (ensayos de Clanet 2024 y Dagher 2025) ----------
T147 = dict(tabla='14.7', capitulo=14, celdas=[1], calc=False)
add(id='14.7/antes_induccion', farmaco=dict(es='AOL: antes de la inducción', en='OFA: before induction'), clave=dict(es='Antes de la inducción', en='Before induction'),
    peso=['ideal', 'total (Clanet)'], regimenes=[dict(tipo='bolo', farmaco='dexmedetomidina', valor=0.5, unidad='µg/kg', nota='peso ideal, en 10 min, opcional'),
                                               dict(tipo='bolo', farmaco='sulfato de magnesio', min=40, max=50, unidad='mg/kg', nota='en 10-30 min; peso total en el ensayo de Clanet'),
                                               dict(tipo='dosis_fija', farmaco='dexametasona', valor=8, unidad='mg')], num={'0.5', '10', '40', '50', '30', '8'}, **T147)
add(id='14.7/induccion', farmaco=dict(es='AOL: inducción', en='OFA: induction'), clave=dict(es='Inducción', en='Induction'),
    peso=['ideal'], regimenes=[dict(tipo='bolo', farmaco='lidocaína', valor=1.5, unidad='mg/kg', nota='peso ideal'),
                              dict(tipo='bolo', farmaco='ketamina', min=0.2, max=0.5, unidad='mg/kg', nota='peso ideal; 25 mg fijos en el ensayo de Clanet'),
                              dict(tipo='texto', texto='propofol titulado al BIS')], num={'1.5', '0.2', '0.5', '25'}, **T147)
add(id='14.7/mantenimiento', farmaco=dict(es='AOL: mantenimiento', en='OFA: maintenance'), clave=dict(es='Mantenimiento', en='Maintenance'),
    peso=['ideal'], regimenes=[dict(tipo='infusion', farmaco='dexmedetomidina', min=0.2, max=0.5, unidad='µg/kg/h'),
                              dict(tipo='infusion', farmaco='lidocaína', min=1.5, max=2, unidad='mg/kg/h'),
                              dict(tipo='infusion', farmaco='ketamina', valor=0.15, unidad='mg/kg/h'),
                              dict(tipo='infusion', farmaco='magnesio', valor=8, unidad='mg/kg/h')], num={'0.2', '0.5', '1.5', '2', '0.15', '8'}, **T147)
add(id='14.7/final', farmaco=dict(es='AOL: final', en='OFA: end'), clave=dict(es='Final', en='End'),
    peso=[], regimenes=[dict(tipo='texto', texto='suspender las infusiones unos 20 minutos antes del cierre')], num={'20'}, **T147)

# ---------- Capítulo 15 (pediatría): SOLO REFERENCIA, no calculadora. El libro dice que no hay dosis universal validada en niños con obesidad ----------
T156 = dict(tabla='15.6', capitulo=15, celdas=[1], calc=False, pediatrico=True)
add(id='15.6/propofol_Ce', farmaco=dict(es='Propofol, Ce (niños, valor descrito)', en='Propofol, Ce (children, described value)'), clave=dict(es='Propofol, Ce', en='Propofol, Ce'),
    peso=[], regimenes=[dict(tipo='tci', objetivo='Ce', min=3, max=4, unidad='µg/mL', nota='contextos pediátricos descritos; no validado como rango universal en obesidad')], num={'3', '4'}, **T156)
add(id='15.6/remifentanilo_Ce', farmaco=dict(es='Remifentanilo, Ce (niños, valor descrito)', en='Remifentanil, Ce (children, described value)'), clave=dict(es='Remifentanilo, Ce', en='Remifentanil, Ce'),
    peso=[], regimenes=[dict(tipo='tci', objetivo='Ce', min=3, max=8, unidad='ng/mL', nota='según la edad; no equivale a una dosis en mg/kg/h; depende del modelo')], num={'3', '8'}, **T156)
add(id='15.6/EEG_BIS', farmaco=dict(es='BIS orientativo en niños mayores', en='Guide BIS in older children'), clave=dict(es='EEG procesado', en='Processed EEG'),
    peso=[], regimenes=[dict(tipo='referencia', min=40, max=60, unidad='BIS', nota='orientación en niños mayores; no fiable de forma aislada en lactantes')], num={'40', '60'}, **T156)
T154 = dict(tabla='15.4', capitulo=15, celdas=[2], calc=False, pediatrico=True)
add(id='15.4/dexmedetomidina_ED95_Wu', farmaco=dict(es='Dexmedetomidina: ED95 en sedación pediátrica (Wu 2021)', en='Dexmedetomidine ED95 in pediatric sedation (Wu 2021)'), clave=dict(es='Wu y cols.', en='Wu et al.'),
    peso=['total'], regimenes=[dict(tipo='estudio', valor=0.75, unidad='µg/kg', nota='ED95 con obesidad frente a 0,74 µg/kg (sin obesidad); específico de sedación')], num={'0.75', '0.74'}, **T154)
add(id='15.4/remimazolam_ED50_Liu', farmaco=dict(es='Remimazolam: ED50 con remifentanilo (Liu 2026)', en='Remimazolam ED50 with remifentanil (Liu 2026)'), clave=dict(es='Liu y cols.', en='Liu et al.'),
    peso=[], regimenes=[dict(tipo='estudio', valor=0.17, unidad='mg/kg', nota='ED50 frente a 0,23 mg/kg con remifentanilo 2 µg/kg; sedación')], num={'0.17', '0.23', '2'}, **T154)
add(id='15.4/remimazolam_ED95_Xiao', farmaco=dict(es='Remimazolam: ED95 en niños con SAOS (Xiao 2026)', en='Remimazolam ED95 in children with OSA (Xiao 2026)'), clave=dict(es='Xiao y cols.', en='Xiao et al.'),
    peso=[], regimenes=[dict(tipo='estudio', valor=0.38, unidad='mg/kg', nota='con obesidad frente a 0,44 mg/kg (IMC de referencia); protocolo de sedación')], num={'0.38', '0.44'}, **T154)
