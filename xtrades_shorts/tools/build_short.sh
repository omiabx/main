#!/bin/bash
# build_short.sh <slug> <vo.mp3> : render video, synth + mix audio, mux, verify
set -euo pipefail
cd "$(dirname "$0")/.."
S=$1; VO=$2; mkdir -p build final
node engine/render.js video specs/$S.js build/$S.words.json build/$S.video.mp4 --preset medium --crf 17
TOTAL=$(ffprobe -v error -show_entries format=duration -of csv=p=0 build/$S.video.mp4)
python3 tools/audio.py "$VO" build/$S.video.events.json "$TOTAL" build/$S.mix.wav
ffmpeg -v error -y -i build/$S.video.mp4 -i build/$S.mix.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 192k -ar 48000 -ac 1 -movflags +faststart -shortest final/$S.mp4
ffprobe -v error -show_entries format=duration:stream=codec_name,width,height,r_frame_rate,sample_rate -of compact final/$S.mp4
ffmpeg -nostats -i final/$S.mp4 -af ebur128=peak=true -f null - 2>&1 | grep -A12 Summary | grep -E "I:|Peak:"
