# The full edit: cold open + six parts. Times inside vo() are seconds into that VO take
# (word times from faster-whisper on the delivered ElevenLabs takes).
import os, sys, json
sys.path.insert(0, os.path.dirname(__file__))
from PIL import Image
import gfx, gfx2, tl
from tl import Timeline, grab, S, B, FPS

T = Timeline()
F = Timeline.foot
G = Timeline.g


def frz(key, t, y=180, circles=(), labels=(), dur=8.0, zoom=0.04, sfx=(), img=None):
    im = img if img is not None else grab(key, t, y)
    return G(gfx2.freeze_circles(im, list(circles), dur, labels=list(labels), zoom=zoom), sfx=sfx)


def typ(t0, n=6, step=0.075, g=-16):
    return [(t0 + i * step, f"type_{i % 4}", g) for i in range(n)]


def beat(sharp, new, dur, t_reveal=0.45, stamp_at=None):
    sfx = []
    starts = t_reveal if isinstance(t_reveal, (list, tuple)) else [t_reveal + 0.35 * j for j in range(len(new))]
    for st in starts:
        sfx += typ(st, 5)
    if stamp_at is not None:
        sfx.append((stamp_at, "stamp", -8))
    return G(gfx2.scroll_beat(sharp, new, dur, t_reveal=t_reveal, stamp_at=stamp_at), sfx=sfx)


# ================================================================ COLD OPEN (Stage 3 edit, approved)
import render_open as RO
RO.pipe_frames = lambda name, n, f: f          # take the frame functions instead of encoding
_blur_scroll = gfx2.scroll_beat([], [], 1.0)(0.0)
gfx.scroll_frame = lambda *a, **k: _blur_scroll  # the same scroll the rest of the video uses
edl = json.load(open(f"{B}/edl.json"))["video"]
start = {}
for s in edl:
    k = s["kind"]
    nm = s.get("name", k)
    if k == "shot":
        key = "pc" if s["src"] == "PC" else "tv"
        seg = F(key, s["in"], y=s.get("y", 180), tag=s.get("tag") or False, tag_dur=s.get("tag_dur", 4.0))
        start[nm] = T.add(seg, s["dur"])
    elif k == "polaroid":
        start[nm] = T.gfxseg(RO.polaroid_seg(s["dur"]), s["dur"])
    elif k == "price":
        start[nm] = T.gfxseg(RO.price_seg(s["dur"]), s["dur"])
    elif k == "search":
        start[nm] = T.gfxseg(RO.search_seg(s["vo_off"], s["dur"]), s["dur"])
    elif k == "black":
        start[nm] = T.gfxseg(lambda t: Image.new("RGB", (1920, 1080), (0, 0, 0)), s["dur"])
# cold-open audio, as approved in Stage 3
vo4 = start["search"] + 0.35
for n, at in ((1, 0.35), (2, start["s04a_cuffs"] + 0.25), (3, start["s05a_guards"] + 0.15), (4, vo4)):
    T.aud.append((f"{S}/vo/vo{n:02d}.mp3", None, None, at, 0.0, "vo"))
def _clip_audio(key, tin, name):
    seg = [x for x in T.segs if x["t0"] == start[name]][0]
    d = seg["n"] / FPS
    T.aud.append((tl.SRC[key][0], tin, d, start[name], tl.clip_gain(key, tin, d), "clip"))
_clip_audio("pc", 622.54, "s03_arrest")
_clip_audio("tv", 4131.83, "s06_tv")
T.sfx("shutter", 0.02, -12); T.sfx("whoosh", 5.15, -14); T.sfx("stamp", start["price"], -9)
T.sfx("stamp", start["s04a_cuffs"], -9); T.sfx("record_scratch", start["black"], -8)
head = "SPONGEBOB WIKI  /  ALL TRANSCRIPTS"
for i in range(0, len(head), 3): T.sfx(f"type_{i % 4}", vo4 + 0.1 + i * (1.2 / len(head)), -17)
for i in range(9): T.sfx(f"type_{i % 4}", vo4 + 3.35 + i * 0.11, -14)
for i in range(0, 24, 3): T.sfx("pop", vo4 + 5.05 + i * 0.06, -18)
T.sfx("stamp", vo4 + 6.2, -9)
for x in (7.75, 10.27, 12.92): T.sfx("shutter", vo4 + x, -14)
for yr in (2001, 2002, 2004, 2007, 2008, 2009, 2010, 2015, 2017, 2018, 2020, 2023, 2025):
    fx = (yr - 1999) / 26; inv = 1 - (1 - fx) ** (1 / 3); T.sfx("pop", vo4 + 14.45 + 3.2 * inv, -19)
T.sfx("whoosh", vo4 + 21.75, -10)
COLD_END = T.t

# ================================================================ PART 1
T.chapter("ONE", "RESTRICTIONS APPLY")
T.vo(5, [(F("imit", 38.0), 4.3), (F("imit", 57.5), 9.9), (F("imit", 74.0), 16.9), (F("imit", 89.0), None)])
T.clip("imit", 93.9, 102.05)
KR = Image.open(f"{tl.SEG}/kr_zoom.png").convert("RGB")
T.vo(6, [(F("imit", 103.0), 3.6), (F("kra", 1.0), 6.2), (F("krb", 14.0), 9.9),
         (frz(None, 0, img=KR, dur=9.4, circles=[(4.55, (1150, 565, 1515, 745)), (5.55, (1205, 700, 1675, 885))],
              sfx=[(4.55, "pop", -12), (5.55, "pop", -12)]), 19.3),
         (F("kra", 9.0), None)])
T.clip("kra", 28.6, 32.3)
T.vo(7, [(F("army", 25.0), 3.0), (F("army", 40.5), 15.4), (F("army", 88.5), None)])
T.clip("army", 95.3, 101.5)
T.vo(8, [(F("gkp", 19.5), 3.7), (F("gkp", 29.0), 6.2), (F("gkp", 33.0), None)])
T.clip("gkp", 36.2, 49.6)
pc637 = Image.open(f"{B}/frames/pc_637.2.png").convert("RGB")
T.vo(9, [(frz("gkp", 50.0, 0, circles=[(0.5, (1320, 60, 1660, 240))], labels=[(0.9, (1330, 250), "$1.99")], dur=5.0,
              sfx=[(0.5, "pop", -11)]), 5.0),
         (G(gfx2.polaroid_hold(pc637, "Patty Caper (2008)", 3.0), sfx=[(0, "shutter", -13)]), 8.0),
         (frz("gkp", 52.0, 0, circles=[(1.2, (740, 370, 1370, 530))], dur=5.4, sfx=[(0.0, "pop", -12), (1.2, "pop", -13)]), 13.4),
         (F("army", 47.0), 16.7), (F("gpc", 26.0), None)])

# ================================================================ PART 2
T.chapter("TWO", "WHAT'S IN THE KITCHEN")
T.vo(10, [(F("gpc", 13.0), None)])
T.clip("gpc", 25.1, 31.6)
b = beat([], [0, 1], 2.4)
T.gfxseg(b["fn"], 2.4, sfx=b["sfx"])
T.vo(11, [(F("gpc", 40.5), None)])
T.clip("gpc", 50.4, 62.6)
T.vo(12, [(F("gpc", 54.8), 6.6), (F("gpc", 74.5), 13.9), (F("par", 30.0), 17.8), (F("par", 0.5), 23.6),
          (F("par", 47.0), 25.6), (F("par", 78.5), None)])
T.clip("par", 88.3, 94.8)
T.vo(13, [(F("par", 94.8), 2.7), (beat([0, 1], [2], 1.7, t_reveal=0.2), 4.4), (F("shopa", 74.5), 12.4),
          (F("shopa", 91.0), 14.2), (F("shopb", 52.0), None)])
T.clip("shopb", 64.4, 70.0)
b = beat([0, 1, 2], [4], 1.9)
T.gfxseg(b["fn"], 1.9, sfx=b["sfx"])
JARS = grab("tpa", 26.0, 0)
T.vo(14, [(F("shopb", 74.0), 2.9), (F("tpa", 0.5), 9.2), (F("tpa", 23.6), 12.2), (frz(None, 0, img=JARS, dur=3.0), None)])
T.clip("tpa", 24.9, 30.2)
T.vo(15, [(F("tpa", 18.0), 3.2), (F("tpa", 28.0), 8.0), (frz(None, 0, img=JARS, dur=1.6), 9.5),
          (beat([0, 1, 2, 4], [5], 10.3, t_reveal=0.2), 19.8), (F("army", 25.0), None)])

# ================================================================ PART 3
T.chapter("THREE", "THE USUAL SUSPECTS")
T.vo(16, [(F("army", 60.5), 4.2), (F("growth", 2.0), None)])
T.clip("growth", 25.8, 39.0)
T.vo(17, [(F("soow", 0.0), None)])
T.clip("soow", 10.45, 15.9)
T.vo(18, [(frz("soow", 13.0, 0, circles=[(3.3, (160, 905, 1250, 1055))], dur=8.9, sfx=[(3.3, "pop", -12)]), 8.9),
          (F("sotr", 108.0), None)])
T.clip("sotr", 121.85, 140.7)
T.vo(19, [(F("sotr", 141.0), 4.6), (F("sotr", 100.0), 11.2),
          (G(gfx2.text_card("THEORY #1", "LOVE", 3.7, stamp="NOT IN IT", stamp_at=1.6), sfx=[(0, "whoosh", -15), (1.6, "stamp", -9)]), 14.9),
          (F("pc", 44.1, y=150), 25.6),
          (G(gfx2.text_card("THEORY #2", "CRAB MEAT", 3.2, seed=52), sfx=[(0, "whoosh", -15)]), 28.8),
          (G(gfx2.text_card("THEORY #3", "GROUND-UP PLANKTON", 4.0, seed=53), sfx=[(0, "whoosh", -15)]), 32.8),
          (G(gfx2.quote_card(["“The one thing I can tell you that Steve", "Hillenburg has let slip is there is absolutely",
                              "no meat in the Krabby Patty. There is no", "animal product in there.”"],
                             "CINEMABLEND  ·  JULY 22, 2017", "Vincent Waller, SpongeBob producer", 9.3),
             sfx=[(0, "whoosh", -14), (0.3, "typewriter" if False else "type_1", -14)]), 42.1),
          (G(gfx2.text_card("CHUM", "CHOPPED-UP FISH", 4.2, stamp="ALSO OUT", stamp_at=1.8, seed=54),
             sfx=[(0, "whoosh", -15), (1.8, "stamp", -9)]), 46.3),
          (G(gfx2.text_card("SPONGEBOB WIKI", "CHUM IS IN IT", 3.7, sub="Proof: Call the Cops, Friend or Foe", seed=55),
             sfx=[(0, "whoosh", -15)]), 50.0),
          (F("cops", 48.0), 53.8), (F("cops", 58.0), None)])
T.clip("cops", 67.3, 81.2, cap="...CHUM!", cap_at=12.9)
T.vo(20, [(F("cops", 69.5), 3.0),
          (G(gfx2.text_card("SPONGEBOB WIKI", "CHUM IS IN IT", 2.6, stamp="WRONG", stamp_at=0.45, seed=55),
             sfx=[(0.45, "stamp", -8)]), 5.6),
          (F("fof", 172.0), 12.1), (F("fof", 120.0), 15.2), (F("fof", 196.0), 20.3), (F("sc", 2.0), 24.4),
          (F("sc", 42.5), 31.1),
          (frz("sc", 47.0, circles=[(1.5, (470, 160, 1210, 880))], dur=7.9, sfx=[(1.5, "pop", -12)]), None)])

# ================================================================ CTA
ctaimg = grab("pc", 62.5, 150)
T.vo(21, [(G(gfx2.cta(10.9, photo=ctaimg, sticker_at=4.9), sfx=[(0.0, "pop", -12), (4.9, "ding", -12)]), None)])

# ================================================================ PART 4
T.chapter("FOUR", "THE SHELF")
T.vo(22, [(F("fof", 216.0), 4.2), (F("fof", 40.0), 10.0), (F("fof", 104.8), 12.9), (F("fof", 199.0), None)])
T.clip("fof", 186.3, 189.6)
T.vo(23, [(F("fofc", 6.0), 7.3),
          (G(gfx2.stamp_over(grab("fofc", 9.0), "A LIE (PER KAREN)", 4.5, at=0.9, size=130), sfx=[(0.9, "stamp", -9)]), 11.8),
          (F("fof", 240.0), 16.7), (F("fof", 247.5), 19.5), (frz("fof", 253.0, dur=2.4), None)])
T.clip("fof", 265.2, 270.0)
b = beat([0, 1, 2, 4, 5], [3], 2.0)
T.gfxseg(b["fn"], 2.0, sfx=b["sfx"])
SHELF = grab("fof", 288.0, 120)
SH = [(450, 230, 620, 655), (628, 300, 765, 620), (775, 285, 955, 600), (925, 390, 1140, 580),
      (1108, 200, 1282, 535), (1288, 210, 1472, 515)]
sh_t = [4.12, 7.62, 9.72, 12.42, 14.62, 16.02]   # VO24 word times minus 14.3
T.vo(24, [(frz("fof", 253.0, dur=2.6), 2.6), (F("fof", 258.0), 5.4), (F("fof", 271.0), 7.9), (F("fof", 278.5), 10.6),
          (F("fof", 287.2), 11.1), (F("fof", 287.7, y=120, speed=0.75), 14.3),
          (frz(None, 0, img=SHELF, dur=20.7, zoom=0.03, circles=list(zip(sh_t, SH)),
               sfx=[(0.0, "shutter", -12)] + [(x, "hit", -12) for x in sh_t]), 35.0),
          (frz("fof", 290.6, 120, dur=4.0), None)])
T.clip("fof", 290.7, 303.3)
SHELF_ALL = [(0.0, b_) for b_ in SH]
T.vo(25, [(frz("fof", 290.6, 120, dur=2.5), 2.5), (frz(None, 0, img=SHELF, dur=3.5, circles=SHELF_ALL), 6.0), (F("fof", 283.0), 9.4),
          (F("fof", 272.0), 12.0), (F("fof", 281.0), None)])
T.clip("fof", 345.4, 356.2)
T.vo(26, [(F("fof", 356.2), None)])

# ================================================================ PART 5
T.chapter("FIVE", "ALL BUT ONE")
T.vo(27, [(F("pc", 66.0, y=150), 3.9), (F("pc", 230.5, y=150), 7.9), (F("pc", 240.5, y=150), None)])
T.clip("pc", 259.4, 279.3, y=150)
T.vo(28, [(G(gfx2.text_card("PLANKTON KNOWS", "ALL BUT ONE", 3.8, seed=56), sfx=[(0, "whoosh", -15)]), 3.8),
          (frz(None, 0, img=SHELF, dur=2.7, circles=SHELF_ALL), 6.5),
          (G(gfx2.text_card("HIS METHOD", "A, B, C ... R", 4.5, sub="one letter at a time", seed=57), sfx=[(0, "whoosh", -15)]), 11.0),
          (F("pc", 254.5, y=150), None)])
T.clip("pc", 279.7, 280.85, y=150)
T.vo(29, [(F("pc", 47.0, y=150), None)])
T.clip("pc", 54.85, 65.0, y=150)
CLAWS = grab("pc", 64.0, 150)
T.vo(30, [(frz(None, 0, img=CLAWS, dur=13.1, zoom=0.025,
               circles=[(1.5, (1400, 140, 1640, 640)), (4.9, (530, 190, 740, 540))],
               labels=[(2.3, (1330, 660), "THE FORMULA"), (5.9, (470, 560), "THE STUFF")],
               sfx=[(0.0, "shutter", -11), (1.5, "pop", -12), (4.9, "pop", -12)]), 13.1),
          (frz("pc", 63.0, 150, dur=4.5, zoom=0.05), 17.6),
          (F("pc", 56.0, y=150), 21.4), (F("pc", 123.5, y=150), 22.9), (F("pc", 86.0, y=150), 23.9),
          (F("pc", 90.41, y=60), 26.8), (F("pc", 110.19, y=120), 28.9), (F("pc", 132.78, y=180), 31.2),
          (F("pc", 180.0, y=150), 34.8), (F("pc", 599.6, y=150), None)])
T.clip("pc", 602.3, 611.2, y=150)
GKP_SIGN = grab("gkp", 50.0, 0)
T.vo(31, [(F("pc", 622.6, y=90), 2.0), (G(RO.price_seg(2.1), sfx=[(0, "stamp", -9)]), 4.0),
          (frz(None, 0, img=GKP_SIGN, dur=5.6, circles=[(0.0, (1320, 60, 1660, 240))], labels=[(0.4, (1300, 250), "NINE YEARS LATER")],
               sfx=[(0, "pop", -12)]), 9.6),
          (G(gfx2.text_card("GRAND THEFT", "$1.99", 2.4, stamp="GUILTY", stamp_at=0.5, seed=58), sfx=[(0.5, "stamp", -8)]), None)])

# ================================================================ PART 6
T.chapter("SIX", "SOLVED")
T.vo(32, [(beat([0, 1, 2, 3, 4, 5], [], 3.4), None)])
BOTTLE = grab("pc", 63.0, 150)
T.vo(33, [(F("fof", 216.0), 4.5),
          (beat([0, 1, 2, 3, 4, 5], [], 8.1), 12.6),
          (frz(None, 0, img=SHELF, dur=2.6, circles=SHELF_ALL), 15.1),
          (F("fof", 287.7, y=120, speed=0.6), 20.9), (F("pc", 123.5, y=150), 25.1),
          (frz(None, 0, img=BOTTLE, dur=3.0, zoom=0.05), 28.1),
          (beat([0, 1, 2, 3, 4, 5], [6], 6.0, t_reveal=0.5, stamp_at=3.0), None)])
FOF_B = SHELF.crop((254, 190, 854, 640))
T.vo(34, [(G(gfx2.side_by_side(FOF_B, BOTTLE, "Friend or Foe (2007)", "Patty Caper (2008)", 21.9,
                               note_a="CORK + FLAME", note_b="SCREW CAP + X"), sfx=[(0, "whoosh", -15), (0.35, "whoosh", -16)]), None)])
T.vo(35, [(G(gfx2.harmful(BOTTLE, 11.6), sfx=[(0, "pop", -12), (0.6, "pop", -12)]), None)])
T.vo(36, [(F("pc", 265.0, y=150), 7.6), (F("tpa", 18.0), 14.0), (frz(None, 0, img=JARS, dur=2.4), 16.4),
          (F("tpa", 31.5), 20.6), (F("tpb", 13.0), 25.1), (F("pc", 123.5, y=150), 30.0),
          (frz(None, 0, img=BOTTLE, dur=3.8, zoom=0.05), None)])
LB = [0.15] + [0.75 + 0.42 * i for i in range(6)]
LET = gfx2.letters(LB, 20)
T.gfxseg(LET, 3.6, sfx=[(x, f"type_{i % 4}", -10) for i, x in enumerate(LB)] + [(LB[-1] + 0.25, "ding", -14)])
T.vo(37, [(G(lambda t: LET(t + 3.6)), 2.9), (F("pc", 123.5, y=150), 7.3), (F("pc", 671.45, y=150), None)], tail=0.9)
T.gfxseg(lambda t: Image.new("RGB", (1920, 1080), (0, 0, 0)), 1.0)
