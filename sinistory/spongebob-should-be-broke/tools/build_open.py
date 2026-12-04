"""Stage 3: 60-second style test of the cold open. Renders video frames in Python, audio in numpy."""
import json, math, subprocess, sys, os
import numpy as np
from PIL import Image, ImageDraw
sys.path.insert(0, os.path.dirname(__file__))
import gfx
from gfx import W, H
import sfx as S

SP = "/tmp/claude-0/-home-user-main/9d9d4dfc-7ed3-5ae1-ac8f-d46b619b47da/scratchpad/"
OUT = SP + "t3/out/"
os.makedirs(OUT, exist_ok=True)
FPS = 30
SR = 48000
ST = SP + "t3/st/"

# ---------------- timeline ----------------
CUT_A = 12.00                       # VO time where CLIP A goes in
CA_SRC, CA_IN, CA_OUT = SP + "clean/s2d1.mp4", 2949.45, 2959.60
LC = CA_OUT - CA_IN
VO_END = 63.80
TAIL = 0.45


def O(v):
    return v if v < CUT_A else v + LC


TOTAL = O(VO_END) + TAIL
NF = int(round(TOTAL * FPS))
sfx_events = []                      # (out_time, name, gain_db)


def ev(t, name, db):
    sfx_events.append((t, name, db))


# ---------------- helpers ----------------
def load_still(name):
    return Image.open(ST + name + ".png").convert("RGB")


def read_frames(src, ss, n, size):
    w, h = size
    cmd = ["ffmpeg", "-v", "error", "-ss", f"{ss:.3f}", "-i", src, "-frames:v", str(n),
           "-vf", f"fps={FPS},scale={w}:{h},setsar=1", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"]
    data = subprocess.run(cmd, capture_output=True, check=True).stdout
    k = w * h * 3
    fr = [Image.frombuffer("RGB", (w, h), data[i * k:(i + 1) * k]) for i in range(len(data) // k)]
    while len(fr) < n:
        fr.append(fr[-1])
    return fr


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
    """An overlay that turns on at t_on (seconds from shot start).
    kind: pop | stamp | wipe | fade | func.  space: 'world' (scene canvas, before camera)
    or 'map' (source coords of a still/footage, mapped after camera) or 'screen'."""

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


class Shot:
    def __init__(self, t0):
        self.t0 = t0
        self.items = []

    def add(self, it):
        self.items.append(it)
        return self


class Scene(Shot):
    """Static board + items, slow camera push from z0 to z1 toward focus (canvas px)."""

    def __init__(self, t0, base, z0=1.0, z1=1.05, focus=(W / 2, H / 2)):
        super().__init__(t0)
        self.base, self.z0, self.z1, self.focus = base.convert("RGBA"), z0, z1, focus

    def render(self, t, dur):
        c = self.base.copy()
        for it in self.items:
            if it.space == "world":
                it.draw(c, t)
        z = self.z0 + (self.z1 - self.z0) * (t / dur)
        fx = W / 2 + (self.focus[0] - W / 2) * (t / dur)
        fy = H / 2 + (self.focus[1] - H / 2) * (t / dur)
        x0, y0, w, h = cam_box(W, H, fx / W, fy / H, 1 / z)
        out = c.convert("RGB").resize((W, H), Image.BICUBIC, box=(x0, y0, x0 + w, y0 + h)).convert("RGBA")
        for it in self.items:
            if it.space == "screen":
                it.draw(out, t)
        return out.convert("RGB")


class Footage(Shot):
    """Moving footage or a still; camera box goes from a=(cx,cy,wf) to b (normalized to source)."""

    def __init__(self, t0, a, b, still=None, src=None, ss=None, size=None):
        super().__init__(t0)
        self.a, self.b, self.still, self.src, self.ss, self.size = a, b, still, src, ss, size
        self.frames = None

    def prepare(self, n):
        if self.still is None:
            self.frames = read_frames(self.src, self.ss, n, self.size)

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


def tag_item(text, t_on=0.12):
    sp = gfx.tag(text)
    return Item(t_on, "fade", sp, 56 + sp.size[0] / 2, H - 60 - sp.size[1] / 2, space="screen")


def crop(img, box):
    return img.crop(box)


# ---------------- build shots ----------------
navy = gfx.navy_bg()
shots = []

st = {k: load_still(k) for k in ["bpl_happy", "bpl_wide", "kd", "fired_tape", "shell", "toilet",
                                 "sos", "okt", "bak", "newdigs", "pest", "bfad"]}

# S1 polaroid: Big Pink Loser (0.00)
b = navy.copy().convert("RGBA")
pol = gfx.polaroid(crop(st["bpl_happy"], (0, 0, 638, 480)), "Big Pink Loser (2001)", photo_w=1100, angle=-3)
paste_center(b, pol, W / 2, H / 2 + 10)
shots.append(Scene(O(0.0), b, 1.0, 1.07))
ev(O(0.0) + 0.02, "shutter", -16)

# S2 full frame push toward SpongeBob (2.85)
shots.append(Footage(O(2.85), (0.5, 0.5, 1.0), (0.36, 0.56, 0.66), still=st["bpl_wide"]))
ev(O(2.85), "whoosh", -20)

# S2b punch-in on face, circle the smile on "smiling" (5.05)
s = Footage(O(5.05), (0.31, 0.56, 0.52), (0.31, 0.58, 0.46), still=st["bpl_wide"])
s.add(Item(O(7.72) - O(5.05), "func", x=208, y=297, space="map",
           fn=lambda c, dt, x, y: paste_center(c, gfx.scribble_ellipse(470, 250, dt / 0.35, width=12), x, y)))
shots.append(s)
ev(O(5.05), "pop", -24)
ev(O(7.72), "marker", -24)

# S4 Patrick and SpongeBob at the rock, muted, with tag (9.25)
s = Footage(O(9.25), (0.5, 0.5, 1.0), (0.5, 0.48, 0.90), src=CA_SRC, ss=2944.55, size=(960, 720))
s.add(tag_item("BIG PINK LOSER · 2001"))
shots.append(s)
ev(O(9.25), "whoosh", -21)

# CLIP A (original audio)
s = Footage(CUT_A, (0.5, 0.5, 1.0), (0.5, 0.5, 0.96), src=CA_SRC, ss=CA_IN, size=(960, 720))
shots.append(s)

# S5 polaroid of SpongeBob + "-$100/HR" (12.00)
b = navy.copy().convert("RGBA")
pol = gfx.polaroid(crop(st["bpl_wide"], (60, 130, 340, 340)), "Big Pink Loser (2001)", photo_w=860, angle=2.5)
paste_center(b, pol, 640, 540)
s = Scene(O(12.0), b, 1.0, 1.05, focus=(860, 540))
s.add(Item(O(12.75) - O(12.0), "wipe", gfx.marker_text("-$100 / HOUR", 110, angle=-6), 1420, 470, dur=0.35))
s.add(Item(O(13.2) - O(12.0), "wipe", gfx.marker_text("to work here", 70, angle=-6), 1440, 610, dur=0.3))
shots.append(s)
ev(O(12.0), "pop", -20)
ev(O(12.75), "marker", -22)
ev(O(13.2), "marker", -25)

# S6 Patrick polaroid, $50 question (17.40)
b = navy.copy().convert("RGBA")
pol = gfx.polaroid(crop(st["bpl_wide"], (215, 125, 475, 320)), "Big Pink Loser (2001)", photo_w=860, angle=-2.5)
paste_center(b, pol, 640, 540)
s = Scene(O(17.4), b, 1.0, 1.05, focus=(880, 540))
s.add(Item(O(21.55) - O(17.4), "wipe", gfx.marker_text("+$50 / HR ?", 104, angle=-5), 1400, 420, dur=0.35))
s.add(Item(O(23.0) - O(17.4), "wipe", gfx.marker_text("-$50 / HR ?", 104, angle=-5), 1400, 620, dur=0.35))
shots.append(s)
ev(O(17.4), "pop", -20)
ev(O(21.55), "marker", -22)
ev(O(23.0), "marker", -22)

# S7 beige diagram (24.10)
b = gfx.paper_bg((233, 224, 200)).convert("RGBA")
s = Scene(O(24.1), b, 1.0, 1.04, focus=(1150, 540))
s.add(Item(O(24.25) - O(24.1), "pop", gfx.box_label("PATRICK", "$50 / HR ?"), 560, 420))
s.add(Item(O(25.15) - O(24.1), "pop", gfx.box_label("SPONGEBOB", "-$100 / HR"), 1360, 420))
s.add(Item(O(25.85) - O(24.1), "func", space="world",
           fn=lambda c, dt, x, y: c.alpha_composite(gfx.hand_arrow(820, 860, 1250, 620, p=dt / 0.3))))
s.add(Item(O(25.95) - O(24.1), "wipe", gfx.marker_text("PAYING MORE", 92, angle=-4), 640, 840, dur=0.3))
shots.append(s)
ev(O(24.1), "whoosh", -21)
ev(O(24.25), "pop", -20)
ev(O(25.15), "pop", -20)
ev(O(25.9), "marker", -22)

# S8 Pickles grill footage (26.55)
s = Footage(O(26.55), (0.5, 0.5, 1.0), (0.5, 0.45, 0.88), src=SP + "clean/s1d1.mp4", ss=6903.0, size=(960, 720))
s.add(tag_item("PICKLES · 1999"))
shots.append(s)
ev(O(26.55), "whoosh", -20)

# S9 index card 1999 -> 2026 (29.95)
b = navy.copy().convert("RGBA")
card = gfx.index_card(1180, 560)
s = Scene(O(29.95), b, 1.0, 1.05)
txt = "1999       2026"
f_tw = gfx.font("SpecialElite", 120)
TYPE_T0, TYPE_DT = 0.05, 0.045


def draw_card(c, dt, x, y, card=card):
    cc = card.copy()
    d = ImageDraw.Draw(cc)
    n = min(len(txt), int((dt - TYPE_T0) / TYPE_DT) + 1) if dt >= TYPE_T0 else 0
    d.text((120, 150), txt[:n], font=f_tw, fill=(28, 28, 30, 255))
    if n >= 5:
        p = min(1, (dt - TYPE_T0 - 4 * TYPE_DT) / 0.15)
        x0, x1, yy = 440, 440 + 170 * p, 225
        d.line((x0, yy, x1, yy), fill=gfx.RED + (255,), width=12)
        if p >= 1:
            d.line((x1, yy, x1 - 40, yy - 30), fill=gfx.RED + (255,), width=12)
            d.line((x1, yy, x1 - 40, yy + 30), fill=gfx.RED + (255,), width=12)
    cc = gfx.shadowed(cc.rotate(-2, resample=Image.BICUBIC, expand=True))
    paste_center(c, cc, x, y)


s.add(Item(0.0, "func", x=W / 2, y=H / 2, fn=draw_card))
s.add(Item(O(30.45) - O(29.95), "wipe", gfx.marker_text("= 27 YEARS", 120, angle=-6), 1120, 790, dur=0.35))
shots.append(s)
for i, ch in enumerate(txt):
    if ch != " ":
        ev(O(29.95) + TYPE_T0 + i * TYPE_DT, "type%d" % (i % 6), -24)
ev(O(30.45), "marker", -22)
ev(O(31.15), "ding", -24)

# S10 Krusty Dogs polaroid (32.30)
b = navy.copy().convert("RGBA")
pol = gfx.polaroid(crop(st["kd"], (0, 0, 640, 395)), "Krusty Dogs (2010)", photo_w=1120, angle=-2)
paste_center(b, pol, W / 2, H / 2)
shots.append(Scene(O(32.3), b, 1.0, 1.06))
ev(O(32.3), "pop", -20)

# S10b full frame Krabs + paramedics, "DOCKED" (33.95)
s = Footage(O(33.95), (0.45, 0.40, 0.80), (0.40, 0.40, 0.70), still=st["kd"])
s.add(Item(O(34.0) - O(33.95), "wipe", gfx.marker_text("DOCKED", 150, angle=-7), 1420, 300, dur=0.3, space="screen"))
s.add(tag_item("KRUSTY DOGS · 2010", 0.1))
shots.append(s)
ev(O(33.95), "whoosh", -21)
ev(O(34.05), "marker", -21)

# S11 full frame Krabs with adding-machine tape (35.85)
s = Footage(O(35.85), (0.55, 0.37, 0.76), (0.50, 0.37, 0.70), still=st["fired_tape"])
s.add(tag_item("SPONGEBOB, YOU'RE FIRED · 2013", 0.1))
shots.append(s)
ev(O(35.85), "whoosh", -21)

# S11b polaroid + 5 cent stamp (37.65)
b = navy.copy().convert("RGBA")
pol = gfx.polaroid(crop(st["fired_tape"], (90, 0, 890, 445)), "SpongeBob, You're Fired (2013)", photo_w=1000, angle=2)
paste_center(b, pol, W / 2 - 120, H / 2)
s = Scene(O(37.65), b, 1.0, 1.05)
s.add(Item(O(38.95) - O(37.65), "stamp", gfx.stamp("5¢", 230, angle=-10, fnt="Oswald"), 1420, 640))
shots.append(s)
ev(O(37.65), "pop", -20)
ev(O(38.95), "stamp", -16)

# S12 roll call (39.75)
b = navy.copy().convert("RGBA")
s = Scene(O(39.75), b, 1.0, 1.07)
roll = [("sos", (0, 0, 630, 372), "Squid on Strike (2001)", 39.80, -4),
        ("okt", (0, 0, 630, 398), "One Krab's Trash (2002)", 40.60, 3),
        ("bak", (0, 0, 630, 362), "Born Again Krabs (2003)", 41.20, -2),
        ("newdigs", (0, 0, 640, 352), "New Digs (2007)", 42.00, 4),
        ("pest", (0, 0, 640, 372), "Pest of the West (2008)", 42.70, -3),
        ("bfad", (60, 0, 620, 362), "Boss for a Day (2020)", 43.40, 2)]
pos = [(370, 300), (960, 290), (1550, 305), (380, 790), (965, 785), (1545, 795)]
for (k, bx, cap, tv, ang), (x, y) in zip(roll, pos):
    sp = gfx.polaroid(crop(st[k], bx), cap, photo_w=470, angle=ang)
    sp = sp.resize((int(sp.size[0] * 0.92), int(sp.size[1] * 0.92)), Image.LANCZOS)
    s.add(Item(O(tv) - O(39.75), "pop", sp, x, y))
    ev(O(tv), "pop", -21)
s.add(Item(O(47.75) - O(39.75), "stamp", gfx.stamp("WHERE'S THE PAYCHECK?", 120, angle=-7), W / 2, H / 2))
shots.append(s)
ev(O(47.75), "stamp", -15)

# S13 title card (48.95)
b = gfx.paper_bg().convert("RGBA")
s = Scene(O(48.95), b, 1.0, 1.04)
sub = "BY THE SHOW'S OWN NUMBERS"
f_sub = gfx.font("SpecialElite", 46)
SUB_T0, SUB_DT = 0.05, 0.045


def draw_sub(c, dt, x, y):
    n = min(len(sub), int(dt / SUB_DT) + 1)
    d = ImageDraw.Draw(c)
    tw = d.textlength(sub, font=f_sub)
    d.text(((W - tw) / 2, 330), sub[:n], font=f_sub, fill=(40, 40, 44, 255))


s.add(Item(SUB_T0, "func", fn=draw_sub))
title = gfx.marker_text("SPONGEBOB SHOULD BE BROKE..", 150, color=(24, 24, 28), angle=0, fnt="Anton")
s.add(Item(O(51.15) - O(48.95), "stamp", title, W / 2, 520))
s.add(Item(O(52.05) - O(48.95), "func", space="world",
           fn=lambda c, dt, x, y: _underline(c, dt)))


def _underline(c, dt):
    p = max(0, min(1, dt / 0.28))
    d = ImageDraw.Draw(c)
    x0, x1 = 300, 300 + (1320) * p
    pts = [(x, 655 + 5 * math.sin(x / 140)) for x in np.linspace(x0, x1, 40)]
    d.line(pts, fill=gfx.RED + (255,), width=16, joint="curve")


shots.append(s)
ev(O(48.95), "whoosh", -21)
for i, ch in enumerate(sub):
    if ch != " ":
        ev(O(48.95) + SUB_T0 + i * SUB_DT, "type%d" % (i % 6), -26)
ev(O(51.15), "hit", -13)
ev(O(52.05), "marker", -23)

# S14 Shell Shocked polaroid (52.85)
b = navy.copy().convert("RGBA")
pol = gfx.polaroid(crop(st["shell"], (0, 0, 640, 362)), "Shell Shocked (2009)", photo_w=960, angle=-2.5)
paste_center(b, pol, 720, 560)
s = Scene(O(52.85), b, 1.0, 1.05, focus=(900, 540))
s.add(Item(O(53.75) - O(52.85), "wipe", gfx.marker_text("\"all my savings\"", 84, angle=-6), 1420, 300, dur=0.35))
shots.append(s)
ev(O(52.85), "pop", -20)
ev(O(53.75), "marker", -23)

# S15 Krabs + SpongeBob at the counter, footage muted (55.75)
s = Footage(O(55.75), (0.5, 0.34, 0.68), (0.55, 0.34, 0.62), src=SP + "src/n14.mp4", ss=5303.6, size=(1024, 576))
s.add(tag_item("SPONGEBOB, YOU'RE FIRED · 2013"))
shots.append(s)
ev(O(55.75), "whoosh", -21)

# S16 pay toilet: wide door then push into the 5 cent box (60.35)
s = Footage(O(60.35), (0.40, 0.30, 0.55), (0.465, 0.60, 0.27), still=st["toilet"])
s.add(Item(O(61.3) - O(60.35), "func", x=458, y=355, space="map",
           fn=lambda c, dt, x, y: paste_center(c, gfx.scribble_ellipse(560, 600, dt / 0.35, width=14, seed=6), x, y)))
shots.append(s)
ev(O(60.35), "scratch", -15)
ev(O(61.3), "marker", -22)


# ---------------- render video ----------------
def render_video(path, only=None):
    starts = [sh.t0 for sh in shots] + [O(VO_END) + 0.0]
    fstarts = [int(round(t * FPS)) for t in starts]
    enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                            "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "medium", "-crf", "17",
                            "-pix_fmt", "yuv420p", "-r", str(FPS), path], stdin=subprocess.PIPE)
    for k, sh in enumerate(shots):
        f0, f1 = fstarts[k], fstarts[k + 1]
        n = f1 - f0
        if only is not None and k not in only:
            continue
        if isinstance(sh, Footage):
            sh.prepare(n)
        dur = n / FPS
        for i in range(n):
            t = i / FPS
            img = sh.render(t, dur, i) if isinstance(sh, Footage) else sh.render(t, dur)
            enc.stdin.write(img.tobytes())
        sh.frames = None
        print(f"shot {k} frames {f0}-{f1}", flush=True)
    # tail: black
    if only is None:
        blk = Image.new("RGB", (W, H), (0, 0, 0)).tobytes()
        for i in range(NF - fstarts[-1]):
            enc.stdin.write(blk)
    enc.stdin.close()
    enc.wait()


# ---------------- render audio ----------------
def decode(src, ss=None, dur=None):
    cmd = ["ffmpeg", "-v", "error"]
    if ss is not None:
        cmd += ["-ss", f"{ss:.3f}"]
    cmd += ["-i", src]
    if dur is not None:
        cmd += ["-t", f"{dur:.3f}"]
    cmd += ["-ac", "1", "-ar", str(SR), "-f", "f32le", "-"]
    return np.frombuffer(subprocess.run(cmd, capture_output=True, check=True).stdout, np.float32).copy()


def fade(x, ms=8):
    n = int(SR * ms / 1000)
    x[:n] *= np.linspace(0, 1, n)
    x[-n:] *= np.linspace(1, 0, n)
    return x


def loud(x):
    """Rough loudness (LUFS-ish) via ffmpeg ebur128 on a temp file."""
    tmp = OUT + "_l.wav"
    write_wav(tmp, x)
    r = subprocess.run(["ffmpeg", "-v", "info", "-nostats", "-i", tmp, "-af", "ebur128", "-f", "null", "-"],
                       capture_output=True, text=True).stderr
    return float(r.split("I:")[-1].split("LUFS")[0])


def write_wav(path, x):
    st = np.stack([x, x], -1) if x.ndim == 1 else x
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-",
                    "-c:a", "pcm_f32le", path], input=st.astype(np.float32).tobytes(), check=True)


def render_audio(path):
    n = int(round(TOTAL * SR))
    mix = np.zeros(n, np.float32)
    vo = decode(SP + "vo/final/chunk1.mp3")
    p1 = fade(vo[: int(CUT_A * SR)].copy())
    p2 = fade(vo[int(CUT_A * SR): int(VO_END * SR)].copy())
    # music removed: Demucs vocals stem only (tools/demusic.py)
    clip = fade(decode(SP + "clipaudio/A.wav")[: int(LC * SR)].copy(), 12)
    lv, lc = loud(vo[: int(VO_END * SR)]), loud(clip)
    g = 10 ** ((lv - lc - 1.0) / 20)       # clip sits ~1 dB under the VO
    print(f"VO {lv:.1f} LUFS, clip {lc:.1f} LUFS, clip gain {20*np.log10(g):+.1f} dB")
    mix[: len(p1)] += p1
    a = int(CUT_A * SR)
    mix[a: a + len(clip)] += clip * g
    b = int(O(CUT_A) * SR)
    mix[b: b + len(p2)] += p2[: n - b]
    vo_peak_ref = 10 ** (lv / 20)          # SFX gains are relative to VO loudness
    bank = {"whoosh": S.whoosh(), "pop": S.pop(), "stamp": S.stamp(), "ding": S.ding(), "hit": S.hit(),
            "scratch": S.scratch(), "shutter": S.shutter(), "marker": S.marker()}
    for i in range(6):
        bank["type%d" % i] = S.type_key(seed=100 + i)
    for t, name, db in sfx_events:
        x = bank[name] * 10 ** (db / 20) * 1.0
        s0 = int(t * SR)
        e = min(n, s0 + len(x))
        mix[s0:e] += x[: e - s0]
    write_wav(path, mix)


if __name__ == "__main__":
    what = sys.argv[1] if len(sys.argv) > 1 else "all"
    print(f"total {TOTAL:.2f}s, {NF} frames, {len(shots)} shots")
    if what in ("all", "audio"):
        render_audio(OUT + "mix_raw.wav")
    if what in ("all", "video"):
        render_video(OUT + "video.mp4")
    if what.startswith("frames"):
        # quick stills: python build_open.py frames t1,t2,...
        ts = [float(x) for x in sys.argv[2].split(",")]
        starts = [sh.t0 for sh in shots] + [O(VO_END)]
        for t in ts:
            k = max(i for i, s0 in enumerate(starts[:-1]) if s0 <= t)
            sh = shots[k]
            dur = starts[k + 1] - sh.t0
            fi = int(round((t - sh.t0) * FPS))
            if isinstance(sh, Footage) and sh.still is None:
                sh.frames = read_frames(sh.src, sh.ss + (t - sh.t0), 1, sh.size)
                img = sh.render(t - sh.t0, dur, 0)
            else:
                img = sh.render(t - sh.t0, dur, fi) if isinstance(sh, Footage) else sh.render(t - sh.t0, dur)
            img.save(OUT + f"f_{t:06.2f}.jpg", quality=85)
