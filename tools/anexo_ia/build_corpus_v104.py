# -*- coding: utf-8 -*-
"""Corpus v104 (21-dic-2026) = corpus v103 + decisiones de dosis de los 43 puntos (v104) + página sin número A1.10 (ACOD).
- Fragmentos del anexo A1: se regeneran desde content_es/en.py (nuevo) y se comparan con los del contenido v103 (git: 6d48411) para sustituir los que cambian.
- Cuerpo: sustituciones de frases (mismas que tools/v104/spec104.py). Las tablas 8.2 y 14.2 no están en el corpus (solo su pie): las dosis viven en la calculadora.
- Página nueva sin número tras A1: ES pdf 327 / EN pdf 328; desde ahí la numeración PDF es +1 (ES 386 / EN 387).
Uso (raíz del repo): python3 -I tools/anexo_ia/build_corpus_v104.py ES_v104.pdf EN_v104.pdf (PDF finales, para el texto de las páginas A1)."""
import json, os, re, sys, html, difflib, subprocess, importlib.util
AQUI = os.path.dirname(os.path.abspath(__file__)); RAIZ = os.path.join(AQUI, '..', '..')
SRC = os.path.join(RAIZ, 'corpus', 'v103'); DST = os.path.join(RAIZ, 'corpus', 'v104'); os.makedirs(DST, exist_ok=True)
OLD = os.environ.get('OLD_AI', '/tmp/w/old/tools/anexo_ia')
pdfs = {'es': sys.argv[1], 'en': sys.argv[2]}
NEWPG = {'es': 327, 'en': 328}; A1PAGES = {'es': range(319, 327), 'en': range(320, 328)}
sys.path.insert(0, os.path.join(AQUI, '..', 'v104'))

def plain(s): return html.unescape(re.sub(r'</?(?:b|i|u|br|sup|sub|super|font|strike|a|span|para|greek)(?:\s[^>]*)?/?>', '', s))
def load(dirp, lang):
    sys.path.insert(0, dirp)
    for m in [k for k in sys.modules if k.startswith('content_')]: del sys.modules[m]
    mod = importlib.import_module('content_' + lang); mods = dict(ES=mod.ES, REFS=mod.REFS); sys.path.pop(0)
    for m in [k for k in sys.modules if k.startswith('content_')]: del sys.modules[m]
    return mods

def gen(c):
    L = c['ES']; refs = c['REFS']; out = []
    def cite(s): return re.sub(r'\{([a-z0-9,]+)\}', lambda m: '(' + '; '.join(refs[k][0].split(',')[0] + ' — ' + refs[k][1] for k in m.group(1).split(',')) + ')', s)
    def add(t): out.append(plain(cite(t)))
    add(L['label'] + '. ' + ' '.join(L['title']) + '\n' + '\n'.join(L['objectives']))
    h2 = ('', '')
    for b in L['sections']:
        k = b[0]
        if k == 'h1': h2 = ('', '')
        elif k == 'h2': h2 = (b[1], b[2])
        elif k == 'p': add(('%s %s\n' % h2 if h2[0] else '') + b[1])
        elif k == 'bul': add('\n'.join('- ' + x for x in b[1]))
        elif k == 'box': add(b[1] + '\n' + '\n'.join(b[2]))
        elif k == 'keys': add(L['keyh'] + ' (' + ')\n' + '\n'.join('- ' + x for x in b[1]))
        elif k == 'fig': add((L['figura'].capitalize()) + ' (): ' + b[2])
        elif k == 'tab':
            rows = b[3]; hdr = rows[0]; cap = '%s %s. %s' % (L['tabla'].capitalize(), b[1], b[2])
            for r in rows[1:]: add(cap + '\n' + ' | '.join('%s: %s' % (h, c) for h, c in zip(hdr, r) if c))
    return out

def flex(s):
    return r'\s+'.join(re.escape(w) for w in s.split())
# ---- sustituciones del cuerpo (ES, EN) ----
ES = [
 ('dexametasona, antagonista 5-HT3 y, en muchos protocolos, un antagonista NK1 (aprepitant); considerar', 'dexametasona, antagonista 5-HT3 y, en muchos protocolos, un tercer antiemético; considerar'),
 ('como añadir aprepitant o droperidol, o usar', 'como añadir droperidol o usar'),
 ('eritromicina 3 mg/kg una a dos horas antes de la inducción, según el consenso británico [10].', 'eritromicina 3 mg/kg de peso ideal una a dos horas antes de la inducción, según el consenso británico [10]; vía de administración no verificada.'),
 ('(omeprazol o esomeprazol 40 mg;', '(omeprazol 40 mg, fuera de ficha, en perfusión de 20–30 min, o esomeprazol 40 mg;'),
 ('metoclopramida 10 mg IV en pacientes con riesgo de vaciamiento gástrico lento (diabetes, reflujo, hernia hiatal). Su efecto sobre el contenido gástrico de los pacientes tratados con AR-GLP-1 no está demostrado.',
  'metoclopramida 10 mg IV en pacientes con riesgo de vaciamiento gástrico lento (diabetes, reflujo, hernia hiatal). Su efecto sobre el contenido gástrico de los pacientes tratados con AR-GLP-1 no está demostrado. Dosis máxima: 30 mg al día.'),
 ('sin superar 4 g al día (3 g al día si hay hepatopatía, consumo de alcohol o desnutrición). En el paciente con obesidad no se aumenta la dosis por el peso. La primera dosis se administra antes de la incisión o durante la cirugía.',
  'sin superar 4 g al día (3 g con hepatopatía, alcohol, desnutrición, deshidratación, síndrome de Gilbert o peso < 50 kg). Si el aclaramiento de creatinina es de 10–50 mL/min, cada 6 h; < 10, cada 8 h. En la obesidad la dosis es fija, sin aumentar por el peso. Primera dosis antes de la incisión o durante la cirugía.'),
 ('Remifentanilo: peso ideal o peso magro. Dosificarlo', 'Remifentanilo: peso ideal. Dosificarlo'),
 ('a omitir una dosis o continuarla antes de una endoscopia alta electiva: el contenido gástrico clínicamente significativo bajó del 25 % al 3,1 % al omitirla, sin eventos adversos atribuibles a la pausa [31]. Es un estudio pequeño, de endoscopia y detenido de forma precoz, pero es el primer dato experimental a favor de omitir una sola dosis semanal.',
  'a omitir una dosis (semanal o diaria) o continuarla antes de una endoscopia alta: el contenido gástrico significativo bajó del 25 % al 3,1 % al omitirla, sin eventos adversos atribuibles [31]. Con líquidos claros el día previo no hubo casos en colonoscopia. Es un estudio pequeño y detenido de forma precoz, y el artículo tiene dos correcciones publicadas.'),
 ('sin significación estadística [36, 37].', 'sin significación estadística [36, 37]. Discordante: un metaanálisis de endoscopia (39 estudios) halló OR 2,29 (1,36–3,87); sin verificar.'),
 ('siguen en estudio [14,15].', 'siguen en estudio [14,15]. Validado con IMC < 40, 0–500 mL, adultas no embarazadas.'),
 ('Profilaxis extendida tras el alta (habitualmente 2–4 semanas) en pacientes de alto riesgo: TEV previo, IMC muy elevado, SHO, movilidad limitada, cirugía revisional o prolongada.',
  'Profilaxis extendida tras el alta en pacientes de alto riesgo (TEV previo, IMC muy elevado, SHO, movilidad limitada, cirugía revisional o prolongada): HBPM las primeras 4 semanas y, si hay que prolongarla, un anticoagulante oral directo después [E] (capítulo 17).'),
 ('5.000 U por vía subcutánea cada 8 h si el peso es < 100 kg. Hay pocos datos con IMC ≥ 40, y 7.500 U cada 8 h puede aumentar el sangrado sin mayor protección con peso ≥ 100 kg [24].',
  '5.000 U por vía subcutánea cada 8 o 12 h si el peso es < 100 kg; 7.500 U cada 8 o 12 h si es ≥ 100 kg, a criterio del médico tratante. Hay pocos datos con IMC ≥ 40; 7.500 U cada 12 h: sin verificar [24].'),
 ('La guía europea de 2024 no recomienda los anticoagulantes orales directos por la evidencia limitada y el riesgo de malabsorción, sobre todo tras el bypass gástrico; las guías de la ISTH tampoco los recomiendan con IMC > 40 o peso > 120 kg y exigen medir niveles pico y valle si se usan [28]. El apixabán se absorbe en el intestino delgado proximal, que se conserva en la gastrectomía vertical, y se ha estudiado durante 14 días tras ella [23]. La farmacocinética del rivaroxabán no se alteró de forma significativa tras la gastrectomía vertical ni el bypass gástrico, pero faltan datos de eficacia, dosis y duración [3,28].',
  'La guía europea de 2024 no recomienda los anticoagulantes orales directos (ACOD) por la evidencia limitada y el riesgo de malabsorción, sobre todo tras el bypass gástrico; la ISTH tampoco los recomienda con IMC > 40 o peso > 120 kg y exige medir niveles si se usan [28]. La absorción del apixabán se conserva tras la gastrectomía vertical [23] y la del rivaroxabán no cambió de forma significativa tras ella ni tras el bypass [3,28], pero faltan datos de eficacia. Criterio de esta edición [E]: ningún ACOD en las primeras 4 semanas; si se requiere profilaxis prolongada por riesgo alto de TVP y TEP, HBPM subcutánea esas 4 semanas y después rivaroxabán 10 mg al día o apixabán 2,5 mg cada 12 h (ficha técnica, peso real). Detalle y fuentes: página adicional tras el anexo A1.'),
 ('o butilbromuro de hioscina 5 mg IV en bolo inicial, titulado hasta 20 mg IV (pauta del autor; la ficha técnica indica 20 mg por dosis y máximo 100 mg/día',
  'o butilbromuro de hioscina: 0,05–0,15 mg/kg de peso ideal IV o, en su defecto, 5 → 10 → 20 mg fijos en bolo titulado (pauta del autor [E]; el respaldo de la dosis por kg no está verificado; la ficha técnica indica 20 mg por dosis y máximo 100 mg/día'),
]
EN = [
 ('dexamethasone, a 5-HT3 antagonist and, in many protocols, an NK1 antagonist (aprepitant); consider', 'dexamethasone, a 5-HT3 antagonist and, in many protocols, a third antiemetic; consider'),
 ('such as adding aprepitant or droperidol, or using', 'such as adding droperidol or using'),
 ('erythromycin 3 mg/kg one to two hours before induction, according to the British consensus [10].', 'erythromycin 3 mg/kg of ideal weight one to two hours before induction, according to the British consensus [10]; route not verified.'),
 ('(omeprazole or esomeprazole 40 mg;', '(omeprazole 40 mg, off-label, infused over 20–30 min, or esomeprazole 40 mg;'),
 ('Its effect on gastric contents in patients treated with GLP-1 RAs has not been demonstrated.', 'Its effect on gastric contents in patients treated with GLP-1 RAs has not been demonstrated. Maximum dose: 30 mg/day.'),
 ('not exceeding 4 g per day (3 g per day if there is liver disease, alcohol use, or malnutrition). In the patient with obesity the dose is not increased for weight. The first dose is given before incision or during surgery.',
  'not exceeding 4 g per day (3 g per day with liver disease, alcohol use, malnutrition, dehydration, Gilbert syndrome, or weight < 50 kg). In the patient with obesity the dose is fixed. First dose before incision or during surgery. If CrCl is 10–50 mL/min, every 6 h; < 10, every 8 h.'),
 ('Remifentanil: ideal or lean body weight. Dosing', 'Remifentanil: ideal body weight. Dosing'),
 ('to omit one dose or continue it before an elective upper endoscopy: clinically significant gastric content fell from 25% to 3.1% when the dose was omitted, with no adverse events attributable to the pause [31]. It is a small endoscopy study that was stopped early, but it is the first experimental evidence in favor of omitting a single weekly dose.',
  'to omit one dose (weekly or daily) or continue it before an upper endoscopy: clinically significant gastric content fell from 25% to 3.1% when the dose was omitted, with no adverse events attributable to the pause [31]. With clear liquids the day before there were no cases in colonoscopy. It is a small study that was stopped early, and the article has two published corrections.'),
 ('without statistical significance [36, 37].', 'without statistical significance [36, 37]. One endoscopy meta-analysis (39 studies): OR 2.29 (1.36–3.87), unverified.'),
 ('are still under study [14,15].', 'are still under study [14,15]. Validated: BMI < 40, 0–500 mL, non-pregnant adults.'),
 ('Extended prophylaxis after discharge (usually 2–4 weeks) in high-risk patients: previous VTE, very high BMI, OHS, limited mobility, revision or prolonged surgery.',
  'Extended prophylaxis after discharge in high-risk patients (previous VTE, very high BMI, OHS, limited mobility, revision or prolonged surgery): LMWH for the first 4 weeks and then, if longer cover is needed, a direct oral anticoagulant [E] (chapter 17).'),
 ('5,000 U subcutaneously every 8 h if weight is < 100 kg. There are few data with BMI ≥ 40, and 7,500 U every 8 h may increase bleeding without greater protection at weight ≥ 100 kg [24].',
  '5,000 U subcutaneously every 8 or 12 h if weight is < 100 kg; 7,500 U every 8 or 12 h if ≥ 100 kg, at the treating physician’s discretion. Few data with BMI ≥ 40; 7,500 U every 12 h: unverified [24].'),
 ('The 2024 European guideline does not recommend direct oral anticoagulants because of limited evidence and the risk of malabsorption, especially after gastric bypass; ISTH guidelines also do not recommend them with BMI > 40 or weight > 120 kg and require measuring peak and trough levels if they are used [28]. Apixaban is absorbed in the proximal small intestine, which is preserved in sleeve gastrectomy, and has been studied for 14 days after it [23]. The pharmacokinetics of rivaroxaban were not significantly altered after sleeve gastrectomy or gastric bypass, but data on efficacy, dose, and duration are lacking [3,28].',
  'The 2024 European guideline does not recommend direct oral anticoagulants (DOACs) because of limited evidence and the risk of malabsorption, especially after gastric bypass; ISTH guidelines also do not recommend them with BMI > 40 or weight > 120 kg and require measuring levels if they are used [28]. Apixaban absorption is preserved after sleeve gastrectomy [23], and rivaroxaban pharmacokinetics were not significantly altered after sleeve or bypass [3,28], but efficacy data are lacking. Criterion of this edition [E]: no DOAC during the first 4 weeks; if prolonged prophylaxis is needed because of high risk of DVT and PE, give subcutaneous LMWH for those 4 weeks and then rivaroxaban 10 mg daily or apixaban 2.5 mg every 12 h (prescribing information, actual weight). Details and sources: additional page after Annex A1.'),
 ('or hyoscine butylbromide 5 mg IV as an initial bolus, titrated up to 20 mg IV (author\'s regimen; the label gives 20 mg per dose and a maximum of 100 mg/day',
  'or hyoscine butylbromide: 0.05–0.15 mg/kg of ideal weight IV or, failing that, fixed 5 → 10 → 20 mg as a titrated bolus (author\'s regimen [E]; support for the per-kg dose is unverified; the label gives 20 mg per dose and a maximum of 100 mg/day'),
]
import doac_page_data as DP
tot = {}
for lang, REP in (('es', ES), ('en', EN)):
    old = gen(load(OLD, lang)); new = gen(load(AQUI, lang))
    sm = difflib.SequenceMatcher(None, old, new, autojunk=False); mp = {}; dele = set()
    for op, i1, i2, j1, j2 in sm.get_opcodes():
        if op == 'replace' and i2 - i1 == j2 - j1:
            for a, b in zip(range(i1, i2), range(j1, j2)): mp[old[a]] = new[b]
        elif op == 'delete': dele.update(old[i1:i2])
        elif op in ('replace', 'insert'): print('AVISO', lang, op, i1, i2, j1, j2)
    print(lang, 'anexo cambiados', len(mp), 'eliminados', len(dele))
    ed = lambda s: s
    out = []; sh = lambda n: n + 1 if isinstance(n, int) and n >= NEWPG[lang] else n
    lastA1 = None
    for ln in open(os.path.join(SRC, 'corpus_%s.jsonl' % lang), encoding='utf-8'):
        c = json.loads(ln); c['libro'] = 'v104'; c['id'] = c['id'].replace('-v103-', '-v104-')
        t = c['texto']
        if c['tipo'] == 'anexo':
            if t in dele: tot[(lang, 'del')] = tot.get((lang, 'del'), 0) + 1; continue
            if t in mp: t = mp[t]; tot[(lang, 'a1')] = tot.get((lang, 'a1'), 0) + 1
        for i, (a, b) in enumerate(REP):
            t, n = re.subn(flex(a), lambda m: b, t)
            if n: tot[(lang, i)] = tot.get((lang, i), 0) + n
        c['texto'] = t
        c['pdf_pags'] = [sh(n) for n in c['pdf_pags']]
        out.append(c)
        if c['seccion'] == 'A1.9.' and c['tipo'] == 'anexo': lastA1 = len(out) - 1
    # fragmentos nuevos A1.10 (página sin número)
    D = DP.D[lang]
    base = dict(out[lastA1]); base.update(seccion='A1.10.', subseccion='A1.10. ' + D['h'], pdf_pags=[NEWPG[lang]] * 2, pags_impresas=[None, None])
    frs = [D['h2'] + ' ' + D['h'] + '\n' + D['p']] + [D['tcap'] + '\n' + ' | '.join('%s: %s' % (h, c) for h, c in zip(D['hdr'], r)) for r in D['rows']]
    ins = []
    for k, t in enumerate(frs):
        f = dict(base); f['id'] = '%s-v104-anexo-a110-%02d' % (lang, k + 1); f['texto'] = plain(t); ins.append(f)
    out[lastA1 + 1:lastA1 + 1] = ins
    with open(os.path.join(DST, 'corpus_%s.jsonl' % lang), 'w', encoding='utf-8') as fh:
        for c in out: fh.write(json.dumps(c, ensure_ascii=False) + '\n')
    # páginas
    pg = []
    for ln in open(os.path.join(SRC, 'paginas_%s.jsonl' % lang), encoding='utf-8'):
        p = json.loads(ln); t = p['texto']
        if p['pdf_pag'] in A1PAGES[lang]:
            t = subprocess.run(['pdftotext', '-f', str(p['pdf_pag']), '-l', str(p['pdf_pag']), '-layout', pdfs[lang], '-'], capture_output=True, text=True, timeout=60).stdout.strip()
        else:
            for a, b in REP: t = re.sub(flex(a), lambda m: b, t)
        p['texto'] = t; p['pdf_pag'] = sh(p['pdf_pag']); pg.append(p)
    j = next(k for k, p in enumerate(pg) if p['pdf_pag'] == NEWPG[lang] + 1)
    tt = subprocess.run(['pdftotext', '-f', str(NEWPG[lang]), '-l', str(NEWPG[lang]), '-layout', pdfs[lang], '-'], capture_output=True, text=True, timeout=60).stdout.strip()
    pg.insert(j, dict(pg[j - 1], pdf_pag=NEWPG[lang], pag_impresa=None, texto=tt))
    with open(os.path.join(DST, 'paginas_%s.jsonl' % lang), 'w', encoding='utf-8') as fh:
        for p in pg: fh.write(json.dumps(p, ensure_ascii=False) + '\n')
    print(lang, len(out), 'fragmentos', len(pg), 'páginas')
for k in sorted(tot, key=str): print(k, tot[k])
