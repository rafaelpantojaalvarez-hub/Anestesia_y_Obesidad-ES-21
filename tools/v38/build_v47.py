import sys, io
sys.path.insert(0,'/tmp/claude-0/-home-user-Anestesia-y-Obesidad-ES-21/502ba37a-38d7-5840-85ea-e54864412c7c/scratchpad')
from ex2 import *
from pypdf import PdfReader, PdfWriter
from reportlab.pdfgen import canvas
from PIL import Image
S='/tmp/claude-0/-home-user-Anestesia-y-Obesidad-ES-21/502ba37a-38d7-5840-85ea-e54864412c7c/scratchpad/'
IMG='/tmp/claude-0/-home-user-Anestesia-y-Obesidad-ES-21/502ba37a-38d7-5840-85ea-e54864412c7c/images/9.jpg'
H=841.89; ORG=769.89
def build(src,dst,pi,imtop,box,capy,extra_up=0.0,cx=230.0):
    w=PdfWriter(clone_from=src); p=w.pages[pi]
    ct=p['/Contents'].get_object(); st=ct[0].get_object()
    fonts=p['/Resources']['/Font']; cms={k[1:]:(cmap(fonts[k].get_object()) if '/ToUnicode' in fonts[k].get_object() else {}) for k in fonts}
    raw=st.get_data().decode('latin1'); pre=''; post=''
    import re as _re
    mm=_re.match(r'q\nq 1 0 0 1 72 769\.89 cm\n(.*?)\nQ\n(.*)\nQ\n\Z',raw,_re.S)
    if mm:
        pre='q\n'; post=mm.group(2)+'\nQ\n'; raw='q 1 0 0 1 72 769.89 cm\n'+mm.group(1)+'\nQ\n'
    its=[i for i in explode(raw,'x',cms) if i['y'] is not None]
    wd=434.0; ht=wd*Image.open(IMG).height/Image.open(IMG).width
    cap=[i for i in its if i['kind']=='txt' and capy[0]>=i['y']>=capy[1]]
    drop=[i for i in its if box[0]>=i['y']>=box[1] and i not in cap]
    below=[i for i in its if i['y']<capy[1] and i not in drop]
    keep=[i for i in its if i not in drop and i not in cap and i not in below]
    dyc=(imtop-ht-15.0)-cap[0]['y']
    body=emit(keep)+'\n'+emit(cap,dy=dyc)+'\n'+emit(below,dy=(dyc+extra_up if below else 0))
    st.set_data((pre+'q 1 0 0 1 72 769.89 cm\n'+body+'\nQ\n'+post).encode('latin1'))
    buf=io.BytesIO(); cv=canvas.Canvas(buf,pagesize=(595.28,H)); cv.drawImage(IMG,72+cx-wd/2,ORG+imtop-ht,wd,ht); cv.showPage(); cv.save(); buf.seek(0)
    p.merge_page(PdfReader(buf).pages[0])
    print(dst,len(w.pages),'ht',round(ht,1),'dyc',round(dyc,1),'drop',len(drop),'cap',len(cap),'below',len(below)); w.write(dst)
build('Anestesia_y_Obesidad_ES_v46.pdf',S+'ES_v47t.pdf',244,-405.0,(-410,-548),(-555,-600))
build('Anesthesia_and_Obesity_EN_v46.pdf',S+'EN_v47t.pdf',246,-8.0,(-2,-140),(-145,-175),extra_up=14.0)
