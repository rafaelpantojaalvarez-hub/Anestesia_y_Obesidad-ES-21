import re
def parse_w(font):
    d=font['/DescendantFonts'][0].get_object(); W={}; dw=float(d.get('/DW',1000)); a=d.get('/W',[]); i=0
    a=[x.get_object() if hasattr(x,'get_object') else x for x in a]
    while i<len(a):
        c=int(a[i]); nx=a[i+1]
        if isinstance(nx,list):
            for j,w in enumerate(nx): W[c+j]=float(w)
            i+=2
        else:
            for c2 in range(c,int(nx)+1): W[c2]=float(a[i+2])
            i+=3
    return W,dw
def tparse(arr):
    toks=[]
    for m in re.finditer(r'<([0-9A-Fa-f]*)>|(-?[\d.]+)',arr[1:-1]):
        if m.group(1) is not None:
            h=m.group(1)
            for i in range(0,len(h),4): toks.append(('g',int(h[i:i+4],16)))
        else: toks.append(('k',float(m.group(2))))
    return toks
def tchars(toks,cm):
    s=''; idx=[]
    for ti,(t,v) in enumerate(toks):
        if t=='g':
            c=cm.get(v,'?'); s+=c; idx+=[ti]*len(c)
        elif v<-150: s+=' '; idx.append(ti)
    return s,idx
def tslice(toks,idx,s0,s1):
    # tokens para los caracteres [s0,s1)
    return toks[idx[s0]:idx[s1-1]+1]
def twidth(toks,W,dw,size):
    w=0.0
    for t,v in toks:
        w+= (W.get(v,dw) if t=='g' else -v)
    return w*size/1000.0
def tnorm(toks,sp=-250.0):
    return [('k',sp) if (t=='k' and v<-150) else (t,v) for t,v in toks]
def temit(toks):
    out='['; h=''
    for t,v in toks:
        if t=='g': h+='%04x'%v
        else:
            if h: out+='<%s>'%h; h=''
            out+=('%g'%v)
    if h: out+='<%s>'%h
    return out+']'
def twords(toks):
    words=[]; cur=[]
    for t,v in toks:
        if t=='k' and v<-150:
            if cur: words.append(cur); cur=[]
        else: cur.append((t,v))
    if cur: words.append(cur)
    return words
def tjoin(words,sp=-250.0):
    out=[]
    for i,w in enumerate(words):
        if i: out.append(('k',sp))
        out+=w
    return out
