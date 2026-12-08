#!/bin/sh
# Mux silent render + mix into upload-ready MP4 and print QA.  usage: finalize.sh <short>
set -e; s=$1; R=$(cd "$(dirname "$0")/.." && pwd); mkdir -p "$R/final"
ffmpeg -y -v error -i "$R/build/video/silent_$s.mp4" -i "$R/build/audio/mix_$s.wav" -map 0:v -map 1:a -c:v copy -c:a aac -b:a 192k -ar 48000 -shortest -movflags +faststart "$R/final/xtrades_$s.mp4"
ffprobe -v error -show_entries stream=codec_name,width,height,r_frame_rate,sample_rate,channels:format=duration -of compact=p=0:nk=1 "$R/final/xtrades_$s.mp4" | tr '\n' ' '
echo " | $(ffmpeg -nostats -i "$R/final/xtrades_$s.mp4" -af ebur128=peak=true -f null - 2>&1 | grep -E '^\s+(I|Peak):' | tr -s ' ' | tr '\n' ' ')"
