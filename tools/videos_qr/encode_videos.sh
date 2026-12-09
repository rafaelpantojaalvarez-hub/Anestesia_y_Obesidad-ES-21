cd /home/user/vid/src
for f in v_*; do b=${f%.*}; [ "$b" = v_fast_subxifoidea_b ] && continue
 o=/home/user/vid/out/$b.mp4; [ -s $o ] && continue
 ffmpeg -v error -y -i $f -map 0:v:0 -map 0:a:0? -vf "scale='if(gt(iw,ih),-2,min(720,iw))':'if(gt(iw,ih),min(720,ih),-2)',fps=30,format=yuv420p" -c:v libx264 -preset slow -crf 28 -maxrate 1500k -bufsize 3000k -c:a aac -b:a 96k -movflags +faststart $o && echo "$b $(du -h $o|cut -f1)"
done; echo DONE
