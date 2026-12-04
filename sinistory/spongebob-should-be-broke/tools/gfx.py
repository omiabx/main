"""Graphics for The Sinistory style: navy board, polaroids, marker notes, stamps, tags, cards."""
import math
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

W, H = 1920, 1080
FONTS = "/tmp/claude-0/-home-user-main/9d9d4dfc-7ed3-5ae1-ac8f-d46b619b47da/scratchpad/fonts/"
NAVY = (27, 32, 48)
RED = (208, 36, 36)
INK = (30, 30, 34)
_rng = np.random.default_rng(11)
_fc = {}


def font(name, size):
    k = (name, size)
    if k not in _fc:
        _fc[k] = ImageFont.truetype(FONTS + name + ".ttf", size)
    return _fc[k]


def grain(img, amt=6, seed=1):
    a = np.asarray(img).astype(np.int16)
    n = np.random.default_rng(seed).integers(-amt, amt + 1, a.shape[:2])[..., None]
    return Image.fromarray(np.clip(a + n, 0, 255).astype(np.uint8))


def navy_bg():
    y, x = np.mgrid[0:H, 0:W]
    r = np.sqrt(((x - W / 2) / (W / 2)) ** 2 + ((y - H / 2) / (H / 2)) ** 2)
    v = 1.0 - 0.28 * np.clip(r - 0.35, 0, None)
    a = np.stack([np.full((H, W), c, float) * v for c in NAVY], -1)
    return grain(Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)), 4)


def paper_bg(color=(238, 234, 224), amt=7):
    a = np.zeros((H, W, 3)) + color
    # low-frequency mottling
    small = np.random.default_rng(3).normal(0, 1, (H // 40 + 1, W // 40 + 1))
    m = np.asarray(Image.fromarray(((small - small.min()) / np.ptp(small) * 255).astype(np.uint8)).resize((W, H), Image.BICUBIC)).astype(float) / 255
    a = a * (0.96 + 0.06 * m[..., None])
    return grain(Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)), amt, seed=5)


def shadowed(sprite, off=(12, 16), blur=16, alpha=150):
    """Return RGBA with a soft drop shadow, plus the offset of the sprite inside it."""
    pad = blur * 3
    w, h = sprite.size
    out = Image.new("RGBA", (w + pad * 2 + abs(off[0]), h + pad * 2 + abs(off[1])), (0, 0, 0, 0))
    sh = Image.new("RGBA", sprite.size, (0, 0, 0, 0))
    sa = sprite.split()[3].point(lambda p: p * alpha // 255)
    sh.putalpha(sa)
    out.alpha_composite(sh, (pad + off[0], pad + off[1]))
    out = out.filter(ImageFilter.GaussianBlur(blur))
    out.alpha_composite(sprite, (pad, pad))
    return out


def pin(draw, cx, cy, r=15):
    draw.ellipse((cx - r + 3, cy - r + 5, cx + r + 3, cy + r + 5), fill=(0, 0, 0, 90))
    draw.ellipse((cx - r, cy - r, cx + r, cy + r), fill=(196, 28, 32, 255))
    draw.ellipse((cx - r * 0.55, cy - r * 0.6, cx - r * 0.05, cy - r * 0.1), fill=(255, 140, 140, 220))


def polaroid(photo, caption, photo_w=820, angle=-3.0):
    pw = photo_w
    ph = int(round(photo.size[1] * pw / photo.size[0]))
    b, bottom = 26, 118
    cw, chh = pw + 2 * b, ph + b + bottom
    card = Image.new("RGBA", (cw, chh), (244, 241, 232, 255))
    card = Image.fromarray(np.asarray(grain(card.convert("RGB"), 5, seed=9))).convert("RGBA")
    card.paste(photo.convert("RGB").resize((pw, ph), Image.LANCZOS), (b, b))
    d = ImageDraw.Draw(card)
    d.rectangle((b, b, b + pw - 1, b + ph - 1), outline=(205, 200, 190, 255), width=1)
    f = font("PermanentMarker", 40)
    tw = d.textlength(caption, font=f)
    d.text(((cw - tw) / 2, b + ph + (bottom - 52) / 2), caption, font=f, fill=INK + (255,))
    pin(d, cw // 2, 14)
    card = card.rotate(angle, resample=Image.BICUBIC, expand=True)
    return shadowed(card)


def marker_text(text, size=84, color=RED, angle=-4.0, fnt="PermanentMarker"):
    f = font(fnt, size)
    tmp = ImageDraw.Draw(Image.new("RGBA", (10, 10)))
    l, t, r, b = tmp.textbbox((0, 0), text, font=f)
    im = Image.new("RGBA", (r - l + 40, b - t + 40), (0, 0, 0, 0))
    ImageDraw.Draw(im).text((20 - l, 20 - t), text, font=f, fill=color + (255,))
    return im.rotate(angle, resample=Image.BICUBIC, expand=True)


def wipe(sprite, p):
    """Left-to-right reveal of a sprite, p in [0,1]."""
    p = max(0.0, min(1.0, p))
    if p >= 1:
        return sprite
    w, h = sprite.size
    m = Image.new("L", (w, h), 0)
    ImageDraw.Draw(m).rectangle((0, 0, int(w * p), h), fill=255)
    out = sprite.copy()
    a = Image.fromarray((np.asarray(sprite.split()[3]).astype(np.uint16) * np.asarray(m) // 255).astype(np.uint8))
    out.putalpha(a)
    return out


def scribble_ellipse(w, h, p, width=10, color=RED, seed=4):
    """Hand-drawn ellipse, drawn progressively (p in [0,1])."""
    r = np.random.default_rng(seed)
    im = Image.new("RGBA", (w + 40, h + 40), (0, 0, 0, 0))
    n = 140
    th = np.linspace(-0.6, 2 * math.pi * 1.08 - 0.6, n)
    jit = 1 + np.cumsum(r.normal(0, 0.006, n))
    xs = 20 + w / 2 + (w / 2) * jit * np.cos(th)
    ys = 20 + h / 2 + (h / 2) * jit * np.sin(th) * (1 + 0.04 * np.sin(th * 2))
    k = max(2, int(n * max(0.0, min(1.0, p))))
    ImageDraw.Draw(im).line(list(zip(xs[:k], ys[:k])), fill=color + (255,), width=width, joint="curve")
    return im


def stamp(text, size=120, color=(200, 28, 28), angle=-8.0, fnt="Anton"):
    f = font(fnt, size)
    tmp = ImageDraw.Draw(Image.new("RGBA", (10, 10)))
    l, t, r, b = tmp.textbbox((0, 0), text, font=f)
    pad = int(size * 0.32)
    w, h = r - l + pad * 2, b - t + pad * 2
    im = Image.new("RGBA", (w + 20, h + 20), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    lw = max(6, size // 14)
    d.rectangle((10, 10, 10 + w, 10 + h), outline=color + (255,), width=lw)
    d.rectangle((10 + lw * 2, 10 + lw * 2, 10 + w - lw * 2, 10 + h - lw * 2), outline=color + (255,), width=max(2, lw // 3))
    d.text((10 + pad - l, 10 + pad - t), text, font=f, fill=color + (255,))
    # grunge: knock out specks
    a = np.asarray(im.split()[3]).astype(float)
    n = np.random.default_rng(21).random(a.shape)
    blot = np.asarray(Image.fromarray((np.random.default_rng(22).random((a.shape[0] // 6 + 1, a.shape[1] // 6 + 1)) * 255).astype(np.uint8)).resize((a.shape[1], a.shape[0]), Image.BICUBIC)) / 255
    a = a * np.where(n < 0.10, 0.25, 1.0) * np.clip(0.55 + blot, 0, 1) * 0.92
    im.putalpha(Image.fromarray(a.astype(np.uint8)))
    return im.rotate(angle, resample=Image.BICUBIC, expand=True)


def tag(text):
    f = font("CourierPrimeBold", 30)
    tmp = ImageDraw.Draw(Image.new("RGBA", (10, 10)))
    l, t, r, b = tmp.textbbox((0, 0), text, font=f)
    px, py = 18, 12
    im = Image.new("RGBA", (r - l + px * 2, b - t + py * 2), (14, 14, 18, 215))
    ImageDraw.Draw(im).text((px - l, py - t), text, font=f, fill=(240, 240, 236, 255))
    return im


def index_card(w=1100, h=560, angle=-2.0):
    im = Image.new("RGBA", (w, h), (250, 247, 236, 255))
    im = Image.fromarray(np.asarray(grain(im.convert("RGB"), 4, seed=13))).convert("RGBA")
    d = ImageDraw.Draw(im)
    d.line((0, 110, w, 110), fill=(220, 90, 90, 255), width=3)
    for y in range(170, h, 58):
        d.line((0, y, w, y), fill=(150, 185, 215, 255), width=2)
    return im


def box_label(title, value, w=600, h=300):
    im = Image.new("RGBA", (w, h), (255, 255, 255, 255))
    d = ImageDraw.Draw(im)
    d.rectangle((0, 0, w - 1, h - 1), outline=(20, 20, 20, 255), width=6)
    f1, f2 = font("Anton", 78), font("Oswald", 70)
    tw = d.textlength(title, font=f1)
    d.text(((w - tw) / 2, 40), title, font=f1, fill=INK + (255,))
    tw = d.textlength(value, font=f2)
    d.text(((w - tw) / 2, 160), value, font=f2, fill=INK + (255,))
    return im


def hand_arrow(x0, y0, x1, y1, p=1.0, width=10, color=RED, seed=8):
    """RGBA full-canvas layer with a slightly curved hand-drawn arrow."""
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    n = 40
    t = np.linspace(0, 1, n)
    mx, my = (x0 + x1) / 2, (y0 + y1) / 2
    nx, ny = -(y1 - y0), (x1 - x0)
    L = math.hypot(nx, ny) or 1
    cx, cy = mx + nx / L * 60, my + ny / L * 60
    xs = (1 - t) ** 2 * x0 + 2 * (1 - t) * t * cx + t ** 2 * x1
    ys = (1 - t) ** 2 * y0 + 2 * (1 - t) * t * cy + t ** 2 * y1
    k = max(2, int(n * min(1, p / 0.8)))
    d.line(list(zip(xs[:k], ys[:k])), fill=color + (255,), width=width, joint="curve")
    if p >= 0.8:
        ang = math.atan2(ys[-1] - ys[-4], xs[-1] - xs[-4])
        for s in (+1, -1):
            a = ang + math.pi + s * 0.5
            d.line((x1, y1, x1 + 48 * math.cos(a), y1 + 48 * math.sin(a)), fill=color + (255,), width=width)
    return im
