import sys
sys.path.insert(0, '/tmp/claude-0/s/071514733516/scratchpad/tools')
import kit as K
from portraits import portrait
from PIL import Image, ImageDraw, ImageFilter, ImageEnhance
import numpy as np
OUT = '/tmp/claude-0/s/071514733516/scratchpad/thumb'
TW, TH = 1280, 720

def outline_text(d, xy, text, f, fill, stroke=10, sfill=(0, 0, 0)):
    d.text(xy, text, font=f, fill=fill, stroke_width=stroke, stroke_fill=sfill)

# ---------------- T1: question mark tree
def box(img, name, species, bar, w, ph, unknown=False):
    bar_h, lab_h = int(w * 0.2), int(w * 0.17)
    h = bar_h + ph + lab_h + 10
    im = Image.new('RGBA', (w, h), (252, 251, 247, 255))
    d = ImageDraw.Draw(im)
    d.rectangle([0, 0, w, bar_h], fill=bar)
    f = K.font('anton', int(bar_h * 0.78))
    d.text(((w - d.textlength(name, font=f)) / 2, -2), name, font=f, fill=(255, 255, 255))
    inner = w - 24
    if unknown:
        d.rectangle([12, bar_h + 6, 12 + inner, bar_h + ph], fill=(226, 222, 212))
        fq = K.font('anton', int(ph * 0.95))
        bb = d.textbbox((0, 0), '?', font=fq)
        d.text((12 + (inner - (bb[2] - bb[0])) / 2 - bb[0], bar_h + 6 + (ph - 6 - (bb[3] - bb[1])) / 2 - bb[1]), '?', font=fq, fill=K.RED)
    else:
        p = img.resize((inner, ph - 6), Image.LANCZOS)
        p = ImageEnhance.Color(p).enhance(1.25)
        im.paste(p, (12, bar_h + 6))
        d.rectangle([12, bar_h + 6, 12 + inner, bar_h + ph], outline=(40, 40, 40), width=2)
    fs = K.font('mono', int(lab_h * 0.6))
    d.text(((w - d.textlength(species, font=fs)) / 2, bar_h + ph + 8), species, font=fs, fill=K.INK)
    d.rectangle([0, 0, w - 1, h - 1], outline=(50, 50, 50), width=3)
    return K.shadowed(im, blur=10, off=(6, 9), opacity=0.45, pad=30)

bg = Image.fromarray(np.clip(K.paper_bg(), 0, 255).astype(np.uint8)).resize((TW, TH), Image.LANCZOS).convert('RGBA')
pl = box(portrait('plankton'), 'PLANKTON', 'copepod', (63, 140, 74), 300, 270)
ka = box(portrait('karen'), 'KAREN', 'computer', (61, 111, 181), 300, 270)
ch = box(None, 'BABY', '???', (196, 38, 45), 300, 250, unknown=True)
d = ImageDraw.Draw(bg)
LX, RX, TY = 250, 1030, 215
CY = 505
lw = 12
d.line([(LX + 150, TY), (RX - 150, TY)], fill=K.INK, width=lw)
d.line([(640, TY), (640, CY - 200)], fill=K.INK, width=lw)
for im, cx, cy in [(pl, LX, TY), (ka, RX, TY), (ch, 640, CY)]:
    bg.alpha_composite(im, (int(cx - im.size[0] / 2), int(cy - im.size[1] / 2)))
# small heart on the marriage line
fh = K.font('anton', 70)
bg.convert('RGB').save(f'{OUT}/T1_question_mark_tree.jpg', quality=92)

# ---------------- T2: crab + whale
import subprocess, io
raw = subprocess.run(['ffmpeg', '-v', 'error', '-ss', '910.0', '-i', f'{K.ROOT}/footage/marriedmoney.mp4', '-frames:v', '1',
                      '-f', 'image2pipe', '-vcodec', 'png', '-'], capture_output=True).stdout
fr = Image.open(io.BytesIO(raw)).convert('RGB')
x0, x1 = 95, 795
cw = x1 - x0
chh = cw * 9 / 16
y0 = 0
fr = fr.crop((x0, y0, x1, y0 + chh)).resize((TW, TH), Image.LANCZOS)
fr = ImageEnhance.Color(fr).enhance(1.3)
fr = ImageEnhance.Contrast(fr).enhance(1.08)
fr = fr.filter(ImageFilter.UnsharpMask(radius=2, percent=80, threshold=2))
im = fr.convert('RGBA')
# bottom gradient
g = Image.new('L', (1, TH))
for y in range(TH):
    g.putpixel((0, y), int(230 * max(0, (y - 430) / 290) ** 1.2))
shade = Image.new('RGBA', (TW, TH), (10, 12, 22, 255))
shade.putalpha(g.resize((TW, TH)))
im = Image.alpha_composite(im, shade)
d = ImageDraw.Draw(im)
f = K.font('anton', 150)
parts = [('CRAB', (235, 60, 50)), (' + ', (255, 255, 255)), ('WHALE??', (190, 215, 240))]
tw = sum(d.textlength(t, font=f) for t, _ in parts)
x = (TW - tw) / 2
for t, c in parts:
    outline_text(d, (x, 520), t, f, c, stroke=12)
    x += d.textlength(t, font=f)
im.convert('RGB').save(f'{OUT}/T2_crab_whale.jpg', quality=92)
