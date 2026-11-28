import sys, io
sys.path.insert(0,'/home/user/Anestesia_y_Obesidad-ES-21/tools/v38')
from ex import *
from pypdf import PdfReader, PdfWriter
from pypdf.generic import NameObject, DictionaryObject, DecodedStreamObject
from reportlab.pdfgen import canvas
from PIL import Image
S='/tmp/claude-0/-home-user-Anestesia-y-Obesidad-ES-21/502ba37a-38d7-5840-85ea-e54864412c7c/scratchpad/'
IMG='/tmp/claude-0/-home-user-Anestesia-y-Obesidad-ES-21/502ba37a-38d7-5840-85ea-e54864412c7c/images/8.jpg'
H=841.89; ORG=769.89
def build(src,dst,imtop,box,capy,cx=230.0,move_after=None):
    w=PdfWriter(clone_from=src); p=w.pages[244]
    ct=p['/Contents'].get_object(); st=ct[0].get_object()
    fonts=p['/Resources']['/Font']; cms={k[1:]:cmap(fonts[k].get_object()) for k in fonts}
    its=[i for i in explode(st.get_data().decode('latin1'),'x',cms) if not(i['kind']=='gfx' and i['y'] is None)]
    head=[i for i in its if i['kind']=='txt' and i['y']>0]
    wd=434.0; im=Image.open(IMG); ht=wd*im.height/im.width
    cap=[i for i in its if i['kind']=='txt' and capy[0]>=i['y']>=capy[1]]
    drop=[i for i in its if box[0]>=i['y']>=box[1] and i not in cap]
    dyc=(imtop-ht-15.0)-cap[0]['y']
    moved=[i for i in its if move_after is not None and i['y']<=move_after]
    below=[i for i in its if i['y'] is not None and i['y']<capy[1] and i not in moved and i not in drop]
    keep=[i for i in its if i not in drop and i not in cap and i not in moved and i not in below]
    body=emit(keep)+'\n'+emit(cap,dy=dyc)+'\n'+emit(below,dy=(dyc if move_after is not None else 0.0))
    st.set_data(('q 1 0 0 1 72 769.89 cm\n'+body+'\nQ\n').encode('latin1'))
    buf=io.BytesIO(); cv=canvas.Canvas(buf,pagesize=(595.28,H)); cv.drawImage(IMG,72+cx-wd/2,ORG+imtop-ht,wd,ht); cv.showPage(); cv.save(); buf.seek(0)
    p.merge_page(PdfReader(buf).pages[0])
    if moved:
        w.insert_blank_page(width=595.28,height=H,index=245); pg=w.pages[245]
        pg[NameObject('/Resources')]=DictionaryObject({NameObject('/Font'):p['/Resources']['/Font']})
        s2=DecodedStreamObject(); s2.set_data(('q 1 0 0 1 72 769.89 cm\n'+emit(head)+'\n'+emit(moved,dy=-30.0-moved[0]['y'])+'\nQ\n').encode('latin1'))
        pg[NameObject('/Contents')]=w._add_object(s2)
    print(dst,len(w.pages),'ht',round(ht,1),'cap dy',round(dyc,1),'drop',len(drop),'moved',len(moved),'below',len(below)); w.write(dst)
# ES: caja 15.2 entre -90.8 y -217.2 ; pie -232/-244 ; el resto (fig 15.3) no se mueve
build('Anestesia_y_Obesidad_ES_v45.pdf',S+'ES_v46t.pdf',-76.0,(-80,-218),(-225,-250))
# EN: caja -284..-410.4 ; pie -425/-437.7 ; parrafo y 15.10 debajo
build('Anesthesia_and_Obesity_EN_v45.pdf',S+'EN_v46t.pdf',-290.0,(-280,-412),(-420,-445),move_after=-570)
