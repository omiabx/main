"""Xtrades Shorts motion-graphics engine (skia + ffmpeg).

Matches the channel style: cream graph paper, vignette + grain, hand-drawn black
strokes, condensed-bold paper tags with drop shadows, marker handwriting,
countdown stopwatch top-left, X mark top-right, dark logo card end screen.
Every visual event can register an SFX cue that the audio mixer turns into sound.
"""
import math, random, subprocess, json, os
import numpy as np
import skia

W, H, FPS = 1080, 1920, 30
ROOT = os.path.dirname(os.path.abspath(__file__))
SCR = '/tmp/claude-0/s/512765683547/scratchpad'
FONT_DIR = f'{SCR}/fonts'

INK = skia.Color(22, 22, 24)
GREEN = skia.Color(30, 150, 72)
RED = skia.Color(222, 52, 40)
CREAM = skia.Color(236, 230, 214)
PAPER = skia.Color(246, 243, 234)
YELLOW = skia.Color(250, 214, 60)
NAVY = skia.Color(14, 21, 33)
GREEN_TINT = skia.Color(197, 222, 190)
RED_TINT = skia.Color(236, 196, 184)
GREY = skia.Color(120, 116, 108)

TF = {
    'anton': skia.Typeface.MakeFromFile(f'{FONT_DIR}/Anton.ttf'),
    'marker': skia.Typeface.MakeFromFile(f'{FONT_DIR}/PermanentMarker.ttf'),
    'mono': skia.Typeface.MakeFromFile(f'{FONT_DIR}/JetBrainsMono-Bold.ttf'),
    'inter': skia.Typeface.MakeFromFile('/usr/share/fonts/opentype/inter/Inter-Bold.otf'),
    'interx': skia.Typeface.MakeFromFile('/usr/share/fonts/opentype/inter/Inter-ExtraBold.otf'),
}


def font(name, size):
    f = skia.Font(TF[name], size)
    f.setEdging(skia.Font.Edging.kAntiAlias)
    f.setSubpixel(True)
    return f


def clamp(x, a=0.0, b=1.0):
    return max(a, min(b, x))


def ease_out(x):
    x = clamp(x)
    return 1 - (1 - x) ** 3


def ease_in_out(x):
    x = clamp(x)
    return 3 * x * x - 2 * x * x * x


def back_out(x, s=1.9):
    x = clamp(x)
    x -= 1
    return x * x * ((s + 1) * x + s) + 1


def paint(color, stroke=None, alpha=None, cap=skia.Paint.kRound_Cap):
    p = skia.Paint(AntiAlias=True, Color=color)
    if stroke:
        p.setStyle(skia.Paint.kStroke_Style)
        p.setStrokeWidth(stroke)
        p.setStrokeCap(cap)
        p.setStrokeJoin(skia.Paint.kRound_Join)
    if alpha is not None:
        p.setAlphaf(alpha)
    return p


# ------------------------------------------------------------------ background
def make_background(seed=1):
    rng = np.random.default_rng(seed)
    surf = skia.Surface(W, H)
    c = surf.getCanvas()
    c.clear(CREAM)
    # grid
    gp = paint(skia.Color(160, 150, 128), stroke=1.6, alpha=0.32, cap=skia.Paint.kButt_Cap)
    step = 60
    for x in range(0, W + 1, step):
        c.drawLine(x + 0.5, 0, x + 0.5, H, gp)
    for y in range(0, H + 1, step):
        c.drawLine(0, y + 0.5, W, y + 0.5, gp)
    img = surf.makeImageSnapshot().toarray(colorType=skia.kRGBA_8888_ColorType)
    arr = img.astype(np.float32)
    # paper grain
    noise = rng.normal(0, 9, (H, W, 1)).astype(np.float32)
    arr[..., :3] += noise
    # vignette
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    d = np.sqrt(((xx - W / 2) / (W * 0.62)) ** 2 + ((yy - H / 2) / (H * 0.58)) ** 2)
    v = 1 - 0.30 * np.clip(d - 0.45, 0, 1.2) ** 1.6
    arr[..., :3] *= v[..., None]
    arr = np.clip(arr, 0, 255).astype(np.uint8)
    return arr


_BG = None


def background_image():
    global _BG
    if _BG is None:
        arr = make_background()
        _BG = skia.Image.fromarray(arr, colorType=skia.kRGBA_8888_ColorType)
    return _BG


_LOGO = {}


def logo_image(kind):
    """kind: 'navy' (X recoloured for light bg) or 'white' (original)."""
    if kind in _LOGO:
        return _LOGO[kind]
    from PIL import Image
    im = Image.open(f'{SCR}/assets/xtrades-logo.png').convert('RGBA')
    a = np.array(im).astype(np.int32)
    if kind == 'navy':
        white = (a[..., 0] > 200) & (a[..., 1] > 200) & (a[..., 2] > 200)
        a[white, 0], a[white, 1], a[white, 2] = 14, 21, 33
    bbox = Image.fromarray(a.astype(np.uint8)).getbbox()
    a = a[bbox[1]:bbox[3], bbox[0]:bbox[2]].astype(np.uint8)
    img = skia.Image.fromarray(np.ascontiguousarray(a), colorType=skia.kRGBA_8888_ColorType)
    _LOGO[kind] = img
    return img


# ------------------------------------------------------------------ primitives
def wobble_points(pts, seed=0, amp=2.2, seg=26):
    """Resample a polyline and add low-frequency jitter for a hand-drawn look."""
    rng = random.Random(seed)
    out = []
    for i in range(len(pts) - 1):
        (x0, y0), (x1, y1) = pts[i], pts[i + 1]
        L = math.hypot(x1 - x0, y1 - y0)
        n = max(1, int(L / seg))
        for k in range(n):
            t = k / n
            out.append([x0 + (x1 - x0) * t, y0 + (y1 - y0) * t])
    out.append(list(pts[-1]))
    # smooth noise
    ph = rng.uniform(0, 6.28)
    for i, p in enumerate(out):
        if 0 < i < len(out) - 1:
            p[0] += amp * math.sin(i * 0.9 + ph) + rng.uniform(-amp, amp) * 0.35
            p[1] += amp * math.cos(i * 0.7 + ph) + rng.uniform(-amp, amp) * 0.35
    return out


def path_from(pts, close=False):
    p = skia.Path()
    p.moveTo(*pts[0])
    for q in pts[1:]:
        p.lineTo(*q)
    if close:
        p.close()
    return p


def trimmed(path, frac):
    if frac >= 0.999:
        return path
    if frac <= 0:
        return None
    pm = skia.PathMeasure(path, False)
    L = pm.getLength()
    dst = skia.Path()
    pm.getSegment(0, L * frac, dst, True)
    return dst


def end_tangent(path, frac):
    pm = skia.PathMeasure(path, False)
    L = pm.getLength()
    d = max(1.0, L * clamp(frac))
    pos, tan = pm.getPosTan(d)
    return (pos.x(), pos.y()), (tan.x(), tan.y())


def draw_text(c, text, x, y, f, color, align='center', alpha=1.0):
    w = f.measureText(text)
    if align == 'center':
        x -= w / 2
    elif align == 'right':
        x -= w
    c.drawString(text, x, y, f, paint(color, alpha=alpha))
    return w


def text_w(text, f):
    return f.measureText(text)


def shadow_rrect(c, rect, r, dx=9, dy=11, alpha=0.95):
    sh = rect.makeOffset(dx, dy)
    c.drawRRect(skia.RRect.MakeRectXY(sh, r, r), paint(INK, alpha=alpha))


# ------------------------------------------------------------------ Video timeline
class Video:
    def __init__(self, name, words, vo_dur, tail=2.6):
        self.name = name
        self.words = words
        self.vo_dur = vo_dur
        self.dur = vo_dur + tail
        self.items = []  # (t0, t1, z, fn)
        self.sfx = []  # (t, kind, gain)
        self.cuts = []
        self.timer_end = None

    # word cue lookup ------------------------------------------------------
    def w(self, token, n=1, end=False):
        token = token.lower()
        k = 0
        for wd in self.words:
            if wd.get('type') != 'word':
                continue
            t = wd['text'].lower().strip('.,!?')
            if t == token or t.replace('’', "'") == token:
                k += 1
                if k == n:
                    return wd['end'] if end else wd['start']
        raise KeyError(f'{self.name}: word {token!r} #{n} not found')

    def phrase(self, phrase, n=1, end=False):
        toks = [t.lower() for t in phrase.split()]
        ws = [wd for wd in self.words if wd.get('type') == 'word']
        norm = [wd['text'].lower().strip('.,!?') for wd in ws]
        k = 0
        for i in range(len(norm) - len(toks) + 1):
            if norm[i:i + len(toks)] == toks:
                k += 1
                if k == n:
                    return ws[i + len(toks) - 1]['end'] if end else ws[i]['start']
        raise KeyError(f'{self.name}: phrase {phrase!r} #{n} not found')

    # registration ---------------------------------------------------------
    def add(self, t0, t1, fn, z=0):
        self.items.append((t0, t1, z, fn))

    def cue(self, t, kind, gain=1.0):
        self.sfx.append((round(t, 3), kind, gain))

    def cut(self, t):
        self.cuts.append(t)
        self.cue(t, 'thump')

    # render --------------------------------------------------------------
    def render_frame(self, c, t):
        c.drawImage(background_image(), 0, 0)
        for (t0, t1, z, fn) in sorted(self.items, key=lambda x: x[2]):
            if t0 <= t < t1:
                if z < 10:  # stage content: enlarge + lower so it fills the safe area
                    c.save()
                    c.translate(540, 820 + 50)
                    c.scale(1.08, 1.08)
                    c.translate(-540, -820)
                    fn(c, t - t0, t)
                    c.restore()
                else:
                    fn(c, t - t0, t)
        self.draw_chrome(c, t)

    def draw_chrome(self, c, t):
        # X mark top-right, always
        lg = logo_image('navy')
        h = 74
        wlg = lg.width() * h / lg.height()
        if not (self.timer_end and t >= self.timer_end):
            c.drawImageRect(lg, skia.Rect.MakeXYWH(1030 - wlg, 176, wlg, h),
                            skia.SamplingOptions(skia.FilterMode.kLinear))
        # stopwatch: counts down to the end card
        if self.timer_end and 0.35 <= t < self.timer_end:
            pop = back_out((t - 0.35) / 0.35)
            remain = max(0, math.ceil(self.timer_end - t))
            txt = f'{remain // 60}:{remain % 60:02d}'
            cx, cy, r = 172, 302, 88
            c.save()
            c.translate(cx, cy)
            c.scale(pop, pop)
            c.drawRect(skia.Rect.MakeXYWH(-24, -r - 26, 48, 30), paint(INK))
            c.drawRect(skia.Rect.MakeXYWH(-8, -r - 8, 16, 12), paint(INK))
            c.drawCircle(0, 0, r, paint(skia.Color(240, 237, 228)))
            circ = [(r * math.cos(a), r * math.sin(a) * 1.02) for a in np.linspace(0, 2 * math.pi, 60)]
            c.drawPath(path_from(wobble_points(circ, seed=7, amp=1.4, seg=12), close=True), paint(INK, stroke=8))
            draw_text(c, txt, 0, 20, font('mono', 52), INK)
            c.restore()

    def render(self, out_path, audio_path=None, threads=2):
        cmd = ['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgba', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-']
        if audio_path:
            cmd += ['-i', audio_path, '-map', '0:v', '-map', '1:a', '-c:a', 'aac', '-b:a', '192k', '-ar', '48000']
        cmd += ['-c:v', 'libx264', '-preset', 'medium', '-crf', '18', '-pix_fmt', 'yuv420p', '-profile:v', 'high',
                '-movflags', '+faststart', '-threads', str(threads), '-t', f'{self.dur:.3f}', out_path]
        proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
        surf = skia.Surface(W, H)
        n = int(round(self.dur * FPS))
        for i in range(n):
            t = i / FPS
            c = surf.getCanvas()
            self.render_frame(c, t)
            arr = surf.makeImageSnapshot().toarray(colorType=skia.kRGBA_8888_ColorType)
            proc.stdin.write(arr.tobytes())
        proc.stdin.close()
        proc.wait()

    def still(self, t, path):
        surf = skia.Surface(W, H)
        self.render_frame(surf.getCanvas(), t)
        surf.makeImageSnapshot().save(path, skia.kPNG)


# ------------------------------------------------------------------ element factories
def tag(v, t0, t1, text, x, y, bg=GREEN, fg=PAPER, size=120, rot=-4, fnt='anton', padx=34, pady=18,
        sfx='pop', delay_in=0.0, style='solid', z=5, scale_in=True):
    """Paper tag: rotated rect with ink border + hard drop shadow (reference style)."""
    f = font(fnt, size)
    tw = text_w(text, f)
    m = f.getMetrics()
    th = -m.fAscent * 0.80 if fnt == 'anton' else -m.fAscent * 0.85
    wbox, hbox = tw + 2 * padx, th + 2 * pady
    if sfx:
        v.cue(t0 + delay_in, sfx)

    def fn(c, lt, gt):
        lt -= delay_in
        if lt < 0:
            return
        s = back_out(lt / 0.32) if scale_in else 1
        c.save()
        c.translate(x, y)
        c.rotate(rot)
        c.scale(s, s)
        rect = skia.Rect.MakeXYWH(-wbox / 2, -hbox / 2, wbox, hbox)
        c.drawRect(rect.makeOffset(10, 11), paint(INK, alpha=0.92))
        c.drawRect(rect, paint(bg))
        c.drawRect(rect, paint(INK, stroke=5, cap=skia.Paint.kSquare_Cap))
        draw_text(c, text, 0, th / 2 - (2 if fnt == 'anton' else -4), f, fg)
        c.restore()
    v.add(t0, t1, fn, z)
    return wbox, hbox


def card(v, t0, t1, lines, x, y, w, h, rot=-2, sfx='pop', z=4, bg=PAPER):
    """Paper card with typed lines. lines: list of (text, fnt, size, color, dy, t_type or None, align)."""
    tts = [l[5] for l in lines if l[5] is not None]
    if tts and len(tts) == len(lines):  # never show an empty card: appear just before typing starts
        t0 = max(t0, min(tts) - 0.2)
    if sfx:
        v.cue(t0, sfx)
    for (text, fnt, size, color, dy, tt, align) in lines:
        if tt is not None:
            n = len(text.replace(' ', ''))
            dur = min(0.9, 0.045 * len(text))
            for k in range(n):
                if k % 2 == 0:
                    v.cue(tt + dur * k / max(1, n), 'tick', 0.9)

    def fn(c, lt, gt):
        s = back_out(lt / 0.3)
        c.save()
        c.translate(x, y)
        c.rotate(rot)
        c.scale(s, s)
        rect = skia.Rect.MakeXYWH(-w / 2, -h / 2, w, h)
        c.drawRect(rect.makeOffset(10, 12), paint(INK, alpha=0.9))
        c.drawRect(rect, paint(bg))
        c.drawRect(rect, paint(INK, stroke=4))
        for (text, fnt, size, color, dy, tt, align) in lines:
            f = font(fnt, size)
            shown = text
            if tt is not None:
                dur = min(0.9, 0.045 * len(text))
                k = int(len(text) * clamp((gt - tt) / dur))
                if gt < tt:
                    continue
                shown = text[:k]
            ax = {'center': 0, 'left': -w / 2 + 44, 'right': w / 2 - 44}[align]
            draw_text(c, shown, ax, dy, f, color, align=align)
        c.restore()
    v.add(t0, t1, fn, z)


def hero(v, t0, t1, text, x, y, size=260, color=RED, rot=-3, fnt='anton', sfx='impact', outline=True, z=8):
    """Big hero number that slams in."""
    if sfx:
        v.cue(t0, sfx)
    f = font(fnt, size)

    def fn(c, lt, gt):
        k = clamp(lt / 0.22)
        s = 1.6 - 0.6 * ease_out(k) + 0.06 * math.sin(clamp(lt / 0.5) * math.pi) * (1 - clamp(lt / 0.5))
        a = clamp(lt / 0.08)
        c.save()
        c.translate(x, y)
        c.rotate(rot)
        c.scale(s, s)
        tw = f.measureText(text)
        m = f.getMetrics()
        th = -m.fAscent * 0.78
        # ink drop shadow
        off = max(4, size * 0.036)
        ink = (color == INK)
        c.drawString(text, -tw / 2 + off, th / 2 + off * 1.1, f, paint(INK, alpha=(0.22 if ink else 0.9) * a))
        if outline and not ink:
            c.drawString(text, -tw / 2, th / 2, f, paint(INK, stroke=max(4, size * 0.038)))
        c.drawString(text, -tw / 2, th / 2, f, paint(color, alpha=a))
        c.restore()
    v.add(t0, t1, fn, z)


def marker_text(v, t0, t1, text, x, y, size=64, color=INK, rot=-3, align='center', sfx='tick', z=6, type_on=True):
    f = font('marker', size)
    dur = min(1.0, 0.05 * len(text)) if type_on else 0
    if sfx and type_on:
        n = len(text.replace(' ', ''))
        for k in range(0, n, 2):
            v.cue(t0 + dur * k / max(1, n), 'tick', 0.8)
    elif sfx:
        v.cue(t0, sfx)

    def fn(c, lt, gt):
        k = len(text) if not type_on else int(len(text) * clamp(lt / max(dur, 1e-3)))
        c.save()
        c.translate(x, y)
        c.rotate(rot)
        draw_text(c, text[:k], 0, 0, f, color, align=align)
        c.restore()
    v.add(t0, t1, fn, z)


def line(v, t0, t1, pts, color=INK, width=9, draw=0.6, seed=0, arrow=False, sfx=None, dashed=False,
         z=3, wobble=2.0, alpha=1.0):
    """Hand-drawn polyline that draws itself on. arrow=True adds a head (whoosh)."""
    wp = wobble_points(pts, seed=seed, amp=wobble) if wobble else [list(p) for p in pts]
    path = path_from(wp)
    if sfx is None:
        sfx = 'whoosh' if arrow else 'draw'
    if sfx:
        v.cue(t0, sfx)
    p = paint(color, stroke=width, alpha=alpha)
    if dashed:
        p.setPathEffect(skia.DashPathEffect.Make([26, 18], 0))

    def fn(c, lt, gt):
        frac = ease_in_out(lt / draw) if draw > 0 else 1
        tp = trimmed(path, frac)
        if tp is None:
            return
        c.drawPath(tp, p)
        if arrow and frac > 0.02:
            (px, py), (tx, ty) = end_tangent(path, frac)
            ang = math.atan2(ty, tx)
            L = width * 4.2
            hp = skia.Path()
            hp.moveTo(px - L * math.cos(ang - 0.5), py - L * math.sin(ang - 0.5))
            hp.lineTo(px, py)
            hp.lineTo(px - L * math.cos(ang + 0.5), py - L * math.sin(ang + 0.5))
            c.drawPath(hp, paint(color, stroke=width))
    v.add(t0, t1, fn, z)
    return wp


def panel(v, t0, t1, rect, color, z=-5, slide='down', sfx=None):
    if sfx:
        v.cue(t0, sfx)
    x, y, w, h = rect

    def fn(c, lt, gt):
        k = ease_out(lt / 0.35)
        if slide == 'down':
            r = skia.Rect.MakeXYWH(x, y, w, h * k)
        elif slide == 'up':
            r = skia.Rect.MakeXYWH(x, y + h * (1 - k), w, h * k)
        else:
            r = skia.Rect.MakeXYWH(x, y, w * k, h)
        c.drawRect(r, paint(color, alpha=0.78))
    v.add(t0, t1, fn, z)


def stick(v, t0, t1, x, y, s=1.0, head=None, seed=0, z=4, sfx='pop', arms='down'):
    """Stick figure: head center at (x, y)."""
    if sfx:
        v.cue(t0, sfx)

    def fn(c, lt, gt):
        k = back_out(lt / 0.3)
        c.save()
        c.translate(x, y)
        c.scale(s * k, s * k)
        r = 42
        circ = [(r * math.cos(a), r * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 40)]
        cp = path_from(wobble_points(circ, seed=seed, amp=1.2, seg=10), close=True)
        if head is not None:
            c.drawPath(cp, paint(head))
        c.drawPath(cp, paint(INK, stroke=7))
        ip = paint(INK, stroke=8)
        c.drawLine(0, r, 2, r + 150, ip)
        if arms == 'down':
            c.drawLine(1, r + 50, -60, r + 105, ip)
            c.drawLine(1, r + 50, 62, r + 105, ip)
        elif arms == 'up':
            c.drawLine(1, r + 50, -64, r - 10, ip)
            c.drawLine(1, r + 50, 64, r - 10, ip)
        elif arms == 'shrug':
            c.drawLine(1, r + 50, -55, r + 30, ip)
            c.drawLine(-55, r + 30, -70, r - 5, ip)
            c.drawLine(1, r + 50, 55, r + 30, ip)
            c.drawLine(55, r + 30, 70, r - 5, ip)
        c.drawLine(2, r + 150, -48, r + 255, ip)
        c.drawLine(2, r + 150, 52, r + 255, ip)
        c.restore()
    v.add(t0, t1, fn, z)


def axes(v, t0, t1, x, y, w, h, z=2, sfx='draw'):
    line(v, t0, t1, [(x, y), (x, y + h), (x + w, y + h)], width=7, draw=0.5, seed=3, sfx=sfx, z=z)


def bracket(v, t0, t1, x, y0, y1, color=GREEN, width=7, z=6, sfx='draw'):
    line(v, t0, t1, [(x - 18, y0), (x + 18, y0)], color=color, width=width, draw=0.15, seed=11, sfx=sfx, z=z, wobble=0)
    line(v, t0 + 0.1, t1, [(x, y0), (x, y1)], color=color, width=width, draw=0.25, seed=12, sfx=None, z=z, wobble=0)
    line(v, t0 + 0.3, t1, [(x - 18, y1), (x + 18, y1)], color=color, width=width, draw=0.15, seed=13, sfx=None, z=z, wobble=0)


def stamp(v, t0, t1, text, x, y, color=RED, size=96, rot=-12, z=9):
    v.cue(t0, 'impact', 0.8)
    f = font('anton', size)

    def fn(c, lt, gt):
        k = clamp(lt / 0.18)
        s = 2.0 - ease_out(k)
        a = clamp(lt / 0.1)
        c.save()
        c.translate(x, y)
        c.rotate(rot)
        c.scale(s, s)
        tw = f.measureText(text)
        th = -f.getMetrics().fAscent * 0.78
        r = skia.Rect.MakeXYWH(-tw / 2 - 30, -th / 2 - 22, tw + 60, th + 44)
        c.drawRRect(skia.RRect.MakeRectXY(r, 14, 14), paint(color, stroke=10, alpha=a))
        draw_text(c, text, 0, th / 2, f, color, alpha=a)
        c.restore()
    v.add(t0, t1, fn, z)


def check(v, t0, t1, x, y, s=1.0, color=GREEN, z=7):
    line(v, t0, t1, [(x - 40 * s, y), (x - 8 * s, y + 34 * s), (x + 52 * s, y - 40 * s)], color=color,
         width=14, draw=0.3, sfx='pop', z=z, wobble=0)


def cross(v, t0, t1, x, y, s=1.0, color=RED, z=7):
    line(v, t0, t1, [(x - 45 * s, y - 45 * s), (x + 45 * s, y + 45 * s)], color=color, width=14, draw=0.18, sfx='impact', z=z, wobble=0)
    line(v, t0 + 0.12, t1, [(x + 45 * s, y - 45 * s), (x - 45 * s, y + 45 * s)], color=color, width=14, draw=0.18, sfx=None, z=z, wobble=0)


def custom(v, t0, t1, fn, z=3, sfx=None):
    if sfx:
        v.cue(t0, sfx)
    v.add(t0, t1, fn, z)


# ------------------------------------------------------------------ end card
def end_card(v, t0):
    """Logo card, FREE XTRADES SERVER, LINK IN DESCRIPTION, tiny NOT FINANCIAL ADVICE.
    Everything sits above y=1440 (bottom 25% is covered by the Shorts UI)."""
    t1 = v.dur + 1
    v.timer_end = t0
    v.cut(t0)
    lg = logo_image('white')

    def card_fn(c, lt, gt):
        k = back_out(lt / 0.4)
        c.save()
        c.translate(540, 520)
        c.rotate(-3)
        c.scale(k, k)
        r = skia.Rect.MakeXYWH(-250, -190, 500, 380)
        c.drawRRect(skia.RRect.MakeRectXY(r.makeOffset(12, 14), 38, 38), paint(INK, alpha=0.35))
        c.drawRRect(skia.RRect.MakeRectXY(r, 38, 38), paint(NAVY))
        h = 170
        wl = lg.width() * h / lg.height()
        c.drawImageRect(lg, skia.Rect.MakeXYWH(-wl / 2, -150, wl, h), skia.SamplingOptions(skia.FilterMode.kLinear))
        draw_text(c, 'Xtrades', 0, 120, font('inter', 92), PAPER)
        c.restore()
    v.add(t0, t1, card_fn, 10)

    t2 = t0 + 0.35
    v.cue(t2, 'impact', 0.9)
    f1 = font('anton', 112)

    def headline(c, lt, gt):
        k = back_out(lt / 0.3)
        c.save()
        c.translate(540, 905)
        c.scale(k, k)
        # line 1: FREE  (yellow highlight)  line 2: XTRADES SERVER
        tw = f1.measureText('FREE')
        r = skia.Rect.MakeXYWH(-tw / 2 - 18, -100, tw + 36, 118)
        c.drawRect(r, paint(YELLOW))
        draw_text(c, 'FREE', 0, 0, f1, INK)
        draw_text(c, 'XTRADES SERVER', 0, 136, f1, INK)
        c.restore()
    v.add(t2, t1, headline, 11)

    t3 = t0 + 0.8
    marker_text(v, t3, t1, 'LINK IN DESCRIPTION', 560, 1180, size=62, rot=-2, z=11)
    line(v, t3 + 0.5, t1, [(540, 1222), (552, 1290), (540, 1356)], width=8, draw=0.35, arrow=True, z=11, seed=5)

    def nfa(c, lt, gt):
        draw_text(c, 'NOT FINANCIAL ADVICE', 540, 1420, font('inter', 24), GREY, alpha=clamp(lt / 0.3))
    v.add(t0 + 1.0, t1, nfa, 11)


# ------------------------------------------------------------------ audio
SR = 48000


def _env(n, a, d):
    t = np.arange(n) / SR
    e = np.minimum(1, t / max(a, 1e-4)) * np.exp(-t / d)
    return e


def _bp(x, lo, hi):
    from scipy.signal import butter, sosfilt
    sos = butter(4, [lo, hi], btype='band', fs=SR, output='sos')
    return sosfilt(sos, x)


def synth(kind, rng):
    if kind == 'thump':  # soft paper/body hit, centred ~180-600 Hz
        n = int(0.28 * SR)
        t = np.arange(n) / SR
        f = 210 * np.exp(-t * 9) + 120
        body = np.sin(2 * np.pi * np.cumsum(f) / SR) * _env(n, 0.002, 0.07)
        body += 0.5 * np.sin(2 * np.pi * np.cumsum(f * 2.02) / SR) * _env(n, 0.002, 0.05)
        click = _bp(rng.normal(0, 1, n), 700, 3500) * _env(n, 0.0005, 0.012) * 0.6
        return body + click
    if kind == 'pop':  # label appearing
        n = int(0.12 * SR)
        t = np.arange(n) / SR
        f = 520 + 900 * np.exp(-t * 40)
        s = np.sin(2 * np.pi * np.cumsum(f) / SR) * _env(n, 0.001, 0.035)
        s += _bp(rng.normal(0, 1, n), 1500, 4500) * _env(n, 0.0005, 0.008) * 0.35
        return s
    if kind == 'tick':  # typewriter tick
        n = int(0.035 * SR)
        s = _bp(rng.normal(0, 1, n), 2200, 4800) * _env(n, 0.0003, 0.006)
        s += 0.4 * np.sin(2 * np.pi * 1800 * np.arange(n) / SR) * _env(n, 0.0003, 0.004)
        return s
    if kind == 'impact':  # hero number slam: punchy mid body + crack
        n = int(0.45 * SR)
        t = np.arange(n) / SR
        f = 260 * np.exp(-t * 7) + 150
        body = np.sin(2 * np.pi * np.cumsum(f) / SR) * _env(n, 0.001, 0.11)
        body += 0.6 * np.sin(2 * np.pi * np.cumsum(f * 2.5) / SR) * _env(n, 0.001, 0.06)
        crack = _bp(rng.normal(0, 1, n), 400, 5000) * _env(n, 0.0005, 0.05)
        return body * 0.9 + crack * 0.8
    if kind == 'whoosh':  # arrow
        n = int(0.42 * SR)
        x = rng.normal(0, 1, n)
        out = np.zeros(n)
        segs = 12
        for i in range(segs):
            a, b = i * n // segs, (i + 1) * n // segs
            fc = 500 + 3000 * (i / segs)
            out[a:b] = _bp(x, fc * 0.7, min(fc * 1.4, 9000))[a:b]
        t = np.arange(n) / n
        return out * np.sin(np.pi * t) ** 1.5
    if kind == 'draw':  # pen stroke scratch for lines/charts
        n = int(0.30 * SR)
        x = _bp(rng.normal(0, 1, n), 1800, 5000)
        t = np.arange(n) / n
        return x * (0.6 + 0.4 * np.sin(t * 40)) * np.sin(np.pi * t) * 0.5
    raise ValueError(kind)


def build_sfx_track(cues, dur, seed=0):
    rng = np.random.default_rng(seed)
    out = np.zeros(int((dur + 1) * SR))
    level = {'thump': 1.0, 'pop': 0.55, 'tick': 0.22, 'impact': 1.0, 'whoosh': 0.6, 'draw': 0.35}
    for (t, kind, g) in cues:
        s = synth(kind, rng) * level[kind] * g
        i = int(t * SR)
        if i >= len(out):
            continue
        j = min(len(out), i + len(s))
        out[i:j] += s[:j - i]
    # keep the energy out of the sub-bass: 150 Hz high-pass
    from scipy.signal import butter, sosfilt
    out = sosfilt(butter(2, 150, btype='high', fs=SR, output='sos'), out)
    return out[:int(dur * SR)]


def lufs(path):
    r = subprocess.run(['ffmpeg', '-hide_banner', '-i', path, '-af', 'ebur128=framelog=quiet', '-f', 'null', '-'],
                       capture_output=True, text=True).stderr
    import re
    return float(re.findall(r'I:\s+(-?[\d.]+) LUFS', r)[-1])


def write_wav(path, x):
    from scipy.io import wavfile
    wavfile.write(path, SR, np.asarray(x, np.float32))
