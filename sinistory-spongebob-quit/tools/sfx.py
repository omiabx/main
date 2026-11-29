"""Synthesized SFX (original, no third-party samples). 48 kHz stereo float32."""
import numpy as np, scipy.signal as ss, soundfile as sf, os
SR = 48000
rng = np.random.default_rng(7)

def env_exp(n, tau):
    return np.exp(-np.arange(n) / (tau * SR))

def norm(x, peak=0.9):
    m = np.max(np.abs(x)) + 1e-9
    return x / m * peak

def stereo(x, width=0.0):
    if width <= 0: return np.stack([x, x], 1)
    d = int(width * SR / 1000)
    return np.stack([x, np.concatenate([np.zeros(d), x[:-d]])], 1)

def bp(x, lo, hi, order=2):
    sos = ss.butter(order, [lo, hi], btype='band', fs=SR, output='sos'); return ss.sosfilt(sos, x)

def lp(x, f, order=2):
    sos = ss.butter(order, f, btype='low', fs=SR, output='sos'); return ss.sosfilt(sos, x)

def hp(x, f, order=2):
    sos = ss.butter(order, f, btype='high', fs=SR, output='sos'); return ss.sosfilt(sos, x)

def whoosh(dur=0.45):
    n = int(dur * SR); t = np.arange(n) / SR
    noise = rng.standard_normal(n)
    # time-varying band-pass sweep via short blocks
    out = np.zeros(n); blk = 256
    f0, f1 = 300, 3200
    for i in range(0, n, blk):
        p = i / n; fc = f0 * (f1 / f0) ** (np.sin(np.pi * p) * 0.9)
        seg = noise[max(0, i - 2048):i + blk]
        y = bp(seg, fc * 0.6, min(fc * 1.6, 20000))
        out[i:i + blk] = y[-len(out[i:i + blk]):]
    shape = np.sin(np.pi * np.clip(t / dur, 0, 1)) ** 1.6
    x = norm(out * shape, 0.8)
    L = x * (0.6 + 0.4 * t / dur); R = x * (1.0 - 0.4 * t / dur)  # slight pan travel
    return np.stack([L, R], 1)

def pop(dur=0.12):
    n = int(dur * SR); t = np.arange(n) / SR
    f = 900 * np.exp(-t * 28) + 380
    ph = 2 * np.pi * np.cumsum(f) / SR
    x = np.sin(ph) * env_exp(n, 0.025)
    click = hp(rng.standard_normal(n), 2000) * env_exp(n, 0.002) * 0.3
    return stereo(norm(x + click, 0.85))

def stamp(dur=0.35):
    n = int(dur * SR); t = np.arange(n) / SR
    thump = np.sin(2 * np.pi * (95 * np.exp(-t * 9) + 45) * t) * env_exp(n, 0.07)
    slap = bp(rng.standard_normal(n), 400, 3500) * env_exp(n, 0.012)
    rattle = bp(rng.standard_normal(n), 1500, 6000) * env_exp(n, 0.04) * 0.15
    return stereo(norm(thump * 1.0 + slap * 0.8 + rattle, 0.95), 0.4)

def type_key(n_ms=60):
    n = int(n_ms / 1000 * SR)
    clack = bp(rng.standard_normal(n), 1800, 7000) * env_exp(n, 0.006)
    body = bp(rng.standard_normal(n), 300, 1200) * env_exp(n, 0.015) * 0.6
    return clack + body

def typewriter(keys=8, rate=0.085, ding=False):
    total = int((keys * rate + 0.15) * SR); x = np.zeros(total)
    for k in range(keys):
        st = int((k * rate + rng.uniform(-0.012, 0.012)) * SR)
        kk = type_key() * rng.uniform(0.7, 1.0); st = max(0, st)
        x[st:st + len(kk)] += kk[:total - st]
    return stereo(norm(x, 0.8), 0.2)

def ding(dur=1.4, f=1760):
    n = int(dur * SR); t = np.arange(n) / SR
    partials = [(1, 1.0, 0.9), (2.76, 0.45, 0.35), (5.4, 0.25, 0.18), (8.93, 0.12, 0.1)]
    x = sum(a * np.sin(2 * np.pi * f * r * t) * env_exp(n, tau) for r, a, tau in partials)
    x *= np.minimum(1, t / 0.002)
    return stereo(norm(x, 0.7), 0.3)

def hit(dur=0.7):
    n = int(dur * SR); t = np.arange(n) / SR
    boom = np.sin(2 * np.pi * (70 * np.exp(-t * 6) + 38) * t) * env_exp(n, 0.22)
    crack = lp(rng.standard_normal(n), 2500) * env_exp(n, 0.03) * 0.6
    tail = lp(rng.standard_normal(n), 600) * env_exp(n, 0.25) * 0.15
    x = np.tanh((boom + crack + tail) * 1.8)
    return stereo(norm(x, 0.95), 0.6)

def scratch(dur=0.55):
    n = int(dur * SR); t = np.arange(n) / SR
    # tape-speed curve: forward-back-forward
    speed = 1 + 2.2 * np.sin(2 * np.pi * 3.2 * t) * np.exp(-t * 1.5)
    ph = np.cumsum(speed) / SR
    base = rng.standard_normal(int(SR * 2))
    idx = np.clip((ph * SR * 0.6).astype(int) + 1000, 0, len(base) - 1)
    src = base[idx]
    out = np.zeros(n); blk = 256
    for i in range(0, n, blk):
        fc = 500 + 2200 * abs(speed[i]) / 3.2
        seg = src[max(0, i - 2048):i + blk]
        out[i:i + blk] = bp(seg, fc * 0.5, min(fc * 1.8, 18000))[-len(out[i:i + blk]):]
    shape = np.minimum(1, t / 0.01) * np.minimum(1, (dur - t) / 0.08)
    return stereo(norm(out * shape, 0.8))

def shutter(dur=0.3):
    n = int(dur * SR); x = np.zeros(n)
    for st, a in [(0, 1.0), (0.055, 0.7), (0.11, 0.35)]:
        s0 = int(st * SR); m = int(0.04 * SR)
        c = bp(rng.standard_normal(m), 1200, 9000) * env_exp(m, 0.005) * a
        c += np.sin(2 * np.pi * 2200 * np.arange(m) / SR) * env_exp(m, 0.004) * 0.3 * a
        x[s0:s0 + m] += c
    return stereo(norm(x, 0.85), 0.25)

ALL = dict(whoosh=whoosh, pop=pop, stamp=stamp, typewriter=typewriter, ding=ding, hit=hit, scratch=scratch, shutter=shutter)

if __name__ == '__main__':
    out = os.path.join(os.path.dirname(__file__), 'sfx'); os.makedirs(out, exist_ok=True)
    for k, f in ALL.items():
        x = f(); n = len(x); fl = int(min(0.35 * n, 0.25 * SR))
        x[-fl:] *= np.linspace(1, 0, fl)[:, None] ** 2
        sf.write(os.path.join(out, k + '.wav'), x.astype(np.float32), SR)
    print('ok', sorted(os.listdir(out)))
