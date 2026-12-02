"""Sinistory frame compositor: navy evidence board, paper cards, polaroids, episode tags,
Ken Burns footage, typed text. Renders RGB frames into ffmpeg (H.264, 1080p30), mixes audio separately."""
import subprocess, numpy as np, os, json, math, functools
from PIL import Image, ImageDraw, ImageFont, ImageFilter

W, H, FPS = 1920, 1080, 30
A = "/home/user/main/sinistory/assets/"
F = {k: A + "fonts/" + v for k, v in dict(anton="Anton.ttf", type="SpecialElite.ttf", mono="CourierPrime.ttf",
                                          marker="PermanentMarker.ttf", hand="RockSalt.ttf", sans="Inter700.ttf").items()}
NAVY = (17, 24, 40); PAPER = (226, 219, 203); RED = (201, 35, 37); INK = (20, 20, 22); POL = (246, 243, 236)

@functools.lru_cache(None)
def font(name, size): return ImageFont.truetype(F[name], size)

def _noise(seed, amp):
    r = np.random.default_rng(seed).normal(0, amp, (H, W, 1)); return r

@functools.lru_cache(None)
def bg_navy():
    y, x = np.mgrid[0:H, 0:W]; d = np.sqrt(((x - W / 2) / (W / 1.6)) ** 2 + ((y - H / 2) / (H / 1.3)) ** 2)
    base = np.array(NAVY, float)[None, None, :] * (1.12 - 0.55 * np.clip(d, 0, 1.2)[..., None])
    img = np.clip(base + _noise(1, 2.2), 0, 255).astype(np.uint8); return Image.fromarray(img)

@functools.lru_cache(None)
def bg_paper():
    y, x = np.mgrid[0:H, 0:W]; d = np.sqrt(((x - W / 2) / (W / 1.5)) ** 2 + ((y - H / 2) / (H / 1.2)) ** 2)
    base = np.array(PAPER, float)[None, None, :] * (1.04 - 0.16 * np.clip(d, 0, 1.3) ** 2)[..., None]
    fib = Image.fromarray(np.uint8(np.random.default_rng(3).normal(128, 40, (H // 4, W // 4)))).filter(ImageFilter.GaussianBlur(1.2)).resize((W, H))
    img = base + (np.asarray(fib, float)[..., None] - 128) * 0.05 + _noise(2, 3.0)
    return Image.fromarray(np.clip(img, 0, 255).astype(np.uint8))

# ---------- footage ----------
class Footage:
    """Decodes a source range to frames (native size) at 30 fps."""
    def __init__(self, src, start, dur):
        self.src, self.start, self.dur = src, start, dur
        p = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height",
                            "-of", "csv=p=0", src], capture_output=True, text=True).stdout.split(",")
        self.w, self.h = int(p[0]), int(p[1])
        raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{start:.3f}", "-t", f"{dur + 0.2:.3f}", "-i", src,
                              "-vf", "fps=30,setsar=1", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True).stdout
        n = len(raw) // (self.w * self.h * 3)
        self.frames = np.frombuffer(raw[:n * self.w * self.h * 3], np.uint8).reshape(n, self.h, self.w, 3)
    def frame(self, t):
        i = min(len(self.frames) - 1, max(0, int(round(t * FPS)))); return Image.fromarray(self.frames[i])

def fill_frame(img, zoom=1.0, cx=0.5, cy=0.5, aspect_fix=True):
    """Scale to cover 16:9 then crop with zoom/pan (Ken Burns). 4:3 sources are cropped to 16:9."""
    sw, sh = img.size
    s = max(W / sw, H / sh) * zoom
    nw, nh = int(sw * s + 0.5), int(sh * s + 0.5)
    im = img.resize((nw, nh), Image.LANCZOS)
    x = int((nw - W) * cx); y = int((nh - H) * cy)
    return im.crop((x, y, x + W, y + H))

def episode_tag(canvas, text, alpha=1.0):
    d = ImageDraw.Draw(canvas, "RGBA"); f = font("type", 30)
    tw = d.textlength(text, font=f); x, y, ph, pv = 52, 968, 26, 14
    d.rectangle([x, y, x + tw + 2 * ph, y + 30 + 2 * pv], fill=(7, 7, 7, int(205 * alpha)))
    d.text((x + ph, y + pv - 2), text, font=f, fill=(236, 232, 224, int(255 * alpha)))

# ---------- polaroid ----------
def polaroid(photo, caption, width=760, angle=0.0):
    lines = caption.split("\n"); pw = width; border = int(pw * 0.045); bottom = int(pw * (0.17 if len(lines) == 1 else 0.24))
    ph_w = pw - 2 * border; ph_h = int(ph_w * photo.size[1] / photo.size[0])
    card = Image.new("RGBA", (pw, ph_h + border + bottom), POL + (255,))
    card.paste(photo.resize((ph_w, ph_h), Image.LANCZOS), (border, border))
    d = ImageDraw.Draw(card); fs = int(pw * (0.045 if len(lines) == 1 else 0.06)); f = font("marker", fs)
    while max(d.textlength(l, font=f) for l in lines) > pw - 3 * border and fs > 12: fs -= 2; f = font("marker", fs)
    lh = fs * 1.25; y0 = ph_h + border + (bottom - lh * len(lines)) / 2 - fs * 0.1
    for i, l in enumerate(lines):
        d.text(((pw - d.textlength(l, font=f)) / 2, y0 + i * lh), l, font=f, fill=(25, 25, 28))
    # subtle paper tone
    tone = Image.new("RGBA", card.size, (0, 0, 0, 0)); ImageDraw.Draw(tone).rectangle([0, 0, *card.size], outline=(0, 0, 0, 25), width=2)
    card = Image.alpha_composite(card, tone)
    # pushpin
    pin = Image.new("RGBA", card.size, (0, 0, 0, 0)); pd = ImageDraw.Draw(pin); r = int(pw * 0.022); cx = pw // 2
    pd.ellipse([cx - r + 3, border // 2 - r + 5, cx + r + 3, border // 2 + r + 5], fill=(0, 0, 0, 90))
    pd.ellipse([cx - r, border // 2 - r, cx + r, border // 2 + r], fill=(196, 28, 32, 255))
    pd.ellipse([cx - r * 0.45, border // 2 - r * 0.6, cx + r * 0.05, border // 2 - r * 0.1], fill=(255, 150, 150, 230))
    card = Image.alpha_composite(card, pin)
    rot = card.rotate(angle, resample=Image.BICUBIC, expand=True)
    sh = Image.new("RGBA", (rot.size[0] + 60, rot.size[1] + 60), (0, 0, 0, 0))
    a = rot.split()[3].point(lambda v: v * 0.55)
    shadow = Image.new("RGBA", rot.size, (0, 0, 0, 255)); shadow.putalpha(a)
    sh.paste(shadow, (34, 40), shadow); sh = sh.filter(ImageFilter.GaussianBlur(14))
    sh.alpha_composite(rot, (30, 30)); return sh

def place(canvas, layer, cx, cy, scale=1.0, alpha=1.0):
    if scale != 1.0: layer = layer.resize((max(1, int(layer.size[0] * scale)), max(1, int(layer.size[1] * scale))), Image.LANCZOS)
    if alpha < 1.0:
        l2 = layer.copy(); l2.putalpha(layer.split()[3].point(lambda v: int(v * alpha))); layer = l2
    canvas.alpha_composite(layer, (int(cx - layer.size[0] / 2), int(cy - layer.size[1] / 2)))

def ease_out_back(x, s=1.4):
    x = min(max(x, 0), 1) - 1; return 1 + (s + 1) * x ** 3 + s * x ** 2

def ease(x): x = min(max(x, 0), 1); return x * x * (3 - 2 * x)

# ---------- writer ----------
class Writer:
    def __init__(self, out):
        self.p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS),
                                   "-i", "-", "-c:v", "libx264", "-preset", "medium", "-crf", "17", "-pix_fmt", "yuv420p",
                                   "-profile:v", "high", "-movflags", "+faststart", out], stdin=subprocess.PIPE)
        self.n = 0
    def write(self, img):
        self.p.stdin.write(np.asarray(img.convert("RGB"), np.uint8).tobytes()); self.n += 1
    def close(self): self.p.stdin.close(); self.p.wait()

# ---------- audio ----------
SR = 48000
def load_audio(src, start=0.0, dur=None, fade=0.02):
    cmd = ["ffmpeg", "-v", "error", "-ss", f"{start:.3f}"] + (["-t", f"{dur:.3f}"] if dur else []) + ["-i", src, "-ac", "2", "-ar", str(SR), "-f", "f32le", "-"]
    a = np.frombuffer(subprocess.run(cmd, capture_output=True).stdout, np.float32).reshape(-1, 2).copy()
    n = int(fade * SR)
    if n and len(a) > 2 * n:
        r = np.linspace(0, 1, n)[:, None]; a[:n] *= r; a[-n:] *= r[::-1]
    return a

def mix(events, total, out_wav):
    buf = np.zeros((int(total * SR) + SR, 2), np.float32)
    for t, a, gain_db in events:
        i = int(t * SR); g = 10 ** (gain_db / 20); seg = a[: len(buf) - i]; buf[i:i + len(seg)] += seg * g
    buf = buf[: int(total * SR)]
    import wave
    pk = float(np.max(np.abs(buf))) if len(buf) else 0.0
    if pk > 0.89: buf *= 0.89 / pk          # never clip the bus; loudnorm sets final level
    pcm = np.clip(buf, -1, 1)
    with wave.open(out_wav, "wb") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((pcm * 32767).astype(np.int16).tobytes())

def loudnorm_mux(video, wav, out, I=-14.0, TP=-1.2, LRA=11):
    m = subprocess.run(["ffmpeg", "-hide_banner", "-i", wav, "-af", f"loudnorm=I={I}:TP={TP}:LRA={LRA}:print_format=json", "-f", "null", "-"],
                       capture_output=True, text=True).stderr
    j = json.loads(m[m.rindex("{"):m.rindex("}") + 1])
    af = (f"loudnorm=I={I}:TP={TP}:LRA={LRA}:measured_I={j['input_i']}:measured_TP={j['input_tp']}:measured_LRA={j['input_lra']}"
          f":measured_thresh={j['input_thresh']}:offset={j['target_offset']}:linear=true,aresample=48000")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", video, "-i", wav, "-af", af, "-c:v", "copy", "-c:a", "aac", "-b:a", "320k",
                    "-ar", "48000", "-shortest", "-movflags", "+faststart", out], check=True)

def measure(path):
    e = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", path, "-af", "ebur128=peak=true", "-f", "null", "-"], capture_output=True, text=True).stderr
    tail = e[e.rindex("Summary:"):]
    import re
    return {"I": float(re.search(r"I:\s+(-?[\d.]+) LUFS", tail).group(1)), "TP": float(re.search(r"Peak:\s+(-?[\d.]+) dBFS", tail).group(1))}
