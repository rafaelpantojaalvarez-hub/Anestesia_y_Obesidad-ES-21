# -*- coding: utf-8 -*-
"""Corpus v100 (18-dic-2026) = corpus v99 reetiquetado + Figura 1.14 (Algoritmo de Buchwald modificado 2026) en el cap. 1.
La figura va en una página nueva SIN número impreso (pdf pág. 45) tras la pág. 18 (tabla 1.6); desde ahí la numeración PDF es +1
(ES 385 / EN 386 págs.); las páginas impresas no cambian. Uso (raíz del repo): python3 -I tools/anexo_ia/build_corpus_v100.py ;
luego python3 -I tools/agente/buscador.py --indexar y python3 -I tools/agente/web/generar_corpus_js.py"""
import json, os
AQUI = os.path.dirname(os.path.abspath(__file__)); RAIZ = os.path.join(AQUI, '..', '..')
SRC = os.path.join(RAIZ, 'corpus', 'v99'); DST = os.path.join(RAIZ, 'corpus', 'v100')
os.makedirs(DST, exist_ok=True)
NEW = 45   # pdf página de la figura
FIG = {
 'es': ('Figura 1.14. Algoritmo de Buchwald modificado 2026',
  'Figura 1.14. Algoritmo de Buchwald modificado 2026: selección de procedimientos bariátricos y metabólicos según el fenotipo (figura rediseñada, página sin número tras la pág. 18; contenido clínico tomado de la figura original aportada por el autor; la referencia original no está verificada). '
  'Paciente con obesidad: evaluación integral (estilo de vida, médica, psicológica, nutricional). '
  'ERGE grave (esofagitis LA grado C–D) o esófago de Barrett: RYGB preferido, la mejor opción para el control del reflujo y la protección de la mucosa. Hernia hiatal > 2 cm: reparar en el momento de la cirugía metabólica, independientemente del procedimiento. '
  'Sin ERGE grave ni Barrett: continuar con la selección según el fenotipo. Paso 1, categoría de IMC. Paso 2, adiposidad (FMI*): baja/moderada o alta (en IMC 40–49,9: baja/moderada o alta/muy alta; en IMC ≥50: alta/muy alta). '
  'Paso 3, carga metabólica: baja/nula, o moderada/alta o DM2 (en IMC ≥50: moderada/alta o DM2 no controlada). Paso 4, necesidad de pérdida de peso: menor o mayor (en IMC 40–49,9: menor o mayor/muy alta; en IMC ≥50: muy alta). '
  'IMC 30–34,9: farmacoterapia + estilo de vida (primera línea en pacientes de bajo riesgo) si la necesidad es menor; ESG, gastroplastia endoscópica en manga (menor pérdida de peso y durabilidad que la cirugía) si es mayor. '
  'IMC 35–39,9: gastrectomía en manga (buena pérdida de peso y perfil de seguridad) si la necesidad es menor; RYGB (mayor efecto metabólico y durabilidad) si es mayor. '
  'IMC 40–49,9: gastrectomía en manga (considerar solo en el rango de IMC más bajo o como primer tiempo) si la necesidad es menor; si es mayor/muy alta, RYGB (preferido para la mayoría de los pacientes de este rango) o SADI-S (mayor pérdida de peso y efecto metabólico que el RYGB). '
  'IMC ≥50: RYGB (resultados sólidos y duraderos); SADI-S (preferido si el FMI es muy alto, hay enfermedad metabólica grave o se requiere la máxima pérdida de peso); BPD/DS (para pacientes muy seleccionados, cuando se busca la máxima pérdida de peso y es factible el seguimiento nutricional). '
  'Modificadores que aplican a todas las categorías de IMC: edad avanzada o alto riesgo quirúrgico (favorecer procedimientos menos complejos: ESG, SG); baja masa magra (LMI bajo*: optimizar nutrición y masa muscular); factores psicológicos y adherencia (influyen en la elección y en los resultados esperados); preferencias y valores del paciente (decisión compartida esencial); experiencia del cirujano y volumen del centro (mejores resultados en manos expertas). '
  'Potencia terapéutica / pérdida de peso esperada (TBWL): farmacoterapia + estilo de vida 5–8 %; ESG 10–15 %; gastrectomía en manga 20–30 %; RYGB 25–35 %; SADI-S 30–40 %; BPD/DS: valor no legible en la imagen original (por confirmar; no inventarlo). '
  '*FMI = índice de masa grasa (kg/m²); *LMI = índice de masa magra (kg/m²); TBWL = pérdida total de peso corporal; DM2 = diabetes mellitus tipo 2; ERGE = enfermedad por reflujo gastroesofágico.'),
 'en': ('Figure 1.14. Modified Buchwald algorithm 2026',
  'Figure 1.14. Modified Buchwald algorithm 2026: phenotype-based selection of bariatric and metabolic procedures (redrawn figure, unnumbered page after p. 18; clinical content taken from the original figure supplied by the author; the original reference is not verified). '
  'Patient with obesity: comprehensive evaluation (lifestyle, medical, psychological, nutritional). '
  'Severe GERD (LA grade C–D esophagitis) or Barrett\'s esophagus: RYGB preferred, the best option for reflux control and mucosal protection. Hiatal hernia > 2 cm: repair at the time of metabolic surgery regardless of procedure. '
  'No severe GERD or Barrett\'s: proceed to phenotype-based selection. Step 1, BMI category. Step 2, adiposity (FMI*): low/moderate or high (BMI 40–49.9: low/moderate or high/very high; BMI ≥50: high/very high). '
  'Step 3, metabolic burden: low/none, or moderate/high or T2D (BMI ≥50: moderate/high or uncontrolled T2D). Step 4, need for weight loss: lower or higher (BMI 40–49.9: lower or higher/very high; BMI ≥50: very high). '
  'BMI 30–34.9: pharmacotherapy + lifestyle (first line in low-risk patients) if the need is lower; ESG, endoscopic sleeve gastroplasty (lower weight loss and durability than surgery) if higher. '
  'BMI 35–39.9: sleeve gastrectomy (good weight loss and safety profile) if the need is lower; RYGB (greater metabolic effect and durability) if higher. '
  'BMI 40–49.9: sleeve gastrectomy (consider only in the lower BMI range or as a first stage) if the need is lower; if higher/very high, RYGB (preferred for most patients in this range) or SADI-S (greater weight loss and metabolic effect than RYGB). '
  'BMI ≥50: RYGB (robust and durable outcomes); SADI-S (preferred for very high FMI, severe metabolic disease or need for maximum weight loss); BPD/DS (for highly selected patients when maximum weight loss and nutritional follow-up are feasible). '
  'Modifiers apply across all BMI categories: older age or high surgical risk (favor less complex procedures: ESG, SG); low lean mass (low LMI*: optimize nutrition and muscle mass); psychological factors and adherence (affect choice and expected outcomes); patient preference and values (shared decision making essential); surgeon expertise and center volume (outcomes better in experienced hands). '
  'Therapeutic potency / expected weight loss (TBWL): pharmacotherapy + lifestyle 5–8%; ESG 10–15%; sleeve gastrectomy 20–30%; RYGB 25–35%; SADI-S 30–40%; BPD/DS: value not legible in the source image (to be confirmed; do not invent it). '
  '*FMI = Fat Mass Index (kg/m²); *LMI = Lean Mass Index (kg/m²); TBWL = Total Body Weight Loss; T2D = Type 2 Diabetes; GERD = Gastroesophageal Reflux Disease.')}
def sh(n): return n + 1 if isinstance(n, int) and n >= NEW else n
for lang in ('es', 'en'):
    out = []; base = None
    for ln in open(os.path.join(SRC, 'corpus_%s.jsonl' % lang), encoding='utf-8'):
        c = json.loads(ln); c['libro'] = 'v100'; c['id'] = c['id'].replace('-v99-', '-v100-')
        c['pdf_pags'] = [sh(n) for n in c['pdf_pags']]
        out.append(c)
    # el fragmento 1.10 (pdf 44) es el último de la pág. 18: la figura va justo después
    i = max(k for k, c in enumerate(out) if c['seccion'] == '1.10.' and 44 in c['pdf_pags'])
    b = out[i]
    f = dict(b); f['id'] = '%s-v100-figura-1-14' % lang; f['seccion'] = '1.9.'; f['titulo_seccion'] = 'Cómo se elige la técnica' if lang == 'es' else 'How the technique is chosen'
    f['subseccion'] = FIG[lang][0]; f['pdf_pags'] = [NEW, NEW]; f['pags_impresas'] = [18, 18]; f['texto'] = FIG[lang][1]
    out.insert(i + 1, f)
    with open(os.path.join(DST, 'corpus_%s.jsonl' % lang), 'w', encoding='utf-8') as fh:
        for c in out: fh.write(json.dumps(c, ensure_ascii=False) + '\n')
    pg = []
    for ln in open(os.path.join(SRC, 'paginas_%s.jsonl' % lang), encoding='utf-8'):
        p = json.loads(ln)
        if p['pdf_pag'] == NEW - 1: prev = p
        p['pdf_pag'] = sh(p['pdf_pag']); pg.append(p)
    j = next(k for k, p in enumerate(pg) if p['pdf_pag'] == NEW + 1)
    pg.insert(j, dict(prev, pdf_pag=NEW, pag_impresa=None, texto=FIG[lang][1]))
    with open(os.path.join(DST, 'paginas_%s.jsonl' % lang), 'w', encoding='utf-8') as fh:
        for p in pg: fh.write(json.dumps(p, ensure_ascii=False) + '\n')
    print(lang, len(out), 'fragmentos', len(pg), 'páginas')
