# -*- coding: utf-8 -*-
"""Descriptores de peso del capítulo 7 del libro (tabla 7.2; misma página en la v78 y en la v87 vigente). Implementación de referencia, determinística.
Fórmulas tomadas del libro (Devine, Janmahasatian, peso ajustado). No añade ninguna fórmula nueva.
Prueba: `python3 -I pesos.py` (ejemplo resuelto del libro: hombre, 175 cm, 140 kg -> 71 / 78 / 98 kg, IMC 45,7)."""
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
if __name__ == '__main__':
    d = descriptores('M', 140, 175)
    assert round(d['IMC'], 1) == 45.7 and round(d['PI']) == 71 and round(d['PM']) == 78 and round(d['PA']) == 98, d
    print({k: round(v, 1) for k, v in d.items()}, 'OK: coincide con el ejemplo del libro (figura 7.2)')
