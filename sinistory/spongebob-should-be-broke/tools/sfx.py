"""Synthesized original SFX (numpy only). All return mono float32 at 48 kHz, peak 1.0."""
import numpy as np

SR = 48000
rng = np.random.default_rng(7)


def _t(d):
    return np.arange(int(SR * d)) / SR


def _norm(x):
    return (x / (np.max(np.abs(x)) + 1e-9)).astype(np.float32)


def _band(x, lo, hi):
    X = np.fft.rfft(x)
    f = np.fft.rfftfreq(len(x), 1 / SR)
    m = ((f >= lo) & (f <= hi)).astype(float)
    # soft edges
    m = np.convolve(m, np.hanning(31) / np.hanning(31).sum(), mode="same")
    return np.fft.irfft(X * m, len(x))


def _sweep_band(x, f0, f1, width=0.6, blocks=48):
    """Time-varying band-pass by overlap-add of short FFT blocks."""
    n = len(x)
    out = np.zeros(n)
    hop = n // blocks
    win = np.hanning(hop * 2)
    for b in range(blocks):
        s = b * hop
        seg = x[s:s + hop * 2]
        if len(seg) < hop * 2:
            seg = np.pad(seg, (0, hop * 2 - len(seg)))
        fc = f0 * (f1 / f0) ** (b / max(1, blocks - 1))
        y = _band(seg * win, fc * (1 - width / 2), fc * (1 + width))
        e = min(n, s + hop * 2)
        out[s:e] += y[: e - s]
    return out


def whoosh(d=0.42, up=True):
    t = _t(d)
    n = rng.standard_normal(len(t))
    y = _sweep_band(n, 300 if up else 2500, 2500 if up else 300, width=0.9)
    env = np.sin(np.pi * np.clip(t / d, 0, 1)) ** 2
    env *= np.exp(-1.2 * t / d)
    return _norm(y * env)


def pop(d=0.09):
    t = _t(d)
    f = 900 * np.exp(-t * 38) + 180
    ph = 2 * np.pi * np.cumsum(f) / SR
    y = np.sin(ph) * np.exp(-t * 45)
    click = rng.standard_normal(len(t)) * np.exp(-t * 900) * 0.5
    return _norm(y + click)


def stamp(d=0.32):
    t = _t(d)
    thump = np.sin(2 * np.pi * (95 * np.exp(-t * 6)) * t) * np.exp(-t * 18)
    slap = _band(rng.standard_normal(len(t)), 400, 5000) * np.exp(-t * 60)
    return _norm(thump * 1.0 + slap * 0.9)


def type_key(d=0.05, seed=None):
    r = np.random.default_rng(seed)
    t = _t(d)
    n = r.standard_normal(len(t))
    clack = _band(n, 1500, 7000) * np.exp(-t * 260)
    body = np.sin(2 * np.pi * r.uniform(170, 230) * t) * np.exp(-t * 120) * 0.6
    return _norm(clack + body)


def ding(d=1.1):
    t = _t(d)
    y = np.zeros_like(t)
    for k, a in [(1.0, 1.0), (2.76, 0.5), (5.4, 0.25), (8.9, 0.1)]:
        y += a * np.sin(2 * np.pi * 2100 * k * t) * np.exp(-t * (3.5 + k))
    y *= np.minimum(1, t / 0.002)
    return _norm(y)


def hit(d=0.7):
    t = _t(d)
    boom = np.sin(2 * np.pi * (70 * np.exp(-t * 3) + 30) * t) * np.exp(-t * 6)
    crack = _band(rng.standard_normal(len(t)), 800, 9000) * np.exp(-t * 40)
    return _norm(boom * 1.0 + crack * 0.7)


def scratch(d=0.55):
    t = _t(d)
    # back-and-forth: rate wobble driving a band-passed noise and a saw-ish buzz
    rate = np.sin(2 * np.pi * 3.2 * t) * np.exp(-t * 1.5)
    f = 500 + 1400 * np.abs(rate)
    ph = 2 * np.pi * np.cumsum(f) / SR
    buzz = np.sign(np.sin(ph)) * 0.25 + np.sin(ph * 0.5) * 0.5
    noise = _sweep_band(rng.standard_normal(len(t)), 2500, 700, width=0.8, blocks=24)
    env = np.minimum(1, t / 0.01) * np.exp(-t * 2.5)
    return _norm((buzz * 0.6 + noise) * env)


def shutter(d=0.16):
    t = _t(d)
    y = np.zeros_like(t)
    for off in (0.0, 0.07):
        tt = np.clip(t - off, 0, None)
        y += (t >= off) * _band(rng.standard_normal(len(t)), 1200, 9000) * np.exp(-tt * 300)
    return _norm(y)


def marker(d=0.35):
    t = _t(d)
    n = _band(rng.standard_normal(len(t)), 2500, 9000)
    am = 0.6 + 0.4 * np.sin(2 * np.pi * 14 * t)
    env = np.minimum(1, t / 0.02) * np.minimum(1, (d - t) / 0.05)
    return _norm(n * am * env)
