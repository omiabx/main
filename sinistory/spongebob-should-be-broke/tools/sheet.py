"""usage: python3 sheet.py out.jpg src t0 t1 step  -> grid of frames labelled with times"""
import sys, numpy as np
from PIL import Image, ImageDraw
import engine as E
out, src, t0, t1, st = sys.argv[1], sys.argv[2], *map(float, sys.argv[3:6])
ts = list(np.arange(t0, t1 + 1e-6, st))
ims = []
for t in ts:
    im = E.read_frames(src, t, 1)[0].resize((320, 240 if E.src_info(src)[0] == 960 else 180))
    ImageDraw.Draw(im).text((4, 2), f"{t:.1f}", fill=(255, 255, 0))
    ims.append(im)
cols = 8
w, h = ims[0].size
S = Image.new("RGB", (w * cols, h * ((len(ims) + cols - 1) // cols)))
for i, im in enumerate(ims):
    S.paste(im, ((i % cols) * w, (i // cols) * h))
S.save(out, quality=80)
