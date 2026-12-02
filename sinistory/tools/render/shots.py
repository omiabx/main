"""Shot types for The Sinistory edits. Each shot: prep(dur) then frame(t) -> RGBA 1920x1080; optional .sfx list of (t, name, dB)."""
import random, math, subprocess, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageOps
from engine import W, H, FPS, font, bg_navy, bg_paper, fill_frame, episode_tag, polaroid, place, ease, ease_out_back, RED, INK, POL

# ---------- footage with correct pixel aspect ----------
class SFootage:
    def __init__(self, src, start, dur):
        p = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height,sample_aspect_ratio",
                            "-of", "csv=p=0", src], capture_output=True, text=True).stdout.strip().split(",")
        w, h = int(p[0]), int(p[1]); sar = p[2] if len(p) > 2 else "1:1"
        try: a, b = map(int, sar.split(":")); r = a / b if a and b else 1.0
        except Exception: r = 1.0
        if abs(r - 1) < 0.01: r = 1.0
        self.w, self.h = int(round(w * r / 2) * 2), h
        vf = f"scale={self.w}:{self.h}:flags=lanczos,setsar=1,fps=30"
        raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{max(0, start):.3f}", "-t", f"{dur + 0.25:.3f}", "-i", src, "-vf", vf,
                              "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True).stdout
        n = len(raw) // (self.w * self.h * 3)
        self.frames = np.frombuffer(raw[:n * self.w * self.h * 3], np.uint8).reshape(n, self.h, self.w, 3)
    def frame(self, t):
        i = min(len(self.frames) - 1, max(0, int(round(t * FPS)))); return Image.fromarray(self.frames[i])

def still(src, t, crop_sub=False):
    im = SFootage(src, t, 0.1).frame(0)
    if crop_sub: im = im.crop((0, 0, im.size[0], int(im.size[1] * 0.74)))
    return im

def bw(img, grain=0.0, seed=0):
    g = ImageOps.grayscale(img).convert("RGB")
    if grain:
        a = np.asarray(g, np.float32) + np.random.default_rng(seed).normal(0, grain, (g.size[1], g.size[0], 1))
        g = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
    return g

def zoomcrop(img, z):
    if z <= 1.0001: return img
    w, h = img.size; nw, nh = int(w * z), int(h * z); im = img.resize((nw, nh), Image.BILINEAR)
    x, y = (nw - w) // 2, (nh - h) // 2; return im.crop((x, y, x + w, y + h))

class FootShot:
    """Footage, cropped to fill 16:9 (or pillarboxed), Ken Burns push, optional freeze / B&W / subtitle crop / tag."""
    def __init__(self, src, s, z0=1.0, z1=1.05, cx=0.5, cy=0.5, tag=None, freeze=False, mono=False, pillar=False, crop_sub=False, grain=0.0):
        self.src, self.s, self.z, self.c, self.tag = src, s, (z0, z1), (cx, cy), tag
        self.freeze, self.mono, self.pillar, self.crop_sub, self.grain = freeze, mono, pillar, crop_sub, grain; self.sfx = []
    def prep(self, dur): self.dur = dur; self.f = SFootage(self.src, self.s, 0.2 if self.freeze else dur)
    def frame(self, t):
        z = self.z[0] + (self.z[1] - self.z[0]) * ease(t / max(self.dur, 0.01))
        src = self.f.frame(0 if self.freeze else t)
        if self.crop_sub: src = src.crop((0, 0, src.size[0], int(src.size[1] * 0.74)))
        if self.mono: src = bw(src, self.grain, int(t * 30))
        if self.pillar:
            c = Image.new("RGB", (W, H), (0, 0, 0)); s = H / src.size[1] * z
            im = src.resize((int(src.size[0] * s), int(src.size[1] * s)), Image.LANCZOS)
            x = (W - im.size[0]) // 2; y = (H - im.size[1]) // 2
            if im.size[1] > H: im = im.crop((0, (im.size[1] - H) // 2, im.size[0], (im.size[1] - H) // 2 + H)); y = 0
            c.paste(im, (x, y)); img = c.convert("RGBA")
        else:
            img = fill_frame(src, z, *self.c).convert("RGBA")
        if self.tag: episode_tag(img, self.tag, min(1, t / 0.25))
        return img

def _push(c, t, dur, amt=0.04):
    z = 1.0 + amt * ease(t / max(dur, 0.01)); return zoomcrop(c, z)

# ---------- paper cards ----------
class PartCard:
    """Paper card: small typewriter label + big condensed headline with a red marker underline."""
    def __init__(self, label, headline, size=160):
        self.label, self.head, self.size = label, headline, size; self.sfx = []
    def prep(self, dur):
        self.dur = dur
        if self.label: self.sfx += [(0.08 + 0.06 * i, "type_key", -13) for i, ch in enumerate(self.label) if ch != " "]
        self.t_head = 0.15 + 0.06 * len(self.label or "") + 0.1; self.sfx.append((self.t_head, "stamp", -8))
    def frame(self, t):
        c = bg_paper().convert("RGBA"); d = ImageDraw.Draw(c)
        if self.label:
            n = int(max(0, (t - 0.08) / 0.06)) + 1; lab = self.label[:n]; f = font("type", 60)
            d.text(((W - d.textlength(self.label, font=f)) / 2, 330), lab, font=f, fill=(110, 106, 98))
        if t >= self.t_head:
            fs = self.size; f = font("anton", fs)
            while d.textlength(self.head, font=f) > W - 200: fs -= 4; f = font("anton", fs)
            k = ease_out_back((t - self.t_head) / 0.2, 1.2); tw = d.textlength(self.head, font=f)
            lay = Image.new("RGBA", (int(tw) + 40, fs + 60), (0, 0, 0, 0)); ImageDraw.Draw(lay).text((20, 10), self.head, font=f, fill=INK)
            place(c, lay, W / 2, 540, 1.15 - 0.15 * k, min(1, (t - self.t_head) / 0.1))
            u = ease((t - self.t_head - 0.25) / 0.45)
            if u > 0:
                x0 = W / 2 - tw / 2 - 6; y0 = 540 + fs * 0.62
                pts = [(x0 + (tw * 0.92) * i / 20 * u, y0 + 3 * math.sin(i * 0.9)) for i in range(21)]
                d.line(pts, fill=RED, width=8, joint="curve")
        return _push(c, t, self.dur, 0.03)

class QuoteCard:
    """Paper card with a typed quote and an attribution line."""
    def __init__(self, quote, attribution, cps=38):
        self.q, self.a, self.cps = quote, attribution, cps; self.sfx = []
    def prep(self, dur):
        self.dur = dur; n = len(self.q)
        self.sfx += [(0.2 + i / self.cps, "type_key", -15 + random.uniform(-3, 0)) for i in range(0, n, 3) if self.q[i] != " "]
    def frame(self, t):
        c = bg_paper().convert("RGBA"); d = ImageDraw.Draw(c); f = font("type", 74)
        n = int(max(0, (t - 0.2) * self.cps)); txt = self.q[:n]
        words = txt.split(" "); lines = [""]
        for w in words:
            if d.textlength(lines[-1] + " " + w, font=f) > W - 420: lines.append(w)
            else: lines[-1] = (lines[-1] + " " + w).strip()
        y = 260
        for l in lines: d.text((210, y), l, font=f, fill=INK); y += 104
        if t > 0.3 + len(self.q) / self.cps:
            fa = font("marker", 52); d.text((210, y + 40), self.a, font=fa, fill=RED)
        return _push(c, t, self.dur, 0.025)

class TallyCard:
    """Lined notebook paper with two columns of red tally marks that count up on cue."""
    def __init__(self, left, right, nl, nr, cues_l, cues_r, footnote, tot_r=None, tot_l=None):
        self.L, self.R, self.nl, self.nr, self.cl, self.cr, self.fn = left, right, nl, nr, cues_l, cues_r, footnote; self.sfx = []
        self.tr, self.tl = tot_r, tot_l
    def prep(self, dur):
        self.dur = dur; self.sfx += [(t, "pop", -15) for t in self.cl + self.cr]
        if self.tr is not None: self.sfx.append((self.tr, "stamp", -8))
        if self.tl is not None: self.sfx += [(self.tl, "stamp", -5), (self.tl + 0.25, "ding", -12)]
    def _marks(self, d, x0, y0, n):
        for i in range(n):
            g, k = divmod(i, 5)
            gx = x0 + (g % 2) * 230; gy = y0 + (g // 2) * 170
            if k < 4: d.line([(gx + k * 38, gy), (gx + k * 38 + 6, gy + 120)], fill=RED, width=11)
            else: d.line([(gx - 18, gy + 95), (gx + 168, gy + 22)], fill=RED, width=11)
    def frame(self, t):
        c = Image.new("RGBA", (W, H), (244, 240, 228, 255)); d = ImageDraw.Draw(c)
        for y in range(180, H, 62): d.line([(0, y), (W, y)], fill=(170, 196, 222), width=2)
        d.line([(170, 0), (170, H)], fill=(230, 150, 150), width=3); d.line([(W / 2, 150), (W / 2, 900)], fill=INK, width=4)
        f = font("anton", 92)
        for txt, cx in ((self.L, W / 4 + 60), (self.R, 3 * W / 4 - 40)):
            d.text((cx - d.textlength(txt, font=f) / 2, 140), txt, font=f, fill=INK)
        d.line([(300, 260), (W - 220, 260)], fill=INK, width=4)
        self._marks(d, 330, 340, sum(1 for x in self.cl if t >= x)); self._marks(d, W / 2 + 190, 340, sum(1 for x in self.cr if t >= x))
        fb = font("marker", 190)
        for tt, txt, cx, circle in ((self.tr, str(self.nr), 3 * W / 4 - 40, False), (self.tl, str(self.nl), W / 4 + 60, True)):
            if tt is not None and t >= tt:
                k = ease_out_back((t - tt) / 0.18, 1.8); lay = Image.new("RGBA", (360, 300), (0, 0, 0, 0)); ld = ImageDraw.Draw(lay)
                ld.text((180 - ld.textlength(txt, font=fb) / 2, 10), txt, font=fb, fill=RED)
                if circle: ld.ellipse([40, 20, 320, 290], outline=RED, width=10)
                place(c, lay, cx, 790, 1.4 - 0.4 * k, min(1, (t - tt) / 0.08))
        if t > max(self.cl + self.cr) + 0.4:
            fm = font("marker", 34); d.text((300, 990), self.fn, font=fm, fill=(150, 30, 30))
        return _push(c, t, self.dur, 0.02)

class StampCard:
    """Index card on the navy board with a rubber stamp slam (CTA and similar)."""
    def __init__(self, title, body, stamp, t_stamp=1.0):
        self.title, self.body, self.stamp, self.ts = title, body, stamp, t_stamp; self.sfx = [(t_stamp, "stamp", -5), (0.05, "whoosh", -18)]
    def prep(self, dur): self.dur = dur
    def frame(self, t):
        c = bg_navy().convert("RGBA")
        card = Image.new("RGBA", (1100, 640), (246, 242, 230, 255)); d = ImageDraw.Draw(card)
        for y in range(150, 640, 56): d.line([(30, y), (1070, y)], fill=(170, 196, 222), width=2)
        d.line([(30, 120), (1070, 120)], fill=(220, 120, 120), width=3)
        d.text((50, 40), self.title, font=font("anton", 64), fill=INK)
        yy = 170
        for line in self.body.split("\n"): d.text((60, yy), line, font=font("type", 42), fill=INK); yy += 56
        if t >= self.ts:
            k = ease_out_back((t - self.ts) / 0.16, 2.0); s = Image.new("RGBA", (760, 200), (0, 0, 0, 0)); sd = ImageDraw.Draw(s)
            sd.rounded_rectangle([8, 8, 752, 192], 16, outline=RED + (230,), width=12)
            fs = font("anton", 120); sd.text(((760 - sd.textlength(self.stamp, font=fs)) / 2, 18), self.stamp, font=fs, fill=RED + (230,))
            s = s.rotate(-8, expand=True, resample=Image.BICUBIC); place(card, s, 600, 380, 1.6 - 0.6 * k, min(1, (t - self.ts) / 0.08))
        card = card.rotate(1.5, expand=True, resample=Image.BICUBIC)
        k = ease_out_back(t / 0.25); place(c, card, W / 2, H / 2 + 20, 1.1 - 0.1 * k, min(1, t / 0.12))
        return _push(c, t, self.dur, 0.03)

# ---------- evidence board ----------
class Board:
    """Navy board. items: dicts {t, kind:'polaroid'|'card'|'stamp'|'x', ...}; optional typed header; slow push."""
    def __init__(self, items, header=None, push=0.035):
        self.items, self.header, self.push = items, header, push; self.sfx = []
        for it in items:
            if it["kind"] == "polaroid": it["img"] = polaroid(it["photo"], it["caption"], it.get("w", 600), it.get("angle", 0))
            if it["kind"] == "card": it["img"] = self._card(it["text"], it.get("w", 520), it.get("q", False), it.get("fs", 100))
            if it["kind"] == "stamp": it["img"] = self._stamp(it["text"], it.get("size", 110), it.get("angle", -8))
    @staticmethod
    def _card(text, w, q, fs=100):
        f = font("anton", fs); tmp = ImageDraw.Draw(Image.new("RGBA", (10, 10)))
        while tmp.textlength(text, font=f) > 1700 and fs > 40: fs -= 4; f = font("anton", fs)
        tw = tmp.textlength(text, font=f); pad = int(fs * 0.7)
        im = Image.new("RGBA", (int(max(w, tw + 2 * pad)), int(fs * 2.0)), (246, 242, 230, 255)); d = ImageDraw.Draw(im)
        d.text(((im.size[0] - tw) / 2, fs * 0.38), text, font=f, fill=INK)
        if q: d.text((im.size[0] - fs * 0.75, -fs * 0.1), "?", font=font("marker", int(fs * 1.0)), fill=RED)
        sh = Image.new("RGBA", (im.size[0] + 40, im.size[1] + 40), (0, 0, 0, 0)); sh.paste((0, 0, 0, 110), (24, 26, 24 + im.size[0], 26 + im.size[1]))
        sh = sh.filter(ImageFilter.GaussianBlur(10)); sh.alpha_composite(im, (14, 14)); return sh
    @staticmethod
    def _stamp(text, size, angle):
        f = font("anton", size); tmp = ImageDraw.Draw(Image.new("RGBA", (10, 10))); tw = tmp.textlength(text, font=f)
        s = Image.new("RGBA", (int(tw + 80), int(size * 1.5)), (0, 0, 0, 0)); d = ImageDraw.Draw(s)
        d.rounded_rectangle([6, 6, s.size[0] - 6, s.size[1] - 6], 14, outline=RED + (235,), width=10)
        d.text((40, size * 0.12), text, font=f, fill=RED + (235,))
        a = np.asarray(s).copy(); m = np.random.default_rng(len(text)).random(a.shape[:2]) < 0.10; a[m, 3] = (a[m, 3] * 0.35).astype(np.uint8)
        return Image.fromarray(a).rotate(angle, expand=True, resample=Image.BICUBIC)
    def prep(self, dur):
        self.dur = dur
        if self.header: self.sfx += [(0.1 + 0.05 * i, "type_key", -13) for i, ch in enumerate(self.header) if ch != " " and i % 2 == 0]
        for it in self.items:
            k = it["kind"]
            if k == "polaroid": self.sfx += [(it["t"], "whoosh", -17), (it["t"] + 0.17, "pin", -6)]
            elif k == "card": self.sfx.append((it["t"], "pop", -12))
            elif k == "stamp": self.sfx.append((it["t"], "stamp", -5))
            elif k == "x": self.sfx.append((it["t"], "hit", -10))
    def frame(self, t):
        c = bg_navy().convert("RGBA"); d = ImageDraw.Draw(c)
        if self.header:
            n = int(max(0, (t - 0.1) / 0.05)) + 1; d.text((130, 96), self.header[:n], font=font("type", 56), fill=(232, 228, 218))
        for it in self.items:
            if t < it["t"]: continue
            dt = t - it["t"]; k = it["kind"]
            if k in ("polaroid", "card"):
                kk = ease_out_back(dt / 0.22); place(c, it["img"], it["x"], it["y"], 1.22 - 0.22 * kk, min(1, dt / 0.12))
            elif k == "stamp":
                kk = ease_out_back(dt / 0.14, 2.2); place(c, it["img"], it["x"], it["y"], 1.7 - 0.7 * kk, min(1, dt / 0.06))
            elif k == "x":
                u = ease(dt / 0.25); x, y, r = it["x"], it["y"], it.get("r", 180)
                d.line([(x - r, y - r), (x - r + 2 * r * u, y - r + 2 * r * u)], fill=RED, width=16)
                if u >= 1: v = ease((dt - 0.25) / 0.25); d.line([(x + r, y - r), (x + r - 2 * r * v, y - r + 2 * r * v)], fill=RED, width=16)
        return _push(c, t, self.dur, self.push)

class Montage:
    """Rapid stills (e.g., arrests), each with a shutter SFX."""
    def __init__(self, stills, per=0.55, tag=None):
        self.stills, self.per, self.tag = stills, per, tag; self.sfx = [(i * per, "shutter", -12) for i in range(len(stills))]
    def prep(self, dur): self.dur = dur
    def frame(self, t):
        i = min(len(self.stills) - 1, int(t / self.per)); im = fill_frame(self.stills[i], 1.04 + 0.02 * ((t % self.per) / self.per)).convert("RGBA")
        return im

class Black:
    def __init__(self): self.sfx = []
    def prep(self, dur): self.dur = dur
    def frame(self, t): return Image.new("RGBA", (W, H), (0, 0, 0, 255))
