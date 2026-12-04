"""usage: python3 at.py out.jpg t1 t2 ... -> render final frames at output times (side by side, half size)"""
import sys
sys.argv, args = sys.argv[:1], sys.argv[1:]
import build_full as B, engine as E
from PIL import Image
shots = sorted(B.build_shots(), key=lambda s: s.t0)
ends = [s.t0 for s in shots[1:]] + [B.TOTAL]
ims = []
for t in map(float, args[1:]):
    k = max(i for i, s in enumerate(shots) if s.t0 <= t)
    sh, dur, tm = shots[k], ends[k] - shots[k].t0, t - shots[k].t0
    if isinstance(sh, E.Footage) and sh.still is None:
        sh.frames = E.read_frames(sh.src, sh.ss + tm, 1); img = sh.render(tm, dur, 0)
    else:
        img = sh.render(tm, dur, int(tm * 30))
    ims.append(img.resize((960, 540)))
S = Image.new("RGB", (960 * min(2, len(ims)), 540 * ((len(ims) + 1) // 2)))
for i, im in enumerate(ims):
    S.paste(im, ((i % 2) * 960, (i // 2) * 540))
S.save(args[0], quality=85)
