"""Synthesize SFX from the render's event list and mix them under the VO.
Usage: python3 audio.py vo.mp3 events.json total_seconds out_mix.wav [--sfx-lu 9]
SFX energy is kept in 150 Hz - 5 kHz so it survives phone speakers; the SFX bus is set
about 9 LU under the voice, then the full mix is normalized to -15 LUFS / -1 dBTP."""
import json, subprocess, sys
import numpy as np, pyloudnorm as pyln
from scipy.signal import butter, sosfilt

SR = 48000
rng = np.random.default_rng(42)

def band(x, lo, hi, order=4):
    return sosfilt(butter(order, [lo, hi], btype='band', fs=SR, output='sos'), x)

def env(n, attack=0.002, decay=0.1):
    t = np.arange(n) / SR
    a = np.clip(t / attack, 0, 1)
    return a * np.exp(-t / decay)

def sweep(f0, f1, dur):
    t = np.arange(int(dur * SR)) / SR
    f = f0 * (f1 / f0) ** (t / dur)
    return np.sin(2 * np.pi * np.cumsum(f) / SR)

def thump():          # cut: short low-mid knock + click, centred ~180-900 Hz
    n = int(0.22 * SR)
    body = sweep(210, 120, 0.22) * env(n, 0.001, 0.055)
    knock = band(rng.standard_normal(n), 180, 1400) * env(n, 0.0005, 0.03)
    click = band(rng.standard_normal(n), 2000, 4800) * env(n, 0.0002, 0.006)
    return 0.9 * body + 0.7 * knock + 0.35 * click

def tick():           # typing: 2-4.5 kHz tick
    n = int(0.03 * SR); f = rng.uniform(2600, 3400)
    tone = np.sin(2 * np.pi * f * np.arange(n) / SR) * env(n, 0.0003, 0.004)
    noise = band(rng.standard_normal(n), 2000, 4800) * env(n, 0.0002, 0.003)
    return 0.6 * tone + 0.5 * noise

def impact():         # hero number: punchy hit 160 Hz-4 kHz with short tail
    n = int(0.6 * SR)
    body = sweep(240, 140, 0.6) * env(n, 0.001, 0.09)
    mid = band(rng.standard_normal(n), 300, 2500) * env(n, 0.001, 0.07)
    crack = band(rng.standard_normal(n), 2500, 5000) * env(n, 0.0003, 0.012)
    tail = band(rng.standard_normal(n), 400, 3000) * env(n, 0.02, 0.18) * 0.18
    return 0.9 * body + 0.6 * mid + 0.4 * crack + tail

def whoosh():         # arrows: band-passed noise with a rising centre, 0.4 s
    n = int(0.42 * SR); x = rng.standard_normal(n); out = np.zeros(n)
    seg = 1024
    for i in range(0, n, seg):
        c = 500 * (3500 / 500) ** (i / n)
        out[i:i + seg] = band(x[i:i + seg + 512], c * 0.7, min(c * 1.4, 5200), 2)[:len(out[i:i + seg])]
    t = np.arange(n) / n
    return out * np.sin(np.pi * t) ** 1.5 * 1.4

def pop():            # small object appear: soft blip 700-1400 Hz
    n = int(0.09 * SR)
    return sweep(750, 1300, 0.09) * env(n, 0.002, 0.03) * 0.55

SYN = {'thump': thump, 'tick': tick, 'impact': impact, 'whoosh': whoosh, 'pop': pop}
BASE = {'thump': 1.0, 'tick': 0.35, 'impact': 1.0, 'whoosh': 0.7, 'pop': 0.45}

def load(path):
    pcm = subprocess.run(['ffmpeg', '-v', 'error', '-i', path, '-f', 'f32le', '-ac', '1', '-ar', str(SR), '-'], capture_output=True, check=True).stdout
    return np.frombuffer(pcm, np.float32).astype(np.float64)

def main(vo_path, ev_path, total, out, sfx_lu=9.0):
    vo = load(vo_path); n = int(total * SR)
    vo = np.pad(vo, (0, max(0, n - len(vo))))[:n]
    events = json.load(open(ev_path))
    sfx = np.zeros(n + SR); last = {}
    for e in events:
        k = e['k']
        if k == 'tick' and e['t'] - last.get('tick', -1) < 0.035: continue   # thin dense typing
        last[k] = e['t']
        s = SYN[k]() * BASE[k] * e.get('g', 1.0)
        i = int(e['t'] * SR); sfx[i:i + len(s)] += s[:len(sfx) - i]
    sfx = sfx[:n]
    sfx = sosfilt(butter(2, 150, btype='high', fs=SR, output='sos'), sfx)   # keep energy out of sub-bass
    meter = pyln.Meter(SR)
    lv = meter.integrated_loudness(vo); ls = meter.integrated_loudness(sfx)
    sfx *= 10 ** (((lv - sfx_lu) - ls) / 20)
    mix = vo + sfx
    raw = out.replace('.wav', '.pre.wav')
    import soundfile as sf
    sf.write(raw, mix.astype(np.float32), SR)
    # gain to -15.0 LUFS, then a true-peak-safe limiter at -1 dBTP (4x oversampled); iterate until on target
    cur = mix
    for _ in range(5):
        g = -15.0 - meter.integrated_loudness(cur)
        sf.write(raw, (cur * 10 ** (g / 20)).astype(np.float32), SR)
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', raw, '-af',
                        f'aresample={SR*4},alimiter=limit=0.85:attack=1:release=60:level=disabled,aresample={SR}', '-ar', str(SR), out], check=True)
        cur = load(out)
        if abs(meter.integrated_loudness(cur) + 15.0) < 0.15: break
    final = load(out)
    print(json.dumps({'vo_lufs': round(lv, 1), 'sfx_lufs_after': round(meter.integrated_loudness(sfx), 1),
                      'sfx_under_vo_lu': round(lv - meter.integrated_loudness(sfx), 1),
                      'mix_lufs': round(meter.integrated_loudness(final), 2), 'peak_dbfs': round(20*np.log10(np.abs(final).max()), 2), 'events': len(events)}))

if __name__ == '__main__':
    a = sys.argv
    main(a[1], a[2], float(a[3]), a[4], float(a[a.index('--sfx-lu') + 1]) if '--sfx-lu' in a else 9.0)
