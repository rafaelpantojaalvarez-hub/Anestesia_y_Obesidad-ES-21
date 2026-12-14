"""Libro v90 (14-dic-2026): dosis del analizador de monitor confirmadas por el autor.
- Atropina 0,6 mg IV inicial, titulada hasta 1 mg por dosis, repetir cada 3-5 min hasta máximo 3 mg.
- Butilbromuro de hioscina 5 mg IV en bolo inicial, titulado hasta 20 mg IV (ficha: máx. 100 mg/día).
- Nitroprusiato sódico 0,3 µg/kg/min, titulado hasta máx. 10 µg/kg/min (ficha técnica FDA, DailyMed).
También cambia «v89» por «v90» (mismo criterio que patch_v89.py: no toca base64).
Uso: python3 -I patch_v90.py entrada.html salida.html"""
import re, sys

src, dst = sys.argv[1], sys.argv[2]
h = open(src, encoding='utf-8').read()
pat = re.compile(r'(?<![A-Za-z0-9+/])v89\b')
n = len(pat.findall(h))
if n < 20:
    raise SystemExit('se esperaban más de 20 «v89», hay %d' % n)
h = pat.sub('v90', h)
REP = [
 ("T('Atropina 0,6 mg IV inicial (pauta del autor); la guía AHA 2025 indica 1 mg IV cada 3–5 min, máximo 3 mg (libro, Anexo A1.2, pág. 281).', 'Atropine 0.6 mg IV initially (author’s regimen); AHA 2025 recommends 1 mg IV every 3–5 min, maximum 3 mg (book, Annex A1.2, p. 281).')",
  "T('Atropina 0,6 mg IV inicial; titule hasta 1 mg por dosis según la respuesta y repita cada 3–5 min hasta un máximo de 3 mg (pauta del autor; AHA 2025: 1 mg cada 3–5 min, máx. 3 mg; libro, Anexo A1.2, pág. 281, y A2.17, tabla A2.29).', 'Atropine 0.6 mg IV initially; titrate up to 1 mg per dose according to response and repeat every 3–5 min to a maximum of 3 mg (author’s regimen; AHA 2025: 1 mg every 3–5 min, max 3 mg; book, Annex A1.2, p. 281, and A2.17, table A2.29).')"),
 ("T('Alternativa: butilbromuro de hioscina 20 mg IV (dosis de la ficha técnica; máximo 100 mg/día).', 'Alternative: hyoscine butylbromide 20 mg IV (label dose; maximum 100 mg/day).')",
  "T('Alternativa: butilbromuro de hioscina 5 mg IV en bolo inicial, titulado hasta 20 mg IV (pauta del autor; ficha técnica: 20 mg por dosis, máximo 100 mg/día).', 'Alternative: hyoscine butylbromide 5 mg IV as an initial bolus, titrated up to 20 mg IV (author’s regimen; label: 20 mg per dose, maximum 100 mg/day).')"),
 ("o nitroprusiato en perfusión, titulado)", "o nitroprusiato sódico desde 0,3 µg/kg/min, titulado cada pocos minutos hasta máx. 10 µg/kg/min; por encima de 2 µg/kg/min se acumula cianuro, ficha técnica FDA)"),
 ("or titrated nitroprusside infusion)", "or sodium nitroprusside from 0.3 µg/kg/min, titrated every few minutes to a max of 10 µg/kg/min; above 2 µg/kg/min cyanide accumulates, FDA label)"),
 ("'Book v90, Annex A2.17, pp. 313\\u2013316 (table A2.29, author\\u2019s monitoring rules); ", "'Book v90, Annex A2.17, pp. 313\\u2013316 (table A2.29, author\\u2019s monitoring rules); DailyMed sodium nitroprusside label; "),
 ("'Libro v90, Anexo A2.17, págs. 315–318 (tabla A2.29, reglas de monitoría del autor); ", "'Libro v90, Anexo A2.17, págs. 315–318 (tabla A2.29, reglas de monitoría del autor); ficha FDA del nitroprusiato (DailyMed); "),
]
for a, b in REP:
    if h.count(a) != 1:
        raise SystemExit('no encontrado (%d): %s' % (h.count(a), a[:80]))
    h = h.replace(a, b)
open(dst, 'w', encoding='utf-8').write(h)
print('reemplazos v89 -> v90:', n, '; dosis: 6')
