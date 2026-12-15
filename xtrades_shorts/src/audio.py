"""Synth SFX tied to on-screen events + mix under the voice at -15 LUFS."""
import subprocess, json, random
import numpy as np
import soundfile as sf
import pyloudnorm as pyln
from scipy.signal import butter, sosfilt

SR = 48000
rng = np.random.default_rng(1)

def env(n, attack, decay):
    t = np.arange(n) / SR
    a = np.clip(t / max(attack, 1e-4), 0, 1)
    return a * np.exp(-t / decay)

def bp(x, lo, hi, order=2):
    return sosfilt(butter(order, [lo, hi], 'bandpass', fs=SR, output='sos'), x)

def sweep(f0, f1, dur):
    n = int(dur * SR)
    f = np.geomspace(f0, f1, n)
    return np.sin(2 * np.pi * np.cumsum(f) / SR)

def thump(var=0):
    d = 0.22; n = int(d * SR)
    body = sweep(240 + 20 * var, 150, d) * env(n, 0.002, 0.055)
    body += 0.5 * sweep(480, 300, d) * env(n, 0.001, 0.03)
    click = bp(rng.normal(0, 1, n), 900, 3500) * env(n, 0.0005, 0.008) * 0.6
    return body + click

def tick(var=0):
    d = 0.05; n = int(d * SR)
    f = 2600 + 900 * var
    s = np.sin(2 * np.pi * f * np.arange(n) / SR) * env(n, 0.0005, 0.010)
    s += 0.4 * bp(rng.normal(0, 1, n), 2000, 4500) * env(n, 0.0003, 0.004)
    return s

def impact(var=0):
    d = 0.6; n = int(d * SR)
    body = sweep(320, 160, d) * env(n, 0.002, 0.13)
    mid = sweep(900, 500, d) * env(n, 0.001, 0.06) * 0.5
    nz = bp(rng.normal(0, 1, n), 400, 4200) * env(n, 0.001, 0.09) * 0.9
    snap = bp(rng.normal(0, 1, n), 1500, 5000) * env(n, 0.0003, 0.012) * 0.8
    return body + mid + nz + snap

def whoosh(var=0):
    d = 0.42; n = int(d * SR)
    x = rng.normal(0, 1, n)
    out = np.zeros(n)
    segs = 8
    for i in range(segs):
        fc = 500 * (7 ** (i / (segs - 1)))
        y = bp(x, fc / 1.5, min(fc * 1.5, 7000))
        w = np.exp(-0.5 * ((np.arange(n) / n - (i + 0.5) / segs) / (0.75 / segs)) ** 2)
        out += y * w
    t = np.arange(n) / n
    return out * np.sin(np.pi * t) ** 1.5 * 1.6

GEN = {'thump': thump, 'tick': tick, 'impact': impact, 'whoosh': whoosh}
GAIN_DB = {'thump': -1.0, 'tick': -9.0, 'impact': 1.0, 'whoosh': -4.0}

def load_voice(mp3, offset, dur):
    wav = subprocess.run(['ffmpeg', '-v', 'error', '-i', mp3, '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True).stdout
    v = np.frombuffer(wav, np.float32).astype(np.float64)
    out = np.zeros(int(dur * SR))
    o = int(offset * SR)
    out[o:o + len(v)] = v[:len(out) - o]
    return out

def build_sfx(events, dur):
    out = np.zeros(int(dur * SR))
    r = random.Random(3)
    last = {}
    for t, kind, g in sorted(events):
        if t < 0 or t >= dur: continue
        # de-dupe events of the same kind closer than 40 ms
        if kind in last and t - last[kind] < 0.04: continue
        last[kind] = t
        s = GEN[kind](r.uniform(-1, 1)) * 10 ** ((GAIN_DB[kind] + g) / 20)
        i = int(t * SR)
        m = min(len(s), len(out) - i)
        out[i:i + m] += s[:m]
    # keep energy in 150 Hz - 5 kHz for phone speakers
    out = sosfilt(butter(4, 150, 'highpass', fs=SR, output='sos'), out)
    out = sosfilt(butter(4, 5500, 'lowpass', fs=SR, output='sos'), out)
    return out

def mix(voice_mp3, events, dur, offset, out_wav, under_lu=9.0, target=-15.0):
    meter = pyln.Meter(SR)
    v = load_voice(voice_mp3, offset, dur)
    s = build_sfx(events, dur)
    lv = meter.integrated_loudness(v)
    ls = meter.integrated_loudness(s)
    s *= 10 ** (((lv - under_lu) - ls) / 20)
    m = v + s
    lm = meter.integrated_loudness(m)
    m *= 10 ** ((target - lm) / 20)
    tmp = out_wav + '.pre.wav'
    sf.write(tmp, np.stack([m, m], 1).astype(np.float32), SR, subtype='FLOAT')
    # true-peak safety limiter, then re-trim gain to target
    subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', tmp, '-af', 'alimiter=limit=0.83:attack=2:release=40:level=disabled,aresample=48000',
                    '-c:a', 'pcm_f32le', out_wav + '.lim.wav'], check=True)
    y, _ = sf.read(out_wav + '.lim.wav')
    ly = meter.integrated_loudness(y)
    y *= 10 ** ((target - ly) / 20)
    sf.write(out_wav, y.astype(np.float32), SR, subtype='FLOAT')
    return {'voice_lufs_raw': round(lv, 2), 'sfx_vs_voice_lu': round((meter.integrated_loudness(s)) - lv, 2),
            'final_lufs': round(meter.integrated_loudness(y), 2)}
