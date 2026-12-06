# -*- coding: utf-8 -*-
"""Comprueba que calc.js da EXACTAMENTE los mismos resultados que la calculadora en Python (tools/dosis) para 300 pacientes aleatorios y todos los fármacos.
Uso: python3 -I test_equivalencia.py   (requiere node)"""
import json, os, random, subprocess, sys
AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(AQUI, '..'))
import flujo_dosis as F
C = F.C
from pesos import tabla_pesos, imc as imc_exacto
random.seed(7)
pac = [(random.choice('MF'), round(random.uniform(35, 260), 1), round(random.uniform(135, 205), 1)) for _ in range(300)] + [('M', 140, 175), ('F', 120, 165), ('F', 150, 150)]
ids = [i for _, lst in F.CAT.items() for i, _, _ in lst if C.DATOS[i].get('calc')]
ENOX = {i: e for i, e in C.DATOS.items() if 'enoxaparina' in i and e.get('calc')}
js = r'''
const m = require(%r); const input = JSON.parse(require('fs').readFileSync(0, 'utf8'));
const out = input.pac.map(([s,p,t]) => { const tp = m.tablaPesos(s,p,t);
  return { pesos: [tp.d.IMC,tp.d.PI,tp.d.PM,tp.d.PA].map(x=>+(Math.floor(parseFloat((x*10).toPrecision(12))+0.5)/10).toFixed(1)), cal: Object.fromEntries(input.ents.map(e => [e.id, m.calcular(e, s, p, t)])),
           enox: [m.enoxaparinaIds(tp.d.IMC,p,false,input.enox), m.enoxaparinaIds(tp.d.IMC,p,true,input.enox)] }; });
console.log(JSON.stringify(out));''' % os.path.join(AQUI, 'calc.js')
ents = [dict(id=i, peso=C.DATOS[i]['peso'], regimenes=C.DATOS[i]['regimenes']) for i in ids]
enox = {i: dict(regimenes=e['regimenes']) for i, e in ENOX.items()}
r = subprocess.run(['node', '-e', js], input=json.dumps(dict(pac=pac, ents=ents, enox=enox)), capture_output=True, text=True, check=True)
res = json.loads(r.stdout); n = 0
for (s, p, t), o in zip(pac, res):
    tp = tabla_pesos(s, p, t)
    assert o['pesos'] == [tp['IMC'], tp['peso_ideal_kg'], tp['peso_magro_kg'], tp['peso_ajustado_kg']], (s, p, t, o['pesos'], tp)
    for i in ids:
        py = C.calcular(i, s, p, t)['resultados']; jj = o['cal'][i]
        assert len(py) == len(jj), (i, py, jj)
        for a, b in zip(py, jj):
            for k in ('regimen', 'descriptor', 'dosis_libro', 'resultado', 'aviso_tope', 'aplica'):
                if k in a or k in b:
                    if k == 'peso_usado_kg': continue
                    assert a.get(k) == b.get(k) and (k != 'descriptor' or True), (i, s, p, t, k, a, b)
            if 'peso_usado_kg' in a: assert '%.1f' % a['peso_usado_kg'] == b['peso_usado_kg'], (i, a, b)
            n += 1
    for emb, k in ((False, 0), (True, 1)):
        py = [e['id'] for e in C.enoxaparina(imc_exacto(p, t), p, emb)]
        assert py == o['enox'][k], (s, p, t, emb, py, o['enox'][k])
print('OK: calc.js == Python en %d pacientes, %d fármacos calculables, %d resultados comparados (+ pesos y enoxaparina)' % (len(pac), len(ids), n))
