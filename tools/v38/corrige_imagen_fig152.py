import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
IM='/tmp/claude-0/-home-user-Anestesia-y-Obesidad-ES-21/502ba37a-38d7-5840-85ea-e54864412c7c/images/'
im=Image.open(IM+'8.png').convert('RGB'); a=np.array(im); g=np.array(im.convert('L'))
FONT='/usr/share/fonts/opentype/inter/Inter-Regular.otf'
mask=np.zeros(g.shape,np.uint8)
def erase(x0,y0,x1,y1,thr=175,it=3):
    sub=(g[y0:y1,x0:x1]<thr).astype(np.uint8)*255
    mask[y0:y1,x0:x1]=cv2.dilate(sub,np.ones((3,3),np.uint8),iterations=it)
def textcolor(x0,y0,x1,y1):
    r=a[y0:y1,x0:x1].reshape(-1,3); gg=g[y0:y1,x0:x1].reshape(-1); return tuple(int(v) for v in np.median(r[gg<90],axis=0))
col=textcolor(985,225,1230,262)
erase(986,224,1005,246,it=1)            # "SI"
erase(984,548,1110,590)            # lineas o hipoventilacion duplicadas
erase(616,478,632,502,thr=200,it=2); erase(616,504,632,522,thr=200,it=2)   # marcas sueltas
out=cv2.inpaint(a,mask,6,cv2.INPAINT_TELEA)
pil=Image.fromarray(out); d=ImageDraw.Draw(pil)
f=ImageFont.truetype(FONT,100)
size=15.6
d.text((987,242),'Si',font=ImageFont.truetype(FONT,size),fill=col,anchor='ls')
d.text((987,566),'o hipoventilación',font=ImageFont.truetype(FONT,size),fill=textcolor(985,520,1230,550),anchor='ls')
pil=pil.crop((0,22,1264,722))
pil.save(IM+'8fix.png'); pil.convert('RGB').save(IM+'8.jpg',quality=95); print(pil.size,size)
