"""Make the plural in "X-trades server" audible: the voice merges the s of "trades" into "server".
We find the sibilant at the start of "server" and insert a short copy of it plus a tiny gap before it,
so the ear gets "trades | server". Writes a new WAV and shifts word timings after the edit.
Usage: python3 fix_cta.py vo.mp3 words.json asr.json out.wav out_words.json [sib_ms] [gap_ms]"""
import json, subprocess, sys
import numpy as np, soundfile as sf
SR = 48000
def load(p):
    pcm = subprocess.run(['ffmpeg', '-v', 'error', '-i', p, '-f', 'f32le', '-ac', '1', '-ar', str(SR), '-'], capture_output=True, check=True).stdout
    return np.frombuffer(pcm, np.float32).copy()
def sib_runs(x, a, b):
    hop, win = int(.004 * SR), int(.016 * SR); seg = x[int(a * SR):int(b * SR)]; flags = []
    for i in range(0, len(seg) - win, hop):
        sp = np.abs(np.fft.rfft(seg[i:i + win] * np.hanning(win))) ** 2; f = np.fft.rfftfreq(win, 1 / SR)
        flags.append((sp[(f > 3500) & (f < 11000)].sum() / (sp[(f > 80) & (f < 3500)].sum() + 1e-9) > 1.5) and sp.sum() > 1e-4)
    runs, s = [], None
    for i, v in enumerate(flags + [False]):
        if v and s is None: s = i
        if not v and s is not None: runs.append((a + s * hop / SR, (i - s) * hop / SR)); s = None
    return runs
vo_p, words_p, asr_p, out_wav, out_words = sys.argv[1:6]
sib_ms = float(sys.argv[6]) if len(sys.argv) > 6 else 85; gap_ms = float(sys.argv[7]) if len(sys.argv) > 7 else 30
x = load(vo_p); asr = json.load(open(asr_p)); words = json.load(open(words_p))
sv = [w for w in asr if 'server' in w['w'].lower()][-1]
runs = [r for r in sib_runs(x, sv['start'] - 0.25, sv['start'] + 0.25) if r[1] >= 0.04]
r0, rl = min(runs, key=lambda r: abs(r[0] - sv['start']))           # the s of "server"
i0 = int(r0 * SR); n = int(sib_ms / 1000 * SR); g = int(gap_ms / 1000 * SR); f = int(.008 * SR)
s = x[i0:i0 + n].copy(); s[:f] *= np.linspace(0, 1, f); s[-f:] *= np.linspace(1, 0, f)
pre = x[:i0].copy(); pre[-f:] *= np.linspace(1, 0.2, f)
post = x[i0:].copy(); post[:f] *= np.linspace(0.2, 1, f)
out = np.concatenate([pre, s, np.zeros(g, np.float32), post])
sf.write(out_wav, out, SR)
d = (n + g) / SR
new = [dict(w, start=round(w['start'] + (d if w['start'] >= r0 - 0.01 else 0), 3), end=round(w['end'] + (d if w['end'] >= r0 else 0), 3)) for w in words]
json.dump(new, open(out_words, 'w'), indent=0)
print(f"{vo_p}: server-s at {r0:.3f}s ({rl*1000:.0f} ms), inserted {sib_ms:.0f} ms s + {gap_ms:.0f} ms gap")
