# -*- coding: utf-8 -*-
"""Flujo del agente para dosis (borrador v0.1):
 1) el operador da SOLO sexo, peso real (kg) y talla (cm);
 2) el agente devuelve automáticamente IMC, peso ideal, magro y ajustado/corregido y PREGUNTA qué inductores usará;
 3) con los fármacos elegidos, el agente devuelve el cuadro de dosis según el peso que indica el libro para cada fármaco.
Todo es cálculo determinístico sobre las dosis transcritas del libro v78 (tools/dosis). NO VALIDADO CLÍNICAMENTE hasta la doble revisión humana.
Uso:  python3 -I flujo_dosis.py            (modo interactivo)
      python3 -I flujo_dosis.py M 175 140 "propofol, rocuronio, sugammadex"   (sexo, talla cm, peso kg, fármacos)"""
import os, sys, re, unicodedata
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'dosis')
sys.path.insert(0, D)
os.chdir(D)                                    # calculadora.py lee dosis_v78.json con ruta relativa
from pesos import tabla_pesos, imc as imc_exacto
import calculadora as C

# catálogo: categoría -> [(id del libro, nombre mostrado, alias)]
CAT = {
 'Inductores': [('8.2/propofol_induccion', 'Propofol (inducción)', ['propofol']), ('8.2/etomidato', 'Etomidato', ['etomidato', 'etomidate']),
                ('8.2/tiopental', 'Tiopental', ['tiopental', 'thiopental']), ('8.2/ketamina', 'Ketamina', ['ketamina', 'ketamine']),
                ('8.2/midazolam', 'Midazolam', ['midazolam']), ('14.2/remimazolam_induccion', 'Remimazolam (inducción)', ['remimazolam'])],
 'Opioides': [('8.2/fentanilo', 'Fentanilo', ['fentanilo', 'fentanyl']), ('8.2/remifentanilo', 'Remifentanilo', ['remifentanilo', 'remifentanil'])],
 'Relajantes neuromusculares': [('8.2/succinilcolina', 'Succinilcolina', ['succinilcolina', 'suxametonio', 'succinylcholine']), ('8.2/rocuronio', 'Rocuronio', ['rocuronio', 'rocuronium']),
                ('8.2/cisatracurio', 'Cisatracurio', ['cisatracurio', 'cisatracurium']), ('8.2/vecuronio', 'Vecuronio', ['vecuronio', 'vecuronium'])],
 'Reversión': [('8.2/neostigmina', 'Neostigmina', ['neostigmina', 'neostigmine']), ('8.2/sugammadex', 'Sugammadex', ['sugammadex'])],
 'Adyuvantes': [('8.2/dexmedetomidina', 'Dexmedetomidina', ['dexmedetomidina', 'dexmedetomidine']), ('14.2/lidocaina', 'Lidocaína (i.v.)', ['lidocaina', 'lidocaine']),
                ('14.2/sulfato_magnesio', 'Sulfato de magnesio', ['magnesio', 'sulfato de magnesio', 'magnesium']), ('14.2/dexametasona', 'Dexametasona', ['dexametasona', 'dexamethasone'])],
 'Profilaxis': [('8.2/cefazolina', 'Cefazolina', ['cefazolina', 'cefazolin']), ('17.4/heparina_no_fraccionada', 'Heparina no fraccionada', ['heparina', 'heparin'])],
}
ENOX = ['enoxaparina', 'enoxaparin']
def _n(s): return ''.join(c for c in unicodedata.normalize('NFD', s.lower()) if unicodedata.category(c) != 'Mn').strip()
ALIAS = {}
for cat, lst in CAT.items():
    for i, nom, al in lst:
        for a in al + [nom]: ALIAS[_n(a)] = i
NOMBRE = {i: nom for lst in CAT.values() for i, nom, _ in lst}
PESO_NOM = {'PT': 'real', 'PI': 'ideal', 'PM': 'magro', 'PA': 'ajustado'}

def iniciar(sexo, peso_kg, talla_cm):
    """Paso 1-2: pesos automáticos + pregunta de inductores. Devuelve (texto_markdown, pesos_dict)."""
    p = tabla_pesos(sexo, peso_kg, talla_cm)
    t = ['**Datos del paciente:** %s · %s kg · %s cm' % ('varón' if p['sexo'] == 'M' else 'mujer', _f(peso_kg), _f(talla_cm)), '',
         '| IMC | Peso real | Peso ideal | Peso magro | Peso ajustado (corregido) |', '|---|---|---|---|---|',
         '| %s (%s) | %s kg | %s kg | %s kg | %s kg |' % (p['IMC'], p['categoria_IMC'], p['peso_real_kg'], p['peso_ideal_kg'], p['peso_magro_kg'], p['peso_ajustado_kg']), '',
         '_%s_' % p['formulas']]
    for a in p['avisos']: t.append('⚠️ ' + a)
    t += ['', '**¿Qué fármacos inductores va a utilizar?** Disponibles: ' + ', '.join(n for _, n, _ in CAT['Inductores']) + '.',
          '(Puede indicar varios, por ejemplo «propofol, fentanilo, rocuronio»; también tengo opioides, relajantes, reversión, adyuvantes y profilaxis.)']
    return '\n'.join(t), p

def resolver(texto):
    """Convierte el texto libre del operador en ids del libro. Devuelve (ids, no_reconocidos)."""
    ids, malos = [], []
    for parte in re.split(r'[,;/\n]| y | and ', texto):
        k = _n(parte)
        if not k: continue
        hit = ALIAS.get(k) or next((i for a, i in ALIAS.items() if len(a) >= 4 and (a in k or k in a)), None)
        if k in ENOX or any(e in k for e in ENOX): hit = 'ENOX'
        if hit:
            if hit not in ids: ids.append(hit)
        else: malos.append(parte.strip())
    return ids, malos

def _f(x):
    x = float(x); return ('%g' % x)
def _limpia(x): return re.sub(r'(?<=[a-záéíóúñ])- (?=[a-záéíóúñ])', '', x)
def _linea(r, ent):
    nota = ent['fuente']['es'][3] if ent.get('tabla') == '8.2' and len(ent['fuente']['es']) > 3 else ''
    return _limpia(nota)

def cuadro(sexo, peso_kg, talla_cm, seleccion):
    """Paso 3: cuadro de dosis (markdown) para los fármacos elegidos (texto libre o lista de ids)."""
    ids, malos = resolver(seleccion) if isinstance(seleccion, str) else (list(seleccion), [])
    p = tabla_pesos(sexo, peso_kg, talla_cm)
    t = ['**Pesos:** real %s kg · ideal %s kg · magro %s kg · ajustado %s kg · IMC %s' % (p['peso_real_kg'], p['peso_ideal_kg'], p['peso_magro_kg'], p['peso_ajustado_kg'], p['IMC']), '',
         '| Fármaco | Régimen | Peso de referencia (libro) | Peso usado | Dosis del libro | **Dosis calculada** | Observación del libro |', '|---|---|---|---|---|---|---|']
    refs = []
    sin_aviso = True
    for i in ids:
        if i == 'ENOX':
            for e in C.enoxaparina(imc_exacto(float(peso_kg), float(talla_cm)), float(peso_kg), False):
                pa = e['pauta']; t.append('| %s | %s | — (según IMC) | — | %s %s cada %s h | **%s %s cada %s h** | %s |' % (e['farmaco'], pa.get('tipo', ''), pa['valor'], pa['unidad'], pa.get('cada_h', ''), pa['valor'], pa['unidad'], pa.get('cada_h', ''), e['fuente']))
            continue
        ent = C.DATOS[i]; nota = _linea(None, ent)
        nombre = NOMBRE.get(i, ent['farmaco']['es'])
        if not ent.get('calc'):
            txt = _limpia(ent['fuente']['es'][1]) if len(ent['fuente']['es']) > 1 else ''
            t.append('| %s | — | — | — | %s | **sin cálculo por peso** (el libro no da mg/kg) | %s |' % (nombre, txt, nota)); refs.append(nombre); continue
        r = C.calcular(i, sexo, float(peso_kg), float(talla_cm))
        for x in r['resultados']:
            if 'descriptor' in x:
                extra = (' ⚠️ ' + x['aviso_tope']) if x.get('aviso_tope') else ''
                t.append('| %s | %s | %s | %s %s kg | %s | **%s**%s | %s |' % (nombre, x['regimen'], PESO_NOM[x['descriptor']], PESO_NOM[x['descriptor']], x['peso_usado_kg'], x['dosis_libro'], x['resultado'], extra, nota))
            else:
                ap = '' if x.get('aplica', True) else ' (no aplica a este peso)'
                t.append('| %s | %s | fija | — | — | **%s**%s | %s |' % (nombre, x['regimen'], x['resultado'], ap, nota))
    if malos: t += ['', 'No reconocí: ' + ', '.join(malos) + ' (no está entre las dosis transcritas del libro; no invento dosis).']
    t += ['', '_Fuente: libro Anestesia y obesidad v87 (tablas sin cambios desde la v78), tablas 8.2 (cap. 8), 14.2 (cap. 14) y 17.4 (cap. 17). Dosis orientativas: ajustar a la respuesta clínica, edad, comorbilidades y monitorización._',
          '**' + (C.AVISO_VALIDADO if C.todo_validado() else C.AVISO) + '**']
    return '\n'.join(t)

if __name__ == '__main__':
    a = sys.argv[1:]
    if len(a) >= 4:
        print(iniciar(a[0], a[2], a[1])[0]); print('\n---\n'); print(cuadro(a[0], a[2], a[1], a[3]))
    else:
        sexo = input('Sexo (M/F): '); peso = input('Peso real (kg): '); talla = input('Talla (cm): ')
        try: txt, _ = iniciar(sexo, peso, talla)
        except ValueError as e: sys.exit('Dato inválido: %s' % e)
        print('\n' + txt + '\n'); sel = input('> Fármacos: ')
        print('\n' + cuadro(sexo, peso, talla, sel))
