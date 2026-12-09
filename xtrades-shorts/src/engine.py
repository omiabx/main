"""Coded motion-graphics engine for Xtrades Shorts (cream graph-paper sketch style).

Every visual is drawn with cairo, frame by frame, and piped to ffmpeg.
Elements register SFX events so the audio track is tied to on-screen events.
"""
import math, random, subprocess, os
import numpy as np
import cairo

W, H, FPS = 1080, 1920, 30
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ASSETS = os.path.join(ROOT, 'assets')

# palette sampled from the channel reference
INK = (0.07, 0.07, 0.08)
PAPER = (0.914, 0.886, 0.824)
GREEN = (0.10, 0.60, 0.31)
GREEN_BG = (0.70, 0.83, 0.67)
RED = (0.87, 0.21, 0.17)
RED_BG = (0.91, 0.72, 0.65)
YELLOW = (0.98, 0.84, 0.22)
NAVY = (0.06, 0.09, 0.14)
TAN = (0.80, 0.55, 0.36)
WHITE = (0.97, 0.96, 0.94)
GREY = (0.55, 0.53, 0.50)

SAFE_BOTTOM = 1440  # Shorts UI covers the bottom ~25%

# ------------------------------------------------------------------ easing
def clamp(x, a=0.0, b=1.0):
    return a if x < a else b if x > b else x

def ease_out(x):
    x = clamp(x); return 1 - (1 - x) ** 3

def ease_in_out(x):
    x = clamp(x); return 3 * x * x - 2 * x * x * x

def ease_back(x, s=1.9):
    x = clamp(x); x -= 1; return x * x * ((s + 1) * x + s) + 1

def prog(t, t0, dur):
    return clamp((t - t0) / dur) if dur > 0 else (1.0 if t >= t0 else 0.0)

def lerp(a, b, x):
    return a + (b - a) * x

# ------------------------------------------------------------------ background
def _make_background():
    rng = np.random.default_rng(7)
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    # vignette: lighter centre, darker edges
    d = np.sqrt(((xx - W / 2) / (W * 0.62)) ** 2 + ((yy - H * 0.47) / (H * 0.62)) ** 2)
    v = np.clip(1.0 - 0.13 * d ** 2, 0.80, 1.0)
    base = np.array([0.925, 0.898, 0.838], np.float32)
    img = base[None, None, :] * v[..., None]
    # grid every 40 px (faint) like the reference graph paper
    grid = np.zeros((H, W), np.float32)
    for g in range(0, W, 40):
        grid[:, g:g + 2] = 1
    for g in range(0, H, 40):
        grid[g:g + 2, :] = 1
    img -= grid[..., None] * 0.045
    # static paper speckle
    img += (rng.random((H, W), dtype=np.float32)[..., None] - 0.5) * 0.05
    img = np.clip(img, 0, 1)
    rgb = (img * 255).astype(np.uint8)
    bgra = np.dstack([rgb[..., 2], rgb[..., 1], rgb[..., 0], np.full((H, W), 255, np.uint8)])
    return np.ascontiguousarray(bgra)

def _make_grain(n=6):
    rng = np.random.default_rng(11)
    out = []
    for _ in range(n):
        g = rng.normal(0, 7, (H, W)).astype(np.int16)
        out.append(g)
    return out

# ------------------------------------------------------------------ logo
def load_png_surface(path):
    return cairo.ImageSurface.create_from_png(path)

def _logo_surfaces():
    from PIL import Image
    im = Image.open(os.path.join(ASSETS, 'xtrades-logo.png')).convert('RGBA')
    a = np.array(im).astype(np.float32)
    # the source X is white; make a navy copy for light backgrounds
    white = (a[..., 0] > 200) & (a[..., 1] > 200) & (a[..., 2] > 200)
    dark = a.copy(); dark[white, 0:3] = np.array([17, 24, 39])
    res = {}
    for k, arr in (('white', a), ('dark', dark)):
        p = os.path.join(ASSETS, f'_logo_{k}.png')
        Image.fromarray(arr.astype(np.uint8)).save(p)
        res[k] = cairo.ImageSurface.create_from_png(p)
    return res

# ------------------------------------------------------------------ drawing helpers
class Pen:
    def __init__(self, ctx):
        self.c = ctx

    # ---- text
    def font(self, face='Anton', size=80, bold=False):
        self.c.select_font_face(face, cairo.FONT_SLANT_NORMAL,
                                cairo.FONT_WEIGHT_BOLD if bold else cairo.FONT_WEIGHT_NORMAL)
        self.c.set_font_size(size)

    def text_size(self, s, face='Anton', size=80):
        self.font(face, size)
        e = self.c.text_extents(s)
        fe = self.c.font_extents()
        return e.x_advance, e.height, e

    def text(self, s, x, y, face='Anton', size=80, color=INK, anchor='c', alpha=1.0):
        """anchor: c (centre), l (left), r (right). y is vertical centre of caps."""
        self.font(face, size)
        e = self.c.text_extents(s)
        tx = {'c': x - e.x_advance / 2, 'l': x, 'r': x - e.x_advance}[anchor] - e.x_bearing * 0
        ty = y - (e.y_bearing + e.height / 2)
        self.c.set_source_rgba(*color, alpha)
        self.c.move_to(tx, ty)
        self.c.show_text(s)
        return e.x_advance

    def text_partial(self, s, n, x, y, **kw):
        """typewriter: show first n chars but keep layout of the full string"""
        face = kw.get('face', 'Anton'); size = kw.get('size', 80); anchor = kw.get('anchor', 'c')
        self.font(face, size)
        full = self.c.text_extents(s).x_advance
        left = {'c': x - full / 2, 'l': x, 'r': x - full}[anchor]
        if n > 0:
            kw2 = dict(kw); kw2['anchor'] = 'l'
            # use full-string vertical metrics
            e = self.c.text_extents(s)
            ty = y - (e.y_bearing + e.height / 2)
            self.c.set_source_rgba(*kw.get('color', INK), kw.get('alpha', 1.0))
            self.c.move_to(left, ty)
            self.c.show_text(s[:n])

    # ---- shapes
    def rrect(self, x, y, w, h, r):
        c = self.c
        c.new_sub_path()
        c.arc(x + w - r, y + r, r, -math.pi / 2, 0)
        c.arc(x + w - r, y + h - r, r, 0, math.pi / 2)
        c.arc(x + r, y + h - r, r, math.pi / 2, math.pi)
        c.arc(x + r, y + r, r, math.pi, 1.5 * math.pi)
        c.close_path()

    def fill(self, color, alpha=1.0):
        self.c.set_source_rgba(*color, alpha); self.c.fill()

    def stroke(self, color=INK, width=8, alpha=1.0, cap=cairo.LINE_CAP_ROUND, dash=None):
        c = self.c
        c.set_source_rgba(*color, alpha); c.set_line_width(width)
        c.set_line_cap(cap); c.set_line_join(cairo.LINE_JOIN_ROUND)
        c.set_dash(dash or [])
        c.stroke()
        c.set_dash([])

    def polyline(self, pts, frac=1.0, color=INK, width=10, alpha=1.0, dash=None):
        """draw-on polyline: frac of total length"""
        if len(pts) < 2 or frac <= 0:
            return None
        segs = [math.dist(pts[i], pts[i + 1]) for i in range(len(pts) - 1)]
        total = sum(segs); target = total * clamp(frac)
        c = self.c; c.move_to(*pts[0]); acc = 0; end = pts[0]
        for i, L in enumerate(segs):
            if acc + L >= target:
                r = (target - acc) / L if L else 0
                end = (lerp(pts[i][0], pts[i + 1][0], r), lerp(pts[i][1], pts[i + 1][1], r))
                c.line_to(*end); break
            c.line_to(*pts[i + 1]); acc += L; end = pts[i + 1]
        self.stroke(color, width, alpha, dash=dash)
        return end

    def arrow_head(self, tip, ang, size=34, color=INK, width=10):
        c = self.c
        for s in (-1, 1):
            a = ang + math.pi + s * 0.55
            c.move_to(*tip); c.line_to(tip[0] + size * math.cos(a), tip[1] + size * math.sin(a))
        self.stroke(color, width)

    def arrow(self, p0, p1, frac=1.0, color=INK, width=10, head=34):
        x = lerp(p0[0], p1[0], clamp(frac)); y = lerp(p0[1], p1[1], clamp(frac))
        if frac <= 0: return
        self.c.move_to(*p0); self.c.line_to(x, y); self.stroke(color, width)
        self.arrow_head((x, y), math.atan2(p1[1] - p0[1], p1[0] - p0[0]), head, color, width)

    def hatch_box(self, x, y, w, h, color=TAN, border=7, spacing=22):
        c = self.c
        c.save(); self.rrect(x, y, w, h, 6); c.set_source_rgba(0.93, 0.86, 0.74, 1); c.fill_preserve(); c.clip()
        c.set_source_rgba(*color, 0.85); c.set_line_width(5)
        for k in range(-int(h), int(w + h), spacing):
            c.move_to(x + k, y + h); c.line_to(x + k + h, y)
        c.stroke(); c.restore()
        self.rrect(x, y, w, h, 6); self.stroke(INK, border)

    def plate(self, label, cx, cy, size=46, pad=18, fg=INK, bg=WHITE, border=5):
        tw, th, e = self.text_size(label, 'Anton', size)
        w = tw + pad * 2; h = size * 1.05
        self.rrect(cx - w / 2, cy - h / 2, w, h, 4); self.fill(bg); self.rrect(cx - w / 2, cy - h / 2, w, h, 4); self.stroke(fg, border)
        self.text(label, cx, cy, 'Anton', size, fg)

    def stock_box(self, cx, cy, label='STOCK', w=260, h=190, color=TAN):
        self.hatch_box(cx - w / 2, cy - h / 2, w, h, color)
        self.plate(label, cx, cy, size=int(h * 0.34))

    def tag(self, label, cx, cy, color=GREEN, size=90, rot=-4, fg=WHITE, face='Anton', pad=34):
        """solid colour label with hard drop shadow (CALL/PUT style)"""
        c = self.c
        tw, th, e = self.text_size(label, face, size)
        w = tw + pad * 2; h = size * 1.18
        c.save(); c.translate(cx, cy); c.rotate(math.radians(rot))
        self.rrect(-w / 2 + 9, -h / 2 + 11, w, h, 6); self.fill((0, 0, 0), 0.28)
        self.rrect(-w / 2, -h / 2, w, h, 6); self.fill(color)
        self.rrect(-w / 2 + 6, -h / 2 + 6, w - 12, h - 12, 4); self.stroke((1, 1, 1), 3, 0.35)
        self.text(label, 0, 0, face, size, fg)
        c.restore()
        return w, h

    def price_tag(self, label, cx, cy, size=86, rot=-5, color=INK, bg=WHITE):
        """white luggage-style price tag with eyelet (like the $100 tag in the reference)"""
        c = self.c
        tw, th, e = self.text_size(label, 'Anton', size)
        w = tw + 96; h = size * 1.25
        c.save(); c.translate(cx, cy); c.rotate(math.radians(rot))
        self.rrect(-w / 2 + 8, -h / 2 + 10, w, h, 22); self.fill((0, 0, 0), 0.25)
        self.rrect(-w / 2, -h / 2, w, h, 22); self.fill(bg)
        self.rrect(-w / 2, -h / 2, w, h, 22); self.stroke(INK, 6)
        c.arc(w / 2 - 30, 0, 9, 0, 2 * math.pi); self.stroke(INK, 5)
        self.text(label, -16, 0, 'Anton', size, color)
        c.restore()
        return w, h

    def marker(self, s, x, y, size=80, color=GREEN, rot=-6, anchor='c', alpha=1.0):
        c = self.c; c.save(); c.translate(x, y); c.rotate(math.radians(rot))
        self.text(s, 0, 0, 'Permanent Marker', size, color, anchor, alpha); c.restore()

    def stick(self, cx, cy, s=1.0, head_fill=WHITE, color=INK, pose='stand', width=7):
        """stick figure, cy = hip height. s scales (1.0 ~ 260px tall)"""
        c = self.c
        hr = 34 * s; neck = cy - 95 * s
        c.arc(cx, neck - hr, hr, 0, 2 * math.pi); self.fill(head_fill)
        c.arc(cx, neck - hr, hr, 0, 2 * math.pi); self.stroke(color, width)
        c.move_to(cx, neck); c.line_to(cx, cy); self.stroke(color, width)
        if pose == 'arms_up':
            arms = [(-60, -70), (60, -70)]
        elif pose == 'point':
            arms = [(-45, 35), (85, -25)]
        elif pose == 'sad':
            arms = [(-40, 60), (40, 60)]
        else:
            arms = [(-55, 40), (55, 40)]
        for ax, ay in arms:
            c.move_to(cx, neck + 25 * s); c.line_to(cx + ax * s, neck + 25 * s + ay * s); self.stroke(color, width)
        for lx in (-45, 45):
            c.move_to(cx, cy); c.line_to(cx + lx * s, cy + 95 * s); self.stroke(color, width)

    def x_mark(self, cx, cy, r=130, alpha=0.55, color=RED, width=46, frac=1.0):
        a = clamp(frac * 2); b = clamp(frac * 2 - 1)
        if a > 0:
            self.c.move_to(cx - r, cy - r); self.c.line_to(cx - r + 2 * r * a, cy - r + 2 * r * a)
            self.stroke(color, width, alpha, cap=cairo.LINE_CAP_BUTT)
        if b > 0:
            self.c.move_to(cx + r, cy - r); self.c.line_to(cx + r - 2 * r * b, cy - r + 2 * r * b)
            self.stroke(color, width, alpha, cap=cairo.LINE_CAP_BUTT)

    def check(self, cx, cy, r=80, color=GREEN, width=26, frac=1.0):
        pts = [(cx - r, cy), (cx - r * 0.3, cy + r * 0.7), (cx + r, cy - r * 0.8)]
        self.polyline(pts, frac, color, width)

    def stamp(self, label, cx, cy, color=GREEN, size=110, rot=-12, alpha=1.0):
        c = self.c
        tw, th, e = self.text_size(label, 'Anton', size)
        w = tw + 70; h = size * 1.35
        c.save(); c.translate(cx, cy); c.rotate(math.radians(rot))
        self.rrect(-w / 2, -h / 2, w, h, 14); self.fill(WHITE, 0.55 * alpha)
        self.rrect(-w / 2, -h / 2, w, h, 14); self.stroke(color, 12, alpha)
        self.rrect(-w / 2 + 16, -h / 2 + 16, w - 32, h - 32, 8); self.stroke(color, 4, alpha)
        self.text(label, 0, 2, 'Anton', size, color, alpha=alpha)
        c.restore()

    def dashed(self, x0, y, x1, color=INK, width=6, frac=1.0, alpha=1.0):
        self.c.move_to(x0, y); self.c.line_to(lerp(x0, x1, clamp(frac)), y)
        self.stroke(color, width, alpha, cap=cairo.LINE_CAP_BUTT, dash=[26, 16])

    def bracket(self, x, y0, y1, color=GREEN, width=7, frac=1.0, tick=22):
        y1f = lerp(y0, y1, clamp(frac))
        c = self.c
        c.move_to(x - tick, y0); c.line_to(x + tick, y0); c.move_to(x, y0); c.line_to(x, y1f)
        if frac >= 1:
            c.move_to(x - tick, y1); c.line_to(x + tick, y1)
        self.stroke(color, width)

    def axes(self, x, y, w, h, frac=1.0, width=6):
        self.polyline([(x, y), (x, y + h), (x + lerp(0, w, frac), y + h)], 1.0, INK, width)

    def coin(self, cx, cy, r=34):
        self.c.arc(cx, cy, r, 0, 2 * math.pi); self.fill(YELLOW)
        self.c.arc(cx, cy, r, 0, 2 * math.pi); self.stroke(INK, 5)
        self.text('$', cx, cy, 'Anton', r * 1.2, INK)

    def bill(self, cx, cy, w=150, h=80, rot=0):
        c = self.c; c.save(); c.translate(cx, cy); c.rotate(math.radians(rot))
        self.rrect(-w / 2, -h / 2, w, h, 6); self.fill((0.62, 0.82, 0.60))
        self.rrect(-w / 2, -h / 2, w, h, 6); self.stroke(INK, 5)
        c.arc(0, 0, h * 0.28, 0, 2 * math.pi); self.stroke(INK, 4)
        self.text('$', 0, 0, 'Anton', h * 0.4, INK)
        c.restore()

    def moon(self, cx, cy, r=70):
        c = self.c
        c.save(); c.arc(cx, cy, r, 0, 2 * math.pi); c.clip()
        c.arc(cx, cy, r, 0, 2 * math.pi); self.fill(YELLOW)
        c.arc(cx + r * 0.55, cy - r * 0.3, r * 0.9, 0, 2 * math.pi); self.fill(PAPER)
        c.restore()
        c.arc(cx, cy, r, 0.95, 4.3); self.stroke(INK, 6)

    def stopwatch(self, cx, cy, label, r=92, scale=1.0):
        c = self.c; c.save(); c.translate(cx, cy); c.scale(scale, scale)
        self.rrect(-20, -r - 26, 40, 26, 4); self.fill(INK)
        c.move_to(-26, -r - 26); c.line_to(26, -r - 26); self.stroke(INK, 8)
        c.arc(0, 0, r, 0, 2 * math.pi); self.fill((0.95, 0.94, 0.92))
        # slightly wobbly hand-drawn ring
        c.new_path()
        for i in range(73):
            a = i / 72 * 2 * math.pi
            rr = r + 2.2 * math.sin(a * 3 + 0.7) + 1.4 * math.sin(a * 7)
            (c.move_to if i == 0 else c.line_to)(rr * math.cos(a), rr * math.sin(a))
        self.stroke(INK, 9)
        self.text(label, 0, 2, 'Space Mono', r * 0.62, INK)
        c.restore()

    def image(self, surf, cx, cy, w, alpha=1.0, rot=0):
        c = self.c; s = w / surf.get_width()
        c.save(); c.translate(cx, cy); c.rotate(math.radians(rot)); c.scale(s, s)
        c.set_source_surface(surf, -surf.get_width() / 2, -surf.get_height() / 2)
        c.paint_with_alpha(alpha); c.restore()


# ------------------------------------------------------------------ timeline
class Element:
    def __init__(self, t0, t1, fn, z=0):
        self.t0, self.t1, self.fn, self.z = t0, t1, fn, z


class Video:
    def __init__(self, name, words, total, content_end):
        self.name = name
        self.words = words  # list of dicts w,s,e (final narration timing)
        self.total = total
        self.content_end = content_end  # CTA start -> end card
        self.elements = []
        self.sfx = []  # (time, kind, gain)
        self.scene_starts = []
        self._wi = 0

    # word anchoring ------------------------------------------------------
    @staticmethod
    def _norm(s):
        return ''.join(ch for ch in s.lower() if ch.isalnum())

    def at(self, phrase, n=1, end=False):
        """start (or end) time of the n-th occurrence of a phrase in the narration"""
        toks = [self._norm(p) for p in phrase.split()]
        toks = [t for t in toks if t]
        ws = [self._norm(w['w']) for w in self.words]
        hits = 0
        for i in range(len(ws)):
            ok = True; j = i
            for t in toks:
                # tolerate whisper splitting tokens like "$3" ",000"
                while j < len(ws) and ws[j] == '':
                    j += 1
                if j >= len(ws) or not (ws[j] == t or (t.isdigit() and ws[j].startswith(t) and len(ws[j]) > len(t) and not ws[j][len(t)].isdigit())):
                    ok = False; break
                j += 1
            if ok:
                hits += 1
                if hits == n:
                    return self.words[j - 1]['e'] if end else self.words[i]['s']
        raise KeyError(f'{self.name}: phrase not found: {phrase!r} #{n}')

    # building -------------------------------------------------------------
    def add(self, t0, t1, fn, sfx=None, gain=1.0, z=0):
        if t1 <= t0:
            raise ValueError(f'{self.name}: element {fn.__name__} has an empty/backwards window {t0:.2f}-{t1:.2f}')
        self.elements.append(Element(t0, t1, fn, z))
        if sfx:
            self.sfx.append((t0, sfx, gain))

    def cue(self, t, kind, gain=1.0):
        self.sfx.append((t, kind, gain))

    def scene(self, t0):
        if self.scene_starts and t0 <= self.scene_starts[-1]:
            raise ValueError(f'{self.name}: scene at {t0:.2f} is not after {self.scene_starts[-1]:.2f}')
        self.scene_starts.append(t0)
        self.sfx.append((t0, 'thump', 1.0))


class SafeContext(cairo.Context):
    """cairo refuses a zero scale; pop-in animations start at 0"""
    def scale(self, sx, sy):
        f = lambda v: v if abs(v) > 1e-4 else (1e-4 if v >= 0 else -1e-4)
        super().scale(f(sx), f(sy))


class Renderer:
    def __init__(self):
        self.bg = _make_background()
        self.grain = _make_grain()
        self.logos = _logo_surfaces()

    def frame(self, video, t, buf):
        """render one frame into the BGRA numpy buffer `buf`"""
        buf[:] = self.bg
        surf = cairo.ImageSurface.create_for_data(memoryview(buf), cairo.FORMAT_ARGB32, W, H, W * 4)
        ctx = SafeContext(surf)
        pen = Pen(ctx)
        for el in sorted(video.elements, key=lambda e: e.z):
            if el.t0 <= t < el.t1:
                ctx.save(); el.fn(pen, t - el.t0, t); ctx.restore()
        surf.flush()
        del ctx, surf
        # animated film grain (changes 12x per second like hand-made motion)
        g = self.grain[int(t * 12) % len(self.grain)]
        rgb = buf[..., :3].astype(np.int16) + g[..., None]
        np.clip(rgb, 0, 255, out=rgb)
        buf[..., :3] = rgb.astype(np.uint8)

    def render(self, video, out_path, audio_path=None, t_range=None):
        n = int(round(video.total * FPS))
        cmd = ['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgra', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-']
        if audio_path:
            cmd += ['-i', audio_path, '-map', '0:v', '-map', '1:a', '-c:a', 'aac', '-b:a', '192k', '-ar', '48000']
        cmd += ['-c:v', 'libx264', '-preset', 'medium', '-crf', '18', '-pix_fmt', 'yuv420p', '-profile:v', 'high',
                '-movflags', '+faststart', '-r', str(FPS), '-shortest' if audio_path else '-an', out_path]
        cmd = [c for c in cmd if c]
        p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
        buf = np.zeros((H, W, 4), np.uint8)
        frames = range(n) if not t_range else range(int(t_range[0] * FPS), int(t_range[1] * FPS))
        for i in frames:
            self.frame(video, i / FPS, buf)
            p.stdin.write(buf.tobytes())
        p.stdin.close(); p.wait()
        return p.returncode

    def still(self, video, t, path):
        buf = np.zeros((H, W, 4), np.uint8)
        self.frame(video, t, buf)
        from PIL import Image
        Image.fromarray(buf[..., [2, 1, 0]]).save(path)


# ------------------------------------------------------------------ shared chrome
def add_chrome(v: Video, R: Renderer):
    """stopwatch countdown (1:00 -> 0:00 at the CTA) + logo bug, on every content frame"""
    T = v.content_end

    def watch(p, lt, t):
        rem = max(0.0, 60.0 * (1 - t / T))
        sec = int(math.ceil(rem - 1e-6))
        label = f'{sec // 60}:{sec % 60:02d}'
        intro = ease_back(prog(t, 0.0, 0.45))
        p.stopwatch(170, 300, label, scale=max(0.01, intro))

    def logo(p, lt, t):
        p.image(R.logos['dark'], 990, 214, 112)

    v.add(0, T, watch, z=50)
    v.add(0, T, logo, z=50)


def add_endcard(v: Video, R: Renderer):
    T = v.content_end
    v.scene(T)

    def card(p, lt, t):
        c = p.c
        s = ease_back(prog(lt, 0.0, 0.5))
        c.save(); c.translate(540, 640); c.rotate(math.radians(-2.5)); c.scale(s, s)
        p.rrect(-330 + 14, -250 + 18, 660, 500, 40); p.fill((0, 0, 0), 0.25)
        p.rrect(-330, -250, 660, 500, 40); p.fill(NAVY)
        p.image(R.logos['white'], 0, -60, 330)
        p.text('Xtrades', 0, 150, 'Poppins', 92, WHITE)
        c.restore()

    def headline(p, lt, t):
        a = ease_out(prog(lt, 0.0, 0.35)); dy = (1 - a) * 40
        # yellow highlighter behind FREE, drawn left to right
        p.font('Anton', 150)
        fw = p.c.text_extents('FREE').x_advance
        line1 = 'FREE XTRADES'
        lw = p.c.text_extents(line1).x_advance
        x0 = 540 - lw / 2
        hl = ease_out(prog(lt, 0.15, 0.35))
        p.c.rectangle(x0 - 18, 1010 - 82 + dy, (fw + 36) * hl, 168); p.fill(YELLOW)
        p.text(line1, 540, 1012 + dy, 'Anton', 150, INK, alpha=a)
        p.text('SERVER', 540, 1180 + dy, 'Anton', 150, INK, alpha=a)

    def link(p, lt, t):
        a = ease_out(prog(lt, 0.0, 0.3))
        p.marker('LINK IN DESCRIPTION', 520, 1318, 58, INK, rot=-3, alpha=a)
        bob = 10 * math.sin(lt * 6)
        p.arrow((880, 1290 + bob), (880, 1395 + bob), frac=a, color=INK, width=8, head=26)
        p.text('NOT FINANCIAL ADVICE', 540, 1412, 'Space Mono', 24, (0.25, 0.25, 0.25), alpha=a * 0.9)

    v.add(T, v.total + 1, card, sfx='impact', gain=0.9)
    v.add(T + 0.35, v.total + 1, headline, sfx='thump', gain=0.8)
    v.add(T + 0.75, v.total + 1, link, sfx='whoosh', gain=0.7)
