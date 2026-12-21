# -*- coding: utf-8 -*-
"""Calculadora de dosis del agente «IA de Anestesia y Obesidad» (BORRADOR).
Lee dosis_v78.json (transcripción verificada contra ES y EN, pendiente de la firma de dos revisores) y multiplica la dosis por kilo del libro
por el descriptor de peso que el libro indica. NO decide nada clínico: muestra lo que dice el libro, con tabla y página, y avisa si no está validado."""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pesos import descriptores, validar, tabla_pesos, r1
AQUI = os.path.dirname(os.path.abspath(__file__))
DATOS = {e['id']: e for e in json.load(open(os.path.join(AQUI, 'dosis_v78.json'), encoding='utf-8'))}
MAPA = {'magro': 'PM', 'ideal': 'PI', 'total': 'PT', 'ajustado': 'PA'}
AVISO = ('NO VALIDADO CLÍNICAMENTE: transcripción del libro v78 pendiente de la revisión de dos anestesiólogos. '
         'Confirmar con la ficha técnica y el juicio clínico.')
AVISO_VALIDADO = ('Dosis del libro v78 transcritas y revisadas por dos anestesiólogos (5-dic-2026). Orientación rápida, siempre bajo verificación del operador: '
                  'el evento anestésico-quirúrgico es dinámico. Confirmar con la ficha técnica y el juicio clínico.')
def todo_validado(): return all(_validado(e) for e in DATOS.values())
def _validado(e):
    r = e['estado_revision']; return r.get('estado') == 'revisado' and r.get('revisor_1') and r.get('revisor_2')
def _desc_para(peso_list):
    out = []
    for p in peso_list:
        base = p.split(' ')[0].replace('*', '').replace('(', '').strip().lower()
        if base in MAPA: out.append(MAPA[base])
    return out
def calcular(id_, sexo, peso_kg, talla_cm):
    e = DATOS[id_]
    if not e.get('calc'): raise ValueError('%s no está habilitada para la calculadora (solo referencia)' % id_)
    sexo = validar(sexo, peso_kg, talla_cm); peso_kg = float(peso_kg); talla_cm = float(talla_cm)
    d = descriptores(sexo, peso_kg, talla_cm)
    res = dict(id=id_, farmaco=e['farmaco']['es'], fuente='Libro v78, cap. %s, tabla %s, pág. impresa ES %s / EN %s' % (e['capitulo'], e['tabla'], ','.join(map(str, e['pags_impresas']['es'])), ','.join(map(str, e['pags_impresas']['en']))),
               descriptores={k: r1(v) for k, v in d.items()}, resultados=[], aviso=None if _validado(e) else AVISO)
    if not e.get('vigente', True): res['aviso'] = 'PRÁCTICA PREVIA, YA NO RECOMENDADA DE RUTINA. ' + (res['aviso'] or '')
    descs = _desc_para(e['peso']) or ['PT']
    if id_ == '8.2/sugammadex' and d['PI'] >= d['PT']: d['PA'] = d['PT']   # v102: peso corregido solo aplica con exceso de peso; si PT <= PI se usa el peso real
    for rg in e['regimenes']:
        t = rg['tipo']
        if t in ('bolo', 'infusion') and 'unidad' in rg and '/kg' in rg['unidad']:
            for dk in descs:
                w = d[dk]; lo = rg.get('min', rg.get('valor')); hi = rg.get('max', rg.get('valor'))
                unidad_abs = rg['unidad'].replace('/kg', '')
                item = dict(regimen=rg.get('uso') or rg.get('condicion') or t, descriptor=dk, peso_usado_kg=r1(w),
                            dosis_libro='%g–%g %s' % (lo, hi, rg['unidad']) if lo != hi else '%g %s' % (lo, rg['unidad']),
                            resultado='%.1f–%.1f %s' % (r1(lo * w), r1(hi * w), unidad_abs) if lo != hi else '%.1f %s' % (r1(lo * w), unidad_abs))
                if rg.get('tope') is not None:
                    item['tope_libro'] = '%g %s' % (rg['tope'], rg.get('tope_unidad', ''))
                    if rg.get('tope_unidad', 'mg') == unidad_abs and hi * w > rg['tope']: item['aviso_tope'] = 'el resultado supera el tope indicado por el libro'
                res['resultados'].append(item)
        elif t == 'dosis_fija':
            res['resultados'].append(dict(regimen=rg.get('condicion') or 'dosis fija', resultado='%g %s' % (rg['valor'] if 'valor' in rg else rg['min'], rg['unidad']),
                                           aplica=(peso_kg >= 120) if rg.get('condicion') == 'peso ≥ 120 kg' else True))
        elif t == 'repetir':
            res['resultados'].append(dict(regimen='repetir', resultado='cada %g h' % rg['cada_h']))
        else:
            res['resultados'].append(dict(regimen=t, dosis_libro=rg.get('texto') or rg.get('nota') or '', **{k: v for k, v in rg.items() if k in ('min', 'max', 'valor', 'unidad')}))
    return res
def enoxaparina(imc, peso_kg, embarazo=False):
    """Devuelve TODAS las pautas aplicables del libro (4.2, 17.4, 16.6); no elige una: la elección es clínica."""
    out = []
    def put(i, cond):
        e = DATOS[i]; out.append(dict(id=i, farmaco=e['farmaco']['es'], pauta=e['regimenes'][0], fuente='cap. %s, tabla %s, pág. ES %s' % (e['capitulo'], e['tabla'], ','.join(map(str, e['pags_impresas']['es']))),
                                      aviso=None if _validado(e) else AVISO))
    if imc < 40: put('17.4/enoxaparina_imc_menor_40', 'IMC<40')
    # v105: esquema único por IMC (tablas 4.2 y 17.4 iguales): <40 = 40 mg/día; 40-49,9 = 40 mg c/12 h; >=50 = 60 mg c/12 h
    if 40 <= imc < 50: put('17.4/enoxaparina_imc_40_o_mas', 'IMC 40-49,9')
    if imc >= 50: put('17.4/enoxaparina_imc_50_o_mas', 'IMC≥50')
    if embarazo:
        for i in ('16.6/enoxaparina_menos_50', '16.6/enoxaparina_50_90', '16.6/enoxaparina_91_130', '16.6/enoxaparina_131_170', '16.6/enoxaparina_mas_170'):
            rg = DATOS[i]['regimenes'][0]; lo = rg['peso_min']; hi = rg['peso_max']
            if (peso_kg < 50 and i.endswith('menos_50')) or (hi is not None and lo <= peso_kg <= hi and not i.endswith('menos_50')) or (hi is None and peso_kg > lo): put(i, '')
    return out
def calcular_libre(lo, hi, unidad, peso_kg):
    """Dosis ingresada por el operador (NO del libro): solo multiplica por el peso elegido. Misma regla de redondeo que calc.js."""
    ua = unidad.replace('/kg', '')
    return '%.1f %s' % (r1(lo * peso_kg), ua) if hi is None or hi == lo else '%.1f–%.1f %s' % (r1(lo * peso_kg), r1(hi * peso_kg), ua)

if __name__ == '__main__':
    import pprint; pprint.pprint(calcular('8.2/rocuronio', 'M', 140, 175), width=120)
