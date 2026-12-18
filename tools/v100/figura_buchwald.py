import sys
from reportlab.pdfgen import canvas
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont

D = "/usr/share/fonts/truetype/liberation/"
pdfmetrics.registerFont(TTFont("R", D + "LiberationSans-Regular.ttf"))
pdfmetrics.registerFont(TTFont("B", D + "LiberationSans-Bold.ttf"))
pdfmetrics.registerFont(TTFont("I", D + "LiberationSans-Italic.ttf"))

T = {
 "en": dict(
  title="MODIFIED BUCHWALD ALGORITHM 2026",
  sub="PHENOTYPE-BASED SELECTION OF BARIATRIC & METABOLIC PROCEDURES",
  pt="PATIENT WITH OBESITY", pt2="Comprehensive evaluation", pt3="Lifestyle, medical, psychological, nutritional",
  ng1="NO SEVERE GERD / NO BARRETT'S", ng2="PROCEED TO PHENOTYPE-BASED SELECTION",
  g1="SEVERE GERD", g2="(LA grade C–D esophagitis)", g3="or", g4="BARRETT'S ESOPHAGUS",
  hh1="HIATAL HERNIA > 2 cm", hh2="Repair at time of metabolic surgery regardless of procedure",
  rp1="RYGB", rp2="PREFERRED", rp3="Best option for reflux control and mucosal protection",
  s1="STEP 1: BMI CATEGORY", bmi="BMI",
  st=["STEP 2", "ADIPOSITY (FMI*)", "STEP 3", "METABOLIC BURDEN", "STEP 4", "NEED FOR WEIGHT LOSS"],
  lm="Low / Moderate", hi="High", hvh="High / Very High",
  ln="Low / None", mh="Moderate / High or T2D", muc="Moderate / High or Uncontrolled T2D",
  lo="Lower", hg="Higher", hgv="Higher / Very High", vh="Very High",
  pharma="PHARMACOTHERAPY + LIFESTYLE", pharma_d="First line in low-risk patients",
  esg="ESG", esg_f="(Endoscopic Sleeve Gastroplasty)", esg_d="Lower weight loss and durability than surgery",
  sg="SLEEVE GASTRECTOMY", sg_d1="Good weight loss and safety profile",
  sg_d2="Consider only in lower BMI range or as first stage",
  rygb_d1="Greater metabolic effect and durability", rygb_d2="Preferred for most patients in this range",
  rygb_d3="Robust and durable outcomes",
  sadi_d1="Greater weight loss and metabolic effect than RYGB",
  sadi_d2="Preferred for very high FMI, severe metabolic disease or need for maximum weight loss",
  bpd_d="For highly selected patients when maximum weight loss and nutritional follow-up feasible",
  mod_t="MODIFIERS APPLY ACROSS ALL BMI CATEGORIES",
  mods=[("Older age /", "High surgical risk", "Favor less complex procedures (ESG, SG)"),
        ("Low Lean Mass", "(Low LMI*)", "Optimize nutrition and muscle mass"),
        ("Psychological factors /", "adherence", "Affect choice and expected outcomes"),
        ("Patient preference", "and values", "Shared decision making essential"),
        ("Surgeon expertise and", "center volume", "Outcomes better in experienced hands")],
  pot="THERAPEUTIC POTENCY / EXPECTED WEIGHT LOSS",
  tbwl="TBWL", nd="value not legible in the source image (to be confirmed)",
  leg="*FMI = Fat Mass Index (kg/m²)     *LMI = Lean Mass Index (kg/m²)     TBWL = Total Body Weight Loss     T2D = Type 2 Diabetes     GERD = Gastroesophageal Reflux Disease",
 ),
 "es": dict(
  title="ALGORITMO DE BUCHWALD MODIFICADO 2026",
  sub="SELECCIÓN DE PROCEDIMIENTOS BARIÁTRICOS Y METABÓLICOS SEGÚN EL FENOTIPO",
  pt="PACIENTE CON OBESIDAD", pt2="Evaluación integral", pt3="Estilo de vida, médica, psicológica, nutricional",
  ng1="SIN ERGE GRAVE / SIN ESÓFAGO DE BARRETT", ng2="CONTINUAR CON LA SELECCIÓN SEGÚN EL FENOTIPO",
  g1="ERGE GRAVE", g2="(esofagitis LA grado C–D)", g3="o", g4="ESÓFAGO DE BARRETT",
  hh1="HERNIA HIATAL > 2 cm", hh2="Reparar en el momento de la cirugía metabólica, independientemente del procedimiento",
  rp1="RYGB", rp2="PREFERIDO", rp3="Mejor opción para el control del reflujo y la protección de la mucosa",
  s1="PASO 1: CATEGORÍA DE IMC", bmi="IMC",
  st=["PASO 2", "ADIPOSIDAD (FMI*)", "PASO 3", "CARGA METABÓLICA", "PASO 4", "NECESIDAD DE PÉRDIDA DE PESO"],
  lm="Baja / Moderada", hi="Alta", hvh="Alta / Muy alta",
  ln="Baja / Nula", mh="Moderada / Alta o DM2", muc="Moderada / Alta o DM2 no controlada",
  lo="Menor", hg="Mayor", hgv="Mayor / Muy alta", vh="Muy alta",
  pharma="FARMACOTERAPIA + ESTILO DE VIDA", pharma_d="Primera línea en pacientes de bajo riesgo",
  esg="ESG", esg_f="(Gastroplastia endoscópica en manga)", esg_d="Menor pérdida de peso y durabilidad que la cirugía",
  sg="GASTRECTOMÍA EN MANGA", sg_d1="Buena pérdida de peso y perfil de seguridad",
  sg_d2="Considerar solo en el rango de IMC más bajo o como primer tiempo",
  rygb_d1="Mayor efecto metabólico y durabilidad", rygb_d2="Preferido para la mayoría de los pacientes de este rango",
  rygb_d3="Resultados sólidos y duraderos",
  sadi_d1="Mayor pérdida de peso y efecto metabólico que el RYGB",
  sadi_d2="Preferido si el FMI es muy alto, hay enfermedad metabólica grave o se requiere la máxima pérdida de peso",
  bpd_d="Para pacientes muy seleccionados, cuando se busca la máxima pérdida de peso y es factible el seguimiento nutricional",
  mod_t="MODIFICADORES QUE APLICAN A TODAS LAS CATEGORÍAS DE IMC",
  mods=[("Edad avanzada /", "alto riesgo quirúrgico", "Favorecer procedimientos menos complejos (ESG, SG)"),
        ("Baja masa magra", "(LMI bajo*)", "Optimizar la nutrición y la masa muscular"),
        ("Factores psicológicos /", "adherencia", "Influyen en la elección y en los resultados esperados"),
        ("Preferencias y valores", "del paciente", "La toma de decisiones compartida es esencial"),
        ("Experiencia del cirujano y", "volumen del centro", "Mejores resultados en manos expertas")],
  pot="POTENCIA TERAPÉUTICA / PÉRDIDA DE PESO ESPERADA",
  tbwl="TBWL", nd="valor no legible en la imagen original (por confirmar)",
  leg="*FMI = Índice de masa grasa (kg/m²)     *LMI = Índice de masa magra (kg/m²)     TBWL = Pérdida total de peso corporal     DM2 = Diabetes mellitus tipo 2     ERGE = Enfermedad por reflujo gastroesofágico",
 ),
}

W, H = 1600, 1120
BLK = (0.07, 0.07, 0.09)
GRAYT = (0.35, 0.37, 0.40)
LINE = (0.30, 0.33, 0.38)
BLUES = [(0.918, 0.953, 0.984), (0.827, 0.902, 0.969), (0.725, 0.835, 0.941), (0.612, 0.765, 0.910)]
BLUE_ST = (0.36, 0.55, 0.78)
GRAYF = (0.945, 0.950, 0.957)
GRAYS = (0.62, 0.65, 0.69)


def build(lang, path):
    t = T[lang]
    c = canvas.Canvas(path, pagesize=(W, H))
    c.setTitle(t["title"])
    Y = lambda y: H - y  # top-based y

    def wrap(txt, font, size, maxw):
        words, lines, cur = txt.split(), [], ""
        for w in words:
            tr = (cur + " " + w).strip()
            if pdfmetrics.stringWidth(tr, font, size) <= maxw:
                cur = tr
            else:
                lines.append(cur); cur = w
        if cur: lines.append(cur)
        return lines

    def box(x, y, w, h, fill, stroke, lw=1.2, r=8):
        c.setFillColorRGB(*fill); c.setStrokeColorRGB(*stroke); c.setLineWidth(lw)
        c.roundRect(x, Y(y + h), w, h, r, stroke=1, fill=1)

    def text(x, y, s, font="R", size=11, color=BLK, anchor="c"):
        c.setFillColorRGB(*color); c.setFont(font, size)
        {"c": c.drawCentredString, "l": c.drawString, "r": c.drawRightString}[anchor](x, Y(y), s)

    def para(x, y, w, s, font="R", size=11, color=BLK, lead=None, anchor="c"):
        lead = lead or size * 1.22
        for ln in wrap(s, font, size, w):
            text(x, y, ln, font, size, color, anchor); y += lead
        return y

    def arrow(x1, y1, x2, y2, dash=False, lw=1.4, col=LINE):
        import math
        c.setStrokeColorRGB(*col); c.setFillColorRGB(*col); c.setLineWidth(lw)
        c.setDash(4, 3) if dash else c.setDash()
        c.line(x1, Y(y1), x2, Y(y2)); c.setDash()
        a = math.atan2(Y(y2) - Y(y1), x2 - x1); L = 8
        p = c.beginPath()
        p.moveTo(x2, Y(y2))
        p.lineTo(x2 - L * math.cos(a - 0.4), Y(y2) - L * math.sin(a - 0.4))
        p.lineTo(x2 - L * math.cos(a + 0.4), Y(y2) - L * math.sin(a + 0.4))
        p.close(); c.drawPath(p, stroke=0, fill=1)

    # white page
    c.setFillColorRGB(1, 1, 1); c.rect(0, 0, W, H, stroke=0, fill=1)
    # title
    text(W / 2, 52, t["title"], "B", 36)
    text(W / 2, 82, t["sub"], "R", 17, GRAYT)
    c.setStrokeColorRGB(*BLUE_ST); c.setLineWidth(2.5); c.line(60, Y(98), W - 60, Y(98))

    # ---- top block ----
    cx = 520
    box(cx - 200, 120, 400, 82, BLUES[1], BLUE_ST, 1.6)
    text(cx, 148, t["pt"], "B", 16)
    text(cx, 168, t["pt2"], "R", 12.5)
    text(cx, 186, t["pt3"], "R", 12)
    box(cx - 230, 232, 460, 62, GRAYF, GRAYS, 1.4)
    text(cx, 258, t["ng1"], "B", 14)
    text(cx, 278, t["ng2"], "B", 13)
    arrow(cx, 202, cx, 232)
    # GERD pathway (right)
    gx, gw = 1180, 300
    box(gx, 120, gw, 100, (1, 1, 1), BLK, 2.2)
    text(gx + gw / 2, 148, t["g1"], "B", 17)
    text(gx + gw / 2, 167, t["g2"], "R", 12.5)
    text(gx + gw / 2, 185, t["g3"], "I", 12)
    text(gx + gw / 2, 205, t["g4"], "B", 15.5)
    hx, hw = 880, 240
    box(hx, 128, hw, 84, GRAYF, GRAYS, 1.3)
    text(hx + hw / 2, 150, t["hh1"], "B", 13)
    para(hx + hw / 2, 168, hw - 20, t["hh2"], "R", 11.5)
    arrow(hx + hw, 170, gx, 170, dash=True)
    box(gx, 262, gw, 82, BLUES[1], BLUE_ST, 1.8)
    text(gx + gw / 2, 288, t["rp1"] + "  " + t["rp2"], "B", 17)
    para(gx + gw / 2, 308, gw - 30, t["rp3"], "R", 12)
    arrow(gx + gw / 2, 220, gx + gw / 2, 262, lw=2)

    # ---- column geometry ----
    gut_x, gut_w = 24, 150
    bw, gap, cgap = 126, 8, 22
    x0 = 196
    counts = [2, 2, 3, 3]
    cols = []
    x = x0
    for n in counts:
        cw = n * bw + (n - 1) * gap
        cols.append((x, cw, n)); x += cw + cgap
    right = x - cgap
    # step 1 bar
    s1y = 322
    box(cx - 230, s1y, 460, 34, (1, 1, 1), BLK, 1.8, 6)
    text(cx, s1y + 22, t["s1"], "B", 16)
    arrow(cx, 294, cx, s1y)
    midx = cx
    c.setStrokeColorRGB(*LINE); c.setLineWidth(1.4)
    c.line(midx, Y(s1y + 34), midx, Y(s1y + 52))
    cxs = [cx_ + cw / 2 for cx_, cw, n in cols]
    c.line(cxs[0], Y(s1y + 52), cxs[-1], Y(s1y + 52))
    bmis = ["30–34.9", "35–39.9", "40–49.9", "≥50"]
    hy = 384
    for i, (cx_, cw, n) in enumerate(cols):
        arrow(cxs[i], s1y + 52, cxs[i], hy)
        box(cx_, hy, cw, 38, BLUES[i], BLUE_ST, 1.6)
        text(cxs[i], hy + 25, t["bmi"] + " " + bmis[i], "B", 18)

    # rows
    rows_y = [452, 548, 644]  # step 2,3,4 top
    rh = 66
    for r in range(3):
        yy = rows_y[r]
        box(gut_x, yy, gut_w, rh, GRAYF, GRAYS, 1.2)
        text(gut_x + gut_w / 2, yy + 24, t["st"][2 * r], "B", 13, BLUE_ST)
        para(gut_x + gut_w / 2, yy + 41, gut_w - 14, t["st"][2 * r + 1], "B", 11.5)
    # options per row/col: (left label, right label) with right spanning; col4 single
    opts = {
        0: [(t["lm"], t["hi"]), (t["lm"], t["hi"]), (t["lm"], t["hvh"]), (t["hvh"], None)],
        1: [(t["ln"], t["mh"]), (t["ln"], t["mh"]), (t["ln"], t["mh"]), (t["muc"], None)],
        2: [(t["lo"], t["hg"]), (t["lo"], t["hg"]), (t["lo"], t["hgv"]), (t["vh"], None)],
    }
    # outcome x anchors per column: list of box x
    def bxs(i):
        cx_, cw, n = cols[i]
        return [cx_ + k * (bw + gap) for k in range(n)]
    for i, (cx_, cw, n) in enumerate(cols):
        for r in range(3):
            yy = rows_y[r]
            box(cx_, yy, cw, rh, (1, 1, 1), BLUE_ST, 1.3)
            a, b = opts[r][i]
            if b is None:
                para(cx_ + cw / 2, yy + 28, cw - 24, a, "B" if r == 2 else "R", 12.5)
            else:
                # left half = first box; right = rest
                lx = cx_ + bw / 2
                rx = cx_ + bw + gap + (cw - bw - gap) / 2
                para(lx, yy + 28, bw - 8, a, "B" if r == 2 else "R", 12.5)
                para(rx, yy + 28, (cw - bw - gap) - 10, b, "B" if r == 2 else "R", 12.5)
                c.setStrokeColorRGB(*GRAYS); c.setLineWidth(0.8)
                c.line(cx_ + bw + gap / 2, Y(yy + 8), cx_ + bw + gap / 2, Y(yy + rh - 8))
        # arrows between rows
        for r in range(2):
            arrow(cxs[i], rows_y[r] + rh, cxs[i], rows_y[r + 1], lw=1.3)

    # outcomes
    oy, oh = 738, 140
    def outcome(x, name, sub, desc, fill=GRAYF, stroke=GRAYS):
        box(x, oy, bw, oh, fill, stroke, 1.4)
        yy = oy + 22
        yy = para(x + bw / 2, yy, bw - 8, name, "B", 10.6 if len(name) > 14 and ' ' not in name.split('+')[0].strip() else 12.5) + 0
        if sub:
            yy = para(x + bw / 2, yy + 1, bw - 12, sub, "I", 10)
        para(x + bw / 2, yy + 8, bw - 14, desc, "R", 10.8)
    # col1
    b = bxs(0)
    outcome(b[0], t["pharma"], None, t["pharma_d"])
    outcome(b[1], t["esg"], t["esg_f"], t["esg_d"])
    b = bxs(1)
    outcome(b[0], t["sg"], None, t["sg_d1"])
    outcome(b[1], "RYGB", None, t["rygb_d1"])
    b = bxs(2)
    outcome(b[0], t["sg"], None, t["sg_d2"])
    outcome(b[1], "RYGB", None, t["rygb_d2"])
    outcome(b[2], "SADI-S", None, t["sadi_d1"])
    b = bxs(3)
    outcome(b[0], "RYGB", None, t["rygb_d3"])
    outcome(b[1], "SADI-S", None, t["sadi_d2"])
    outcome(b[2], "BPD/DS", None, t["bpd_d"])
    # arrows step4 -> outcomes
    for i in range(4):
        for bx in bxs(i):
            arrow(bx + bw / 2, rows_y[2] + rh, bx + bw / 2, oy, lw=1.2)

    # ---- modifiers ----
    my = 898
    box(196, my, right - 196, 74, (1, 1, 1), BLUE_ST, 1.6)
    # title chip on the border
    tw = pdfmetrics.stringWidth(t["mod_t"], "B", 12.5) + 24
    mx = 196 + (right - 196) / 2
    c.setFillColorRGB(1, 1, 1); c.rect(mx - tw / 2, Y(my + 8), tw, 16, stroke=0, fill=1)
    text(mx, my + 4, t["mod_t"], "B", 12.5, BLUE_ST)
    mw = (right - 196) / 5
    for k, (a, b2, d) in enumerate(t["mods"]):
        xx = 196 + mw * k + mw / 2
        text(xx, my + 26, a, "B", 11)
        text(xx, my + 40, b2, "B", 11)
        para(xx, my + 56, mw - 16, d, "R", 10.3, lead=11.5)
        if k:
            c.setStrokeColorRGB(*GRAYS); c.setLineWidth(0.6)
            c.line(196 + mw * k, Y(my + 14), 196 + mw * k, Y(my + 64))

    # ---- potency scale ----
    py = 990
    # gradient strip behind
    box(24, py - 2, W - 48, 62, (1, 1, 1), BLUE_ST, 1.6, 8)
    text(W / 2, py - 8, "", "R", 1)
    tw = pdfmetrics.stringWidth(t["pot"], "B", 13) + 24
    c.setFillColorRGB(1, 1, 1); c.rect(W / 2 - tw / 2, Y(py + 6), tw, 16, stroke=0, fill=1)
    text(W / 2, py + 2, t["pot"], "B", 13, BLUE_ST)
    items = [
        (t["pharma"], None, "5–8%"), ("ESG", t["esg_f"], "10–15%"), (t["sg"], None, "20–30%"),
        ("RYGB", None, "25–35%"), ("SADI-S", None, "30–40%"), ("BPD/DS", None, None),
    ]
    n = len(items); iw = (W - 48 - 40) / n
    # blue gradient arrow bar underneath
    for k in range(n):
        f = k / (n - 1)
        col = (0.85 - 0.45 * f, 0.92 - 0.40 * f, 0.98 - 0.30 * f)
        c.setFillColorRGB(*col); c.setStrokeColorRGB(*col)
        c.rect(44 + k * iw, Y(py + 58), iw, 5, stroke=0, fill=1)
    for k, (nm, sb, v) in enumerate(items):
        xx = 44 + k * iw + iw / 2
        yy = py + 20
        yy = para(xx, yy, iw - 20, nm, "B", 11.5)
        if sb: text(xx, yy - 3, sb, "I", 9.5, GRAYT)
        if v:
            text(xx, py + 50, v + " " + t["tbwl"], "B", 14)
        else:
            text(xx, py + 50, "— " + t["tbwl"] + " †", "B", 14, GRAYT)
    # footnotes
    text(24, py + 80, t["leg"], "R", 11.5, GRAYT, "l")
    text(24, py + 96, "† " + t["nd"], "I", 11.5, GRAYT, "l")
    c.showPage(); c.save()


if __name__ == "__main__":
    out = sys.argv[1]
    for l in ("es", "en"):
        build(l, f"{out}/Algoritmo_Buchwald_2026_{l.upper()}.pdf")
