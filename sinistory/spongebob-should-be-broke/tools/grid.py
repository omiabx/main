import sys
from PIL import ImageDraw
import engine as E
out, src, t = sys.argv[1], sys.argv[2], float(sys.argv[3])
im = E.read_frames(src, t, 1)[0].copy(); w, h = im.size
d = ImageDraw.Draw(im)
for i in range(1, 20):
    x, y = w * i / 20, h * i / 20
    d.line([(x, 0), (x, h)], fill=(255, 0, 0) if i % 5 == 0 else (255, 180, 180), width=1)
    d.line([(0, y), (w, y)], fill=(255, 0, 0) if i % 5 == 0 else (255, 180, 180), width=1)
    d.text((x + 2, 2), f"{i*5}", fill=(0, 0, 0)); d.text((2, y + 2), f"{i*5}", fill=(0, 0, 0))
im.save(out)
