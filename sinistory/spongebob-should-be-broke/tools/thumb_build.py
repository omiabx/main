"""Thumbnail: Krabs on his throne with cash, SpongeBob on the floor reaching for pennies. Real frames only."""
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFilter, ImageEnhance, ImageFont
import engine as E, gfx
T = E.SP + "thumb/"
W, H = 1920, 1080


def fill_holes(m):
    inv = (m < 128).astype(np.uint8)
    n, lab = cv2.connectedComponents(inv)
    edge = set(np.unique(np.concatenate([lab[0], lab[-1], lab[:, 0], lab[:, -1]])))
    holes = np.isin(lab, [k for k in range(1, n) if k not in edge])
    m = m.copy(); m[holes] = 255
    return m


def poly_cut(src, t, pts, scale=2, drop_yellow=False):
    im = E.read_frames(src, t, 1)[0]
    im = im.resize((im.size[0] * scale, im.size[1] * scale), Image.LANCZOS)
    w, h = im.size
    m = Image.new("L", im.size, 0)
    ImageDraw.Draw(m).polygon([(x * w, y * h) for x, y in pts], fill=255)
    m = np.asarray(m).copy()
    if drop_yellow:   # paint SpongeBob's thumb out of the cash stack
        a = np.asarray(im).copy()
        hsv = cv2.cvtColor(a, cv2.COLOR_RGB2HSV)
        yel = ((hsv[..., 0] > 18) & (hsv[..., 0] < 36) & (hsv[..., 1] > 110) & (hsv[..., 2] > 140)).astype(np.uint8)
        yel = cv2.dilate(yel, np.ones((9, 9), np.uint8))
        a = cv2.inpaint(a, yel, 9, cv2.INPAINT_TELEA)
        im = Image.fromarray(a)
    m = cv2.GaussianBlur(m, (3, 3), 0)
    out = im.convert("RGBA"); out.putalpha(Image.fromarray(m))
    return out.crop(out.getbbox())


def ellipse_cut(src, t, cx, cy, rx, ry, scale=2):
    im = E.read_frames(src, t, 1)[0]
    im = im.resize((im.size[0] * scale, im.size[1] * scale), Image.LANCZOS)
    w, h = im.size
    m = Image.new("L", im.size, 0)
    ImageDraw.Draw(m).ellipse((cx * w - rx * w, cy * h - ry * h, cx * w + rx * w, cy * h + ry * h), fill=255)
    m = m.filter(ImageFilter.GaussianBlur(1.2))
    out = im.convert("RGBA"); out.putalpha(m)
    return out.crop(out.getbbox())


def outlined(sp, px=7, col=(255, 255, 255), shadow=True):
    a = sp.split()[3]
    pad = px * 4
    big = Image.new("RGBA", (sp.size[0] + 2 * pad, sp.size[1] + 2 * pad), (0, 0, 0, 0))
    aa = Image.new("L", big.size, 0); aa.paste(a, (pad, pad))
    grow = aa.filter(ImageFilter.MaxFilter(2 * px + 1))
    if shadow:
        sh = grow.filter(ImageFilter.GaussianBlur(14)).point(lambda v: int(v * 0.55))
        layer = Image.new("RGBA", big.size, (0, 0, 0, 255)); layer.putalpha(sh)
        big.alpha_composite(layer, (10, 14))
    st = Image.new("RGBA", big.size, col + (255,)); st.putalpha(grow)
    big.alpha_composite(st)
    big.alpha_composite(sp, (pad, pad))
    return big


def scale_to(sp, h=None, w=None):
    f = (h / sp.size[1]) if h else (w / sp.size[0])
    return sp.resize((int(sp.size[0] * f), int(sp.size[1] * f)), Image.LANCZOS)


# background: Bossy Boots, Krabs on his throne (clean disc, no captions)
bg = E.read_frames("clean/s2d1.mp4", 2569.6, 1)[0]
bg = bg.resize((1920, 1440), Image.LANCZOS).crop((0, 100, 1920, 1180))
bg = ImageEnhance.Color(bg).enhance(1.25)
bg = ImageEnhance.Contrast(bg).enhance(1.08).convert("RGBA")
# soft darken on the left so SpongeBob reads
grad = np.tile(np.clip(1 - np.linspace(0, 1, W) * 1.6, 0, 1)[None, :], (H, 1)) * 110
dark = Image.new("RGBA", (W, H), (10, 10, 30, 255)); dark.putalpha(Image.fromarray(grad.astype(np.uint8)))
bg.alpha_composite(dark)

cash = poly_cut("src/f11.mp4", 6933.6, [(0.545, 0.36), (0.625, 0.315), (0.752, 0.352), (0.757, 0.605), (0.665, 0.61), (0.545, 0.615)])
sb = Image.open(T + "cut_sb.png")
a = np.asarray(sb.split()[3]); sb.putalpha(Image.fromarray(fill_holes(a)))
penny = ellipse_cut("src/t07.mp4", 9551.3, 0.517, 0.535, 0.208, 0.268)


def build(text):
    c = bg.copy()
    # cash stacks in Krabs' claws (claws at about x 1150, y 1020 on this canvas)
    s1 = outlined(scale_to(cash, h=300).rotate(4, expand=True, resample=Image.BICUBIC), px=6)
    c.alpha_composite(s1, (790, H - s1.size[1] + 40))
    s2 = outlined(scale_to(cash, h=330).rotate(-5, expand=True, resample=Image.BICUBIC), px=6)
    c.alpha_composite(s2, (1440, H - s2.size[1] + 40))
    s3 = outlined(scale_to(cash, h=250).rotate(-12, expand=True, resample=Image.BICUBIC), px=6)
    c.alpha_composite(s3, (1640, H - s3.size[1] + 30))
    # SpongeBob on the floor, bottom left
    sbo = outlined(scale_to(sb, h=760), px=8)
    c.alpha_composite(sbo, (-60, H - sbo.size[1] + 70))
    # pennies by his hands
    for (x, y, hh, rot) in [(560, 930, 120, 0), (720, 975, 105, 8), (650, 860, 92, -10), (420, 1000, 98, 5)]:
        p = outlined(scale_to(penny, h=hh).rotate(rot, expand=True, resample=Image.BICUBIC), px=4)
        c.alpha_composite(p, (x - p.size[0] // 2, y - p.size[1] // 2))
    if text:
        f = gfx.font("Anton", 190)
        d = ImageDraw.Draw(c)
        d.text((70, 40), text, font=f, fill=(255, 255, 255, 255), stroke_width=12, stroke_fill=(0, 0, 0, 255))
        tw = d.textlength(text, font=f)
        pts = [(80 + i * (tw - 20) / 30, 270 + 7 * np.sin(i / 3)) for i in range(31)]
        d.line(pts, fill=gfx.RED + (255,), width=18, joint="curve")
    return c.convert("RGB")


for name, txt in [("A", "PAYDAY"), ("B", None)]:
    im = build(txt)
    im.save(T + f"thumb_{name}_1920.png")
    im.resize((1280, 720), Image.LANCZOS).save(T + f"thumb_{name}.jpg", quality=92)
print("ok")
