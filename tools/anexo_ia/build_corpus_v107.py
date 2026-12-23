# -*- coding: utf-8 -*-
"""Corpus v107 (22-dic-2026) = corpus v106 + ondansetrón NVPO: 4 mg IV cerca del final de la cirugía, máximo 8 mg a criterio del especialista; cesárea 4 mg antes de la raquídea (pauta del autor 23-dic-2026)
(§7.2.6, §7.5, tablas A1.1 y A1.5). Mismas páginas que la v106.
Uso (raíz del repo): python3 -I tools/anexo_ia/build_corpus_v107.py ES_v107.pdf EN_v107.pdf ; luego python3 -I tools/agente/buscador.py --indexar"""
import json, os, sys, subprocess
RAIZ = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..')
SRC = os.path.join(RAIZ, 'corpus', 'v106'); DST = os.path.join(RAIZ, 'corpus', 'v107'); os.makedirs(DST, exist_ok=True)
PDF = {'es': sys.argv[1], 'en': sys.argv[2]}
PAGS = {'es': (145, 149, 320, 323), 'en': (145, 147, 321, 324)}
NOTA = {'es': 'Ondansetrón en obesidad: dosis inicial de 4 mg IV cerca del final de la cirugía; máximo 8 mg según la respuesta del paciente y la decisión del especialista; sin ajuste por peso (si el riesgo es alto, profilaxis multimodal). Precaución con QT largo, bradiarritmias, insuficiencia cardiaca y K o Mg alterados. Cesárea con raquianestesia: 4 mg IV 5–10 min antes del bloqueo para prevenir la hipotensión, no como rescate; 8 mg no ha mostrado ventaja (PMID 27537930; 27020487).',
        'en': 'Ondansetron in obesity: initial dose of 4 mg IV near the end of surgery; maximum 8 mg according to the patient’s response and the specialist’s decision; no weight adjustment (if risk is high, use multimodal prophylaxis). Caution with long QT, bradyarrhythmias, heart failure, and abnormal K or Mg. Cesarean under spinal anesthesia: 4 mg IV 5–10 min before the block to prevent hypotension, not as rescue; 8 mg has shown no advantage (PMID 27537930; 27020487).'}
# Pauta completa aprobada por el autor (23-dic-2026): SOLO en la app (corpus/chat); el libro lleva la versión condensada.
COMPLETA = {'es': 'Ondansetrón en obesidad y en cesárea: pauta completa aprobada por el autor (23-dic-2026; en el libro va condensada en la nota tras la tabla A1.5). OBESIDAD SEVERA con función hepática normal: no ajustar por peso. Profilaxis habitual de NVPO: dosis inicial de 4 mg IV, cerca del final de la cirugía, sin diluir en ≥ 30 s (preferible en 2–5 min); máximo 8 mg según la respuesta del paciente y la decisión del especialista (el autor considera adecuadas ambas dosis). No ajustar por peso ni calcular con el peso total; si el riesgo de NVPO es alto, profilaxis multimodal. En cirugía bariátrica los ensayos revisados han usado 4 mg (PMID 43090824) u 8 mg (PMID 23529851), sin compararlos entre sí. Precaución con QT largo, bradiarritmias, insuficiencia cardiaca, alteraciones de K o Mg o fármacos que prolongan el QT: considerar ECG y corregir electrolitos (PMID 23578248). CESÁREA CON RAQUIANESTESIA, prevención de hipotensión: 4 mg IV 5–10 min antes del bloqueo; no usarlo como rescate de una hipotensión ya establecida ni en el posoperatorio para hipotensión tardía. La evidencia es heterogénea: un metaanálisis de 17 ensayos (dosis de 2 a 12 mg) halló menos hipotensión con antagonistas 5-HT3, con heterogeneidad alta y sesgo de publicación (PMID 27537930); un ensayo con 8 mg no halló diferencia en la presión arterial (PMID 27020487). 8 mg no ha mostrado ventaja sobre 4 mg. La prevención principal sigue siendo la fenilefrina profiláctica titulada o en infusión, la co-carga de cristaloide y el desplazamiento uterino izquierdo (ERAS).',
            'en': 'Ondansetron in obesity and cesarean delivery: full regimen approved by the author (Dec 23, 2026; condensed in the book in the note after table A1.5). SEVERE OBESITY with normal liver function: do not adjust by weight. Usual PONV prophylaxis: initial dose of 4 mg IV, near the end of surgery, undiluted over ≥ 30 s (preferably over 2–5 min); maximum 8 mg according to the patient’s response and the specialist’s decision (the author considers both doses adequate). Do not adjust by weight or dose by total weight; if PONV risk is high, use multimodal prophylaxis. In bariatric surgery the trials reviewed used 4 mg (PMID 43090824) or 8 mg (PMID 23529851), without comparing them. Caution with long QT, bradyarrhythmias, heart failure, abnormal K or Mg, or QT-prolonging drugs: consider an ECG and correct electrolytes (PMID 23578248). CESAREAN UNDER SPINAL ANESTHESIA, hypotension prevention: 4 mg IV 5–10 min before the block; do not use it as rescue for established hypotension or postoperatively for late hypotension. Evidence is heterogeneous: a meta-analysis of 17 trials (doses 2–12 mg) found less hypotension with 5-HT3 antagonists, with high heterogeneity and publication bias (PMID 27537930); one trial with 8 mg found no blood pressure difference (PMID 27020487). 8 mg has shown no advantage over 4 mg. The main prevention remains prophylactic phenylephrine (titrated or infusion), crystalloid co-load, and left uterine displacement (ERAS).'}
SUB = {'es': [
 ('el ondansetrón (8 mg, dosis única antes de la inducción) hace parte de la profilaxis de náuseas y vómitos, no de la de aspiración.',
  'ondansetrón 4 mg IV cerca del final de la cirugía (máximo 8 mg a criterio del especialista); es profilaxis de náuseas y vómitos, no de aspiración.'),
 ('y ondansetrón 8 mg antes de la inducción), y tres', 'y ondansetrón 4 mg cerca del final, máximo 8 mg), y tres'),
 ('Dosis orientativa: 8 mg IV, dosis única antes de la inducción.', 'Dosis orientativa: 4 mg IV cerca del final de la cirugía; máximo 8 mg a criterio del especialista.'),
 ('Dosis orientativa: 8 mg IV. | Momento: Preinducción', 'Dosis orientativa: 4 mg IV (máx. 8 mg). | Momento: Final')],
 'en': [
 ('ondansetron is now given as a single 8 mg dose before induction, as part of nausea and vomiting prophylaxis, not as aspiration prophylaxis.',
  'ondansetron 4 mg IV near the end of surgery (maximum 8 mg at the specialist’s discretion); it is nausea and vomiting prophylaxis, not aspiration prophylaxis.'),
 ('and ondansetron 8 mg before induction), and three', 'and ondansetron 4 mg near the end, maximum 8 mg), and three'),
 ('Suggested dose: 8 mg IV, single dose before induction.', 'Suggested dose: 4 mg IV near the end of surgery; maximum 8 mg at the specialist’s discretion.'),
 ('Suggested dose: 8 mg IV. | Timing: Before induction', 'Suggested dose: 4 mg IV (max. 8 mg). | Timing: End')]}
n = {}
for lang in ('es', 'en'):
    pt = {p: subprocess.run(['pdftotext', '-f', str(p), '-l', str(p), '-layout', PDF[lang], '-'], capture_output=True, text=True, timeout=120).stdout.strip() for p in PAGS[lang]}
    for fn in ('corpus_%s.jsonl' % lang, 'paginas_%s.jsonl' % lang):
        out = []
        for l in open(os.path.join(SRC, fn), encoding='utf-8'):
            d = json.loads(l)
            if 'id' in d: d['id'] = d['id'].replace('-v106-', '-v107-'); d['libro'] = 'v107'
            t = d['texto']
            if fn.startswith('corpus'):
                for a, b in SUB[lang]:
                    if a in t: t = t.replace(a, b); n[(fn, a[:25])] = n.get((fn, a[:25]), 0) + 1
            elif d.get('pdf_pag') in pt:
                t = pt[d['pdf_pag']]; n[(fn, d['pdf_pag'])] = 1
            d['texto'] = t
            out.append(json.dumps(d, ensure_ascii=False))
            if fn.startswith('corpus') and d['id'].endswith('anexo-049'):
                for suf, txt in (('049n', NOTA[lang]), ('app-ondansetron', COMPLETA[lang])):
                    e = dict(d); e['id'] = d['id'].replace('anexo-049', suf if suf.startswith('app') else 'anexo-' + suf)
                    e['texto'] = txt; out.append(json.dumps(e, ensure_ascii=False)); n[(fn, suf)] = 1
        open(os.path.join(DST, fn), 'w', encoding='utf-8').write('\n'.join(out) + '\n')
for k, v in sorted(n.items(), key=str): print(k, v)
