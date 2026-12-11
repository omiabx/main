# Stage 4 graphics. Same look as the style test: navy board, paper cards, red accents,
# Anton titles, Special Elite typewriter, Patrick Hand SC captions, Permanent Marker scroll.
# Every function returns a frame function f(t) -> PIL RGB image (1920x1080).
import math, functools
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
import gfx
from gfx import W, H, NAVY, PAPER, INK, RED, font, navy_bg, paste_rot, paper_card, pin

GREY = (120, 116, 108)


def ease(x):
    x = min(max(x, 0.0), 1.0)
    return 1 - (1 - x) ** 3


def back(x):  # ease-out with a small overshoot, for stamps and pops
    x = min(max(x, 0.0), 1.0)
    c = 1.70158
    return 1 + (c + 1) * (x - 1) ** 3 + c * (x - 1) ** 2


@functools.lru_cache(maxsize=None)
def bg(seed=7):
    return navy_bg(seed).convert("RGBA")


def cover(img, w=W, h=H, fy=0.5):
    img = img.convert("RGB")
    r = max(w / img.width, h / img.height)
    im = img.resize((math.ceil(img.width * r), math.ceil(img.height * r)), Image.LANCZOS)
    l = (im.width - w) // 2
    t = int((im.height - h) * fy)
    return im.crop((l, t, l + w, t + h))


# ---------------------------------------------------------------- chapter card
def chapter(n_word, title, dur):
    """Beige paper, grey 'PART N', condensed black title, red underline drawn on."""
    ft = font("Anton-Regular.ttf", 150)
    fp = font("SpecialElite-Regular.ttf", 54)
    tw = ImageDraw.Draw(Image.new("RGB", (1, 1))).textlength(title, font=ft)
    cw = int(max(tw + 200, 1000)); ch = 470
    card = paper_card(cw, ch, 31)
    d = ImageDraw.Draw(card)
    pt = f"PART {n_word}"
    d.text(((cw - d.textlength(pt, font=fp)) / 2, 50), pt, font=fp, fill=GREY)
    d.text(((cw - tw) / 2, 120), title, font=ft, fill=INK)

    def f(t):
        c = bg(12).copy()
        k = back(t / 0.32)
        y = H / 2 + (1 - k) * 700
        cc = card.copy()
        dd = ImageDraw.Draw(cc)
        p = ease((t - 0.35) / 0.45)
        if p > 0:
            x0 = (cw - tw) / 2; x1 = x0 + tw * p
            dd.line((x0, 352, x1, 352), fill=RED, width=12)
        paste_rot(c, cc, (W / 2, y), -1.5)
        return c.convert("RGB")
    return f


# ---------------------------------------------------------------- the scroll
LINES = ["FLOUR", "BARNACLE SHAVINGS", "SALT", "TOO MUCH SEAWEED SAUCE",
         "BARG'N-MART GROCERIES", "JARS LABELED A TO Z", "SECRET INGREDIENT:"]
BLUR = 19.0


def draw_bottle(d, x, y, s=1.0):
    """Teal bottle, long neck, white cap, red label with a black X (as in Patty Caper)."""
    teal = (40, 170, 160, 255); dark = (20, 90, 90, 255)
    d.rounded_rectangle((x + 18 * s, y - 70 * s, x + 42 * s, y - 52 * s), radius=4, fill=(245, 245, 245, 255), outline=dark, width=3)
    d.rectangle((x + 22 * s, y - 54 * s, x + 38 * s, y - 20 * s), fill=teal, outline=dark, width=3)
    d.rounded_rectangle((x, y - 24 * s, x + 60 * s, y + 52 * s), radius=int(14 * s), fill=teal, outline=dark, width=3)
    d.rectangle((x + 6 * s, y, x + 54 * s, y + 34 * s), fill=(200, 38, 38, 255))
    d.line((x + 18 * s, y + 4 * s, x + 42 * s, y + 30 * s), fill=(15, 15, 15, 255), width=int(6 * s))
    d.line((x + 42 * s, y + 4 * s, x + 18 * s, y + 30 * s), fill=(15, 15, 15, 255), width=int(6 * s))


@functools.lru_cache(maxsize=None)
def _scroll_parts():
    base = gfx.scroll(blur=BLUR, lines=[" "] * len(LINES))  # parchment, title, rolled ends, no lines
    layers = []
    fl = font("PermanentMarker-Regular.ttf", 50)
    for i, line in enumerate(LINES):
        lay = Image.new("RGBA", base.size, (0, 0, 0, 0))
        dd = ImageDraw.Draw(lay)
        y = 80 + 265 + i * 98
        dd.text((60 + 110, y), line, font=fl, fill=(45, 30, 25, 235))
        if i == len(LINES) - 1:
            draw_bottle(dd, 60 + 110 + dd.textlength(line, font=fl) + 34, y + 18, 0.95)
        layers.append(lay)
    blurred = [l.filter(ImageFilter.GaussianBlur(BLUR)) for l in layers]
    return base, layers, blurred


def scroll_img(focus):
    """focus: list of 0..1 per line (1 = sharp)."""
    base, layers, blurred = _scroll_parts()
    s = base.copy()
    for i, k in enumerate(focus):
        if k >= 0.999:
            s.alpha_composite(layers[i])
        elif k <= 0.001:
            s.alpha_composite(blurred[i])
        else:
            s.alpha_composite(layers[i].filter(ImageFilter.GaussianBlur(BLUR * (1 - k) ** 1.6)))
    return s


@functools.lru_cache(maxsize=64)
def _scroll_static(key):
    s = scroll_img(list(key))
    return s.resize((int(s.width * 0.92), int(s.height * 0.92)), Image.LANCZOS)


def scroll_beat(sharp_before, new, dur, t_reveal=0.45, stamp_at=None):
    """Scroll on navy; lines in sharp_before already sharp; lines in `new` come into focus
    one after another from t_reveal (0.35 s each). Optional SOLVED stamp time."""
    sharp_before = set(sharp_before)
    new = list(new)

    def f(t):
        c = bg(5).copy()
        focus = [1.0 if i in sharp_before else 0.0 for i in range(len(LINES))]
        if isinstance(t_reveal, (list, tuple)):
            starts = t_reveal
        else:
            starts = [t_reveal + 0.35 * j for j in range(len(new))]
        moving = False
        for j, i in enumerate(new):
            k = ease((t - starts[j]) / 0.45)
            focus[i] = k
            moving = moving or (0 < k < 1)
        key = tuple(round(x, 2) for x in focus)
        s = _scroll_static(key) if not moving else None
        if s is None:
            s = scroll_img(focus); s = s.resize((int(s.width * 0.92), int(s.height * 0.92)), Image.LANCZOS)
        z = 1.0 + 0.025 * (t / max(dur, 0.1))
        s2 = s.resize((int(s.width * z), int(s.height * z)), Image.BICUBIC)
        paste_rot(c, s2, (W / 2, H / 2 + 10), -2.0)
        if stamp_at is not None and t >= stamp_at:
            k = back((t - stamp_at) / 0.16)
            sc = 1.8 - 0.8 * k
            st = Image.new("RGBA", (760, 230), (0, 0, 0, 0))
            sd = ImageDraw.Draw(st)
            sd.rounded_rectangle((8, 8, 752, 222), radius=22, outline=RED + (240,), width=14)
            fa = font("Anton-Regular.ttf", 170)
            sd.text(((760 - sd.textlength("SOLVED", font=fa)) / 2, 0), "SOLVED", font=fa, fill=RED + (240,))
            st = st.resize((int(760 * sc), int(230 * sc)), Image.BICUBIC)
            paste_rot(c, st, (W / 2 + 520, H / 2 + 250), -12, shadow=False)
        return c.convert("RGB")
    return f


# ---------------------------------------------------------------- freeze with red circles
def _ellipse_arc(d, box, p, width=9, color=RED):
    if p <= 0:
        return
    x0, y0, x1, y1 = box
    cx, cy, rx, ry = (x0 + x1) / 2, (y0 + y1) / 2, (x1 - x0) / 2, (y1 - y0) / 2
    n = max(2, int(90 * p))
    pts = []
    for i in range(n + 1):
        a = -2.2 + (2 * math.pi + 0.5) * p * i / n  # slightly overlapping hand-drawn loop
        wob = 1 + 0.035 * math.sin(a * 3.0)
        pts.append((cx + rx * wob * math.cos(a), cy + ry * wob * math.sin(a)))
    d.line(pts, fill=color + (255,), width=width, joint="curve")


def freeze_circles(img, circles, dur, labels=None, zoom=0.04, label_font=58):
    """img: 1920x1080 PIL. circles: list of (t_start, (x0,y0,x1,y1)). labels: list of (t, (x,y), text)."""
    base = img.convert("RGBA")
    lf = font("PatrickHandSC-Regular.ttf", label_font)

    def f(t):
        z = 1.0 + zoom * (t / max(dur, 0.1))
        im = base.resize((int(W * z), int(H * z)), Image.BICUBIC)
        l, tp = (im.width - W) // 2, (im.height - H) // 2
        c = im.crop((l, tp, l + W, tp + H))
        d = ImageDraw.Draw(c)
        def tr(x, y):
            return ((x - W / 2) * z + W / 2, (y - H / 2) * z + H / 2)
        for ts, box in circles:
            p = ease((t - ts) / 0.28)
            a = tr(box[0], box[1]); b = tr(box[2], box[3])
            _ellipse_arc(d, (a[0], a[1], b[0], b[1]), p)
        for ts, xy, text in (labels or []):
            if t >= ts:
                x, y = tr(*xy)
                tw = d.textlength(text, font=lf)
                d.rounded_rectangle((x - 14, y - 6, x + tw + 14, y + label_font + 10), radius=8, fill=(246, 243, 236, 235))
                d.text((x, y), text, font=lf, fill=RED)
        return c.convert("RGB")
    return f


# ---------------------------------------------------------------- polaroid (static photo, gentle push)
def polaroid_hold(photo, caption, dur, angle=-2.4):
    base = gfx.polaroid(photo, caption, angle=angle, bg=navy_bg(9))

    def f(t):
        k = ease(t / 0.25)
        z = 1.0 + 0.03 * (t / max(dur, 0.1))
        im = base.resize((int(W * z), int(H * z)), Image.BICUBIC)
        l, tp = (im.width - W) // 2, (im.height - H) // 2
        c = im.crop((l, tp, l + W, tp + H))
        if k < 1:
            c = Image.blend(navy_bg(9), c, k)
        return c
    return f


# ---------------------------------------------------------------- two polaroids side by side
def side_by_side(a, b, cap_a, cap_b, dur, note_a=None, note_b=None):
    def card(photo, cap, seed):
        pw, ph = 700, 525; pad, bottom = 24, 110
        cd = Image.new("RGBA", (pw + 2 * pad, ph + pad + bottom), PAPER + (255,))
        cd.paste(cover(photo, pw, ph), (pad, pad))
        dd = ImageDraw.Draw(cd)
        fp = font("PatrickHandSC-Regular.ttf", 50)
        dd.text(((cd.width - dd.textlength(cap, font=fp)) / 2, pad + ph + 24), cap, font=fp, fill=INK)
        return cd
    ca, cb = card(a, cap_a, 1), card(b, cap_b, 2)
    fn = font("PatrickHandSC-Regular.ttf", 54)

    def f(t):
        c = bg(14).copy()
        ka = back(t / 0.3); kb = back((t - 0.35) / 0.3)
        paste_rot(c, ca, (W / 2 - 440, H / 2 - 40 + (1 - ka) * 900), -3)
        pin(c, (W / 2 - 440, H / 2 - 360 + (1 - ka) * 900))
        if t > 0.35:
            paste_rot(c, cb, (W / 2 + 440, H / 2 - 20 + (1 - kb) * 900), 2.5)
            pin(c, (W / 2 + 440, H / 2 - 340 + (1 - kb) * 900))
        d = ImageDraw.Draw(c)
        for note, x, ts in ((note_a, W / 2 - 440, 1.0), (note_b, W / 2 + 440, 1.4)):
            if note and t >= ts:
                tw = d.textlength(note, font=fn)
                d.rounded_rectangle((x - tw / 2 - 20, 930, x + tw / 2 + 20, 1010), radius=10, fill=(28, 28, 30, 230))
                d.text((x - tw / 2, 937), note, font=fn, fill=(240, 238, 232))
        return c.convert("RGB")
    return f


# ---------------------------------------------------------------- quote card
def quote_card(lines, source, attribution, dur):
    fq = font("SpecialElite-Regular.ttf", 54)
    fs = font("SpecialElite-Regular.ttf", 36)
    fa = font("PatrickHandSC-Regular.ttf", 52)
    cw, chh = 1560, 140 + 78 * len(lines) + 190
    card = paper_card(cw, chh, 41)
    d = ImageDraw.Draw(card)
    d.text((80, 50), source, font=fs, fill=GREY)
    d.line((80, 105, cw - 80, 105), fill=RED, width=5)
    for i, ln in enumerate(lines):
        d.text((80, 140 + 78 * i), ln, font=fq, fill=INK)
    d.text((80, 140 + 78 * len(lines) + 50), attribution, font=fa, fill=RED)

    def f(t):
        c = bg(17).copy()
        k = back(t / 0.3)
        paste_rot(c, card, (W / 2, H / 2 + (1 - k) * 800), -1.2)
        return c.convert("RGB")
    return f


# ---------------------------------------------------------------- simple text cards
def text_card(top, big, dur, sub=None, stamp=None, stamp_at=0.6, seed=51):
    ft = font("SpecialElite-Regular.ttf", 50)
    fb = font("Anton-Regular.ttf", 150)
    fs = font("PatrickHandSC-Regular.ttf", 56)
    dm = ImageDraw.Draw(Image.new("RGB", (1, 1)))
    cw = int(max(dm.textlength(big, font=fb) + 200, dm.textlength(top, font=ft) + 200, 1100))
    card = paper_card(cw, 470 if sub else 380, seed)
    d = ImageDraw.Draw(card)
    d.text(((cw - d.textlength(top, font=ft)) / 2, 44), top, font=ft, fill=GREY)
    d.text(((cw - d.textlength(big, font=fb)) / 2, 110), big, font=fb, fill=INK)
    if sub:
        d.text(((cw - d.textlength(sub, font=fs)) / 2, 350), sub, font=fs, fill=RED)

    def f(t):
        c = bg(seed).copy()
        k = back(t / 0.3)
        paste_rot(c, card, (W / 2, H / 2 + (1 - k) * 800), -1.5)
        if stamp and t >= stamp_at:
            _stamp(c, stamp, (t - stamp_at), (W / 2 + 300, H / 2 + 230))
        return c.convert("RGB")
    return f


def _stamp(c, text, dt, xy, ang=-10, size=130):
    k = back(dt / 0.16)
    sc = 1.8 - 0.8 * k
    fa = font("Anton-Regular.ttf", size)
    tw = ImageDraw.Draw(Image.new("RGB", (1, 1))).textlength(text, font=fa)
    st = Image.new("RGBA", (int(tw + 80), int(size * 1.35)), (0, 0, 0, 0))
    sd = ImageDraw.Draw(st)
    sd.rounded_rectangle((6, 6, st.width - 6, st.height - 6), radius=18, outline=RED + (240,), width=11)
    sd.text((40, -size * 0.05), text, font=fa, fill=RED + (240,))
    st = st.resize((int(st.width * sc), int(st.height * sc)), Image.BICUBIC)
    paste_rot(c, st, xy, ang, shadow=False)


def stamp_over(img, text, dur, at=0.3, xy=(W / 2, H / 2), ang=-10, size=170, darken=0.35):
    base = img.convert("RGBA")
    if darken:
        base = Image.blend(base, Image.new("RGBA", base.size, (0, 0, 0, 255)), darken)

    def f(t):
        c = base.copy()
        if t >= at:
            _stamp(c, text, t - at, xy, ang, size)
        return c.convert("RGB")
    return f


# ---------------------------------------------------------------- caption overlay (for clips)
def caption_layer(text, size=72):
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    f = font("SpecialElite-Regular.ttf", size)
    tw = d.textlength(text, font=f)
    x = (W - tw) / 2; y = 860
    d.rounded_rectangle((x - 36, y - 18, x + tw + 36, y + size + 26), radius=10, fill=(20, 20, 22, 225))
    d.text((x, y), text, font=f, fill=(250, 248, 240))
    return lay


# ---------------------------------------------------------------- CTA
def cta(dur, photo=None, sticker_at=3.0):
    fb = font("Anton-Regular.ttf", 110)
    fp = font("Anton-Regular.ttf", 74)
    base = bg(23).copy()
    if photo is not None:
        base = Image.blend(photo.convert("RGBA"), Image.new("RGBA", (W, H), (10, 14, 26, 255)), 0.55)

    def f(t):
        c = base.copy()
        d = ImageDraw.Draw(c)
        k = back(t / 0.3)
        bw, bh = int(720 * k), int(190 * k)
        if bw > 10:
            bx, by = W / 2 - bw / 2, H / 2 - bh / 2
            d.rounded_rectangle((bx + 8, by + 12, bx + bw + 8, by + bh + 12), radius=int(28 * k), fill=(0, 0, 0, 120))
            d.rounded_rectangle((bx, by, bx + bw, by + bh), radius=int(28 * k), fill=(204, 0, 0, 255))
            if k > 0.9:
                txt = "SUBSCRIBE"
                d.text((W / 2 - d.textlength(txt, font=fb) / 2, H / 2 - 78), txt, font=fb, fill=(255, 255, 255))
        if t >= sticker_at:  # price sticker pops on 'a dollar ninety-nine cheaper'
            kk = back((t - sticker_at) / 0.2)
            st = Image.new("RGBA", (330, 170), (0, 0, 0, 0))
            sd = ImageDraw.Draw(st)
            sd.polygon([(0, 85), (60, 0), (330, 0), (330, 170), (60, 170)], fill=(250, 214, 60, 255), outline=(60, 40, 10, 255))
            sd.ellipse((34, 72, 54, 92), fill=(60, 40, 10, 255))
            sd.text((88, 30), "$0.00", font=fp, fill=(30, 22, 10))
            st = st.resize((max(1, int(330 * kk)), max(1, int(170 * kk))), Image.BICUBIC)
            paste_rot(c, st, (W / 2 + 420, H / 2 - 140), 14)
        return c.convert("RGB")
    return f


# ---------------------------------------------------------------- old EU 'harmful' square vs the label
def harmful(label_img, dur):
    sq = 470
    sym = Image.new("RGBA", (sq, sq), (0, 0, 0, 0))
    d = ImageDraw.Draw(sym)
    d.rectangle((0, 0, sq, sq), fill=(244, 140, 20, 255), outline=(10, 10, 10, 255), width=8)
    m = 70
    d.line((m, m, sq - m, sq - m), fill=(10, 10, 10, 255), width=64)
    d.line((sq - m, m, m, sq - m), fill=(10, 10, 10, 255), width=64)
    fc = font("PatrickHandSC-Regular.ttf", 54)

    def f(t):
        c = bg(29).copy()
        k1 = back(t / 0.3); k2 = back((t - 0.6) / 0.3)
        paste_rot(c, sym, (W / 2 - 430, H / 2 - 50 + (1 - k1) * 900), -2)
        if t > 0.6:
            li = cover(label_img, 620, 465)
            card = Image.new("RGBA", (668, 513), PAPER + (255,)); card.paste(li, (24, 24))
            paste_rot(c, card, (W / 2 + 420, H / 2 - 50 + (1 - k2) * 900), 2.5)
        dd = ImageDraw.Draw(c)
        for txt, x, ts in (("OLD EU HAZARD SYMBOL: \"HARMFUL\"", W / 2 - 430, 0.4), ("KRABS' BOTTLE", W / 2 + 420, 1.0)):
            if t >= ts:
                tw = dd.textlength(txt, font=fc)
                dd.rounded_rectangle((x - tw / 2 - 20, 860, x + tw / 2 + 20, 940), radius=10, fill=(28, 28, 30, 230))
                dd.text((x - tw / 2, 866), txt, font=fc, fill=(240, 238, 232))
        return c.convert("RGB")
    return f


# ---------------------------------------------------------------- R ... S T U V W X
def letters(beats, dur):
    """beats: times for R, then S T U V W X. X is red and circled."""
    fl = font("SpecialElite-Regular.ttf", 190)
    seq = ["R", "S", "T", "U", "V", "W", "X"]
    xs = [W / 2 - 3 * 235 + i * 235 for i in range(7)]

    def f(t):
        c = bg(33).copy()
        d = ImageDraw.Draw(c)
        for i, (ch, ts) in enumerate(zip(seq, beats)):
            if t >= ts:
                k = back((t - ts) / 0.12)
                col = RED if ch == "X" else (238, 234, 224)
                sz = int(190 * (0.7 + 0.3 * k))
                ff = font("SpecialElite-Regular.ttf", sz)
                tw = d.textlength(ch, font=ff)
                d.text((xs[i] - tw / 2, H / 2 - sz * 0.62), ch, font=ff, fill=col)
                fl2 = font("PatrickHandSC-Regular.ttf", 46)
                if i == 0 and t >= beats[1]:
                    d.text((xs[0] - d.textlength("PLANKTON", font=fl2) / 2, H / 2 + 165), "PLANKTON", font=fl2, fill=(170, 170, 170))
                if i == 6 and t >= ts + 0.6:
                    d.text((xs[6] - d.textlength("KRABS' BOTTLE", font=fl2) / 2, H / 2 + 165), "KRABS' BOTTLE", font=fl2, fill=RED)
        if t >= beats[-1] + 0.25:
            p = ease((t - beats[-1] - 0.25) / 0.3)
            _ellipse_arc(d, (xs[6] - 130, H / 2 - 150, xs[6] + 130, H / 2 + 140), p, width=11)
        return c.convert("RGB")
    return f
