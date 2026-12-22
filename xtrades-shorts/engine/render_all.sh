#!/bin/bash
# Rebuilds the chosen videos into ../out. usage: N="6 7" ./render_all.sh <temp folder>
# Needs: npm install, ffmpeg, and python with numpy, scipy, soundfile (set PY to choose the interpreter).
PY=${PY:-python3}; N=${N:-6 7 8 9 10}; mkdir -p "$1/r"; W=$(cd "$1" && pwd); cd "$(dirname "$0")" || exit 1
for n in $N; do [ -f vo/t$n.wav ] || $PY tighten.py $n; done
for n in $N; do $PY audio.py $n $W/mix$n.wav $W/tmp$n & done; wait
 for n in $N; do F=$(node -e "console.log(require('./timeline')($n).frames)"); H=$((F/2)); echo "$n 0 $H $W/r/$n-a.mp4"; echo "$n $H $F $W/r/$n-b.mp4"; done | xargs -P4 -L1 node render.js
for n in $N; do o=$(node -e "console.log(require('./names')[$n])"); printf "file $n-a.mp4\nfile $n-b.mp4\n" > $W/r/$n.txt
ffmpeg -v error -y -f concat -safe 0 -i $W/r/$n.txt -i $W/mix$n.wav -c:v copy -c:a aac -b:a 192k -ar 48000 -movflags +faststart -shortest ../out/$o.mp4; done; ls -la ../out
