import sys, re
sys.path.insert(0,'/tmp/claude-0/-home-user-Anestesia-y-Obesidad-ES-21/502ba37a-38d7-5840-85ea-e54864412c7c/scratchpad')
from ex2 import explode, emit
from dec import cmap
from gl import *
from pypdf import PdfReader, PdfWriter
HY=('-','‐','­')
class Page:
    def __init__(self,w,idx):
        self.idx=idx; self.p=w.pages[idx]; ct=self.p['/Contents'].get_object(); self.st=ct[0].get_object() if isinstance(ct,list) else ct
        fonts=self.p['/Resources']['/Font']
        self.cm={k[1:]:(cmap(fonts[k].get_object()) if '/ToUnicode' in fonts[k].get_object() else {}) for k in fonts}
        self.W={k[1:]:(parse_w(fonts[k].get_object()) if '/DescendantFonts' in fonts[k].get_object() else ({},1000.0)) for k in fonts}
        self.rev={}
        for f,cm in self.cm.items():
            r={}
            for g,c in cm.items(): r.setdefault(c,g)
            self.rev[f]=r
        raw=self.st.get_data().decode('latin1'); self.pre=''; self.post=''
        k=raw.find('q 1 0 0 1 72 769.89 cm')
        self.pre=raw[:k]; rest=raw[k:]
        m=rest.find('\nQ\n q /fzFrm0 Do Q')
        if m>=0: body=rest[:m+3]; self.post=rest[m+3:]
        else: body=rest
        raw=body
        self.items=[i for i in explode(raw,'x',self.cm) if i['y'] is not None]
        for i in self.items: i['dy']=0.0; i['dx']=0.0
    # ---- geometry helpers
    def Y(self,i): return i['y']+i['dy']
    def X(self,i): return i['x']+i['dx']
    def lines(self):
        txt=[i for i in self.items if i['kind']=='txt' and not i.get('gone')]
        ys=sorted(set(round(self.Y(i),1) for i in txt),reverse=True)
        out=[]
        for y in ys:
            its=sorted([i for i in txt if abs(self.Y(i)-y)<0.3],key=self.X)
            out.append((y,its))
        return out
    def ltext(self,its): return ''.join(i['text'] for i in its)
    def find_line(self,prefix,after=None):
        for y,its in self.lines():
            if after is not None and y>=after-0.01: continue
            if self.ltext(its).strip().startswith(prefix): return y
        raise KeyError(prefix)
    def width(self,toks,f,size): W,dw=self.W[f]; return twidth(toks,W,dw,size)
    def save(self):
        out=[]
        for it in self.items:
            if it.get('gone'): continue
            out.append(emit([it],dy=it['dy'],dx=it['dx']))
        self.st.set_data((self.pre+'q 1 0 0 1 72 769.89 cm\n'+'\n'.join(out)+'\nQ\n'+self.post).encode('latin1'))
    # ---- shifting
    def shift_below(self,y,dy):
        for i in self.items:
            if not i.get('gone') and self.Y(i)<y-0.01: i['dy']+=dy
    # ---- delete items in y range
    def del_lines(self,y_hi,y_lo,shift=True,keep_gap=None):
        sel=[i for i in self.items if not i.get('gone') and y_lo-0.3<=self.Y(i)<=y_hi+0.3]
        for i in sel: i['gone']=True
        if shift:
            below=[i for i in self.items if not i.get('gone') and self.Y(i)<y_lo-0.3]
            if below:
                yn=max(self.Y(i) for i in below if i['kind']=='txt')
                self.shift_below(y_lo-0.3,y_hi-yn)
        return len(sel)
    # ---- paragraph model
    def para_words(self,y_first,n_lines,marker_x=None):
        ls=[l for l in self.lines() if l[0]<=y_first+0.3][:n_lines]
        words=[]; meta=dict(ys=[l[0] for l in ls],xs=[],R=0.0)
        for k,(y,its) in enumerate(ls):
            if marker_x is not None: its=[i for i in its if not (i['text'].strip()=='–' and self.X(i)<=marker_x+0.5)]
            meta['xs'].append(self.X(its[0]))
            lw=[]; prev_end=None
            for it in its:
                f=it['font'][1:]; toks=tparse(it['arr']); cm=self.cm[f]
                cur=[]
                x0=self.X(it)
                if prev_end is not None and lw and x0-prev_end>0.8 and not cur:
                    lw.append(None)  # separador de palabra entre items
                for t in toks:
                    if t[0]=='k' and t[1]<-150:
                        if cur: lw.append(dict(f=f,size=it['size'],fill=it['fill'],toks=cur)); cur=[]
                        lw.append(None)
                    else: cur.append(t)
                if cur: lw.append(dict(f=f,size=it['size'],fill=it['fill'],toks=cur))
                prev_end=x0+self.width(toks,f,it['size'])
            meta['R']=max(meta['R'],prev_end)
            # unir palabras sin separador
            wl=[]; pend=None
            for w in lw:
                if w is None:
                    if pend: wl.append(pend); pend=None
                else:
                    if pend and pend['f']==w['f']: pend['toks']=pend['toks']+w['toks']
                    elif pend: wl.append(pend); pend=w
                    else: pend=w
            if pend: wl.append(pend)
            # guion final
            if k<len(ls)-1 and wl:
                lastt=self.wtext(wl[-1])
                wl[-1]['hy']=lastt.endswith(HY)
            words.append(wl)
        flat=[]
        for k,wl in enumerate(words):
            if flat and flat[-1].get('hy') and wl:
                a=flat.pop(); a['toks']=a['toks'][:-1]
                b=wl[0]; 
                if a['f']==b['f']: a['toks']=a['toks']+b['toks']; a.pop('hy',None); flat.append(a); flat+=wl[1:]; continue
                flat.append(a); flat+=wl; continue
            flat+=wl
        for w in flat: w.pop('hy',None)
        return flat,meta
    def wtext(self,w): return ''.join(self.cm[w['f']].get(g,'?') if t=='g' else '' for t,g in w['toks'])
    def ptext(self,words): return ' '.join(self.wtext(w) for w in words)

# ---------------- operaciones sobre palabras
def delete_phrase(pg,words,phrase):
    texts=[pg.wtext(w) for w in words]; joined=' '.join(texts)
    i=joined.find(phrase)
    assert i>=0, 'no encontrado: '+phrase+' EN: '+joined[:300]
    j=i+len(phrase)
    # mapear a palabras
    pos=0; keep=[]; cutting=[]
    out=[]
    for w,t in zip(words,texts):
        a=pos; b=pos+len(t); pos=b+1
        if b<=i or a>=j: out.append(w); continue
        # palabra parcialmente cortada
        assert False,'corte no alineado a palabras: '+t
    return out
def delete_phrase_w(pg,words,phrase):
    texts=[pg.wtext(w) for w in words]; joined=' '.join(texts)
    i=joined.find(phrase); assert i>=0,'no encontrado: '+phrase
    j=i+len(phrase); pos=0; out=[]
    for w,t in zip(words,texts):
        a=pos; b=pos+len(t); pos=b+1
        if b<=i or a>=j: out.append(w)
        else:
            # palabra tocada: debe estar completamente dentro
            if not (a>=i and b<=j): raise AssertionError('corte parcial de palabra '+t+' en '+phrase)
    return out
def set_char(pg,w,pos,ch):
    cm=pg.cm[w['f']]; rev=pg.rev[w['f']]
    assert ch in rev,'glifo '+ch+' no disponible en '+w['f']
    gi=[k for k,(t,g) in enumerate(w['toks']) if t=='g']
    k=gi[pos]; w['toks'][k]=('g',rev[ch])
def replace_last_char(pg,w,ch):
    gi=[k for k,(t,g) in enumerate(w['toks']) if t=='g']; set_char(pg,w,len(gi)-1,ch)
def layout(pg,words,x_first,x_cont,R,align,size,lh,y0,center=None,natural=0.25,minsp=0.20):
    # devuelve items nuevos y n lineas
    def ww(w): return pg.width(w['toks'],w['f'],w['size'])
    lines=[]; cur=[]; cw=0.0
    for w in words:
        wd=ww(w); xl=x_first if not lines else x_cont
        avail=R-xl
        if center is not None: avail=R
        if cur and cw+wd+(len(cur))*minsp*size>avail: lines.append(cur); cur=[w]; cw=wd
        else: cur.append(w); cw+=wd
    if cur: lines.append(cur)
    items=[]
    for k,ln in enumerate(lines):
        xl=x_first if k==0 else x_cont
        sw=sum(ww(w) for w in ln); n=len(ln)
        last=(k==len(lines)-1)
        if align=='just' and not last and n>1: sp=(R-xl-sw)/(n-1)
        else: sp=natural*size
        total=sw+sp*(n-1)
        if center is not None: xl=center-total/2
        y=y0-k*lh; x=xl; run=None
        for wi,w in enumerate(ln):
            if run is None or run['f']!=w['f'] or run['size']!=w['size'] or run['fill']!=w['fill']:
                if run: items.append(run)
                run=dict(kind='txt',f=w['f'],font='/'+w['f'],size=w['size'],fill=w['fill'],toks=[],x=x,y=y,dy=0.0,dx=0.0,text='')
            elif run is not None:
                run['toks'].append(('k',-sp*1000.0/w['size']))
            run['toks']+=w['toks']; 
            x+=ww(w)+sp
            if wi<n-1 and (ln[wi+1]['f']!=w['f'] or ln[wi+1]['size']!=w['size'] or ln[wi+1]['fill']!=w['fill']):
                pass
        if run: items.append(run)
    for it in items: it['arr']=temit(it.pop('toks')); 
    return items,len(lines)
def edit_para(pg,y_first,n_lines,ops,marker_x=None,align='just',center=None,x_cont=None,debug=True):
    words,meta=pg.para_words(y_first,n_lines,marker_x)
    if debug: print('   ANTES :',pg.ptext(words)[:2000])
    for op in ops:
        if op[0]=='del': words=delete_phrase_w(pg,words,op[1])
        elif op[0]=='cap':   # poner mayuscula en la primera letra de la palabra que empieza con op[1]
            for w in words:
                if pg.wtext(w).startswith(op[1]): set_char(pg,w,0,op[1][0].upper()); break
        elif op[0]=='append':   # anade un caracter al final de la palabra que termina en op[1]
            for w in words:
                if pg.wtext(w)==op[1]:
                    assert op[2] in pg.rev[w['f']]; w['toks']=w['toks']+[('g',pg.rev[w['f']][op[2]])]; break
        elif op[0]=='endchar':
            for w in words:
                if pg.wtext(w)==op[1]: replace_last_char(pg,w,op[2]); break
        elif op[0]=='cut_after':   # elimina todo despues de la palabra que termina la frase op[1]
            texts=[pg.wtext(w) for w in words]; joined=' '.join(texts); i=joined.find(op[1]); assert i>=0,op[1]
            j=i+len(op[1]); pos=0; out=[]
            for w,t in zip(words,texts):
                if pos+len(t)<=j: out.append(w)
                pos+=len(t)+1
            words=out
    if debug: print('   DESPUES:',pg.ptext(words))
    xs=meta['xs']; lh=meta['ys'][0]-meta['ys'][1] if len(meta['ys'])>1 else 14.09
    size=words[0]['size']
    xc=x_cont if x_cont is not None else (xs[1] if len(xs)>1 else xs[0])
    # items originales de estas lineas
    old=[i for i in pg.items if i['kind']=='txt' and not i.get('gone') and any(abs(pg.Y(i)-y)<0.3 for y in meta['ys']) and not (marker_x is not None and i['text'].strip()=='–' and pg.X(i)<=marker_x+0.5)]
    for i in old: i['gone']=True
    y0=meta['ys'][0]
    Rr=(meta['R']-min(xs)) if center is not None else meta['R']
    new,nl=layout(pg,words,xs[0],xc,Rr,align,size,lh,y0,center=center)
    tmpl=old[0]
    for it in new:
        it['kind']='txt'; it['text']=''
        pg.items.append(it)
    saved=len(meta['ys'])-nl
    if saved!=0:
        ylast_old=meta['ys'][-1]
        below=[i for i in pg.items if not i.get('gone') and pg.Y(i)<ylast_old-0.3 and i not in new]
        for i in below: i['dy']+=saved*lh
    print('   lineas',len(meta['ys']),'->',nl)
    return nl

def del_bullet(pg,prefix,keep_dy=False):
    y=pg.find_line(prefix); ls=[l for l in pg.lines() if l[0]<=y+0.3]
    block=[ls[0]]
    for (yy,its) in ls[1:]:
        t=pg.ltext(its).strip()
        if t.startswith('–') and pg.X(its[0])<12: break
        if yy<block[-1][0]-18.0: break
        block.append((yy,its))
    ylo=block[-1][0]; n=pg.del_lines(y,ylo,True); print('   borrado bullet',prefix,len(block),'lineas')
    return len(block)
def pin_bottom(pg,y_orig_lo):
    for i in pg.items:
        if i['y']<=y_orig_lo: i['dy']=0.0
