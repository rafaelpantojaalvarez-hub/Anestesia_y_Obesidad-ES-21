# -*- coding: utf-8 -*-
# v76: referencias nuevas y tipo 'box' en typeset.py (capítulo 18, comentarios del Dr. Barach)
import re
D = '/home/user/Anestesia_y_Obesidad-ES-21/tools/capitulo18/'
s = open(D+'refs.py', encoding='utf-8').read()
# quitar las dos referencias de HPI (ya no se citan)
s = re.sub(r"^ 'moh':.*\n", '', s, flags=re.M)
s = re.sub(r"^ 'sri':.*\n", '', s, flags=re.M)
new = r'''
 # --- v76: comentarios del Dr. Barach
 'hol': ("Holden RJ, Carayon P, Gurses AP et al", "SEIPS 2.0: a human factors framework for studying and improving the work of healthcare professionals and patients. Ergonomics. 2013; 56:1669-86"),
 'car': ("Carayon P, Wooldridge A, Hoonakker P, Hundt AS y Kelly MM", "SEIPS 3.0: human-centered design of the patient journey for patient safety. Appl Ergon. 2020; 84:103033"),
 'rea': ("Reason J", "Human error: models and management. BMJ. 2000; 320:768-70"),
 'hw': ("Hollnagel E, Wears RL y Braithwaite J", "From Safety-I to Safety-II: a white paper. The Resilient Health Care Net: University of Southern Denmark, University of Florida, Macquarie University; 2015"),
 'kel': ("Kelly N, Blake S y Plunkett A", "Learning from excellence in healthcare: a new approach to incident reporting. Arch Dis Child. 2016; 101:788-91"),
 'rub25': ("Rubino F, Cummings DE, Eckel RH et al", "Definition and diagnostic criteria of clinical obesity. Lancet Diabetes Endocrinol. 2025"),
 'asos': ("Biccard BM, Madiba TE, Kluyts HL et al", "Perioperative patient outcomes in the African Surgical Outcomes Study: a 7-day prospective observational cohort study. Lancet. 2018; 391:1589-98"),
 'mea': ("Meara JG, Leather AJM, Hagander L et al", "Global Surgery 2030: evidence and solutions for achieving health, welfare, and economic development. Lancet. 2015; 386:569-624"),
 'gel': ("Gelb AW, Morriss WW, Johnson W y Merry AF", "World Health Organization-World Federation of Societies of Anaesthesiologists (WHO-WFSA) International Standards for a Safe Practice of Anesthesia. Can J Anaesth. 2018; 65:698-708"),
 'urb': ("Urbach DR, Govindarajan A, Saskin R, Wilton AS y Baxter NN", "Introduction of surgical safety checklists in Ontario, Canada. N Engl J Med. 2014; 370:1029-38"),
 'dix': ("Dixon-Woods M, Bosk CL, Aveling EL, Goeschel CA y Pronovost PJ", "Explaining Michigan: developing an ex post theory of a quality improvement program. Milbank Q. 2011; 89:167-205"),
 'pat': ("Patterson MD, Geis GL, Falcone RA, LeMaster T y Wears RL", "In situ simulation: detection of safety threats and teamwork training in a high risk emergency department. BMJ Qual Saf. 2013; 22:468-77"),
 'tst': ("King HB, Battles J, Baker DP et al", "TeamSTEPPS: team strategies and tools to enhance performance and patient safety. En: Henriksen K, Battles JB, Keyes MA y Grady ML, eds. Advances in patient safety: new directions and alternative approaches. Vol 3. Rockville: AHRQ; 2008"),
 'wat': ("Waters TR", "When is it safe to manually lift a patient? Am J Nurs. 2007; 107:53-8"),
 'mhra': ("Medicines and Healthcare products Regulatory Agency (MHRA)", "GLP-1 and dual GIP/GLP-1 receptor agonists: potential risk of pulmonary aspiration during general anaesthesia or deep sedation. Drug Safety Update. 2025; 18(6):1"),
 'gha': ("Ghaferi AA, Birkmeyer JD y Dimick JB", "Variation in hospital mortality associated with inpatient surgery. N Engl J Med. 2009; 361:1368-75"),
 'ips': ("Starmer AJ, Spector ND, Srivastava R et al", "Changes in medical errors after implementation of a handoff program. N Engl J Med. 2014; 371:1803-12"),
 'cat': ("Catchpole KR, de Leval MR, McEwan A et al", "Patient handover from surgery to intensive care: using Formula 1 pit-stop and aviation models to improve safety and quality. Paediatr Anaesth. 2007; 17:470-8"),
 'tae': ("Taenzer AH, Pyke JB, McGrath SP y Blike GT", "Impact of pulse oximetry surveillance on rescue events and intensive care unit transfers: a before-and-after concurrence study. Anesthesiology. 2010; 112:282-7"),
 'kha': ("Khanna AK, Bergese SD, Jungquist CR et al", "Prediction of opioid-induced respiratory depression on inpatient wards using continuous capnography and oximetry: an international prospective, observational trial. Anesth Analg. 2020; 131:1012-24"),
 'bol': ("Bolden N et al", "Postoperative critical events associated with obstructive sleep apnea: results from the Society of Anesthesia and Sleep Medicine OSA Registry. Anesth Analg. 2020; PMID 32925320"),
 'myl': ("Myles PS et al", "Standardised Endpoints in Perioperative Medicine (StEP) initiative: series of consensus definitions. Br J Anaesth. 2018 y años siguientes"),
 'cdr': ("Agency for Healthcare Research and Quality (AHRQ)", "Communication and Optimal Resolution (CANDOR) toolkit. Rockville, MD: AHRQ; 2016"),
}
'''
i = s.rstrip().rfind('}')
s = s[:i].rstrip('\n') + '\n' + new.lstrip('\n')
open(D+'refs.py', 'w', encoding='utf-8').write(s)

t = open(D+'typeset.py', encoding='utf-8').read()
t = t.replace("        elif t == 'case': scan(b[1])\n",
              "        elif t == 'case': scan(b[1])\n        elif t == 'box':\n            scan(b[1])\n            for i in b[2]: scan(i)\n", 1)
box = '''        elif t == 'box':
            rows = [[Paragraph(cite(b[1]), ParagraphStyle('bt', fontName='PagB', fontSize=10.2, leading=13, textColor=BLUE))]]
            for it in b[2]:
                if it.startswith('- '):
                    rows.append([Paragraph(cite(it[2:]), S['smli'], bulletText='–')])
                else:
                    rows.append([Paragraph(cite(it), S['sm'])])
            tb = Table(rows, colWidths=[TW])
            tb.setStyle(TableStyle([('BACKGROUND', (0,0), (-1,-1), colors.Color(.935,.953,.972)),
                                    ('LINEABOVE', (0,0), (-1,0), .8, BLUE), ('LINEBELOW', (0,-1), (-1,-1), .8, BLUE),
                                    ('LEFTPADDING', (0,0), (-1,-1), 8), ('RIGHTPADDING', (0,0), (-1,-1), 8),
                                    ('TOPPADDING', (0,0), (-1,0), 8), ('TOPPADDING', (0,1), (-1,-1), 1),
                                    ('BOTTOMPADDING', (0,0), (-1,-2), 1), ('BOTTOMPADDING', (0,-1), (-1,-1), 8)]))
            story.extend([Spacer(1, 6), tb, Spacer(1, 8)]); after_head = False
'''
t = t.replace("        elif t == 'keys':\n            hh =", box + "        elif t == 'keys':\n            hh =", 1)
open(D+'typeset.py', 'w', encoding='utf-8').write(t)
print('ok')
