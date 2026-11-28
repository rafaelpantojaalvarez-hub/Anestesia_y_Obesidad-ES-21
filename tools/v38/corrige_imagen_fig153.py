import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
IM='/tmp/claude-0/-home-user-Anestesia-y-Obesidad-ES-21/502ba37a-38d7-5840-85ea-e54864412c7c/images/'
im=Image.open(IM+'9.png').convert('RGB'); a=np.array(im); g=np.array(im.convert('L'))
FONT='/usr/share/fonts/opentype/inter/Inter-Regular.otf'
FONTM='/usr/share/fonts/opentype/inter/Inter-Medium.otf'
def bbox(r,thr=120):
    x0,y0,x1,y1=r; m=g[y0:y1,x0:x1]<thr; ys=np.where(m.any(1))[0]; xs=np.where(m.any(0))[0]
    return (x0+xs.min(),y0+ys.min(),x0+xs.max(),y0+ys.max())
def baseline(r):
    x0,y0,x1,y1=r; m=(g[y0:y1,x0:x1]<120).sum(1); rows=np.where(m>0.25*m.max())[0]; return y0+rows.max()+1
def color(r):
    x0,y0,x1,y1=r; px=a[y0:y1,x0:x1].reshape(-1,3); gg=g[y0:y1,x0:x1].reshape(-1); return tuple(int(v) for v in np.median(px[gg<90],axis=0))
def fit(ref,S):  # factor de compresion horizontal para igualar anchura de una cadena de referencia
    f=ImageFont.truetype(FONT,S); return (ref[1])/f.getlength(ref[0])
# --- referencias de anchura (texto real sin errores)
bR=bbox((295,286,600,310)); wR=bR[2]-bR[0]            # "Riesgo cardiovascular y metabólico"
xsBig=wR/ImageFont.truetype(FONT,19).getlength('Riesgo cardiovascular y metabólico')
bS=bbox((295,176,420,194)); wS=bS[2]-bS[0]            # "family history)"
xsSmall=wS/ImageFont.truetype(FONT,16).getlength('family history)')
bO=bbox((225,640,330,660)); wO=bO[2]-bO[0]            # "Seguridad"? (zona objetivos)
print('xs',xsBig,xsSmall,wR,wS)
mask=np.zeros(g.shape,np.uint8)
def erase(r,thr=170,it=3):
    x0,y0,x1,y1=r; sub=(g[y0:y1,x0:x1]<thr).astype(np.uint8)*255; mask[y0:y1,x0:x1]=cv2.dilate(sub,np.ones((3,3),np.uint8),iterations=it)
jobs=[]  # (rect_borrar, [(texto,x,base,S,xs,centrado)], rect_color)
def job(rects,lines,col): jobs.append((rects,lines,col))
# A) Evaluacion integral
bA1=baseline((295,153,420,176)); bA2=baseline((295,177,420,195))
job([(295,153,420,176),(295,176,420,196)],[('(historia pediátrica',297,bA1,16,xsSmall),('y familiar)',297,bA2,16,xsSmall)],(295,153,420,196))
# B) Riesgo respiratorio
bB1=baseline((295,233,420,252)); bB2=baseline((295,254,420,274))
job([(295,230,420,252),(295,252,420,276)],[('(STOP pediátrico,',297,bB1,16,xsSmall),('SpO₂: oxímetro)',297,bB2,16,xsSmall)],(295,230,420,276))
# C) cardiovascular / metabolico
bC1=baseline((295,286,600,312)); bC2=baseline((295,320,600,346))
job([(295,284,600,312),(295,318,600,346)],[('Riesgo cardiovascular',297,bC1,19,xsBig,1),('Riesgo metabólico',297,bC2,19,xsBig,1)],(295,286,600,312))
# D) step-down
bD=baseline((1160,214,1290,244))
job([(1160,214,1290,244)],[('(unidad intermedia)',1166,bD,16,xsSmall)],(1160,214,1290,244))
# E) planificacion del alta
bE1=baseline((1162,344,1358,366)); bE2=baseline((1162,366,1358,390))
job([(1162,344,1358,390)],[('(planificación',1166,bE1,16,xsSmall),('del alta)',1166,bE2,16,xsSmall)],(1162,344,1358,390))
# F) criterios de alta
bF=baseline((1160,414,1345,440))
job([(1160,414,1345,440)],[('(para ir a casa)',1166,bF,16,xsSmall)],(1160,414,1345,440))
# G) objetivos: segunda "Analgesia efectiva"
bG1=baseline((1140,634,1235,658)); bG2=baseline((1140,658,1235,682))
job([(1140,634,1235,682)],[('Prevención',-1187,bG1,19,xsBig,1),('de NVPO',-1187,bG2,19,xsBig,1)],(1290,630,1430,662))
# H) PONV -> NVPO en la fila de posoperatorio
fH=ImageFont.truetype(FONTM,20.5); xsH=44/fH.getlength('NVPO')
job([(1369,262,1420,286)],[('NVPO',1372,280,20.5,xsH,1)],(1369,262,1420,286))
out=a.copy()
for rects,lines,col in jobs:
    for r in rects: erase(r)
out=cv2.inpaint(out,mask,6,cv2.INPAINT_TELEA)
pil=Image.fromarray(out).convert('RGBA')
for rects,lines,col in jobs:
    c=color(col)
    for ln in lines:
        t,x,base,S,xs=ln[:5]; FF=FONTM if len(ln)>5 else FONT
        f=ImageFont.truetype(FF,S*1.0)
        w0=int(f.getlength(t))+8; h0=int(S*1.6)
        lay=Image.new('L',(w0*4,h0*4),0); d=ImageDraw.Draw(lay); f4=ImageFont.truetype(FF,S*4)
        d.text((4*2,int(h0*4*0.75)),t,font=f4,fill=255,anchor='ls')
        nw=max(1,int(w0*4*xs/4)); lay=lay.resize((nw,h0),Image.LANCZOS)
        tw=f.getlength(t)*xs
        px=x if x>0 else int(-x-tw/2)-2
        solid=Image.new('RGBA',lay.size,c+(255,)); solid.putalpha(lay)
        pil.alpha_composite(solid,(0,0)) if False else pil.paste(solid,(int(px-2),int(base-h0*0.75)),solid)
pil=pil.convert('RGB'); pil.save(IM+'9fix.png')
pil.crop((0,56,1440,688)).save(IM+'9.jpg',quality=95); print('ok')
