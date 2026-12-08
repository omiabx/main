#!/usr/bin/env python3
"""Stage 4 full render of the EDL in s4edl.py.
  s4render.py dry  OUT              resolve phrases, write OUT/timeline.json, print report
  s4render.py prev OUT t1 t2 ...    PNG stills at output times
  s4render.py render OUT N          render N parallel chunks, concat to OUT/video.mp4 (no audio)"""
import sys, os, json, math, subprocess, re, glob, difflib
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from s4edl import EDL, CLIPS, CLIP_Y

S = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FONT = f"{S}/fonts"; TYPE = f"{FONT}/SpecialElite-Regular.ttf"; MARK = f"{FONT}/PermanentMarker-Regular.ttf"
ANTON = f"{FONT}/Anton-Regular.ttf"
W, H, FPS = 1920, 1080, 30
CREAM = (246, 242, 234); RED = (192, 30, 32); INK = (20, 18, 16)
def F(path, size): return ImageFont.truetype(path, size)

# ---------------- sources ----------------
FOOT = f"{S}/footage"; ARCH = f"{S}/archival"
SRC = {  # key: (path, decoded w, h, fps, filter, tag)
 "sc": (f"{FOOT}/sponge_cano.mp4", 640, 480, 29.97, None, "SPONGE-CANO! · 2011"),
 "dt": (f"{FOOT}/doing_time.mp4", 640, 480, 29.97, None, "DOING TIME · 2002"),
 "sr": (f"{FOOT}/snail_race.mp4", 640, 480, 29.97, None, "THE GREAT SNAIL RACE · 2003"),
 "wh": (f"{FOOT}/whatever_pair.mp4", 640, 480, 29.97, None, "WHAT EVER HAPPENED TO SPONGEBOB? · 2008"),
 "ls": (f"{FOOT}/last_stand.mp4", 640, 480, 29.97, None, "SPONGEBOB'S LAST STAND · 2010"),
 "dr": (f"{FOOT}/drive_thru.mp4", 640, 480, 29.97, None, "DRIVE THRU · 2011"),
 "bn": (f"{FOOT}/banned.mp4", 640, 480, 29.97, None, "BANNED IN BIKINI BOTTOM · 2007"),
 "kw": (f"{FOOT}/kwarantined_seg.mp4", 1024, 576, 25.0, "scale=1024:576,setsar=1", "KWARANTINED KRAB · 2022"),
 "bt": (f"{FOOT}/bigtop_seg.mp4", 1024, 576, 25.0, "scale=1024:576,setsar=1", "BIG TOP FLOP · 2023"),
 "mv": (f"{FOOT}/movie2004_16x9.mp4", 1280, 720, 29.97, "scale=1280:720,setsar=1", "THE SPONGEBOB SQUAREPANTS MOVIE · 2004"),
 "rd": (f"{FOOT}/rule_of_dumb.mp4", 640, 480, 29.97, None, "RULE OF DUMB · 2007"),
 "pk": (f"{FOOT}/plankton_s1.mp4", 640, 480, 29.97, None, "PLANKTON! · 1999"),
 "oc": (f"{FOOT}/old_chum_pair.mp4", 1280, 720, 29.97, "fps=29.97,scale=1280:720,setsar=1", "PLANKTON'S OLD CHUM · 2019"),
 "na": (f"{ARCH}/428-npc-18022.mp4", 640, 480, 24.0, "crop=1440:1080:240:0,scale=640:480", "U.S. NAVY FILM · RONGERIK, 1946"),
 "ab": (f"{ARCH}/1946-07-08_First_Pictures_Atomic_Blast.mp4", 640, 480, 29.97, "crop=626:480:2:0,scale=640:480", "UNIVERSAL NEWSREEL · 1946"),
}
TOPTAG = {"kw", "bt"}   # burned-in captions sit at the bottom

def decode(key, a, dur):
    path, w, h, fps, vf, _ = SRC[key]
    cmd = ["ffmpeg", "-nostdin", "-v", "error", "-ss", f"{max(a, 0):.4f}", "-i", path, "-t", f"{dur:.4f}"]
    if vf: cmd += ["-vf", vf]
    cmd += ["-f", "rawvideo", "-pix_fmt", "rgb24", "-"]
    raw = subprocess.run(cmd, capture_output=True).stdout
    fs = w * h * 3
    return [Image.frombuffer("RGB", (w, h), raw[i * fs:(i + 1) * fs], "raw", "RGB", 0, 1) for i in range(len(raw) // fs)]
def still(key, t):
    fr = decode(key, t, 0.08)
    return fr[0].copy()

def crop169(w, h, y, z):
    if w / h > 16 / 9 + 0.01: ch = h / z; cw = ch * 16 / 9
    else: cw = w / z; ch = cw * 9 / 16
    if ch > h: ch = h; cw = ch * 16 / 9
    x0 = (w - cw) / 2; y0 = (h - ch) * y
    return (x0, y0, x0 + cw, y0 + ch)
def fill169(im, y, z): return im.resize((W, H), Image.BILINEAR if z > 1.001 else Image.BILINEAR, box=crop169(im.width, im.height, y, z))

# ---------------- VO words ----------------
VOFILE = {"co": "01_cold_open", "ch1": "02_ch1_mayor", "ch2": "03_ch2_vote", "ch3": "04_ch3_law", "cta": "05_cta",
          "ch4": "06_ch4_crown", "bik": "07_real_bikini", "ch5": "08_ch5_strings", "end": "09_ending"}
VOPRE = {"co": "b80731a9", "ch1": "1148cc87", "ch2": "47f91174", "ch3": "70dff488", "cta": "cbb13732",
         "ch4": "6833ac50", "bik": "cb3b6a68", "ch5": "960b31db", "end": "bc0ecbe3"}
def norm(w): return re.sub(r"[^a-z0-9]", "", w.lower())
WORDS, VODUR, ENV = {}, {}, {}
def load_vo():
    for k, pre in VOPRE.items():
        segs = json.load(open(glob.glob(f"{S}/vo/rec1/{pre}*.json")[0]))
        ws = []
        for sg in segs:
            for a, b, w, p in sg["words"]:
                n = norm(w)
                if n: ws.append((a, b, n, w.strip()))
        WORDS[k] = ws
        path = f"{S}/vo/{VOFILE[k]}.mp3"
        raw = subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-i", path, "-ac", "1", "-ar", "16000", "-f", "f32le", "-"],
                             capture_output=True).stdout
        x = np.frombuffer(raw, np.float32); VODUR[k] = len(x) / 16000
        hop = 160; n = len(x) // hop
        ENV[k] = np.sqrt((x[:n * hop].reshape(n, hop) ** 2).mean(1) + 1e-12)   # 10 ms RMS

ERRS = []
def find(k, phrase, i0, i1=None, soft=False):
    """match phrase by concatenated characters, so 'us navys' == 'u s navys'"""
    tgt = phrase.replace(" ", ""); ws = WORDS[k]; i1 = len(ws) if i1 is None else i1
    for i in range(i0, i1):
        acc = ""; j = i
        while j < len(ws) and len(acc) < len(tgt):
            acc += ws[j][2]; j += 1
        if acc == tgt: return i
    msg = f"[{k}] not found after word {i0}: '{phrase}'  near: " + " ".join(w[2] for w in ws[i0:i0 + 25])
    if soft: raise KeyError(msg)
    ERRS.append(msg); return min(i0, len(ws) - 1)
def phrase_len(k, phrase, i):
    tgt = phrase.replace(" ", ""); acc = ""; j = i
    while j < len(WORDS[k]) and len(acc) < len(tgt): acc += WORDS[k][j][2]; j += 1
    return j - i
def quiet(k, lo, hi):
    """lowest-energy instant in [lo, hi] (seconds)"""
    e = ENV[k]; a = max(0, int(lo * 100)); b = min(len(e), int(hi * 100) + 1)
    if b <= a: return (lo + hi) / 2
    seg = e[a:b]; thr = seg.min() * 1.5 + 1e-5
    idx = np.where(seg <= thr)[0]
    return (a + idx[len(idx) // 2]) / 100

# ---------------- timeline ----------------
def build_timeline():
    load_vo()
    T = 0.0; shots = []; audio = []; sections = []; sfx = []; cursor = {k: 0 for k in WORDS}; covered = {k: set() for k in WORDS}
    warns = []; cur_sec = None
    for ii, item in enumerate(EDL):
        if item[0] == "sec":
            cur_sec = item[1]; sections.append((round(T, 3), cur_sec)); continue
        if item[0] == "clip":
            src, a, b = CLIPS[item[1]]
            audio.append(dict(kind="clip", key=item[1], src=src, src_in=a, src_out=b, out_in=round(T, 3)))
            shots.append(dict(t0=T, t1=T + (b - a), sec=cur_sec, spec=dict(type="foot", src=src, a=a, b=b, y=CLIP_Y.get(item[1], .5),
                              zoom=(1.0, 1.03), desat=False, over=[]), clip=item[1], els=[]))
            T += b - a; continue
        _, k, sp, ep, shotlist = item
        ws = WORDS[k]
        i_s = cursor[k] if sp is None else find(k, sp, cursor[k])
        i_e = len(ws) - 1 if ep is None else (lambda q: q + phrase_len(k, ep, q) - 1)(find(k, ep, i_s))
        ws_t = ws[i_s][0]; prev_end = ws[i_s - 1][1] if i_s > 0 else 0.0
        s = 0.0 if sp is None and i_s == 0 else quiet(k, max(prev_end, ws_t - 0.45), ws_t - 0.02)
        we = ws[i_e][1]; nxt = ws[i_e + 1][0] if i_e + 1 < len(ws) else VODUR[k]
        e = VODUR[k] if ep is None else quiet(k, we + 0.05, min(nxt - 0.02, we + 0.5))
        if ep is None: e = min(e, we + 1.2)
        for i in range(i_s, i_e + 1): covered[k].add(i)
        cursor[k] = i_e + 1
        off = T - s
        audio.append(dict(kind="vo", key=k, src_in=round(s, 3), src_out=round(e, 3), out_in=round(T, 3)))
        # shots
        starts = []; j = i_s
        for n, (ph, spec) in enumerate(shotlist):
            if ph is None:
                if n: raise ValueError(f"None phrase not first in {k}/{sp}")
                starts.append((s, i_s)); continue
            j = find(k, ph, j, i_e + 1)
            wt = ws[j][0]; gap = wt - ws[j - 1][1] if j > 0 else 0.3
            starts.append((wt - min(0.12, max(gap, 0) * 0.5 + 0.02), j))
        for n, (ph, spec) in enumerate(shotlist):
            st0, jw = starts[n]; st1 = starts[n + 1][0] if n + 1 < len(shotlist) else e
            jend = starts[n + 1][1] if n + 1 < len(shotlist) else i_e + 1
            els = spec.get("els", []) + spec.get("over", [])
            rel = []
            for el in els:
                cue = el[1]
                if cue is None: ct = st0 + 0.08
                else:
                    try: ci = find(k, cue, jw, jend, soft=True)
                    except KeyError as ex:
                        warns.append(f"cue '{cue}' not inside its shot ({k} @{ws[jw][3]}); searching piece"); ci = find(k, cue, i_s, i_e + 1)
                    ct = ws[ci][0] - 0.04
                rel.append(round(ct + off, 3))
            lead = n == len(shotlist) - 1 and ii + 1 < len(EDL) and EDL[ii + 1][0] == "clip"
            shots.append(dict(t0=st0 + off, t1=st1 + off, sec=cur_sec, spec=spec, els=rel, vo=k, lead=lead))
        T += e - s
    shots.append(dict(t0=T, t1=T + 1.2, sec=None, spec=dict(type="black"), els=[]))
    END = T + 1.2
    # report
    for k, ws in WORDS.items():
        miss = [i for i in range(len(ws)) if i not in covered[k]]
        if miss:
            runs = [];
            for i in miss:
                if runs and runs[-1][-1] == i - 1: runs[-1].append(i)
                else: runs.append([i])
            for r in runs: warns.append(f"UNCOVERED [{k}] {ws[r[0]][0]:.2f}s: " + " ".join(ws[i][3] for i in r))
    for sh in shots:
        sp = sh["spec"]; d = sh["t1"] - sh["t0"]
        if d < 0.6: warns.append(f"short shot {d:.2f}s at {sh['t0']:.2f} ({sp['type']})")
        if sp["type"] == "foot" and sp.get("b") is not None and sp["b"] != sp["a"] and "clip" not in sh:
            r = (sp["b"] - sp["a"]) / d
            if r > 1.45: warns.append(f"1x {'END-ANCHORED' if sh.get('lead') else 'from a'} at {sh['t0']:.2f} ({sp['src']} {sp['a']}-{sp['b']}, shot {d:.2f}s)")
            elif r < 0.7: warns.append(f"speed {r:.2f} at {sh['t0']:.2f} ({sp['src']} {sp['a']}-{sp['b']}, shot {d:.2f}s)")
    return dict(shots=shots, audio=audio, sections=sections, end=END, warns=warns)

# ---------------- graphics ----------------
def ease(x): x = min(max(x, 0), 1); return 1 - (1 - x) ** 3
def navy_bg():
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    d = np.sqrt(((xx - W * 0.55) / (W * 0.75)) ** 2 + ((yy - H * 0.5) / (H * 0.85)) ** 2)
    v = np.clip(1 - d * 0.75, 0.35, 1)[..., None]
    return Image.fromarray(np.clip(np.array([20, 28, 48], np.float32) * v + 2, 0, 255).astype(np.uint8))
def paper_bg():
    rng = np.random.default_rng(5)
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    d = np.sqrt(((xx - W * 0.5) / W) ** 2 + ((yy - H * 0.5) / H) ** 2)
    v = np.clip(1.02 - d * 0.35, 0.7, 1)[..., None]
    n = Image.fromarray((rng.normal(0, 1, (H // 4, W // 4)) * 30 + 128).clip(0, 255).astype(np.uint8)).resize((W, H), Image.BICUBIC)
    n = (np.asarray(n, np.float32)[..., None] - 128) * 0.12
    return Image.fromarray(np.clip(np.array([238, 231, 216], np.float32) * v + n, 0, 255).astype(np.uint8))
BG = navy_bg(); PAPER = None
rng = np.random.default_rng(7)
GRAIN = [rng.normal(0, 4, (H, W, 1)).astype(np.int16) for _ in range(6)]
def grain(img, fi):
    a = np.asarray(img).astype(np.int16) + GRAIN[fi % 6]
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))

def shadowed(card, blur=12, op=0.55, off=(24, 28)):
    sh = Image.new("RGBA", card.size, (0, 0, 0, 0)); sh.putalpha(card.split()[3].point(lambda v: v * op))
    sh = sh.filter(ImageFilter.GaussianBlur(blur))
    out = Image.new("RGBA", (card.width + 40, card.height + 40), (0, 0, 0, 0))
    out.alpha_composite(sh, off); out.alpha_composite(card, (10, 10)); return out
def draw_pin(d, cx, py, r):
    d.ellipse((cx - r, py - r, cx + r, py + r), fill=RED)
    d.ellipse((cx - r * 0.45, py - r * 0.7, cx - r * 0.05, py - r * 0.25), fill=(240, 120, 120))
def polaroid(photo, caption, w=760, rot=-3.0, y=0.5):
    ph = int(w * 9 / 16)
    photo = photo.resize((w, ph), Image.LANCZOS, box=crop169(photo.width, photo.height, y, 1.0))
    m = int(w * 0.045); capH = int(w * 0.17)
    card = Image.new("RGBA", (w + 2 * m, ph + m + capH), CREAM + (255,))
    card.paste(photo, (m, m))
    d = ImageDraw.Draw(card); size = max(26, int(w * 0.042)); f = F(MARK, size)
    while f.getlength(caption) > w * 0.96 and size > 18: size -= 1; f = F(MARK, size)
    d.text((card.width / 2, ph + m + capH / 2), caption, font=f, fill=INK, anchor="mm")
    draw_pin(d, card.width // 2, m * 0.5, int(w * 0.018))
    return shadowed(card.rotate(rot, resample=Image.BICUBIC, expand=True))
def page_img(path, w, rot, crop, pin):
    im = Image.open(f"{S}/{path}").convert("RGB")
    if crop: im = im.crop((int(crop[0] * im.width), int(crop[1] * im.height), int(crop[2] * im.width), int(crop[3] * im.height)))
    im = im.resize((w, int(im.height * w / im.width)), Image.LANCZOS)
    card = Image.new("RGBA", (im.width + 16, im.height + 16), (250, 248, 242, 255)); card.paste(im, (8, 8))
    if pin: draw_pin(ImageDraw.Draw(card), card.width // 2, 14, 13)
    return shadowed(card.rotate(rot, resample=Image.BICUBIC, expand=True))
def card_img(text, size=78):
    f = F(ANTON, size); tw = f.getlength(text)
    im = Image.new("RGBA", (int(tw) + 70, size + 58), CREAM + (255,))
    ImageDraw.Draw(im).text((im.width / 2, im.height / 2 + 2), text, font=f, fill=INK, anchor="mm")
    sh = Image.new("RGBA", (im.width + 40, im.height + 40), (0, 0, 0, 0))
    sh.alpha_composite(Image.new("RGBA", im.size, (0, 0, 0, 140)), (26, 28))
    sh = sh.filter(ImageFilter.GaussianBlur(10)); sh.alpha_composite(im, (14, 14)); return sh
def redcard_img(before, barw, size):
    f = F(ANTON, size); tw = f.getlength(before + " ")
    im = Image.new("RGBA", (int(tw) + barw + 80, size + 58), CREAM + (255,))
    d = ImageDraw.Draw(im); d.text((40, im.height / 2 + 2), before, font=f, fill=INK, anchor="lm")
    x0 = 40 + tw; d.rectangle((x0, im.height / 2 - size * 0.42, x0 + barw, im.height / 2 + size * 0.42), fill=INK)
    sh = Image.new("RGBA", (im.width + 40, im.height + 40), (0, 0, 0, 0))
    sh.alpha_composite(Image.new("RGBA", im.size, (0, 0, 0, 140)), (26, 28))
    sh = sh.filter(ImageFilter.GaussianBlur(10)); sh.alpha_composite(im, (14, 14)); return sh
def stamp_img(text, size=70, rot=-6):
    f = F(ANTON, size); tw = f.getlength(text)
    im = Image.new("RGBA", (int(tw) + 60, size + 44), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rectangle((4, 4, im.width - 5, im.height - 5), outline=RED + (255,), width=6)
    d.text((im.width / 2, im.height / 2 + 2), text, font=f, fill=RED + (255,), anchor="mm")
    n = np.asarray(im).copy(); r = np.random.default_rng(3).random(n.shape[:2])
    mask = (r < 0.16); n[..., 3][mask] = (n[..., 3][mask] * 0.25).astype(np.uint8)
    im = Image.fromarray(n).filter(ImageFilter.GaussianBlur(0.6))
    return im.rotate(rot, resample=Image.BICUBIC, expand=True)
def notice_img(lines):
    sheet = Image.new("RGBA", (1100, 640), CREAM + (255,)); return sheet
def tag_box(text, size=32, bg=(0, 0, 0), fg=(240, 240, 240), padx=28, h=58):
    f = F(TYPE, size); tw = f.getlength(text)
    im = Image.new("RGBA", (int(tw) + 2 * padx, h), bg + (255,))
    ImageDraw.Draw(im).text((padx, h / 2), text, font=f, fill=fg, anchor="lm"); return im

def drop_in(canvas, img, xy, t0, t, dur=0.22):
    if t < t0: return
    p = ease((t - t0) / dur); s = 1.12 - 0.12 * p
    im = img if p >= 1 else img.resize((int(img.width * s), int(img.height * s)), Image.BICUBIC)
    if p < 1:
        a = im.split()[3].point(lambda v: int(v * min(1, p * 1.6))); im = im.copy(); im.putalpha(a)
    cx, cy = xy[0] + img.width / 2, xy[1] + img.height / 2
    canvas.alpha_composite(im, (int(cx - im.width / 2), int(cy - im.height / 2)))
def slam(canvas, img, center, t0, t, dur=0.14):
    if t < t0: return
    p = ease((t - t0) / dur); s = 1.7 - 0.7 * p
    im = img if p >= 1 else img.resize((int(img.width * s), int(img.height * s)), Image.BICUBIC)
    if p < 1:
        a = im.split()[3].point(lambda v: int(v * p)); im = im.copy(); im.putalpha(a)
    canvas.alpha_composite(im, (int(center[0] - im.width / 2), int(center[1] - im.height / 2)))
def typed(d, xy, text, font, t0, t, cps=24, fill=(236, 232, 226)):
    n = int(max(0, t - t0) * cps)
    if n > 0: d.text(xy, text[:n], font=font, fill=fill)

SECTAG = {"1. The Mayor": "CH. 1 · THE MAYOR", "2. The Vote": "CH. 2 · THE VOTE", "3. The Law": "CH. 3 · THE LAW",
          "4. The Crown": "CH. 4 · THE CROWN", "The Real Bikini": "THE REAL BIKINI", "5. The Strings": "CH. 5 · THE STRINGS"}

class Gfx:
    def __init__(self): self.c = {}
    def get(self, key, fn):
        if key not in self.c: self.c[key] = fn()
        return self.c[key]
G = Gfx()

def el_draw(canvas, el, ct, t, d):
    kind = el[0]
    if kind == "label":
        typed(d, (110, 80), el[2], G.get(("f", TYPE, 40), lambda: F(TYPE, 40)), ct, t)
    elif kind == "date":
        f = G.get(("f", TYPE, 66), lambda: F(TYPE, 66)); txt = el[2]
        typed(d, (130, 100), txt, f, ct, t, cps=18)
        tl = ct + len(txt) / 18 + 0.1
        if t >= tl: d.rectangle((132, 186, 132 + f.getlength(txt) * ease((t - tl) / 0.35), 192), fill=RED)
    elif kind == "pol":
        _, _, src, st, cap, x, y, w, rot, yb = el
        im = G.get(("pol",) + tuple(el[2:]), lambda: polaroid(still(src, st), cap, w, rot, yb))
        drop_in(canvas, im, (x, y), ct, t)
    elif kind == "img":
        _, _, path, x, y, w, rot, crop, pin = el
        im = G.get(("img",) + tuple(map(str, el[2:])), lambda: page_img(path, w, rot, crop, pin))
        drop_in(canvas, im, (x, y), ct, t)
    elif kind == "card":
        _, _, txt, x, y, size = el
        im = G.get(("card", txt, size), lambda: card_img(txt, size))
        drop_in(canvas, im, (x - im.width / 2, y - im.height / 2), ct, t, dur=0.18)
    elif kind == "redcard":
        _, _, before, barw, x, y, size = el
        im = G.get(("rc", before, barw, size), lambda: redcard_img(before, barw, size))
        drop_in(canvas, im, (x - im.width / 2, y - im.height / 2), ct, t, dur=0.18)
    elif kind == "stamp":
        _, _, txt, x, y, size, rot = el
        im = G.get(("st", txt, size, rot), lambda: stamp_img(txt, size, rot))
        slam(canvas, im, (x, y), ct, t)
    elif kind == "circle":
        if t >= ct:
            p = ease((t - ct) / 0.45); d.arc(el[2], start=200, end=200 + 380 * p, fill=RED, width=9)

def notice_draw(canvas, d, lines, cts, t):
    # cream sheet with a typed notice; lines[i] = (text, cue)
    sheet = G.get(("noticesheet",), lambda: shadowed(Image.new("RGBA", (1180, 620), CREAM + (255,)), off=(26, 30)))
    x0, y0 = (W - sheet.width) // 2, 150
    drop_in(canvas, sheet, (x0, y0), cts[0] - 0.05, t)
    if t < cts[0]: return
    fT = G.get(("f", TYPE, 50), lambda: F(TYPE, 50)); fB = G.get(("f", TYPE, 44), lambda: F(TYPE, 44))
    d = ImageDraw.Draw(canvas)
    typed(d, (x0 + 90, y0 + 80), lines[0][0], fT, cts[0] + 0.2, t, cps=22, fill=RED)
    if t >= cts[0] + 0.2 + len(lines[0][0]) / 22:
        d.rectangle((x0 + 92, y0 + 150, x0 + 92 + fT.getlength(lines[0][0]), y0 + 155), fill=RED)
    yy = y0 + 210; prev_end = 0
    for i, (txt, _) in enumerate(lines[1:], 1):
        st = max(cts[i], prev_end)
        typed(d, (x0 + 90, yy), txt, fB, st, t, cps=34, fill=INK)
        prev_end = st + len(txt) / 34; yy += 78

def chapter_frame(num, title, t0, t):
    global PAPER
    if PAPER is None: PAPER = paper_bg()
    c = PAPER.copy().convert("RGBA"); d = ImageDraw.Draw(c)
    fC = G.get(("f", TYPE, 54), lambda: F(TYPE, 54)); fT = G.get(("f", ANTON, 210), lambda: F(ANTON, 210))
    typed(d, (W / 2 - fC.getlength(f"CHAPTER {num}") / 2, 330), f"CHAPTER {num}", fC, t0 + 0.1, t, cps=20, fill=RED)
    p = ease((t - t0 - 0.45) / 0.3)
    if p > 0:
        im = G.get(("chT", title), lambda: _title_img(title, fT))
        s = 1.25 - 0.25 * p; im2 = im.resize((int(im.width * s), int(im.height * s)), Image.BICUBIC) if p < 1 else im
        if p < 1:
            a = im2.split()[3].point(lambda v: int(v * p)); im2 = im2.copy(); im2.putalpha(a)
        c.alpha_composite(im2, (int(W / 2 - im2.width / 2), int(590 - im2.height / 2)))
    tl = t0 + 0.9
    if t >= tl:
        L = 700 * ease((t - tl) / 0.4); d.rectangle((W / 2 - 350, 735, W / 2 - 350 + L, 745), fill=RED)
    return c

def _title_img(title, f):
    tw = f.getlength(title); im = Image.new("RGBA", (int(tw) + 40, 300), (0, 0, 0, 0))
    ImageDraw.Draw(im).text((im.width / 2, 150), title, font=f, fill=INK, anchor="mm"); return im

_cache = {"key": None, "frames": [], "a": 0}
def eff_range(sh):
    """source range actually played: >1.45x speed is replaced by 1x (end-anchored on lead-ins to a clip)"""
    sp = sh["spec"]; d = sh["t1"] - sh["t0"]; a, b = sp["a"], sp["b"]
    if b is None: return a, a + d
    if b == a or "clip" in sh: return a, b
    if (b - a) / d > 1.45: return (b - d, b) if sh.get("lead") else (a, a + d)
    return a, b
def foot_src(sp, sh, t):
    src = sp["src"]; fps = SRC[src][3]
    d = sh["t1"] - sh["t0"]; a = sp["a"]
    a, b = eff_range(sh)
    u = (t - sh["t0"]) / d
    st = a + (b - a) * u if b != a else a
    key = (id(sh), src)
    if _cache["key"] != key:
        lo = min(a, b) - 0.05; _cache.update(key=key, a=lo, frames=decode(src, lo, abs(b - a) + 0.25))
    fr = _cache["frames"]; i = int(round((st - _cache["a"]) * fps))
    return fr[min(max(i, 0), len(fr) - 1)]

def render_frame(sh, t, fi):
    sp = sh["spec"]; typ = sp["type"]; els = sh["els"]
    if typ == "black": return Image.new("RGB", (W, H), (0, 0, 0))
    if typ == "chapter":
        c = chapter_frame(sp["num"], sp["title"], sh["t0"], t)
        return grain(c.convert("RGB"), fi)
    if typ == "board":
        c = BG.copy().convert("RGBA"); d = ImageDraw.Draw(c)
        for el, ct in zip(sp["els"], els):
            if el[0] == "notice":
                n = len(el[2]); cts = [ct] + [els[0]] * 0
                # cue times per notice line are stored after the element cue
                notice_draw(c, d, el[2], sh["notice_cts"], t)
            else: el_draw(c, el, ct, t, d)
        return grain(c.convert("RGB"), fi)
    # footage
    im = foot_src(sp, sh, t)
    u = (t - sh["t0"]) / (sh["t1"] - sh["t0"])
    z = sp["zoom"][0] + (sp["zoom"][1] - sp["zoom"][0]) * u
    y = sp["y"] if sp["y"] is not None else .5
    out = fill169(im, y, z)
    if sp["desat"]:
        k = ease((t - sh["t0"]) / 0.4)
        out = ImageEnhance.Color(out).enhance(1 - 0.92 * k); out = ImageEnhance.Brightness(out).enhance(1 - 0.25 * k)
    out = out.convert("RGBA")
    if sp["over"]:
        d = ImageDraw.Draw(out)
        for el, ct in zip(sp["over"], els): el_draw(out, el, ct, t, d)
    src = sp["src"]; tag = G.get(("tag", src), lambda: tag_box(SRC[src][5]))
    ch = SECTAG.get(sh["sec"])
    if src in TOPTAG:
        out.alpha_composite(tag, (52, 52))
        if ch: out.alpha_composite(G.get(("ct", ch), lambda: tag_box(ch, 26, RED, CREAM, 20, 46)), (W - 52 - G.get(("ct", ch), None).width, 52))
    else:
        out.alpha_composite(tag, (52, 968))
        if ch: out.alpha_composite(G.get(("ct", ch), lambda: tag_box(ch, 26, RED, CREAM, 20, 46)), (52, 48))
    return out.convert("RGB")

def prepare(tl):
    # notice line cue times (resolved in build via els order): first el is notice -> its line cues follow
    for sh in tl["shots"]:
        sp = sh["spec"]
        if sp["type"] == "board" and any(e[0] == "notice" for e in sp["els"]):
            pass

def shot_at(shots, t):
    lo, hi = 0, len(shots) - 1
    while lo < hi:
        m = (lo + hi + 1) // 2
        if shots[m]["t0"] <= t + 1e-9: lo = m
        else: hi = m - 1
    return shots[lo]

def resolve_notice(tl):
    """notice lines have their own phrase cues; resolve them against the VO piece of their shot"""
    for sh in tl["shots"]:
        sp = sh["spec"]
        if sp["type"] != "board": continue
        for el, ct in zip(sp["els"], sh["els"]):
            if el[0] != "notice": continue
            k = sh["vo"]; ws = WORDS[k]; off = ct - (ws[0][0])
            # the piece offset: find shot's start time in file terms
            aud = [a for a in tl["audio"] if a["kind"] == "vo" and a["key"] == k and a["out_in"] <= sh["t0"] + 1e-6][-1]
            o = aud["out_in"] - aud["src_in"]
            cts = []
            for txt, cue in el[2]:
                if cue is None: cts.append(ct)
                else: cts.append(ws[find(k, cue, 0)][0] - 0.04 + o)
            sh["notice_cts"] = cts

def sfx_events(tl):
    ev = []
    for n, sh in enumerate(tl["shots"]):
        sp = sh["spec"]; typ = sp["type"]
        if typ in ("board", "chapter") and sh["t0"] > 0.05: ev.append(("whoosh", sh["t0"] - 0.12))
        if typ == "chapter":
            ev.append(("type", sh["t0"] + 0.1, f"CHAPTER {sp['num']}", 20)); ev.append(("thump_big", sh["t0"] + 0.5))
            ev.append(("scribble", sh["t0"] + 0.9))
        if typ == "foot" and sp.get("desat") and sp["b"] == sp["a"]:
            ev.append(("whoosh", sh["t0"] - 0.2)); ev.append(("shutter", sh["t0"] - 0.05))
        els = sp.get("els", []) if typ == "board" else sp.get("over", []) if typ == "foot" else []
        for el, ct in zip(els, sh["els"]):
            k = el[0]
            if k == "label": ev.append(("type", ct, el[2], 24))
            elif k == "date": ev.append(("type", ct, el[2], 18)); ev.append(("scribble_s", ct + len(el[2]) / 18 + 0.1))
            elif k in ("pol", "img"): ev.append(("pin", ct + 0.18))
            elif k in ("card", "redcard"): ev.append(("card", ct + 0.12))
            elif k == "stamp": ev.append(("stamp", ct + 0.12))
            elif k == "circle": ev.append(("scribble", ct))
            elif k == "notice":
                cts = sh["notice_cts"]; ev.append(("pin", cts[0] + 0.1)); ev.append(("type", cts[0] + 0.2, el[2][0][0], 22))
                pe = 0
                for i, (txt, _) in enumerate(el[2][1:], 1):
                    st = max(cts[i], pe); ev.append(("type", st, txt, 34)); pe = st + len(txt) / 34
    return ev

def jsonable(tl):
    out = dict(end=tl["end"], audio=tl["audio"], sections=tl["sections"], warns=tl["warns"], sfx=tl["sfx"],
               shots=[dict(t0=round(s["t0"], 3), t1=round(s["t1"], 3), type=s["spec"]["type"], sec=s["sec"],
                           src=s["spec"].get("src"), name=s["spec"].get("name") or s.get("clip")) for s in tl["shots"]])
    return out

def get_tl():
    tl = build_timeline(); resolve_notice(tl); tl["sfx"] = sfx_events(tl); return tl

def encoder(path):
    return subprocess.Popen(["ffmpeg", "-nostdin", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                             "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "medium", "-crf", "19", "-maxrate", "12M",
                             "-bufsize", "24M", "-threads", "2", "-pix_fmt", "yuv420p", "-g", "60", path], stdin=subprocess.PIPE)

def render_range(tl, f0, f1, path):
    enc = encoder(path); shots = tl["shots"]
    for fi in range(f0, f1):
        t = fi / FPS; sh = shot_at(shots, t)
        enc.stdin.write(render_frame(sh, t, fi).tobytes())
        if (fi - f0) % 600 == 0: print(f"[{f0}] {t:.1f}s", flush=True)
    enc.stdin.close(); enc.wait()

def main():
    mode, out = sys.argv[1], sys.argv[2]; os.makedirs(out, exist_ok=True)
    tl = get_tl()
    json.dump(jsonable(tl), open(f"{out}/timeline.json", "w"), indent=1)
    if mode == "dry":
        for e in ERRS: print("ERR", e)
        for w in tl["warns"]: print("WARN", w)
        for t, s in tl["sections"]: print(f"{int(t // 60)}:{t % 60:05.2f}  {s}")
        print("END", round(tl["end"], 2))
    elif mode == "prev":
        for x in sys.argv[3:]:
            t = float(x); sh = shot_at(tl["shots"], t)
            render_frame(sh, t, 0).save(f"{out}/p_{t:07.2f}.png")
    elif mode == "sheet":   # contact sheet of mid-points of every shot (small)
        ims = []
        for sh in tl["shots"]:
            t = min(sh["t1"] - 0.04, sh["t0"] + max(1.4, (sh["t1"] - sh["t0"]) * 0.8))
            im = render_frame(sh, t, 0).resize((384, 216)); d = ImageDraw.Draw(im)
            d.rectangle((0, 0, 90, 22), fill=(0, 0, 0)); d.text((4, 4), f"{int(t // 60)}:{t % 60:05.2f}", fill=(255, 255, 0))
            ims.append(im)
        cols = 6
        for p in range(0, len(ims), 48):
            chunk = ims[p:p + 48]; rows = math.ceil(len(chunk) / cols)
            sheet = Image.new("RGB", (cols * 384, rows * 216))
            for i, im in enumerate(chunk): sheet.paste(im, ((i % cols) * 384, (i // cols) * 216))
            sheet.save(f"{out}/sheet_{p // 48:02d}.jpg", quality=80)
    elif mode == "render":
        n = int(sys.argv[3]); N = int(round(tl["end"] * FPS))
        # split on shot boundaries for cache friendliness
        bounds = [0]
        for i in range(1, n):
            target = N * i // n; sh = shot_at(tl["shots"], target / FPS); bounds.append(int(math.ceil(sh["t0"] * FPS)))
        bounds.append(N)
        pids = []
        for i in range(n):
            pid = os.fork()
            if pid == 0:
                render_range(tl, bounds[i], bounds[i + 1], f"{out}/part{i}.mp4"); os._exit(0)
            pids.append(pid)
        for p in pids: os.waitpid(p, 0)
        with open(f"{out}/parts.txt", "w") as f:
            for i in range(n): f.write(f"file 'part{i}.mp4'\n")
        subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", f"{out}/parts.txt",
                        "-c", "copy", f"{out}/video.mp4"], check=True)
        print("done", N, "frames")

if __name__ == "__main__":
    main()
