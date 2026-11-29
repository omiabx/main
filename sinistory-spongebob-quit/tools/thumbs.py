import sys, os, numpy as np, cv2
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import engine as E
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageEnhance

TW, TH = 1280, 720
OUT = sys.argv[1] if len(sys.argv) > 1 else 'out'

def frame(src, t, w=1920):
    f = E.still(src, t, w)
    return Image.fromarray(f).filter(ImageFilter.UnsharpMask(2, 60, 2))

def navy():
    a = E.radial(E.C['navy_c'], E.C['navy_e']); a = cv2.resize(a, (TW, TH)) + np.random.default_rng(3).normal(0, 4, (TH, TW, 1))
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).convert('RGBA')

def F(k, s): return ImageFont.truetype(E.FONT[k], s)
def shadow_text(base, xy, text, font, fill, sh=10, blur=8):
    lay = Image.new('RGBA', base.size, (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    d.text((xy[0] + sh * 0.6, xy[1] + sh), text, font=font, fill=(0, 0, 0, 200)); lay = lay.filter(ImageFilter.GaussianBlur(blur))
    base.alpha_composite(lay); ImageDraw.Draw(base).text(xy, text, font=font, fill=fill)

def save(img, name):
    p = os.path.join(OUT, name); img.convert('RGB').save(p, quality=92, optimize=True, progressive=True)
    print(name, os.path.getsize(p) // 1024, 'KB')

# ---------------- A: SOLD / 62¢
def thumb_a():
    base = navy()
    ph = frame('bornagain', 592.0)                 # 1920x1440 (4:3)
    w0, h0 = ph.size
    crop = ph.crop((int(w0 * 0.18), int(h0 * 0.06), int(w0 * 0.90), int(h0 * 0.86)))  # face + tie
    crop = ImageEnhance.Color(crop).enhance(1.15).resize((int(760 * crop.width / crop.height), 760), Image.LANCZOS)
    m = Image.new('L', crop.size, 255); g = np.linspace(0, 255, 180).astype(np.uint8)
    ma = np.array(m); ma[:, :180] = np.minimum(ma[:, :180], g[None, :]); m = Image.fromarray(ma)
    base.paste(crop, (TW - crop.width + 60, -20), m)
    vign = Image.new('RGBA', base.size, (0, 0, 0, 0)); d = ImageDraw.Draw(vign)
    for i in range(60): d.rectangle([i, i, TW - i, TH - i], outline=(0, 0, 0, int(3.5 * (60 - i))))
    base.alpha_composite(vign)
    shadow_text(base, (46, 20), 'SOLD', F('anton', 250), E.C['card'] + (255,))
    ul = Image.new('RGBA', base.size, (0, 0, 0, 0)); E.marker_line(ImageDraw.Draw(ul), 56, 470, 318, 1.0, 14, 5); base.alpha_composite(ul)
    tag = Image.new('RGBA', (440, 300), E.C['card'] + (255,)); d = ImageDraw.Draw(tag)
    d.text((44, 6), 'FOR', font=F('type', 44), fill=(70, 64, 56, 255))
    d.text((40, 30), '62¢', font=F('anton', 220), fill=E.C['red'] + (255,))
    d.ellipse([380, 16, 412, 48], outline=(140, 130, 110, 255), width=5)
    base.alpha_composite(E.rotated_card(tag, -5), (20, 300))
    save(base, 'thumbnail_A_sold_62c.jpg')

# ---------------- B: CONTRACT TERM: FOREVER + skeleton polaroid
def thumb_b():
    base = navy()
    card = Image.new('RGBA', (820, 560), E.C['card'] + (255,)); d = ImageDraw.Draw(card)
    d.text((50, 30), 'EMPLOYEE CONTRACT', font=F('anton', 76), fill=E.C['ink'] + (255,)); d.line([(54, 140), (770, 140)], fill=E.C['ink'] + (255,), width=4)
    ft = F('type', 40)
    for k, ln in enumerate(['NAME:  SPONGEBOB', 'PAY:   REFUSED', 'TERM:']): d.text((56, 175 + k * 70), ln, font=ft, fill=(40, 36, 32, 255))
    d.text((120, 345), 'FOREVER', font=F('hand', 112), fill=E.C['red'] + (255,))
    d.ellipse([90, 335, 770, 520], outline=E.C['red'] + (255,), width=9)
    base.alpha_composite(E.rotated_card(card, -3), (10, 70))
    ph = frame('strike', 704.6, 1100); pw, phh = ph.size
    ph = ph.crop((int(pw * 0.03), 0, int(pw * 0.97), phh)).resize((440, 386), Image.LANCZOS).convert('RGBA')
    pol = Image.new('RGBA', (480, 510), E.C['polaroid'] + (255,)); pol.alpha_composite(ph, (20, 20))
    dd = ImageDraw.Draw(pol); dd.text((34, 428), 'one eternity later', font=F('hand', 40), fill=E.C['ink'] + (255,)); E.pushpin(dd, 240, 14, 16)
    base.alpha_composite(E.rotated_card(pol, 5), (760, 70))
    save(base, 'thumbnail_B_forever.jpg')

if "C" not in sys.argv[2:]: thumb_a(); thumb_b()

# ---------------- C: chained, grinning (Welcome to the Chum Bucket, 651.5 s: right after "workin' all day for free")
def chain_layer(size, pts, scale=2):
    W2, H2 = size[0] * scale, size[1] * scale
    lay = Image.new('RGBA', (W2, H2), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    P = np.array(pts, float) * scale
    seg = np.cumsum(np.r_[0, np.hypot(*np.diff(P, axis=0).T)]); L = 42 * scale
    k = 0
    for s in np.arange(0, seg[-1], L):
        i = np.searchsorted(seg, s) - 1; i = max(0, min(i, len(P) - 2)); f = (s - seg[i]) / (seg[i + 1] - seg[i] + 1e-9)
        c = P[i] + (P[i + 1] - P[i]) * f; tvec = (P[i + 1] - P[i]); ang = np.arctan2(tvec[1], tvec[0])
        u = np.array([np.cos(ang), np.sin(ang)]); n = np.array([-u[1], u[0]])
        if k % 2 == 0:  # flat link (ring)
            for wdt, col in ((26, (25, 25, 30, 255)), (16, (150, 155, 162, 255)), (5, (232, 235, 238, 255))):
                pts_e = [tuple(c + u * 33 * scale * np.cos(a) + n * 17 * scale * np.sin(a)) for a in np.linspace(0, 2 * np.pi, 40)]
                d.line(pts_e + [pts_e[0]], fill=col, width=wdt * scale // 2 * 2 // 2, joint='curve')
        else:  # edge-on link
            a0, a1 = tuple(c - u * 30 * scale), tuple(c + u * 30 * scale)
            for wdt, col in ((26, (25, 25, 30, 255)), (16, (140, 145, 152, 255)), (5, (225, 228, 232, 255))):
                d.line([a0, a1], fill=col, width=wdt * scale // 2 * 2 // 2)
        k += 1
    return lay.resize(size, Image.LANCZOS)

def padlock(scale=1.0):
    w, h = int(120 * scale), int(150 * scale); im = Image.new('RGBA', (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.arc([w * 0.2, 0, w * 0.8, h * 0.6], 180, 360, fill=(30, 30, 34, 255), width=int(22 * scale))
    d.arc([w * 0.2, 0, w * 0.8, h * 0.6], 180, 360, fill=(160, 165, 170, 255), width=int(12 * scale))
    d.rounded_rectangle([0, h * 0.35, w, h], radius=int(16 * scale), fill=(176, 140, 52, 255), outline=(40, 32, 20, 255), width=int(6 * scale))
    d.rounded_rectangle([w * 0.12, h * 0.42, w * 0.5, h * 0.55], radius=6, fill=(225, 195, 110, 255))
    d.ellipse([w * 0.42, h * 0.58, w * 0.58, h * 0.72], fill=(30, 26, 18, 255)); d.rectangle([w * 0.47, h * 0.68, w * 0.53, h * 0.85], fill=(30, 26, 18, 255))
    return im

def thumb_c():
    fr = frame('chum', 651.5, 1280).convert('RGBA')           # 1280x960
    fr = ImageEnhance.Color(fr).enhance(1.12)
    path = [(470, 690), (525, 770), (625, 825), (760, 845), (900, 825), (1010, 770), (1080, 700)]
    ch = chain_layer(fr.size, path)
    sh = Image.new('RGBA', fr.size, (0, 0, 0, 0)); sh.alpha_composite(ch.filter(ImageFilter.GaussianBlur(6)).point(lambda v: v), (6, 10))
    sa = np.array(sh); sa[..., :3] = 0; sa[..., 3] = (sa[..., 3] * 0.5).astype(np.uint8); fr.alpha_composite(Image.fromarray(sa)); fr.alpha_composite(ch)
    pl = padlock(0.72); fr.alpha_composite(pl, (760 - pl.width // 2, 826))
    crop = fr.crop((0, 250, 1280, 970)) if fr.height >= 970 else fr.crop((0, fr.height - 720, 1280, fr.height))
    base = crop.copy()
    vign = Image.new('RGBA', base.size, (0, 0, 0, 0)); d = ImageDraw.Draw(vign)
    for i in range(70): d.rectangle([i, i, TW - i, TH - i], outline=(5, 8, 20, int(3.2 * (70 - i))))
    base.alpha_composite(vign)
    lab = Image.new('RGBA', (640, 140), E.C['card'] + (255,)); dl = ImageDraw.Draw(lab)
    fl = F('anton', 100); bb = dl.textbbox((0, 0), 'WORKS FOR FREE', font=fl); dl.text(((640 - bb[2]) / 2, 6), 'WORKS FOR FREE', font=fl, fill=E.C['ink'] + (255,))
    E.pushpin(dl, 320, 12, 13)
    base.alpha_composite(E.rotated_card(lab, 3), (575, -30))
    save(base, 'thumbnail_C_chained.jpg')

if __name__ == '__main__' and 'C' in sys.argv[2:]:
    thumb_c()
