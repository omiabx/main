# Thumbnails: a real Patty Caper frame (Krabs' claw), the bottle swapped for the SECRET FORMULA scroll.
# Layers: frame -> scroll -> claw's front pincer (colour-keyed from the same frame) -> optional text.
import os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageEnhance
sys.path.insert(0, os.path.dirname(__file__))
import tl, gfx, gfx2

OUT = sys.argv[1] if len(sys.argv) > 1 else f"{tl.B}/thumbs"
os.makedirs(OUT, exist_ok=True)
W, H = 1920, 1080

frame = tl.grab("pc", 63.0, 360)
a = np.asarray(frame).astype(int)
r, g, b = a[..., 0], a[..., 1], a[..., 2]
red = (r > 70) & (r - g > 35) & (r - b > 28)
m = Image.fromarray((red * 255).astype(np.uint8))
m = m.filter(ImageFilter.MaxFilter(9)).filter(ImageFilter.MinFilter(5))   # close holes, take the ink outline
mm = np.asarray(m).copy()
yy, xx = np.mgrid[0:H, 0:W]
mm[(xx > 868) | (yy < 300)] = 0          # front (left) pincer only; the label's red X area is excluded
claw = Image.fromarray(mm).filter(ImageFilter.GaussianBlur(1.2))

# background: same frame with the bottle painted out (sampled background columns either side)
bg = frame.copy()
bgc = np.asarray(bg).copy()
x0, x1 = 770, 1240
left = bgc[:, x0 - 6:x0 - 2].mean(axis=1, keepdims=True)
right = bgc[:, x1 + 2:x1 + 6].mean(axis=1, keepdims=True)
for i, x in enumerate(range(x0, x1)):
    k = i / (x1 - x0)
    bgc[:420, x] = (left[:420, 0] * (1 - k) + right[:420, 0] * k)
bg = Image.fromarray(bgc.astype(np.uint8)).filter(ImageFilter.GaussianBlur(0))
bg = ImageEnhance.Color(bg).enhance(1.25)
bg = ImageEnhance.Contrast(bg).enhance(1.08)

scroll = gfx2.scroll_img([0.0] * len(gfx2.LINES))
sc = 0.74
scroll = scroll.resize((int(scroll.width * sc), int(scroll.height * sc)), Image.LANCZOS).rotate(4, resample=Image.BICUBIC, expand=True)


def vignette(im, k=0.55):
    v = Image.new("L", (W, H), 0)
    d = ImageDraw.Draw(v)
    d.ellipse((-W * 0.25, -H * 0.35, W * 1.25, H * 1.35), fill=255)
    v = v.filter(ImageFilter.GaussianBlur(160))
    dark = Image.new("RGB", (W, H), (0, 0, 0))
    return Image.composite(im, Image.blend(im, dark, k), v)


def compose(stamp=None, text=None):
    c = vignette(bg, 0.62).convert("RGBA")
    cx, cy = 1000, 0  # scroll centre; bottom edge sits in the claw's grip
    shadow, (ox, oy) = gfx.shadowed(scroll, blur=24, offset=(16, 24), alpha=170)
    cy = 830 - scroll.height / 2
    c.alpha_composite(shadow, (int(cx - shadow.width / 2 + ox), int(cy - shadow.height / 2 + oy)))
    cy = 830 - scroll.height / 2   # bottom roller sits in the claw's grip
    c.alpha_composite(scroll, (int(cx - scroll.width / 2), int(cy - scroll.height / 2)))
    c.paste(vignette(ImageEnhance.Contrast(ImageEnhance.Color(frame).enhance(1.25)).enhance(1.08), 0.62), (0, 0), claw)
    d = ImageDraw.Draw(c)
    if text:
        f = gfx.font("Anton-Regular.ttf", 170)
        x, y = 60, 40
        for line in text:
            d.text((x, y), line, font=f, fill=(255, 222, 40), stroke_width=12, stroke_fill=(10, 10, 10))
            y += 190
    if stamp:
        gfx2._stamp(c, stamp, 1.0, (1560, 840), ang=-12, size=190)
    return c.convert("RGB")


variants = {
    "thumb_A_scroll": compose(),
    "thumb_B_solved": compose(stamp="SOLVED"),
    "thumb_C_notlove": compose(text=["IT'S NOT", "LOVE."]),
}
for name, im in variants.items():
    im.resize((1280, 720), Image.LANCZOS).save(f"{OUT}/{name}.jpg", quality=92)
    print(name)
