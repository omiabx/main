"""Synthesize event-locked SFX, mix under the VO, and master to about -15 LUFS.
usage: python3 sfx.py <vo.mp3> <events.json> <dur_seconds> <out_dir>
Outputs: sfx.wav (SFX bus), mix.wav (final mastered stereo 48k), mix_report.txt
"""
import json, subprocess, sys, re
import numpy as np

SR = 48000
rng = np.random.default_rng(7)


def band(x, lo=150.0, hi=5000.0, soft=0.25):
    """FFT band-pass with soft (raised-cosine) edges so energy stays in lo..hi."""
    n = len(x); X = np.fft.rfft(x, n * 2); f = np.fft.rfftfreq(n * 2, 1 / SR)
    m = np.ones_like(f)
    lo0, hi1 = lo * (1 - soft), hi * (1 + soft)
    m[f < lo0] = 0; r = (f >= lo0) & (f < lo); m[r] = 0.5 - 0.5 * np.cos(np.pi * (f[r] - lo0) / (lo - lo0))
    m[f > hi1] = 0; r = (f > hi) & (f <= hi1); m[r] = 0.5 + 0.5 * np.cos(np.pi * (f[r] - hi) / (hi1 - hi))
    return np.fft.irfft(X * m)[:n]


def env(n, a, d, curve=4.0):
    t = np.arange(n) / SR
    e = np.minimum(1, t / max(a, 1e-4)) * np.exp(-np.maximum(0, t - a) * curve / max(d, 1e-4))
    return e


def sweep(f0, f1, dur, k=3.0):
    n = int(dur * SR); t = np.arange(n) / SR
    f = f1 + (f0 - f1) * np.exp(-t * k / dur)
    return np.sin(2 * np.pi * np.cumsum(f) / SR)


def thump():
    d = 0.22; n = int(d * SR)
    body = sweep(230, 150, d, 4) * 0.9 + sweep(460, 300, d, 4) * 0.45
    nz = band(rng.standard_normal(n), 250, 1800) * 0.5
    x = (body + nz) * env(n, 0.002, 0.16, 5)
    return np.tanh(x * 1.6)


def tick():
    d = 0.03; n = int(d * SR)
    x = band(rng.standard_normal(n), 2200, 4800) * env(n, 0.0005, 0.02, 6) + np.sin(2 * np.pi * 3100 * np.arange(n) / SR) * env(n, 0.0005, 0.012, 6) * 0.6
    return x * 0.7


def pop():
    d = 0.11; n = int(d * SR)
    x = sweep(520, 980, d, 2) * env(n, 0.002, 0.07, 5) + band(rng.standard_normal(n), 800, 3500) * env(n, 0.001, 0.02, 6) * 0.3
    return x * 0.8


def impact():
    d = 0.6; n = int(d * SR)
    low = sweep(320, 160, d, 5) * 0.9 + sweep(640, 320, d, 5) * 0.5 + sweep(960, 480, d, 5) * 0.25
    nz = band(rng.standard_normal(n), 300, 4000) * env(n, 0.001, 0.12, 6) * 0.9
    snap = band(rng.standard_normal(n), 1500, 5000) * env(n, 0.0005, 0.03, 6) * 0.8
    x = low * env(n, 0.003, 0.45, 4.5) + nz + snap
    return np.tanh(x * 2.0) * 0.95


def whoosh():
    d = 0.42; n = int(d * SR); t = np.arange(n) / SR
    nz = rng.standard_normal(n)
    # crossfade three bands to fake a rising sweep
    bands = [band(nz, 400, 1200), band(nz, 900, 2500), band(nz, 1800, 4800)]
    p = t / d
    w = [np.clip(1 - 2 * p, 0, 1), 1 - np.abs(2 * p - 1), np.clip(2 * p - 1, 0, 1)]
    x = sum(b * ww for b, ww in zip(bands, w))
    e = np.sin(np.pi * np.clip(p, 0, 1)) ** 1.5
    return x * e * 1.1


BANK = {'thump': thump(), 'tick': tick(), 'pop': pop(), 'impact': impact(), 'whoosh': whoosh()}
# relative weights inside the SFX bus
W = {'thump': 0.85, 'tick': 0.35, 'pop': 0.6, 'impact': 1.0, 'whoosh': 0.6}
for k in BANK:
    b = band(BANK[k]); BANK[k] = b / (np.max(np.abs(b)) + 1e-9) * W[k]


def lufs(path):
    out = subprocess.run(['ffmpeg', '-hide_banner', '-nostats', '-i', path, '-af', 'ebur128=peak=true', '-f', 'null', '-'], capture_output=True, text=True).stderr
    i = float(re.findall(r'I:\s+(-?[\d.]+) LUFS', out)[-1]); tp = float(re.findall(r'Peak:\s+(-?[\d.]+) dBFS', out)[-1])
    return i, tp


def write_wav(path, x, ch=1):
    import wave
    x = np.clip(x, -1, 1); pcm = (x * 32767).astype('<i2')
    if ch == 2: pcm = np.repeat(pcm[:, None], 2, axis=1)
    with wave.open(path, 'wb') as w:
        w.setnchannels(ch); w.setsampwidth(2); w.setframerate(SR); w.writeframes(pcm.tobytes())


def main():
    vo, evp, dur, od = sys.argv[1], sys.argv[2], float(sys.argv[3]), sys.argv[4]
    N = int(np.ceil(dur * SR))
    # voice -> mono 48k float
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', vo, '-ac', '1', '-ar', str(SR), '-f', 's16le', '-'], capture_output=True).stdout
    v = np.frombuffer(raw, '<i2').astype(np.float64) / 32768
    voice = np.zeros(N); voice[:min(N, len(v))] = v[:N]
    events = json.load(open(evp))
    bus = np.zeros(N + SR)
    last = {}
    for e in events:
        k = e['type']; s = BANK[k]; i = int(e['time'] * SR)
        if k == 'tick' and i - last.get('tick', -10 ** 9) < int(0.03 * SR): continue  # de-dup clustered ticks
        last[k] = i
        bus[i:i + len(s)] += s * e.get('gain', 1)
    bus = bus[:N]
    write_wav(f'{od}/voice.wav', voice); write_wav(f'{od}/sfx_raw.wav', bus / (np.max(np.abs(bus)) + 1e-9) * 0.9)
    vi, _ = lufs(f'{od}/voice.wav'); si, _ = lufs(f'{od}/sfx_raw.wav')
    target_gap = 9.0  # SFX bus 9 LU under the voice
    g = 10 ** (((vi - target_gap) - si) / 20)
    sfx = bus / (np.max(np.abs(bus)) + 1e-9) * 0.9 * g
    write_wav(f'{od}/sfx.wav', sfx)
    mix = voice + sfx
    write_wav(f'{od}/premix.wav', mix / max(1, np.max(np.abs(mix)) / 0.98))
    # master: static gain to -15 LUFS, then a gentle true-peak limiter; one correction pass
    pi, _ = lufs(f'{od}/premix.wav'); gain_db = -15.0 - pi
    for _ in range(3):
        subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', f'{od}/premix.wav', '-af',
                        f'volume={gain_db:.2f}dB,alimiter=limit=0.84:attack=3:release=60:level=false,aresample=48000',
                        '-ac', '2', '-ar', '48000', f'{od}/mix.wav'], check=True)
        mi, mtp = lufs(f'{od}/mix.wav')
        if abs(mi + 15.0) < 0.2: break
        gain_db += (-15.0 - mi)
    sfx_i, _ = lufs(f'{od}/sfx.wav'); mi, mtp = lufs(f'{od}/mix.wav')
    # band energy check of the SFX bus
    S = np.abs(np.fft.rfft(sfx)) ** 2; f = np.fft.rfftfreq(len(sfx), 1 / SR)
    inband = S[(f >= 150) & (f <= 5000)].sum() / S.sum()
    rep = (f'voice {vi:.1f} LUFS | sfx bus {sfx_i:.1f} LUFS (gap {vi - sfx_i:.1f} LU) | sfx energy 150Hz-5kHz {inband * 100:.1f}% | '
           f'final mix {mi:.1f} LUFS, true peak {mtp:.1f} dBFS | events {len(events)}')
    open(f'{od}/mix_report.txt', 'w').write(rep + '\n'); print(rep)


if __name__ == '__main__':
    main()
