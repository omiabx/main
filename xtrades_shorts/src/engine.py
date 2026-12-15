"""Hand-drawn 'graph paper' motion-graphics engine matching the Xtrades Shorts look."""
import math, random, json, re, subprocess, os
import numpy as np
import skia
from PIL import Image

W, H = 1080, 1920
FPS = 30
HERE = os.path.dirname(os.path.abspath(__file__))
FD = os.path.join(HERE, '..', 'fonts')

INK = skia.Color(28, 28, 30)
RED = skia.Color(214, 52, 38)
GREEN = skia.Color(40, 150, 72)
LGREEN = skia.Color(178, 218, 170)
LRED = skia.Color(240, 176, 168)
TAN = skia.Color(226, 210, 162)
PAPER = skia.Color(246, 242, 230)
BLUE = skia.Color(52, 98, 196)
GOLD = skia.Color(222, 168, 40)
GREY = skia.Color(140, 136, 128)
CYAN = skia.Color(28, 189, 232)
PURPLE = skia.Color(90, 46, 217)
ORANGE = skia.Color(232, 84, 47)

_tf = {}
def tf(name):
    if name not in _tf:
        path = {
            'anton': os.path.join(FD, 'Anton-Regular.ttf'),
            'courier': os.path.join(FD, 'CourierPrime-Bold.ttf'),
            'mono': '/usr/share/fonts/truetype/jetbrains-mono/JetBrainsMono-Bold.ttf',
            'inter': '/usr/share/fonts/opentype/inter/Inter-Bold.otf',
            'interblack': '/usr/share/fonts/opentype/inter/Inter-Black.otf',
            'hand': os.path.join(FD, 'Caveat.ttf'),
        }[name]
        _tf[name] = skia.Typeface.MakeFromFile(path)
    return _tf[name]

def font(name, size):
    f = skia.Font(tf(name), size)
    f.setEdging(skia.Font.Edging.kAntiAlias)
    f.setSubpixel(True)
    return f

# ---------------------------------------------------------------- easing
def clamp(x, a=0.0, b=1.0):
    return a if x < a else b if x > b else x
def prog(t, t0, d=0.3):
    return clamp((t - t0) / d) if d > 0 else (1.0 if t >= t0 else 0.0)
def eo(x):  # ease out cubic
    return 1 - (1 - x) ** 3
def eio(x):
    return 4 * x ** 3 if x < .5 else 1 - (-2 * x + 2) ** 3 / 2
def eback(x, s=1.9):
    if x <= 0: return 0.0
    if x >= 1: return 1.0
    c3 = s + 1
    return 1 + c3 * (x - 1) ** 3 + s * (x - 1) ** 2
def lerp(a, b, x):
    return a + (b - a) * x

def with_alpha(col, a):
    return skia.ColorSetA(col, int(clamp(a) * skia.ColorGetA(col)))

# ---------------------------------------------------------------- background
_bg = None
def background_image():
    global _bg
    if _bg is not None:
        return _bg
    rng = np.random.default_rng(7)
    base = np.zeros((H, W, 3), np.float32)
    base[:] = (233, 228, 215)
    # paper noise
    noise = rng.normal(0, 4.0, (H // 2, W // 2, 1)).astype(np.float32)
    noise = np.kron(noise, np.ones((2, 2, 1), np.float32))
    base += noise
    # grid
    g = 45
    for x in range(0, W, g):
        base[:, x:x + 2] -= 14
    for y in range(0, H, g):
        base[y:y + 2, :] -= 14
    # vignette
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    d = np.sqrt(((xx - W / 2) / (W * 0.75)) ** 2 + ((yy - H / 2) / (H * 0.75)) ** 2)
    base *= (1 - 0.16 * np.clip(d, 0, 1.4) ** 2)[..., None]
    base = np.clip(base, 0, 255).astype(np.uint8)
    rgba = np.dstack([base, np.full((H, W), 255, np.uint8)])
    _bg = skia.Image.fromarray(rgba, colorType=skia.ColorType.kRGBA_8888_ColorType)
    return _bg

# ---------------------------------------------------------------- logo
_logo = None
def logo_image(dark=True):
    """Xtrades mark; on paper the white X is recoloured to ink, as on the channel."""
    global _logo
    if _logo is not None:
        return _logo
    im = np.array(Image.open(os.path.join(HERE, '..', 'dl', 'xtrades-logo.png')).convert('RGBA'))
    if dark:
        rgb = im[..., :3].astype(int)
        white = (rgb.min(axis=2) > 200)
        im[white, 0:3] = (26, 31, 54)
    _logo = skia.Image.fromarray(im, colorType=skia.ColorType.kRGBA_8888_ColorType)
    return _logo

def draw_logo(c, cx, cy, w, alpha=1.0):
    img = logo_image()
    h = w * img.height() / img.width()
    p = skia.Paint(AntiAlias=True)
    p.setAlphaf(alpha)
    c.drawImageRect(img, skia.Rect.MakeXYWH(cx - w / 2, cy - h / 2, w, h),
                    skia.SamplingOptions(skia.FilterMode.kLinear, skia.MipmapMode.kLinear), p)

# ---------------------------------------------------------------- hand-drawn primitives
def boil(t, rate=8):
    """frame index for line boil (hand-drawn jitter refresh)."""
    return int(t * rate)

def _jit(seed, i, amp):
    r = random.Random(seed * 100003 + i * 7919)
    return (r.random() - 0.5) * 2 * amp, (r.random() - 0.5) * 2 * amp

def densify(pts, step=26):
    out = []
    for (x0, y0), (x1, y1) in zip(pts[:-1], pts[1:]):
        n = max(1, int(math.hypot(x1 - x0, y1 - y0) / step))
        for k in range(n):
            out.append((lerp(x0, x1, k / n), lerp(y0, y1, k / n)))
    out.append(pts[-1])
    return out

def trim(pts, frac):
    """first `frac` of polyline by length."""
    if frac >= 1: return pts
    if frac <= 0: return pts[:1]
    L = [0.0]
    for (x0, y0), (x1, y1) in zip(pts[:-1], pts[1:]):
        L.append(L[-1] + math.hypot(x1 - x0, y1 - y0))
    target = L[-1] * frac
    out = [pts[0]]
    for i in range(1, len(pts)):
        if L[i] >= target:
            seg = L[i] - L[i - 1]
            f = (target - L[i - 1]) / seg if seg else 0
            out.append((lerp(pts[i - 1][0], pts[i][0], f), lerp(pts[i - 1][1], pts[i][1], f)))
            break
        out.append(pts[i])
    return out

def wobble_path(pts, amp=2.2, seed=0, closed=False, dens=True):
    if dens:
        pts = densify(pts + ([pts[0]] if closed else []))
    jp = []
    for i, (x, y) in enumerate(pts):
        dx, dy = _jit(seed, i, amp)
        jp.append((x + dx, y + dy))
    path = skia.Path()
    if len(jp) < 2:
        return path
    path.moveTo(*jp[0])
    if len(jp) == 2:
        path.lineTo(*jp[1])
        return path
    for i in range(1, len(jp) - 1):
        mx, my = (jp[i][0] + jp[i + 1][0]) / 2, (jp[i][1] + jp[i + 1][1]) / 2
        path.quadTo(jp[i][0], jp[i][1], mx, my)
    path.lineTo(*jp[-1])
    if closed:
        path.close()
    return path

def stroke_paint(col=INK, w=6, alpha=1.0, cap=skia.Paint.kRound_Cap):
    p = skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=w, Color=col,
                   StrokeCap=cap, StrokeJoin=skia.Paint.kRound_Join)
    p.setAlphaf(alpha * skia.ColorGetA(col) / 255)
    return p

def fill_paint(col, alpha=1.0):
    p = skia.Paint(AntiAlias=True, Color=col)
    p.setAlphaf(alpha * skia.ColorGetA(col) / 255)
    return p

def ink_line(c, pts, t, col=INK, w=6, frac=1.0, seed=1, amp=2.0, alpha=1.0):
    d = densify(pts, 18)
    d = trim(d, frac)
    if len(d) < 2: return
    c.drawPath(wobble_path(d, amp, seed + boil(t), dens=False), stroke_paint(col, w, alpha))

def ink_poly(c, pts, t, fill=None, col=INK, w=6, seed=1, amp=2.0, alpha=1.0, shadow=0):
    path = wobble_path(pts, amp, seed + boil(t), closed=True)
    if shadow:
        sp = skia.Path(path); sp.offset(shadow, shadow)
        c.drawPath(sp, fill_paint(INK, 0.9 * alpha))
    if fill is not None:
        c.drawPath(path, fill_paint(fill, alpha))
    if col is not None and w > 0:
        c.drawPath(path, stroke_paint(col, w, alpha))

def rect_pts(x, y, w, h):
    return [(x, y), (x + w, y), (x + w, y + h), (x, y + h)]

def ink_rect(c, x, y, w, h, t, fill=PAPER, col=INK, bw=5, seed=3, shadow=9, alpha=1.0, amp=1.6):
    ink_poly(c, rect_pts(x, y, w, h), t, fill, col, bw, seed, amp, alpha, shadow)

def ink_circle(c, cx, cy, r, t, fill=None, col=INK, w=5, seed=5, alpha=1.0, amp=1.8, frac=1.0, start=-90):
    n = max(12, int(r / 5))
    pts = [(cx + r * math.cos(math.radians(start + 360 * i / n)), cy + r * math.sin(math.radians(start + 360 * i / n))) for i in range(n + 1)]
    if frac < 1:
        ink_line(c, pts, t, col, w, frac, seed, amp, alpha)
        return
    path = wobble_path(pts[:-1], amp, seed + boil(t), closed=True)
    if fill is not None:
        c.drawPath(path, fill_paint(fill, alpha))
    if col is not None:
        c.drawPath(path, stroke_paint(col, w, alpha))

def dashed(c, x0, y0, x1, y1, col=INK, w=4, dash=18, gap=12, alpha=1.0, frac=1.0):
    p = stroke_paint(col, w, alpha, cap=skia.Paint.kButt_Cap)
    p.setPathEffect(skia.DashPathEffect.Make([dash, gap], 0))
    c.drawLine(x0, y0, lerp(x0, x1, frac), lerp(y0, y1, frac), p)

def arrow(c, x0, y0, x1, y1, t, col=INK, w=8, frac=1.0, head=34, seed=11, bend=0.0):
    """hand-drawn arrow drawn on with `frac`; optional bend (perpendicular offset of midpoint)."""
    mx, my = (x0 + x1) / 2, (y0 + y1) / 2
    L = math.hypot(x1 - x0, y1 - y0) or 1
    nx, ny = -(y1 - y0) / L, (x1 - x0) / L
    cx, cy = mx + nx * bend, my + ny * bend
    pts = [((1 - s) ** 2 * x0 + 2 * (1 - s) * s * cx + s * s * x1,
            (1 - s) ** 2 * y0 + 2 * (1 - s) * s * cy + s * s * y1) for s in np.linspace(0, 1, 24)]
    ink_line(c, pts, t, col, w, frac, seed, 1.5)
    if frac > 0.85:
        a = (frac - 0.85) / 0.15
        tp = trim(pts, frac)
        ex, ey = tp[-1]
        px, py = tp[-2] if len(tp) > 1 else (x0, y0)
        ang = math.atan2(ey - py, ex - px)
        for s in (-1, 1):
            hx = ex - head * a * math.cos(ang + s * 0.5)
            hy = ey - head * a * math.sin(ang + s * 0.5)
            ink_line(c, [(ex, ey), (hx, hy)], t, col, w, 1, seed + 3 + s, 1.0)

# ---------------------------------------------------------------- text
def text_width(s, f):
    return f.measureText(s)

def draw_text(c, s, x, y, size, face='anton', col=INK, align='center', alpha=1.0,
              outline=0, outline_col=INK, shadow=0, shadow_col=INK, scale=1.0, rot=0.0):
    """y = baseline-ish centre: we vertically centre on cap-height."""
    if alpha <= 0.001 or scale <= 0.001:
        return
    f = font(face, size)
    w = f.measureText(s)
    m = f.getMetrics()
    cap = -m.fCapHeight if m.fCapHeight else size * 0.7
    ox = {'center': -w / 2, 'left': 0, 'right': -w}[align]
    c.save()
    c.translate(x, y)
    if rot: c.rotate(rot)
    if scale != 1: c.scale(scale, scale)
    blob = skia.TextBlob.MakeFromString(s, f)
    by = -cap / 2 + cap  # centre on cap height
    by = cap / 2 if cap > 0 else size * 0.35
    if shadow:
        sp = fill_paint(shadow_col, alpha)
        c.drawTextBlob(blob, ox + shadow, by + shadow, sp)
        if outline:
            c.drawTextBlob(blob, ox + shadow, by + shadow, stroke_paint(shadow_col, outline * 2, alpha))
    if outline:
        c.drawTextBlob(blob, ox, by, stroke_paint(outline_col, outline * 2, alpha))
    c.drawTextBlob(blob, ox, by, fill_paint(col, alpha))
    c.restore()

def pop(t, t0, d=0.32):
    """scale for a pop-in; 0 before t0."""
    return eback(prog(t, t0, d))

def hero(c, s, x, y, size, t, t0, col=RED, out_t=None, rot=-3, outline=5, shadow=9):
    """Big Anton number with ink outline + drop shadow (channel style)."""
    sc = pop(t, t0, 0.34)
    a = 1.0
    if out_t is not None:
        a = 1 - prog(t, out_t, 0.2)
    if sc <= 0 or a <= 0: return
    if col == INK:
        draw_text(c, s, x, y, size, 'anton', INK, 'center', a, shadow=shadow, shadow_col=skia.Color(160, 154, 140), scale=sc, rot=rot)
        return
    draw_text(c, s, x, y, size, 'anton', col, 'center', a, outline=outline, outline_col=INK,
              shadow=shadow, shadow_col=skia.Color(30, 30, 30), scale=sc, rot=rot)

def card(c, lines, cx, cy, t, t0, size=64, rot=-2.0, pad=34, out_t=None, fill=PAPER, col=INK, face='anton', seed=21, line_gap=1.12, text_cols=None):
    """tilted paper label card with ink border + hard shadow."""
    sc = pop(t, t0, 0.3)
    a = 1.0 if out_t is None else 1 - prog(t, out_t, 0.2)
    if sc <= 0 or a <= 0: return
    f = font(face, size)
    wmax = max(f.measureText(l) for l in lines)
    lh = size * line_gap
    w = wmax + pad * 2
    h = lh * len(lines) + pad * 1.3
    c.save(); c.translate(cx, cy); c.rotate(rot); c.scale(sc, sc)
    ink_rect(c, -w / 2, -h / 2, w, h, t, fill, INK, 5, seed, 10, a)
    for i, l in enumerate(lines):
        y = -h / 2 + pad * 0.65 + lh * (i + 0.5)
        draw_text(c, l, 0, y, size, face, (text_cols[i] if text_cols else col), 'center', a)
    c.restore()

def typed(s, t, t0, cps=26):
    n = int(max(0, (t - t0)) * cps)
    return s[:n]

# ---------------------------------------------------------------- figures
def stick(c, x, y, t, s=1.0, pose='stand', col=INK, w=6, seed=40, alpha=1.0, mood='none'):
    """stick figure; (x,y) = feet centre."""
    hy = y - 230 * s
    ink_circle(c, x, hy, 30 * s, t, None, col, w, seed, alpha)
    neck = (x, hy + 30 * s); hip = (x, y - 90 * s)
    ink_line(c, [neck, hip], t, col, w, 1, seed + 1, 1.5, alpha)
    ink_line(c, [hip, (x - 38 * s, y)], t, col, w, 1, seed + 2, 1.5, alpha)
    ink_line(c, [hip, (x + 38 * s, y)], t, col, w, 1, seed + 3, 1.5, alpha)
    sh = (x, hy + 62 * s)
    arms = {
        'stand': [(x - 46 * s, sh[1] + 70 * s), (x + 46 * s, sh[1] + 70 * s)],
        'up': [(x - 56 * s, sh[1] - 60 * s), (x + 56 * s, sh[1] - 60 * s)],
        'cheer': [(x - 60 * s, sh[1] - 40 * s), (x + 60 * s, sh[1] - 40 * s)],
        'point': [(x - 46 * s, sh[1] + 70 * s), (x + 85 * s, sh[1] - 10 * s)],
        'shrug': [(x - 60 * s, sh[1] - 5 * s), (x + 60 * s, sh[1] - 5 * s)],
        'head': [(x - 34 * s, hy - 8 * s), (x + 34 * s, hy - 8 * s)],
    }[pose]
    for i, hnd in enumerate(arms):
        elbow = ((sh[0] + hnd[0]) / 2 + (-12 if i == 0 else 12) * s, (sh[1] + hnd[1]) / 2 + 6 * s)
        ink_line(c, [sh, elbow, hnd], t, col, w, 1, seed + 5 + i, 1.5, alpha)
    if mood == 'happy':
        pts = [(x - 13 * s + 26 * s * k / 6, hy + 8 * s + 8 * s * math.sin(math.pi * k / 6)) for k in range(7)]
        ink_line(c, pts, t, col, 4, 1, seed + 9, 0.6, alpha)
    elif mood == 'sad':
        pts = [(x - 13 * s + 26 * s * k / 6, hy + 16 * s - 8 * s * math.sin(math.pi * k / 6)) for k in range(7)]
        ink_line(c, pts, t, col, 4, 1, seed + 9, 0.6, alpha)

def coin(c, x, y, r, t, alpha=1.0, seed=70):
    ink_circle(c, x, y, r, t, GOLD, INK, 4, seed, alpha)
    draw_text(c, '$', x, y + 1, r * 1.15, 'anton', INK, 'center', alpha)

def star(c, x, y, r, t, col=GOLD, seed=80, alpha=1.0):
    pts = []
    for i in range(10):
        rr = r if i % 2 == 0 else r * 0.45
        a = -math.pi / 2 + i * math.pi / 5
        pts.append((x + rr * math.cos(a), y + rr * math.sin(a)))
    ink_poly(c, pts, t, None, col, 4, seed, 1.0, alpha)

# ---------------------------------------------------------------- header
def stopwatch(c, cx, cy, remaining, t):
    r = 78
    ink_rect(c, cx - 18, cy - r - 30, 36, 22, t, INK, INK, 3, 91, 0)
    ink_circle(c, cx, cy, r, t, skia.Color(244, 240, 228), INK, 6, 92, amp=2.6)
    s = max(0, int(math.ceil(remaining)))
    draw_text(c, f"{s // 60}:{s % 60:02d}", cx, cy + 2, 46, 'mono', INK)

def header(c, t, remaining, step=None, ticker=None):
    stopwatch(c, 160, 300, remaining, t)
    draw_logo(c, 960, 205, 118)
    if ticker:
        draw_text(c, ticker, 960, 268, 40, 'anton', INK)
    if step:
        a = 1.0
        draw_text(c, step, 268, 284, 30, 'courier', INK, 'left', a)
        f = font('courier', 30)
        dashed(c, 268, 312, 268 + min(f.measureText(step), 200), 312, INK, 2, 8, 6, a)

# ---------------------------------------------------------------- end card
def end_card(c, t, t0):
    """logo + FREE XTRADES SERVER + LINK IN DESCRIPTION + tiny NFA; all above y=1440."""
    if t < t0: return
    a = prog(t, t0, 0.25)
    # paper panel wipe
    c.save()
    p = fill_paint(skia.Color(236, 231, 218), a)
    c.drawRect(skia.Rect.MakeXYWH(0, 0, W, H), p)
    c.restore()
    bg = background_image()
    pa = skia.Paint(); pa.setAlphaf(a)
    c.drawImage(bg, 0, 0, skia.SamplingOptions(), pa)
    sc = pop(t, t0 + 0.05, 0.4)
    c.save(); c.translate(W / 2, 640); c.scale(sc, sc)
    draw_logo(c, 0, 0, 430, a)
    c.restore()
    s2 = pop(t, t0 + 0.35, 0.32)
    c.save(); c.translate(W / 2, 1000); c.rotate(-2); c.scale(s2, s2)
    f = font('anton', 104)
    w1 = f.measureText('FREE XTRADES SERVER')
    ink_rect(c, -w1 / 2 - 40, -95, w1 + 80, 190, t, PAPER, INK, 6, 501, 12)
    draw_text(c, 'FREE XTRADES SERVER', 0, 0, 104, 'anton', INK)
    c.restore()
    s3 = pop(t, t0 + 0.6, 0.3)
    bob = 10 * math.sin((t - t0) * 6)
    c.save(); c.translate(W / 2, 1185); c.scale(s3, s3)
    draw_text(c, 'LINK IN DESCRIPTION', -30, 0, 66, 'anton', RED, outline=3, shadow=5, shadow_col=INK)
    f2 = font('anton', 66)
    ax = f2.measureText('LINK IN DESCRIPTION') / 2 - 30 + 52
    arrow(c, ax, -34 + bob, ax, 40 + bob, t, RED, 9, 1, 26, 777)
    c.restore()
    draw_text(c, 'NOT FINANCIAL ADVICE', W / 2, 1365, 24, 'courier', skia.Color(90, 88, 84), alpha=prog(t, t0 + 0.8, 0.3))

# ---------------------------------------------------------------- words / timing
class Words:
    def __init__(self, path):
        d = json.load(open(path))
        self.w = [x for x in d['words'] if x['type'] == 'word']
        self.norm = [re.sub(r"[^a-z0-9$%&']", '', x['text'].lower()) for x in self.w]
        self.end = self.w[-1]['end']

    def at(self, phrase, n=1, end=False):
        toks = [re.sub(r"[^a-z0-9$%&']", '', p.lower()) for p in phrase.split()]
        hits = 0
        for i in range(len(self.norm) - len(toks) + 1):
            if self.norm[i:i + len(toks)] == toks:
                hits += 1
                if hits == n:
                    return self.w[i + len(toks) - 1]['end'] if end else self.w[i]['start']
        raise KeyError(f'phrase not found: {phrase!r} #{n}')

# ---------------------------------------------------------------- render loop
def render(draw, duration, out_path, sfx_events=None):
    surf = skia.Surface(W, H)
    c = surf.getCanvas()
    bg = background_image()
    n = int(round(duration * FPS))
    cmd = ['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'bgra', '-s', f'{W}x{H}', '-r', str(FPS),
           '-i', '-', '-c:v', 'libx264', '-preset', 'medium', '-crf', '17', '-pix_fmt', 'yuv420p',
           '-profile:v', 'high', '-r', str(FPS), out_path]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for i in range(n):
        t = i / FPS
        c.clear(skia.ColorWHITE)
        c.drawImage(bg, 0, 0)
        draw(c, t)
        arr = surf.makeImageSnapshot().toarray()  # BGRA on this platform
        proc.stdin.write(arr.tobytes())
    proc.stdin.close()
    proc.wait()

def still(draw, t, path):
    surf = skia.Surface(W, H)
    c = surf.getCanvas()
    c.clear(skia.ColorWHITE)
    c.drawImage(background_image(), 0, 0)
    draw(c, t)
    surf.makeImageSnapshot().save(path, skia.kPNG)
