# -*- coding: utf-8 -*-
# Esquemas vectoriales propios del Anexo IA (A2). Paleta propia (no copia de fuentes).
import random, math
from reportlab.graphics.shapes import Drawing, Rect, Line, String, Circle, Ellipse, Polygon, PolyLine, Group, Path
from reportlab.lib import colors

C = colors.HexColor
TEAL, AMBER, SLATE, RED, GREEN = C('#1F7A8C'), C('#E09F3E'), C('#2B3A4A'), C('#B83A3A'), C('#3C8D5A')
BG, US, USL, USW = C('#EEF5F6'), C('#101418'), C('#6F7B86'), C('#E6EAEE')
FONT = 'Pag'
LANG = 'es'
TR = {'1. Frontal': '1. Frontal', '2. Perfil': '2. Profile', '3. Extensión': '3. Extension', '4. Boca abierta': '4. Open mouth', '5. Protrusión': '5. Protrusion', '4 cavidades grandes': '4 large chambers', 'A. Membrana tirohioidea': 'A. Thyrohyoid membrane', 'A. Paramediana sagital oblicua': 'A. Paramedian sagittal oblique', 'AD': 'RA', 'AI': 'LA', 'Apical 4 cámaras': 'Apical 4-chamber', 'B. Cuerdas vocales': 'B. Vocal cords', 'B. Transversal interlaminar': 'B. Transverse interlaminar', 'C. Membrana cricotiroidea': 'C. Cricothyroid membrane', 'Clase I': 'Class I', 'Clase II': 'Class II', 'Clase III': 'Class III', 'Clase IV': 'Class IV', 'Consolidación': 'Consolidation', 'DLD: decúbito lateral derecho. Volumen (mL) = 27,0 + 14,6 × área en DLD (cm²) − 1,28 × edad; ≤ 1,5 mL/kg compatible con ayuno.': 'RLD: right lateral decubitus. Volume (mL) = 27.0 + 14.6 × area in RLD (cm²) − 1.28 × age; ≤ 1.5 mL/kg compatible with fasting.', 'DTM < 6 cm': 'TMD < 6 cm', 'Derrame': 'Effusion', 'Dilatación global': 'Global dilation', 'Embolia pulmonar': 'Pulmonary embolism', 'Grado 0': 'Grade 0', 'Grado 1': 'Grade 1', 'Grado 2': 'Grade 2', 'Hipertrofia': 'Hypertrophy', 'Líneas A': 'A-lines', 'Líneas B': 'B-lines', 'Mallampati, apertura': 'Mallampati, opening', 'Medidas en cm: las ingresa el usuario; sin escala la foto no las da.': 'Measurements in cm are entered by the user; without a scale the photo cannot give them.', 'Modo M': 'M-mode', 'Normal': 'Normal', 'Paraesternal eje corto': 'Parasternal short axis', 'Paraesternal eje largo': 'Parasternal long axis', 'Perfil': 'Profile', 'Puntuación por región: 0 líneas A; 1 líneas B separadas; 2 líneas B coalescentes; 3 consolidación (12 regiones; sección 6.5).': 'Score per region: 0 A-lines; 1 separate B-lines; 2 coalescent B-lines; 3 consolidation (12 regions; section 6.5).', 'Subcostal': 'Subcostal', 'Sólidos': 'Solids', 'Transductor convexo 2–5 MHz, sin comprimir. Contar desde el sacro. La profundidad ecográfica puede diferir ≈ 1 cm de la real (sección 6.14).': 'Curvilinear 2–5 MHz transducer, no compression. Count from the sacrum. Ultrasound depth may differ ≈ 1 cm from actual depth (section 6.14).', 'Trombo en VI': 'LV thrombus', 'VD': 'RV', 'VD < VI; paredes finas': 'RV < LV; thin walls', 'VD más pequeño que VI': 'RV smaller than LV', 'VD ≥ VI; TAPSE < 17 mm': 'RV ≥ LV; TAPSE < 17 mm', 'VD/VI > 1; McConnell': 'RV/LV > 1; McConnell', 'VI': 'LV', 'VI circular, engrosamiento': 'Round LV, thickening', 'VI en «D»: sobrecarga del VD': '«D»-shaped LV: RV overload', 'VI/VD: ventrículos izquierdo y derecho; AI/AD: aurículas. Esquema sin escala.': 'LV/RV: left and right ventricles; LA/RA: atria. Not to scale.', 'Verde: bajo riesgo aislado. Rojo: riesgo; interpretar junto con cuello, SAOS e IMC (sección 3.8).': 'Green: low isolated risk. Red: risk; interpret with neck, OSA and BMI (section 3.8).', 'Verde: patrón normal.  Rojo (línea discontinua): patrón patológico que el analizador debe buscar.': 'Green: normal pattern.  Red (dashed line): pathological pattern the analyzer must look for.', 'Vista apical de cuatro cámaras. VI/VD: ventrículos; AI/AD: aurículas. Esquema sin escala; los umbrales están en la tabla A2.6.': 'Apical four-chamber view. LV/RV: ventricles; LA/RA: atria. Not to scale; thresholds are in table A2.6.', 'anecoico sobre diafragma': 'anechoic above diaphragm', 'apertura ≥ 3 cm': 'opening ≥ 3 cm', 'atelectasia (3)': 'atelectasis (3)', 'base de la úvula': 'base of uvula', 'broncograma': 'bronchogram', 'complejo anterior': 'anterior complex', 'complejo posterior': 'posterior complex', 'contenido hiperecoico': 'hyperechoic content', 'contracción global baja': 'low global contraction', 'cricoides': 'cricoid', 'cuello, barba': 'neck, beard', 'cuerdas (triángulo)': 'cords (triangle)', 'código barras': 'barcode', 'derrame: espacio anecoico posterior': 'effusion: posterior anechoic space', 'derrame; vena cava pletórica': 'effusion; plethoric vena cava', 'diafragma / hígado': 'diaphragm / liver', 'distancia piel-cuerdas': 'skin-to-cord distance', 'distancia piel-epiglotis': 'skin-to-epiglottis distance', 'distancia tiromentoniana': 'thyromental distance', 'epiglotis': 'epiglottis', 'espacio preepiglótico': 'pre-epiglottic space', 'espinosa': 'spinous', 'grados, DEM': 'degrees, SMD', 'hígado': 'liver', 'lámina': 'lamina', 'línea aire-mucosa (reverberación)': 'air-mucosa line (reverberation)', 'líquido': 'fluid', 'líquido claro': 'clear fluid', 'líquido en supino y DLD': 'fluid supine and RLD', 'líquido solo en DLD': 'fluid only in RLD', 'masa apical': 'apical mass', 'medir en diástole': 'measure in diastole', 'membrana': 'membrane', 'mentón, DTM': 'chin, TMD', 'mordida labio': 'lip bite', 'normal (0)': 'normal (0)', 'normal ≥ 35°': 'normal ≥ 35°', 'orilla de mar': 'seashore', 'orilla vs código de barras': 'seashore vs barcode', 'pared libre hipocinética': 'hypokinetic free wall', 'paredes VI gruesas': 'thick LV walls', 'pericardio sin líquido': 'no pericardial fluid', 'plano parasagital': 'parasagittal plane', 'profundidad': 'depth', 'páncreas / aorta (referencia)': 'pancreas / aorta (reference)', 'solo paladar duro': 'hard palate only', 'tiroides': 'thyroid', 'vacío en ambas posiciones': 'empty in both positions', 'valva mitral cerca del septo': 'mitral leaflet near septum', '«dientes de sierra» y ventana interlaminar': '«sawtooth» and interlaminar window', '«murciélago»: línea media confirmada': '«bat sign»: midline confirmed', '«ojo de buey»': "«bull's eye»", 'Ámbar: estructura o distancia que se mide. Las distancias mayores indican más tejido blando y más riesgo (sin un umbral único).': 'Amber: structure or distance measured. Larger distances mean more soft tissue and more risk (no single threshold).', 'ápex acinético': 'akinetic apex', 'úvula visible': 'uvula visible', 'úvula y pilares': 'uvula and pillars', '≥ 3: pérdida (1–2)': '≥ 3: loss (1–2)', 'vacío': 'empty', 'líquido claro ': 'clear fluid', 'AR-GLP-1': 'GLP-1 RA'}

def txt(d, x, y, s, size=7.5, col=SLATE, anchor='middle', font=FONT):
    if LANG == 'en': s = TR.get(s, s)
    d.add(String(x, y, s, fontName=font, fontSize=size, fillColor=col, textAnchor=anchor))

def panel(d, x, y, w, h, title, sub=None, tcol=TEAL):
    d.add(Rect(x, y, w, h, fillColor=US, strokeColor=None))
    txt(d, x + w/2, y + h + 4, title, 8, tcol, font='PagB')
    if sub: txt(d, x + w/2, y - 10, sub, 7, SLATE)

def arrow(d, x1, y1, x2, y2, col=AMBER, w=1.2, both=True):
    d.add(Line(x1, y1, x2, y2, strokeColor=col, strokeWidth=w))
    def head(xa, ya, xb, yb):
        a = math.atan2(yb - ya, xb - xa); L = 4.5
        d.add(Polygon([xb, yb, xb - L*math.cos(a - .45), yb - L*math.sin(a - .45), xb - L*math.cos(a + .45), yb - L*math.sin(a + .45)], fillColor=col, strokeColor=None))
    head(x1, y1, x2, y2)
    if both: head(x2, y2, x1, y1)

def speckle(d, x, y, w, h, n, col=USL, r=(0.4, 1.0), seed=1, clip=None):
    rnd = random.Random(seed)
    for _ in range(n):
        px, py = x + rnd.random()*w, y + rnd.random()*h
        if clip and not clip(px, py): continue
        d.add(Circle(px, py, rnd.uniform(*r), fillColor=col, strokeColor=None))

# ---------------------------------------------------------------- Mallampati
def mallampati(W):
    H = 150; d = Drawing(W, H)
    pw = 74; gap = 8; x0 = 4
    labels = ['Clase I', 'Clase II', 'Clase III', 'Clase IV']
    subs = ['úvula y pilares', 'úvula visible', 'base de la úvula', 'solo paladar duro']
    for i in range(4):
        x = x0 + i*(pw + gap); y = 32; h = 92
        d.add(Rect(x, y, pw, h, fillColor=BG, strokeColor=None))
        cx, cy = x + pw/2, y + h/2
        d.add(Ellipse(cx, cy, 30, 38, fillColor=C('#F3C9B8'), strokeColor=C('#C9877A'), strokeWidth=1.2))
        d.add(Ellipse(cx, cy, 24, 31, fillColor=C('#5A1E22'), strokeColor=None))
        # paladar duro / blando
        d.add(Path(fillColor=C('#E8A5A0'), strokeColor=None))
        p = Path(fillColor=C('#E8A5A0'), strokeColor=None)
        p.moveTo(cx - 24, cy + 6); p.curveTo(cx - 18, cy + 34, cx + 18, cy + 34, cx + 24, cy + 6); p.curveTo(cx + 12, cy + 18, cx - 12, cy + 18, cx - 24, cy + 6); p.closePath(); d.add(p)
        # pilares y uvula (se ocultan por la lengua segun la clase)
        d.add(Line(cx - 13, cy + 12, cx - 15, cy - 14, strokeColor=C('#E8A5A0'), strokeWidth=2.2))
        d.add(Line(cx + 13, cy + 12, cx + 15, cy - 14, strokeColor=C('#E8A5A0'), strokeWidth=2.2))
        d.add(Ellipse(cx, cy + 3, 3.2, 8, fillColor=C('#E8A5A0'), strokeColor=None))
        # lengua: tapa mas cuanto mayor la clase
        top = [-14, -2, 8, 22][i]
        t = Path(fillColor=C('#D9726B'), strokeColor=C('#B4544E'), strokeWidth=.6)
        t.moveTo(cx - 24, cy - 31); t.lineTo(cx - 24, cy + top - 8); t.curveTo(cx - 16, cy + top + 4, cx + 16, cy + top + 4, cx + 24, cy + top - 8); t.lineTo(cx + 24, cy - 31); t.closePath(); d.add(t)
        col = GREEN if i < 2 else RED
        txt(d, cx, y + h + 6, labels[i], 8.5, col, font='PagB')
        txt(d, cx, y - 11, subs[i], 7, SLATE)
    # perfil con distancia tiromentoniana
    x = x0 + 4*(pw + gap) + 4; w = W - x - 4; y = 32; h = 92
    d.add(Rect(x, y, w, h, fillColor=BG, strokeColor=None))
    p = Path(fillColor=C('#F3C9B8'), strokeColor=C('#C9877A'), strokeWidth=1)
    bx = x + 18
    p.moveTo(bx, y + 4); p.lineTo(bx + 8, y + 40); p.curveTo(bx + 30, y + 44, bx + 52, y + 46, bx + 62, y + 56)
    p.lineTo(bx + 60, y + 64); p.lineTo(bx + 54, y + 66); p.curveTo(bx + 50, y + 80, bx + 30, y + 90, bx + 10, y + 88); p.lineTo(bx - 10, y + 88); p.lineTo(bx - 10, y + 4); p.closePath(); d.add(p)
    # mentón y tiroides
    d.add(Circle(bx + 60, y + 57, 1.8, fillColor=SLATE, strokeColor=None))
    d.add(Circle(bx + 12, y + 41, 1.8, fillColor=SLATE, strokeColor=None))
    arrow(d, bx + 14, y + 39, bx + 58, y + 55)
    txt(d, bx + 50, y + 30, 'DTM < 6 cm', 7.5, RED, font='PagB')
    txt(d, x + w/2, y + h + 6, 'Perfil', 8.5, TEAL, font='PagB')
    txt(d, x + w/2, y - 11, 'distancia tiromentoniana', 7, SLATE)
    txt(d, W/2, 4, 'Verde: bajo riesgo aislado. Rojo: riesgo; interpretar junto con cuello, SAOS e IMC (sección 3.8).', 7, SLATE)
    return d

# ---------------------------------------------------------------- Ecografía de vía aérea
def airway_us(W):
    H = 170; d = Drawing(W, H)
    pw = (W - 16) / 3; y = 26; h = 120
    # A: transversal tirohioidea
    x = 0; panel(d, x, y, pw, h, 'A. Membrana tirohioidea', 'distancia piel-epiglotis')
    d.add(Line(x, y + h - 6, x + pw, y + h - 6, strokeColor=USW, strokeWidth=1.2))
    speckle(d, x, y + 10, pw, h - 20, 160, seed=2)
    p = Path(fillColor=C('#2C343C'), strokeColor=USW, strokeWidth=1.3)
    cx = x + pw/2; ey = y + 52
    p.moveTo(cx - 48, ey); p.curveTo(cx - 25, ey + 22, cx + 25, ey + 22, cx + 48, ey); p.curveTo(cx + 25, ey + 12, cx - 25, ey + 12, cx - 48, ey); p.closePath(); d.add(p)
    txt(d, cx, ey + 26, 'espacio preepiglótico', 6.5, USW)
    txt(d, cx, ey - 12, 'epiglotis', 6.5, AMBER)
    arrow(d, cx + 40, y + h - 6, cx + 40, ey + 14)
    # B: cuerdas vocales
    x = pw + 8; panel(d, x, y, pw, h, 'B. Cuerdas vocales', 'distancia piel-cuerdas')
    d.add(Line(x, y + h - 6, x + pw, y + h - 6, strokeColor=USW, strokeWidth=1.2))
    speckle(d, x, y + 10, pw, h - 20, 160, seed=3)
    cx = x + pw/2; ty = y + 40
    d.add(PolyLine([cx - 40, ty + 50, cx, ty + 62, cx + 40, ty + 50], strokeColor=USW, strokeWidth=2.2))
    d.add(Polygon([cx, ty + 56, cx - 22, ty + 10, cx + 22, ty + 10], fillColor=C('#06080A'), strokeColor=None))
    d.add(Line(cx, ty + 56, cx - 22, ty + 10, strokeColor=AMBER, strokeWidth=1.6))
    d.add(Line(cx, ty + 56, cx + 22, ty + 10, strokeColor=AMBER, strokeWidth=1.6))
    txt(d, cx, ty + 2, 'cuerdas (triángulo)', 6.5, AMBER)
    txt(d, cx + 48, ty + 56, 'tiroides', 6.5, USW, anchor='start' if False else 'middle')
    arrow(d, cx, y + h - 6, cx, ty + 63)
    # C: parasagital cricotiroidea
    x = 2*(pw + 8); panel(d, x, y, pw, h, 'C. Membrana cricotiroidea', 'plano parasagital')
    d.add(Line(x, y + h - 6, x + pw, y + h - 6, strokeColor=USW, strokeWidth=1.2))
    speckle(d, x, y + 10, pw, h - 20, 140, seed=4)
    by = y + 62
    d.add(Ellipse(x + 30, by, 18, 9, fillColor=C('#2C343C'), strokeColor=USW, strokeWidth=1.2)); txt(d, x + 30, by + 14, 'tiroides', 6.5, USW)
    d.add(Ellipse(x + 82, by, 10, 7, fillColor=C('#2C343C'), strokeColor=USW, strokeWidth=1.2)); txt(d, x + 82, by + 13, 'cricoides', 6.5, USW)
    for k in range(3): d.add(Ellipse(x + 105 + k*14, by - 1, 5.5, 4.5, fillColor=C('#2C343C'), strokeColor=USW, strokeWidth=1))
    d.add(Line(x + 48, by - 6, x + 72, by - 6, strokeColor=AMBER, strokeWidth=2.4))
    txt(d, x + 60, by - 18, 'membrana', 6.5, AMBER)
    d.add(Line(x + 10, by - 9, x + pw - 6, by - 9, strokeColor=USW, strokeWidth=1.4))
    txt(d, x + pw/2, by - 34, 'línea aire-mucosa (reverberación)', 6.5, USW)
    for k in range(3): d.add(Line(x + 14, by - 22 - k*12, x + pw - 10, by - 22 - k*12, strokeColor=USL, strokeWidth=.6))
    txt(d, W/2, 4, 'Ámbar: estructura o distancia que se mide. Las distancias mayores indican más tejido blando y más riesgo (sin un umbral único).', 7, SLATE)
    return d

# ---------------------------------------------------------------- Antro gástrico
def antro(W):
    H = 160; d = Drawing(W, H)
    pw = (W - 24) / 4; y = 28; h = 110
    specs = [('Grado 0', 'vacío en ambas posiciones', 0, GREEN), ('Grado 1', 'líquido solo en DLD', 1, GREEN),
             ('Grado 2', 'líquido en supino y DLD', 2, RED), ('Sólidos', 'contenido hiperecoico', 3, RED)]
    for i, (t, s, g, col) in enumerate(specs):
        x = i*(pw + 8); panel(d, x, y, pw, h, t, s, col)
        speckle(d, x, y, pw, h, 120, seed=10 + i)
        liv = Polygon([x, y + h, x + pw*0.75, y + h, x, y + h - 42], fillColor=C('#4A5560'), strokeColor=None); d.add(liv)
        txt(d, x + 14, y + h - 12, 'hígado', 6.5, USW, anchor='start')
        cx, cy = x + pw/2 + 4, y + 50
        r = [10, 17, 25, 25][g]
        d.add(Circle(cx, cy, r + 5, fillColor=C('#8D98A3'), strokeColor=None))
        d.add(Circle(cx, cy, r + 3, fillColor=C('#2C343C'), strokeColor=None))
        d.add(Circle(cx, cy, r + 1.6, fillColor=C('#B9C2CA'), strokeColor=None))
        if g == 0:
            d.add(Circle(cx, cy, r, fillColor=C('#3A444E'), strokeColor=None)); txt(d, cx, cy - 2.5, '«ojo de buey»', 5.8, USW)
        elif g in (1, 2):
            d.add(Circle(cx, cy, r, fillColor=C('#050607'), strokeColor=None)); txt(d, cx, cy - 2.5, 'líquido claro', 6, USW)
        else:
            d.add(Circle(cx, cy, r, fillColor=C('#6E7983'), strokeColor=None))
            speckle(d, cx - r, cy - r, 2*r, 2*r, 90, col=USW, r=(.4, 1.2), seed=40, clip=lambda px, py, cx=cx, cy=cy, r=r: (px - cx)**2 + (py - cy)**2 < (r - 1)**2)
        d.add(Rect(x + 6, y + 4, pw - 12, 7, fillColor=C('#5C2B2B') if g >= 2 else C('#24453A'), strokeColor=None))
        txt(d, x + pw/2, y + 5.6, 'páncreas / aorta (referencia)', 5.6, USW)
    txt(d, W/2, 4, 'DLD: decúbito lateral derecho. Volumen (mL) = 27,0 + 14,6 × área en DLD (cm²) − 1,28 × edad; ≤ 1,5 mL/kg compatible con ayuno.', 7, SLATE)
    return d

# ---------------------------------------------------------------- Pulmón
def pulmon(W):
    H = 175; d = Drawing(W, H)
    pw = (W - 32) / 5; y = 32; h = 112
    def ribs(x):
        for rx in (x + 8, x + pw - 22):
            d.add(Ellipse(rx + 7, y + h - 16, 9, 5, fillColor=USW, strokeColor=None))
            d.add(Rect(rx, y, 14, h - 18, fillColor=C('#050607'), strokeColor=None))
        d.add(Line(x + 22, y + h - 24, x + pw - 22, y + h - 24, strokeColor=USW, strokeWidth=2))
    titles = [('Líneas A', 'normal (0)', GREEN), ('Líneas B', '≥ 3: pérdida (1–2)', AMBER), ('Consolidación', 'atelectasia (3)', RED), ('Derrame', 'anecoico sobre diafragma', RED), ('Modo M', 'orilla vs código de barras', TEAL)]
    for i, (t, s, col) in enumerate(titles):
        x = i*(pw + 8); panel(d, x, y, pw, h, t, s, col)
        if i < 4: speckle(d, x, y, pw, h - 24, 70, seed=20 + i)
        if i == 0:
            ribs(x)
            for k in range(1, 4): d.add(Line(x + 22, y + h - 24 - 24*k, x + pw - 22, y + h - 24 - 24*k, strokeColor=C('#9AA5AF'), strokeWidth=1.3 - .25*k))
        elif i == 1:
            ribs(x)
            for bx in (x + pw*0.4, x + pw*0.55, x + pw*0.68):
                d.add(Polygon([bx - 1.5, y + h - 24, bx + 1.5, y + h - 24, bx + 3, y, bx - 3, y], fillColor=C('#CFD6DC'), strokeColor=None))
        elif i == 2:
            ribs(x)
            p = Path(fillColor=C('#5F6A74'), strokeColor=None)
            p.moveTo(x + 22, y + h - 26); p.lineTo(x + pw - 22, y + h - 26); p.curveTo(x + pw - 20, y + 40, x + pw/2 + 10, y + 20, x + 22, y + 30); p.closePath(); d.add(p)
            speckle(d, x + 22, y + 26, pw - 44, h - 52, 60, col=USW, r=(.5, 1.1), seed=33)
            for k in range(3): d.add(Line(x + 34 + 8*k, y + 70 - 6*k, x + 44 + 8*k, y + 78 - 6*k, strokeColor=USW, strokeWidth=1.6))
            txt(d, x + pw/2, y + 14, 'broncograma', 6, USW)
        elif i == 3:
            d.add(Line(x + 6, y + h - 14, x + pw - 6, y + h - 14, strokeColor=USW, strokeWidth=1.2))
            p = Path(fillColor=C('#050607'), strokeColor=None)
            p.moveTo(x + 6, y + h - 20); p.lineTo(x + pw - 6, y + h - 20); p.lineTo(x + pw - 6, y + 46); p.curveTo(x + pw*0.6, y + 34, x + pw*0.3, y + 34, x + 6, y + 46); p.closePath(); d.add(p)
            d.add(Path(strokeColor=None))
            dia = Path(fillColor=None, strokeColor=USW, strokeWidth=2.4)
            dia.moveTo(x + 6, y + 44); dia.curveTo(x + pw*0.3, y + 32, x + pw*0.6, y + 32, x + pw - 6, y + 44); d.add(dia)
            txt(d, x + pw/2, y + 20, 'diafragma / hígado', 6, USW)
            p2 = Polygon([x + pw - 30, y + 88, x + pw - 12, y + 92, x + pw - 16, y + 70], fillColor=C('#5F6A74'), strokeColor=None); d.add(p2)
            txt(d, x + pw/2 - 6, y + 70, 'líquido', 6.5, USW)
        else:
            mid = y + h/2 + 6
            d.add(Rect(x + 4, mid + 2, pw/2 - 6, 46, fillColor=C('#1E252B'), strokeColor=None))
            for k in range(8): d.add(Line(x + 4, mid + 6 + 5*k, x + pw/2 - 2, mid + 6 + 5*k, strokeColor=C('#9AA5AF'), strokeWidth=.6))
            speckle(d, x + 4, mid - 52, pw/2 - 6, 50, 140, col=C('#9AA5AF'), seed=50)
            txt(d, x + pw/4, mid - 60, 'orilla de mar', 6.2, GREEN)
            x2 = x + pw/2 + 2
            for k in range(20): d.add(Line(x2, mid + 48 - 5*k, x2 + pw/2 - 6, mid + 48 - 5*k, strokeColor=C('#9AA5AF'), strokeWidth=.6))
            txt(d, x2 + pw/4 - 2, mid - 60, 'código barras', 6.2, RED)
            d.add(Line(x + 4, mid, x + pw - 4, mid, strokeColor=USW, strokeWidth=1.5))
    txt(d, W/2, 4, 'Puntuación por región: 0 líneas A; 1 líneas B separadas; 2 líneas B coalescentes; 3 consolidación (12 regiones; sección 6.5).', 7, SLATE)
    return d

# ---------------------------------------------------------------- FoCUS
def focus(W):
    H = 205; d = Drawing(W, H)
    pw = (W - 24) / 4; y = 50; h = 120
    def ch(cx, cy, rx, ry, lab, col=C('#050607')):
        d.add(Ellipse(cx, cy, rx, ry, fillColor=col, strokeColor=USW, strokeWidth=1.4)); txt(d, cx, cy - 2.5, lab, 6.5, USW)
    views = [('Paraesternal eje largo', 'derrame: espacio anecoico posterior'), ('Paraesternal eje corto', 'VI en «D»: sobrecarga del VD'),
             ('Apical 4 cámaras', 'VD ≥ VI; TAPSE < 17 mm'), ('Subcostal', 'derrame; vena cava pletórica')]
    for i, (t, s) in enumerate(views):
        x = i*(pw + 8); panel(d, x, y, pw, h, t, None)
        speckle(d, x, y, pw, h, 90, seed=60 + i)
        d.add(Polygon([x + pw/2, y + h, x + 2, y + 18, x + pw - 2, y + 18], fillColor=None, strokeColor=C('#39424B'), strokeWidth=.8))
        cx = x + pw/2
        if i == 0:
            ch(cx - 6, y + 70, 30, 12, 'VI'); ch(cx - 2, y + 96, 26, 7, 'VD'); ch(cx + 28, y + 52, 12, 9, 'AI')
            d.add(Ellipse(cx - 4, y + 54, 40, 5, fillColor=None, strokeColor=RED, strokeWidth=1.2, strokeDashArray=[2, 2]))
        elif i == 1:
            ch(cx, y + 62, 22, 22, 'VI'); d.add(Ellipse(cx, y + 95, 26, 9, fillColor=C('#050607'), strokeColor=USW, strokeWidth=1.4)); txt(d, cx, y + 92, 'VD', 6.5, USW)
        elif i == 2:
            ch(cx - 13, y + 78, 11, 22, 'VI'); ch(cx + 13, y + 78, 11, 22, 'VD'); ch(cx - 13, y + 40, 10, 12, 'AI'); ch(cx + 13, y + 40, 10, 12, 'AD')
            d.add(Line(cx + 24, y + 58, cx + 24, y + 70, strokeColor=AMBER, strokeWidth=2)); txt(d, cx + 30, y + 52, 'TAPSE', 6, AMBER, anchor='start')
        else:
            d.add(Rect(x + 4, y + 92, pw - 8, 18, fillColor=C('#4A5560'), strokeColor=None)); txt(d, cx, y + 98, 'hígado', 6.5, USW)
            ch(cx - 10, y + 66, 18, 13, 'VD'); ch(cx + 16, y + 52, 14, 10, 'VI')
            d.add(Ellipse(cx - 2, y + 60, 36, 26, fillColor=None, strokeColor=RED, strokeWidth=1.2, strokeDashArray=[2, 2]))
        txt(d, cx, y - 10, s, 6.6, RED)
        txt(d, cx, y - 20, ['valva mitral cerca del septo', 'VI circular, engrosamiento', 'VD más pequeño que VI', 'pericardio sin líquido'][i], 6.6, GREEN)
    txt(d, 8, y - 34, 'Verde: patrón normal.  Rojo (línea discontinua): patrón patológico que el analizador debe buscar.', 7, SLATE, anchor='start')
    txt(d, W/2, 4, 'VI/VD: ventrículos izquierdo y derecho; AI/AD: aurículas. Esquema sin escala.', 7, SLATE)
    return d

# ---------------------------------------------------------------- Neuroeje
def neuroeje(W):
    H = 170; d = Drawing(W, H)
    pw = (W - 10) / 2; y = 28; h = 118
    x = 0; panel(d, x, y, pw, h, 'A. Paramediana sagital oblicua', '«dientes de sierra» y ventana interlaminar')
    speckle(d, x, y, pw, h, 150, seed=70)
    ly = y + 62
    for k in range(4):
        lx = x + 12 + k*50
        d.add(Polygon([lx, ly, lx + 34, ly + 12, lx + 34, ly + 6, lx, ly - 4], fillColor=USW, strokeColor=None))
        d.add(Rect(lx + 2, y + 6, 30, ly - y - 10, fillColor=C('#050607'), strokeColor=None))
        if k < 3:
            d.add(Line(lx + 38, ly + 2, lx + 48, ly + 2, strokeColor=AMBER, strokeWidth=2))
            d.add(Line(lx + 38, ly - 26, lx + 48, ly - 26, strokeColor=C('#9AA5AF'), strokeWidth=2))
    txt(d, x + 70, ly + 22, 'lámina', 6.5, USW)
    txt(d, x + 140, ly + 8, 'complejo posterior', 6.2, AMBER)
    txt(d, x + 140, ly - 36, 'complejo anterior', 6.2, C('#C7CED4'))
    arrow(d, x + pw - 14, y + h - 2, x + pw - 14, ly + 3)
    txt(d, x + pw - 18, y + h - 22, 'profundidad', 6.2, AMBER, anchor='end')
    x = pw + 10; panel(d, x, y, pw, h, 'B. Transversal interlaminar', '«murciélago»: línea media confirmada')
    speckle(d, x, y, pw, h, 150, seed=71)
    cx = x + pw/2; by = y + 58
    for s in (-1, 1):
        d.add(Polygon([cx + s*8, by + 22, cx + s*44, by + 4, cx + s*62, by + 14, cx + s*30, by + 30], fillColor=USW, strokeColor=None))
        d.add(Rect(cx + s*44 - (12 if s > 0 else 12), y + 6, 24, by - y - 6, fillColor=C('#050607'), strokeColor=None))
    d.add(Line(cx, y + h - 6, cx, by + 34, strokeColor=USW, strokeWidth=2.2)); txt(d, cx + 4, y + h - 16, 'espinosa', 6.2, USW, anchor='start')
    d.add(Line(cx - 14, by + 6, cx + 14, by + 6, strokeColor=AMBER, strokeWidth=2)); txt(d, cx, by - 4, 'complejo posterior', 6.2, AMBER)
    d.add(Line(cx - 14, by - 22, cx + 14, by - 22, strokeColor=C('#9AA5AF'), strokeWidth=2)); txt(d, cx, by - 32, 'complejo anterior', 6.2, C('#C7CED4'))
    txt(d, W/2, 4, 'Transductor convexo 2–5 MHz, sin comprimir. Contar desde el sacro. La profundidad ecográfica puede diferir ≈ 1 cm de la real (sección 6.14).', 7, SLATE)
    return d

# ---------------------------------------------------------------- POCUS cardiaco patológico (apical 4 cámaras)
def focus_pat(W):
    H = 190; d = Drawing(W, H)
    n = 5; pw = (W - 8*(n-1)) / n; y = 40; h = 122
    specs = [('Normal', GREEN, 'VD < VI; paredes finas'), ('Embolia pulmonar', RED, 'VD/VI > 1; McConnell'),
             ('Hipertrofia', RED, 'paredes VI gruesas'), ('Dilatación global', RED, '4 cavidades grandes'),
             ('Trombo en VI', RED, 'masa apical')]
    for i, (t, col, sub) in enumerate(specs):
        x = i*(pw + 8); panel(d, x, y, pw, h, t, sub, col)
        speckle(d, x, y, pw, h, 70, seed=80 + i)
        cx = x + pw/2; base = y + 52
        # parametros (VI izq de la imagen? convención: VD a la izquierda del panel en apical)
        lv = dict(rx=11, ry=24, wall=2.0); rv = dict(rx=8, ry=17); la = 9; ra = 9
        if i == 1: lv.update(rx=8, ry=20); rv.update(rx=15, ry=26); ra = 12
        if i == 2: lv.update(rx=7, ry=20, wall=6.0); la = 12
        if i == 3: lv.update(rx=15, ry=30, wall=1.4); rv.update(rx=12, ry=24); la = 13; ra = 12
        if i == 4: lv.update(rx=13, ry=27)
        lvx = cx + 2 + lv['rx']; rvx = cx - 2 - rv['rx']
        d.add(Ellipse(lvx, base + lv['ry'], lv['rx'] + lv['wall'], lv['ry'] + lv['wall'], fillColor=C('#8D98A3'), strokeColor=None))
        d.add(Ellipse(lvx, base + lv['ry'], lv['rx'], lv['ry'], fillColor=C('#050607'), strokeColor=None))
        d.add(Ellipse(rvx, base + rv['ry'], rv['rx'] + 1.6, rv['ry'] + 1.6, fillColor=C('#8D98A3'), strokeColor=None))
        d.add(Ellipse(rvx, base + rv['ry'], rv['rx'], rv['ry'], fillColor=C('#050607'), strokeColor=None))
        d.add(Ellipse(lvx, base - la - 2, la, la, fillColor=C('#050607'), strokeColor=C('#8D98A3'), strokeWidth=1.3))
        d.add(Ellipse(rvx, base - ra - 2, ra, ra, fillColor=C('#050607'), strokeColor=C('#8D98A3'), strokeWidth=1.3))
        txt(d, lvx, base + lv['ry'] - 3, 'VI', 6.2, USW); txt(d, rvx, base + rv['ry'] - 3, 'VD', 6.2, USW)
        txt(d, lvx, base - la - 4, 'AI', 5.6, USW); txt(d, rvx, base - ra - 4, 'AD', 5.6, USW)
        if i == 1:
            arrow(d, rvx - rv['rx'] - 9, base + 10, rvx - rv['rx'] - 2, base + 14, col=AMBER, both=False)
            arrow(d, rvx - rv['rx'] - 9, base + 24, rvx - rv['rx'] - 2, base + 26, col=AMBER, both=False)
            txt(d, cx, y + 6, 'pared libre hipocinética', 5.8, AMBER)
        if i == 4:
            d.add(Ellipse(lvx, base + 2*lv['ry'] - 6, 6, 5, fillColor=C('#C9D0D6'), strokeColor=None))
            arrow(d, lvx + 16, base + 2*lv['ry'] + 6, lvx + 6, base + 2*lv['ry'] - 3, col=AMBER, both=False)
            txt(d, cx, y + 6, 'ápex acinético', 5.8, AMBER)
        if i == 2: txt(d, cx, y + 6, 'medir en diástole', 5.8, AMBER)
        if i == 3: txt(d, cx, y + 6, 'contracción global baja', 5.8, AMBER)
    txt(d, W/2, 4, 'Vista apical de cuatro cámaras. VI/VD: ventrículos; AI/AD: aurículas. Esquema sin escala; los umbrales están en la tabla A2.6.', 7, SLATE)
    return d

# ---------------------------------------------------------------- Protocolo de fotos de via aerea
def fotos_via_aerea(W):
    H = 150; d = Drawing(W, H)
    n = 5; gap = 6; pw = (W - 8 - gap*(n-1))/n; y = 30; h = 96
    SK, SKL, MO = C('#F3C9B8'), C('#C9877A'), C('#5A1E22')
    titles = ['1. Frontal', '2. Perfil', '3. Extensión', '4. Boca abierta', '5. Protrusión']
    subs = ['cuello, barba', 'mentón, DTM', 'grados, DEM', 'Mallampati, apertura', 'mordida labio']
    for i in range(n):
        x = 4 + i*(pw + gap); cx = x + pw/2
        d.add(Rect(x, y, pw, h, fillColor=BG, strokeColor=None))
        txt(d, cx, y + h + 6, titles[i], 8, TEAL, font='PagB')
        txt(d, cx, y - 11, subs[i], 7, SLATE)
        if i == 0:
            d.add(Rect(cx - 10, y + 8, 20, 26, fillColor=SK, strokeColor=SKL, strokeWidth=.8))
            d.add(Ellipse(cx, y + 56, 20, 25, fillColor=SK, strokeColor=SKL, strokeWidth=1))
            d.add(Circle(cx - 7, y + 62, 1.6, fillColor=SLATE, strokeColor=None)); d.add(Circle(cx + 7, y + 62, 1.6, fillColor=SLATE, strokeColor=None))
            d.add(Line(cx - 6, y + 45, cx + 6, y + 45, strokeColor=MO, strokeWidth=1.2))
            arrow(d, cx - 14, y + 20, cx + 14, y + 20, col=AMBER, w=1)
        elif i in (1, 2):
            g = Group()
            pth = Path(fillColor=SK, strokeColor=SKL, strokeWidth=1)
            bx, by = cx - 16, y + 6
            pth.moveTo(bx, by); pth.lineTo(bx + 4, by + 34); pth.curveTo(bx + 18, by + 38, bx + 28, by + 40, bx + 34, by + 48)
            pth.lineTo(bx + 32, by + 56); pth.lineTo(bx + 30, by + 58); pth.curveTo(bx + 28, by + 74, bx + 14, by + 82, bx - 2, by + 80)
            pth.lineTo(bx - 12, by + 70); pth.lineTo(bx - 10, by); pth.closePath(); g.add(pth)
            g.add(Circle(bx + 33, by + 49, 1.6, fillColor=SLATE, strokeColor=None)); g.add(Circle(bx + 6, by + 35, 1.6, fillColor=SLATE, strokeColor=None))
            g.add(Line(bx + 7, by + 35, bx + 32, by + 49, strokeColor=AMBER, strokeWidth=1.1))
            if i == 2:
                g.transform = (math.cos(.35), math.sin(.35), -math.sin(.35), math.cos(.35), bx + 4 - (bx + 4)*math.cos(.35) + (by + 34)*math.sin(.35), by + 34 - (bx + 4)*math.sin(.35) - (by + 34)*math.cos(.35))
                txt(d, cx + 18, y + 84, 'normal ≥ 35°', 7, AMBER, font='PagB')
            d.add(g)
        elif i == 3:
            d.add(Ellipse(cx, y + 50, 22, 32, fillColor=SK, strokeColor=SKL, strokeWidth=1))
            d.add(Ellipse(cx, y + 46, 12, 16, fillColor=MO, strokeColor=None))
            d.add(Ellipse(cx, y + 50, 2.4, 6, fillColor=C('#E8A5A0'), strokeColor=None))
            t = Path(fillColor=C('#D9726B'), strokeColor=None)
            t.moveTo(cx - 10, y + 36); t.curveTo(cx - 8, y + 24, cx + 8, y + 24, cx + 10, y + 36); t.closePath(); d.add(t)
            arrow(d, cx + 16, y + 31, cx + 16, y + 61, col=AMBER, w=1)
            txt(d, cx, y + 7, 'apertura ≥ 3 cm', 7, AMBER, font='PagB')
        else:
            pth = Path(fillColor=SK, strokeColor=SKL, strokeWidth=1)
            bx, by = cx - 16, y + 6
            pth.moveTo(bx, by); pth.lineTo(bx + 4, by + 34); pth.curveTo(bx + 18, by + 38, bx + 30, by + 40, bx + 36, by + 48)
            pth.lineTo(bx + 34, by + 54); pth.lineTo(bx + 30, by + 58); pth.curveTo(bx + 28, by + 74, bx + 14, by + 82, bx - 2, by + 80)
            pth.lineTo(bx - 12, by + 70); pth.lineTo(bx - 10, by); pth.closePath(); d.add(pth)
            d.add(Rect(bx + 30, by + 53, 4, 4, fillColor=colors.white, strokeColor=SKL, strokeWidth=.4))
            d.add(Rect(bx + 31, by + 57, 4, 4, fillColor=colors.white, strokeColor=SKL, strokeWidth=.4))
            arrow(d, bx + 22, by + 50, bx + 34, by + 54, col=GREEN, w=1, both=False)
    txt(d, W/2, 4, 'Medidas en cm: las ingresa el usuario; sin escala la foto no las da.', 7, SLATE)
    return d

# ---------------------------------------------------------------- Radiografía de tórax (A2.8)
TR.update({'Edema pulmonar': 'Pulmonary edema', 'Atelectasia (LII)': 'Atelectasis (LLL)', 'Consolidación (LSD)': 'Consolidation (RUL)',
  'Bilateral y perihiliar; corazón grande;': 'Bilateral and perihilar; large heart;', 'líneas de Kerley; derrames pequeños': 'Kerley lines; small effusions',
  'Vela retrocardiaca; mediastino hacia': 'Retrocardiac sail; mediastinum toward', 'la lesión; hemidiafragma alto': 'the lesion; raised hemidiaphragm',
  'Opacidad con broncograma aéreo;': 'Opacity with air bronchogram;', 'cisura en su sitio; sin desplazamiento': 'fissure in place; no shift',
  'D': 'R', 'Kerley': 'Kerley', 'derrame': 'effusion', 'broncograma': 'bronchogram', 'cisura': 'fissure',
  'D: derecha del paciente. Blanco: mayor densidad. Esquema sin escala; criterios en las tablas A2.10 y A2.11.': "R: patient's right. White: higher density. Not to scale; criteria in tables A2.10 and A2.11."})

def rx_torax(W):
    H = 228; d = Drawing(W, H)
    gap = 10; pw = (W - 2*gap) / 3; y = 40; h = 168
    FILM, SOFT, LUNG, BONE, HEART = C('#0B0F13'), C('#3A434B'), C('#12171C'), C('#AEB6BD'), C('#C9CFD4')
    WHITE = colors.white
    specs = [('Edema pulmonar', AMBER, ['Bilateral y perihiliar; corazón grande;', 'líneas de Kerley; derrames pequeños']),
             ('Atelectasia (LII)', TEAL, ['Vela retrocardiaca; mediastino hacia', 'la lesión; hemidiafragma alto']),
             ('Consolidación (LSD)', RED, ['Opacidad con broncograma aéreo;', 'cisura en su sitio; sin desplazamiento'])]
    for i, (t, col, sub) in enumerate(specs):
        x = i*(pw + gap); cx = x + pw/2
        d.add(Rect(x, y, pw, h, fillColor=FILM, strokeColor=None))
        txt(d, cx, y + h + 5, t, 8, col, font='PagB')
        txt(d, cx, y - 11, sub[0], 6.6, SLATE); txt(d, cx, y - 20, sub[1], 6.6, SLATE)
        d.add(Ellipse(cx, y + h*0.47, pw*0.46, h*0.50, fillColor=SOFT, strokeColor=None))
        shift = 6 if i == 1 else 0
        ldome = h*0.27 if i == 1 else h*0.19   # hemidiafragma izquierdo (derecha del lector)
        # pulmones (derecha del paciente = izquierda del lector)
        rl = [cx - pw*0.07 + shift*0.3, y + h*0.86, cx - pw*0.28, y + h*0.85, cx - pw*0.40, y + h*0.62, cx - pw*0.42, y + h*0.20,
              cx - pw*0.08 + shift*0.5, y + h*0.20, cx - pw*0.06 + shift*0.5, y + h*0.52]
        ll = [cx + pw*0.07 + shift*0.3, y + h*0.86, cx + pw*0.28, y + h*0.85, cx + pw*0.40, y + h*0.62, cx + pw*0.42, y + h*0.20,
              cx + pw*0.13 + shift*0.6, y + h*0.20, cx + pw*0.08 + shift*0.4, y + h*0.52]
        if i == 1:   # pérdida de volumen: pulmón izquierdo más pequeño
            ll = [cx + pw*0.07 + 2, y + h*0.86, cx + pw*0.26, y + h*0.85, cx + pw*0.36, y + h*0.62, cx + pw*0.37, y + h*0.26,
                  cx + pw*0.13 + 4, y + h*0.26, cx + pw*0.08 + 3, y + h*0.52]
        for poly in (rl, ll): d.add(Polygon(poly, fillColor=LUNG, strokeColor=None))
        # costillas
        for k in range(5):
            yy = y + h*(0.78 - 0.12*k)
            d.add(Line(cx - pw*0.41, yy - 6, cx - pw*0.08, yy + 3, strokeColor=C('#4A545D'), strokeWidth=.7))
            yk = yy + (2.5*k if i == 1 else 0)
            d.add(Line(cx + pw*0.41, yk - 6, cx + pw*0.10, yk + 3, strokeColor=C('#4A545D'), strokeWidth=.7))
        # columna/mediastino y tráquea
        d.add(Rect(cx - 5 + shift*0.4, y + h*0.40, 10, h*0.58, fillColor=BONE, strokeColor=None))
        tr = Path(fillColor=None, strokeColor=FILM, strokeWidth=2.6)
        tr.moveTo(cx, y + h*0.98); tr.curveTo(cx, y + h*0.80, cx + shift*0.8, y + h*0.70, cx + shift, y + h*0.62); d.add(tr)
        # clavículas
        d.add(Line(cx - pw*0.40, y + h*0.90, cx - 6, y + h*0.84, strokeColor=BONE, strokeWidth=2))
        d.add(Line(cx + pw*0.40, y + h*0.90, cx + 6, y + h*0.84, strokeColor=BONE, strokeWidth=2))
        # corazón
        hr = 1.35 if i == 0 else 1.0
        d.add(Ellipse(cx + pw*0.05 + shift, y + h*0.34, pw*0.14*hr, h*0.13*(1 + (hr - 1)*0.6), fillColor=HEART, strokeColor=None))
        # diafragmas
        d.add(Ellipse(cx - pw*0.24, y + h*0.12, pw*0.21, h*0.085, fillColor=C('#8E979F'), strokeColor=None))
        d.add(Ellipse(cx + pw*0.24, y + ldome - h*0.07, pw*0.21, h*0.085, fillColor=C('#8E979F'), strokeColor=None))
        d.add(Rect(x + 4, y + 2, pw - 8, h*0.10, fillColor=C('#8E979F'), strokeColor=None))
        txt(d, x + 9, y + h - 12, 'D', 7, WHITE, font='PagB')
        if i == 0:
            for (ex, ey, rx_, ry_, op) in ((-0.18, 0.52, 0.15, 0.20, .28), (0.21, 0.52, 0.15, 0.20, .28), (-0.16, 0.52, 0.09, 0.13, .45), (0.19, 0.52, 0.09, 0.13, .45)):
                d.add(Ellipse(cx + pw*ex, y + h*ey, pw*rx_, h*ry_, fillColor=WHITE, fillOpacity=op, strokeColor=None))
            for sgn in (-1, 1):
                for k in range(3):
                    yy = y + h*(0.27 + 0.035*k); x1 = cx + sgn*pw*0.40
                    d.add(Line(x1, yy, x1 - sgn*pw*0.07, yy, strokeColor=WHITE, strokeWidth=.8))
                d.add(Polygon([cx + sgn*pw*0.43, y + h*0.17, cx + sgn*pw*0.43, y + h*0.27, cx + sgn*pw*0.30, y + h*0.17], fillColor=C('#B9C1C8'), strokeColor=None))
                for k in range(2):
                    d.add(Line(cx + sgn*pw*0.12, y + h*0.58, cx + sgn*pw*(0.16 + 0.06*k), y + h*0.80, strokeColor=C('#9AA3AB'), strokeWidth=1.2))
            txt(d, cx - pw*0.30, y + h*0.36, 'Kerley', 5.6, AMBER)
            txt(d, cx + pw*0.33, y + h*0.06 + 22, 'derrame', 5.6, AMBER)
        elif i == 1:
            d.add(Polygon([cx + pw*0.10 + 4, y + h*0.47, cx + pw*0.10 + 4, y + h*0.24, cx + pw*0.33, y + h*0.27], fillColor=WHITE, fillOpacity=.62, strokeColor=None))
            arrow(d, cx - 8, y + h*0.70, cx + 8, y + h*0.70, col=AMBER, w=1.1, both=False)
            arrow(d, cx + pw*0.30, y + h*0.12, cx + pw*0.30, y + h*0.21, col=AMBER, w=1.1, both=False)
        else:
            p = Path(fillColor=WHITE, fillOpacity=.68, strokeColor=None)
            p.moveTo(cx - pw*0.39, y + h*0.56); p.lineTo(cx - pw*0.07, y + h*0.56); p.lineTo(cx - pw*0.08, y + h*0.80)
            p.curveTo(cx - pw*0.20, y + h*0.84, cx - pw*0.34, y + h*0.80, cx - pw*0.39, y + h*0.66); p.closePath(); d.add(p)
            d.add(Line(cx - pw*0.40, y + h*0.56, cx - pw*0.07, y + h*0.56, strokeColor=AMBER, strokeWidth=.8, strokeDashArray=[2, 1.5]))
            br = Path(fillColor=None, strokeColor=LUNG, strokeWidth=1.3)
            br.moveTo(cx - pw*0.08, y + h*0.66); br.lineTo(cx - pw*0.20, y + h*0.70); br.lineTo(cx - pw*0.32, y + h*0.76)
            br.moveTo(cx - pw*0.20, y + h*0.70); br.lineTo(cx - pw*0.28, y + h*0.62)
            br.moveTo(cx - pw*0.14, y + h*0.68); br.lineTo(cx - pw*0.18, y + h*0.78); d.add(br)
            txt(d, cx - pw*0.22, y + h*0.50, 'cisura', 5.6, AMBER)
            txt(d, cx - pw*0.17, y + h*0.945, 'broncograma', 5.6, AMBER)
    txt(d, W/2, 4, 'D: derecha del paciente. Blanco: mayor densidad. Esquema sin escala; criterios en las tablas A2.10 y A2.11.', 7, SLATE)
    return d

# ------------------------------------------------- Casos de referencia (esquemas redibujados de placas reales)
FILM2, OUT2, LUNG2, HEART2, BONE2 = C('#F4F6F8'), C('#33475B'), C('#DCE8F1'), C('#C3CCD5'), C('#9AA7B4')
def _u(x, y, w, h, pts):
    return [v for i in range(0, len(pts), 2) for v in (x + pts[i]*w, y + pts[i+1]*h)]

def rx_caso(d, x, y, w, h, c):
    P = lambda pts: _u(x, y, w, h, pts)
    d.add(Rect(x, y, w, h, fillColor=FILM2, strokeColor=OUT2, strokeWidth=.6))
    s = c.get('shift', 0.0); dr = c.get('diaR', 0.0); dl = c.get('diaL', 0.0)
    if c.get('lat'):
        d.add(Polygon(P([.28, .92, .70, .92, .82, .60, .80, .22, .26, .20, .20, .55]), fillColor=LUNG2, strokeColor=OUT2, strokeWidth=.8))
        d.add(Polygon(P([.62, .08, .86, .08, .86, .92, .80, .92, .76, .20]), fillColor=BONE2, strokeColor=None, fillOpacity=.6))
        for k in range(6):
            d.add(Rect(x + w*.80, y + h*(.18 + .12*k), w*.07, h*.08, fillColor=BONE2, strokeColor=OUT2, strokeWidth=.3))
        d.add(Ellipse(x + w*.40, y + h*.36, w*.16, h*.15, fillColor=HEART2, strokeColor=None))
        d.add(Line(x + w*.20, y + h*.24, x + w*.82, y + h*.18, strokeColor=OUT2, strokeWidth=1))
    else:
        ped = c.get('ped', False)
        top = .86 if not ped else .80
        rl = P([.46 + s*.5, top, .26, top - .02, .12, .62, .10, .20 + dr, .44 + s*.6, .20 + dr, .44 + s*.5, .55])
        ll = P([.56 + s*.5, top, .74, top - .02, .88 - c.get('shrinkL', 0), .62, .90 - c.get('shrinkL', 0), .20 + dl, .58 + s*.9, .20 + dl, .56 + s*.6, .55])
        for poly in (rl, ll): d.add(Polygon(poly, fillColor=LUNG2, strokeColor=OUT2, strokeWidth=.8))
        for k in range(4):
            yy = .78 - .14*k
            d.add(Line(*P([.12, yy - .05, .44, yy + .02]), strokeColor=BONE2, strokeWidth=.5))
            d.add(Line(*P([.88, yy - .05 + (k*.02 if c.get('shrinkL') else 0), .58, yy + .02]), strokeColor=BONE2, strokeWidth=.5))
        d.add(Rect(x + w*(.47 + s*.5), y + h*.30, w*.06, h*.62, fillColor=BONE2, strokeColor=None, fillOpacity=.7))
        tr = Path(fillColor=None, strokeColor=OUT2, strokeWidth=1.6)
        tr.moveTo(x + w*.50, y + h*.97); tr.curveTo(x + w*.50, y + h*.85, x + w*(.50 + s), y + h*.78, x + w*(.50 + s*1.2), y + h*.68); d.add(tr)
        hw = c.get('heart', 1.0)
        d.add(Ellipse(x + w*(.55 + s*1.1), y + h*.36, w*.15*hw, h*.13*hw, fillColor=HEART2, strokeColor=OUT2, strokeWidth=.5))
        if ped: d.add(Ellipse(x + w*(.50 + s), y + h*.66, w*.10, h*.08, fillColor=HEART2, strokeColor=None))
        for sx, dd in ((.27, dr), (.73, dl)):
            p = Path(fillColor=None, strokeColor=OUT2, strokeWidth=1.1)
            p.moveTo(x + w*(sx - .18), y + h*(.17 + dd)); p.curveTo(x + w*(sx - .08), y + h*(.27 + dd), x + w*(sx + .08), y + h*(.27 + dd), x + w*(sx + .18), y + h*(.17 + dd)); d.add(p)
        if c.get('tubos'):
            d.add(Line(*P([.50, .99, .51, .50]), strokeColor=OUT2, strokeWidth=.6, strokeDashArray=[2, 1]))
            for (ux, uy) in ((.20, .70), (.80, .72), (.30, .30)): d.add(Circle(x + w*ux, y + h*uy, 2, fillColor=None, strokeColor=OUT2, strokeWidth=.5))
    for (pts, col, op) in c.get('les', []):
        d.add(Polygon(P(pts), fillColor=col, fillOpacity=op, strokeColor=col, strokeWidth=.6))
    for (x1, y1, x2, y2) in c.get('bron', []):
        d.add(Line(*P([x1, y1, x2, y2]), strokeColor=FILM2, strokeWidth=1.1))
    for (x1, y1, x2, y2) in c.get('arr', []):
        arrow(d, x + w*x1, y + h*y1, x + w*x2, y + h*y2, col=SLATE, w=.9, both=False)
    txt(d, x + 6, y + h - 9, 'Lat' if c.get('lat') else 'D', 6, OUT2, anchor='start', font='PagB')
    txt(d, x + w/2, y + h + 4, c['t'], 7, c.get('tc', TEAL), font='PagB')
    for k, s_ in enumerate(c['sub']): txt(d, x + w/2, y - 9 - 8*k, s_, 6, SLATE)

CASOS_RX = [
 dict(t='RX-E1 Edema + derrame', tc=AMBER, tubos=True, heart=1.25,
      les=[([.14, .30, .30, .62, .44, .58, .44, .22, .12, .22], AMBER, .45), ([.86, .30, .70, .62, .57, .58, .58, .22, .88, .22], AMBER, .45),
           ([.10, .20, .44, .20, .44, .27, .10, .30], AMBER, .75), ([.90, .20, .58, .20, .58, .27, .90, .30], AMBER, .75)],
      sub=['Bilateral, perihiliar y basal;', 'bases veladas (decúbito)']),
 dict(t='RX-N1 Neumonía LID', tc=RED,
      les=[([.12, .24, .14, .46, .30, .50, .43, .44, .44, .24], RED, .45)], bron=[(.40, .44, .24, .34), (.32, .40, .30, .28)],
      sub=['Base derecha; sin pérdida', 'de volumen; silueta del diafragma']),
 dict(t='RX-N2a Neumonía LII (PA)', tc=RED,
      les=[([.58, .22, .58, .48, .72, .46, .86, .30, .88, .22], RED, .45)], bron=[(.60, .42, .74, .34), (.66, .38, .70, .26)],
      sub=['Retrocardiaca con broncograma;', 'borra el hemidiafragma izquierdo']),
 dict(t='RX-N2b Neumonía LII (lat.)', tc=RED, lat=True,
      les=[([.55, .22, .80, .22, .80, .45, .60, .42], RED, .45)],
      sub=['La columna baja no se aclara', '(signo de la columna)']),
 dict(t='RX-A1 Atelectasia LID', diaR=.07,
      les=[([.12, .29, .44, .29, .44, .40, .20, .36], TEAL, .55)], arr=[(.27, .17, .27, .26)],
      sub=['Hemidiafragma derecho alto;', 'opacidad basal con estrías']),
 dict(t='RX-A2 Atelectasia LID sutil', diaR=.0, diaL=-.04,
      les=[([.34, .22, .44, .22, .44, .40], TEAL, .40)],
      sub=['Pulmones hiperinsuflados;', 'cuña paracardiaca derecha tenue']),
 dict(t='RX-A3 Atelectasia LII',
      les=[([.58, .22, .58, .50, .76, .24], TEAL, .60)],
      sub=['Vela retrocardiaca; borra la', 'parte medial del hemidiafragma']),
 dict(t='RX-A4 Colapso izquierdo', shift=.05, diaL=.10, shrinkL=.05,
      les=[([.60, .30, .60, .62, .84, .58, .85, .30], TEAL, .65)], arr=[(.42, .70, .55, .70), (.73, .20, .73, .29)],
      sub=['Mediastino HACIA la opacidad;', 'hemidiafragma izquierdo alto']),
 dict(t='RX-A5 LID, placa limitada', diaR=.05, tubos=True,
      les=[([.12, .26, .44, .26, .44, .44, .16, .40], TEAL, .35), ([0, 0, 1, 0, 1, 1, 0, 1], BONE2, .30)],
      sub=['Decúbito, poco contraste:', 'pedir otra proyección (5b)']),
 dict(t='RX-A6 Lactante', ped=True, tubos=True, shift=.03,
      les=[([.60, .50, .60, .78, .76, .76, .80, .56], TEAL, .55)],
      sub=['Opacidad superior izquierda con', 'pérdida de volumen (lóbulo [PV])']),
]

def rx_casos(W, sel):
    n = len(sel); cols = 4 if n == 4 else 3
    rows = (n + cols - 1)//cols; gap = 12; pw = (W - (cols - 1)*gap)/cols; ph = pw*1.0
    H = rows*(ph + 40) + 14; d = Drawing(W, H)
    for i, k in enumerate(sel):
        r, cc = divmod(i, cols)
        rx_caso(d, cc*(pw + gap), H - (r + 1)*(ph + 40) + 24, pw, ph, CASOS_RX[k])
    txt(d, W/2, 3, 'Esquemas propios redibujados de placas reales. D: derecha del paciente. Color: zona alterada. Sin escala.', 6.6, SLATE)
    return d
def rx_casos1(W): return rx_casos(W, [0, 1, 2, 3])
def rx_casos2(W): return rx_casos(W, [4, 5, 6, 7, 8, 9])
TR.update({'RX-E1 Edema + derrame': 'RX-E1 Edema + effusion', 'RX-N1 Neumonía LID': 'RX-N1 RLL pneumonia', 'RX-N2a Neumonía LII (PA)': 'RX-N2a LLL pneumonia (PA)',
 'RX-N2b Neumonía LII (lat.)': 'RX-N2b LLL pneumonia (lat.)', 'RX-A1 Atelectasia LID': 'RX-A1 RLL atelectasis', 'RX-A2 Atelectasia LID sutil': 'RX-A2 Subtle RLL atelectasis',
 'RX-A3 Atelectasia LII': 'RX-A3 LLL atelectasis', 'RX-A4 Colapso izquierdo': 'RX-A4 Left collapse', 'RX-A5 LID, placa limitada': 'RX-A5 RLL, limited film', 'RX-A6 Lactante': 'RX-A6 Infant',
 'Bilateral, perihiliar y basal;': 'Bilateral, perihilar and basal;', 'bases veladas (decúbito)': 'hazy bases (supine)', 'Base derecha; sin pérdida': 'Right base; no volume', 'de volumen; silueta del diafragma': 'loss; diaphragm silhouette',
 'Retrocardiaca con broncograma;': 'Retrocardiac with bronchogram;', 'borra el hemidiafragma izquierdo': 'obscures left hemidiaphragm', 'La columna baja no se aclara': 'Lower spine does not get darker', '(signo de la columna)': '(spine sign)',
 'Hemidiafragma derecho alto;': 'Raised right hemidiaphragm;', 'opacidad basal con estrías': 'streaky basal opacity', 'Pulmones hiperinsuflados;': 'Hyperinflated lungs;', 'cuña paracardiaca derecha tenue': 'faint right paracardiac wedge',
 'Vela retrocardiaca; borra la': 'Retrocardiac sail; obscures the', 'parte medial del hemidiafragma': 'medial hemidiaphragm', 'Mediastino HACIA la opacidad;': 'Mediastinum TOWARD the opacity;', 'hemidiafragma izquierdo alto': 'raised left hemidiaphragm',
 'Decúbito, poco contraste:': 'Supine, low contrast:', 'pedir otra proyección (5b)': 'ask for another view (5b)', 'Opacidad superior izquierda con': 'Left upper opacity with', 'pérdida de volumen (lóbulo [PV])': 'volume loss (lobe [PV])',
 'Esquemas propios redibujados de placas reales. D: derecha del paciente. Color: zona alterada. Sin escala.': 'Original diagrams redrawn from real films. R: patient right. Color: abnormal area. Not to scale.'})

def make(kind, lang, W):
    global LANG
    LANG = lang
    return {'mallampati': mallampati, 'airway_us': airway_us, 'antro': antro, 'pulmon': pulmon, 'focus': focus, 'neuroeje': neuroeje, 'focus_pat': focus_pat, 'fotos_via_aerea': fotos_via_aerea, 'rx_torax': rx_torax, 'rx_casos1': rx_casos1, 'rx_casos2': rx_casos2}[kind](W)
