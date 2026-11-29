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

thumb_a(); thumb_b()
