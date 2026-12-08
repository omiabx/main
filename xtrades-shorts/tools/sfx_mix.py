"""Synthesize SFX from engine events and mix with the VO.
Usage: sfx_mix.py <short> <duration>  -> build/audio/mix_<short>.wav (48 kHz stereo, ~-15 LUFS)"""
import json, subprocess, sys, os
import numpy as np, soundfile as sf, pyloudnorm as pyln
from scipy.signal import butter, sosfilt
SR = 48000
R = os.path.dirname(os.path.abspath(__file__)) + '/..'
short, dur = sys.argv[1], float(sys.argv[2])
rng = np.random.default_rng(7)
def bp(x, lo, hi, order=4): return sosfilt(butter(order, [lo, hi], 'bandpass', fs=SR, output='sos'), x)
def env(n, a, d):  # attack/decay seconds
    t = np.arange(n) / SR; e = np.minimum(1, t / max(a, 1e-4)) * np.exp(-np.maximum(0, t - a) / d); return e
def thump():
    n = int(0.22 * SR); t = np.arange(n) / SR
    f = 230 * np.exp(-t * 9) + 165; body = np.sin(2 * np.pi * np.cumsum(f) / SR) * env(n, 0.002, 0.07)
    click = bp(rng.standard_normal(n), 1200, 3500) * env(n, 0.0005, 0.006) * 0.6
    return np.tanh(1.6 * (body + click))
def tick(p=1.0):
    n = int(0.03 * SR); t = np.arange(n) / SR
    s = np.sin(2 * np.pi * 3100 * p * t) * env(n, 0.0003, 0.006) + 0.5 * bp(rng.standard_normal(n), 2200, 4800) * env(n, 0.0002, 0.004)
    return s * 0.8
def impact():
    n = int(0.45 * SR); t = np.arange(n) / SR
    f = 380 * np.exp(-t * 7) + 170; body = np.sin(2 * np.pi * np.cumsum(f) / SR) * env(n, 0.002, 0.16)
    grit = bp(rng.standard_normal(n), 300, 3200) * env(n, 0.001, 0.09) * 0.7
    ring = np.sin(2 * np.pi * 880 * t) * env(n, 0.001, 0.12) * 0.15
    return np.tanh(1.8 * (body + grit + ring))
def whoosh():
    n = int(0.38 * SR); x = rng.standard_normal(n); out = np.zeros(n); seg = n // 12
    for i in range(12):  # swept band
        c = 500 * (7 ** (i / 11)); a, b = i * seg, min(n, (i + 1) * seg + seg // 2)
        out[a:b] += bp(x[a:b], max(160, c * 0.6), min(5000, c * 1.4), 2)[: b - a] * np.hanning(b - a)
    shape = np.sin(np.pi * np.clip(np.arange(n) / n, 0, 1)) ** 1.5
    return out * shape * 1.2
SND = {'thump': thump, 'impact': impact, 'whoosh': whoosh}
ev = json.load(open(f'{R}/build/events_{short}.json'))
hits = []  # (t, kind, gain)
for e in ev:
    k = e['type']
    if k == 'cut':
        hits.append((e['t'], 'thump', 1.0))
        n = min(len(e.get('step', '')), 12)
        hits += [(e['t'] + 0.05 + i * 0.06, 'tick', 0.5) for i in range(0, n, 2)]
    elif k == 'type':
        n, cps = e['n'], e['cps']; step = max(1, int(np.ceil(0.07 * cps)))
        g = 0.9 if 'date' in e else 0.6
        hits += [(e['t'] + i / cps, 'tick', g) for i in range(0, min(n, 30), step)][:10]
    elif k in ('impact', 'whoosh'): hits.append((e['t'], k, 1.0))
hits.sort(); last = {}; kept = []
for t, k, g in hits:
    gap = {'tick': 0.045, 'thump': 0.15, 'impact': 0.12, 'whoosh': 0.15}[k]
    if t - last.get(k, -9) < gap or t > dur - 0.05: continue
    last[k] = t; kept.append((t, k, g))
N = int(dur * SR); sfx = np.zeros(N + SR)
for t, k, g in kept:
    s = tick(rng.uniform(0.9, 1.12)) if k == 'tick' else SND[k]()
    gain = {'tick': 0.35, 'thump': 0.9, 'impact': 1.0, 'whoosh': 0.6}[k] * g
    i = int(t * SR); sfx[i:i + len(s)] += s * gain
sfx = bp(sfx, 150, 5000, 4)[:N]
voice = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', f'{R}/vo/vo_{short}.mp3', '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True).stdout, np.float32).astype(np.float64)
v = np.zeros(N); v[:min(N, len(voice))] = voice[:N]
meter = pyln.Meter(SR)
v = pyln.normalize.loudness(v, meter.integrated_loudness(v), -16.0)
LU_UNDER = 9.0
sfx = pyln.normalize.loudness(sfx, meter.integrated_loudness(sfx), -16.0 - LU_UNDER)
mix = v + sfx
import warnings; warnings.filterwarnings('ignore')
from scipy.ndimage import minimum_filter1d, uniform_filter1d
def limit(x, ceil_db=-1.5):
    ceil = 10 ** (ceil_db / 20); g = np.minimum(1, ceil / np.maximum(np.abs(x), 1e-9)); w = int(0.004 * SR)
    return x * uniform_filter1d(minimum_filter1d(g, 2 * w + 1), 2 * w + 1)
target = -15.0; raw = mix.copy()
for _ in range(6):
    st = lambda x: np.stack([x, x], 1)
    mix = limit(raw * 10 ** ((target - meter.integrated_loudness(st(raw))) / 20))
    err = -15.0 - meter.integrated_loudness(st(mix))
    if abs(err) < 0.1: break
    target += err
os.makedirs(f'{R}/build/audio', exist_ok=True)
sf.write(f'{R}/build/audio/mix_{short}.wav', np.stack([mix, mix], 1).astype(np.float32), SR, subtype='PCM_24')
sf.write(f'{R}/build/audio/sfx_{short}.wav', sfx.astype(np.float32), SR, subtype='PCM_24')
cnt = {k: sum(1 for x in kept if x[1] == k) for k in ('thump', 'tick', 'impact', 'whoosh')}
print(short, 'events', cnt, 'voice', round(meter.integrated_loudness(v), 1), 'sfx', round(meter.integrated_loudness(sfx), 1), 'mix(stereo)', round(meter.integrated_loudness(np.stack([mix, mix], 1)), 1))
