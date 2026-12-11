#!/bin/bash
# Normaliza audio a -16 LUFS (2 pasadas, limitador TP -1.5), filtro paso alto 80 Hz y reducción de ruido suave; video copiado sin recodificar.
f=$1; o=/home/user/vid/loud/$(basename $f)
PRE="highpass=f=80,afftdn=nr=8:nf=-40"
J=$(ffmpeg -hide_banner -nostats -i $f -vn -af "$PRE,loudnorm=I=-16:TP=-1.5:LRA=11:print_format=json" -f null - 2>&1 | sed -n '/^{/,/^}/p')
g(){ echo "$J" | python3 -c "import sys,json;print(json.load(sys.stdin)['$1'])"; }
ffmpeg -v error -y -i $f -map 0:v:0 -map 0:a:0 -c:v copy -af "$PRE,loudnorm=I=-16:TP=-1.5:LRA=11:measured_I=$(g input_i):measured_TP=$(g input_tp):measured_LRA=$(g input_lra):measured_thresh=$(g input_thresh):offset=$(g target_offset):linear=true,aresample=48000" -c:a aac -b:a 128k -movflags +faststart $o
