# Construcción completa del libro (v91): requiere /tmp/w/es78.pdf y en78.pdf (git show 099956e^:Anestesia_y_Obesidad_ES_v78.pdf / Anesthesia_and_Obesity_EN_v78.pdf)
# y fuentes Pagella TTF en /tmp/w/fonts y /home/user/fonts (tools/otf2ttf.py). Uso: bash build.sh DIR_SALIDA  -> DIR/es3.pdf, DIR/en3.pdf
# Antes de build_corpus_v80.py: copiar DIR/anx_XX_toc.json a /tmp/w/anexo80_XX_toc.json.
set -e
R=/home/user/Anestesia_y_Obesidad-ES-21; O=$1; mkdir -p $O
python3 -I $R/tools/anexo_ia/typeset_anexo.py es $O/anx_es.pdf 277 /tmp/w/fonts/ &
python3 -I $R/tools/anexo_ia/typeset_anexo.py en $O/anx_en.pdf 275 /tmp/w/fonts/ &
wait
for l in es en; do
python3 -I $R/tools/anexo_ia/integrate_anexo.py $l /tmp/w/${l}78.pdf $O/anx_$l.pdf $O/${l}1.pdf /tmp/w/fonts/
python3 -I $R/tools/videos_qr/add_qr.py $l $O/${l}1.pdf $O/${l}2.pdf
python3 -I $R/tools/colaboradores/add_colaboradores.py $l $O/${l}2.pdf $O/${l}3.pdf
done
