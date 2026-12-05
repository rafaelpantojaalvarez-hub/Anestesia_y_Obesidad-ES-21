# -*- coding: utf-8 -*-
"""Genera corpus/v78/INFORME_LIMPIEZA.md a partir de informe_es.json / informe_en.json y los corpus."""
import json, collections, os, sys
D = sys.argv[1] if len(sys.argv) > 1 else '/home/user/Anestesia_y_Obesidad-ES-21/corpus/v78'
def rng(pp):
    pp = sorted(pp); out = []; i = 0
    while i < len(pp):
        j = i
        while j + 1 < len(pp) and pp[j + 1] == pp[j] + 1: j += 1
        out.append(str(pp[i]) if i == j else '%d–%d' % (pp[i], pp[j])); i = j + 1
    return ', '.join(out) or 'ninguna'
L = ['# Informe de limpieza del corpus (libro v78)', '',
     'Generado con `tools/corpus/` (extractor de texto visible). Páginas = páginas del PDF.', '']
for lang, name in (('es', 'Español'), ('en', 'Inglés')):
    r = json.load(open(os.path.join(D, 'informe_%s.json' % lang), encoding='utf-8'))
    cs = [json.loads(l) for l in open(os.path.join(D, 'corpus_%s.jsonl' % lang), encoding='utf-8')]
    pg = {int(k): v for k, v in r['paginas'].items()}
    modos = collections.defaultdict(list)
    for p, v in pg.items(): modos[v.get('modo') or 'exact'].append(p)
    idx = set(range(11, 26))
    L += ['## %s' % name, '',
          '- Páginas: %d · fragmentos: %d · tipos: %s' % (r['resumen']['paginas'], r['resumen']['fragmentos'],
                dict(collections.Counter(c['tipo'] for c in cs))),
          '- Guiones de fin de línea unidos: %d (dudosos, conservados con guion: %d)' % (r['resumen']['guiones_unidos'], r['resumen']['guiones_dudosos']),
          '- Extracción exacta (texto vectorial visible): %d págs.' % len(modos['exact'])]
    for m, tag in (('ocr', 'OCR (Tesseract)'), ('ink', 'comprobación de tinta'), ('falta', 'SIN EXTRAER')):
        if modos.get(m): L.append('- **%s**: %s' % (tag, rng(modos[m])))
    idxmodes = [p for p in modos.get('ink', []) if p in idx]
    cont = [p for p in modos.get('ocr', []) + modos.get('falta', [])]
    L += ['', '### Qué hay que revisar a mano',
          '- Páginas de índice (11–25) en modo de respaldo: %s. Están marcadas `tipo: indice` y no deben usarse como fuente clínica.' % rng(idxmodes),
          '- Páginas de contenido leídas por OCR o sin extraer: %s. En OCR las tablas salen aplanadas (sin separar columnas) y puede haber errores de letras (p. ej. SpO₂, subíndices, tildes). **No usar esas páginas para calculadoras ni dosis.**' % rng(cont),
          '']
    alto = [p for p, v in pg.items() if v['pct_desc'] >= 25 and p not in idx and (v.get('modo') or 'exact') == 'exact']
    L += ['- Páginas con ≥25 %% del texto interno descartado por estar tapado (ediciones por superposición): %s' % rng(alto), '']
    bajo = [p for p, v in pg.items() if v['texto_len'] < 120 and p not in idx]
    L += ['- Páginas con muy poco texto (portadas, láminas o figuras): %s' % rng(bajo), '']
L += ['## Limitaciones conocidas',
      '- Las tablas se reconstruyen con detección de tablas y filas separadas por rayas; si una tabla cambia de página se parte en dos fragmentos.',
      '- Las figuras (imágenes) no aportan texto; solo sus pies de foto.',
      '- La numeración impresa se infiere de la cabecera; en las páginas de apertura de capítulo se calcula con el desfase del capítulo.',
      '- Los fragmentos son de ≈1700 caracteres como máximo y cortan por secciones; un fragmento de tabla puede tener su pie de foto en el anterior.',
      '- Este corpus es un punto de partida para el agente; la verdad clínica sigue siendo el libro y su revisión por anestesiólogos.']
open(os.path.join(D, 'INFORME_LIMPIEZA.md'), 'w', encoding='utf-8').write('\n'.join(L) + '\n')
print('ok')
