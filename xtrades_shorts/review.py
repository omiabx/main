import sys, skia, numpy as np
from PIL import Image, ImageDraw
from videos import VIDEOS
from engine import W, H
key = sys.argv[1]
v = VIDEOS[key]()
cuts = sorted(set([0.0] + v.cuts))
times = []
for a, b in zip(cuts, cuts[1:] + [v.dur]):
    times += [a + (b - a) * 0.45, b - 0.12]
times = [t for t in times if t < v.dur]
surf = skia.Surface(W, H)
ims = []
for t in times:
    v.render_frame(surf.getCanvas(), t)
    a = surf.makeImageSnapshot().toarray(colorType=skia.kRGBA_8888_ColorType)
    im = Image.fromarray(a[..., :3]).resize((270, 480))
    ImageDraw.Draw(im).text((6, 460), f'{t:.1f}s', fill=(255, 0, 0))
    ims.append(im)
cols = 8
rows = (len(ims) + cols - 1) // cols
sheet = Image.new('RGB', (270 * cols, 480 * rows), 'white')
for i, im in enumerate(ims):
    sheet.paste(im, ((i % cols) * 270, (i // cols) * 480))
sheet.save(f'stills/{key}_sheet.png')
print(len(times), 'frames', [round(t, 1) for t in times])
