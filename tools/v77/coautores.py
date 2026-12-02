# -*- coding: utf-8 -*-
# v77: hoja de coautores (página 4) con el Dr. Paul Barach en primer lugar.
# Uso: python3 -I coautores.py LANG src.pdf dst.pdf
import sys, io
from pypdf import PdfReader, PdfWriter
from PIL import Image
from reportlab.pdfgen import canvas
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.enums import TA_JUSTIFY, TA_LEFT
from reportlab.platypus import Paragraph
from reportlab.lib.utils import ImageReader
lang, src, dst = sys.argv[1:4]
FD = '/tmp/claude-0/-home-user-Anestesia-y-Obesidad-ES-21/502ba37a-38d7-5840-85ea-e54864412c7c/scratchpad/fonts/'
for n, f in (('Pag','pagella-regular'),('PagI','pagella-italic'),('PagB','pagella-bold'),('Her','heros-bold')):
    pdfmetrics.registerFont(TTFont(n, FD+f+'.ttf'))
pdfmetrics.registerFontFamily('Pag', normal='Pag', italic='PagI', bold='PagB', boldItalic='PagB')
H = 841.89; W = 595.28
SC = float(sys.argv[4]) if len(sys.argv) > 4 else 0.82
PW, PH = 99.62401*SC, 124.53002*SC
PX = 86.575; TX = 211.932; TW = 511.0-TX
BLUE = (.102, .2, .322)

# --- fotos de la página original
r = PdfReader('/home/user/Anestesia_y_Obesidad-ES-21/Anesthesia_and_Obesity_EN_v76.pdf'); pg = r.pages[3]  # fotos de la edición EN (mismas en ambos libros)
imgs = {i.name.replace('.jpg','').replace('.png',''): i.image.convert('RGB') for i in pg.images}
keys = sorted(imgs)
ph = [Image.open('/home/user/Anestesia_y_Obesidad-ES-21/tools/v77/barach.png').convert('RGB')]
b = ph[0]; b = b.crop((8, 0, 264, 320))   # 4:5 centrado en el rostro
photos = [b] + [imgs[k] for k in keys]
assert len(photos) == 4, keys

ES = dict(head='COAUTORES', names=['Dr. Paul Barach', 'Dra. Lilia Esther\nRamírez Plascencia', 'Dr. Ashish Sinha', 'Dr. Ricardo Alejandrino'],
 bul=[[
  'Anestesiólogo con doble certificación en Anestesiología y Medicina Crítica; residencia y becas en el Massachusetts General Hospital (Harvard); MD y MPH, Universidad Hebrea de Jerusalén; FRCS (Edimburgo).',
  'Profesor de la Thomas Jefferson University (Filadelfia); profesor visitante de la Universidad Técnica de Múnich y profesor honorario en Imperial College London y otras instituciones.',
  'Presidente de la Junta de Acreditación de APHEA; experto en seguridad del paciente, factores humanos, simulación e IA en salud.',
  'Exdirector de calidad de la Universidad de Miami; más de 300 artículos publicados.'],
 ['Médica anestesióloga egresada de la Universidad de Guadalajara, Centro Universitario de Ciencias de la Salud (CUCS).',
  'Adscrita desde 2015 a la Unidad de Cirugía Bariátrica y Metabólica del Hospital Civil Nuevo «Dr. Juan I. Menchaca», en el programa de Cirugía Bariátrica y Anestesiología.',
  'Experta en anestesia libre de opioides, anestesia total intravenosa y manejo perioperatorio del paciente con obesidad.',
  'Conferencista nacional e internacional en más de siete países de Latinoamérica.'],
 ['Experto estadounidense en anestesia y obesidad, autor o coautor de más de 150 publicaciones.',
  'Editor de la obra <i>Anesthesia in the Obese Patient</i>, de Oxford University Press (Reino Unido).',
  'Ha dictado más de 700 conferencias a colegas en más de 60 países.',
  'Profesor de la Universidad Touro, en Nueva York.'],
 ['Médico anestesiólogo, miembro del Núcleo de Ecografía Perioperatoria de la Sociedad Brasileña de Anestesiología.',
  'Instructor del Centro de Enseñanza de Anestesiología del Hospital Universitario Cajuru, en Curitiba (Paraná), y de la Santa Casa de São Paulo (São Paulo).',
  'Anestesiólogo del Hospital San Marcelino Champagnat, en Curitiba (Paraná).']],
 copy=['<i>Anestesia y obesidad. Tratado integral del manejo anestésico perioperatorio, evolución de la cirugía bariátrica y metabólica, y nuevas terapias farmacológicas con péptidos para el tratamiento de la obesidad.</i> Nueva edición.',
  '© Rafael de Jesús Pantoja Álvarez, 2026.',
  'Obra anterior del autor: <i>Anestesia y obesidad. Manual práctico de anestesiología para cirugía bariátrica</i> (S.C.A.R.E., Bogotá, 2015).',
  'Editorial: [por definir]. ISBN: [por definir].',
  'La medicina cambia con rapidez. Las dosis, indicaciones y recomendaciones de este libro reflejan la literatura disponible en octubre de 2026 y deben contrastarse con la ficha técnica de cada fármaco y con las guías vigentes. Las prácticas identificadas como experiencia del autor no sustituyen a las recomendaciones basadas en evidencia.',
  'Todos los derechos reservados.'])
EN = dict(head='COAUTHORS', names=['Dr. Paul Barach', 'Dr. Lilia Esther\nRamírez Plascencia', 'Dr. Ashish Sinha', 'Dr. Ricardo Alejandrino'],
 bul=[[
  'Anesthesiologist, dual board certified in Anesthesiology and Critical Care Medicine; residency and fellowships at Massachusetts General Hospital (Harvard); MD and MPH, Hebrew University of Jerusalem; FRCS (Edinburgh).',
  'Professor at Thomas Jefferson University (Philadelphia); Visiting Professor at the Technical University of Munich and Honorary Professor at Imperial College London and other institutions.',
  'Chair of the APHEA Board of Accreditation; expert in patient safety, human factors, simulation, and AI in health.',
  'Former Chief Quality Officer at the University of Miami; more than 300 published papers.'],
 ['Anesthesiologist, graduate of the Universidad de Guadalajara, Centro Universitario de Ciencias de la Salud (CUCS).',
  'Attached since 2015 to the Bariatric and Metabolic Surgery Unit of the Hospital Civil Nuevo “Dr. Juan I. Menchaca,” in the Bariatric Surgery and Anesthesiology program.',
  'Expert in opioid-free anesthesia, total intravenous anesthesia, and perioperative management of the patient with obesity.',
  'National and international speaker in more than seven countries of Latin America.'],
 ['American expert in anesthesia and obesity, author or coauthor of more than 150 publications.',
  'Editor of <i>Anesthesia in the Obese Patient</i>, published by Oxford University Press (United Kingdom).',
  'Has delivered more than 700 lectures to colleagues in more than 60 countries.',
  'Professor at Touro University, New York.'],
 ['Anesthesiologist, member of the Perioperative Ultrasound Core (Núcleo de Ecografia Perioperatória) of the Brazilian Society of Anesthesiology.',
  'Instructor at the Anesthesiology Teaching Center of the Hospital Universitário Cajuru, in Curitiba (Paraná), and at the Santa Casa de São Paulo (São Paulo).',
  'Anesthesiologist at the Hospital San Marcelino Champagnat, in Curitiba (Paraná).']],
 copy=['<i>Anesthesia and Obesity. Comprehensive Treatise on Perioperative Anesthetic Management, the Evolution of Bariatric and Metabolic Surgery, and New Peptide-Based Drug Therapies for the Treatment of Obesity.</i> New edition.',
  '© Rafael de Jesús Pantoja Álvarez, 2026.',
  'Author’s previous work: <i>Anestesia y obesidad. Manual práctico de anestesiología para cirugía bariátrica</i> (S.C.A.R.E., Bogotá, 2015).',
  'Publisher: [to be defined]. ISBN: [to be defined].',
  'Medicine changes rapidly. The doses, indications, and recommendations in this book reflect the literature available in October 2026 and must be checked against the prescribing information of each drug and against current guidelines. Practices identified as the author’s experience do not replace evidence-based recommendations.',
  'All rights reserved.'])
L = ES if lang == 'es' else EN
st = ParagraphStyle('b', fontName='Pag', fontSize=9.6, leading=11.9, alignment=TA_LEFT, leftIndent=10.4, bulletIndent=0, spaceAfter=2.6, bulletFontName='Pag')
cs = ParagraphStyle('c', fontName='Pag', fontSize=8.9664, leading=11.2, alignment=TA_JUSTIFY, spaceAfter=4)
buf = io.BytesIO(); c = canvas.Canvas(buf, pagesize=(W, H))
c.setFillColorRGB(.2, .4, .6); c.setFont('Her', 10.9589)
c.drawCentredString(W/2, H-33, L['head'])
y = H - 58   # techo de la primera foto
for k in range(4):
    paras = [Paragraph(t, st, bulletText='–') for t in L['bul'][k]]
    th = 0
    for p_ in paras:
        w_, h_ = p_.wrap(TW, 1000); th += h_ + 2.6
    cap = L['names'][k].split('\n')
    blk = PH + 8 + 14.226*len(cap)
    # foto
    buf_i = io.BytesIO(); photos[k].save(buf_i, 'JPEG', quality=92); buf_i.seek(0)
    c.drawImage(ImageReader(buf_i), PX, y-PH, PW, PH)
    c.setFillColorRGB(*BLUE); c.setFont('Her', 8.9664)
    cx = PX + PW/2
    for j, ln in enumerate(cap):
        c.drawCentredString(cx, y-PH-8-9-14.226*j, ln)
    ty = y - 9
    for p_ in paras:
        w_, h_ = p_.wrap(TW, 1000); p_.drawOn(c, TX, ty-h_); ty -= h_ + 2.6
    y -= max(blk, th + 9) + 9
cy = y - 2
c.setFillColorRGB(0, 0, 0)
for t in L['copy']:
    p_ = Paragraph(t, cs); w_, h_ = p_.wrap(411.0, 1000); p_.drawOn(c, 76.6, cy-h_); cy -= h_ + 4
print('copy termina en y_top =', H - cy, '(límite ~748)')
c.save()
new = PdfReader(io.BytesIO(buf.getvalue())).pages[0]
w = PdfWriter(clone_from=src)
w.insert_page(new, 3)
w.remove_page(4)
w.write(dst); print('ok', dst, len(w.pages))
