#!/bin/bash
# Construye los cuerpos v104 (ES/EN) sobre la v103. Requiere /tmp/w con fuentes (fonts/) y los PDF v103.
set -e
T=/home/user/Anestesia_y_Obesidad-ES-21/tools; W=/tmp/w; mkdir -p $W/o
cd $W
python3 -I $T/anexo_ia/typeset_anexo.py es anx_es104.pdf 277 $W/fonts/ >/dev/null
python3 -I $T/anexo_ia/typeset_anexo.py en anx_en104.pdf 275 $W/fonts/ >/dev/null
P="319:3 320:4 321:5 322:6 323:7 324:8 325:9 326:10"
python3 -I $T/v104/splice_pages.py Anestesia_y_Obesidad_ES_v103.pdf anx_es104.pdf o/es_a.pdf $P
P="320:3 321:4 322:5 323:6 324:7 325:8 326:9 327:10"
python3 -I $T/v104/splice_pages.py Anesthesia_and_Obesity_EN_v103.pdf anx_en104.pdf o/en_a.pdf $P
python3 -I $T/v104/fix_body104.py es o/es_a.pdf o/es_b.pdf $W/fonts/
python3 -I $T/v104/fix_body104.py en o/en_a.pdf o/en_b.pdf $W/fonts/
python3 -I $T/v104/doac_page.py es doac_es.pdf $W/fonts/
python3 -I $T/v104/doac_page.py en doac_en.pdf $W/fonts/
python3 -I $T/v104/unnumber.py o/es_b.pdf doac_es.pdf o/es_c.pdf 326
python3 -I $T/v104/unnumber.py o/en_b.pdf doac_en.pdf o/en_c.pdf 327
