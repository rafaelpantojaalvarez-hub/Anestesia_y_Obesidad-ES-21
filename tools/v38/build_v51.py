import sys, re, copy
sys.path.insert(0,'/tmp/claude-0/-home-user-Anestesia-y-Obesidad-ES-21/502ba37a-38d7-5840-85ea-e54864412c7c/scratchpad')
from ex2 import *
from gl import *
from pypdf import PdfReader, PdfWriter
S='/tmp/claude-0/-home-user-Anestesia-y-Obesidad-ES-21/502ba37a-38d7-5840-85ea-e54864412c7c/scratchpad/'
class Pg:
    def __init__(self,w,idx):
        self.p=w.pages[idx]; ct=self.p['/Contents'].get_object(); self.st=ct[0].get_object()
        fonts=self.p['/Resources']['/Font']
        self.cms={k[1:]:(cmap(fonts[k].get_object()) if '/ToUnicode' in fonts[k].get_object() else {}) for k in fonts}
        self.W={k[1:]:(parse_w(fonts[k].get_object()) if '/DescendantFonts' in fonts[k].get_object() else ({},1000)) for k in fonts}
        raw=self.st.get_data().decode('latin1'); self.pre=''; self.post=''
        mm=re.match(r'q\nq 1 0 0 1 72 769\.89 cm\n(.*?)\nQ\n(.*)\nQ\n\Z',raw,re.S)
        if mm: self.pre='q\n'; self.post=mm.group(2)+'\nQ\n'; raw='q 1 0 0 1 72 769.89 cm\n'+mm.group(1)+'\nQ\n'
        self.items=[i for i in explode(raw,'x',self.cms) if i['y'] is not None]
    def save(self,items):
        self.st.set_data((self.pre+'q 1 0 0 1 72 769.89 cm\n'+emit_items(items)+'\nQ\n'+self.post).encode('latin1'))
def emit_items(items):
    return '\n'.join(emit([it],dy=it.get('dy',0.0),dx=it.get('dx',0.0)) for it in items)
def sel(items,hi,lo,kind=None): return [i for i in items if hi>=i['y']>=lo and (kind is None or i['kind']==kind)]
def shifted(items,dy=0.0,dx=0.0):
    out=[]
    for i in items:
        j=dict(i); j['dy']=i.get('dy',0.0)+dy; j['dx']=i.get('dx',0.0)+dx; out.append(j)
    return out
def toks_of(pg,item):
    f=item['font'][1:]; arr=item['arr']
    return tparse(arr),f
def newitem(tmpl,toks,x,y):
    j=dict(tmpl); j['arr']=temit(toks); j['x']=x; j['y']=y; j.pop('dy',None); j.pop('dx',None); return j
def fix_paragraph(pg,items,y1,y2,cutA,cutB,hy):
    f=items[0]['font'][1:]; W,dw=pg.W[f]; cm=pg.cms[f]; size=items[0]['size']
    i1=[i for i in items if abs(i['y']-y1)<0.2][0]; i2=[i for i in items if abs(i['y']-y2)<0.2][0]
    t1=tparse(i1['arr']); t2=tparse(i2['arr'])
    s1,x1=tchars(t1,cm); a=s1.index(cutA); b=s1.index(cutB)
    # ultimo glifo del renglon 1: quitar el guion si hy
    keep1=t1[:x1[a]] if a>0 else []
    # conservar el espacio previo: usamos tokens hasta el caracter anterior a cutA (incluye espacio)
    part1=t1[:x1[a]]; part2=t1[x1[b]:]
    if hy:
        # quitar guion final (ultimo glifo)
        while part2 and part2[-1][0]=='k': part2=part2[:-1]
        part2=part2[:-1]
    mid=[('k',-250.0)] if cutA.startswith(',') else []
    full=tnorm(part1+mid+part2+t2) if hy else tnorm(part1+mid+part2+[('k',-250.0)]+t2)
    return i1,i2,full,W,dw,size
def fix_caption(pg,items,hi,lo,cutA,cutB,endmark):
    cl=sel(items,hi,lo,'txt'); f=cl[0]['font'][1:]; W,dw=pg.W[f]; cm=pg.cms[f]; size=cl[0]['size']
    # centro de referencia: renglon 2
    t2=tparse(cl[1]['arr']); c2=cl[1]['x']+twidth(t2,W,dw,size)/2
    maxw=max(twidth(tparse(c['arr']),W,dw,size) for c in cl)
    allt=[]
    for k,c in enumerate(cl):
        if k: allt.append(('k',-250.0))
        allt+=tparse(c['arr'])
    s,ix=tchars(allt,cm)
    a=s.index(cutA); b=s.index(cutB,a); e=s.index(endmark)+len(endmark)
    new=allt[:ix[a]]+allt[ix[b]:ix[e-1]+1]
    words=twords(tnorm(new))
    lines=[]; cur=[]
    for w_ in words:
        trial=tjoin(cur+[w_])
        if cur and twidth(trial,W,dw,size)>maxw+0.5: lines.append(cur); cur=[w_]
        else: cur=cur+[w_]
    lines.append(cur)
    out=[]
    for k,ln in enumerate(lines):
        tk=tjoin(ln); wd=twidth(tk,W,dw,size)
        out.append(newitem(cl[0],tk,c2-wd/2,cl[0]['y']-12.43*k))
    print('caption lines',len(lines),'maxw',round(maxw,1),'center',round(c2,1),[round(twidth(tjoin(l),W,dw,size),1) for l in lines])
    return cl,out
def run(lang,src,dst):
    w=PdfWriter(clone_from=src)
    if lang=='es':
        A,B,C=245,246,247   # 209, 210, 211 impresas (PDF 246,247,248)
    else:
        A,B,C=246,247,248
    pa=Pg(w,A); pb=Pg(w,B); pc=Pg(w,C)
    # ---------- pagina A: parrafo, pie de la figura 15.4, cuadro de imagenes
    items=pa.items
    if lang=='es':
        i1,i2,full,W,dw,size=fix_paragraph(pa,items,-172.97,-187.06,'con escenarios','las fases',True)
        cap_hi,cap_lo,cutA,cutB,endm=-460,-520,' generados',':','TIVA.'
        box_hi=-545
    else:
        i1,i2,full,W,dw,size=fix_paragraph(pa,items,-290.08,-304.18,', with','the phases',False)
        cap_hi,cap_lo,cutA,cutB,endm=-575,-640,' generated',':','TIVA.'
        box_hi=-660
    wfull=twidth(full,W,dw,size); avail=421.0
    print('parrafo ancho',round(wfull,1),'disp',avail)
    newp=[]
    if wfull<=avail: newp=[newitem(i1,full,i1['x'],i1['y'])]
    else:
        wl=twords(full); cur=[]; lines=[]
        for w_ in wl:
            if cur and twidth(tjoin(cur+[w_]),W,dw,size)>avail-(13 if not lines else 0): lines.append(cur); cur=[w_]
            else: cur.append(w_)
        lines.append(cur)
        newp=[newitem(i1,tjoin(lines[0]),i1['x'],i1['y'])]+[newitem(i2,tjoin(l),i2['x'],i2['y']-14.09*(k)) for k,l in enumerate(lines[1:])]
    capold,capnew=fix_caption(pa,items,cap_hi,cap_lo,cutA,cutB,endm)
    remove=[i for i in items if i in (i1,i2) or i in capold or i['y']<=box_hi]
    keepA=[i for i in items if i not in remove]
    pa.save(keepA+newp+capnew)
    # ---------- pagina B: borrar el resto del cuadro y subir
    itb=pb.items
    if lang=='es':
        delB=[i for i in itb if i['y']>=-103 and i['y']<0]       # vinetas y regla del cuadro
        top_ref=-152.52
    else:
        delB=[i for i in itb if i['y']>=-163 and i['y']<0]
        top_ref=-207.96
    rest=[i for i in itb if i not in delB]
    dy=top_ref+22.05    # sube hasta -22.05 (positivo)
    dy=-(-22.05-top_ref)  # = top_ref... sube (y aumenta)
    up=22.05+top_ref if False else (-22.05-top_ref)
    restup=[shifted([i],dy=up)[0] if i['y']<0 else i for i in rest]
    lastB=min(i['y'] for i in rest if i['y']<0)+up
    # ---------- pagina C: traer parte del contenido
    itc=pc.items
    bodyC=[i for i in itc if i['y']<0]
    pulled=[]
    if lang=='es':
        pulled=[i for i in bodyC if i['y']>=-35]       # 2 lineas del punto AmPRAEC
        dxp=-10.0; ystart=lastB-14.09
        pulledn=[]
        for k,i in enumerate(sorted(pulled,key=lambda z:-z['y'])):
            pulledn.append(shifted([i],dy=(ystart-14.09*k)-i['y'],dx=dxp)[0])
        remC=[i for i in itc if i not in pulled]
        firstrem=max(i['y'] for i in remC if i['y']<0)
        upC=-19.96-firstrem
    else:
        # vinetas completas
        groups=[]; cur=[]
        dashes=[i for i in bodyC if i['kind']=='txt' and abs(i['x']-18.55)<0.2 and i['text'].strip()=='–']
        starts=sorted([d['y'] for d in dashes],reverse=True)
        bounds=starts+[-10000]
        pulledn=[]; ypos=lastB-18.09; pulled=[]
        # bloques: [start_k, start_{k+1})
        for k in range(len(starts)):
            blk=[i for i in bodyC if starts[k]>=i['y']>bounds[k+1]+0.1 or (i['y']==starts[k])]
            blk=[i for i in bodyC if bounds[k]>=i['y']>bounds[k+1]]
            n=len(set(round(i['y'],1) for i in blk)); h=14.09*(n-1)
            if ypos-h<-668: break
            dyk=ypos-starts[k]
            pulledn+= [shifted([i],dy=dyk,dx=-10.0)[0] for i in blk]; pulled+=blk
            ypos=ypos-h-18.09
        remC=[i for i in itc if i not in pulled]
        firstrem=max(i['y'] for i in remC if i['y']<0 and i['kind']=='txt')
        upC=-19.96-firstrem
    remCup=[shifted([i],dy=upC)[0] if i['y']<0 else i for i in remC]
    print(lang,'sube B',round(up,2),'ultimo B',round(lastB,2),'traidos',len(pulled),'sube C',round(upC,2))
    pb.save(restup+pulledn)
    pc.save(remCup)
    w.write(dst); print(dst,len(w.pages))
if __name__=='__main__':
    run('es',sys.argv[1],S+'ES_v51t.pdf')
    run('en',sys.argv[2],S+'EN_v51t.pdf')
