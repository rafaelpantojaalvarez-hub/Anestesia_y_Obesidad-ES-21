# -*- coding: utf-8 -*-
"""Documento con los 42 puntos MATIZAR de la revisión de dosis (notas en /mnt/project-files/revision_dosis/notas/)."""
import re, glob, sys
from docx import Document
from docx.shared import Pt, Cm, RGBColor
from docx.enum.section import WD_ORIENT
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

NOTAS = '/mnt/project-files/revision_dosis/notas/'
rows = []
for f in sorted(glob.glob(NOTAS + '0[1-6]*.md')):
    for ln in open(f, encoding='utf-8'):
        if ln.startswith('|') and 'MATIZAR' in ln:
            c = [x.strip() for x in ln.strip().strip('|').split(' | ')]
            if len(c) < 4: c = [x.strip() for x in ln.strip().strip('|').split('|')]
            rows.append(c)
assert len(rows) == 42, len(rows)
# estado en la v93 según el nombre de la entrada
ESTADO = [
 ('Labetalol', 'APLICADO (v92/v93): perfusión 2 mg/min fija; en mg/kg/h siempre con el peso ideal; bolo inicial 20 mg.'),
 ('Etilefrina', 'APLICADO (v92): tiempo hasta 50 mg/día y contraindicaciones.'),
 ('Clevidipino', 'APLICADO (v92): límite lipídico, media 21 mg/h.'),
 ('Vancomicina', 'APLICADO (v93): tope de 3 g por dosis (decisión del autor).'),
 ('CCP', 'APLICADO (v92): tramos de INR con máximos absolutos.'),
 ('Haloperidol', 'APLICADO (v92): IV fuera de ficha, ECG.'),
 ('nitroprusiato', 'APLICADO (v93): 10 µg/kg/min con peso ideal.'),
 ('A1.2 Toxicidad', 'APLICADO EN PARTE (v93): peso ideal, 12 mL/kg en 30 min, bolo máx. 100 mL. Falta la pauta fija de la ASRA para ≥ 70 kg (100 mL y 200–250 mL en 15–20 min) y la repetición del bolo.'),
 ('Janmahasatian', 'APLICADO (v93): aviso de extrapolación si PT > 216 kg o IMC > 70.'),
 ('SGLT2', 'APLICADO (v92/v93): anexo A1.7 y A3 (3 días; dieta de reducción hepática: suspender al empezar, ≥ 1 semana).'),
 ('dieta líquida', 'APLICADO EN PARTE (v93): anexo A3/A5 (dieta líquida 24 h, ayuno 6–8 h, ecografía antral). El texto del capítulo 5 y la figura 5.2 no se pueden editar en el PDF; hay que armonizarlos.'),
 ('Enoxaparina obstétrica', 'APLICADO (v92): tramos sin huecos en la calculadora. Falta indicar qué peso se usa (primera visita o más reciente).'),
]
def estado(c):
    t = c[0]
    for k, v in ESTADO:
        if k.lower() in t.lower(): return v
    return 'PENDIENTE: decide el autor (ver redacción propuesta).'

doc = Document()
sec = doc.sections[0]
sec.orientation = WD_ORIENT.LANDSCAPE; sec.page_width, sec.page_height = sec.page_height, sec.page_width
for m in ('left_margin', 'right_margin', 'top_margin', 'bottom_margin'): setattr(sec, m, Cm(1.5))
st = doc.styles['Normal']; st.font.name = 'Calibri'; st.font.size = Pt(9)
doc.add_heading('Los 42 puntos «MATIZAR» de la revisión de dosis de la IA', 1)
p = doc.add_paragraph('Libro y herramienta «Anestesia y obesidad», v93 (15-dic-2026). Cada fila: la entrada, el texto actual y la evidencia hallada, '
    'qué falta (peso de cálculo o tope) con la redacción propuesta, la gravedad y el estado en la v93. '
    'Las filas «PENDIENTE» esperan su decisión: indique con qué peso se calcula y qué tope se pone, y se aplican en la v94. '
    'Fuente: notas de la revisión (carpeta revision_dosis/notas); las cifras no se han vuelto a verificar aquí salvo la del remimazolam.')
t = doc.add_table(rows=1, cols=6); t.style = 'Table Grid'
for i, h in enumerate(['N.º', 'Entrada', 'Texto actual y evidencia', 'Qué falta y redacción propuesta', 'Gravedad', 'Estado en la v93']):
    c = t.rows[0].cells[i]; c.text = ''; r = c.paragraphs[0].add_run(h); r.bold = True
    sh = OxmlElement('w:shd'); sh.set(qn('w:val'), 'clear'); sh.set(qn('w:fill'), 'D9E2F3'); c._tc.get_or_add_tcPr().append(sh)
tr = t.rows[0]._tr; trPr = tr.get_or_add_trPr(); th = OxmlElement('w:tblHeader'); th.set(qn('w:val'), 'true'); trPr.append(th)
def clean(s): return re.sub(r'\[([^\]]+)\]\([^)]*\)', r'\1', s).replace('**', '')
for n, c in enumerate(rows, 1):
    ent = clean(c[0]); evid = clean(c[1]); prop = clean(c[2])
    grav = clean(c[3]) if len(c) > 3 else ''
    cells = t.add_row().cells
    for i, v in enumerate([str(n), ent, evid, prop, grav, estado(c)]):
        cells[i].text = v
        for pp in cells[i].paragraphs:
            for r in pp.runs: r.font.size = Pt(8)
    if estado(c).startswith('PENDIENTE'):
        for r in cells[5].paragraphs[0].runs: r.font.color.rgb = RGBColor(0xB0, 0x30, 0x00)
t.autofit = False
for i, wd in enumerate([0.9, 3.5, 7.8, 7.8, 1.9, 4.8]): t.columns[i].width = Cm(wd)
for row in t.rows:
    for i, wd in enumerate([0.9, 3.5, 7.8, 7.8, 1.9, 4.8]): row.cells[i].width = Cm(wd)
doc.save(sys.argv[1]); print('ok', len(rows))
