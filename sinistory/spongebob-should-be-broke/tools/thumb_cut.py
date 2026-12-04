"""Cut a character out of a real frame with GrabCut. usage: thumb_cut.py src t x0 y0 x1 y1 out.png (rect normalized)"""
import sys, numpy as np, cv2
from PIL import Image
import engine as E
src, t = sys.argv[1], float(sys.argv[2]); x0, y0, x1, y1 = map(float, sys.argv[3:7]); out = sys.argv[7]
im = E.read_frames(src, t, 1)[0]
im = im.resize((im.size[0] * 2, im.size[1] * 2), Image.LANCZOS)
a = cv2.cvtColor(np.asarray(im), cv2.COLOR_RGB2BGR)
h, w = a.shape[:2]
r = (int(x0 * w), int(y0 * h), int((x1 - x0) * w), int((y1 - y0) * h))
mask = np.zeros((h, w), np.uint8)
bg, fg = np.zeros((1, 65), np.float64), np.zeros((1, 65), np.float64)
cv2.grabCut(a, mask, r, bg, fg, 8, cv2.GC_INIT_WITH_RECT)
m = np.where((mask == 1) | (mask == 3), 255, 0).astype(np.uint8)
# keep the largest connected blob, smooth the edge slightly
n, lab, st, _ = cv2.connectedComponentsWithStats(m)
if n > 1:
    k = 1 + np.argmax(st[1:, cv2.CC_STAT_AREA]); m = np.where(lab == k, 255, 0).astype(np.uint8)
m = cv2.GaussianBlur(m, (3, 3), 0)
rgba = np.dstack([np.asarray(im), m])
Image.fromarray(rgba).crop((r[0], r[1], r[0] + r[2], r[1] + r[3])).save(out)
prev = Image.new("RGB", im.size, (255, 0, 255)); prev.paste(im, mask=Image.fromarray(m))
prev.crop((r[0], r[1], r[0] + r[2], r[1] + r[3])).save(out.replace(".png", "_check.jpg"))
