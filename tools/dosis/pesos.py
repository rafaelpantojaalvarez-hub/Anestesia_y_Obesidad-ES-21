# -*- coding: utf-8 -*-
"""Descriptores de peso del capítulo 7 del libro v78 (tabla 7.2). Implementación de referencia, determinística.
Fórmulas tomadas del libro (Devine, Janmahasatian, peso ajustado). No añade ninguna fórmula nueva.
Prueba: `python3 -I pesos.py` (ejemplo resuelto del libro: hombre, 175 cm, 140 kg -> 71 / 78 / 98 kg, IMC 45,7)."""
from decimal import Decimal, ROUND_HALF_UP
def r1(x):
    """Redondeo a 1 decimal 'mitad hacia arriba' (68,25 -> 68,3), tras quitar el ruido de coma flotante (12 cifras significativas).
    Misma regla que calc.js de la página web."""
    return float(Decimal(format(x, '.12g')).quantize(Decimal('0.1'), rounding=ROUND_HALF_UP))
def imc(peso_kg, talla_cm):
    return peso_kg / (talla_cm / 100.0) ** 2
def peso_ideal_devine(sexo, talla_cm):
    base = 50.0 if sexo == 'M' else 45.5
    return base + 0.91 * (talla_cm - 152.4)
def peso_magro_janmahasatian(sexo, peso_kg, talla_cm):
    i = imc(peso_kg, talla_cm)
    if sexo == 'M': return 9270.0 * peso_kg / (6680.0 + 216.0 * i)
    return 9270.0 * peso_kg / (8780.0 + 244.0 * i)
def peso_ajustado(peso_kg, peso_ideal):
    return peso_ideal + 0.4 * (peso_kg - peso_ideal)
def descriptores(sexo, peso_kg, talla_cm):
    pi = peso_ideal_devine(sexo, talla_cm)
    return {'IMC': imc(peso_kg, talla_cm), 'PT': peso_kg, 'PI': pi,
            'PM': peso_magro_janmahasatian(sexo, peso_kg, talla_cm), 'PA': peso_ajustado(peso_kg, pi)}

RANGO_PESO = (30.0, 400.0); RANGO_TALLA = (120.0, 230.0)   # límites de plausibilidad de ESTE código (no son del libro): fuera de ellos se rechaza
def validar(sexo, peso_kg, talla_cm):
    """Devuelve el sexo normalizado ('M'/'F'). Lanza ValueError con un mensaje claro si algún dato es imposible o falta."""
    s = str(sexo).strip().upper()[:1]
    s = {'H': 'M', 'V': 'M', 'MASCULINO': 'M', 'MALE': 'M'}.get(s, s)
    if s not in ('M', 'F'): raise ValueError("sexo debe ser 'M' o 'F' (varón/mujer)")
    try: p = float(peso_kg); t = float(talla_cm)
    except (TypeError, ValueError): raise ValueError('peso y talla deben ser números (peso en kg, talla en cm)')
    if p != p or t != t: raise ValueError('peso o talla no válidos (NaN)')
    if not RANGO_PESO[0] <= p <= RANGO_PESO[1]: raise ValueError('peso fuera de rango plausible (%g–%g kg): %g. ¿Está en kg?' % (RANGO_PESO + (p,)))
    if not RANGO_TALLA[0] <= t <= RANGO_TALLA[1]: raise ValueError('talla fuera de rango plausible (%g–%g cm): %g. ¿Está en cm?' % (RANGO_TALLA + (t,)))
    return s

def tabla_pesos(sexo, peso_kg, talla_cm):
    """Los pesos para mostrar al usuario antes de cualquier dosis: IMC, real, ideal (Devine), magro (Janmahasatian), ajustado/corregido.
    Devuelve dict con valores redondeados, categoría de IMC (OMS) y avisos. Determinístico."""
    s = validar(sexo, peso_kg, talla_cm); peso_kg = float(peso_kg); talla_cm = float(talla_cm); d = descriptores(s, peso_kg, talla_cm)
    avisos = []
    if talla_cm < 152.4: avisos.append('Talla < 152,4 cm: la fórmula de Devine se definió para talla mayor; el peso ideal es una extrapolación. Verifique con el clínico.')
    if d['PI'] >= d['PT']: avisos.append('Peso real <= peso ideal: el peso ajustado no aplica (use el peso real).')
    if d['IMC'] < 30: avisos.append('IMC < 30: el libro trata la obesidad; las reglas de peso del libro pueden no ser aplicables.')
    i = d['IMC']
    cat = ('bajo peso' if i < 18.5 else 'normopeso' if i < 25 else 'sobrepeso' if i < 30 else 'obesidad clase I' if i < 35 else
           'obesidad clase II' if i < 40 else 'obesidad clase III' if i < 50 else 'obesidad clase IV (IMC ≥ 50)' if i < 60 else 'obesidad clase V (IMC ≥ 60)')
    return {'sexo': s, 'IMC': r1(i), 'categoria_IMC': cat, 'peso_real_kg': r1(d['PT']), 'peso_ideal_kg': r1(d['PI']),
            'peso_magro_kg': r1(d['PM']), 'peso_ajustado_kg': r1(d['PA']),
            'formulas': 'Ideal: Devine; magro: Janmahasatian; ajustado: PI + 0,4 × (PT − PI) (libro v78, tabla 7.2)', 'avisos': avisos}

if __name__ == '__main__':
    d = descriptores('M', 140, 175)
    assert round(d['IMC'], 1) == 45.7 and round(d['PI']) == 71 and round(d['PM']) == 78 and round(d['PA']) == 98, d
    print({k: round(v, 1) for k, v in d.items()}, 'OK: coincide con el ejemplo del libro (figura 7.2)')
    t = tabla_pesos('M', 140, 175); assert (t['peso_ideal_kg'], t['peso_magro_kg'], t['peso_ajustado_kg'], t['IMC']) == (70.6, 78.4, 98.3, 45.7), t
    for malo in (('X', 80, 170), ('M', 0, 170), ('M', 80, 17), ('F', 'abc', 160), ('F', 700, 160)):
        try: tabla_pesos(*malo); raise SystemExit('debía fallar: %s' % (malo,))
        except ValueError: pass
    assert tabla_pesos('F', 90, 150)['avisos'], 'talla baja sin aviso'
    print('OK: tabla_pesos y validaciones')
