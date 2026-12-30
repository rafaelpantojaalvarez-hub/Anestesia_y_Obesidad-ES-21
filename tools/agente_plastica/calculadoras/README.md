# Calculadoras de cirugía plástica

Módulo independiente para la IA de cirugía plástica. No toca ni usa la app de anestesia y obesidad. **Borrador para revisión de los autores: no está publicado ni integrado.**

El código calcula y el modelo de IA solo muestra el resultado con su fuente. Pruebas: `node --test test_calc_plastica.js`.

| Archivo | Contenido |
|---|---|
| `calc_plastica.js` | Funciones; en el navegador, global `CalcPlastica` |
| `fuentes.js` | Citas, enlaces y nivel de lectura; global `FUENTES_PLASTICA` |
| `test_calc_plastica.js` | Casos resueltos a mano, límites, datos inválidos, inglés y fuentes |

## Entradas y salidas

Todas las funciones devuelven también `avisos` (textos que deben mostrarse) y `fuentes` (ids de `fuentes.js`). Si un dato falta o no es plausible, lanzan un `Error` con el motivo. `setIdioma('es' | 'en')` cambia el idioma. Unidades: kg, cm, g/dL, mL, horas, mg y mL/min.

| Función | Entrada | Salida principal |
|---|---|---|
| `volemia` | `sexo` ('F'/'M'), `peso`, `talla` | `volemia_ml`, `formula`, `imc` |
| `liposuccion` | `sexo`, `peso`, `talla`, `aspirado_ml`, `hb_pre`, `hb_min`, `tecnica` ('seca', 'humeda', 'superhumeda', 'tumescente'), `abdominoplastia` (sí/no) | `estimaciones[]` (`id`, `caida`, `hb_post`, `sangrado_ml`, `sangrado_min_ml`, `validado`, `fuentes`), `hb_mas_baja`, `bajo_meta`, `aspirado_max_ml`, `perdida_permisible_ml`, `volemia_ml` |
| `perdidaPorHb` | `sexo`, `peso`, `talla`, `hb_pre`, `hb_post` | `perdida_ml`, `caida`, `volemia_ml` |
| `mamaReduccion` | `nn_cm` (horquilla–pezón), `ps_cm` (pezón–surco), `imc` | `appel_g`, `descamps_g`, `poco_fiable` |
| `limites` | `sexo`, `peso`, `talla`, `ambito` ('hospital', 'consultorio'), `procedimientos[]` ('liposuccion', 'abdominoplastia', 'mama_aumento', 'mama_reduccion', 'contorno'); con liposucción, `aspirado_ml` e `infiltrativa`; opcionales `superficie_pct`, `sobrenadante_ml`, `duracion_h`, `lidocaina_mg` | `criterios[]` (`id`, `nombre`, `valor`, `limite`, `unidad`, `supera`, `fuentes`), `superados`, `volumen_mas_estricto_ml`, `tiempo`, `combinacion.complicaciones_pct` |
| `caprini` | `sexo`, `peso`, `talla`, `edad`, `cirugia` ('ninguna', 'menor', 'mayor', 'laparoscopica', 'artroscopica'), `factores[]` (ids de `factores()`), `ag_mas_60`, `sangrado_alto`; opcional `aclaramiento` | `puntaje`, `nivel`, `desglose[]`, `conducta`, `dosis[]` (`farmaco`, `mg`, `cada_h`, `texto`, `fuentes`), `duracion_dias` |

La edad, el IMC y la cirugía suman solos en `caprini`; no deben repetirse en `factores`. `constanteHb(imc)` devuelve la constante de Sanchez-Peña.

## Fórmulas y umbrales

| Cálculo | Fórmula o umbral | Fuente (id) |
|---|---|---|
| Volemia, IMC < 30 | Nadler. Hombre 0,3669·T³ + 0,03219·P + 0,6041; mujer 0,3561·T³ + 0,03308·P + 0,1833 (L; T en m) | `nadler` |
| Volemia, IMC ≥ 30 | 70 / √(IMC/22) mL/kg | `lemmens2006` |
| Caída de Hb | C × litros aspirados; C = 0,80 (IMC < 20), 0,75 (20–25,9), 0,70 (26–29,9), 0,60 (≥ 30) | `sanchez2026` |
| Aspirado máximo por Hb | (Hb previa − Hb mínima) / C | `sanchez2026` |
| Sangrado, superhúmeda | 217,5 + 187 × litros; + 290 mL con abdominoplastia | `swanson2012` |
| Sangrado por técnica | seca 20–45 % y húmeda 4–30 % del aspirado; seca solo hasta 100 mL | `asps_lipo` |
| Paso de sangrado a Hb y al revés | pérdida = volemia × (Hb inicial − Hb final) / Hb inicial | `gao2015` |
| Resección mamaria, Appel | 40,0·HN + 24,7·NS + 17,7·IMC − 1443 (g por mama) | `appel2010` |
| Resección mamaria, Descamps | 35,4·HN + 60,66·NS − 1239,64 (g por mama) | `descamps2008` |
| Aspirado según IMC | 100 mL por unidad de IMC (OR 4,58 si se supera) | `chow2015` |
| Aspirado según peso | 5 % (húmeda) | `cantarelli2009` |
| Aspirado, norma de Brasil | 7 % del peso infiltrativa, 5 % no infiltrativa; 40 % de la superficie | `cfm2003` |
| Gran volumen | desde 5000 mL | `asps_lipo` |
| Consultorio, norma de Florida | 4000 cc de grasa sobrenadante, 1000 cc si se combina; 8 h | `florida` |
| Duración, cirugía electiva | idealmente hasta 6 h | `asps_ambulatoria` |
| Riesgo por duración | OR 1,6 (> 3,1 h), 3,1 (> 4,5 h), 4,7 (> 6,8 h) | `hardy2014` |
| Mama, duración | aumento 91 min; reducción 156 min | `knoedler_aumento`, `knoedler_reduccion` |
| Lidocaína tumescente | 35 mg/kg con liposucción; 28 mg/kg sin ella | `asps_lipo`, `klein2016` |
| Abdominoplastia combinada, complicaciones mayores | sola 3,1 %; + lipo 3,8; + mama 4,3; + lipo y mama 4,6; + contorno 6,8; + lipo y contorno 10,4 | `winocour2015` |
| Liposucción sola | 0,7 % de complicaciones mayores; combinada RR 4,81 | `kaoutzanis2017` |
| Caprini 2005 | 3–6 considerar heparina posoperatoria; ≥ 7 considerar con fuerza pauta extendida | `asps_vte` |
| Duración de la profilaxis | 7 días (3–6) y 28 días (≥ 7) | `isaps2024` |
| Enoxaparina, IMC < 40 | 40 mg SC cada 24 h; 20 mg cada 24 h con aclaramiento 15–29 mL/min; no por debajo de 15 | `isaps2024`, `cima_enoxaparina` |
| Enoxaparina, IMC ≥ 40 | se muestran las dos pautas: 40 mg cada 12 h (60 mg desde IMC 50) y 30 mg cada 12 h | `libro_v105`, `isaps2024` |

## Donde las fuentes difieren

- **Hb tras liposucción.** Sanchez-Peña predijo 4,78 g/dL y observó 4,02: sobrestima. Pereira halló 3,8 g/dL con 3,9 L y Kandulu 0,53 g/dL por litro con ultrasonido. Se muestran las estimaciones por separado y se resalta la Hb más baja.
- **Lidocaína.** 35 (ASPS), 45 (Klein) y 50 mg/kg (Florida). Se usa la menor.
- **Procedimientos combinados.** Winocour 2015 halló más riesgo; Chaker 2024, no.
- **Profilaxis.** La ASPS pide considerarla desde 3 puntos; Pannucci 2017 solo halló beneficio desde 7; Swanson 2026 halló más hematomas en abdominoplastia sin menos trombosis.
- **Duración.** La ISAPS dice «más de 3» y «más de 7»; aquí se aplica desde 3 y desde 7, como los niveles de la ASPS, con un aviso en esos dos puntajes.
- **Enoxaparina con IMC ≥ 40.** La regla del Dr. Pantoja y la ISAPS no coinciden. 60 mg cada 12 h no tiene respaldo en desenlaces clínicos. La ISAPS dice «IMC > 40»; aquí se aplica desde 40 para no dejar un hueco.
- **Edad en Caprini.** El formulario de la ASPS solapa los 60 años (41–60 y 60–74); aquí 60 suma 1 punto.

## Lo que no se pudo verificar

- No se halló un límite **colombiano** verificable de volumen ni de horas. El texto completo del consenso de 2009 (Rev Colomb Anestesiol 37:390-403) no se pudo leer.
- Las fuentes marcadas «resumen» no se leyeron completas. La fórmula de Lemmens se leyó en StatPearls.
- Varias fuentes son anteriores a 2022 (Nadler, Lemmens, Caprini, ASPS, Swanson 2012, Appel, Descamps): son las originales de cada fórmula y no se halló un reemplazo validado.
- Las conversiones de volumen a peso toman 1 mL de aspirado ≈ 1 g.

## Cirugía de mama: propuesto y sin programar

- **Injerto graso en aumento híbrido** (Munhoz 2022, PMID 35877935): V = π·r²·p / 4,8. El resumen no define r ni p y no se accedió al texto completo. Los autores deben confirmarlas.
- **Reparto implante e injerto** (Trignano 2022, PMID 36353588): validado solo en 122 pacientes de un grupo y con cifras internas que no cuadran.
- **Escala de Schnur y fórmula de Galveston**: la primera sirve a seguros de EE. UU.; de la segunda no se pudo verificar la fórmula.

## Fuentes

| Id | Cita | Leído | Respalda |
|---|---|---|---|
| `sanchez2026` | [Sanchez-Peña et al. Preoperative Hemoglobin and Body Mass Index as Predictors of Safe Aspirate Volume in Liposuction. Plast Reconstr Surg Glob Open 2026;14(5):e7727. PMID 42145834](https://doi.org/10.1097/GOX.0000000000007727) | texto | Caída de Hb = C × litros aspirados; C por IMC; aspirado máximo según Hb deseada |
| `swanson2012` | [Swanson E. Prospective study of lidocaine, bupivacaine, and epinephrine levels and blood loss in patients undergoing liposuction and abdominoplasty. Plast Reconstr Surg 2012;130(3):702-722. PMID 22929254](https://doi.org/10.1097/PRS.0b013e31825dc408) | resumen | Sangrado = 217,5 mL + 187 mL por litro; + 290 mL con abdominoplastia (superhúmeda, r = 0,65) |
| `zuluaga2025` | [Zuluaga JR, Rangel RA. Variación de la hemoglobina en pacientes sometidos a liposucción. Estudio en clínica de Pereira, Colombia 2022-2023. Cir Plást Iberolatinoam 2025;51(2):155-162](https://doi.org/10.4321/S0376-78922025000200007) | web | Caída de Hb de 3,8 g/dL a las 24 h con 3,9 L de media (contraste) |
| `kandulu2024` | [Kandulu H. Evaluation of Blood Loss in Third-Generation Internal Ultrasound-Assisted Liposuction. Aesthetic Plast Surg 2024;48(2):152-156. PMID 37758855](https://doi.org/10.1007/s00266-023-03633-3) | resumen | Caída de 0,53 ± 0,36 g/dL por litro con ultrasonido (contraste) |
| `asps_lipo` | [Haeck PC et al. Evidence-based patient safety advisory: liposuction. Plast Reconstr Surg 2009;124(4 Suppl):28S-44S. PMID 20827238, y ASPS Practice Advisory on Liposuction](https://doi.org/10.1097/PRS.0b013e3181b52fcd) | web | Gran volumen ≥ 5000 mL; sangrado por técnica; seca solo hasta 100 mL; lidocaína 35 mg/kg |
| `nadler` | [Sharma R, Sharma S. Physiology, Blood Volume. StatPearls, NBK526077 (ecuaciones de Nadler y de Lemmens-Bernstein-Brodsky)](https://www.ncbi.nlm.nih.gov/books/NBK526077/) | web | Volemia de Nadler |
| `lemmens2006` | [Lemmens HJ, Bernstein DP, Brodsky JB. Estimating blood volume in obese and morbidly obese patients. Obes Surg 2006;16(6):773-776. PMID 16756741](https://doi.org/10.1381/096089206777346673) | resumen | Volemia en obesidad = 70/√(IMC/22) mL/kg (ecuación leída en StatPearls) |
| `gao2015` | [Gao FQ et al. Four Methods for Calculating Blood-loss after Total Knee Arthroplasty. Chin Med J 2015;128(21):2856-2860](https://doi.org/10.4103/0366-6999.168041) | web | Pérdida = volemia × (Hb inicial − Hb final)/Hb inicial, y su tendencia a subestimar |
| `appel2010` | [Appel JZ et al. Association between preoperative measurements and resection weight in patients undergoing reduction mammaplasty. Ann Plast Surg 2010;64(5):512-515. PMID 20354427](https://doi.org/10.1097/SAP.0b013e3181cf9f7d) | resumen | Peso de resección = 40,0 × HN + 24,7 × NS + 17,7 × IMC − 1443 |
| `descamps2008` | [Descamps MJL et al. A formula determining resection weights for reduction mammaplasty. Plast Reconstr Surg 2008;121(2):397-400. PMID 18300955](https://doi.org/10.1097/01.prs.0000298319.01574.02) | resumen | Peso de resección = 35,4 × HN + 60,66 × NS − 1239,64 |
| `yan2022` | [Yan et al. Breast Resection Weight Prediction and Insurance Reimbursement in Reduction Mammaplasty: Which Scale Is Reliable? Plast Reconstr Surg 2022;150(4):723e-730e. PMID 35862075](https://doi.org/10.1097/PRS.0000000000009536) | resumen | Ninguna escala fue exacta por debajo de 500 g |
| `gupta2024` | [Gupta N et al. Resection Weight Formulas for Reduction Mammoplasty: A Systematic Review and Regression Analysis. Ann Plast Surg 2024;93(5):643-648. PMID 39445883](https://doi.org/10.1097/SAP.0000000000004114) | resumen | En 1128 pacientes R² de 0,39 con Appel y con Descamps en > 500 g: poco fiables para planear |
| `chow2015` | [Chow I et al. Is There a Safe Lipoaspirate Volume? A Risk Assessment Model of Liposuction Volume as a Function of Body Mass Index. Plast Reconstr Surg 2015;136(3):474-483. PMID 26313819](https://doi.org/10.1097/PRS.0000000000001498) | resumen | > 100 mL por unidad de IMC: OR 4,58 de complicaciones (n = 4534) |
| `cantarelli2009` | [Cantarelli J, Godoy MF. Safe limits for aspirate volume under wet liposuction. Obes Surg 2009;19(12):1642-1645. PMID 19756891](https://doi.org/10.1007/s11695-009-9958-8) | resumen | Aspirado ≤ 5 % del peso con técnica húmeda (n = 30) |
| `cfm2003` | [Conselho Federal de Medicina (Brasil). Resolução CFM nº 1.711/2003, arts. 9 y 10](https://sistemas.cfm.org.br/normas/arquivos/resolucoes/BR/2003/1711_2003.pdf) | web | 7 % del peso (infiltrativa), 5 % (no infiltrativa), 40 % de la superficie corporal |
| `florida` | [Florida Administrative Code 64B8-9.009, Standard of Care for Office Surgery (vigente desde 16-sep-2024)](https://www.law.cornell.edu/regulations/florida/Fla-Admin-Code-Ann-R-64B8-9-009) | web | Consultorio: 4000 cc de grasa sobrenadante, 1000 cc combinada, 8 h, lidocaína 50 mg/kg |
| `asps_ambulatoria` | [ASPS. Considerations for Patient Selection and Procedures in Ambulatory Surgery (actualiza a Haeck 2009, PMID 20827237)](https://www.plasticsurgery.org/documents/Health-Policy/Principles/principle-2021-patient-selection.pdf) | web | Cirugía electiva idealmente de no más de 6 h |
| `hardy2014` | [Hardy KL et al. The impact of operative time on complications after plastic surgery: a multivariate regression analysis of 1753 cases. Aesthet Surg J 2014;34(4):614-622. PMID 24696297](https://doi.org/10.1177/1090820X14528503) | resumen | OR 1,6 tras 3,1 h; 3,1 tras 4,5 h; 4,7 tras 6,8 h |
| `knoedler_aumento` | [Knoedler S et al. Investigating the Impact of Operative Time on Breast Augmentation Outcomes. Ann Plast Surg 2025;95(3):247-252. PMID 40401925](https://doi.org/10.1097/SAP.0000000000004405) | resumen | Aumento con implantes > 91 min: OR 1,93 de complicaciones |
| `knoedler_reduccion` | [Knoedler S et al. Time well spent? The impact of operative time on breast reduction outcomes. J Plast Reconstr Aesthet Surg 2026;113:211-218. PMID 41308381](https://doi.org/10.1016/j.bjps.2025.11.007) | resumen | Reducción > 156 min: OR 1,47 de complicaciones médicas (las quirúrgicas bajaron) |
| `winocour2015` | [Winocour J et al. Abdominoplasty: Risk Factors, Complication Rates, and Safety of Combined Procedures. Plast Reconstr Surg 2015;136(5):597e-606e. PMID 26505716](https://doi.org/10.1097/PRS.0000000000001700) | resumen | Complicaciones mayores de la abdominoplastia sola y combinada |
| `chaker2024` | [Chaker SC et al. Complications and Risks Associated With the Different Types of Abdominoplasties: An Analysis of 55,956 Patients. Aesthet Surg J 2024;44(9):965-975. PMID 38494872](https://doi.org/10.1093/asj/sjae060) | resumen | Sin riesgo añadido significativo por combinar (contradice a Winocour) |
| `kaoutzanis2017` | [Kaoutzanis C et al. Cosmetic Liposuction: Preoperative Risk Factors, Major Complication Rates, and Safety of Combined Procedures. Aesthet Surg J 2017;37(6):680-694. PMID 28430878](https://doi.org/10.1093/asj/sjw243) | resumen | Liposucción sola 0,7 % de complicaciones mayores; combinada RR 4,81 |
| `tev_combinados` | [Winocour J et al. Venous Thromboembolism in the Cosmetic Patient: Analysis of 129,007 Patients. Aesthet Surg J 2017;37(3):337-349. PMID 28207041](https://doi.org/10.1093/asj/sjw173) | resumen | TEV 0,20 % en combinados frente a 0,04 % en procedimiento único |
| `klein2016` | [Klein JA, Jeske DR. Estimated Maximal Safe Dosages of Tumescent Lidocaine. Anesth Analg 2016;122(5):1350-1359. PMID 26895001](https://doi.org/10.1213/ANE.0000000000001119) | resumen | Lidocaína tumescente: 28 mg/kg sin liposucción y 45 mg/kg con ella (14 voluntarios) |
| `asps_vte` | [Murphy RX et al. Evidence-based practices for thromboembolism prevention: summary of the ASPS Venous Thromboembolism Task Force Report. Plast Reconstr Surg 2012;130(1):168e-175e. PMID 22743901 (informe completo en plasticsurgery.org)](https://doi.org/10.1097/PRS.0b013e318254b4ee) | web | Ítems y puntos de Caprini 2005; conducta con 3–6 y con ≥ 7 |
| `pannucci2017` | [Pannucci CJ et al. Individualized VTE Risk Stratification Using the 2005 Caprini Score to Identify the Benefits and Harms of Chemoprophylaxis in Surgical Patients: A Meta-analysis. Ann Surg 2017;265(6):1094-1103. PMID 28106607](https://doi.org/10.1097/SLA.0000000000002126) | resumen | Beneficio de la quimioprofilaxis solo con Caprini ≥ 7 |
| `pannucci2011` | [Pannucci CJ et al. Validation of the Caprini risk assessment model in plastic and reconstructive surgery patients. J Am Coll Surg 2011;212(1):105-112. PMID 21093314](https://doi.org/10.1016/j.jamcollsurg.2010.08.018) | resumen | TEV a 60 días de 11,3 % con Caprini > 8 sin quimioprofilaxis |
| `isaps2024` | [ISAPS Patient Safety Committee. Deep Venous Thrombosis and Pulmonary Embolism: Stratification and Prophylaxis in Aesthetic Surgery, 15-dic-2024](https://isaps.org/media/y31nfk00/241215_isaps-patient-safety-update_dvtpluspe_on-website.pdf) | web | Enoxaparina 40 mg cada 24 h, o 30 mg cada 12 h con IMC > 40; inicio 6–8 h o 12 h tras la cirugía; 1 semana y 4 semanas |
| `swanson2026` | [Swanson E. A Systematic Review of the Efficacy of Venous Thromboembolism Prevention Protocols in Abdominoplasty Patients and the Risk of Bleeding. Ann Plast Surg 2026;96(2):197-206. PMID 41576238](https://doi.org/10.1097/SAP.0000000000004626) | resumen | Abdominoplastia: hematoma 4,7 % con quimioprofilaxis y 0,6 % sin ella, sin reducción significativa de TEV |
| `cima_enoxaparina` | [AEMPS-CIMA. Ficha técnica de enoxaparina sódica (texto revisado en febrero de 2022)](https://cima.aemps.es/cima/dochtml/ft/62471/FichaTecnica_62471.html) | web | 40 mg/día en riesgo alto; 20 mg/día con aclaramiento 15–30; TIH; bajo peso; 12 h antes de punción neuroaxial |
| `libro_v105` | [IA de Anestesia y Obesidad, regla de enoxaparina por IMC de la v105 (decisión del Dr. Pantoja, 21-dic-2026)](https://github.com/rafaelpantojaalvarez-hub/Anestesia_y_Obesidad-ES-21/blob/main/tools/agente/web/parches_publicacion/patch_v105_enoxaparina.md) | texto | IMC 40–49,9: 40 mg cada 12 h; ≥ 50: 60 mg cada 12 h sin respaldo en desenlaces clínicos |
| `mess2024` | [Mess SA, Stephanos. Temperance With Tranexamic Acid: Increased Risk of Venous Thromboembolism in Abdominoplasty. Aesthet Surg J Open Forum 2024;6:ojae044. PMID 38962469](https://doi.org/10.1093/asjof/ojae044) | resumen | TEV en 4 de 98 abdominoplastias con ácido tranexámico tumescente y 0 de 399 antes (no prueba causalidad) |
