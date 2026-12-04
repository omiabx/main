"""Render engine for The Sinistory videos: shots (scenes, footage, stills), overlay items, audio events."""
import math, os, subprocess, json
import numpy as np
from PIL import Image, ImageDraw
import gfx
from gfx import W, H

SP = "/tmp/claude-0/-home-user-main/9d9d4dfc-7ed3-5ae1-ac8f-d46b619b47da/scratchpad/"
FPS, SR = 30, 48000
_size_cache = {}


def src_info(src):
    """Read size (square pixels, scaled for quality) for a source, and whether it is anamorphic 16:9."""
    if src not in _size_cache:
        o = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v", "-show_entries",
                            "stream=width,height,sample_aspect_ratio", "-of", "csv=p=0", SP + src],
                           capture_output=True, text=True).stdout.strip().split(",")
        w, h, sar = int(o[0]), int(o[1]), o[2]
        wide = sar.startswith("64:45") or sar.startswith("32:27") or (sar == "1:1" and w / h > 1.5)
        _size_cache[src] = (1024, 576) if wide else (960, 720)
    return _size_cache[src]


def read_frames(src, ss, n, size=None):
    w, h = size or src_info(src)
    cmd = ["ffmpeg", "-v", "error", "-ss", f"{ss:.3f}", "-i", SP + src, "-frames:v", str(n),
           "-vf", f"fps={FPS},scale={w}:{h},setsar=1", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"]
    data = subprocess.run(cmd, capture_output=True, check=True).stdout
    k = w * h * 3
    fr = [Image.frombuffer("RGB", (w, h), data[i * k:(i + 1) * k]) for i in range(len(data) // k)]
    while len(fr) < n:
        fr.append(fr[-1])
    return fr


_still_cache = {}


def grab(src, t):
    k = (src, round(t, 2))
    if k not in _still_cache:
        _still_cache[k] = read_frames(src, t, 1)[0]
    return _still_cache[k]


def cam_box(sw, sh, cx, cy, wf):
    w = wf * sw
    h = w * 9 / 16
    if h > sh:
        h = sh
        w = h * 16 / 9
    x0 = min(max(cx * sw - w / 2, 0), sw - w)
    y0 = min(max(cy * sh - h / 2, 0), sh - h)
    return x0, y0, w, h


def lerp(a, b, p):
    return tuple(x + (y - x) * p for x, y in zip(a, b))


def ease(p):
    return 0.5 - 0.5 * math.cos(math.pi * max(0, min(1, p)))


def paste_center(canvas, sprite, x, y, scale=1.0, alpha=1.0):
    if scale != 1.0:
        sprite = sprite.resize((max(1, int(sprite.size[0] * scale)), max(1, int(sprite.size[1] * scale))), Image.BICUBIC)
    if alpha < 1.0:
        sprite = sprite.copy()
        a = np.asarray(sprite.split()[3]).astype(float) * alpha
        sprite.putalpha(Image.fromarray(a.astype(np.uint8)))
    canvas.alpha_composite(sprite, (int(x - sprite.size[0] / 2), int(y - sprite.size[1] / 2)))


class Item:
    def __init__(self, t_on, kind, sprite=None, x=0, y=0, dur=0.3, space="world", fn=None):
        self.t_on, self.kind, self.sprite, self.x, self.y, self.dur, self.space, self.fn = t_on, kind, sprite, x, y, dur, space, fn

    def draw(self, canvas, t, x=None, y=None):
        dt = t - self.t_on
        if dt < 0:
            return
        x = self.x if x is None else x
        y = self.y if y is None else y
        if self.kind == "func":
            self.fn(canvas, dt, x, y)
        elif self.kind == "pop":
            p = min(1, dt / 0.14)
            paste_center(canvas, self.sprite, x, y, 1.10 - 0.10 * ease(p), min(1, dt / 0.08))
        elif self.kind == "stamp":
            p = min(1, dt / 0.10)
            paste_center(canvas, self.sprite, x, y, 1.45 - 0.45 * p, min(1, dt / 0.06))
        elif self.kind == "wipe":
            paste_center(canvas, gfx.wipe(self.sprite, dt / self.dur), x, y)
        elif self.kind == "fade":
            paste_center(canvas, self.sprite, x, y, 1.0, min(1, dt / 0.15))


def circle_item(t_on, x, y, w, h, space="map", seed=4, width=12):
    return Item(t_on, "func", x=x, y=y, space=space,
                fn=lambda c, dt, xx, yy: paste_center(c, gfx.scribble_ellipse(w, h, dt / 0.35, width=width, seed=seed), xx, yy))


def tag_item(text, t_on=0.12):
    sp = gfx.tag(text)
    return Item(t_on, "fade", sp, 56 + sp.size[0] / 2, H - 60 - sp.size[1] / 2, space="screen")


class Shot:
    def __init__(self):
        self.t0 = None
        self.items = []
        self.sfx = []      # (dt, name, db) relative to shot start
        self.ep = None     # episode tag text, shown if first use

    def add(self, it):
        self.items.append(it)
        return self

    def prepare(self, n):
        pass

    def release(self):
        pass


class Scene(Shot):
    def __init__(self, base, z0=1.0, z1=1.05, focus=(W / 2, H / 2)):
        super().__init__()
        self.base, self.z0, self.z1, self.focus = base.convert("RGBA"), z0, z1, focus

    def render(self, t, dur, fi):
        c = self.base.copy()
        for it in self.items:
            if it.space == "world":
                it.draw(c, t)
        p = t / dur
        z = self.z0 + (self.z1 - self.z0) * p
        fx = W / 2 + (self.focus[0] - W / 2) * p
        fy = H / 2 + (self.focus[1] - H / 2) * p
        x0, y0, w, h = cam_box(W, H, fx / W, fy / H, 1 / z)
        out = c.convert("RGB").resize((W, H), Image.BICUBIC, box=(x0, y0, x0 + w, y0 + h)).convert("RGBA")
        for it in self.items:
            if it.space == "screen":
                it.draw(out, t)
        return out.convert("RGB")


class Footage(Shot):
    """Moving footage (src, ss) or a still image; camera box a -> b, each (cx, cy, wf) normalized to the source."""

    def __init__(self, a, b, still=None, src=None, ss=None):
        super().__init__()
        self.a, self.b, self.still, self.src, self.ss = a, b, still, src, ss
        self.frames = None

    def prepare(self, n):
        if self.still is None:
            self.frames = read_frames(self.src, self.ss, n)

    def release(self):
        self.frames = None

    def render(self, t, dur, fi):
        img = self.still if self.still is not None else self.frames[min(fi, len(self.frames) - 1)]
        sw, sh = img.size
        cx, cy, wf = lerp(self.a, self.b, t / dur)
        x0, y0, w, h = cam_box(sw, sh, cx, cy, wf)
        out = img.resize((W, H), Image.BICUBIC, box=(x0, y0, x0 + w, y0 + h)).convert("RGBA")
        for it in self.items:
            if it.space == "map":
                it.draw(out, t, (it.x - x0) * W / w, (it.y - y0) * H / h)
            elif it.space == "screen":
                it.draw(out, t)
        return out.convert("RGB")


class Black(Shot):
    def render(self, t, dur, fi):
        return Image.new("RGB", (W, H), (0, 0, 0))


def render_video(shots, total, path, log=None, only=None):
    """shots: list with .t0 set (seconds), sorted. Each shot runs until the next one starts."""
    shots = sorted(shots, key=lambda s: s.t0)
    starts = [int(round(s.t0 * FPS)) for s in shots] + [int(round(total * FPS))]
    enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                            "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "medium", "-crf", "18",
                            "-pix_fmt", "yuv420p", "-r", str(FPS), path], stdin=subprocess.PIPE)
    for k, sh in enumerate(shots):
        n = starts[k + 1] - starts[k]
        if n <= 0:
            continue
        if only is not None and k not in only:
            continue
        sh.prepare(n)
        dur = n / FPS
        for i in range(n):
            enc.stdin.write(sh.render(i / FPS, dur, i).tobytes())
        sh.release()
        if log:
            print(f"shot {k}/{len(shots)} {starts[k] / FPS:7.2f}s n={n}", file=log, flush=True)
    enc.stdin.close()
    enc.wait()


def decode(src, ss=None, dur=None, ch=1):
    cmd = ["ffmpeg", "-v", "error"]
    if ss is not None:
        cmd += ["-ss", f"{ss:.3f}"]
    cmd += ["-i", src]
    if dur is not None:
        cmd += ["-t", f"{dur:.3f}"]
    cmd += ["-ac", str(ch), "-ar", str(SR), "-f", "f32le", "-"]
    return np.frombuffer(subprocess.run(cmd, capture_output=True, check=True).stdout, np.float32).copy()


def write_wav(path, x):
    st = np.stack([x, x], -1) if x.ndim == 1 else x
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-",
                    "-c:a", "pcm_f32le", path], input=st.astype(np.float32).tobytes(), check=True)


def loudness(x, tmp):
    write_wav(tmp, x)
    r = subprocess.run(["ffmpeg", "-v", "info", "-nostats", "-i", tmp, "-af", "ebur128", "-f", "null", "-"],
                       capture_output=True, text=True).stderr
    return float(r.split("I:")[-1].split("LUFS")[0])


def fade(x, ms=8):
    n = min(len(x) // 2, int(SR * ms / 1000))
    if n > 0:
        x[:n] *= np.linspace(0, 1, n)
        x[-n:] *= np.linspace(1, 0, n)
    return x
