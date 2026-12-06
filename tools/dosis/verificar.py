# -*- coding: utf-8 -*-
"""Verifica las transcripciones de datos_dosis.py contra las tablas extraídas de los dos libros (ES y EN) y genera
dosis_v78.json, VERIFICACION_AUTOMATICA.md y REVISION_DOSIS.md (hoja para la firma de dos revisores humanos).
Uso: python3 -I verificar.py"""
import json, os, re, sys, collections
sys.path.insert(0, '.')
import datos_dosis as D
tabs = {l: {t['tabla']: t for t in json.load(open('tablas_%s.json' % l, encoding='utf-8'))} for l in ('es', 'en')}
NUM = re.compile(r'(?<![A-Za-z\d])\d+(?:[.,]\d+)*')
def nums(text):
    text = re.sub(r'\[[^\]]*\]', ' ', text)              # citas bibliográficas
    out = set()
    for m in NUM.findall(text):
        if re.fullmatch(r'[1-9]\d{0,2}([.,]\d{3})+', m): m = re.sub(r'[.,]', '', m)
        else: m = m.replace(',', '.')
        if '.' in m and m.count('.') > 1: continue      # p. ej. 14.2.3 (referencia de sección)
        out.add('%g' % float(m))
    return out
def norm(s): return re.sub(r'[\s\-­]+', '', s).lower()
def groups(lang, tid, entries):
    """Agrupa las filas de la tabla por entrada (según la 1.ª celda) y devuelve {id: [celdas unidas por columna]}."""
    t = tabs[lang].get(tid)
    if not t: return None
    keys = [(norm(e['clave'][lang]), e['id']) for e in entries]
    out = {}; cur = None
    hdr = t['cabecera']
    inc = {e['id'] for e in entries if e.get('incluir_cabecera')}
    for r in t['filas']:
        first = norm(r[0]) if r and r[0] else ''
        hit = [i for k, i in keys if first.startswith(k)]
        if hit:
            cur = hit[0]
            out[cur] = [[((hdr[k] + ' ') if cur in inc and k < len(hdr) else '') + c] for k, c in enumerate(r)]
        elif r and r[0] and (r[0][0].isupper() or r[0][0].isdigit()):
            cur = None                                   # fila de otra entrada que no se transcribe
        elif cur:
            for k, c in enumerate(r):
                if k < len(out[cur]) and c: out[cur][k].append(c)
    return {k: [' '.join(x).strip() for x in v] for k, v in out.items()}
# páginas impresas reales (de la cabecera de cada página; el desfase PDF-impresa cambia dentro de algunos capítulos)
PI = {}
for l in ('es', 'en'):
    PI[l] = {}
    for ln in open('../../corpus/v78/paginas_%s.jsonl' % l, encoding='utf-8'):
        o = json.loads(ln); PI[l][o['pdf_pag']] = o['pag_impresa']
for l in tabs:
    for t in tabs[l].values():
        t['pags_impresas'] = [PI[l].get(p) or t['pags_impresas'][i] for i, p in enumerate(t['pdf_pags'])]
by_table = collections.defaultdict(list)
for e in D.E: by_table[e['tabla']].append(e)
FIRMAS = json.load(open('firmas_revision.json', encoding='utf-8')) if os.path.exists('firmas_revision.json') else None
res = []; ok_all = 0
for tid, ents in by_table.items():
    g = {l: groups(l, tid, ents) for l in ('es', 'en')}
    for e in ents:
        r = dict(e); r['num'] = sorted(e['num'], key=float); r['ign'] = sorted(e.get('ign', []))
        r['estado_revision'] = dict(revisor_1=None, revisor_2=None, estado='pendiente')
        if FIRMAS and len(FIRMAS['revisores']) >= 2:           # se marca 'revisado' solo si además pasa la verificación automática ES y EN
            r['estado_revision'] = dict(revisor_1='%s (%s)' % (FIRMAS['revisores'][0]['iniciales'], FIRMAS['revisores'][0]['fecha']),
                                        revisor_2='%s (%s)' % (FIRMAS['revisores'][1]['iniciales'], FIRMAS['revisores'][1]['fecha']), estado='revisado')
        interno = []
        for rg in e['regimenes']:
            for kk in ('min', 'max', 'valor', 'tope', 'cada_h', 'peso_min', 'peso_max'):
                v = rg.get(kk)
                if v is None or kk in e.get('derivados', []): continue
                sv = ('%g' % v)
                if sv not in set(e['num']) | set(e.get('ign', [])): interno.append('%s=%s' % (kk, sv))
        r['coherencia_interna'] = dict(ok=not interno, no_declarados=interno)
        ver = {}
        for l in ('es', 'en'):
            row = (g[l] or {}).get(e['id'])
            if not row: ver[l] = dict(ok=False, motivo='fila no encontrada'); continue
            cells = [row[i] if i < len(row) else '' for i in e['celdas']]
            found = set().union(*[nums(c) for c in cells]) if cells else set()
            want = {'%g' % float(x) for x in e['num']}; ign = {'%g' % float(x) for x in e.get('ign', [])}
            faltan = sorted(want - found, key=float); sobran = sorted(found - want - ign, key=float)
            ver[l] = dict(ok=not faltan and not sobran, faltan=faltan, sobran=sobran, celdas=cells, fila_completa=row)
        r['verificacion_auto'] = {l: {k: v for k, v in ver[l].items() if k != 'fila_completa'} for l in ver}
        r['fuente'] = {l: ver[l].get('fila_completa') for l in ver}
        r['paginas'] = {l: tabs[l][tid]['pdf_pags'] for l in ('es', 'en') if tid in tabs[l]}
        r['pags_impresas'] = {l: tabs[l][tid]['pags_impresas'] for l in ('es', 'en') if tid in tabs[l]}
        r['titulo_tabla'] = {l: tabs[l][tid]['titulo'] for l in ('es', 'en') if tid in tabs[l]}
        res.append(r)
        if ver['es'].get('ok') and ver['en'].get('ok') and r['coherencia_interna']['ok']: ok_all += 1
json.dump(res, open('dosis_v78.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
# ---- informes
L = ['# Verificación automática de la transcripción de dosis (libro v78)', '',
     'Cada entrada transcrita se comprueba contra la tabla del libro en español y en inglés: los números declarados deben coincidir '
     'exactamente con los de las celdas de dosis de ambas ediciones.', '',
     'Resumen: **%d de %d** entradas coinciden en ES y EN.' % (ok_all, len(res)), '']
bad = [r for r in res if not (r['verificacion_auto']['es'].get('ok') and r['verificacion_auto']['en'].get('ok') and r['coherencia_interna']['ok'])]
if bad:
    L += ['## Entradas que NO coinciden (revisar a mano)', '']
    for r in bad:
        L.append('- **%s** (coherencia interna: %s): ES %s · EN %s' % (r['id'], json.dumps(r['coherencia_interna'], ensure_ascii=False), json.dumps({k: v for k, v in r['verificacion_auto']['es'].items() if k in ('ok', 'faltan', 'sobran', 'motivo')}, ensure_ascii=False),
                                              json.dumps({k: v for k, v in r['verificacion_auto']['en'].items() if k in ('ok', 'faltan', 'sobran', 'motivo')}, ensure_ascii=False)))
    L.append('')
open('VERIFICACION_AUTOMATICA.md', 'w', encoding='utf-8').write('\n'.join(L) + '\n')
H = ['# Hoja de revisión de dosis (libro v78) — requiere DOS revisores', '',
     'Para cada fila: compare la transcripción con el libro (página indicada). Marque **OK** o anote la corrección. '
     'Mientras falte la firma de los dos revisores, la calculadora muestra el aviso «NO VALIDADO CLÍNICAMENTE».', '',
     'Revisor 1: ____________________ Fecha: ________    Revisor 2: ____________________ Fecha: ________', '']
for r in res:
    H += ['## %s — %s' % (r['id'], r['farmaco']['es']),
          '- Tabla %s, capítulo %s · págs. impresas ES %s / EN %s' % (r['tabla'], r['capitulo'], r['pags_impresas'].get('es'), r['pags_impresas'].get('en')),
          '- Peso de referencia (libro): %s · uso en calculadora: %s%s' % (', '.join(r['peso']) or '—', 'sí' if r['calc'] else 'no (solo referencia)', '' if r.get('vigente', True) else ' · **NO VIGENTE (práctica previa)**'),
          '- Transcripción: `%s`' % json.dumps(r['regimenes'], ensure_ascii=False),
          '- Libro ES: %s' % ' | '.join(r['fuente']['es'] or ['(no encontrada)']),
          '- Libro EN: %s' % ' | '.join(r['fuente']['en'] or ['(no encontrada)']),
          '- Comprobación automática: ES %s · EN %s' % ('OK' if r['verificacion_auto']['es'].get('ok') else 'REVISAR', 'OK' if r['verificacion_auto']['en'].get('ok') else 'REVISAR'),
          '- Revisor 1: [ ] OK  [ ] corregir: ____    Revisor 2: [ ] OK  [ ] corregir: ____', '']
H += ['', '---', '', '## Conformidad y firma de los revisores', '',
 'Declaramos haber comparado cada una de las entradas de esta hoja con las páginas impresas del libro *Anestesia y obesidad* (v78) indicadas, y haber marcado OK o anotado la corrección en cada una.', '',
 '| | Revisor 1 | Revisor 2 |', '|---|---|---|',
 '| Nombre completo | | |', '| Especialidad / institución | | |', '| N.º de colegiado / registro | | |',
 '| Entradas revisadas (de 57) | | |', '| Entradas con corrección | | |', '| Fecha | | |', '| **Firma** | <br><br><br> | <br><br><br> |', '',
 'Observaciones generales: ______________________________________________________________', '',
 '______________________________________________________________________________________', '',
 'Estado de la hoja (lo completa el autor): [ ] pendiente  [ ] firmada por los dos revisores sin correcciones  [ ] firmada con correcciones por aplicar', '',
 'Hasta que ambos firmen, la calculadora conserva el aviso «NO VALIDADO CLÍNICAMENTE».']
open('REVISION_DOSIS.md', 'w', encoding='utf-8').write('\n'.join(H) + '\n')
print('entradas', len(res), '| coinciden ES+EN:', ok_all, '| con diferencias:', [r['id'] for r in bad])
