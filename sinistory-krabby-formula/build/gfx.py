# Graphics for The Sinistory: matched to the reference videos
# (navy board, pinned Polaroid with hand caption, lower-left typewriter tag, paper cards).
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import numpy as np, math, random

W, H = 1920, 1080
F = "/tmp/claude-0/s/673349582849/scratchpad/fonts/"
NAVY = (18, 24, 41)
PAPER = (246, 243, 236)
INK = (28, 28, 30)
RED = (200, 38, 38)


def font(name, size):
    return ImageFont.truetype(F + name, size)


def navy_bg(seed=1):
    """Dark navy board with a soft vignette and fine grain, like the reference."""
    y, x = np.mgrid[0:H, 0:W]
    d = np.sqrt(((x - W / 2) / (W * 0.62)) ** 2 + ((y - H / 2) / (H * 0.62)) ** 2)
    v = np.clip(1.0 - 0.45 * d ** 2, 0.45, 1.0)
    base = np.array(NAVY, dtype=np.float32)[None, None, :] * v[..., None]
    rng = np.random.default_rng(seed)
    base += rng.normal(0, 2.2, (H, W, 1))
    return Image.fromarray(np.clip(base, 0, 255).astype(np.uint8), "RGB")


def shadowed(layer, blur=18, offset=(10, 16), alpha=150):
    """Return (shadow, layer) where shadow is a blurred black copy of the layer's alpha."""
    a = layer.split()[-1]
    sh = Image.new("RGBA", layer.size, (0, 0, 0, 0))
    sh.putalpha(a.point(lambda p: p * alpha // 255))
    sh = sh.filter(ImageFilter.GaussianBlur(blur))
    return sh, offset


def paste_rot(canvas, layer, center, angle, shadow=True):
    lay = layer.rotate(angle, resample=Image.BICUBIC, expand=True)
    x = int(center[0] - lay.width / 2)
    y = int(center[1] - lay.height / 2)
    if shadow:
        sh, off = shadowed(lay)
        canvas.alpha_composite(sh, (x + off[0], y + off[1]))
    canvas.alpha_composite(lay, (x, y))
    return canvas


def pin(canvas, xy):
    d = ImageDraw.Draw(canvas)
    x, y = xy
    d.ellipse((x - 15, y - 13, x + 17, y + 19), fill=(0, 0, 0, 90))
    d.ellipse((x - 16, y - 16, x + 16, y + 16), fill=(196, 28, 34, 255))
    d.ellipse((x - 9, y - 11, x + 1, y - 2), fill=(240, 120, 120, 255))


def polaroid(photo, caption, angle=-2.6, scale=1.0, bg=None):
    """Pinned Polaroid on navy; caption in a hand-lettered small-caps face."""
    pw, ph = int(1180 * scale), int(810 * scale)
    pad, bottom = int(32 * scale), int(150 * scale)
    card = Image.new("RGBA", (pw + 2 * pad, ph + pad + bottom), PAPER + (255,))
    img = photo.convert("RGB")
    # cover-fit the photo
    r = max(pw / img.width, ph / img.height)
    img = img.resize((math.ceil(img.width * r), math.ceil(img.height * r)), Image.LANCZOS)
    l, t = (img.width - pw) // 2, (img.height - ph) // 2
    card.paste(img.crop((l, t, l + pw, t + ph)), (pad, pad))
    d = ImageDraw.Draw(card)
    f = font("PatrickHandSC-Regular.ttf", int(64 * scale))
    tw = d.textlength(caption, font=f)
    d.text(((card.width - tw) / 2, pad + ph + (bottom - 64 * scale) / 2 - 8 * scale), caption, font=f, fill=INK)
    canvas = (bg or navy_bg()).convert("RGBA")
    paste_rot(canvas, card, (W / 2, H / 2 + 8), angle)
    # pin near the top centre of the rotated card
    a = math.radians(-angle)
    cx, cy = W / 2, H / 2 + 8
    px, py = 0, -card.height / 2 + 26
    pin(canvas, (cx + px * math.cos(a) - py * math.sin(a), cy + px * math.sin(a) + py * math.cos(a)))
    return canvas.convert("RGB")


def tag(text):
    """Lower-left episode tag: dark box, typewriter caps (reference: x50 y967 h65)."""
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    f = font("SpecialElite-Regular.ttf", 33)
    text = text.upper()
    spacing = 1.5
    tw = sum(d.textlength(c, font=f) + spacing for c in text)
    x0, y0, h = 50, 967, 65
    d.rectangle((x0, y0, x0 + tw + 66, y0 + h), fill=(28, 28, 30, 225))
    x = x0 + 33
    for c in text:
        d.text((x, y0 + 15), c, font=f, fill=(240, 238, 232, 255))
        x += d.textlength(c, font=f) + spacing
    return lay


def paper_card(w, h, seed=0):
    rng = np.random.default_rng(seed)
    a = np.ones((h, w, 3), np.float32) * np.array(PAPER, np.float32)
    a += rng.normal(0, 3, (h, w, 1))
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).convert("RGBA")


def scroll(blur=19.0, lines=None, sharp=()):
    """The SECRET FORMULA scroll. Every line is written in full and blurred
    unless its index is in `sharp`, so later beats can bring single lines into focus."""
    lines = lines or ["FLOUR", "BARNACLE SHAVINGS", "SALT", "SEAWEED SAUCE",
                      "BARG'N-MART GROCERIES", "LETTERED JARS  A  TO  R", "SECRET INGREDIENT:  X"]
    w, h = 900, 1000
    s = Image.new("RGBA", (w + 120, h + 160), (0, 0, 0, 0))
    body = paper_card(w, h, 3)
    # warm parchment tint and darker edges
    arr = np.asarray(body).astype(np.float32)
    yy, xx = np.mgrid[0:h, 0:w]
    edge = np.minimum(np.minimum(xx, w - xx), np.minimum(yy, h - yy)) / 90
    k = np.clip(edge, 0, 1)[..., None]
    tint = np.array([233, 214, 170], np.float32)
    arr[..., :3] = arr[..., :3] * 0.25 + tint * 0.75
    arr[..., :3] = arr[..., :3] * (0.78 + 0.22 * k)
    body = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8), "RGBA")
    d = ImageDraw.Draw(body)
    ft = font("Anton-Regular.ttf", 92)
    title = "SECRET FORMULA"
    tw = d.textlength(title, font=ft)
    d.text(((w - tw) / 2, 70), title, font=ft, fill=(60, 30, 20, 255))
    d.line((150, 200, w - 150, 200), fill=(170, 30, 30, 255), width=6)
    txt = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    sharp_layer = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    fl = font("PermanentMarker-Regular.ttf", 50)
    for i, line in enumerate(lines):
        target = sharp_layer if i in sharp else txt
        dd = ImageDraw.Draw(target)
        y = 265 + i * 98
        dd.text((110, y), line, font=fl, fill=(45, 30, 25, 235))
    body.alpha_composite(txt.filter(ImageFilter.GaussianBlur(blur)))
    body.alpha_composite(sharp_layer)
    s.alpha_composite(body, (60, 80))
    # rolled ends
    dr = ImageDraw.Draw(s)
    for y in (40, h + 80):
        dr.rounded_rectangle((20, y, w + 100, y + 80), radius=40, fill=(205, 176, 120, 255), outline=(140, 105, 60, 255), width=4)
        dr.line((40, y + 28, w + 80, y + 28), fill=(232, 208, 160, 255), width=6)
    return s


def scroll_frame(blur=19.0, angle=-2.0, scale=0.92, sharp=()):
    c = navy_bg(5).convert("RGBA")
    s = scroll(blur, sharp=sharp)
    s = s.resize((int(s.width * scale), int(s.height * scale)), Image.LANCZOS)
    paste_rot(c, s, (W / 2, H / 2 + 10), angle)
    return c.convert("RGB")


if __name__ == "__main__":
    import sys
    out = sys.argv[1]
    scroll_frame().save(out + "/scroll_test.png")
    tag("Patty Caper · 2008").save(out + "/tag_test.png")
