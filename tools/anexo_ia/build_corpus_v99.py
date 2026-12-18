# -*- coding: utf-8 -*-
"""Corpus v99 (18-dic-2026) = corpus v98 reetiquetado + tabla 8.2 corregida + fragmento de dosis de inducción.
Cambios (pedido del autor, 18-dic-2026): ketamina IV en inducción 1–2 mg/kg de peso magro (antes 0,5–1) y propofol en inducción
1,5–2,5 mg/kg de peso magro (tablas 8.2 y 14.2). Además se pone al día el fragmento de la tabla 8.2 con las decisiones de la v93
que las v96–v98 habían perdido en el PDF (propofol de mantenimiento con peso total, midazolam en bolos de 0,5–1 mg, máx. 3 mg).
Páginas del PDF sin cambios (mismas 384 ES / 385 EN).
Uso (desde la raíz del repo): python3 -I tools/anexo_ia/build_corpus_v99.py ; luego python3 -I tools/agente/buscador.py --indexar
"""
import json, os
AQUI = os.path.dirname(os.path.abspath(__file__)); RAIZ = os.path.join(AQUI, '..', '..')
SRC = os.path.join(RAIZ, 'corpus', 'v98'); DST = os.path.join(RAIZ, 'corpus', 'v99')
os.makedirs(DST, exist_ok=True)
TABLA = {
 'es': [('| 1–2 mg/kg Infusión según EEG procesado', '| 1,5–2,5 mg/kg Infusión según EEG procesado'),
        ('0,5–1 mg/kg (induc- ción)', '1–2 mg/kg (induc- ción)'),
        ('0,5–2 mg en total, titulado', 'Bolos de 0,5–1 mg, máx. 3 mg en total'),
        ('| Magro Total o ajustado Magro', '| Magro Total Magro'),
        ('En TCI preferir modelos validados en obesidad (Eleveld); evitar', 'Vigilancia hemodinámica estricta y siempre monitoría cerebral (BIS, Masimo o EEG). En TCI, modelo de Eleveld; evitar'),
        ('Evitar o minimizar en SAOS grave', 'Reevaluar cada 3 min. Evitar en SAOS grave; vía aérea y O2 a mano')],
 'en': [('| 1–2 mg/kg Infusion according to processed EEG', '| 1.5–2.5 mg/kg Infusion according to processed EEG'),
        ('0.5–1 mg/kg (induc- tion)', '1–2 mg/kg (induc- tion)'),
        ('0.5–2 mg total, titrated', 'Boluses of 0.5–1 mg, max. 3 mg in total'),
        ('| Lean Total or adjusted Lean', '| Lean Total Lean'),
        ('In TCI prefer models validated in obesity (Eleveld); avoid', 'Strict hemodynamic monitoring and always brain monitoring (BIS, Masimo or EEG). In TCI, Eleveld model; avoid'),
        ('Avoid or minimize in severe OSA', 'Reassess every 3 min. Avoid in severe OSA; airway kit and O2 at hand')]}
NOTA = {
 'es': ('Dosis de inducción intravenosa en el paciente con obesidad (decisión del autor, libro v99; tablas 8.2 y 14.2). '
        'Ketamina: 1–2 mg/kg de peso magro por vía intravenosa en la inducción (no 0,5–1 mg/kg); la dosis analgésica es de 0,1–0,3 mg/kg. '
        'Propofol: 1,5–2,5 mg/kg de peso magro en la inducción, titulado lentamente, con menor dosis en el anciano o el paciente inestable; '
        'en el mantenimiento se usa el peso total con monitoría cerebral (BIS, Masimo o EEG). '
        'Marca [E]: criterio del autor; la ketamina de 1–2 mg/kg coincide con la dosis habitual de inducción y no se halló un ensayo específico de obesidad de 2022 en adelante; '
        'para el propofol, un ensayo de 2023 en obesidad mórbida usó 2 mg/kg (PMID 38666228) y una revisión de 2026 (PMID 42893269) recomienda una dosis inicial por peso y titular.'),
 'en': ('Intravenous induction doses in the patient with obesity (author\'s decision, book v99; tables 8.2 and 14.2). '
        'Ketamine: 1–2 mg/kg of lean weight intravenously for induction (not 0.5–1 mg/kg); the analgesic dose is 0.1–0.3 mg/kg. '
        'Propofol: 1.5–2.5 mg/kg of lean weight for induction, titrated slowly, with a lower dose in the elderly or unstable patient; '
        'for maintenance, use total weight with brain monitoring (BIS, Masimo or EEG). '
        'Tag [E]: author\'s criterion; ketamine 1–2 mg/kg matches the usual induction dose and no obesity-specific trial from 2022 onward was found; '
        'for propofol, a 2023 trial in morbid obesity used 2 mg/kg (PMID 38666228) and a 2026 review (PMID 42893269) recommends a weight-based starting dose followed by titration.')}
for lang in ('es', 'en'):
    out = []; hecho = 0
    for ln in open(os.path.join(SRC, 'corpus_%s.jsonl' % lang), encoding='utf-8'):
        c = json.loads(ln); c['libro'] = 'v99'; c['id'] = c['id'].replace('-v98-', '-v99-')
        if c['texto'].startswith('| ') and 'Propofol (induc' in c['texto'] and 'Ketamin' in c['texto']:
            for a, b in TABLA[lang]:
                assert c['texto'].count(a) == 1, (lang, a)
                c['texto'] = c['texto'].replace(a, b)
            hecho += 1; base = dict(c)
        out.append(c)
    assert hecho == 1, hecho
    nota = dict(base); nota['id'] = '%s-v99-dosis-induccion' % lang; nota['seccion'] = '8.2.'
    nota['titulo_seccion'] = 'Dosis de inducción' if lang == 'es' else 'Induction doses'; nota['subseccion'] = ''
    nota['texto'] = NOTA[lang]
    # justo después del fragmento de la tabla
    i = next(k for k, c in enumerate(out) if c['id'] == base['id'])
    out.insert(i + 1, nota)
    with open(os.path.join(DST, 'corpus_%s.jsonl' % lang), 'w', encoding='utf-8') as f:
        for c in out: f.write(json.dumps(c, ensure_ascii=False) + '\n')
    pg = []
    for ln in open(os.path.join(SRC, 'paginas_%s.jsonl' % lang), encoding='utf-8'): pg.append(ln)
    open(os.path.join(DST, 'paginas_%s.jsonl' % lang), 'w', encoding='utf-8').writelines(pg)
    print(lang, len(out), 'fragmentos')
