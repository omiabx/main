"""Thumbnails (1280x720 JPG): mugshot lineup of the main cast."""
import sys, numpy as np
sys.path.insert(0, "/home/user/main/sinistory/tools/render")
from PIL import Image, ImageDraw, ImageFilter, ImageEnhance
from engine import font, RED, INK

T = "/home/user/main/sinistory/criminals/thumbnail/"; W, H = 1280, 720
def crop(k): return Image.open(T + f"src/crop_{k}.png").convert("RGB")

def wall():
    """Mugshot height-chart wall: cool grey, horizontal lines, foot marks."""
    y, x = np.mgrid[0:H, 0:W]; d = np.sqrt(((x - W / 2) / W) ** 2 + ((y - H / 2) / H) ** 2)
    base = np.array([58, 66, 84], float)[None, None, :] * (1.15 - 0.6 * d)[..., None]
    im = Image.fromarray(np.clip(base + np.random.default_rng(1).normal(0, 3, (H, W, 1)), 0, 255).astype(np.uint8))
    dr = ImageDraw.Draw(im); f = font("anton", 34)
    for i, yy in enumerate(range(60, H, 90)):
        dr.line([(0, yy), (W, yy)], fill=(150, 160, 178), width=3)
        for xx in range(0, W, 30): dr.line([(xx, yy), (xx, yy + 10)], fill=(130, 140, 160), width=2)
        dr.text((10, yy - 40), f"{7 - i}'", font=f, fill=(170, 180, 198))
    return im.convert("RGBA")

FOCUS = {"krabs": (0.78, 0.0), "sandy": (0.5, 0.05), "puff": (0.5, 0.33), "patrick": (0.45, 0.0), "spongebob": (0.5, 0.1), "squidward": (0.5, 0.0), "plankton": (0.5, 0.1)}
def mugshot(k, name, num, w, h, placard_h=None):
    ph = placard_h or int(h * 0.24); img = crop(k)
    s = max(w / img.size[0], (h - ph) / img.size[1]); img = img.resize((int(img.size[0] * s), int(img.size[1] * s)), Image.LANCZOS)
    img = ImageEnhance.Sharpness(img).enhance(1.6); img = ImageEnhance.Contrast(img).enhance(1.08); img = ImageEnhance.Color(img).enhance(1.15)
    fx, fy = FOCUS.get(k, (0.5, 0.0)); x0 = int((img.size[0] - w) * fx); y0 = int(max(0, img.size[1] - (h - ph)) * fy)
    img = img.crop((x0, y0, x0 + w, y0 + h - ph))
    card = Image.new("RGBA", (w + 16, h + 16), (245, 241, 230, 255)); card.paste(img, (8, 8))
    d = ImageDraw.Draw(card); d.rectangle([8, h - ph + 8, w + 8, h + 8], fill=(18, 18, 20))
    fs = int(ph * 0.46); f = font("anton", fs)
    while d.textlength(name, font=f) > w - 30: fs -= 2; f = font("anton", fs)
    d.text((8 + (w - d.textlength(name, font=f)) / 2, h - ph + 8 + ph * 0.1), name, font=f, fill=(245, 245, 240))
    f2 = font("mono", int(ph * 0.2)); d.text((8 + (w - d.textlength(num, font=f2)) / 2, h - ph + 8 + ph * 0.66), num, font=f2, fill=(205, 205, 200))
    return card

def drop(card, angle):
    r = card.rotate(angle, expand=True, resample=Image.BICUBIC)
    sh = Image.new("RGBA", (r.size[0] + 40, r.size[1] + 40), (0, 0, 0, 0)); a = r.split()[3].point(lambda v: int(v * 0.6))
    blk = Image.new("RGBA", r.size, (0, 0, 0, 255)); blk.putalpha(a); sh.paste(blk, (26, 30), blk); sh = sh.filter(ImageFilter.GaussianBlur(10))
    sh.alpha_composite(r, (14, 14)); return sh

def put(c, lay, cx, cy): c.alpha_composite(lay, (int(cx - lay.size[0] / 2), int(cy - lay.size[1] / 2)))

def stamp(text, size, angle, color=RED, alpha=245):
    f = font("anton", size); tmp = ImageDraw.Draw(Image.new("RGBA", (1, 1))); tw = tmp.textlength(text, font=f)
    s = Image.new("RGBA", (int(tw + 90), int(size * 1.42)), (0, 0, 0, 0)); d = ImageDraw.Draw(s)
    d.rounded_rectangle([7, 7, s.size[0] - 7, s.size[1] - 7], 18, outline=color + (alpha,), width=int(size * 0.09))
    d.text((45, size * 0.08), text, font=f, fill=color + (alpha,))
    a = np.asarray(s).copy(); m = np.random.default_rng(3).random(a.shape[:2]) < 0.06; a[m, 3] = (a[m, 3] * 0.4).astype(np.uint8)
    return Image.fromarray(a).rotate(angle, expand=True, resample=Image.BICUBIC)

def outlined(text, size, fill, stroke=10):
    f = font("anton", size); tmp = ImageDraw.Draw(Image.new("RGBA", (1, 1))); tw = tmp.textlength(text, font=f)
    s = Image.new("RGBA", (int(tw + 4 * stroke), int(size * 1.35)), (0, 0, 0, 0)); d = ImageDraw.Draw(s)
    d.text((2 * stroke, 0), text, font=f, fill=fill, stroke_width=stroke, stroke_fill=(10, 10, 12)); return s

# ---- A: five portrait mugshots in a row + ALL GUILTY stamp on top ----
c = wall()
row = [("squidward", "SQUIDWARD", "BBPD 07-0723", -3), ("sandy", "SANDY", "BBPD 09-0719", 2), ("patrick", "PATRICK", "BBPD 01-0512", -1), ("puff", "MRS. PUFF", "BBPD 99-0828", -1.5),
       ("spongebob", "SPONGEBOB", "BBPD 07-0219", 2.5), ("krabs", "MR. KRABS", "BBPD 08-0805", -2)]
for i, (k, n, num, a) in enumerate(row):
    put(c, drop(mugshot(k, n, num, 196, 400, 80), a), 112 + i * 211, 470)
put(c, stamp("ALL GUILTY", 170, -4), W / 2, 128)
c.convert("RGB").save(T + "Thumbnail_A_all_guilty_lineup.jpg", quality=92)

# ---- B: three big faces, Mrs. Puff centre ----
c = wall()
put(c, drop(mugshot("spongebob", "SPONGEBOB", "BBPD 2007-0219", 380, 470), -5), 225, 420)
put(c, drop(mugshot("krabs", "MR. KRABS", "BBPD 2008-0805", 380, 470), 5), 1055, 420)
put(c, drop(mugshot("puff", "MRS. PUFF", "BBPD 1999-0828", 440, 540), 0), 640, 400)
txt = outlined("ALL GUILTY", 150, (255, 255, 255)); put(c, txt, W / 2, 92)
pl = mugshot("plankton", "PLANKTON", "", 150, 170, 40); pl = drop(pl, 8); put(c, pl, 1180, 108)
d = ImageDraw.Draw(c); d.ellipse([1088, 8, 1272, 212], outline=RED + (255,), width=8)
d.text((1040, 30), "?", font=font("marker", 120), fill=RED + (255,), stroke_width=4, stroke_fill=(10, 10, 12))
c.convert("RGB").save(T + "Thumbnail_B_puff_center.jpg", quality=92)

# mobile-size preview (how it reads in the feed)
for n in ("A_all_guilty_lineup", "B_puff_center"):
    Image.open(T + f"Thumbnail_{n}.jpg").resize((320, 180), Image.LANCZOS).save(T + f"preview_small_{n}.jpg", quality=90)
print("ok")
