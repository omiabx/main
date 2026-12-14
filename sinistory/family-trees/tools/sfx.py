"""Synthesized original SFX (48 kHz mono float32). No samples, no beds."""
import numpy as np
from scipy.signal import butter, sosfilt

SR = 48000
rng = np.random.default_rng(7)


def _t(d):
    return np.arange(int(d * SR)) / SR


def _bp(x, lo, hi, order=2):
    sos = butter(order, [lo, hi], btype='band', fs=SR, output='sos')
    return sosfilt(sos, x)


def _hp(x, f, order=2):
    return sosfilt(butter(order, f, btype='high', fs=SR, output='sos'), x)


def _lp(x, f, order=2):
    return sosfilt(butter(order, f, btype='low', fs=SR, output='sos'), x)


def _norm(x, peak_db):
    m = np.max(np.abs(x)) + 1e-9
    return (x / m * 10 ** (peak_db / 20)).astype(np.float32)


def whoosh(d=0.5, peak=-17, f0=300, f1=3500, rise=0.6):
    """Band-limited noise with a sweeping centre frequency."""
    n = int(d * SR)
    noise = rng.standard_normal(n)
    out = np.zeros(n)
    blocks = 24
    edges = np.linspace(0, n, blocks + 1).astype(int)
    for i in range(blocks):
        a, b = edges[i], edges[i + 1]
        p = i / (blocks - 1)
        fc = f0 * (f1 / f0) ** (p if p < rise else (1 - (p - rise) / (1 - rise)) * 1.0)
        lo, hi = max(60, fc * 0.5), min(16000, fc * 1.8)
        pad = 2000
        a0 = max(0, a - pad)
        seg = _bp(noise[a0:b], lo, hi)
        out[a:b] = seg[a - a0:]
    tt = np.linspace(0, 1, n)
    env = np.where(tt < rise, (tt / rise) ** 2, ((1 - tt) / (1 - rise)) ** 1.5)
    return _norm(out * env, peak)


def pop(peak=-15, f0=950, f1=320, d=0.09):
    t = _t(d)
    f = f1 + (f0 - f1) * np.exp(-t * 60)
    ph = 2 * np.pi * np.cumsum(f) / SR
    x = np.sin(ph) * np.exp(-t * 45)
    x[:48] *= np.linspace(0, 1, 48)
    return _norm(x, peak)


def tick(peak=-24):
    t = _t(0.03)
    x = _hp(rng.standard_normal(len(t)), 2500) * np.exp(-t * 300)
    return _norm(x, peak)


def stamp(peak=-9):
    t = _t(0.35)
    f = 55 + 70 * np.exp(-t * 40)
    thump = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 18)
    slap = _bp(rng.standard_normal(len(t)), 300, 3500) * np.exp(-t * 70)
    paper = _bp(rng.standard_normal(len(t)), 1500, 7000) * np.exp(-t * 25) * 0.15
    x = thump * 1.0 + slap * 0.8 + paper
    return _norm(np.tanh(x * 1.6), peak)


def hit(peak=-8):
    t = _t(0.6)
    f = 42 + 90 * np.exp(-t * 25)
    body = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 7)
    crack = _bp(rng.standard_normal(len(t)), 200, 5000) * np.exp(-t * 50)
    x = np.tanh((body * 1.2 + crack * 0.7) * 2.0)
    return _norm(x, peak)


def key(peak=-21):
    """One typewriter key strike, slightly randomised."""
    d = 0.06
    t = _t(d)
    fr = rng.uniform(1800, 3200)
    click = np.sin(2 * np.pi * fr * t) * np.exp(-t * rng.uniform(180, 260))
    clack = _bp(rng.standard_normal(len(t)), 800, 6000) * np.exp(-t * 220)
    thud = np.sin(2 * np.pi * rng.uniform(140, 200) * t) * np.exp(-t * 90) * 0.5
    x = click * 0.5 + clack + thud
    return _norm(x, peak + rng.uniform(-2, 1.5))


def ding(peak=-16, f=1760.0, d=1.2):
    t = _t(d)
    x = (np.sin(2 * np.pi * f * t) * np.exp(-t * 3.2)
         + 0.5 * np.sin(2 * np.pi * f * 2.76 * t) * np.exp(-t * 6)
         + 0.25 * np.sin(2 * np.pi * f * 5.40 * t) * np.exp(-t * 10))
    x[:96] *= np.linspace(0, 1, 96)
    return _norm(x, peak)


def shutter(peak=-15):
    out = np.zeros(int(0.16 * SR))
    for off, amp in ((0.0, 1.0), (0.07, 0.75)):
        c = _bp(rng.standard_normal(int(0.035 * SR)), 1200, 9000)
        c *= np.exp(-np.arange(len(c)) / SR * 140) * amp
        a = int(off * SR)
        out[a:a + len(c)] += c
    return _norm(out, peak)


def scratch(peak=-12, d=0.45):
    t = _t(d)
    rate = 1 + 0.9 * np.sin(2 * np.pi * 3.2 * t)
    f = 400 * rate + 1200 * rate ** 2
    tone = np.sign(np.sin(2 * np.pi * np.cumsum(f) / SR)) * 0.3
    noise = _bp(rng.standard_normal(len(t)), 600, 4000) * 0.6
    x = (tone + noise) * np.clip(np.sin(np.pi * t / d), 0, 1)
    return _norm(_lp(x, 6000), peak)


def melt(peak=-16, d=0.9):
    """Descending wobbly glide for the melt."""
    t = _t(d)
    f = 520 * (0.35 ** (t / d)) * (1 + 0.04 * np.sin(2 * np.pi * 9 * t))
    x = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 2.2)
    x[:240] *= np.linspace(0, 1, 240)
    return _norm(x, peak)
