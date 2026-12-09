"""Upload copy: re-mix the audio with the current chain and encode the master at a fixed
YouTube-friendly bitrate (two-pass, ~9 Mbps), so each file stays under Buffer's 100 MB cap."""
import sys, os, json, subprocess
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import build, audio
from engine import Renderer, ROOT

VBR = dict(b='9M', maxrate='12M', bufsize='18M')

if __name__ == '__main__':
    name = sys.argv[1]
    v = build.make(name, Renderer())
    wav = os.path.join(ROOT, 'audio', f'{name}.mix.wav')
    rep = audio.mix(os.path.join(ROOT, 'audio', f'{name}.final.wav'), v.sfx, v.total, wav)
    master = os.path.join(ROOT, 'out', 'master', f'{name}.mp4')
    out = os.path.join(ROOT, 'out', f'{name}.mp4')
    log = os.path.join(ROOT, 'out', 'master', f'{name}.2pass')
    venc = ['-c:v', 'libx264', '-preset', 'medium', '-b:v', VBR['b'], '-maxrate', VBR['maxrate'], '-bufsize', VBR['bufsize'],
            '-pix_fmt', 'yuv420p', '-profile:v', 'high', '-r', '30', '-g', '60', '-passlogfile', log]
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', master] + venc + ['-pass', '1', '-an', '-f', 'null', '-'], check=True)
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', master, '-i', wav, '-map', '0:v', '-map', '1:a'] + venc +
                   ['-pass', '2', '-c:a', 'aac', '-b:a', '192k', '-ar', '48000', '-shortest', '-movflags', '+faststart', out], check=True)
    for f in os.listdir(os.path.dirname(log)):
        if f.startswith(name + '.2pass'):
            os.remove(os.path.join(os.path.dirname(log), f))
    rp = os.path.join(ROOT, 'out', f'{name}.report.json')
    old = json.load(open(rp)) if os.path.exists(rp) else {}
    old.update(rep, size_mb=round(os.path.getsize(out) / 1e6, 1))
    json.dump(old, open(rp, 'w'), indent=1)
    print(name, old)
