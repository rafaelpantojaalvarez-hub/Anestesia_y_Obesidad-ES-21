import sys, io
sys.path.insert(0,'/home/user/Anestesia_y_Obesidad-ES-21/tools/v38')
from ex import *
from pypdf import PdfReader, PdfWriter
from pypdf.generic import NameObject, DictionaryObject, DecodedStreamObject
from reportlab.pdfgen import canvas
from PIL import Image
S='/tmp/claude-0/-home-user-Anestesia-y-Obesidad-ES-21/502ba37a-38d7-5840-85ea-e54864412c7c/scratchpad/'
IMG='/tmp/claude-0/-home-user-Anestesia-y-Obesidad-ES-21/502ba37a-38d7-5840-85ea-e54864412c7c/images/7.jpg'
H=841.89; ORG=769.89
def build(src,dst,cx,imtop,box,capy,move_after=None):
    w=PdfWriter(clone_from=src); p=w.pages[234]
    ct=p['/Contents'].get_object(); st=ct[0].get_object()
    fonts=p['/Resources']['/Font']; cms={k[1:]:cmap(fonts[k].get_object()) for k in fonts}
    its=[i for i in explode(st.get_data().decode('latin1'),'x',cms) if not(i['kind']=='gfx' and i['y'] is None)]
    head=[i for i in its if i['kind']=='txt' and i['y']>0]
    def inbox(i): return box[0]>=i['y']>=box[1] and not (i['kind']=='txt' and ('FIGURA' in i['text'] or 'FIGURE' in i['text'] or 'elaborado' in i['text'] or 'prepared' in i['text']))
    wd=320.0; im=Image.open(IMG); ht=wd*im.height/im.width
    capbase=imtop-ht-15.0
    cap=[i for i in its if i['kind']=='txt' and capy[0]>=i['y']>=capy[1]]
    drop=[i for i in its if inbox(i) and i not in cap]
    moved=[i for i in its if move_after is not None and i['y']<=move_after]
    keep=[i for i in its if i not in drop and i not in cap and i not in moved]
    dyc=capbase-cap[0]['y']
    body=emit(keep)+'\n'+emit(cap,dy=dyc)
    st.set_data(('q 1 0 0 1 72 769.89 cm\n'+body+'\nQ\n').encode('latin1'))
    buf=io.BytesIO(); cv=canvas.Canvas(buf,pagesize=(595.28,H)); cv.drawImage(IMG,72+cx-wd/2,ORG+imtop-ht,wd,ht); cv.showPage(); cv.save(); buf.seek(0)
    p.merge_page(PdfReader(buf).pages[0])
    if moved:
        w.insert_blank_page(width=595.28,height=H,index=235); pg=w.pages[235]
        pg[NameObject('/Resources')]=DictionaryObject({NameObject('/Font'):p['/Resources']['/Font']})
        s2=DecodedStreamObject(); s2.set_data(('q 1 0 0 1 72 769.89 cm\n'+emit(head)+'\n'+emit(moved,dy=-30.0-moved[0]['y'])+'\nQ\n').encode('latin1'))
        pg[NameObject('/Contents')]=w._add_object(s2)
    print(dst,len(w.pages),'cap dy',round(dyc,1),'drop',len(drop),'moved',len(moved)); w.write(dst)
# cx relativo al origen cm (x=72)
build('Anestesia_y_Obesidad_ES_v42.pdf',S+'ES_v43t.pdf',230.0,-428.0,(-480,-620),(-620,-645))
build('Anesthesia_and_Obesity_EN_v42.pdf',S+'EN_v43t.pdf',220.0,-346.0,(-355,-495),(-495,-520),move_after=-570)
