#!/bin/bash
set -e
cd /tmp/claude-0/s/071514733516/scratchpad
python3 -c "
import numpy as np, subprocess
o=np.load('s3/mix_open_float.npy'); b=np.load('s4/mix_body_float.npy')
m=np.concatenate([o,b]).astype(np.float32)
open('s4/mix_full.f32','wb').write(m.tobytes()); print(len(m)/48000)
"
ffmpeg -v error -y -f f32le -ar 48000 -ac 1 -i s4/mix_full.f32 -c:a pcm_f32le s4/mix_full.wav
# master in true stereo (mono->dual mono), dynamic two-pass loudnorm
ffmpeg -v error -y -i s4/mix_full.wav -af "pan=stereo|c0=c0|c1=c0" -c:a pcm_f32le s4/st.wav
J=$(ffmpeg -hide_banner -i s4/st.wav -af loudnorm=I=-13.9:TP=-1.9:LRA=11:print_format=json -f null - 2>&1 | sed -n '/^{/,/^}/p')
MI=$(echo "$J" | python3 -c "import json,sys;d=json.load(sys.stdin);print(f\"measured_I={d['input_i']}:measured_TP={d['input_tp']}:measured_LRA={d['input_lra']}:measured_thresh={d['input_thresh']}:offset={d['target_offset']}\")")
ffmpeg -v error -y -i s4/st.wav -af "loudnorm=I=-13.9:TP=-1.9:LRA=11:$MI,aresample=48000" -ar 48000 -c:a pcm_s16le s4/mix_master.wav
printf "file '%s'\n" $PWD/s3/video.mp4 $PWD/s4/part0.mp4 $PWD/s4/part1.mp4 $PWD/s4/part2.mp4 > s4/concat.txt
ffmpeg -v error -y -f concat -safe 0 -i s4/concat.txt -c copy s4/video_full.mp4
OUTD=/home/user/main/sinistory/family-trees/renders
mkdir -p $OUTD
ffmpeg -v error -y -i s4/video_full.mp4 -i s4/mix_master.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 192k -ar 48000 -movflags +faststart -shortest "$OUTD/Bikini_Bottoms_Family_Trees_Make_NO_Sense.mp4"
ffmpeg -hide_banner -i "$OUTD/Bikini_Bottoms_Family_Trees_Make_NO_Sense.mp4" -map 0:a -af ebur128=peak=true -f null - 2>&1 | tail -14
ffprobe -v error -show_entries format=duration:stream=codec_name,width,height,r_frame_rate,nb_frames -of compact "$OUTD/Bikini_Bottoms_Family_Trees_Make_NO_Sense.mp4"
