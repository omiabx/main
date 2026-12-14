"""Timeline engine for the full video: VO blocks, original-audio clip blocks, graphic shots."""
import sys, json, math, re, subprocess, difflib, io
import numpy as np, cv2
from PIL import Image, ImageDraw
sys.path.insert(0, '/tmp/claude-0/s/071514733516/scratchpad/tools')
import kit as K
import sfx as S
from portraits import portrait

ROOT = K.ROOT
FT = f'{ROOT}/footage'
S3 = f'{ROOT}/s3'
W, H, FPS, SR = K.W, K.H, K.FPS, S.SR
NAVY = None
PAPER = None


def bgs():
    global NAVY, PAPER
    if NAVY is None:
        NAVY = K.navy_bg()
        PAPER = K.paper_bg()


# ================================================================== audio
def load_audio(path, t0=None, dur=None, fade=0.012):
    cmd = ['ffmpeg', '-v', 'error']
    if t0 is not None:
        cmd += ['-ss', f'{t0:.3f}']
    cmd += ['-i', path]
    if dur is not None:
        cmd += ['-t', f'{dur:.3f}']
    cmd += ['-ac', '1', '-ar', str(SR), '-f', 'f32le', '-']
    a = np.frombuffer(subprocess.run(cmd, capture_output=True).stdout, np.float32).copy()
    f = int(fade * SR)
    if len(a) > 2 * f and f > 0:
        a[:f] *= np.linspace(0, 1, f)
        a[-f:] *= np.linspace(1, 0, f)
    return a


def speech_rms(a):
    fr = int(0.05 * SR)
    n = len(a) // fr
    if n == 0:
        return 1e-3
    r = np.sqrt((a[:n * fr].reshape(n, fr) ** 2).mean(1) + 1e-12)
    th = r.max() * 10 ** (-30 / 20)
    return float(np.sqrt((r[r > th] ** 2).mean()))


VO = {}
WORDS = {}
VO_RMS = None


def load_vo(names):
    global VO_RMS
    for n in names:
        VO[n] = load_audio(f'{S3}/{n}.mp3', fade=0)
        WORDS[n] = json.load(open(f'{S3}/{n}_words.json'))
    ref = load_audio(f'{S3}/vo_open.mp3', fade=0)
    VO_RMS = speech_rms(ref)


def norm_tok(w):
    w = w.lower().replace("'", '')
    return re.sub(r'[^a-z0-9]', '', w)


def tokens(s):
    return [t for t in (norm_tok(x) for x in re.split(r'[\s\-]+', s)) if t]


def find(n, phrase, after=-1.0, before=1e9):
    ws = WORDS[n]
    toks = [norm_tok(w) for w, a, b in ws]
    idx = [i for i, (w, a, b) in enumerate(ws) if after - 0.05 <= a <= before and toks[i]]
    pt = tokens(phrase)
    best, bi = -1, None
    seq = [toks[i] for i in idx]
    k = len(pt)
    target = ' '.join(pt)
    for j in range(len(seq)):
        # allow windows of k-1..k+1 tokens
        for kk in (k, k - 1, k + 1):
            if kk < 1 or j + kk > len(seq):
                continue
            cand = ' '.join(seq[j:j + kk])
            r = difflib.SequenceMatcher(None, cand, target).ratio()
            if r > best + 1e-9:
                best, bi = r, (j, kk)
        if best > 0.995:
            break
    if bi is None or best < 0.6:
        raise ValueError(f'phrase not found in {n}: {phrase!r} (best {best:.2f})')
    j, kk = bi
    i0, i1 = idx[j], idx[j + kk - 1]
    return ws[i0][1], ws[i1][2], best


# ================================================================== video helpers
def read_frames(path, t0, dur, speed=1.0):
    probe = subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v', '-show_entries',
                            'stream=width,height,sample_aspect_ratio', '-of', 'csv=p=0', path],
                           capture_output=True, text=True).stdout.strip().split(',')
    sw, sh = int(probe[0]), int(probe[1])
    sar = probe[2] if len(probe) > 2 else '1:1'
    try:
        a, b = sar.split(':')
        sarf = float(a) / float(b)
    except Exception:
        sarf = 1.0
    ow = int(round(sw * sarf / 2) * 2) if abs(sarf - 1) > 0.01 else sw
    vf = f'scale={ow}:{sh},setsar=1,'
    if speed != 1.0:
        vf += f'setpts=PTS/{speed},'
    vf += f'fps={FPS}'
    n = int(round(dur * FPS))
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-ss', f'{t0:.3f}', '-i', path, '-t', f'{dur * speed + 0.3:.3f}',
                          '-vf', vf, '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], stdout=subprocess.PIPE)
    last = None
    for i in range(n):
        buf = p.stdout.read(ow * sh * 3)
        if len(buf) == ow * sh * 3:
            last = np.frombuffer(buf, np.uint8).reshape(sh, ow, 3)
        yield last
    p.stdout.close()
    p.kill()
    p.wait()


def src_frame(ep, t):
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-ss', f'{t:.3f}', '-i', f'{FT}/{ep}.mp4', '-frames:v', '1',
                          '-vf', 'scale=trunc(iw*sar/2)*2:ih,setsar=1', '-f', 'image2pipe', '-vcodec', 'png', '-'],
                         capture_output=True).stdout
    return Image.open(io.BytesIO(raw)).convert('RGB')


def fit169(fr, z=1.0, cy=None, cx=None):
    sh, sw = fr.shape[:2]
    cw = sw if sw * 9 / 16 <= sh else sh * 16 / 9
    ch = cw * 9 / 16
    cx = sw / 2 if cx is None else cx
    cy = sh / 2 if cy is None else cy
    cy = min(max(cy, ch / 2 / z), sh - ch / 2 / z)
    cx = min(max(cx, cw / 2 / z), sw - cw / 2 / z)
    s = W / cw * z
    M = np.float32([[s, 0, W / 2 - s * cx], [0, s, H / 2 - s * cy]])
    return cv2.warpAffine(fr, M, (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT).astype(np.float32)


def flash(c, t, d=0.22, k=0.85):
    if t < d:
        return c + (255 - c) * (1 - t / d) * k
    return c


def shake(c, t, t_on, amp=10):
    if t_on <= t < t_on + 0.18:
        k = 1 - (t - t_on) / 0.18
        return K.camera(c, dx=math.sin(t * 90) * amp * k, dy=math.cos(t * 77) * amp * k)
    return c


def pop_scale(t, t_on, d=0.3):
    if t < t_on:
        return 0.0, 0.0
    x = (t - t_on) / d
    return K.ease_out_back(x), K.clamp(x * 3)


def stamp_anim(t, t_on):
    if t < t_on:
        return 0, 0
    x = K.clamp((t - t_on) / 0.12)
    return 1.9 - 0.9 * K.ease_in(x) ** 0.6, K.clamp(x * 2)


_tag_cache = {}


def draw_tag(c, text, t, t0=0.25):
    if text not in _tag_cache:
        _tag_cache[text] = K.to_sprite(K.tag(text))
    tg = _tag_cache[text]
    kk = K.ease_out((t - t0) / 0.35)
    th, tw = tg.shape[:2]
    K.place(c, tg, 40 + tw / 2 - (1 - kk) * 60, 1040 - th / 2, alpha=kk)


def text_sprite(text, fontname, size, color=K.INK, shadow=False, maxw=None):
    f = K.font(fontname, size)
    tmp = ImageDraw.Draw(Image.new('RGBA', (1, 1)))
    lines = text.split('\n')
    widths = [tmp.textlength(l, font=f) for l in lines]
    lh = int(size * 1.18)
    im = Image.new('RGBA', (int(max(widths)) + 16, lh * len(lines) + int(size * 0.35)), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    for i, l in enumerate(lines):
        d.text((8, i * lh), l, font=f, fill=tuple(color) + (255,))
    if shadow:
        im = K.shadowed(im, blur=6, off=(3, 5), opacity=0.35, pad=14)
    return K.to_sprite(im)


def marker_circle(c, cx, cy, rx, ry, prog, color=(214, 40, 48), width=9, rot=-8):
    if prog <= 0:
        return
    end = 380 * K.clamp(prog)
    pts = []
    for a in np.linspace(0, end, 90):
        r = math.radians(a + rot)
        wob = 1 + 0.035 * math.sin(a * 0.05)
        pts.append((cx + rx * wob * math.cos(r), cy + ry * wob * math.sin(r)))
    pts = np.array(pts, np.int32).reshape(-1, 1, 2)
    cv2.polylines(c, [pts], False, color, width, cv2.LINE_AA)


def marker_arrow(c, p0, p1, prog, color=(214, 40, 48), width=9):
    if prog <= 0:
        return
    x = p0[0] + (p1[0] - p0[0]) * K.clamp(prog)
    y = p0[1] + (p1[1] - p0[1]) * K.clamp(prog)
    cv2.line(c, (int(p0[0]), int(p0[1])), (int(x), int(y)), color, width, cv2.LINE_AA)
    if prog >= 1:
        ang = math.atan2(p1[1] - p0[1], p1[0] - p0[0])
        for s in (2.6, -2.6):
            q = (int(p1[0] - 34 * math.cos(ang + s * 0.18)), int(p1[1] - 34 * math.sin(ang + s * 0.18)))
            cv2.line(c, (int(p1[0]), int(p1[1])), q, color, width, cv2.LINE_AA)


def dashed_line(c, p0, p1, prog, width=7, color=K.INK, dash=22):
    if prog <= 0:
        return
    L = math.hypot(p1[0] - p0[0], p1[1] - p0[1])
    n = int(L * K.clamp(prog) / dash)
    for i in range(0, n, 2):
        a = i * dash / L
        b = min((i + 1) * dash / L, K.clamp(prog))
        q0 = (int(p0[0] + (p1[0] - p0[0]) * a), int(p0[1] + (p1[1] - p0[1]) * a))
        q1 = (int(p0[0] + (p1[0] - p0[0]) * b), int(p0[1] + (p1[1] - p0[1]) * b))
        cv2.line(c, q0, q1, color, width, cv2.LINE_AA)


# ================================================================== anchors
class A:
    """Anchor: a VO phrase (start time of phrase, or end with end=True) plus delta."""
    def __init__(self, phrase, d=0.0, end=False, n=None):
        self.phrase, self.d, self.end, self.n = phrase, d, end, n


# ================================================================== shots
class Shot:
    cut = 'whoosh'
    kind = 'gfx'

    def setup(self, dur, R):
        self.dur = dur
        self.sfx = []

    def frame(self, t):
        raise NotImplementedError


class Footage(Shot):
    kind = 'footage'

    def __init__(self, ep, t0=None, z=(1.0, 1.05), cy=None, cx=None, tag=None, speed=1.0, bw=False, cut='shutter', fl=False, fade_out=0, end_at=None, sfx=()):
        self.ep, self.t0, self.z, self.cy, self.cx, self.tagtxt = ep, t0, z, cy, cx, tag
        self.end_at, self.esfx = end_at, sfx
        self.speed, self.bw, self.cut, self.fl, self.fade_out = speed, bw, cut, fl, fade_out

    def setup(self, dur, R):
        super().setup(dur, R)
        if self.end_at is not None:
            self.t0 = self.end_at - dur * self.speed
        self.it = None
        self.last = None
        for a, arr in self.esfx:
            self.sfx.append((R(a), arr))
        if self.tagtxt:
            self.sfx.append((0.25, S.tick()))

    def frame(self, t):
        if self.it is None:
            self.it = read_frames(f'{FT}/{self.ep}.mp4', self.t0, self.dur + 0.05, self.speed)
        fr = next(self.it, None)
        self.last = fr if fr is not None else self.last
        if self.last is None:
            return np.zeros((H, W, 3), np.float32)
        p = t / max(self.dur, 1e-3)
        c = fit169(self.last, self.z[0] + (self.z[1] - self.z[0]) * p, cy=self.cy, cx=self.cx)
        if self.bw:
            g = c.mean(2, keepdims=True)
            c = np.repeat(g, 3, 2) * 0.95 + 8
        if self.tagtxt:
            draw_tag(c, self.tagtxt, t)
        if self.fl:
            c = flash(c, t)
        if self.fade_out and t > self.dur - self.fade_out:
            c = c * max(0.0, (self.dur - t) / self.fade_out)
        return c


class Still43(Shot):
    """A 4:3 (or 16:9) evidence frame pinned on navy, with red marker circles timed to anchors."""

    def __init__(self, ep, t, marks=(), arrows=(), label=None, z=(1.0, 1.04), cut='whoosh', scale=1.0, focus=None):
        self.ep, self.t, self.marks, self.arrows, self.label, self.z, self.cut = ep, t, marks, arrows, label, z, cut
        self.scale, self.focus = scale, focus

    def setup(self, dur, R):
        super().setup(dur, R)
        bgs()
        im = src_frame(self.ep, self.t)
        w, h = im.size
        dh = 880 * self.scale
        dw = dh * w / h
        if dw > 1700:
            dw = 1700
            dh = dw * h / w
        self.k = dw / w
        self.x0, self.y0 = 960 - dw / 2, 540 - dh / 2
        card = Image.new('RGBA', (int(dw) + 28, int(dh) + 28), K.CREAM + (255,))
        card.paste(im.resize((int(dw), int(dh)), Image.LANCZOS), (14, 14))
        self.spr = K.to_sprite(K.shadowed(card, blur=14, off=(8, 12), opacity=0.5, pad=40))
        self.m = [(R(a), x, y, rx, ry) for a, x, y, rx, ry in self.marks]
        self.ar = [(R(a), p0, p1) for a, p0, p1 in self.arrows]
        for tm, *_ in self.m:
            self.sfx.append((tm, S.tick(-20)))
        self.lab = text_sprite(self.label, 'marker', 54, K.RED) if self.label else None
        self.lab_t = R(self.label_at) if hasattr(self, 'label_at') else 0.4

    def frame(self, t):
        c = NAVY.copy()
        K.place(c, self.spr, 960, 540)
        for tm, x, y, rx, ry in self.m:
            marker_circle(c, self.x0 + x * self.k, self.y0 + y * self.k, rx * self.k, ry * self.k, (t - tm) / 0.35)
        for tm, p0, p1 in self.ar:
            marker_arrow(c, (self.x0 + p0[0] * self.k, self.y0 + p0[1] * self.k),
                         (self.x0 + p1[0] * self.k, self.y0 + p1[1] * self.k), (t - tm) / 0.3)
        if self.lab is not None and t > self.lab_t:
            K.place(c, self.lab, 960, 1010, rot=-1, alpha=K.clamp((t - self.lab_t) / 0.2))
        z = self.z[0] + (self.z[1] - self.z[0]) * t / max(self.dur, 1e-3)
        c = K.camera(c, z=z)
        return flash(c, t) if self.cut == 'flash' else c


class Polaroid(Shot):
    """Polaroid on navy, pushes into the photo at the end (next shot: Footage starting at the same frame)."""

    def __init__(self, ep, t=None, caption='', push=0.65, cy=None, cut='whoosh'):
        self.ep, self.t, self.caption, self.push, self.cy, self.cut = ep, t, caption, push, cy, cut

    def setup(self, dur, R):
        super().setup(dur, R)
        bgs()
        if self.t is None:
            self.t = self.next_shot.t0
            self.cy = self.next_shot.cy if self.cy is None else self.cy
        im = src_frame(self.ep, self.t + 0.5 / FPS)
        w, h = im.size
        nz, ncx = 1.0, None
        nxt = getattr(self, 'next_shot', None)
        if isinstance(nxt, Footage):
            nz, ncx = nxt.z[0], nxt.cx
        cw = w if w * 9 / 16 <= h else h * 16 / 9
        cw /= nz
        ch = cw * 9 / 16
        cy = h / 2 if self.cy is None else self.cy
        cy = min(max(cy, ch / 2), h - ch / 2)
        cx = w / 2 if ncx is None else ncx
        cx = min(max(cx, cw / 2), w - cw / 2)
        photo = im.crop((round(cx - cw / 2), round(cy - ch / 2), round(cx + cw / 2), round(cy + ch / 2)))
        card, self.photo_c, self.card_c, self.pw = K.polaroid(photo, self.caption)
        self.spr = K.to_sprite(card)
        self.sfx += [(0.4, S.pop(-17))]
        if self.push:
            self.sfx.append((dur - self.push - 0.05, S.whoosh(self.push + 0.15, -16, f0=250, f1=4000, rise=0.8)))

    def frame(self, t):
        rot0 = -2.8
        k = K.ease_out(t / 0.55)
        s = 0.5 * (1.10 - 0.10 * k)
        rot = rot0 - 3.0 * (1 - k)
        p0 = self.dur - self.push if self.push else 1e9
        s *= 1 + 0.035 * K.clamp(t / max(p0, 0.1))
        anchor = self.card_c
        if t >= p0:
            x = K.ease_io((t - p0) / (self.push - 1 / FPS))
            s_a, s_b = 0.5 * 1.035, W / self.pw
            s = s_a * (s_b / s_a) ** x
            rot = rot0 * (1 - x)
            anchor = (self.card_c[0] + (self.photo_c[0] - self.card_c[0]) * x,
                      self.card_c[1] + (self.photo_c[1] - self.card_c[1]) * x)
        al = K.clamp(t / 0.25)
        spr = self.spr if al >= 1 else self.spr * al
        return K.polaroid_frame(NAVY, spr, anchor, (W / 2, H / 2), s, rot)


BOXCACHE = {}


def box_sprite(key, name, species, color, unknown=False):
    k = (key, name, species, color, unknown)
    if k not in BOXCACHE:
        p = None if unknown else portrait(key)
        BOXCACHE[k] = K.to_sprite(K.tree_box(p, name, species, color, unknown=unknown))
    return BOXCACHE[k]


class Tree(Shot):
    """Family-tree diagram on paper.
    boxes: dict(id, key, name, species, color, x, y, at, s=1.0, unknown=False)
    lines: (p0, p1, at, dashed)
    stamps: (text, x, y, at, rot, size, sub)
    notes: (text, x, y, at, rot, size, color)"""

    def __init__(self, boxes=(), lines=(), stamps=(), notes=(), header=None, z=(1.0, 1.03), cut='whoosh', slots=()):
        self.boxes, self.lines, self.stamps, self.notes, self.header, self.z, self.cut = boxes, lines, stamps, notes, header, z, cut
        self.slots = slots

    def setup(self, dur, R):
        super().setup(dur, R)
        bgs()
        self.B = []
        for b in self.boxes:
            spr = box_sprite(b['key'], b['name'], b['species'], b['color'], b.get('unknown', False))
            tb = R(b['at'])
            self.B.append((spr, b['x'], b['y'], tb, b.get('s', 1.0)))
            if tb > 0.05:
                self.sfx.append((tb, S.pop(-17)))
        self.L = [(p0, p1, R(at), dashed) for p0, p1, at, dashed in self.lines]
        self.ST = []
        for text, x, y, at, rot, size, sub in self.stamps:
            ts = R(at)
            self.ST.append((K.to_sprite(K.stamp(text, size=size, sub=sub)), x, y, ts, rot))
            self.sfx.append((ts + 0.08, S.stamp(-11)))
        self.N = []
        for text, x, y, at, rot, size, color in self.notes:
            tn = R(at)
            self.N.append((text_sprite(text, 'marker', size, color), x, y, tn, rot))
            self.sfx.append((tn, S.tick(-20)))
        self.SL = [(K.to_sprite(K.empty_slot()), x, y, R(a0), R(a1)) for x, y, a0, a1 in self.slots]

    def frame(self, t):
        c = PAPER.copy()
        if self.header:
            n = int(max(0, t - 0.1) * 30)
            if n > 0:
                im = Image.new('RGBA', (1300, 60), (0, 0, 0, 0))
                ImageDraw.Draw(im).text((0, 0), self.header[:n], font=K.font('type', 46), fill=K.INK + (255,))
                K.place(c, K.to_sprite(im), 70 + 650, 1020)
        for p0, p1, tl, dashed in self.L:
            prog = (t - tl) / 0.35
            if dashed:
                dashed_line(c, p0, p1, prog)
            else:
                K.ink_line(c, p0, p1, prog, width=8)
        for spr, x, y, a0, a1 in self.SL:
            if a0 <= t < a1:
                K.place(c, spr, x, y, s=1.1, alpha=K.clamp((t - a0) / 0.3))
        for spr, x, y, tb, s in self.B:
            sc, al = pop_scale(t, tb)
            if al > 0:
                K.place(c, spr, x, y, s=1.1 * s * sc, alpha=al)
        for spr, x, y, tn, rot in self.N:
            if t >= tn:
                K.place(c, spr, x, y, rot=rot, alpha=K.clamp((t - tn) / 0.2))
        for spr, x, y, ts, rot in self.ST:
            sc, al = stamp_anim(t, ts)
            if al:
                K.place(c, spr, x, y, s=sc * 0.9, rot=rot, alpha=al)
            c = shake(c, t, ts + 0.12)
        c = K.camera(c, z=self.z[0] + (self.z[1] - self.z[0]) * t / max(self.dur, 1e-3))
        return flash(c, t) if self.cut == 'flash' else c


class Card(Shot):
    """Index card on navy.
    items: (mode, text, x, y, size, a0, a1, font, color)  mode: 'type' (typed a0..a1) or 'fade' (appears at a0)
    redact: (x, y, w, h, at)   stamps: (text, x, y, at, rot, size, sub)  (card-local x,y for items; screen x,y for stamps)"""

    def __init__(self, items=(), title=None, stamps=(), redact=(), unredact=None, rot=1.2, cw=1400, ch=640, cut='flash', ruled=True, z=(1.0, 1.025)):
        self.items, self.title, self.stamps, self.redact, self.unredact = items, title, stamps, redact, unredact
        self.rot, self.cw, self.ch, self.cut, self.ruled, self.z = rot, cw, ch, cut, ruled, z

    def setup(self, dur, R):
        super().setup(dur, R)
        bgs()
        self.base = K.index_card(self.cw, self.ch, ruled=self.ruled)
        if self.title:
            ImageDraw.Draw(self.base).text((70, 52), self.title, font=K.font('type', 46), fill=(150, 40, 45))
        self.I = []
        for mode, text, x, y, size, a0, a1, fontn, color in self.items:
            t0 = R(a0)
            t1 = R(a1) if a1 is not None else t0 + max(0.3, len(text) / 24)
            self.I.append((mode, text, x, y, size, t0, t1, fontn, color))
            if mode == 'type':
                nc = len(text)
                for i, ch in enumerate(text):
                    if ch.strip():
                        self.sfx.append((t0 + (t1 - t0) * i / max(nc, 1), S.key()))
        self.RD = [(x, y, w, h, R(a)) for x, y, w, h, a in self.redact]
        self.unred_t = R(self.unredact) if self.unredact is not None else None
        self.ST = []
        for text, x, y, at, rot, size, sub in self.stamps:
            ts = R(at)
            self.ST.append((K.to_sprite(K.stamp(text, size=size, sub=sub)), x, y, ts, rot))
            self.sfx.append((ts + 0.08, S.stamp(-11)))
        self._last_key = None
        self._spr = None

    def frame(self, t):
        c = NAVY.copy()
        state = []
        for mode, text, x, y, size, t0, t1, fontn, color in self.I:
            if mode == 'type':
                n = int(len(text) * K.clamp((t - t0) / max(t1 - t0, 1e-3)))
                state.append(n)
            else:
                state.append(round(K.clamp((t - t0) / 0.25), 2))
        rd = []
        for x, y, w, h, tr in self.RD:
            k = K.ease_out((t - tr) / 0.35)
            if self.unred_t is not None and t >= self.unred_t:
                k = 1 - K.ease_out((t - self.unred_t) / 0.35)
            rd.append(round(k, 2))
        key = (tuple(state), tuple(rd))
        if key != self._last_key:
            im = self.base.copy()
            d = ImageDraw.Draw(im)
            for (mode, text, x, y, size, t0, t1, fontn, color), st in zip(self.I, state):
                f = K.font(fontn, size)
                if mode == 'type':
                    if st > 0:
                        d.multiline_text((x, y), text[:st], font=f, fill=tuple(color), spacing=int(size * 0.25))
                elif st > 0:
                    d.multiline_text((x, y), text, font=f, fill=tuple(color) + (int(255 * st),), spacing=int(size * 0.25))
            for (x, y, w, h, tr), k in zip(self.RD, rd):
                if k > 0:
                    d.rectangle([x, y, x + int(w * k), y + h], fill=(18, 18, 20))
            self._spr = K.to_sprite(K.shadowed(im, pad=40))
            self._last_key = key
        K.place(c, self._spr, W / 2, H / 2 + 10, rot=self.rot)
        for spr, x, y, ts, rot in self.ST:
            sc, al = stamp_anim(t, ts)
            if al:
                K.place(c, spr, x, y, s=sc * 0.95, rot=rot, alpha=al)
            c = shake(c, t, ts + 0.12)
        c = K.camera(c, z=self.z[0] + (self.z[1] - self.z[0]) * t / max(self.dur, 1e-3))
        return flash(c, t) if self.cut == 'flash' else c


class Chapter(Shot):
    cut = 'flash'

    def __init__(self, part, title, sub=None, color=K.RED):
        self.part, self.title, self.sub, self.color = part, title, sub, color

    def setup(self, dur, R):
        super().setup(dur, R)
        bgs()
        self.ptxt = self.part
        self.tspr = text_sprite(self.title, 'anton', 210, K.INK, shadow=True)
        self.sspr = text_sprite(self.sub, 'type', 54, K.INK) if self.sub else None
        for i, ch in enumerate(self.ptxt):
            if ch.strip():
                self.sfx.append((0.15 + i / 26, S.key()))
        self.sfx.append((0.55, S.hit(-15)))

    def frame(self, t):
        c = PAPER.copy()
        n = int(max(0, t - 0.15) * 26)
        if n > 0:
            im = Image.new('RGBA', (900, 70), (0, 0, 0, 0))
            ImageDraw.Draw(im).text((0, 0), self.ptxt[:n], font=K.font('type', 56), fill=(150, 40, 45, 255))
            K.place(c, K.to_sprite(im), 960 + 450 - 400, 330)
        sc, al = pop_scale(t, 0.55, 0.35)
        if al:
            K.place(c, self.tspr, 960, 520, s=sc, alpha=al)
        k = K.ease_out((t - 0.85) / 0.4)
        if k > 0:
            tw = self.tspr.shape[1] - 40
            cv2.rectangle(c, (int(960 - tw / 2), 660), (int(960 - tw / 2 + tw * k), 676), self.color, -1)
        if self.sspr is not None and t > 1.0:
            K.place(c, self.sspr, 960, 750, alpha=K.clamp((t - 1.0) / 0.3))
        c = K.camera(c, z=1 + 0.03 * t / max(self.dur, 1e-3))
        return flash(c, t)


TIERS = [('S', (214, 69, 61)), ('A', (232, 137, 58)), ('B', (233, 196, 64)), ('C', (111, 179, 90)), ('D', (79, 134, 198))]
_rows = None
_mini = {}


def row_sprites():
    global _rows
    if _rows is None:
        _rows = []
        for letter, col in TIERS:
            im = Image.new('RGBA', (1420, 146), (0, 0, 0, 0))
            d = ImageDraw.Draw(im)
            d.rectangle([0, 0, 150, 145], fill=col)
            f = K.font('anton', 104)
            d.text(((150 - d.textlength(letter, font=f)) / 2, -6), letter, font=f, fill=(255, 255, 255))
            d.rectangle([150, 0, 1419, 145], fill=(250, 247, 238), outline=(70, 70, 70), width=2)
            d.rectangle([0, 0, 1419, 145], outline=(50, 50, 50), width=3)
            _rows.append(K.to_sprite(K.shadowed(im, blur=8, off=(5, 7), opacity=0.3, pad=24)))
    return _rows


def mini_card(key, label):
    k = (key, label)
    if k not in _mini:
        im = Image.new('RGBA', (150, 132), (252, 251, 247, 255))
        im.paste(portrait(key).resize((138, 96), Image.LANCZOS) if key else Image.new('RGB', (138, 96), (220, 215, 205)), (6, 6))
        d = ImageDraw.Draw(im)
        f = K.font('anton', 24)
        d.text(((150 - d.textlength(label, font=f)) / 2, 100), label, font=f, fill=K.INK)
        d.rectangle([0, 0, 149, 131], outline=(60, 60, 60), width=2)
        _mini[k] = K.to_sprite(K.shadowed(im, blur=5, off=(3, 4), opacity=0.35, pad=12))
    return _mini[k]


class Board(Shot):
    """Tier board. entries: (row_letter, key, label, at) ; at=None means already there."""

    def __init__(self, entries=(), title='BIKINI BOTTOM FAMILIES, RANKED', offchart=None, cut='whoosh', z=(1.0, 1.03)):
        self.entries, self.title, self.offchart, self.cut, self.z = entries, title, offchart, cut, z

    def setup(self, dur, R):
        super().setup(dur, R)
        bgs()
        self.rows = row_sprites()
        self.tsp = text_sprite(self.title, 'anton', 96, K.INK)
        self.E = []
        counts = {}
        for row, key, label, at in self.entries:
            i = 'SABCD'.index(row)
            j = counts.get(row, 0)
            counts[row] = j + 1
            ta = -1 if at is None else R(at)
            self.E.append((mini_card(key, label), 400 + j * 168, 268 + i * 160, ta))
            if ta > 0:
                self.sfx.append((ta, S.pop(-16)))
        self.OC = None
        if self.offchart:
            key, label, at = self.offchart
            ta = R(at)
            self.OC = (mini_card(key, label), ta, text_sprite('OFF THE CHART', 'marker', 50, K.RED))
            self.sfx.append((ta, S.stamp(-12)))

    def frame(self, t):
        c = PAPER.copy()
        K.place(c, self.tsp, W / 2, 110)
        for i, r in enumerate(self.rows):
            K.place(c, r, 960, 268 + i * 160)
        for spr, x, y, ta in self.E:
            if ta < 0:
                K.place(c, spr, x, y)
            elif t >= ta:
                k = K.ease_out((t - ta) / 0.35)
                K.place(c, spr, x, y - (1 - k) * 60, s=1 + 0.25 * (1 - k), alpha=K.clamp(k * 2))
        if self.OC:
            spr, ta, lab = self.OC
            if t >= ta:
                sc, al = pop_scale(t, ta)
                K.place(c, spr, 1790, 620, s=1.3 * sc, rot=-8, alpha=al)
                K.place(c, lab, 1700, 480, rot=-8, alpha=al)
        c = K.camera(c, z=self.z[0] + (self.z[1] - self.z[0]) * t / max(self.dur, 1e-3))
        return flash(c, t) if self.cut == 'flash' else c


class Counter(Shot):
    cut = 'flash'

    def __init__(self, target, label, a0, a1, stamp=None):
        self.target, self.label, self.a0, self.a1, self.stamp = target, label, a0, a1, stamp

    def setup(self, dur, R):
        super().setup(dur, R)
        bgs()
        self.t0, self.t1 = R(self.a0), R(self.a1)
        self.lab = text_sprite(self.label, 'type', 60, K.CREAM)
        n = 14
        for i in range(n):
            self.sfx.append((self.t0 + (self.t1 - self.t0) * i / n, S.tick(-22)))
        self.sfx.append((self.t1, S.ding(-18)))
        self.ST = None
        if self.stamp:
            text, at = self.stamp
            self.ST = (K.to_sprite(K.stamp(text, size=120)), R(at))
            self.sfx.append((R(at) + 0.08, S.stamp(-11)))

    def frame(self, t):
        c = NAVY.copy()
        k = K.ease_out((t - self.t0) / max(self.t1 - self.t0, 0.1))
        v = int(round(self.target * k))
        s = f'{v:,}'
        spr = text_sprite(s, 'anton', 260, K.CREAM)
        K.place(c, spr, 960, 470)
        K.place(c, self.lab, 960, 680)
        if self.ST:
            sp, ts = self.ST
            sc, al = stamp_anim(t, ts)
            if al:
                K.place(c, sp, 1430, 820, s=sc, rot=-10, alpha=al)
            c = shake(c, t, ts + 0.12)
        return flash(c, t)


class Search(Shot):
    cut = 'flash'

    def __init__(self, query, result, a_type, a_res, stamp=None, res_color=K.RED):
        self.query, self.result, self.a_type, self.a_res, self.stamp, self.res_color = query, result, a_type, a_res, stamp, res_color

    def setup(self, dur, R):
        super().setup(dur, R)
        bgs()
        self.tt, self.tr = R(self.a_type), R(self.a_res)
        for i, ch in enumerate(self.query):
            if ch.strip():
                self.sfx.append((self.tt + i / 18, S.key(-24)))
        self.sfx.append((self.tr, S.pop(-15)))
        self.ST = None
        if self.stamp:
            text, at = self.stamp
            self.ST = (K.to_sprite(K.stamp(text, size=120)), R(at))
            self.sfx.append((R(at) + 0.08, S.stamp(-11)))
        self.hdr = text_sprite('SEARCH: 1,144 SPONGEBOB TRANSCRIPTS', 'type', 40, K.CREAM)

    def frame(self, t):
        c = NAVY.copy()
        K.place(c, self.hdr, 960, 300)
        x0, y0, w, h = 360, 380, 1200, 130
        cv2.rectangle(c, (x0, y0), (x0 + w, y0 + h), (250, 247, 238), -1)
        cv2.rectangle(c, (x0, y0), (x0 + w, y0 + h), (196, 38, 45), 4)
        n = int(max(0, t - self.tt) * 18)
        q = '"' + self.query[:n] + ('|' if int(t * 2) % 2 == 0 else '') + ('"' if n >= len(self.query) else '')
        spr = text_sprite(q, 'mono', 64, K.INK)
        sh, sw = spr.shape[:2]
        K.place(c, spr, x0 + 40 + sw / 2, y0 + h / 2 + 4)
        if t >= self.tr:
            r = text_sprite(self.result, 'anton', 120, self.res_color)
            sc, al = pop_scale(t, self.tr)
            K.place(c, r, 960, 690, s=sc, alpha=al)
        if self.ST:
            sp, ts = self.ST
            sc, al = stamp_anim(t, ts)
            if al:
                K.place(c, sp, 1440, 870, s=sc * 0.9, rot=-9, alpha=al)
            c = shake(c, t, ts + 0.12)
        return flash(c, t)


class BigText(Shot):
    cut = 'flash'

    def __init__(self, lines, stamps=(), bg='paper', z=(1.0, 1.04)):
        self.lines, self.stamps, self.bg, self.z = lines, stamps, bg, z

    def setup(self, dur, R):
        super().setup(dur, R)
        bgs()
        self.L = []
        for text, font, size, color, x, y, at in self.lines:
            ta = R(at)
            self.L.append((text_sprite(text, font, size, color), x, y, ta))
            self.sfx.append((ta, S.pop(-15)))
        self.ST = []
        for text, x, y, at, rot, size, sub in self.stamps:
            ts = R(at)
            self.ST.append((K.to_sprite(K.stamp(text, size=size, sub=sub)), x, y, ts, rot))
            self.sfx.append((ts + 0.08, S.stamp(-11)))

    def frame(self, t):
        c = (PAPER if self.bg == 'paper' else NAVY).copy()
        for spr, x, y, ta in self.L:
            sc, al = pop_scale(t, ta)
            if al:
                K.place(c, spr, x, y, s=sc, alpha=al)
        for spr, x, y, ts, rot in self.ST:
            sc, al = stamp_anim(t, ts)
            if al:
                K.place(c, spr, x, y, s=sc * 0.95, rot=rot, alpha=al)
            c = shake(c, t, ts + 0.12)
        c = K.camera(c, z=self.z[0] + (self.z[1] - self.z[0]) * t / max(self.dur, 1e-3))
        return flash(c, t)


class Lineup(Shot):
    """Row of polaroid-style portraits with species labels."""
    cut = 'flash'

    def __init__(self, items, stamps=(), title=None):
        self.items, self.stamps, self.title = items, stamps, title

    def setup(self, dur, R):
        super().setup(dur, R)
        bgs()
        n = len(self.items)
        gap = 1760 / n
        self.I = []
        for i, (key, name, species, at) in enumerate(self.items):
            im = Image.new('RGBA', (300, 380), K.CREAM + (255,))
            im.paste(portrait(key).resize((272, 272), Image.LANCZOS), (14, 14))
            d = ImageDraw.Draw(im)
            f = K.font('marker', 38)
            d.text(((300 - d.textlength(name, font=f)) / 2, 292), name, font=f, fill=K.INK)
            p = K.pin(12)
            im.alpha_composite(p, (150 - p.size[0] // 2, 2))
            spr = K.to_sprite(K.shadowed(im, blur=10, off=(6, 9), opacity=0.45, pad=30))
            lab = text_sprite(species, 'mono', 40, K.CREAM)
            ta = R(at)
            self.I.append((spr, lab, 80 + gap * (i + 0.5), 510 + (i % 2) * 40, (-1) ** i * 3, ta))
            self.sfx.append((ta, S.pop(-16)))
        self.ST = []
        for text, x, y, at, rot, size, sub in self.stamps:
            ts = R(at)
            self.ST.append((K.to_sprite(K.stamp(text, size=size, sub=sub)), x, y, ts, rot))
            self.sfx.append((ts + 0.08, S.stamp(-11)))
        self.tsp = text_sprite(self.title, 'anton', 80, K.CREAM) if self.title else None

    def frame(self, t):
        c = NAVY.copy()
        if self.tsp is not None:
            K.place(c, self.tsp, 960, 120)
        for spr, lab, x, y, rot, ta in self.I:
            sc, al = pop_scale(t, ta)
            if al:
                K.place(c, spr, x, y, s=0.95 * sc, rot=rot, alpha=al)
                K.place(c, lab, x, y + 240, alpha=al)
        for spr, x, y, ts, rot in self.ST:
            sc, al = stamp_anim(t, ts)
            if al:
                K.place(c, spr, x, y, s=sc * 0.95, rot=rot, alpha=al)
            c = shake(c, t, ts + 0.12)
        c = K.camera(c, z=1 + 0.03 * t / max(self.dur, 1e-3))
        return flash(c, t)


class EndCard(Shot):
    cut = 'flash'

    def setup(self, dur, R):
        super().setup(dur, R)
        bgs()
        self.t1 = text_sprite('THE SINISTORY', 'anton', 120, K.CREAM)
        self.t2 = text_sprite('more cursed lore', 'marker', 54, (214, 69, 61))
        frames = []
        for i in range(2):
            im = Image.new('RGBA', (640, 420), K.CREAM + (255,))
            ImageDraw.Draw(im).rectangle([20, 20, 620, 357], fill=(30, 36, 56))
            frames.append(K.to_sprite(K.shadowed(im, blur=12, off=(8, 12), opacity=0.5, pad=30)))
        self.fr = frames

    def frame(self, t):
        c = NAVY.copy()
        K.place(c, self.t1, 960, 150, alpha=K.clamp(t / 0.4))
        K.place(c, self.t2, 960, 260, rot=-2, alpha=K.clamp((t - 0.3) / 0.4))
        K.place(c, self.fr[0], 560, 620, rot=-2, alpha=K.clamp((t - 0.2) / 0.4))
        K.place(c, self.fr[1], 1360, 620, rot=2, alpha=K.clamp((t - 0.3) / 0.4))
        return flash(c, t)


# ================================================================== blocks
class Block:
    label = None


class VOBlock(Block):
    def __init__(self, n, p0, p1, shots, sfx=(), pad_out=0.3, label=None, lead=0.12):
        self.n, self.p0, self.p1, self.shots, self.extra_sfx, self.pad_out, self.label, self.lead = n, p0, p1, shots, sfx, pad_out, label, lead

    def build(self):
        a, _, r0 = find(self.n, self.p0)
        _, b, r1 = find(self.n, self.p1, after=a)
        self.match = (r0, r1)
        self.va, self.vb = a, b
        self.a0 = max(0.0, a - self.lead)
        self.audio_vo = VO[self.n][int(self.a0 * SR):int((b + 0.15) * SR)].copy()
        f = int(0.015 * SR)
        self.audio_vo[:f] *= np.linspace(0, 1, f)
        self.audio_vo[-f:] *= np.linspace(1, 0, f)
        self.dur = (b + 0.15 - self.a0) + self.pad_out
        return self

    def R_global(self, anchor):
        """anchor -> block-local time"""
        if isinstance(anchor, (int, float)):
            return float(anchor)
        if isinstance(anchor, str):
            anchor = A(anchor)
        n = anchor.n or self.n
        s, e, r = find(n, anchor.phrase, after=self.va - 0.2, before=self.vb + 0.1)
        if r < 0.8:
            print(f'  weak anchor {anchor.phrase!r} r={r:.2f}', file=sys.stderr)
        return (e if anchor.end else s) - self.a0 + anchor.d


class ClipBlock(Block):
    def __init__(self, ep, t0, t1, shot=None, gain_db=-1.0, label=None, pad=0.0, **kw):
        self.ep, self.t0, self.t1, self.shot_override, self.gain_db, self.label, self.pad = ep, t0, t1, shot, gain_db, label, pad
        self.kw = kw

    def build(self):
        self.dur = self.t1 - self.t0 + self.pad
        a = load_audio(f'{FT}/{self.ep}.mp4', self.t0, self.t1 - self.t0)
        self.audio_clip = a * (VO_RMS / speech_rms(a)) * 10 ** (self.gain_db / 20)
        sh = self.shot_override or Footage(self.ep, self.t0, **self.kw)
        self.shots = [(0.0, sh)]
        self.extra_sfx = ()
        return self

    def R_global(self, anchor):
        return float(anchor)


class SilBlock(Block):
    def __init__(self, dur, shots, sfx=(), label=None):
        self.dur, self.shots, self.extra_sfx, self.label = dur, shots, sfx, label

    def build(self):
        return self

    def R_global(self, anchor):
        return float(anchor)


def build_timeline(blocks):
    """Resolve blocks, shots, and audio events. Returns (blocks, audio events list (t_abs, array), total frames)."""
    t = 0.0
    events = []
    out = []
    for b in blocks:
        b.build()
        b.nfr = int(round(b.dur * FPS))
        b.t_start = t
        if isinstance(b, VOBlock):
            events.append((t, b.audio_vo))
        elif isinstance(b, ClipBlock):
            events.append((t, b.audio_clip))
        starts = [round(b.R_global(a) * FPS) / FPS for a, _ in b.shots]
        starts[0] = 0.0
        b.shot_ranges = [None] * len(b.shots)
        sh0 = b.shots[0][1]
        if out and isinstance(sh0, Footage) and sh0.cut is None:
            prev = out[-1].shot_ranges[-1][2]
            if isinstance(prev, Footage) and prev.ep == sh0.ep:
                dz = sh0.z[1] - sh0.z[0]
                sh0.z = (prev.z[1], prev.z[1] + dz)
                sh0.cy = prev.cy if sh0.cy is None else sh0.cy
                sh0.cx = prev.cx if sh0.cx is None else sh0.cx
        for i in reversed(range(len(b.shots))):
            a, sh = b.shots[i]
            s0 = starts[i]
            s1 = starts[i + 1] if i + 1 < len(b.shots) else b.nfr / FPS
            assert s1 > s0, (b.label, i, s0, s1)
            if i + 1 < len(b.shots):
                sh.next_shot = b.shots[i + 1][1]
            R = (lambda s0_: (lambda x: float(x) if isinstance(x, (int, float)) else b.R_global(x) - s0_))(s0)
            sh.setup(s1 - s0, R)
            b.shot_ranges[i] = (s0, s1, sh)
        for i, (a, sh) in enumerate(b.shots):
            s0 = starts[i]
            for ts, arr in sh.sfx:
                events.append((t + s0 + ts, arr))
            if i > 0 or True:
                cut = getattr(sh, 'cut', None)
                if cut in ('whoosh', 'flash'):
                    events.append((t + s0 - 0.08, S.whoosh(0.35, -19)))
                elif cut == 'shutter':
                    events.append((t + s0, S.shutter(-16)))
        for a, arr in b.extra_sfx:
            events.append((t + b.R_global(a), arr))
        t += b.nfr / FPS
        out.append(b)
    return out, events, int(round(t * FPS))


def mix_events(events, total_s):
    mix = np.zeros(int((total_s + 2) * SR), np.float32)
    for ts, a in events:
        i0 = max(0, int(round(ts * SR)))
        n = min(len(a), len(mix) - i0)
        if n > 0:
            mix[i0:i0 + n] += a[:n]
    return mix[:int(total_s * SR)]


def render_blocks(blocks, out_path, preset='medium'):
    enc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}',
                            '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-preset', preset, '-crf', '17',
                            '-pix_fmt', 'yuv420p', '-r', str(FPS), '-x264-params', 'keyint=60', out_path],
                           stdin=subprocess.PIPE)
    for b in blocks:
        for i in range(b.nfr):
            t = i / FPS
            for s0, s1, sh in b.shot_ranges:
                if s0 - 1e-6 <= t < s1 - 1e-6 or (sh is b.shot_ranges[-1][2] and t >= s0):
                    c = sh.frame(t - s0)
                    break
            enc.stdin.write(np.clip(c, 0, 255).astype(np.uint8).tobytes())
    enc.stdin.close()
    enc.wait()
