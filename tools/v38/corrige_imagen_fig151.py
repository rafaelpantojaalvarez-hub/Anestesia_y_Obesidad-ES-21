import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
IM='/tmp/claude-0/-home-user-Anestesia-y-Obesidad-ES-21/502ba37a-38d7-5840-85ea-e54864412c7c/images/'
im=Image.open(IM+'7.png').convert('RGB'); a=np.array(im); g=np.array(im.convert('L'))
FONT='/usr/share/fonts/opentype/inter/Inter-Regular.otf'
def baseline(x0,y0,x1,y1):
    m=(g[y0:y1,x0:x1]<120).sum(1); mx=m.max(); rows=np.where(m>0.22*mx)[0]; return y0+rows.max()+1
def textcolor(x0,y0,x1,y1):
    r=a[y0:y1,x0:x1].reshape(-1,3); gg=g[y0:y1,x0:x1].reshape(-1); return tuple(int(v) for v in np.median(r[gg<90],axis=0))
# (rect para borrar, lista de (texto, x, y_base, tamaño)) ; la linea de referencia da base/color
blocks=[]
def blk(rects,lines,colbox): blocks.append((rects,lines,colbox))
# via aerea
b1=baseline(259,1034,446,1066); b2=b1+37; b3=b1+74
blk([(255,1028,452,1068),(255,1068,437,1108),(255,1104,535,1142)],[('macroglosia,',260,b1,29),('hipertrofia',260,b2,29),('amigdalina)',260,b3,29)],(259,1108,524,1136))
# ventilacion: solo linea 2 (v4)
v4=baseline(2060,961,2222,984)
blk([(2055,958,2275,996)],[('duración)',2060,v4,32)],(2060,919,2325,958))
# analgesia
a1=baseline(2058,1077,2306,1100); 
blk([(2050,1070,2395,1190)],[('(catéter epidural o',2059,a1+0,31),('bloqueos nerviosos)',2059,a1+38,31)],(2058,1077,2306,1116))
# recuperacion
r1=baseline(2059,1292,2386,1318)
blk([(2052,1286,2400,1336),(2052,1338,2300,1374)],[('(SAOS, monitorización)',2059,r1-3,34)],(2059,1292,2386,1331))
# comorbilidades
c2=baseline(260,1304,586,1330)
blk([(255,1300,600,1348)],[('DM2, hígado graso)',261,c2,35)],(260,1304,586,1342))

FONTB='/usr/share/fonts/opentype/inter/Inter-Bold.otf'
def cond(t,fontpath,S,targetw):
    f=ImageFont.truetype(fontpath,S); return targetw/f.getlength(t)
def bboxd(x0,y0,x1,y1,thr=110):
    m=g[y0:y1,x0:x1]<thr; ys=np.where(m.any(1))[0]; xs=np.where(m.any(0))[0]; return (x0+xs.min(),y0+ys.min(),x0+xs.max(),y0+ys.max())
# SAO -> SAOS (lineas rehechas)
extra=[]   # (rects, texto, x, base, S, xs, fontpath, color_box, center)
# Sueno / SAO  (negrita): se rehace solo la palabra SAO
bs=bboxd(1590,498,1700,531); wS=bs[2]-bs[0]
extra.append(([(1588,494,1700,534)],'SAOS',bs[0],bs[3],38,(wS+30)/ImageFont.truetype(FONTB,38).getlength('SAOS'),FONTB,(1445,496,1678,531),False))
# Intermedio: "SAO leve, asma"
bi=bboxd(780,845,1130,892); cxi=(bi[0]+bi[2])/2; wi=bi[2]-bi[0]
xi=wi/ImageFont.truetype(FONT,38).getlength('SAO leve, asma')
extra.append(([(775,842,1135,894)],'SAOS leve, asma',cxi,bi[3]-8,38,xi,FONT,(780,845,1130,892),True))
# Alto: "SAO moderada-severa,"
ba=bboxd(745,1120,1160,1168); wa=ba[2]-ba[0]
xa=wa/ImageFont.truetype(FONT,38).getlength('SAO moderada-severa,')
extra.append(([(745,1118,1160,1168)],'SAOS moderada-severa,',(ba[0]+ba[2])/2,ba[3]-8,38,xa*0.955,FONT,(745,1120,1160,1166),True))
# Comorbilidades: "(SAO, asma, HTA,"
bc=bboxd(250,1254,596,1300); cbase=baseline(250,1254,596,1300)
extra.append(([(250,1252,598,1302)],'(SAOS, asma, HTA,',258,cbase-8,35,0.93,FONT,(250,1254,596,1300),False))
print('bbox sueno',bs,'inter',bi,'alto',ba,'comorb',bc,cbase)
mask2=np.zeros(g.shape,np.uint8)
for rects,*_ in extra:
    for (x0,y0,x1,y1) in rects:
        sub=(g[y0:y1,x0:x1]<175).astype(np.uint8)*255
        mask2[y0:y1,x0:x1]=cv2.dilate(sub,np.ones((3,3),np.uint8),iterations=3)
out=a.copy()
out=cv2.inpaint(out,mask2,6,cv2.INPAINT_TELEA)
for rects,lines,cb in blocks:
    col=textcolor(*cb)
    mask=np.zeros(g.shape,np.uint8)
    for (x0,y0,x1,y1) in rects:
        sub=(g[y0:y1,x0:x1]<175).astype(np.uint8)*255
        mask[y0:y1,x0:x1]=cv2.dilate(sub,np.ones((3,3),np.uint8),iterations=3)
    out=cv2.inpaint(out,mask,6,cv2.INPAINT_TELEA)
pil=Image.fromarray(out); d=ImageDraw.Draw(pil)
for rects,lines,cb in blocks:
    col=textcolor(*cb)
    for t,x,y,s in lines: d.text((x,y),t,font=ImageFont.truetype(FONT,s),fill=col,anchor='ls')
for rects,t,x,base,S,xs,fp,cb,center in extra:
    col=textcolor(*cb); f=ImageFont.truetype(fp,S); tw=f.getlength(t)
    w0=int(tw)+16; h0=int(S*1.7)
    lay=Image.new('L',(w0*4,h0*4),0); dd=ImageDraw.Draw(lay)
    dd.text((8,int(h0*4*0.75)),t,font=ImageFont.truetype(fp,S*4),fill=255,anchor='ls')
    nw=max(1,int(w0*xs)); lay=lay.resize((nw,h0),Image.LANCZOS)
    px=int(x-tw*xs/2) if center else int(x)
    solid=Image.new('RGB',lay.size,col)
    pil.paste(solid,(px-2,int(base-h0*0.75)),lay)
pil.save(IM+'7fix.png'); print('ok')
