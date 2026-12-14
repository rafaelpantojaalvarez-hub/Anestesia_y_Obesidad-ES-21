# -*- coding: utf-8 -*-
"""Evalúa el buscador con preguntas de prueba: acierto@k (algún resultado del capítulo/sección esperado) y detección de «no cubierto»."""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import buscador
P = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'preguntas_prueba.json'), encoding='utf-8'))
K = int(sys.argv[1]) if len(sys.argv) > 1 else 5
ok = tot = 0; nc_ok = nc_tot = 0; fallos = []
for p in P:
    r = buscador.buscar(p['q'], p['lang'], K)
    if p.get('no_cubierto'):
        nc_tot += 1
        if not r['cubierto']: nc_ok += 1
        else: fallos.append(('NO-CUBIERTO esperado', p['q'], r['mejor_cobertura']))
        continue
    tot += 1
    caps = [(h['cita']) for h in r['resultados']]
    hit = False
    for h in r['resultados']:
        # la cita incluye 'cap. N, §X.Y'; reconstruir con el id
        pass
    import sqlite3
    con = sqlite3.connect(buscador.DB); con.row_factory = sqlite3.Row
    for h in r['resultados']:
        row = con.execute('select capitulo, seccion from frag where id=?', (h['id'],)).fetchone()
        for cap, sec in p['esperado']:
            if str(row['capitulo']) == str(cap) and (row['seccion'] or '').startswith(sec): hit = True   # el Anexo IA tiene capítulo no numérico
    if hit: ok += 1
    else: fallos.append(('SIN ACIERTO', p['q'], [h['cita'][:90] for h in r['resultados'][:3]]))
print('acierto@%d: %d/%d (%.0f %%)' % (K, ok, tot, 100.0 * ok / max(tot, 1)))
print('detección de «no cubierto»: %d/%d' % (nc_ok, nc_tot))
for f in fallos: print(' -', f)
