import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
IM='/tmp/claude-0/-home-user-Anestesia-y-Obesidad-ES-21/502ba37a-38d7-5840-85ea-e54864412c7c/images/'
FONT='/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf'
a=np.array(Image.open(IM+'15.jpg').convert('RGB'))
def dark_mask(rect,thr=110,it=3,extra=None):
    x0,y0,x1,y1=rect; reg=a[y0:y1,x0:x1].astype(int)
    m=((reg.max(2)<thr)).astype(np.uint8)*255
    m=cv2.dilate(m,np.ones((3,3),np.uint8),iterations=it)
    full=np.zeros(a.shape[:2],np.uint8); full[y0:y1,x0:x1]=m; return full
def erase(rects,thr=110,it=3):
    global a
    full=np.zeros(a.shape[:2],np.uint8)
    for r in rects: full|=dark_mask(r,thr,it)
    a=cv2.inpaint(a,full,5,cv2.INPAINT_TELEA)
def rect_fill(rect,color=None):
    global a
    x0,y0,x1,y1=rect
    if color is None: color=tuple(int(v) for v in np.median(a[y0-6:y0-2,x0:x1].reshape(-1,3),axis=0))
    a[y0:y1,x0:x1]=color
# 1) Panel 1: quitar «Catéter epidural» (texto y linea) y corregir «Aguja de Tuohy»
erase([(62,426,257,476)])
erase([(76,303,142,356)],thr=140)
# 3) Panel 3: quitar los dos «Catéter epidural»
erase([(908,452,982,500),(908,528,976,576)],thr=100)
seg_erase3=None
# 2) Panel 2
erase([(486,298,560,348)],thr=140)          # «Aguja epidural» (arriba)
erase([(494,440,570,492)],thr=110)
def seg_erase(p0,p1,width=3,thr=130):
    global a
    m=np.zeros(a.shape[:2],np.uint8); cv2.line(m,p0,p1,255,width)
    dk=(a.max(2)<thr).astype(np.uint8)*255
    mm=cv2.dilate(m&dk,np.ones((3,3),np.uint8),iterations=2)
    a=cv2.inpaint(a,mm,5,cv2.INPAINT_TELEA)
seg_erase((556,441),(661,384),5)
# separar la aguja espinal del catéter: quitar la punta de la aguja superior entre x 664 y 678
reg=a[354:368,664:679].astype(int)
isblue=(reg[:,:,2]>reg[:,:,0]+25)
m=(~isblue).astype(np.uint8)*255
full=np.zeros(a.shape[:2],np.uint8); full[354:368,664:679]=m
a=cv2.inpaint(a,full,6,cv2.INPAINT_TELEA)
seg_erase((979,462),(1073,462),6,110); seg_erase((1073,462),(1073,446),6,110); seg_erase((963,528),(1106,470),7,110)
pil=Image.fromarray(a); 
def text(x,base,t,size,anchor='ls',color=(15,15,15)):
    S=4; f=ImageFont.truetype(FONT,size*S); w=int(f.getlength(t))+48; h=int(size*S*1.5)
    m=Image.new('L',(w,h),0); ImageDraw.Draw(m).text((8,int(h*0.75)),t,font=f,fill=255,anchor='ls')
    m=m.resize((w//S,h//S),Image.LANCZOS); tw=f.getlength(t)/S
    px=x-tw/2 if anchor=='mm' else x
    pil.paste(Image.new('RGB',m.size,color),(int(px-2),int(base-m.height*0.75)),m)
text(108,327,'Aguja de',19,'mm'); text(108,349,'Tuohy',19,'mm')
text(490,313,'Aguja espinal',15); text(490,330,'(Whitacre',15); text(490,347,'o Quincke)',15)
text(490,455,'Aguja',17); text(490,472,'epidural',17)
d=ImageDraw.Draw(pil)
d.line((520,433,520,441),fill=(15,15,15),width=2)
text(498,505,'Catéter',17); text(498,522,'epidural',17)
d.line((566,497,662,388),fill=(15,15,15),width=2)
pil.save(IM+'15fix.png'); pil.crop((0,60,1376,768)).save(IM+'15fix_view.png')
pil.crop((480,285,720,540)).resize((960,1020),Image.LANCZOS).save(IM+'v2.png')
