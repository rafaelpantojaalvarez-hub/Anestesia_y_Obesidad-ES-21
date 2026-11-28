import sys, re
from pypdf import PdfReader, PdfWriter
src,dst,idx=sys.argv[1],sys.argv[2],int(sys.argv[3])
w=PdfWriter(clone_from=src); p=w.pages[idx]; st=p['/Contents'].get_object()
s=st.get_data().decode('latin1')
s2,n=re.subn(r'BT 1 0 0 1 0 15\.1434 Tm /F3\+0 9\.9626 Tf 12\.553 TL \([^\n]*?\) Tj T\* \([^\n]*?\) Tj T\* ET\n','',s)
assert n==1,n
from pypdf.generic import DecodedStreamObject, NameObject
ns=DecodedStreamObject(); ns.set_data(s2.encode('latin1')); p[NameObject('/Contents')]=w._add_object(ns); w.write(dst); print('ok',dst)
