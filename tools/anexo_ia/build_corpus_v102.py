# -*- coding: utf-8 -*-
"""Corpus v102 (19-dic-2026) = corpus v101 reetiquetado + regla fija del autor: el sugammadex SIEMPRE se calcula con el peso corregido
(peso ideal + 40 % del exceso de peso). Cambia el texto de: 8.6, 8.8 (puntos clave), tabla 8.2, tabla 12.1 y párrafo siguiente, 15.5.4, A1.2 y A5.2
(mismos cambios que tools/v102/fix_body102.py en los PDF). Las páginas no cambian (385 ES / 386 EN).
Uso (raíz del repo): python3 -I tools/anexo_ia/build_corpus_v102.py ; luego buscador.py --indexar y generar_corpus_js.py / generar_anexo_js.py"""
import json, os, re, sys
AQUI = os.path.dirname(os.path.abspath(__file__)); RAIZ = os.path.join(AQUI, '..', '..')
SRC = os.path.join(RAIZ, 'corpus', 'v101'); DST = os.path.join(RAIZ, 'corpus', 'v102')
os.makedirs(DST, exist_ok=True)
D = re.DOTALL
ES = [
 (r'Sugammadex: las dosis se basan en el peso total según la ficha técnica\.',
  'Sugammadex: la dosis se calcula siempre con el peso corregido (peso ideal + 40 % del exceso de peso); la ficha técnica indica el peso total.'),
 (r'succinilcolina y sugam-?\s*madex por peso\s+total\.', 'succinilcolina por peso total y sugammadex por peso corregido (peso ideal + 40 %).'),
 (r'Total \(ficha técnica\) Dosis fija', 'Corregido (ideal + 40 %) Dosis fija'),
 (r'Dosis con peso ajustado se han\s+estudiado; con monitorización\s+cuantitativa obligatoria',
  'Siempre con peso corregido; la ficha técnica indica el peso total. Monitorización cuantitativa obligatoria'),
 (r'Sugammadex \(ficha técnica, peso(.{0,12}?)total\)', r'Sugammadex (peso corregido,\1ideal + 40 %)'),
 (r'Nuestro grupo ha descrito su experiencia con dosis de sugammadex.*?bradicardia\.',
  'La dosis de sugammadex se calcula siempre con el peso corregido (peso ideal + 40 % del exceso de peso), mostrando el peso usado. '
  'Un metaanálisis de 2022 (5 ensayos, 444 pacientes con obesidad mórbida) halló que con el peso corregido el tiempo de reversión fue comparable al del peso total, '
  'y más lento con el peso ideal; una revisión sistemática de 2024 respalda 2 mg/kg y 4 mg/kg de peso corregido en el bloqueo moderado y profundo. '
  'La ficha técnica indica el peso total; con dosis menores, debe mantenerse la monitorización cuantitativa durante la recuperación. '
  'Recordar las interacciones con los anticonceptivos hormonales (equivale a omitir una dosis; método adicional durante 7 días) y el riesgo raro de anafilaxia y bradicardia.'),
 (r'Para el sugammadex, la dosis por peso total frente a peso ideal más\s+40 % en adultos con obesidad no está resuelta;',
  'Para el sugammadex en adultos con obesidad se usa siempre el peso corregido (peso ideal + 40 %);'),
 (r'(16 mg/kg \(rescate inmediato\)\.\s*\|?\s*(?:Peso: )?)PT\b', r'\1PA'),
 (r'sugammadex con peso total\. Titular siempre\.', 'sugammadex con peso corregido. Titular siempre.'),
]
EN = [
 (r'Sugammadex: doses are based on total weight according to the prescribing information\.',
  'Sugammadex: doses are always calculated with corrected weight (ideal weight + 40% of the excess weight); the prescribing information indicates total weight.'),
 (r'succinylcholine and\s+sugammadex by total weight\.', 'succinylcholine by total weight, and sugammadex by corrected weight (ideal weight + 40%).'),
 (r'Total \(prescribing information\) Fixed dose', 'Corrected (ideal + 40%) Fixed dose'),
 (r'Doses with adjusted weight\s+have been studied; quantitative\s+monitoring mandatory',
  'Always corrected weight; the prescribing information indicates total weight. Quantitative monitoring mandatory'),
 (r'Sugammadex \(prescribing informa-?(.{0,12}?)tion, total weight\)', r'Sugammadex (corrected weight,\1ideal + 40%)'),
 (r'Our group has described its experience with sugammadex doses.*?bradycardia\b[^.]*\.',
  'Sugammadex is always dosed with corrected weight (ideal weight + 40% of the excess weight), and the weight used is displayed. '
  'A 2022 meta-analysis (5 trials, 444 patients with morbid obesity) found that with corrected weight the reversal time was comparable to that of total weight, '
  'and slower with ideal weight; a 2024 systematic review supports 2 mg/kg and 4 mg/kg of corrected weight for moderate and deep blockade. '
  'The prescribing information indicates total weight; with lower doses, quantitative monitoring must be maintained during recovery. '
  'Remember the interactions with hormonal contraceptives (equivalent to omitting a dose; use an additional method for 7 days) and the rare risk of anaphylaxis and bradycardia.'),
 (r'For sugammadex, dosing by total weight versus ideal weight plus\s+40% in adults with obesity is unresolved;',
  'For sugammadex in adults with obesity, corrected weight (ideal weight + 40%) is always used;'),
 (r'(16 mg/kg \(immediate rescue\)\.\s*\|?\s*(?:Wt\.: )?)TBW\b', r'\1AdjBW'),
 (r'sugammadex with total weight\. Always titrate\.', 'sugammadex with corrected weight. Always titrate.'),
]
tot = {}
for lang, REP in (('es', ES), ('en', EN)):
    for nom in ('corpus', 'paginas'):
        out = []
        for ln in open(os.path.join(SRC, '%s_%s.jsonl' % (nom, lang)), encoding='utf-8'):
            c = json.loads(ln)
            if nom == 'corpus': c['libro'] = 'v102'; c['id'] = c['id'].replace('-v101-', '-v102-')
            t = c['texto']
            for i, (pat, rep) in enumerate(REP):
                t, n = re.subn(pat, rep, t, flags=D)
                if n: tot[(lang, nom, i)] = tot.get((lang, nom, i), 0) + n
            c['texto'] = t; out.append(c)
        with open(os.path.join(DST, '%s_%s.jsonl' % (nom, lang)), 'w', encoding='utf-8') as fh:
            for c in out: fh.write(json.dumps(c, ensure_ascii=False) + '\n')
falta = [(l, nom, i) for l in ('es', 'en') for i in range(len(ES)) for nom in ('corpus',) if (l, nom, i) not in tot]
for k in sorted(tot): print(k, tot[k])
if falta: print('SIN COINCIDENCIAS en corpus:', falta); sys.exit(1)
print('corpus v102 listo')
