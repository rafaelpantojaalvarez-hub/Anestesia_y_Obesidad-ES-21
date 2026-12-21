# -*- coding: utf-8 -*-
"""Especificaciones del cuerpo v104: lista de (args, kwargs) por idioma (ver S() en fix_body104.py)."""
ES = []
EN = []
def add(L, *a, **k): L.append((a, k))

# ---- tabla 8.2 (ES pdf 163 / EN pdf 162) ----
# remifentanilo: peso ideal (decisión 4)
add(ES, 163, 'tj', [('0,05–0,25 µg/kg/min Magro', 180.3, 407.0)], '0,05–0,25 µg/kg/min', [(180.3, 105, 407.0)])
add(ES, 163, 'tj', [], 'Ideal', [(289.9, 60, 407.0)])
add(EN, 162, 'tj', [('0.05–0.25 µg/kg/min Lean', 180.3, 371.1)], '0.05–0.25 µg/kg/min', [(180.3, 105, 371.1)])
add(EN, 162, 'tj', [], 'Ideal', [(289.9, 60, 371.1)])
# neostigmina: peso ajustado (decisión 7)
add(ES, 163, 'tj', [('Ideal o', 289.9, 339.7), ('ajustado', 289.9, 327.1)], 'Ajustado', [(289.9, 60, 339.7)])
add(EN, 162, 'tj', [('Ideal or', 289.9, 303.8), ('adjusted', 289.9, 291.3)], 'Adjusted', [(289.9, 60, 303.8)])
# cefazolina: repetir a las 4 h o si el sangrado supera 1500 mL (decisión 20)
add(ES, 163, 'tj', [('Dosis fija Repetir cada 4 h', 289.9, 236.3)], 'Dosis fija', [(289.9, 60, 236.3)])
add(ES, 163, 'tj', [], 'Repetir cada 4 h o si el sangrado supera 1500 mL', [(359.7, 150, 236.3), (359.7, 150, 223.7)])
add(EN, 162, 'tj', [('Fixed dose Repeat every 4 h', 289.9, 200.4)], 'Fixed dose', [(289.9, 60, 200.4)])
add(EN, 162, 'tj', [], 'Repeat every 4 h or if blood loss exceeds 1,500 mL', [(359.7, 150, 200.4), (359.7, 150, 187.8)])
# rocuronio: aviso sobre el peso ideal en secuencia rápida (decisión 6)
add(ES, 163, 'tj', [('Algunos autores usan el peso', 359.7, 500.9), ('magro para la secuencia rápida', 359.7, 488.3)],
    'Algunos autores usan el peso magro para la secuencia rápida; la ventaja del peso ideal frente al total no está demostrada',
    [(359.7, 150, 500.9), (359.7, 150, 488.3), (359.7, 150, 475.8)])
add(EN, 162, 'tj', [('Some authors use lean weight for', 359.7, 465.0), ('rapid-sequence induction', 359.7, 452.5)],
    'Some authors use lean weight for rapid-sequence induction; the advantage of ideal over total weight is not proven',
    [(359.7, 150, 465.0), (359.7, 150, 452.5), (359.7, 150, 439.9)])
