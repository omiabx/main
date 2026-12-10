import sys, json, subprocess, re, os
import numpy as np
from scipy.io import wavfile
from engine import build_sfx_track, lufs, SR
from videos import VIDEOS
ROOT = '/home/user/main/xtrades_shorts'
key = sys.argv[1]
v = VIDEOS[key]()
os.makedirs(f'{ROOT}/build', exist_ok=True)
os.makedirs(f'{ROOT}/final', exist_ok=True)
sr, voice = wavfile.read(f'{ROOT}/vo_final/{key}.wav')
assert sr == SR
n = int(v.dur * SR)
vo = np.zeros(n, np.float32); vo[:min(n, len(voice))] = voice[:n]
sfx = build_sfx_track(sorted(v.sfx), v.dur, seed=hash(key) % 1000)
wavfile.write(f'{ROOT}/build/{key}_vo.wav', SR, vo)
wavfile.write(f'{ROOT}/build/{key}_sfx_raw.wav', SR, sfx.astype(np.float32))
Lv = lufs(f'{ROOT}/build/{key}_vo.wav'); Ls = lufs(f'{ROOT}/build/{key}_sfx_raw.wav')
target_s = Lv - 9.0
sfx = sfx * 10 ** ((target_s - Ls) / 20)
wavfile.write(f'{ROOT}/build/{key}_sfx.wav', SR, sfx.astype(np.float32))
mix = vo + sfx
wavfile.write(f'{ROOT}/build/{key}_mix_raw.wav', SR, mix.astype(np.float32))
# two-pass loudnorm to -15 LUFS, -1.5 dBTP
r = subprocess.run(['ffmpeg', '-hide_banner', '-i', f'{ROOT}/build/{key}_mix_raw.wav', '-af',
                    'loudnorm=I=-15:TP=-1.5:LRA=11:print_format=json', '-f', 'null', '-'], capture_output=True, text=True).stderr
m = json.loads(r[r.rindex('{'):r.rindex('}') + 1])
af = (f"loudnorm=I=-15:TP=-1.5:LRA=11:measured_I={m['input_i']}:measured_TP={m['input_tp']}:measured_LRA={m['input_lra']}"
      f":measured_thresh={m['input_thresh']}:offset={m['target_offset']}:linear=true,aresample=48000")
subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', f'{ROOT}/build/{key}_mix_raw.wav', '-af', af, '-ar', '48000',
                f'{ROOT}/build/{key}_mix.wav'], check=True)
print(key, f'voice {Lv:.1f} LUFS | sfx {Ls:.1f}->{target_s:.1f} LUFS (vo-9) | mix', lufs(f'{ROOT}/build/{key}_mix.wav'))
v.render(f'{ROOT}/final/{key}.mp4', audio_path=f'{ROOT}/build/{key}_mix.wav', threads=2)
print(key, 'done')
