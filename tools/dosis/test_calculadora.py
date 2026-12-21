# -*- coding: utf-8 -*-
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
"""Pruebas de coherencia de la calculadora con cálculos manuales (hombre de 175 cm y 140 kg, ejemplo de la figura 7.2 del libro).
No son pruebas clínicas: comprueban que el código aplica bien las dosis transcritas."""
from calculadora import calcular, enoxaparina, DATOS
def aprox(a, b, tol=0.15): assert abs(a - b) <= tol, (a, b)
r = calcular('8.2/propofol_induccion', 'M', 140, 175)
aprox(r['descriptores']['PM'], 78.4); assert r['resultados'][0]['resultado'] == '78.4–156.8 mg', r['resultados']
r = calcular('8.2/rocuronio', 'M', 140, 175)
assert r['resultados'][0]['resultado'] == '42.3 mg' and r['resultados'][1]['resultado'] == '70.6–84.7 mg', r['resultados']
r = calcular('8.2/sugammadex', 'M', 140, 175); assert [x['resultado'] for x in r['resultados']] == ['196.7 mg', '393.4 mg', '1573.4 mg'], r['resultados']   # v102: peso corregido (PI + 40 % del exceso) = 98,3 kg
assert {x['descriptor'] for x in r['resultados']} == {'PA'} and r['resultados'][0]['peso_usado_kg'] == 98.3
r = calcular('8.2/sugammadex', 'M', 70, 175); assert [x['resultado'] for x in r['resultados']] == ['140.0 mg', '280.0 mg', '1120.0 mg'], r['resultados']   # PT <= PI: peso real
r = calcular('8.2/neostigmina', 'M', 140, 175)
assert [x['descriptor'] for x in r['resultados']] == ['PI', 'PA'] and 'aviso_tope' not in r['resultados'][0], r['resultados']
r = calcular('8.2/cefazolina', 'M', 140, 175)
assert r['resultados'][0]['resultado'] == '2 g' and r['resultados'][1]['aplica'] is True and r['resultados'][2]['resultado'] == 'cada 4 h', r['resultados']
assert calcular('8.2/cefazolina', 'M', 90, 175)['resultados'][1]['aplica'] is False
r = calcular('14.2/remifentanilo', 'M', 140, 175)   # ideal o magro: se muestran los dos descriptores
assert {x['descriptor'] for x in r['resultados'] if 'descriptor' in x} == {'PI', 'PM'}
e = enoxaparina(45.7, 140); assert [x['id'] for x in e] == ['17.4/enoxaparina_imc_40_o_mas'], [x['id'] for x in e]   # v105: esquema único por IMC
e = enoxaparina(52, 150); assert [x['id'] for x in e] == ['17.4/enoxaparina_imc_50_o_mas']
e = enoxaparina(50, 150); assert [x['id'] for x in e] == ['17.4/enoxaparina_imc_50_o_mas']
e = enoxaparina(35, 100); assert [x['id'] for x in e] == ['17.4/enoxaparina_imc_menor_40']
e = enoxaparina(45.7, 140, embarazo=True); assert '16.6/enoxaparina_131_170' in [x['id'] for x in e]
try: calcular('8.2/propofol_mantenimiento', 'M', 140, 175); raise SystemExit('debió fallar')
except ValueError: pass
assert all(x['estado_revision']['estado'] == 'revisado' and x['estado_revision']['revisor_1'] and x['estado_revision']['revisor_2'] for x in DATOS.values())    # firmas registradas (firmas_revision.json)
assert all(x['verificacion_auto']['es']['ok'] and x['verificacion_auto']['en']['ok'] and x['coherencia_interna']['ok'] for x in DATOS.values())   # y solo si pasan la verificación automática
assert calcular('8.2/rocuronio', 'M', 140, 175)['aviso'] is None
print('OK: %d entradas, calculadora coherente con los cálculos manuales; todas con las 2 firmas registradas' % len(DATOS))
