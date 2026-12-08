#!/usr/bin/env python3
"""Stage 3 style test: Cold Open, rendered frame by frame.
Usage: s3render.py OUTDIR [preview_seconds...]
Writes OUTDIR/video.mp4 (no audio) and OUTDIR/timeline.json; with preview seconds, writes PNG stills only."""
import sys, os, json, math, subprocess, random
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageOps, ImageEnhance

S = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = f"{S}/footage/sponge_cano.mp4"
FONT = f"{S}/fonts"
TYPE = f"{FONT}/SpecialElite-Regular.ttf"
MARK = f"{FONT}/PermanentMarker-Regular.ttf"
ANTON = f"{FONT}/Anton-Regular.ttf"
W, H, FPS = 1920, 1080, 30
CREAM = (246, 242, 234); RED = (192, 30, 32); INK = (20, 18, 16)
TAG = "SPONGE-CANO! · 2011"
POLCAP = "Sponge-Cano! (Season 7, 2011)"

def F(path, size): return ImageFont.truetype(path, size)

# ---------------- timeline ----------------
VO = {"A": (0.00, 18.80), "B": (19.25, 40.75), "C": (41.05, 47.25)}
CL = {"V1": (347.75, 356.25), "V2": (360.78, 369.58), "V3": (387.00, 394.64)}
ORDER = [("vo", "A"), ("clip", "V1"), ("vo", "B"), ("clip", "V2"), ("vo", "C"), ("clip", "V3")]
TAIL = 0.6
audio_plan = []; t = 0.0; vo_off = {}
for kind, k in ORDER:
    a, b = (VO if kind == "vo" else CL)[k]
    audio_plan.append({"kind": kind, "key": k, "src_in": a, "src_out": b, "out_in": round(t, 3)})
    if kind == "vo": vo_off[k] = t - a       # output time = vo time + offset
    t += b - a
END = t + TAIL
def vo(k, x): return x + vo_off[k]           # VO-file time -> output time
clip_start = {p["key"]: p["out_in"] for p in audio_plan if p["kind"] == "clip"}

# shots: (out_start, out_end, spec)
shots = []
def foot(a, b, src_a, src_b=None, y=0.5, zoom=(1.0, 1.06), tag=True, desat=False):
    shots.append((a, b, dict(type="foot", src_a=src_a, src_b=src_b if src_b else src_a + (b - a), y=y, zoom=zoom, tag=tag, desat=desat)))
def board(a, b, **kw): shots.append((a, b, dict(type="board", **kw)))

# A
board(vo("A", 0), vo("A", 3.05), name="date")
foot(vo("A", 3.05), vo("A", 6.15), 311.15, y=0.5)
foot(vo("A", 6.15), vo("A", 8.35), 330.85, y=0.45)
foot(vo("A", 8.35), vo("A", 10.60), 339.15, 340.80, y=0.65)
foot(vo("A", 10.60), vo("A", 13.90), 377.45, 380.05, y=0.2, zoom=(1.0, 1.06))
board(vo("A", 13.90), vo("A", 18.80), name="mayor")
# V1
c = clip_start["V1"]; foot(c, c + 8.50, 347.75, y=0.55, zoom=(1.0, 1.03))
# B
foot(vo("B", 19.25), vo("B", 21.85), 355.30, 355.30, y=0.5, zoom=(1.0, 1.05), desat=True)   # freeze
board(vo("B", 21.85), vo("B", 29.40), name="search")
foot(vo("B", 29.40), vo("B", 31.62), 352.75, y=0.6, zoom=(1.0, 1.08))
board(vo("B", 31.62), vo("B", 40.75), name="shelter")
c = clip_start["V2"]; foot(c, c + 8.80, 360.78, y=0.7, zoom=(1.0, 1.03))
# C
foot(vo("C", 41.05), vo("C", 43.40), 380.15, 382.25, y=0.7)
foot(vo("C", 43.40), vo("C", 45.00), 382.35, y=0.75)
foot(vo("C", 45.00), vo("C", 47.25), 316.25, y=0.5)
c = clip_start["V3"]; foot(c, c + 7.64, 387.00, y=0.7, zoom=(1.0, 1.03))
shots.append((c + 7.64, END, dict(type="black")))

# graphic cues (output times) used by boards and the SFX pass
CUES = {
  "date_type": vo("A", 0.05), "date_line": vo("A", 1.9), "date_pol": vo("A", 0.9),
  "mayor_pol": vo("A", 13.95), "mayor_label": vo("A", 14.0), "mayor_circle": vo("A", 17.6),
  "gov_card": vo("B", 19.45),
  "search_label": vo("B", 21.95), "search_card": vo("B", 23.85), "search_stamp": vo("B", 26.75),
  "shelter_label": vo("B", 31.70), "pol1": vo("B", 31.95), "pol2": vo("B", 33.55), "pol3": vo("B", 38.95),
}

# ---------------- assets ----------------
def ease(x): x = min(max(x, 0), 1); return 1 - (1 - x) ** 3

def navy_bg():
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    d = np.sqrt(((xx - W * 0.55) / (W * 0.75)) ** 2 + ((yy - H * 0.5) / (H * 0.85)) ** 2)
    v = np.clip(1 - d * 0.75, 0.35, 1)[..., None]
    base = np.array([20, 28, 48], np.float32)
    return Image.fromarray(np.clip(base * v + 2, 0, 255).astype(np.uint8))
BG = navy_bg()
rng = np.random.default_rng(7)
GRAIN = [Image.fromarray(np.clip(rng.normal(0, 7, (H, W, 1)).repeat(3, 2) + 128, 0, 255).astype(np.uint8)) for _ in range(6)]
def grain(img, fi):
    a = np.asarray(img).astype(np.int16) + (np.asarray(GRAIN[fi % 6]).astype(np.int16) - 128)
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))

_cache = {}
def src_frame(t):
    """Single source frame at time t (640x480 RGB), from cache filled per shot."""
    k = round(t * 29.97)
    return _cache.get(k)
def load_range(a, b):
    _cache.clear()
    n0 = math.floor(a * 29.97) - 1
    cmd = ["ffmpeg", "-nostdin", "-v", "error", "-ss", f"{n0/29.97:.4f}", "-i", SRC, "-t", f"{b - a + 0.2:.3f}",
           "-f", "rawvideo", "-pix_fmt", "rgb24", "-"]
    raw = subprocess.run(cmd, capture_output=True).stdout
    fs = 640 * 480 * 3
    for i in range(len(raw) // fs):
        _cache[n0 + i] = Image.frombuffer("RGB", (640, 480), raw[i * fs:(i + 1) * fs], "raw", "RGB", 0, 1)
def still(t):
    raw = subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-ss", f"{t:.3f}", "-i", SRC, "-frames:v", "1",
                          "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True).stdout
    return Image.frombuffer("RGB", (640, 480), raw, "raw", "RGB", 0, 1).copy()

def fill169(im, y, z):
    """Crop 4:3 to 16:9 with vertical bias y (0 top..1 bottom) and zoom z, smooth subpixel box."""
    w = 640 / z; h = w * 9 / 16
    x0 = (640 - w) / 2; y0 = (480 - h) * y
    return im.resize((W, H), Image.LANCZOS, box=(x0, y0, x0 + w, y0 + h))

TAGIMG = None
def tag_img():
    global TAGIMG
    if TAGIMG is None:
        f = F(TYPE, 32); tw = f.getlength(TAG)
        im = Image.new("RGBA", (int(tw) + 56, 58), (0, 0, 0, 255))
        ImageDraw.Draw(im).text((28, 29), TAG, font=f, fill=(240, 240, 240), anchor="lm")
        TAGIMG = im
    return TAGIMG

def typed(draw, xy, text, font, t0, t, cps=24, fill=(236, 232, 226)):
    n = int(max(0, t - t0) * cps)
    if n <= 0: return 0
    draw.text(xy, text[:n], font=font, fill=fill)
    return n

def polaroid(photo, caption, w=760, rot=-3.0, y=0.5):
    pw = w; ph = int(pw * 9 / 16)
    hh = 640 * 9 / 16; y0 = (480 - hh) * y
    photo = photo.crop((0, int(y0), 640, int(y0 + hh)))
    m = int(w * 0.045); capH = int(w * 0.17)
    card = Image.new("RGBA", (pw + 2 * m, ph + m + capH), CREAM + (255,))
    card.paste(photo.resize((pw, ph), Image.LANCZOS), (m, m))
    d = ImageDraw.Draw(card); f = F(MARK, max(26, int(w * 0.042)))
    d.text((card.width / 2, ph + m + capH / 2), caption, font=f, fill=INK, anchor="mm")
    # pin
    cx, r = card.width // 2, int(w * 0.018)
    py = m * 0.5
    d.ellipse((cx - r, py - r, cx + r, py + r), fill=RED)
    d.ellipse((cx - r * 0.45, py - r * 0.7, cx - r * 0.05, py - r * 0.25), fill=(240, 120, 120))
    card = card.rotate(rot, resample=Image.BICUBIC, expand=True)
    sh = Image.new("RGBA", card.size, (0, 0, 0, 0)); sh.putalpha(card.split()[3].point(lambda v: v * 0.55))
    sh = sh.filter(ImageFilter.GaussianBlur(12))
    out = Image.new("RGBA", (card.width + 40, card.height + 40), (0, 0, 0, 0))
    out.alpha_composite(sh, (24, 28)); out.alpha_composite(card, (10, 10))
    return out

def drop_in(canvas, img, xy, t0, t, dur=0.22):
    if t < t0: return
    p = ease((t - t0) / dur); s = 1.12 - 0.12 * p
    im = img if s == 1 else img.resize((int(img.width * s), int(img.height * s)), Image.BICUBIC)
    a = im.split()[3].point(lambda v: int(v * min(1, p * 1.6)))
    im = im.copy(); im.putalpha(a)
    cx, cy = xy[0] + img.width / 2, xy[1] + img.height / 2
    canvas.alpha_composite(im, (int(cx - im.width / 2), int(cy - im.height / 2)))

def card_img(text, size=78):
    f = F(ANTON, size); tw = f.getlength(text)
    im = Image.new("RGBA", (int(tw) + 70, size + 58), CREAM + (255,))
    ImageDraw.Draw(im).text((im.width / 2, im.height / 2 + 2), text, font=f, fill=INK, anchor="mm")
    sh = Image.new("RGBA", (im.width + 40, im.height + 40), (0, 0, 0, 0))
    blk = Image.new("RGBA", im.size, (0, 0, 0, 140)); sh.alpha_composite(blk, (26, 28))
    sh = sh.filter(ImageFilter.GaussianBlur(10)); sh.alpha_composite(im, (14, 14))
    return sh

def stamp_img(text, size=70, rot=-6):
    f = F(ANTON, size); tw = f.getlength(text)
    im = Image.new("RGBA", (int(tw) + 60, size + 44), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rectangle((4, 4, im.width - 5, im.height - 5), outline=RED + (255,), width=6)
    d.text((im.width / 2, im.height / 2 + 2), text, font=f, fill=RED + (255,), anchor="mm")
    # grunge: knock out speckles
    n = np.asarray(im).copy(); r = np.random.default_rng(3).random(n.shape[:2])
    mask = (r < 0.16); n[..., 3][mask] = (n[..., 3][mask] * 0.25).astype(np.uint8)
    im = Image.fromarray(n).filter(ImageFilter.GaussianBlur(0.6))
    return im.rotate(rot, resample=Image.BICUBIC, expand=True)

def slam(canvas, img, center, t0, t, dur=0.14):
    if t < t0: return
    p = ease((t - t0) / dur); s = 1.7 - 0.7 * p
    im = img.resize((int(img.width * s), int(img.height * s)), Image.BICUBIC)
    if p < 1:
        a = im.split()[3].point(lambda v: int(v * p)); im = im.copy(); im.putalpha(a)
    canvas.alpha_composite(im, (int(center[0] - im.width / 2), int(center[1] - im.height / 2)))

# prebuilt graphics
G = {}
def build():
    G["pol_date"] = polaroid(still(313.6), POLCAP, w=780, rot=-2.5)
    G["pol_mayor"] = polaroid(still(355.3), POLCAP, w=980, rot=0.0, y=0.6)
    G["pol1"] = polaroid(still(356.45), "The nameplate", w=560, rot=-4, y=0.8)
    G["pol2"] = polaroid(still(362.5), "One guy in the crowd", w=560, rot=3, y=0.5)
    G["pol3"] = polaroid(still(367.8), "Bikini Bottom P.D.", w=560, rot=-2, y=0.5)
    G["card_gov"] = card_img("“YOUR GOVERNMENT”", 96)
    G["card_667"] = card_img("667 EPISODES", 78)
    G["stamp_one"] = stamp_img("1 EPISODE", 72)

def board_frame(name, t, fi):
    c = BG.copy().convert("RGBA"); d = ImageDraw.Draw(c)
    if name == "date":
        f = F(TYPE, 66); txt = "JANUARY 28, 2011"
        typed(d, (130, 100), txt, f, CUES["date_type"], t, cps=18)
        if t >= CUES["date_line"]:
            L = f.getlength(txt) * ease((t - CUES["date_line"]) / 0.35)
            d.rectangle((132, 186, 132 + L, 192), fill=RED)
        drop_in(c, G["pol_date"], (900, 290), CUES["date_pol"], t)
    elif name == "mayor":
        typed(d, (110, 80), "THE MAYOR'S DESK", F(TYPE, 40), CUES["mayor_label"], t)
        pol = G["pol_mayor"]; drop_in(c, pol, (W / 2 - pol.width / 2 + 60, 170), CUES["mayor_pol"], t)
        if t >= CUES["mayor_circle"]:
            # red marker ellipse around the MAYOR sign (sign sits ~ x .14-.28, y .80-.92 of the 16:9 photo)
            p = ease((t - CUES["mayor_circle"]) / 0.45)
            px0 = W / 2 - pol.width / 2 + 60 + 10 + 980 * 0.045; py0 = 170 + 10 + 980 * 0.045
            ph = 980 * 9 / 16
            box = (px0 + 980 * 0.15, py0 + ph * 0.78, px0 + 980 * 0.46, py0 + ph * 1.0)
            d.arc(box, start=200, end=200 + 380 * p, fill=RED, width=9)
    elif name == "search":
        typed(d, (110, 80), "TRANSCRIPTS SEARCHED", F(TYPE, 40), CUES["search_label"], t)
        cd = G["card_667"]; drop_in(c, cd, (220, 250), CUES["search_card"], t, dur=0.18)
        slam(c, G["stamp_one"], (760, 520), CUES["search_stamp"], t)
    elif name == "shelter":
        typed(d, (110, 80), "VOLCANO SHELTER · 2011", F(TYPE, 40), CUES["shelter_label"], t)
        drop_in(c, G["pol1"], (50, 240), CUES["pol1"], t)
        drop_in(c, G["pol2"], (650, 340), CUES["pol2"], t)
        drop_in(c, G["pol3"], (1250, 220), CUES["pol3"], t)
    return grain(c.convert("RGB"), fi)

def foot_frame(sp, a, b, t):
    u = (t - a) / (b - a)
    st = sp["src_a"] + (sp["src_b"] - sp["src_a"]) * u
    im = src_frame(st)
    if im is None: im = src_frame(st - 1 / 29.97) or list(_cache.values())[-1]
    z = sp["zoom"][0] + (sp["zoom"][1] - sp["zoom"][0]) * u
    out = fill169(im, sp["y"], z)
    if sp["desat"]:
        k = ease(u / 0.25)
        out = ImageEnhance.Color(out).enhance(1 - 0.92 * k)
        out = ImageEnhance.Brightness(out).enhance(1 - 0.25 * k)
        out = out.convert("RGBA")
        if t >= CUES["gov_card"]:
            cd = G["card_gov"]; drop_in(out, cd, (W / 2 - cd.width / 2, H / 2 - cd.height / 2 - 40), CUES["gov_card"], t, dur=0.18)
        out = out.convert("RGB")
    if sp["tag"]:
        out = out.convert("RGBA"); out.alpha_composite(tag_img(), (52, 968)); out = out.convert("RGB")
    return out

def main():
    outdir = sys.argv[1]; os.makedirs(outdir, exist_ok=True)
    previews = [float(x) for x in sys.argv[2:]]
    build()
    json.dump({"audio": audio_plan, "cues": CUES, "end": END,
               "shots": [(a, b, s["type"]) for a, b, s in shots]}, open(f"{outdir}/timeline.json", "w"), indent=1)
    times = previews if previews else [i / FPS for i in range(int(round(END * FPS)))]
    enc = None
    if not previews:
        enc = subprocess.Popen(["ffmpeg", "-nostdin", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24",
                                "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "medium",
                                "-crf", "17", "-pix_fmt", "yuv420p", f"{outdir}/video.mp4"], stdin=subprocess.PIPE)
    cur = None
    for fi, t in enumerate(times):
        idx = next(i for i, (a, b, s) in enumerate(shots) if a <= t < b or i == len(shots) - 1)
        a, b, sp = shots[idx]
        if sp["type"] == "foot" and cur != idx:
            load_range(min(sp["src_a"], sp["src_b"]), max(sp["src_a"], sp["src_b"]) + 0.1); cur = idx
        if sp["type"] == "board": fr = board_frame(sp["name"], t, fi)
        elif sp["type"] == "foot": fr = foot_frame(sp, a, b, t)
        else:
            fr = Image.new("RGB", (W, H), (0, 0, 0))
        if previews: fr.save(f"{outdir}/p_{t:06.2f}.png")
        else: enc.stdin.write(fr.tobytes())
        if fi % 300 == 0: print(f"{t:.1f}s", flush=True)
    if enc: enc.stdin.close(); enc.wait()
    print("done", END)

if __name__ == "__main__":
    main()
