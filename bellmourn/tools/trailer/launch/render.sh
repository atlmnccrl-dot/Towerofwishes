#!/bin/bash
# render.sh out.mp4 : 4 parts side by side (split on cuts), joined with the soundtrack
set -e; O=$1; mkdir -p part; E=$(python3 -c "import comp;print(comp.END)"); CUTS=(0 $(python3 -c "
import comp; s=[c['s'] for c in comp.CL]
print(*[min(s,key=lambda q:abs(q-comp.END*k)) for k in (.25,.5,.74)])") $E); pids=()
for i in 0 1 2 3; do python3 comp.py part part/$i.mp4 ${CUTS[$i]} ${CUTS[$((i+1))]} & pids+=($!); done; for p in ${pids[@]}; do wait $p; done
printf "file '%s'\n" $PWD/part/{0,1,2,3}.mp4 > part/list.txt
ffmpeg -y -loglevel error -f concat -safe 0 -i part/list.txt -i trailer.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 320k -movflags +faststart -shortest "$O"; ls -la "$O"
