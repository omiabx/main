#!/usr/bin/env python3
"""Stage 4 audio: VO pieces + show clips (1 LU under narration) + synthesized SFX on graphics.
Usage: s4audio.py OUTDIR   (reads OUTDIR/timeline.json, writes OUTDIR/mix_raw.wav)"""
import sys, os, json, subprocess, re
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from s4render import SRC, VOFILE
S = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SR = 48000
out = sys.argv[1]; tl = json.load(open(f"{out}/timeline.json"))

def load(path, a=None, b=None):
    cmd = ["ffmpeg", "-nostdin", "-v", "error"]
    if a is not None: cmd += ["-ss", f"{a:.3f}"]
    cmd += ["-i", path]
    if b is not None: cmd += ["-t", f"{b - a:.3f}"]
    raw = subprocess.run(cmd + ["-vn", "-ac", "2", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True).stdout
    return np.frombuffer(raw, np.float32).reshape(-1, 2).copy()
def wav(p, x):
    subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-",
                    "-c:a", "pcm_s24le", p], input=np.ascontiguousarray(x, np.float32).tobytes(), check=True)
def lufs(x):
    p = f"{out}/_m.wav"
    if len(x) < SR * 3: x = np.concatenate([x] * int(np.ceil(SR * 3 / max(len(x), 1))))   # short clips: loop to measure
    wav(p, x)
    r = subprocess.run(["ffmpeg", "-nostdin", "-i", p, "-af", "ebur128", "-f", "null", "-"], capture_output=True, text=True).stderr
    return float(re.findall(r"I:\s+(-?[\d.]+) LUFS", r)[-1])
def fade(x, ms=12):
    n = min(int(SR * ms / 1000), len(x) // 2)
    if n: r = np.linspace(0, 1, n)[:, None]; x[:n] *= r; x[-n:] *= r[::-1]
    return x

total = int(tl["end"] * SR) + SR
mix = np.zeros((total, 2), np.float32)
VO = {k: load(f"{S}/vo/{f}.mp3") for k, f in VOFILE.items()}
vo_l = lufs(np.concatenate(list(VO.values())))
print("VO integrated", vo_l)
for p in tl["audio"]:
    if p["kind"] == "vo":
        seg = VO[p["key"]][int(p["src_in"] * SR):int(p["src_out"] * SR)].copy()
    else:
        seg = load(SRC[p["src"]][0], p["src_in"], p["src_out"])
        g = min(18.0, vo_l - 1.0 - lufs(seg)); seg *= 10 ** (g / 20)
        print(p["key"], "gain", round(g, 1))
    seg = fade(seg); i = int(p["out_in"] * SR); n = min(len(seg), total - i); mix[i:i + n] += seg[:n]

# ---------- synthesized SFX (originals) ----------
rng = np.random.default_rng(11)
def env(n, a, d): t = np.arange(n) / SR; return np.minimum(t / max(a, 1e-4), 1) * np.exp(-t / d)
def bp(x, lo, hi):
    X = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1 / SR); X[(f < lo) | (f > hi)] = 0; return np.fft.irfft(X, len(x))
def st(x, pan=0.0): return np.stack([x * (1 - max(pan, 0)), x * (1 + min(pan, 0))], 1)
def db(x, d): return x / (np.abs(x).max() + 1e-9) * 10 ** (d / 20)
def whoosh(dur=0.32):
    n = int(SR * dur); t = np.arange(n) / SR; x = rng.normal(0, 1, n); o = np.zeros(n); hop = 1024
    for k in range(0, n, hop):
        c = 300 + 2600 * np.sin(np.pi * min(k / n, 1)); seg = x[k:k + hop]
        o[k:k + hop] = bp(np.pad(seg, (0, hop - len(seg))), c * 0.6, c * 1.6)[:len(seg)]
    return db(o * np.sin(np.pi * t / dur) ** 2, -22)
def key_click():
    n = int(SR * 0.035); x = bp(rng.normal(0, 1, n), 1800, 7000) * env(n, 0.0005, 0.006)
    x += np.sin(2 * np.pi * rng.uniform(1100, 1500) * np.arange(n) / SR) * env(n, 0.0002, 0.003) * 0.6
    return db(x, -27 + rng.uniform(-2, 1))
def pin():
    n = int(SR * 0.16); t = np.arange(n) / SR
    x = np.sin(2 * np.pi * 210 * t * (1 - 0.3 * t)) * env(n, 0.001, 0.03) + bp(rng.normal(0, 1, n), 2000, 6000) * env(n, 0.0003, 0.004) * 0.5
    return db(x, -21)
def thump(f0=70, d=0.12, lvl=-16):
    n = int(SR * 0.35); t = np.arange(n) / SR
    x = np.sin(2 * np.pi * f0 * t * (1 - 0.6 * t)) * env(n, 0.002, d) + bp(rng.normal(0, 1, n), 200, 3000) * env(n, 0.0005, 0.02) * 0.7
    return db(x, lvl)
def scribble(dur=0.45):
    n = int(SR * dur); t = np.arange(n) / SR
    x = bp(rng.normal(0, 1, n), 2500, 8000) * (0.5 + 0.5 * np.sin(2 * np.pi * 9 * t) ** 2) * np.sin(np.pi * t / dur)
    return db(x, -28)
def shutter():
    a = bp(rng.normal(0, 1, int(SR * 0.05)), 1500, 9000) * env(int(SR * 0.05), 0.0005, 0.008)
    x = np.zeros(int(SR * 0.16)); x[:len(a)] += a; x[int(SR * 0.08):int(SR * 0.08) + len(a)] += a * 0.7
    return db(x, -22)
def put(x, t, pan=0.0):
    i = int(t * SR)
    if i < 0 or i >= total: return
    y = st(x, pan); n = min(len(y), total - i); mix[i:i + n] += y[:n]

counts = {}
for ev in tl["sfx"]:
    k, t = ev[0], ev[1]; counts[k] = counts.get(k, 0) + 1
    if k == "whoosh": put(whoosh(), t)
    elif k == "shutter": put(shutter(), t)
    elif k == "pin": put(pin(), t)
    elif k == "card": put(thump(110, 0.06, -20), t)
    elif k == "stamp": put(thump(62, 0.14, -15), t)
    elif k == "thump_big": put(thump(55, 0.18, -15), t)
    elif k == "scribble": put(scribble(), t)
    elif k == "scribble_s": put(scribble(0.3), t)
    elif k == "type":
        text, cps = ev[2], ev[3]
        for j, ch in enumerate(text):
            if ch != " ": put(key_click(), t + (j + 1) / cps - 0.01, pan=rng.uniform(-0.2, 0.2))
print("sfx", counts)
n = int(tl["end"] * SR); mix = mix[:n]
k = int(0.8 * SR); mix[-k:] *= np.linspace(1, 0, k)[:, None]
wav(f"{out}/mix_raw.wav", mix)
print("written", n / SR)
