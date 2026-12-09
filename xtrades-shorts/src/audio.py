"""Synthesized SFX tied to on-screen events + mix with the voiceover.

SFX energy is kept in ~150 Hz - 5 kHz so it survives phone speakers (no sub-bass).
The SFX bus is set ~9 LU under the voice, then the mix is normalized to -15 LUFS.
"""
import subprocess, json, os
import numpy as np
import pyloudnorm as pyln
from scipy.signal import butter, sosfilt

SR = 48000
rng = np.random.default_rng(3)


def bp(x, lo, hi, order=4):
    return sosfilt(butter(order, [lo, hi], btype='band', fs=SR, output='sos'), x)


def hp(x, f, order=4):
    return sosfilt(butter(order, f, btype='high', fs=SR, output='sos'), x)


def env(n, attack, decay_tau):
    t = np.arange(n) / SR
    a = np.clip(t / max(attack, 1e-4), 0, 1)
    return a * np.exp(-t / decay_tau)


def sweep(f0, f1, dur, curve=3.0):
    n = int(dur * SR); t = np.arange(n) / SR
    f = f1 + (f0 - f1) * np.exp(-curve * t / dur)
    return np.sin(2 * np.pi * np.cumsum(f) / SR)


def norm(x):
    return x / (np.max(np.abs(x)) + 1e-9)


def thump():
    # warm low-mid knock (fundamental ~170 Hz, not sub) + papery transient
    d = 0.22; n = int(d * SR)
    body = sweep(260, 150, d, 5) * env(n, 0.002, 0.055)
    knock = np.sin(2 * np.pi * 420 * np.arange(n) / SR) * env(n, 0.001, 0.02) * 0.5
    click = bp(rng.normal(0, 1, n), 1200, 4500) * env(n, 0.0005, 0.006) * 0.6
    return norm(hp(body + knock + click, 140))


def pop():
    d = 0.12; n = int(d * SR)
    tone = sweep(900, 420, d, 6) * env(n, 0.001, 0.035)
    click = bp(rng.normal(0, 1, n), 2000, 5000) * env(n, 0.0005, 0.004) * 0.5
    return norm(hp(tone + click, 200)) * 0.8


def tick():
    d = 0.035; n = int(d * SR)
    ping = np.sin(2 * np.pi * 2600 * np.arange(n) / SR) * env(n, 0.0003, 0.006)
    noise = bp(rng.normal(0, 1, n), 2500, 5000) * env(n, 0.0002, 0.003)
    return norm(ping * 0.6 + noise) * 0.75


def impact():
    d = 0.6; n = int(d * SR)
    body = sweep(320, 155, d, 4) * env(n, 0.002, 0.12)
    mid = np.sin(2 * np.pi * 520 * np.arange(n) / SR) * env(n, 0.001, 0.05) * 0.45
    crack = bp(rng.normal(0, 1, n), 700, 4500) * env(n, 0.0008, 0.05) * 0.9
    tail = bp(rng.normal(0, 1, n), 300, 1800) * env(n, 0.01, 0.18) * 0.25
    return norm(hp(body + mid + crack + tail, 150))


def whoosh():
    d = 0.38; n = int(d * SR)
    x = rng.normal(0, 1, n)
    # sweep a band-pass up by crossfading 4 bands
    bands = [(500, 1100), (900, 1900), (1500, 3000), (2400, 4800)]
    t = np.linspace(0, 1, n)
    out = np.zeros(n)
    for i, (lo, hi) in enumerate(bands):
        w = np.clip(1 - np.abs(t * (len(bands) - 1) - i), 0, 1)
        out += bp(x, lo, hi) * w
    shape = np.sin(np.pi * t) ** 1.6
    return norm(out * shape) * 0.9


BANK = {k: f() for k, f in dict(thump=thump, pop=pop, tick=tick, impact=impact, whoosh=whoosh).items()}
# relative levels inside the SFX bus
LEVEL = dict(thump=0.8, pop=0.6, tick=0.45, impact=1.0, whoosh=0.55)


# gentle leveler, then a fast peak catcher, so the final limiter only touches stray peaks
VOICE_CHAIN = ('highpass=f=80,acompressor=threshold=-26dB:ratio=4:attack=1.5:release=60:knee=6,'
               'acompressor=threshold=-12dB:ratio=10:attack=0.3:release=30')


def load(path, af=None):
    return np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', path] + (['-af', af] if af else []) + ['-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'],
                                        capture_output=True).stdout, dtype=np.float32).astype(np.float64)


def limit(x, ceiling_db=-1.0, look_ms=5, release_ms=80):
    """look-ahead peak limiter with smooth release, gain computed per 1 ms block"""
    from scipy.ndimage import minimum_filter1d
    c = 10 ** (ceiling_db / 20)
    B = SR // 1000
    nb = (len(x) + B - 1) // B
    xp = np.pad(np.abs(x), (0, nb * B - len(x)))
    peaks = xp.reshape(nb, B).max(axis=1)
    need = np.minimum(1.0, c / (peaks + 1e-12))
    need = minimum_filter1d(need, 2 * look_ms + 1)
    a = np.exp(-1.0 / release_ms)
    g = np.empty(nb); cur = 1.0
    for i in range(nb):
        v = need[i]
        cur = v if v < cur else min(v, 1.0 - (1.0 - cur) * a)
        g[i] = cur
    gs = np.interp(np.arange(len(x)), np.arange(nb) * B + B / 2, g)
    return x * gs


def build_sfx(events, n):
    bus = np.zeros(n)
    last = {}
    for t, kind, gain in sorted(events):
        # avoid machine-gun stacking of identical sounds
        if kind in last and t - last[kind] < 0.03:
            continue
        last[kind] = t
        s = BANK[kind] * LEVEL[kind] * gain * (1 + rng.uniform(-0.06, 0.06))
        i = int(t * SR)
        if i >= n: continue
        j = min(n, i + len(s))
        bus[i:j] += s[:j - i]
    return bus


def mix(voice_path, events, total, out_wav, sfx_under=9.0, target=-15.0):
    meter = pyln.Meter(SR)
    v = load(voice_path, VOICE_CHAIN)
    n = int(total * SR)
    v = np.pad(v, (0, max(0, n - len(v))))[:n]
    s = build_sfx(events, n)
    Lv = meter.integrated_loudness(v)
    Ls = meter.integrated_loudness(s)
    s *= 10 ** ((Lv - sfx_under - Ls) / 20)
    m = v + s
    g_total = 1.0
    g_total = 10 ** ((target - meter.integrated_loudness(m)) / 20)
    for _ in range(6):
        Lm = meter.integrated_loudness(limit(m * g_total))
        if abs(Lm - target) < 0.05:
            break
        g_total *= 10 ** ((target - Lm) / 20)
    pre = m * g_total
    m = limit(pre)
    Lm = meter.integrated_loudness(m)
    gr = 20 * np.log10(np.max(np.abs(pre)) / np.max(np.abs(m)))
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f64le', '-ar', str(SR), '-ac', '1', '-i', '-', '-ac', '2', '-c:a', 'pcm_s24le', out_wav],
                   input=m.astype(np.float64).tobytes(), check=True)
    vs = v * g_total; ss = s * g_total
    return dict(voice_lufs=round(meter.integrated_loudness(vs), 2), sfx_lufs=round(meter.integrated_loudness(ss), 2),
                mix_lufs=round(meter.integrated_loudness(m), 2), peak_dbfs=round(20 * np.log10(np.max(np.abs(m))), 2), n_events=len(events), limiter_max_gr_db=round(float(gr), 2))


def sfx_spectrum_report():
    """share of SFX energy below 150 Hz and inside 150 Hz-5 kHz"""
    out = {}
    for k, x in BANK.items():
        X = np.abs(np.fft.rfft(x, 1 << 16)) ** 2; f = np.fft.rfftfreq(1 << 16, 1 / SR)
        tot = X.sum()
        out[k] = dict(sub150=round(X[f < 150].sum() / tot * 100, 1), band150_5k=round(X[(f >= 150) & (f <= 5000)].sum() / tot * 100, 1))
    return out


if __name__ == '__main__':
    print(json.dumps(sfx_spectrum_report(), indent=1))
