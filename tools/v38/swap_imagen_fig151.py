import sys
from pypdf import PdfReader, PdfWriter
from pypdf.generic import NameObject, NumberObject, StreamObject
IMG='/tmp/claude-0/-home-user-Anestesia-y-Obesidad-ES-21/502ba37a-38d7-5840-85ea-e54864412c7c/images/7new.jpg'
data=open(IMG,'rb').read()
for src,dst in ((sys.argv[1],sys.argv[2]),(sys.argv[3],sys.argv[4])):
    w=PdfWriter(clone_from=src); p=w.pages[234]; xo=p['/Resources']['/XObject']
    k=[k for k in xo if k.startswith('/FormXob') and xo[k].get_object().get('/Width')==2528][0]
    st=StreamObject(); st._data=data
    for kk,v in {'/Type':'/XObject','/Subtype':'/Image','/Filter':'/DCTDecode','/ColorSpace':'/DeviceRGB'}.items(): st[NameObject(kk)]=NameObject(v)
    st[NameObject('/Width')]=NumberObject(2528); st[NameObject('/Height')]=NumberObject(1592); st[NameObject('/BitsPerComponent')]=NumberObject(8)
    xo[NameObject(k)]=w._add_object(st); w.write(dst); print(dst,len(w.pages))
