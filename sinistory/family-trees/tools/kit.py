"""The Sinistory visual kit: backgrounds, polaroid, family-tree boxes, cards, tags, stamps."""
import math, subprocess
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter

W, H, FPS = 1920, 1080, 30
ROOT = '/tmp/claude-0/s/071514733516/scratchpad'
FONT = {
    'marker': f'{ROOT}/fonts/PermanentMarker-Regular.ttf',
    'anton': f'{ROOT}/fonts/Anton-Regular.ttf',
    'type': f'{ROOT}/fonts/SpecialElite-Regular.ttf',
    'mono': f'{ROOT}/fonts/CourierPrime-Bold.ttf',
    'hand': f'{ROOT}/fonts/Caveat.ttf',
}
_fc = {}


def font(name, size):
    k = (name, size)
    if k not in _fc:
        _fc[k] = ImageFont.truetype(FONT[name], size)
    return _fc[k]


INK = (27, 27, 30)
CREAM = (244, 240, 232)
PAPER = (236, 227, 205)
RED = (196, 38, 45)
NAVY = (18, 24, 41)

rng = np.random.default_rng(3)


# ---------------------------------------------------------------- easing
def clamp(x, a=0.0, b=1.0):
    return max(a, min(b, x))


def ease_out_back(x, k=1.9):
    x = clamp(x)
    return 1 + (k + 1) * (x - 1) ** 3 + k * (x - 1) ** 2


def ease_io(x):
    x = clamp(x)
    return 4 * x ** 3 if x < .5 else 1 - (-2 * x + 2) ** 3 / 2


def ease_out(x):
    x = clamp(x)
    return 1 - (1 - x) ** 3


def ease_in(x):
    x = clamp(x)
    return x ** 3


# ---------------------------------------------------------------- backgrounds
def _grain(h, w, amt):
    return rng.normal(0, amt, (h, w, 1)).astype(np.float32)


def _vignette(h, w, strength):
    y, x = np.mgrid[0:h, 0:w].astype(np.float32)
    r = np.sqrt(((x - w / 2) / (w / 2)) ** 2 + ((y - h / 2) / (h / 2)) ** 2) / math.sqrt(2)
    return (1 - strength * r ** 1.8)[..., None]


def navy_bg():
    base = np.array([22, 29, 49], np.float32)[None, None]
    img = np.ones((H, W, 3), np.float32) * base
    img *= _vignette(H, W, 0.65)
    low = cv2.resize(rng.normal(0, 1, (18, 32)).astype(np.float32), (W, H), interpolation=cv2.INTER_CUBIC)[..., None]
    img += low * 2.0 + _grain(H, W, 2.2)
    return np.clip(img, 0, 255)


def paper_bg():
    base = np.array(PAPER, np.float32)[None, None]
    img = np.ones((H, W, 3), np.float32) * base
    low = cv2.resize(rng.normal(0, 1, (12, 20)).astype(np.float32), (W, H), interpolation=cv2.INTER_CUBIC)[..., None]
    fib = cv2.GaussianBlur(rng.normal(0, 1, (H, W)).astype(np.float32), (0, 0), 1.2)[..., None]
    img += low * 5 + fib * 6 + _grain(H, W, 2.5)
    img *= _vignette(H, W, 0.22)
    return np.clip(img, 0, 255)


# ---------------------------------------------------------------- sprites
def to_sprite(pil_rgba):
    a = np.asarray(pil_rgba.convert('RGBA')).astype(np.float32)
    a[..., :3] *= a[..., 3:4] / 255.0  # premultiply
    return a


def place(canvas, spr, cx, cy, s=1.0, rot=0.0, alpha=1.0):
    """Composite premultiplied RGBA sprite centred at (cx,cy), scaled s, rotated rot degrees (ccw)."""
    if alpha <= 0.002 or s <= 0.001:
        return
    h, w = spr.shape[:2]
    M = cv2.getRotationMatrix2D((w / 2, h / 2), rot, s)
    M[0, 2] += cx - w / 2
    M[1, 2] += cy - h / 2
    pts = np.array([[0, 0, 1], [w, 0, 1], [0, h, 1], [w, h, 1]], np.float32) @ M.T
    x0, y0 = np.floor(pts.min(0)).astype(int)
    x1, y1 = np.ceil(pts.max(0)).astype(int)
    X0, Y0, X1, Y1 = max(0, x0), max(0, y0), min(canvas.shape[1], x1), min(canvas.shape[0], y1)
    if X1 <= X0 or Y1 <= Y0:
        return
    M2 = M.copy()
    M2[0, 2] -= X0
    M2[1, 2] -= Y0
    interp = cv2.INTER_AREA if s < 0.7 else cv2.INTER_LINEAR
    warped = cv2.warpAffine(spr, M2, (X1 - X0, Y1 - Y0), flags=interp, borderMode=cv2.BORDER_CONSTANT, borderValue=0)
    a = warped[..., 3:4] / 255.0 * alpha
    reg = canvas[Y0:Y1, X0:X1]
    reg *= (1 - a)
    reg += warped[..., :3] * alpha


def camera(frame, z=1.0, dx=0.0, dy=0.0, rot=0.0):
    if abs(z - 1) < 1e-4 and dx == 0 and dy == 0 and rot == 0:
        return frame
    M = cv2.getRotationMatrix2D((W / 2, H / 2), rot, z)
    M[0, 2] += dx
    M[1, 2] += dy
    return cv2.warpAffine(frame, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)


def shadowed(pil_rgba, blur=14, off=(8, 12), opacity=0.45, pad=40):
    w, h = pil_rgba.size
    out = Image.new('RGBA', (w + 2 * pad, h + 2 * pad), (0, 0, 0, 0))
    sh = Image.new('RGBA', out.size, (0, 0, 0, 0))
    alpha = pil_rgba.split()[3].point(lambda v: int(v * opacity))
    sh.paste((0, 0, 0, 255), (pad + off[0], pad + off[1]), alpha)
    sh = sh.filter(ImageFilter.GaussianBlur(blur))
    out = Image.alpha_composite(out, sh)
    out.alpha_composite(pil_rgba, (pad, pad))
    return out


# ---------------------------------------------------------------- source frames
def src_frame(path, t):
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-ss', f'{t:.3f}', '-i', path, '-frames:v', '1',
                          '-f', 'image2pipe', '-vcodec', 'png', '-'], capture_output=True).stdout
    import io
    return Image.open(io.BytesIO(raw)).convert('RGB')


def crop169(img, cy=None, cx=None):
    w, h = img.size
    ch = w * 9 / 16
    if ch > h:
        cw, ch = h * 16 / 9, h
    else:
        cw = w
    cx = w / 2 if cx is None else cx
    cy = h / 2 if cy is None else cy
    x0, y0 = cx - cw / 2, max(0, min(h - ch, cy - ch / 2))
    return img.crop((round(x0), round(y0), round(x0 + cw), round(y0 + ch)))


# ---------------------------------------------------------------- polaroid
def pin(r=26):
    s = 4
    im = Image.new('RGBA', (r * 2 * s + 40, r * 2 * s + 40), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    c = im.size[0] // 2
    d.ellipse([c - r * s + 10, c - r * s + 16, c + r * s + 10, c + r * s + 16], fill=(0, 0, 0, 110))
    im = im.filter(ImageFilter.GaussianBlur(10))
    d = ImageDraw.Draw(im)
    d.ellipse([c - r * s, c - r * s, c + r * s, c + r * s], fill=(176, 22, 30, 255))
    d.ellipse([c - r * s * .82, c - r * s * .86, c + r * s * .7, c + r * s * .62], fill=(214, 40, 48, 255))
    d.ellipse([c - r * s * .5, c - r * s * .62, c - r * s * .05, c - r * s * .2], fill=(255, 190, 190, 230))
    return im.resize((im.size[0] // s, im.size[1] // s), Image.LANCZOS)


def polaroid(photo, caption, scale=2):
    """Card at `scale`x of on-screen size. Returns (PIL RGBA card with shadow, photo centre, card centre, photo width)."""
    pw, ph = 1180 * scale, 664 * scale
    m, bottom = 30 * scale, 125 * scale
    cw, chh = pw + 2 * m, m + ph + bottom
    card = Image.new('RGBA', (cw, chh), CREAM + (255,))
    # faint paper tone
    tone = (np.asarray(card).astype(np.float32))
    tone[..., :3] += rng.normal(0, 2.0, (chh, cw, 1))
    card = Image.fromarray(np.clip(tone, 0, 255).astype(np.uint8), 'RGBA')
    card.paste(photo.resize((pw, ph), Image.LANCZOS), (m, m))
    d = ImageDraw.Draw(card)
    f = font('marker', 46 * scale)
    tw = d.textlength(caption, font=f)
    d.text(((cw - tw) / 2, m + ph + (bottom - 58 * scale) / 2), caption, font=f, fill=INK)
    p = pin(13 * scale)
    card.alpha_composite(p, (cw // 2 - p.size[0] // 2, m - p.size[1] // 2 + 4 * scale))
    pad = 60 * scale
    card = shadowed(card, blur=16 * scale, off=(10 * scale, 16 * scale), opacity=0.55, pad=pad)
    photo_c = (pad + m + pw / 2, pad + m + ph / 2)
    card_c = (pad + cw / 2, pad + chh / 2)
    return card, photo_c, card_c, pw


def polaroid_frame(bg, spr, anchor, screen, s, rot):
    """Place sprite so that `anchor` (sprite px) lands on `screen`, with scale s and rotation rot."""
    canvas = bg.copy()
    h, w = spr.shape[:2]
    M = cv2.getRotationMatrix2D(anchor, rot, s)
    M[0, 2] += screen[0] - anchor[0]
    M[1, 2] += screen[1] - anchor[1]
    warped = cv2.warpAffine(spr, M, (W, H), flags=cv2.INTER_AREA if s < .7 else cv2.INTER_LINEAR,
                            borderMode=cv2.BORDER_CONSTANT, borderValue=0)
    a = warped[..., 3:4] / 255.0
    return canvas * (1 - a) + warped[..., :3]


# ---------------------------------------------------------------- family tree box
def tree_box(portrait, name, species, bar, w=330, ph=300, unknown=False):
    bar_h, lab_h = 64, 62
    h = bar_h + ph + lab_h + 14
    im = Image.new('RGBA', (w, h), (252, 251, 247, 255))
    d = ImageDraw.Draw(im)
    d.rectangle([0, 0, w, bar_h], fill=bar)
    f = font('anton', 44)
    tw = d.textlength(name, font=f)
    d.text(((w - tw) / 2, 2), name, font=f, fill=(255, 255, 255))
    inner = w - 28
    if unknown:
        d.rectangle([14, bar_h + 7, 14 + inner, bar_h + 7 + ph - 14], fill=(226, 222, 212))
        fq = font('anton', 220)
        qw = d.textlength('?', font=fq)
        d.text((14 + (inner - qw) / 2, bar_h + 7 + (ph - 14) / 2 - 175), '?', font=fq, fill=RED)
    else:
        im.paste(portrait.resize((inner, ph - 14), Image.LANCZOS), (14, bar_h + 7))
        d.rectangle([14, bar_h + 7, 14 + inner, bar_h + 7 + ph - 14], outline=(40, 40, 40), width=2)
    fs = font('mono', 34)
    sw = d.textlength(species, font=fs)
    d.text(((w - sw) / 2, bar_h + ph + 12), species, font=fs, fill=INK)
    d.rectangle([0, 0, w - 1, h - 1], outline=(60, 60, 60), width=2)
    return shadowed(im, blur=10, off=(6, 9), opacity=0.35, pad=30)


def empty_slot(w=330, h=440):
    pad = 30
    im = Image.new('RGBA', (w + 2 * pad, h + 2 * pad), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    dash = 22
    for x in range(0, w, dash * 2):
        d.line([pad + x, pad, pad + min(w, x + dash), pad], fill=(90, 85, 75, 200), width=4)
        d.line([pad + x, pad + h, pad + min(w, x + dash), pad + h], fill=(90, 85, 75, 200), width=4)
    for y in range(0, h, dash * 2):
        d.line([pad, pad + y, pad, pad + min(h, y + dash)], fill=(90, 85, 75, 200), width=4)
        d.line([pad + w, pad + y, pad + w, pad + min(h, y + dash)], fill=(90, 85, 75, 200), width=4)
    return im


def ink_line(canvas, p0, p1, prog, width=7, color=INK):
    if prog <= 0:
        return
    x = p0[0] + (p1[0] - p0[0]) * clamp(prog)
    y = p0[1] + (p1[1] - p0[1]) * clamp(prog)
    cv2.line(canvas, (int(p0[0]), int(p0[1])), (int(x), int(y)), color, width, cv2.LINE_AA)


# ---------------------------------------------------------------- stamp
def stamp(text, color=RED, size=120, sub=None, rot_pad=40):
    f = font('anton', size)
    tmp = ImageDraw.Draw(Image.new('RGBA', (10, 10)))
    tw = tmp.textlength(text, font=f)
    bb = tmp.textbbox((0, 0), text, font=f)
    th = bb[3] - bb[1]
    sub_h = 0
    if sub:
        fs = font('type', int(size * .28))
        sw = tmp.textlength(sub, font=fs)
        sub_h = int(size * .4)
        tw = max(tw, sw)
    pad = int(size * .28)
    w, h = int(tw + 2 * pad), int(th + 2 * pad + sub_h)
    im = Image.new('RGBA', (w + 2 * rot_pad, h + 2 * rot_pad), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    o = rot_pad
    lw = max(4, size // 18)
    d.rounded_rectangle([o, o, o + w, o + h], radius=size // 8, outline=color + (255,), width=lw)
    d.rounded_rectangle([o + lw * 2, o + lw * 2, o + w - lw * 2, o + h - lw * 2], radius=size // 10, outline=color + (255,), width=max(2, lw // 2))
    d.text((o + (w - tmp.textlength(text, font=f)) / 2, o + pad - bb[1]), text, font=f, fill=color + (255,))
    if sub:
        d.text((o + (w - tmp.textlength(sub, font=fs)) / 2, o + pad + th + int(size * .08)), sub, font=fs, fill=color + (255,))
    a = np.asarray(im).astype(np.float32)
    grit = cv2.GaussianBlur(rng.random(a.shape[:2]).astype(np.float32), (0, 0), 1.3)
    mask = np.clip((grit - 0.30) * 5, 0.25, 1.0)
    a[..., 3] *= mask * 0.92
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), 'RGBA')


# ---------------------------------------------------------------- tag (lower-left episode label)
def tag(text):
    f = font('type', 30)
    tmp = ImageDraw.Draw(Image.new('RGBA', (10, 10)))
    tw = tmp.textlength(text, font=f)
    w, h = int(tw + 36), 50
    im = Image.new('RGBA', (w, h), (12, 16, 28, 215))
    d = ImageDraw.Draw(im)
    d.rectangle([0, 0, 5, h], fill=RED + (255,))
    d.text((22, 9), text, font=f, fill=CREAM)
    return im


# ---------------------------------------------------------------- index card
def index_card(w=1320, h=720, ruled=True):
    im = Image.new('RGBA', (w, h), (250, 247, 238, 255))
    d = ImageDraw.Draw(im)
    if ruled:
        d.line([0, 150, w, 150], fill=(214, 92, 98), width=3)
        for y in range(210, h - 20, 62):
            d.line([0, y, w, y], fill=(150, 185, 215), width=2)
    a = np.asarray(im).astype(np.float32)
    a[..., :3] += rng.normal(0, 2.2, (h, w, 1))
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), 'RGBA')
