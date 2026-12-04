"""Remove music from episode audio: keep only the Demucs 'vocals' stem (speech).
usage: python3 demusic.py in_media ss dur out.wav   (out: 48 kHz stereo float WAV)
Also prints how much non-vocal energy was removed and how much is left (second pass check)."""
import sys, subprocess
import numpy as np
import torch
from demucs.pretrained import get_model
from demucs.apply import apply_model

torch.set_num_threads(4)
_model = None


def model():
    global _model
    if _model is None:
        _model = get_model("htdemucs_ft")
        _model.eval()
    return _model


def load(src, ss=None, dur=None, sr=44100):
    cmd = ["ffmpeg", "-v", "error"]
    if ss is not None:
        cmd += ["-ss", f"{float(ss):.3f}"]
    cmd += ["-i", src]
    if dur is not None:
        cmd += ["-t", f"{float(dur):.3f}"]
    cmd += ["-ac", "2", "-ar", str(sr), "-f", "f32le", "-"]
    a = np.frombuffer(subprocess.run(cmd, capture_output=True, check=True).stdout, np.float32)
    return a.reshape(-1, 2).T.copy()


def separate(x):
    m = model()
    wav = torch.from_numpy(x)
    ref = wav.mean(0)
    mu, sd = ref.mean(), ref.std() + 1e-8
    with torch.no_grad():
        out = apply_model(m, ((wav - mu) / sd)[None], shifts=1, split=True, overlap=0.25, progress=False)[0]
    out = out * sd + mu
    stems = {n: out[i].numpy() for i, n in enumerate(m.sources)}
    return stems


def db(x):
    return 10 * np.log10(np.mean(x ** 2) + 1e-12)


def save(path, x, sr_in=44100, sr_out=48000):
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(sr_in), "-ac", "2", "-i", "-",
                    "-ar", str(sr_out), "-c:a", "pcm_f32le", path], input=x.T.astype(np.float32).tobytes(), check=True)


if __name__ == "__main__":
    src, ss, dur, out = sys.argv[1:5]
    x = load(src, ss, dur)
    st = separate(x)
    v = st["vocals"]
    rest = sum(st[k] for k in st if k != "vocals")
    # second pass: what still separates out as music from the vocal stem
    st2 = separate(v)
    v2 = st2["vocals"]
    rest2 = sum(st2[k] for k in st2 if k != "vocals")
    print(f"{out}: original {db(x):.1f} dB | music removed {db(rest):.1f} dB | "
          f"residual music in kept stem {db(rest2):.1f} dB (vs speech {db(v2):.1f} dB)")
    save(out, v2)
