"""Find where a snippet of one rip occurs in another by audio-envelope cross-correlation.
usage: python3 match.py target.mp4 ref.mp4 t1 [t2 ...]   (snippet = 12 s of ref starting at t)"""
import sys, os, subprocess, numpy as np
SR, HOP = 4000, 40   # 100 envelope frames per second

def env(src, ss=None, dur=None):
    cmd = ['ffmpeg', '-v', 'error']
    if ss is not None: cmd += ['-ss', str(ss)]
    cmd += ['-i', src]
    if dur is not None: cmd += ['-t', str(dur)]
    cmd += ['-vn', '-ac', '1', '-ar', str(SR), '-af', 'highpass=f=200', '-f', 's16le', '-']
    a = np.frombuffer(subprocess.run(cmd, capture_output=True).stdout, np.int16).astype(np.float32)
    n = len(a) // HOP
    e = np.log1p(np.sqrt((a[:n * HOP].reshape(n, HOP) ** 2).mean(1)))
    return np.diff(e, prepend=e[0])   # onset-like

tgt, ref = sys.argv[1:3]
cache = tgt + '.env.npy'
E = np.load(cache) if os.path.exists(cache) else env(tgt)
if not os.path.exists(cache): np.save(cache, E)
for t in map(float, sys.argv[3:]):
    q = env(ref, t, 12)
    q = (q - q.mean()) / (q.std() + 1e-9)
    n = len(E) + len(q)
    N = 1 << (n - 1).bit_length()
    c = np.fft.irfft(np.fft.rfft(E, N) * np.conj(np.fft.rfft(q, N)), N)[:len(E) - len(q)]
    # local normalization
    cs = np.cumsum(np.concatenate([[0], E])); cs2 = np.cumsum(np.concatenate([[0], E ** 2]))
    m = len(q); mu = (cs[m:] - cs[:-m])[:len(c)] / m; sd = np.sqrt(np.maximum((cs2[m:] - cs2[:-m])[:len(c)] / m - mu ** 2, 1e-9))
    z = c / (sd * m)
    i = int(np.argmax(z)); z2 = np.sort(z)[-50]
    print(f"ref {t:9.2f} -> target {i / 100:9.2f}  score {z[i]:.3f} (runner-up level {z2:.3f})")
