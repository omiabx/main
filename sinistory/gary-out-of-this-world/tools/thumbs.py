"""Two thumbnails (1280x720 JPG) for the A/B title test.

A  "Gary is out of this world (LITERALLY)"  -> alien Gary in a tractor beam
B  "Why Gary Isn't Really a Snail..."      -> giant evil Gary over a burning Bikini Bottom

Both are built from Chatterbox Gary (2018) frames: Gary is cut out of the plain
blue backdrop at 135.6 s; the town comes from the dream at 142.0 s. Nothing is
generated; recolours, glows, the beam and the stars are drawn here.
"""
import os, subprocess, numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageEnhance, ImageChops
from sinlib import EP, OUT, ANTON

TW, TH = 1280, 720
SRC = os.path.join(EP, 't4_4.mp4')


def grab(t, w=1280, h=720):
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-ss', str(t), '-i', SRC, '-frames:v', '1', '-vf',
                          f'scale={w}:{h}:flags=lanczos,setsar=1', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'],
                         capture_output=True).stdout
    return Image.frombuffer('RGB', (w, h), raw)


def gary_cutout():
    """Key Gary off the blue backdrop by flood-filling the background from the crop's edges."""
    f = grab(135.6, 1704, 960)
    box = (380, 120, 1340, 960)                          # Gary only; the flower outline stays outside
    im = f.crop(box).convert('RGB')
    mark = im.copy()
    w, h = im.size
    for x, y in [(0, 0), (w - 1, 0), (0, h // 2), (w - 1, h // 2), (w // 2, 0), (0, h - 1), (w - 1, h - 1)]:
        ImageDraw.floodfill(mark, (x, y), (255, 0, 255), thresh=70)
    a = np.array(mark)
    bg = (a[..., 0] == 255) & (a[..., 1] == 0) & (a[..., 2] == 255)
    alpha = Image.fromarray(np.where(bg, 0, 255).astype(np.uint8)).filter(ImageFilter.MinFilter(3)).filter(ImageFilter.GaussianBlur(1.2))
    im = im.convert('RGBA'); im.putalpha(alpha)
    return im.crop(im.getbbox())


def outlined_text(img, xy, text, size, fill, stroke=14, shadow=True, angle=0):
    f = ANTON(size)
    layer = Image.new('RGBA', img.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    if shadow:
        d.text((xy[0] + 10, xy[1] + 12), text, font=f, fill=(0, 0, 0, 170), stroke_width=stroke, stroke_fill=(0, 0, 0, 170))
    d.text(xy, text, font=f, fill=fill, stroke_width=stroke, stroke_fill=(0, 0, 0, 255))
    if angle: layer = layer.rotate(angle, Image.BICUBIC, center=xy)
    img.alpha_composite(layer)


def glow(img, center, r, color, strength=1.0):
    g = Image.new('RGBA', img.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(g)
    d.ellipse((center[0] - r, center[1] - r, center[0] + r, center[1] + r), fill=color + (int(255 * strength),))
    img.alpha_composite(g.filter(ImageFilter.GaussianBlur(r * 0.6)))


def recolor_body(g, src_rgb_range, new_rgb):
    """Swap Gary's pale-blue body for new_rgb, keeping the shading."""
    a = np.array(g).astype(np.float32)
    r, gg, b = a[..., 0], a[..., 1], a[..., 2]
    body = (b > 170) & (b > r + 25) & (gg > 140) & (a[..., 3] > 0)
    lum = (0.3 * r + 0.59 * gg + 0.11 * b) / 215.0
    for i in range(3):
        a[..., i] = np.where(body, np.clip(new_rgb[i] * lum, 0, 255), a[..., i])
    return Image.fromarray(a.astype(np.uint8))


def eyes_xy(g):
    """Centres and radii of the two yellow-green eyeballs."""
    a = np.array(g).astype(int)
    m = (a[..., 0] > 160) & (a[..., 1] > 185) & (a[..., 2] < 175) & (a[..., 1] > a[..., 2] + 40) & (a[..., 3] > 200)
    m[int(g.height * 0.42):] = False
    ys, xs = np.nonzero(m)
    out = []
    for sel in (xs < np.median(xs), xs >= np.median(xs)):
        x, y = xs[sel], ys[sel]
        out.append((float(x.mean()), float(y.mean()), float(x.max() - x.min() + y.max() - y.min()) / 4))
    return out


def thumb_alien(g):
    rng = np.random.default_rng(5)
    bg = Image.new('RGBA', (TW, TH), (6, 8, 22, 255))
    d = ImageDraw.Draw(bg)
    for _ in range(420):
        x, y = rng.integers(0, TW), rng.integers(0, TH); s = rng.choice([1, 1, 1, 2, 2, 3])
        c = int(rng.integers(140, 255)); d.ellipse((x, y, x + s, y + s), fill=(c, c, c + 0 if c > 250 else c, 255))
    neb = Image.new('RGBA', (TW, TH), (0, 0, 0, 0))
    glow(neb, (980, 160), 360, (80, 30, 140), 0.55); glow(neb, (220, 620), 300, (20, 90, 120), 0.45)
    bg.alpha_composite(neb)
    # tractor beam from a saucer off the top edge
    beam = Image.new('RGBA', (TW, TH), (0, 0, 0, 0))
    ImageDraw.Draw(beam).polygon([(840, -20), (960, -20), (1230, 720), (560, 720)], fill=(140, 255, 140, 90))
    bg.alpha_composite(beam.filter(ImageFilter.GaussianBlur(18)))
    ImageDraw.Draw(bg).ellipse((720, -70, 1080, 40), fill=(150, 160, 175, 255), outline=(40, 40, 50, 255), width=6)
    for i in range(5):
        x = 760 + i * 70; ImageDraw.Draw(bg).ellipse((x, 6, x + 26, 28), fill=(170, 255, 170, 255))
    a = recolor_body(g, None, (120, 255, 120))
    s = 470 / a.height
    a = a.resize((int(a.width * s), int(a.height * s)), Image.LANCZOS).rotate(-10, Image.BICUBIC, expand=True)
    gx, gy = 640, 200
    halo = Image.new('RGBA', (TW, TH), (0, 0, 0, 0))
    halo.paste((140, 255, 140, 255), (gx, gy), a.split()[3])
    bg.alpha_composite(halo.filter(ImageFilter.GaussianBlur(26)))
    bg.alpha_composite(a, (gx, gy))
    for ex, ey, er in eyes_xy(a):
        glow(bg, (gx + ex, gy + ey), er * 1.7, (120, 255, 90), 0.9)
        ImageDraw.Draw(bg).ellipse((gx + ex - er * 0.95, gy + ey - er * 0.95, gx + ex + er * 0.95, gy + ey + er * 0.95), fill=(150, 255, 120, 255), outline=(20, 60, 20, 255), width=4)
        ImageDraw.Draw(bg).ellipse((gx + ex - er * 0.4, gy + ey - er * 0.4, gx + ex + er * 0.4, gy + ey + er * 0.4), fill=(240, 255, 235, 255))
    outlined_text(bg, (44, 70), 'NOT A', 180, (255, 236, 60, 255))
    outlined_text(bg, (44, 290), 'SNAIL', 240, (255, 236, 60, 255))
    return bg


def thumb_giant(g):
    town = grab(142.0)
    # remove the small Gary at the top by painting the sky over him (the giant covers the rest)
    a = np.array(town)
    a[0:135, 500:780] = a[0:135, 380:381]          # paint the sky over the small Gary, row by row
    town = Image.fromarray(a)
    t = ImageEnhance.Brightness(town).enhance(0.62)
    red = Image.new('RGB', (TW, TH), (190, 40, 10))
    t = ImageChops.blend(t, ImageChops.multiply(t, red).point(lambda v: min(255, int(v * 2.2))), 0.55).convert('RGBA')
    big = g.resize((int(g.width * 640 / g.height), 640), Image.LANCZOS)
    big = ImageEnhance.Brightness(big).enhance(0.85)
    gx, gy = 470, -10
    shadow = Image.new('RGBA', (TW, TH), (0, 0, 0, 0))
    shadow.paste((0, 0, 0, 200), (gx + 30, gy + 40), big.split()[3])
    t.alpha_composite(shadow.filter(ImageFilter.GaussianBlur(30)))
    rim = Image.new('RGBA', (TW, TH), (0, 0, 0, 0))
    rim.paste((255, 120, 20, 255), (gx, gy), big.split()[3])
    t.alpha_composite(rim.filter(ImageFilter.GaussianBlur(22)))
    t.alpha_composite(big, (gx, gy))
    d = ImageDraw.Draw(t)
    eyes = eyes_xy(big)
    for i, (ex, ey, er) in enumerate(eyes):
        cx, cy = gx + ex, gy + ey
        glow(t, (cx, cy), er * 1.3, (255, 30, 0), 0.9)
        d.ellipse((cx - er * 0.55, cy - er * 0.2, cx + er * 0.55, cy + er * 0.9), fill=(255, 40, 20, 255))
        d.ellipse((cx - er * 0.22, cy + er * 0.15, cx + er * 0.22, cy + er * 0.6), fill=(255, 225, 150, 255))
        # angry lid: the top of the eyeball shaded dark above a slanted line, low on the inner side
        inner = 1 if i == 0 else -1
        lo, hi = cy - er * 0.05, cy - er * 0.65
        xl, xr = cx - er * 1.2, cx + er * 1.2
        m = Image.new('L', (TW, TH), 0); md = ImageDraw.Draw(m)
        md.polygon([(xl, cy - er * 2), (xr, cy - er * 2), (xr, lo if inner > 0 else hi), (xl, hi if inner > 0 else lo)], fill=255)
        e = Image.new('L', (TW, TH), 0); ImageDraw.Draw(e).ellipse((cx - er * 1.05, cy - er * 1.05, cx + er * 1.05, cy + er * 1.05), fill=255)
        t.paste((40, 14, 10, 255), (0, 0), ImageChops.multiply(m, e))
        y0 = lo if inner > 0 else hi; y1 = hi if inner > 0 else lo
        d.line((xl + er * 0.2, (y1 * 0.8 + y0 * 0.2) if inner > 0 else (y0 * 0.2 + y1 * 0.8), xr - er * 0.2, (y0 * 0.8 + y1 * 0.2)), fill=(15, 5, 5, 255), width=max(4, int(er * 0.12)))
    # foreground: the bottom of the town again so Gary stands behind it
    fg = t.copy()
    front = Image.fromarray(np.array(ImageChops.blend(ImageEnhance.Brightness(town).enhance(0.62).convert('RGB'),
                                                      ImageChops.multiply(ImageEnhance.Brightness(town).enhance(0.62), red).point(lambda v: min(255, int(v * 2.2))), 0.55)))
    mask = Image.new('L', (TW, TH), 0)
    ImageDraw.Draw(mask).rectangle((0, 610, TW, TH), fill=255)
    t.paste(front, (0, 0), mask.filter(ImageFilter.GaussianBlur(10)))
    outlined_text(t, (40, 40), 'RUN.', 250, (255, 255, 255, 255))
    return t


if __name__ == '__main__':
    g = gary_cutout()
    os.makedirs(OUT, exist_ok=True)
    g.save(os.path.join(OUT, '_gary_cutout.png'))
    thumb_alien(g).convert('RGB').save(os.path.join(OUT, 'thumbnail_A_alien_gary.jpg'), quality=92)
    thumb_giant(g).convert('RGB').save(os.path.join(OUT, 'thumbnail_B_giant_gary.jpg'), quality=92)
    print('ok')
