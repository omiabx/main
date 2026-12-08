#!/usr/bin/env python3
"""Thumbnail: silhouette with antennae working puppet strings tied to Krabs, the mayor and SpongeBob.
Usage: thumb.py OUTDIR"""
import sys, os, math
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from s4render import still, crop169, ANTON, MARK, CREAM, RED, INK, stamp_img

W, H, SS = 1280, 720, 2
out = sys.argv[1]; os.makedirs(out, exist_ok=True)

def bg():
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    d = np.sqrt(((xx - W * 0.5) / (W * 0.7)) ** 2 + ((yy - H * 0.45) / (H * 0.9)) ** 2)
    v = np.clip(1 - d * 0.8, 0.3, 1)[..., None]
    base = np.clip(np.array([22, 30, 52], np.float32) * v, 0, 255)
    # red backlight behind the silhouette
    g = np.exp(-(((xx - 880) / 330) ** 2 + ((yy - 170) / 250) ** 2))[..., None]
    base = base * (1 - 0.85 * g) + np.array([205, 40, 30], np.float32) * g * 0.95
    return Image.fromarray(np.clip(base, 0, 255).astype(np.uint8)).convert("RGBA")

def silhouette():
    """antennae figure (big, black), drawn at 2x; returns RGBA layer and the hand points"""
    L = Image.new("RGBA", (W * SS, H * SS), (0, 0, 0, 0)); d = ImageDraw.Draw(L); s = SS
    cx, top = 905, 40
    blk = (6, 6, 10, 255)
    # pear-shaped body, wider at the bottom
    d.ellipse(((cx - 80) * s, (top - 10) * s, (cx + 80) * s, (top + 170) * s), fill=blk)
    d.ellipse(((cx - 112) * s, (top + 80) * s, (cx + 112) * s, (top + 330) * s), fill=blk)
    d.polygon([((cx - 76) * s, (top + 70) * s), ((cx + 76) * s, (top + 70) * s), ((cx + 110) * s, (top + 200) * s), ((cx - 110) * s, (top + 200) * s)], fill=blk)
    for side in (-1, 1):
        pts = [(cx + side * 28 + side * 85 * (u ** 1.7), top + 10 - 95 * u) for u in np.linspace(0, 1, 40)]
        d.line([(x * s, y * s) for x, y in pts], fill=blk, width=10 * s, joint="curve")
    d.ellipse(((cx - 50) * s, (top + 40) * s, (cx + 50) * s, (top + 120) * s), fill=(150, 10, 12, 255))
    d.ellipse(((cx - 16) * s, (top + 62) * s, (cx + 16) * s, (top + 98) * s), fill=(255, 80, 55, 255))
    # mean little grin
    d.arc(((cx - 45) * s, (top + 120) * s, (cx + 45) * s, (top + 175) * s), 20, 160, fill=(150, 10, 12, 255), width=5 * s)
    hands = [(650, 262), (1165, 250)]
    for (hx, hy), side in zip(hands, (-1, 1)):
        d.line([((cx + side * 90) * s, (top + 190) * s), ((cx + side * 165) * s, (top + 215) * s), (hx * s, hy * s)],
               fill=blk, width=30 * s, joint="curve")
        d.ellipse(((hx - 26) * s, (hy - 24) * s, (hx + 26) * s, (hy + 24) * s), fill=blk)
    return L.resize((W, H), Image.LANCZOS), hands

def control_bar(L, center, length, rot):
    """wooden puppet control (cross) at center; returns string tie points"""
    d = ImageDraw.Draw(L); cx, cy = center; a = math.radians(rot)
    ux, uy = math.cos(a), math.sin(a)
    p0 = (cx - ux * length / 2, cy - uy * length / 2); p1 = (cx + ux * length / 2, cy + uy * length / 2)
    d.line([p0, p1], fill=(110, 70, 38, 255), width=16); d.line([p0, p1], fill=(150, 100, 55, 255), width=6)
    q0 = (cx + uy * 55, cy - ux * 55); q1 = (cx - uy * 55, cy + ux * 55)
    d.line([q0, q1], fill=(110, 70, 38, 255), width=14)
    return [p0, center, p1]

def polaroid(img, w, rot, cap=None):
    ph = int(w * 0.82); m = int(w * 0.05); capH = int(w * 0.12) if cap else m
    card = Image.new("RGBA", (w + 2 * m, ph + m + capH), CREAM + (255,))
    card.paste(img.resize((w, ph), Image.LANCZOS), (m, m))
    if cap:
        f = ImageFont.truetype(MARK, int(w * 0.075))
        ImageDraw.Draw(card).text((card.width / 2, ph + m + capH / 2), cap, font=f, fill=INK, anchor="mm")
    c = card.rotate(rot, resample=Image.BICUBIC, expand=True)
    sh = Image.new("RGBA", c.size, (0, 0, 0, 0)); sh.putalpha(c.split()[3].point(lambda v: v * 0.7))
    sh = sh.filter(ImageFilter.GaussianBlur(10))
    o = Image.new("RGBA", (c.width + 30, c.height + 30), (0, 0, 0, 0)); o.alpha_composite(sh, (18, 22)); o.alpha_composite(c, (6, 6))
    return o, card.size

def face(key, t, box):
    im = still(key, t); x0, y0, x1, y1 = box
    return im.crop((int(x0 * im.width), int(y0 * im.height), int(x1 * im.width), int(y1 * im.height)))

def text_img(lines, size, fill, stroke=8):
    f = ImageFont.truetype(ANTON, size)
    wmax = max(f.getlength(l) for l in lines); lh = int(size * 1.02)
    im = Image.new("RGBA", (int(wmax) + 4 * stroke, lh * len(lines) + 4 * stroke), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    for i, (l, c) in enumerate(zip(lines, fill)):
        d.text((2 * stroke, 2 * stroke + i * lh), l, font=f, fill=c, stroke_width=stroke, stroke_fill=(0, 0, 0))
    sh = Image.new("RGBA", im.size, (0, 0, 0, 0)); sh.putalpha(im.split()[3].point(lambda v: v * 0.6))
    o = Image.new("RGBA", (im.width + 20, im.height + 20), (0, 0, 0, 0)); o.alpha_composite(sh.filter(ImageFilter.GaussianBlur(8)), (12, 14)); o.alpha_composite(im, (0, 0))
    return o

# faces (crop boxes in source fractions)
krabs = face("bn", 232.0, (0.06, 0.12, 0.82, 1.0))
mayor = face("sc", 355.3, (0.10, 0.10, 0.92, 1.0))
sponge = face("rd", 527.0, (0.18, 0.12, 0.88, 1.0))

def build(lines, colors, size, stamp_text, name):
    c = bg()
    sil, hands = silhouette()
    bars = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    tieL = control_bar(bars, hands[0], 240, -6); tieR = control_bar(bars, hands[1], 210, 6)
    # polaroids: Krabs bottom-left, mayor bottom-centre (biggest), SpongeBob bottom-right
    P = [(krabs, 290, -6, (26, 405), None), (mayor, 340, 3, (418, 370), None), (sponge, 280, 6, (935, 415), None)]
    strings = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ds = ImageDraw.Draw(strings)
    ties = [tieL[0], tieL[2], tieL[1], tieR[0], tieR[1], tieR[2]]
    pols = []
    for (img, w, rot, (x, y), cap), (ta, tb) in zip(P, [(ties[0], ties[2]), (ties[1], ties[3]), (ties[4], ties[5])]):
        im, csz = polaroid(img, w, rot); pols.append((im, (x, y)))
        # strings to two top corners of the card
        for tx, frac in ((ta, 0.18), (tb, 0.82)):
            ax = x + 6 + csz[0] * frac; ay = y + 6 + 18
            ds.line([tx, (ax, ay)], fill=(0, 0, 0, 160), width=7)
            ds.line([tx, (ax, ay)], fill=(245, 236, 220, 255), width=3)
            ds.ellipse((ax - 6, ay - 6, ax + 6, ay + 6), fill=RED + (255,))
    for im, xy in pols: c.alpha_composite(im, xy)
    c.alpha_composite(strings)
    c.alpha_composite(sil); c.alpha_composite(bars)
    # tie knots on cards
    dk = ImageDraw.Draw(c)
    st = stamp_img(stamp_text, 64, -8)
    c.alpha_composite(st, (640 - st.width // 2, 612 - st.height // 2))
    t = text_img(lines, size, colors)
    c.alpha_composite(t, (36, 24))
    c = c.convert("RGB")
    c.save(f"{out}/{name}.jpg", quality=92)
    c.resize((320, 180), Image.LANCZOS).save(f"{out}/{name}_small.png")

build(["WHO'S IN", "CHARGE?"], [CREAM, (255, 200, 40)], 132, "PUPPET", "thumbnail_A")
build(["NOT THE", "MAYOR."], [CREAM, (255, 200, 40)], 132, "PUPPET", "thumbnail_B")
print("ok")
