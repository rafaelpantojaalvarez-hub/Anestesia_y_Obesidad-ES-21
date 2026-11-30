import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
IM='/tmp/claude-0/-home-user-Anestesia-y-Obesidad-ES-21/502ba37a-38d7-5840-85ea-e54864412c7c/images/'
FR='/usr/share/fonts/opentype/inter/Inter-Regular.otf'; FM='/usr/share/fonts/opentype/inter/Inter-Medium.otf'
def lay(pil,x,base,text,size,xs,color,font):
    f=ImageFont.truetype(font,size*4); w=int(f.getlength(text))+16; h=int(size*4*1.6)
    m=Image.new('L',(w,h),0); ImageDraw.Draw(m).text((8,int(h*0.75)),text,font=f,fill=255,anchor='ls')
    nw=max(1,int(w*xs/4)); nh=int(h/4); m=m.resize((nw,nh),Image.LANCZOS)
    pil.paste(Image.new('RGB',m.size,color),(int(x-2),int(base-nh*0.75)),m)
    return f.getlength(text)*xs/4
def line_fix(arr, rect, text, size, xs, color, dark_thr=150, font=FR, bold=False):
    x0,y0,x1,y1=rect; g=cv2.cvtColor(arr,cv2.COLOR_RGB2GRAY)
    m=(g[y0:y1,x0:x1]<dark_thr); ys=np.where(m.any(1))[0]; xs_=np.where(m.any(0))[0]
    bx=x0+xs_.min(); prof=m.sum(1); rows=np.where(prof>0.25*prof.max())[0]; base=y0+rows.max()+1
    mask=np.zeros(g.shape,np.uint8); mask[y0:y1,x0:x1]=cv2.dilate(m.astype(np.uint8)*255,np.ones((3,3),np.uint8),iterations=3)
    out=cv2.inpaint(arr,mask,6,cv2.INPAINT_TELEA)
    return out,(bx,base)
def apply(arr, jobs):
    for rect,text,size,xs,color,font in jobs:
        arr,(bx,base)=line_fix(arr,rect,text,size,xs,color,font=font)
        pil=Image.fromarray(arr); lay(pil,bx,base,text,size,xs,color,font); arr=np.array(pil)
    return arr
