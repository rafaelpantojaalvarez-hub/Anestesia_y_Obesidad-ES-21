# -*- coding: utf-8 -*-
import sys
P = '/home/user/Anestesia_y_Obesidad-ES-21/tools/capitulo18/content_en.py'
s = open(P, encoding='utf-8').read()
E = []
def r(old, new):
    E.append((old, new))

# --- caja de etiquetas de evidencia (inicio)
r(''' ('h1', "18.1.", "Obesity as a Patient and System Safety Problem"),''',
''' ('box', "How to read the evidence in this chapter", [
   "Each statement carries one of these labels; they help weigh how far each recommendation can be trusted.",
   "- <b>Guideline or consensus.</b> Recommendation of a professional society or an expert panel, with its own grading.",
   "- <b>Trial or systematic review.</b> Randomized trials and meta-analyses; heterogeneity and quality are stated when known.",
   "- <b>Observational data.</b> Audits, registries, closed claims, and cohort studies; they show association, not causation.",
   "- <b>Expert level.</b> Proposal of the authors without outcome data: a reasonable practice, not a validated recommendation.",
 ]),
 ('h1', "18.1.", "Obesity as a Patient and System Safety Problem"),''')
# --- SEIPS
r("(figure 18.1) {sta}", "(figure 18.1) {hol}")
r("more equipment, more staff, and more space.\"),",
  "more equipment, more staff, and more space. The SEIPS 3.0 extension follows the patient journey across settings {car}, which fits this chapter: the main risks lie at transitions (operating room, PACU, ward, home) rather than inside a single room.\"),")
r("Didactic diagram based on the model {sta}", "Didactic diagram based on the model {hol}")
r("(Reason’s conceptual framework; expert level). The clinical case at the end of the chapter is built on that logic.",
  "(Reason’s model {rea}). A gap also separates work as imagined from work as done {hw}: obesity protocols assume that the right table, hoist, and staff are present, whereas the night shift often adapts around their absence, and that gap is where the risk lives. The clinical case at the end of the chapter is built on that logic.")
r("For that reason, Safety-II is proposed here as a complement to event review and not as a replacement for it.",
  "For that reason, Safety-II {hw} is proposed here as a complement to event review and not as a replacement for it. A practical, low-cost way for departments to capture what goes well is the «Learning from Excellence» report {kel}.")
# --- NAP
r("four times as frequent in morbid obesity;", "four times as frequent in class 3 obesity (BMI ≥40 kg/m²; NAP4 used the term «morbid obesity»);")
r("the deficit is systemic and preventable.\"),",
  "the deficit is systemic and preventable. It is worth stating why NAP works as a method, because section 18.8.2 proposes copying it: a national activity survey provides the denominator, an independent multidisciplinary panel reviews every case, and the findings are fed back nationally. That method, and not only the numbers, is what Latin America can adopt.\"),")
# --- paradoja
r("and it is lost in superobesity with metabolic syndrome, which doubles the risk of death {gla}. The paradox does not justify",
  "and it is lost with BMI ≥50 kg/m² and metabolic syndrome, which doubles the risk of death {gla}. Selection bias also contributes: surgeons and centers may decline higher-risk patients with high BMI, so the patients who reach surgery are healthier than average and aggregate outcomes look better than practice is. The 2025 Lancet Diabetes & Endocrinology Commission redefined clinical and preclinical obesity beyond BMI {rub25}, which supports the argument that BMI alone is a poor risk descriptor. The paradox does not justify")
# --- brecha global
r("with funding for data collectors as an obstacle {kif}. I found no obesity-specific anesthetic outcome data from low-income countries; therefore",
  "with funding for data collectors as an obstacle {kif}. In the African Surgical Outcomes Study, in-hospital mortality after surgery was twice the global average despite a younger, lower-risk population, and most deaths followed complications, a failure-to-rescue signal {asos}. National Surgical, Obstetric and Anaesthesia Plans (NSOAPs) are the policy route recommended by the Lancet Commission on Global Surgery to close these gaps {mea}. No obesity-specific anesthetic outcome data from low-income countries were identified; therefore")
# --- checklist
r("and compliance is audited {als,hab}.",
  "and compliance is audited {als,hab}. In Ontario, mandatory adoption of the checklist produced no significant fall in mortality {urb}; together with the original study, this shows that how the checklist is implemented matters more than its existence, and a qualitative analysis of the Michigan program describes the contextual conditions behind effective implementation {dix}.")
r("The checklist must be completed in substance and not as a formality.\"),",
  "The checklist must be completed in substance and not as a formality. For the patient with obesity, it is preferable to add obesity items to the existing WHO sign-in rather than to create a parallel checklist.\"),")
# --- simulación
r("I found no obesity-specific trials, so the recommendation is expert-level.\"),",
  "no obesity-specific trials were identified, so the recommendation is expert-level. In situ simulation can also work as a systems probe: it detects latent safety threats, such as a missing table extension, a hoist that does not reach, or a front-of-neck kit that is not in the room {pat}. An unannounced bariatric drill twice a year in the operating room, PACU, and ward, with the findings logged as safety reports, is recommended (expert level); team training programs such as TeamSTEPPS have a broader evidence base {tst}.\"),")
# --- líder + caja
r("devotes sections to human factors and training {ahm}.\"),",
  "devotes sections to human factors and training {ahm}. The role should be interprofessional, because nurses, operating department practitioners, and porters carry much of the handling risk.\"),\n"
  " ('box', \"Role description of the anesthesia obesity lead (expert-level proposal)\", [\n"
  "   \"- <b>Protected time</b> in the job plan.\",\n"
  "   \"- <b>Equipment audit:</b> table, hoist, airway kit, and monitors checked against table 18.1.\",\n"
  "   \"- <b>Training calendar:</b> simulation, patient handling, and airway workshops.\",\n"
  "   \"- <b>Case review:</b> debriefing of critical events and near misses.\",\n"
  "   \"- <b>Data and indicators:</b> regular reports to the department (section 18.8.1).\",\n"
  "   \"- <b>Links</b> with surgery, nursing, and portering teams.\",\n"
  " ]),")
# --- equipamiento / personal
r("exposes them to musculoskeletal injury (expert level; I did not review specific data for this edition).\"),",
  "exposes them to musculoskeletal injury. Safe-patient-handling programs and lifting equipment reduce staff injuries, and NIOSH guidance sets a recommended maximum of about 35 lb (16 kg) for manual patient lifting {wat}. Staff injury is also a patient-safety issue, through sick leave and short staffing.\"),")
r("intraosseous needles of adequate length\"]],",
  "intraosseous needles of adequate length\"],\n    [\"Imaging\",\"Weight limits of the CT and MRI tables and bore diameter checked beforehand\"],\n    [\"Facility\",\"Doors, lifts, toilets, and mortuary able to take bariatric patients\"]],")
r(''' ('h2', "18.4.2.", "Low-Resource Settings and WHO-WFSA Standards"),''',
''' ('p', "A list of equipment is not the same as equipment available at 02:00. For each item, record who checks it, how often, and where it is kept; a monthly «bariatric readiness» walk-round with a simple checklist is a practical, auditable defense."),
 ('h2', "18.4.2.", "Low-Resource Settings and WHO-WFSA Standards"),''')
r("International Standards for a Safe Practice of Anaesthesia are the minimum reference.",
  "International Standards for a Safe Practice of Anaesthesia are the minimum reference {gel}.")
r("not a validated recommendation.\"),",
  "not a validated recommendation.\"),\n ('p', \"Some rows can be mapped to the WHO-WFSA tiers {gel}. Oximetry with audible alarm, blood pressure monitoring, the continuous presence of a trained provider, and a recovery area with oxygen, suction, and a means of ventilation are HIGHLY RECOMMENDED (the functional equivalent of mandatory standards); waveform capnography, neuromuscular monitoring, and an oxygen supply failure alarm are RECOMMENDED. The tiers of the other rows (airway equipment, technique) were not verified. The Lifebox oximeter program is an example of a feasible minimum.\"),")
# --- 18.5
r("here they are summarized from the perspective of system defenses (table 18.3).\"),",
  "here they are summarized from the perspective of system defenses (table 18.3). Defenses differ in strength, following the hierarchy of controls (ISMP): forcing functions and automation are the strongest, then standardization and checklists, then rules and education. Most of the defenses listed here are at the weaker end. Examples of strong defenses are EHR fields that make height and weight mandatory and automatically calculate ideal and lean body weight, smart-pump libraries with obesity limits, standard drug concentrations, and capnography built into the PACU and ward bed.\"),")
r("80 patients with morbid obesity", "80 patients with class 3 obesity")
r("does not include the liquid diet {elb} (Chapters 5 and 6).\"),",
  "does not include the liquid diet {elb} (Chapters 5 and 6). Medication reconciliation is also a safety point: many patients obtain these drugs privately, online, or as compounded products and do not report them, so pre-assessment should ask specifically about private or compounded weight-loss drugs. The UK MHRA issued a 2025 warning about aspiration risk despite fasting {mhra}.\"),")
r("[\"Failure to rescue\",\"Tachycardia as an early sign of leak\",",
  "[\"Failure to rescue\",\"Hospitals with similar complication rates differ in mortality because of rescue {gha}; tachycardia as an early sign of leak\",")
# --- 18.6
r("early neuraxial analgesia are recommended (Chapter 16).\"),",
  "early neuraxial analgesia are recommended (Chapter 16).\"),\n"
  " ('box', \"Neuraxial anesthesia: supply-chain safety\", [\n"
  "   \"The fungal meningitis outbreaks in Mexico (Durango, 2022-23, and Matamoros, 2023) followed spinal anesthesia, many in obstetric patients, and were linked to contaminated drugs and supplies. A chapter that promotes early neuraxial techniques in obstetric obesity should therefore add safeguards on the supply chain (expert level):\",\n"
  "   \"- <b>Drug sourcing:</b> authorized suppliers and verification of the product.\",\n"
  "   \"- <b>Single-use vials,</b> not shared between patients.\",\n"
  "   \"- <b>Aseptic preparation</b> of neuraxial drugs and supplies.\",\n"
  "   \"- <b>Traceability:</b> record the lot numbers used in each patient, so that an alert can be answered quickly.\",\n"
  " ]),")
r("<b>Urgent surgery and superobesity.</b>", "<b>Urgent surgery and BMI ≥50 kg/m².</b>")
r("I found no studies specific to disasters or mass-casualty incidents in patients with obesity; it is reasonable for contingency plans to include bariatric capacity (stretchers, hoists, ambulances, and tables) and staff training (expert level).\"),",
  "No studies specific to disasters or mass-casualty incidents in patients with obesity were identified; it is reasonable for contingency plans to include bariatric capacity (stretchers, hoists, ambulances, and tables) and staff training (expert level). Hospital evacuation plans (fire, flood, power loss) often assume that patients can be carried down stairs; patients with severe obesity need evacuation sleds, extra staff per patient, and early movement. Bariatric patients should be included in surge and evacuation exercises and in transfer agreements with receiving hospitals; the evacuations during Hurricane Katrina showed how hard this is when unplanned (expert level).\"),")
# --- 18.7
r("follow a structured format with the airway plan, doses, events, and surveillance plan (expert level).\"),",
  "follow a structured format with the airway plan, doses, events, and surveillance plan (expert level). The I-PASS program reduced medical errors by 23 % and preventable adverse events by 30 % {ips}, and a structured handover from the operating room to the ICU, modeled on Formula 1 pit stops and aviation, improved handover quality {cat}. A minimum of five items is suggested for the patient with obesity (expert level):\"),\n"
  " ('bul', [\n"
  "  \"Airway grade and plan.\",\n"
  "  \"Doses by weight descriptor.\",\n"
  "  \"OSA and CPAP.\",\n"
  "  \"Events during the case.\",\n"
  "  \"Level of surveillance, with escalation criteria.\",\n"
  " ]),")
r("without respiratory support; continuous capnography", "without respiratory support {bol}; continuous capnography")
r("when oxygen is discontinued {cha}.\"),",
  "when oxygen is discontinued {cha}. In a before-and-after study on a surgical ward, continuous pulse oximetry surveillance reduced rescue events and ICU transfers {tae}, and the PRODIGY score can help select who needs continuous monitoring {kha}. Surveillance only works with tuned alarm thresholds, to limit alarm fatigue, and a defined responder (expert level).\"),")
r("Failure to rescue is the inability to recognize and treat deterioration in time. In 500 patients",
  "Failure to rescue is the inability to recognize and treat deterioration in time. The foundational study found that hospitals with high and low surgical mortality had similar complication rates; the difference was rescue {gha}, which is the strongest argument for investing in postoperative systems. In 500 patients")
# --- 18.8
r("('p', \"Proposed indicators (to adapt locally): percentage of patients with BMI and STOP-Bang recorded, airway plan and specific briefing, TOF ≥0.9 documented before extubation, desaturations < 90 % at induction and in PACU, unplanned reintubation, naloxone use, rapid response activations in the first 24 hours, unplanned ICU admission, 30-day thromboembolism, positioning injuries, and debriefing after critical events. In NAP7,",
  "('p', \"Proposed indicators (to adapt locally), organized by Donabedian category, each with a numerator and a denominator:\"),\n"
  " ('bul', [\n"
  "  \"<b>Structure.</b> Bariatric equipment available (table 18.1) and checked monthly; capnography in the PACU and ward; obesity lead appointed.\",\n"
  "  \"<b>Process.</b> Percentage of patients with BMI and STOP-Bang recorded, airway plan and specific briefing, TOF ≥0.9 documented before extubation, structured handover, and debriefing after critical events.\",\n"
  "  \"<b>Outcome.</b> Desaturations < 90 % at induction and in PACU, unplanned reintubation, naloxone use, rapid response activations in the first 24 hours, unplanned ICU admission, 30-day thromboembolism, and positioning injuries.\",\n"
  "  \"<b>Balancing measures.</b> Cancellations or refusals of patients with high BMI, so that safety gains are not achieved by excluding patients.\",\n"
  " ]),\n"
  " ('p', \"Every indicator should be stratified by BMI class, because aggregate rates hide disparities, and displayed over time with run charts or statistical process control rather than annual averages. In NAP7,")
r("I found no publications on an anesthetic outcome registry of the Latin American Confederation of Anesthesiology Societies (CLASA) with obesity data.",
  "No publications on an anesthetic outcome registry of the Latin American Confederation of Anesthesiology Societies (CLASA) with obesity data were identified.")
r("and mortality (expert-level proposal).\"),",
  "and mortality (expert-level proposal). Two elements should be borrowed: NAP-style methods (an activity-survey denominator plus panel review of serious events) and the standard outcome definitions of the StEP-COMPAC initiative {myl}, so that the data are comparable internationally. The registry also needs governance: data protection, ethics approval, and feedback to the contributing hospitals.\"),")
r("quality review {acs}. In Colombia,",
  "quality review {acs}. Accreditation can be widened beyond bariatric programs: hospital accreditation (Joint Commission International, DNV, and national schemes such as Colombia’s Sistema Único de Acreditación, run through ICONTEC) and the IFSO and Surgical Review Corporation centers of excellence are a lever to make bariatric readiness standards (equipment, lead, indicators) mandatory rather than optional (expert level). In Colombia,")
r("A meta-analysis of 43 studies on the prediction of intraoperative hypotension found that the hypotension prediction index (HPI) reduced the duration of hypotension and had an AUROC of 0.89, versus 0.79 for other models, in which it is unclear whether they reduce hypotension {moh}. A small trial (34 patients) reduced hypotension events without differences in clinical outcomes {sri}. Recent reviews propose",
  "Any AI defense carries its own human-factors risks: automation bias (following the tool when it is wrong), alert fatigue, deskilling, and unclear accountability when the human overrides or follows the tool. Recent reviews propose")
r("I found no models validated specifically in patients with obesity;", "No models validated specifically in patients with obesity were identified;")
# --- 18.9
r("I found no disclosure studies specific to the patient with obesity (expert level).\"),",
  "no disclosure studies specific to the patient with obesity were identified (expert level). Three evidence-based elements strengthen it: communication-and-resolution programs, such as the AHRQ CANDOR toolkit for disclosure {cdr}; support for clinicians after an event (second victims) within a Just Culture; and family-activated rapid response («Condition H»), which fits the emphasis on patient engagement in escalation.\"),")
# --- 18.10
r("Table 18.4 proposes an evidence-based checklist, to be adapted to the institutional protocol.",
  "Table 18.4 proposes an evidence-informed checklist, which has not been validated, to be adapted to the institutional protocol. Before use, it should be tested locally for usability and piloted, its items embedded in the WHO checklist and the EHR, and its completion audited in substance, not just ticks.")
# --- casos
r("  \"<b>People.</b> Anesthesiologist in training",
  "  \"<b>First system decision.</b> Should she be operated on at all on a Saturday night? If it is clinically safe to defer to a supervised daytime list (NCEPOD principle), deferral removes several latent failures at once.\",\n  \"<b>People.</b> Anesthesiologist in training")
r("debriefing, without seeking individual blame.\",",
  "debriefing, without seeking individual blame.\",\n  \"<b>Closing the loop.</b> Define who leads the debrief, what is reported, what changes afterwards (for example, side extensions stored in the theatre and capnography on the ward), and how the trainee is supported.\",")
r("lesson {sta}.\", 'fig18_5.jpg'", "lesson {hol}.\", 'fig18_5.jpg'")
r("so that they do not depend on one attentive person.\"),",
  "so that they do not depend on one attentive person. To capture and spread this success, it can be written up as a «Learning from Excellence» report and shared at the departmental meeting, so that the Safety-II lesson becomes routine {kel}.\"),")
r("{sta,duf,bir}", "{hol,duf,bir}")
r("\"The obesity paradox does not authorize relaxing safety, and weight bias degrades it {cul,cro}.\",",
  "\"The obesity paradox does not authorize relaxing safety, and weight bias degrades it {cul,cro}.\",\n   \"Design out reliance on individual vigilance: forcing functions, standard equipment, and scheduling rules beat heroics.\",\n   \"Measure what matters, stratify by BMI class, and feed the results back to the teams.\",")

for old, new in E:
    n = s.count(old)
    if n != 1:
        print('FALLO', n, old[:90]); sys.exit(1)
    s = s.replace(old, new)
open(P, 'w', encoding='utf-8').write(s)
print('EN ok', len(E))
