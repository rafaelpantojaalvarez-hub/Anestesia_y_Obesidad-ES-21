# -*- coding: utf-8 -*-
# Sustituye el capitulo 18 de un libro ya integrado (v71 o posterior) por una version con otro numero de paginas;
# reajusta Siglas, indice general (pagina de continuacion) e indice de tablas.
# Uso: python3 -I integrate_ch18.py LANG base.pdf cap18.pdf SALIDA.pdf
import sys, re, io, json, subprocess
sys.argv_ = sys.argv
SCR = '/tmp/claude-0/-home-user-Anestesia-y-Obesidad-ES-21/502ba37a-38d7-5840-85ea-e54864412c7c/scratchpad'
sys.path.insert(0, SCR)
from pypdf import PdfReader, PdfWriter
from pypdf.generic import NumberObject, NameObject
from reportlab.pdfgen import canvas
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
pdfmetrics.registerFont(TTFont('Pag', SCR + '/fonts/pagella-regular.ttf'))
H = 841.89
lang, src, chap, dst = sys.argv[1:5]
ES = lang == 'es'
src_ns = {}
exec(open('/home/user/Anestesia_y_Obesidad-ES-21/tools/capitulo16/integrate_grow.py').read().split("A16 = C['A16']")[0].split("lang, src, chap, dst = sys.argv[1:5]")[1].replace("ES = lang == 'es'", "ES = lang == 'es'"), {**globals(), 'lang': lang}, src_ns) if False else None
