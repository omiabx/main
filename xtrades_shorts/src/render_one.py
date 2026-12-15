import sys, json, os, subprocess, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from videos import *
import audio

key = sys.argv[1]
os.makedirs('out', exist_ok=True)
v = BUILDERS[key]()
t0 = time.time()
info = audio.mix(f'vo/{key}.mp3', v.ev, v.dur, OFF, f'out/{key}_mix.wav')
render(v.draw, v.dur, f'out/{key}_video.mp4')
subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', f'out/{key}_video.mp4', '-i', f'out/{key}_mix.wav',
                '-map', '0:v', '-map', '1:a', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-ar', '48000', '-ac', '2',
                '-shortest', '-movflags', '+faststart', f'out/{key}.mp4'], check=True)
info.update(dur=round(v.dur, 2), events=len(v.ev), secs=round(time.time() - t0))
json.dump(info, open(f'out/{key}_info.json', 'w'))
print(key, info)
