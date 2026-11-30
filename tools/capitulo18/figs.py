# -*- coding: utf-8 -*-
from reportlab.platypus import Flowable, Paragraph
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.enums import TA_CENTER, TA_LEFT
from reportlab.lib import colors

BLUE = colors.Color(.106, .184, .271)
GREY = colors.Color(.88, .88, .88)
DK = colors.Color(.15, .15, .15)

def pst(size=7.2, align='c', bold=False, color=colors.black, lead=None):
    return ParagraphStyle('f', fontName='PagB' if bold else 'Pag', fontSize=size, leading=lead or size*1.22,
                          alignment=TA_CENTER if align == 'c' else TA_LEFT, textColor=color)

class Fig(Flowable):
    def __init__(self, w, h, fn, maxh=585):
        Flowable.__init__(self); self.w0 = w; self.h0 = h; self.fn = fn
        self.s = min(1.0, maxh/float(h)); self.width = w*self.s; self.height = h*self.s
    def wrap(self, aw, ah): return self.w0*self.s, self.h0*self.s
    def draw(self):
        self.canv.saveState(); self.canv.scale(self.s, self.s); self.fn(self.canv); self.canv.restoreState()
    def hAlign(self): pass

def txt(c, x, y, w, h, text, size=7.2, align='c', bold=False, valign='m', color=colors.black, pad=3):
    p = Paragraph(text.replace('\u2082', '<sub>2</sub>'), pst(size, align, bold, color))
    pw, ph = p.wrap(w-2*pad, 1000)
    if valign == 'm': yy = y + (h-ph)/2
    elif valign == 't': yy = y + h - ph - pad
    else: yy = y + pad
    p.drawOn(c, x+pad, yy)
    return ph

def box(c, x, y, w, h, text='', fill=colors.white, stroke=DK, r=4, size=7.2, bold=False, align='c', lw=.7, valign='m', color=colors.black, pad=3):
    c.setLineWidth(lw); c.setStrokeColor(stroke if stroke else colors.white); c.setFillColor(fill)
    if r: c.roundRect(x, y, w, h, r, stroke=1 if stroke else 0, fill=1)
    else: c.rect(x, y, w, h, stroke=1 if stroke else 0, fill=1)
    c.setFillColor(colors.black)
    if text: txt(c, x, y, w, h, text, size, align, bold, valign, color, pad)

def line(c, pts, arrow=True, lw=.7):
    c.setLineWidth(lw); c.setStrokeColor(DK); c.setFillColor(DK)
    p = c.beginPath(); p.moveTo(*pts[0])
    for q in pts[1:]: p.lineTo(*q)
    c.drawPath(p, stroke=1, fill=0)
    if arrow:
        (x1, y1), (x2, y2) = pts[-2], pts[-1]
        import math
        a = math.atan2(y2-y1, x2-x1); s = 3.6
        p = c.beginPath(); p.moveTo(x2, y2)
        p.lineTo(x2 - s*math.cos(a-.4)*1.5, y2 - s*math.sin(a-.4)*1.5)
        p.lineTo(x2 - s*math.cos(a+.4)*1.5, y2 - s*math.sin(a+.4)*1.5)
        p.close(); c.drawPath(p, stroke=0, fill=1)

def circ(c, x, y, r, text, size=7):
    c.setLineWidth(.7); c.setStrokeColor(DK); c.setFillColor(colors.white); c.circle(x, y, r, stroke=1, fill=1)
    c.setFillColor(colors.black); c.setFont('Pag', size); c.drawCentredString(x, y-2.4, text)

T1 = {
 'es': dict(top="Cirugía bariátrica", c1="Sin AOS o AOS leve", c2="AOS moderada a grave<br/>IMC &gt; 60 kg/m²", c3="Síndrome de hipoventilación por obesidad",
   t1="• Oximetría de pulso basal", t2="• Oximetría y capnografía basales<br/>• Preparar el uso de su propia mascarilla de CPAP",
   t3="• Gasometría preoperatoria<br/>• Considerar monitorización con catéter de arteria pulmonar<br/>• Preparar el uso de su propia mascarilla de CPAP",
   a="Monitorización continua de la oximetría", hyp="¿Hipoxemia?", no="No", yes="Sí", fio="Aumentar la FiO₂", cpap="CPAP",
   icu="Monitorización continua con CPAP en la UCI",
   out="<b>Los pacientes pueden salir con seguridad del entorno monitorizado cuando:</b><br/>1. La SpO₂ se mantiene &gt; 90 % en aire ambiente, incluso durante el sueño.<br/>2. No hay hipoxemia ni obstrucción de la vía aérea cuando se deja al paciente sin estímulo.<br/>3. El paciente ya no requiere narcóticos parenterales."),
 'en': dict(top="Bariatric surgery", c1="No OSA or mild OSA", c2="Moderate to severe OSA<br/>BMI &gt; 60 kg/m²", c3="Obesity hypoventilation syndrome",
   t1="• Baseline pulse oximetry", t2="• Baseline oximetry and capnography<br/>• Prepare to use own CPAP mask",
   t3="• Preoperative blood gas<br/>• Consider pulmonary artery catheter monitoring<br/>• Prepare to use own CPAP mask",
   a="Continuous oximetry monitoring", hyp="Hypoxemia?", no="No", yes="Yes", fio="Increase FiO₂", cpap="CPAP",
   icu="Continuous monitoring with CPAP in the ICU",
   out="<b>Patients can be safely discharged from the monitored setting once:</b><br/>1. SpO₂ &gt; 90% can be maintained on room air, including during sleep.<br/>2. There is no hypoxemia or airway obstruction when the patient is left undisturbed.<br/>3. The patient no longer requires parenteral narcotics."),
}

T_SEIPS = {
 'es': dict(ws="Sistema de trabajo",
   per="<b>Personas</b><br/>Anestesiólogo, cirujano, enfermería y paciente con obesidad; experiencia, fatiga",
   tar="<b>Tareas</b><br/>Vía aérea, posición, traslado y dosificación; cirugía urgente o nocturna",
   her="<b>Herramientas y tecnología</b><br/>Mesa, videolaringoscopio, capnografía, monitor del bloqueo, HFNO",
   ent="<b>Entorno físico</b><br/>Quirófano, URPA y sala; espacio y camas bariátricas",
   org="<b>Organización</b><br/>Programación, supervisión, líder de obesidad, destino posoperatorio",
   ext="<b>Entorno externo</b><br/>Guías, auditorías, acreditación, recursos y políticas",
   pro="<b>Procesos</b><br/>Evaluación y planificación; inducción; emergencia y traslado; vigilancia posoperatoria",
   res="<b>Resultados</b><br/>Paciente: seguridad y calidad; personal: lesiones y bienestar; organización",
   fb="Aprendizaje y adaptación (Safety-II)"),
 'en': dict(ws="Work system",
   per="<b>People</b><br/>Anesthesiologist, surgeon, nurses, and the patient with obesity; experience, fatigue",
   tar="<b>Tasks</b><br/>Airway, positioning, transfer, and dosing; urgent or night surgery",
   her="<b>Tools and technology</b><br/>Table, videolaryngoscope, capnography, blockade monitor, HFNO",
   ent="<b>Physical environment</b><br/>Operating room, PACU, and ward; space and bariatric beds",
   org="<b>Organization</b><br/>Scheduling, supervision, obesity lead, postoperative destination",
   ext="<b>External environment</b><br/>Guidelines, audits, accreditation, resources, and policies",
   pro="<b>Processes</b><br/>Assessment and planning; induction; emergence and transfer; postoperative surveillance",
   res="<b>Outcomes</b><br/>Patient: safety and quality; staff: injuries and well-being; organization",
   fb="Learning and adaptation (Safety-II)"),
}

def fig_seips(lang, W):
    t = T_SEIPS[lang]; H = 262
    def draw(c):
        c.setLineWidth(.9); c.setStrokeColor(BLUE); c.roundRect(0, 38, 252, 222, 6, stroke=1, fill=0)
        c.setFillColor(BLUE); c.setFont('PagB', 8.2); c.drawCentredString(126, 245, t['ws']); c.setFillColor(colors.black)
        bw, bh = 117, 62
        cells = [(t['per'], 5, 172), (t['tar'], 130, 172), (t['her'], 5, 106), (t['ent'], 130, 106), (t['org'], 5, 44), (t['ext'], 130, 44)]
        for txt_, x, y in cells:
            box(c, x, y, bw, bh, txt_, size=6.5, r=3, pad=3, fill=GREY)
        box(c, 276, 80, 76, 120, t['pro'], size=6.6, r=4, pad=3)
        box(c, 366, 80, 69, 120, t['res'], size=6.6, r=4, pad=3)
        line(c, [(252, 140), (274, 140)]); line(c, [(352, 140), (364, 140)])
        c.setDash(3, 2); line(c, [(400, 80), (400, 20), (126, 20), (126, 38)]); c.setDash()
        c.setFont('PagI', 6.8); c.drawCentredString(262, 9, t['fb'])
    return Fig(W, H, draw)

def make(key, lang, W):
    if key == 'seips': return fig_seips(lang, W)
    raise KeyError(key)
