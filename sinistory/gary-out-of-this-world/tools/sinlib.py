"""Shared drawing, footage, SFX and mastering helpers for The Sinistory renders.

Used by build_test60.py (the Stage 3 style test) and build_full.py (the full video).
"""
import json, math, os, random, subprocess, sys, wave
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageChops

HERE = os.path.dirname(os.path.abspath(__file__))
G = os.path.dirname(HERE)
EP = os.environ.get('SIN_EP', '/tmp/claude-0/s/228113931728/scratchpad/ep')
OUT = os.path.join(G, 'renders')
FONTS = os.path.join(G, 'media', 'fonts')
W, H, FPS, SR = 1920, 1080, 30, 48000
random.seed(7); np.random.seed(7)

def font(name, size):
    return ImageFont.truetype(os.path.join(FONTS, name + '-latin-400-normal.woff'), size)
ANTON = lambda s: font('anton', s)
ELITE = lambda s: font('special-elite', s)
MARKER = lambda s: font('permanent-marker', s)
COURIER = lambda s: font('courier-prime', s)

def ease(x):
    x = min(max(x, 0.0), 1.0); return x * x * (3 - 2 * x)

# ---------------------------------------------------------------- textures
def noise_tex(base, var, seed, scales=(4, 16, 64, 256)):
    rng = np.random.default_rng(seed)
    acc = np.zeros((H, W), np.float32)
    for i, s in enumerate(scales):
        n = rng.random((max(2, H // s), max(2, W // s))).astype(np.float32)
        n = np.array(Image.fromarray((n * 255).astype(np.uint8)).resize((W, H), Image.BICUBIC), np.float32) / 255
        acc += n * (0.5 ** (len(scales) - 1 - i) if i < len(scales) - 1 else 1.0)
    acc = (acc - acc.mean()) / (acc.std() + 1e-6)
    grain = rng.normal(0, 1, (H, W)).astype(np.float32) * 0.35
    img = np.array(base, np.float32)[None, None, :] + (acc * var)[..., None] + (grain * var * 0.4)[..., None]
    yy, xx = np.mgrid[0:H, 0:W]
    vig = 1 - 0.35 * (((xx - W / 2) / (W / 2)) ** 2 + ((yy - H / 2) / (H / 2)) ** 2) / 2
    img *= vig[..., None]
    return Image.fromarray(np.clip(img, 0, 255).astype(np.uint8))

NAVY = noise_tex((22, 30, 50), 7, 1)
PARCH = noise_tex((233, 223, 200), 9, 2)

def shadowed(card, blur=18, off=(10, 14), alpha=150):
    pad = blur * 3
    sh = Image.new('RGBA', (card.width + pad * 2, card.height + pad * 2), (0, 0, 0, 0))
    a = card.split()[3].point(lambda v: alpha if v > 0 else 0)
    sh.paste((0, 0, 0, 255), (pad + off[0], pad + off[1]), a)
    sh = sh.filter(ImageFilter.GaussianBlur(blur))
    sh.alpha_composite(card, (pad, pad))
    return sh

def place(bg, layer, cx, cy, scale=1.0, angle=0.0):
    im = layer
    if scale != 1.0:
        im = im.resize((max(1, int(im.width * scale)), max(1, int(im.height * scale))), Image.BICUBIC)
    if angle:
        im = im.rotate(angle, Image.BICUBIC, expand=True)
    bg.alpha_composite(im, (int(cx - im.width / 2), int(cy - im.height / 2)))

# ---------------------------------------------------------------- sources
def probe(path):
    r = subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries',
                        'stream=width,height,sample_aspect_ratio', '-of', 'json', path],
                       capture_output=True, text=True)
    s = json.loads(r.stdout)['streams'][0]
    sar = s.get('sample_aspect_ratio', '1:1')
    n, d = (int(v) for v in sar.split(':')) if sar not in ('N/A', '0:1') else (1, 1)
    return s['width'], s['height'], n / d

def read_frames(name, start, dur):
    path = os.path.join(EP, name)
    w, h, sar = probe(path)
    dw = int(round(w * sar / 2)) * 2
    cmd = ['ffmpeg', '-v', 'error', '-ss', f'{start:.3f}', '-i', path, '-t', f'{dur + 0.2:.3f}',
           '-vf', f'scale={dw}:{h}:flags=lanczos,setsar=1,fps={FPS}', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-']
    raw = subprocess.run(cmd, capture_output=True).stdout
    n = len(raw) // (dw * h * 3)
    return [Image.frombuffer('RGB', (dw, h), raw[i * dw * h * 3:(i + 1) * dw * h * 3]) for i in range(n)]

def bug(text):
    f = COURIER(24)
    tw = f.getbbox(text)[2]
    im = Image.new('RGBA', (tw + 28, 40), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rectangle((0, 0, tw + 27, 39), fill=(10, 10, 14, 210))
    d.text((14, 7), text, font=f, fill=(245, 245, 240, 255))
    return im

_STREAMS = []

class FrameStream:
    """Decodes a source span lazily, one frame at a time, so long shots stay out of RAM."""
    def __init__(self, name, start, dur):
        path = name if os.path.isabs(name) else os.path.join(EP, name)
        w, h, sar = probe(path)
        self.w = int(round(w * sar / 2)) * 2; self.h = h
        self.p = subprocess.Popen(['ffmpeg', '-v', 'error', '-ss', f'{start:.3f}', '-i', path, '-t', f'{dur + 0.3:.3f}',
                                   '-vf', f'scale={self.w}:{self.h}:flags=lanczos,setsar=1,fps={FPS}',
                                   '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], stdout=subprocess.PIPE)
        self.k = -1; self.last = None
        _STREAMS.append(self)
    def get(self, k):
        while self.k < k:
            raw = self.p.stdout.read(self.w * self.h * 3)
            if len(raw) < self.w * self.h * 3: break
            self.last = Image.frombuffer('RGB', (self.w, self.h), raw); self.k += 1
        return self.last
    @property
    def size(self): return (self.w, self.h)

def close_streams():
    while _STREAMS:
        s = _STREAMS.pop()
        try: s.p.kill(); s.p.wait()
        except Exception: pass

_SHARP = {}
def sharp(src):
    """Unsharp mask at source resolution (cheap), cached for freeze frames."""
    key = id(src)
    if key not in _SHARP:
        _SHARP.clear(); _SHARP[key] = (src, src.filter(ImageFilter.UnsharpMask(radius=0.8, percent=70, threshold=2)))
    return _SHARP[key][1]

def video_shot(name, start, dur, label=None, y=None, z=(1.0, 1.05), anchor=(0.5, 0.5), freeze=False, fit=False):
    """Footage cropped to 16:9 (or, with fit=True, shown whole on the navy backdrop) with a slow push-in."""
    if freeze:
        still = read_frames(name, start, 0.1)[0]
        get = lambda k: still; fw, fh = still.size
    else:
        st = FrameStream(name, start, dur); get = st.get; fw, fh = st.size
    bw = fw; bh = fw * 9 / 16
    if bh > fh: bh = fh; bw = fh * 16 / 9
    if fit: bw, bh = fw, fh
    by = (fh - bh) / 2 if (y is None or fit) else y
    bx = (fw - bw) / 2
    b = bug(label) if label else None
    n = int(round(dur * FPS))
    def frame(k):
        src = get(k)
        zz = z[0] + (z[1] - z[0]) * (k / max(1, n - 1))
        cw, ch = bw / zz, bh / zz
        cx = bx + (bw - cw) * anchor[0]; cy = by + (bh - ch) * anchor[1]
        if fit:
            th = int(H * 0.86); tw = int(th * bw / bh)
            im = NAVY.copy().convert('RGBA')
            pic = src.resize((tw, th), Image.BICUBIC, box=(cx, cy, cx + cw, cy + ch))
            card = Image.new('RGBA', (tw + 24, th + 24), (236, 232, 222, 255)); card.paste(pic, (12, 12))
            place(im, shadowed(card), W / 2, H / 2 - 10)
        else:
            im = sharp(src).resize((W, H), Image.BICUBIC, box=(cx, cy, cx + cw, cy + ch)).convert('RGBA')
        if b: im.alpha_composite(b, (32, H - 32 - b.height))
        return im
    return n, frame

# ---------------------------------------------------------------- graphics
def polaroid(img, caption, photo_w=980):
    ph = int(photo_w * 9 / 16)
    photo = img.resize((photo_w, ph), Image.LANCZOS)
    m, bottom = 34, 150
    card = Image.new('RGBA', (photo_w + m * 2, ph + m + bottom), (250, 248, 242, 255))
    card.paste(photo, (m, m))
    d = ImageDraw.Draw(card)
    f = MARKER(58)
    tw = f.getbbox(caption)[2]
    d.text(((card.width - tw) / 2, ph + m + 38), caption, font=f, fill=(40, 40, 46, 255))
    return shadowed(card)

def polaroid_shot(name, src_t, caption, dur, angle=-3.0):
    still = read_frames(name, src_t, 0.1)[0]
    fw, fh = still.size; ch = fw * 9 / 16
    still = still.crop((0, int((fh - ch) / 2), fw, int((fh - ch) / 2 + ch)))
    card = polaroid(still, caption)
    n = int(round(dur * FPS))
    def frame(k):
        t = k / FPS
        bg = NAVY.copy().convert('RGBA')
        s = 1.12 - 0.12 * ease(t / 0.14) + 0.025 * (t / dur)
        place(bg, card, W / 2, H / 2 + 10, s, angle)
        if t < 0.12:
            fl = Image.new('RGBA', (W, H), (255, 255, 255, int(170 * (1 - t / 0.12))))
            bg.alpha_composite(fl)
        return bg
    return n, frame

def index_card(w, h, title):
    card = Image.new('RGBA', (w, h), (252, 251, 246, 255))
    d = ImageDraw.Draw(card)
    for yy in range(150, h - 20, 62):
        d.line((30, yy, w - 30, yy), fill=(168, 196, 222, 255), width=2)
    d.line((30, 100, w - 30, 100), fill=(214, 92, 92, 255), width=3)
    d.text((44, 44), title, font=COURIER(34), fill=(200, 60, 60, 255))
    return card

def dictionary_shot(dur, t_under):
    lines = [('po·rif·er·an', ELITE(92), (30, 30, 34)), ('(noun)', ELITE(44), (110, 110, 116)),
             ('a member of the phylum Porifera:', ELITE(54), (30, 30, 34)), ('the sponges.', ELITE(64), (30, 30, 34))]
    ys = [160, 268, 360, 450]
    total = sum(len(s) for s, _, _ in lines)
    n = int(round(dur * FPS))
    t_type0, t_type1 = 0.1, 1.35
    def frame(k):
        t = k / FPS
        card = index_card(1240, 600, 'DICTIONARY')
        d = ImageDraw.Draw(card)
        shown = int(total * ease((t - t_type0) / (t_type1 - t_type0)) + 0.5) if t > t_type0 else 0
        for (s, f, col), yy in zip(lines, ys):
            part = s[:max(0, min(len(s), shown))]; shown -= len(s)
            if part: d.text((70, yy), part, font=f, fill=col + (255,))
        if t >= t_under:  # red marker underline under "the sponges."
            p = ease((t - t_under) / 0.22)
            x0, x1 = 66, 66 + int(470 * p)
            for o in range(5):
                d.line((x0, 536 + o + int(3 * math.sin(o)), x1, 532 + o), fill=(205, 40, 40, 255), width=2)
        bg = PARCH.copy().convert('RGBA')
        place(bg, shadowed(card), W / 2, H / 2, 1.0 + 0.02 * t / dur, -1.5)
        return bg
    return n, frame

def stamp_img(text, size=92, color=(196, 36, 36)):
    f = ANTON(size)
    bb = f.getbbox(text)
    tw, th = bb[2] - bb[0], bb[3] - bb[1]
    pad = 26
    im = Image.new('RGBA', (tw + pad * 2, th + pad * 2), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((4, 4, im.width - 5, im.height - 5), radius=12, outline=color + (255,), width=8)
    d.text((pad - bb[0], pad - bb[1]), text, font=f, fill=color + (255,))
    rng = np.random.default_rng(3)  # worn ink
    a = np.array(im.split()[3], np.float32)
    holes = rng.random(a.shape) < 0.10
    blot = np.array(Image.fromarray((rng.random((a.shape[0] // 6 + 1, a.shape[1] // 6 + 1)) * 255).astype(np.uint8)).resize((a.shape[1], a.shape[0]), Image.BICUBIC), np.float32) / 255
    a = a * np.where(holes, 0.35, 1.0) * (0.72 + 0.28 * blot)
    im.putalpha(Image.fromarray(a.clip(0, 255).astype(np.uint8)))
    return im

RECORD = Image.open(os.path.join(G, 'media', 'exhibits', 'copyright_office_PRE000011276_full.png')).convert('RGB')
HL = [((910, 1830, 1134, 1872)), ((2082, 1830, 2473, 1872))]  # "Gary the Snail", ancient god "Galcatacus"

def record_doc():
    # rows measured on the full screenshot: header 416-583, title 776-856,
    # preregistration number/date + creation began 1004-1113, description 1836-1961
    parts = [RECORD.crop((110, 400, 2720, 600)), RECORD.crop((110, 760, 2720, 870)),
             RECORD.crop((110, 990, 2720, 1125)), RECORD.crop((110, 1820, 2720, 1978))]
    gap = 40
    hgt = sum(p.height for p in parts) + gap * (len(parts) + 1)
    doc = Image.new('RGBA', (2610 + 120, hgt), (255, 255, 255, 255))
    y = gap
    for p in parts:
        doc.paste(p, (60, y)); y += p.height + gap
    return doc

def record_wide_shot(dur, t_stamp):
    doc = shadowed(record_doc().resize((1560, int(record_doc().height * 1560 / 2730)), Image.LANCZOS))
    st = stamp_img('U.S. GOVERNMENT RECORD')
    lab = COURIER(30)
    n = int(round(dur * FPS))
    def frame(k):
        t = k / FPS
        bg = NAVY.copy().convert('RGBA')
        yoff = (1 - ease(t / 0.3)) * 700
        place(bg, doc, W / 2, H / 2 - 20 + yoff, 1.0 + 0.02 * t / dur, -1.0)
        if t >= t_stamp:
            p = (t - t_stamp) / 0.09
            s = 1.0 + 0.55 * (1 - ease(p))
            place(bg, st, W / 2 + 430, H / 2 + 250, 0.9 * s, 7)
        ImageDraw.Draw(bg).text((40, H - 66), 'U.S. COPYRIGHT OFFICE  ·  PRE000011276', font=lab, fill=(225, 225, 220, 255))
        return bg
    return n, frame

def record_close_shot(dur, t_hl1, t_hl2):
    n = int(round(dur * FPS))
    zoom = 2.3
    cw, ch = W / zoom, H / zoom
    RX, RY = 700, 1450                      # work on a crop of the page, not all of it
    base = RECORD.crop((RX, RY, 2760, 2300))
    white = Image.new('RGBA', base.size, (255, 255, 255, 255))
    left = (790 - RX, 1851 - ch * 0.42 - RY); right = (2640 - cw - RX, left[1])
    def frame(k):
        t = k / FPS
        ov = Image.new('RGBA', base.size, (0, 0, 0, 0))
        d = ImageDraw.Draw(ov)
        for (x0, y0, x1, y1), th in zip(HL, (t_hl1, t_hl2)):
            if t >= th:
                p = ease((t - th) / 0.3)
                d.rectangle((x0 - RX, y0 - RY, x0 - RX + (x1 - x0) * p, y1 - RY), fill=(255, 226, 60, 255))
        page = ImageChops.multiply(base, Image.alpha_composite(white, ov).convert('RGB'))
        pan = ease((t - (t_hl2 - 1.6)) / 1.3)
        x = left[0] + (right[0] - left[0]) * pan
        y = left[1]
        zz = 1.0 + 0.03 * t / dur
        cw2, ch2 = cw / zz, ch / zz
        x += (cw - cw2) / 2; y += (ch - ch2) / 2
        return page.resize((W, H), Image.BICUBIC, box=(x, y, x + cw2, y + ch2)).convert('RGBA')
    return n, frame

def chapter_shot(dur, part, title_lines):
    n = int(round(dur * FPS))
    def frame(k):
        t = k / FPS
        bg = PARCH.copy().convert('RGBA')
        d = ImageDraw.Draw(bg)
        p = ease(t / 0.28)
        dx = (1 - p) * 900
        f1 = COURIER(46)
        pw = f1.getbbox(part)[2]
        d.text((W / 2 - pw / 2 + dx, 300), part, font=f1, fill=(190, 40, 40, int(255 * p)))
        f2 = ANTON(150)
        for i, ln in enumerate(title_lines):
            tw = f2.getbbox(ln)[2]
            d.text((W / 2 - tw / 2 + dx * (1.2 + 0.2 * i), 390 + i * 190), ln, font=f2, fill=(36, 34, 34, int(255 * p)))
        d.text((40, H - 66), part + ': ' + ' '.join(title_lines), font=COURIER(30), fill=(70, 66, 60, 255))
        return bg
    return n, frame

def with_circle(shot, t_circle, box):
    n, f = shot
    def frame(k):
        im = f(k); t = k / FPS
        if t >= t_circle:
            p = ease((t - t_circle) / 0.3)
            d = ImageDraw.Draw(im)
            x0, y0, x1, y1 = box
            cx, cy, rx, ry = (x0 + x1) / 2, (y0 + y1) / 2, (x1 - x0) / 2, (y1 - y0) / 2
            pts = [(cx + rx * math.cos(a) * (1 + 0.03 * math.sin(3 * a)), cy + ry * math.sin(a))
                   for a in np.linspace(-2.2, -2.2 + 2 * math.pi * 1.08 * p, 90)]
            if len(pts) > 1:
                d.line([(x + 3, y + 3) for x, y in pts], fill=(0, 0, 0, 90), width=16, joint='curve')
                d.line(pts, fill=(232, 28, 28, 255), width=14, joint='curve')
        return im
    return n, frame

# ---------------------------------------------------------------- SFX (synthesized originals)
def bandpass(x, lo, hi):
    X = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1 / SR)
    g = 1 / (1 + (lo / np.maximum(f, 1)) ** 4) / (1 + (f / hi) ** 4)
    return np.fft.irfft(X * g, len(x))

def env(n, a, r):
    t = np.arange(n) / SR
    return np.minimum(1, t / max(a, 1e-4)) * np.exp(-np.maximum(0, t - a) / r)

def sfx_shutter():
    n = int(0.25 * SR); y = np.zeros(n)
    for off, ln, amp in ((0.0, 0.010, 1.0), (0.055, 0.016, 0.8)):
        k = int(ln * SR); s = int(off * SR)
        y[s:s + k] += bandpass(np.random.randn(k), 1500, 9000) * env(k, 0.0005, ln / 3) * amp
    t = np.arange(n) / SR
    y += 0.15 * np.sin(2 * np.pi * 1250 * t) * np.exp(-t / 0.03)
    return y

def sfx_typewriter(dur):
    n = int((dur + 0.2) * SR); y = np.zeros(n); t0 = 0.0
    while t0 < dur:
        s = int(t0 * SR); k = int(0.05 * SR)
        tt = np.arange(k) / SR
        click = bandpass(np.random.randn(k), 2000, 9000) * np.exp(-tt / 0.004)
        ping = 0.25 * np.sin(2 * np.pi * random.uniform(2400, 3400) * tt) * np.exp(-tt / 0.012)
        thock = 0.5 * np.sin(2 * np.pi * 170 * tt) * np.exp(-tt / 0.015)
        y[s:s + k] += (click + ping + thock) * random.uniform(0.7, 1.0)
        t0 += random.uniform(0.055, 0.10)
    return y

def sfx_scratch():
    dur = 0.5; n = int(dur * SR); t = np.arange(n) / SR
    src_n = int(2.0 * SR)
    src = bandpass(np.random.randn(src_n), 300, 4000) * 0.6
    st = np.arange(src_n) / SR
    src += 0.6 * np.sign(np.sin(2 * np.pi * 220 * st)) * 0.3
    rate = np.interp(t, [0, 0.12, 0.22, 0.34, 0.5], [0.2, 3.2, -2.6, 2.4, 0.0])
    pos = np.cumsum(rate) + src_n / 2
    y = np.interp(pos, np.arange(src_n), src)
    y = bandpass(y, 200, 6000) * np.minimum(1, np.abs(rate) / 1.0) * env(n, 0.01, 0.25)
    return y

def sfx_whoosh(dur=0.55):
    n = int(dur * SR); t = np.arange(n) / SR
    lo = bandpass(np.random.randn(n), 150, 900); hi = bandpass(np.random.randn(n), 900, 5000)
    m = np.sin(np.pi * t / dur) ** 2
    y = lo * (1 - m * 0.6) + hi * m
    e = np.sin(np.pi * np.minimum(1, t / (dur * 0.65))) ** 1.5 * np.where(t > dur * 0.65, np.exp(-(t - dur * 0.65) / 0.08), 1)
    return y * e

def sfx_stamp():
    n = int(0.35 * SR); t = np.arange(n) / SR
    f = 95 * np.exp(-t / 0.06) + 55
    thump = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t / 0.09)
    k = int(0.02 * SR)
    click = np.zeros(n); click[:k] = bandpass(np.random.randn(k), 300, 5000) * np.exp(-np.arange(k) / SR / 0.004)
    return thump + 0.7 * click

def sfx_pop():
    n = int(0.09 * SR); t = np.arange(n) / SR
    f = 350 + 650 * np.exp(-t / 0.015)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t / 0.025)

def norm(y, peak): return y / (np.abs(y).max() + 1e-9) * peak

# ---------------------------------------------------------------- audio
def decode(path, start=None, dur=None):
    cmd = ['ffmpeg', '-v', 'error']
    if start is not None: cmd += ['-ss', f'{start:.3f}']
    cmd += ['-i', path]
    if dur is not None: cmd += ['-t', f'{dur:.3f}']
    cmd += ['-ac', '1', '-ar', str(SR), '-f', 'f32le', '-']
    return np.frombuffer(subprocess.run(cmd, capture_output=True).stdout, np.float32).astype(np.float64)

def fade(y, ms=15):
    k = min(len(y) // 2, int(ms / 1000 * SR)); r = np.linspace(0, 1, k)
    y = y.copy(); y[:k] *= r; y[-k:] *= r[::-1]; return y

# ---------------------------------------------------------------- mastering
def measure(path):
    r = subprocess.run(['ffmpeg', '-hide_banner', '-i', path, '-af', 'ebur128=peak=true', '-f', 'null', '-'],
                       capture_output=True, text=True).stderr
    s = r[r.rindex('Summary:'):]
    i = float(s.split('I:')[1].split('LUFS')[0]); tp = float(s.split('Peak:')[1].split('dBFS')[0])
    return i, tp

def master(vpath, apath, final, target=-14.0):
    """Gain to -14 LUFS, then an oversampled limiter keeps true peak under -1 dBTP."""
    gain = target - measure(apath)[0]
    for _ in range(4):
        af = (f'pan=stereo|c0=c0|c1=c0,aresample=192000,volume={gain:.2f}dB,'
              f'alimiter=limit=0.84:attack=1:release=60:level=false:asc=1,aresample={SR}')
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', vpath, '-i', apath, '-af', af, '-ac', '2', '-c:v', 'copy',
                        '-c:a', 'aac', '-b:a', '320k', '-ar', str(SR), '-shortest', '-movflags', '+faststart', final],
                       check=True)
        i, tp = measure(final)
        print(f'master pass: gain {gain:+.2f} dB -> {i:.1f} LUFS, {tp:.1f} dBTP', flush=True)
        if abs(i - target) <= 0.2 and tp <= -1.0:
            return
        gain += target - i
    raise SystemExit('mastering did not converge')

