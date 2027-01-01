#!/bin/bash
# Une las tomas con la mezcla: unir.sh carpeta salida.mp4
set -e; cd "$1"; python3 - <<'P' > lista.txt
import json
for i,_ in enumerate(json.load(open('tomas.json'))): print(f"file 'tomas/{i:02d}.mp4'")
P
ffmpeg -y -v error -f concat -safe 0 -i lista.txt -i mezcla.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 256k -ar 48000 -shortest -movflags +faststart "$2"
ffprobe -v error -show_entries format=duration,size:stream=width,height,codec_name,nb_frames -of compact=p=0 "$2"
