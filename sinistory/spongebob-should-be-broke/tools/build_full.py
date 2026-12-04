"""Stage 4: full render of 'SpongeBob Should Be BROKE..'.
usage: python3 build_full.py plan|audio|video|frames"""
import json, math, os, sys, subprocess
import numpy as np
from PIL import Image, ImageDraw
sys.path.insert(0, os.path.dirname(__file__))
import gfx
from gfx import W, H
import sfx as S
import engine as E
from engine import Item, Scene, Footage, Black, circle_item, tag_item, paste_center, grab, src_info

SP = E.SP
OUT = SP + "t4/out/"
os.makedirs(OUT, exist_ok=True)
FPS, SR = E.FPS, E.SR

# ------------------------------------------------------------------ VO + clips
WORDS = {c: json.load(open(SP + f"vo/final/chunk{c}.words.json")) for c in range(1, 7)}
VO_FILE = {c: SP + f"vo/final/chunk{c}.mp3" for c in range(1, 7)}
VO_END = {c: WORDS[c][-1]["e"] + 0.35 for c in range(1, 7)}

CL = json.load(open(SP + "clips.json"))   # final in/out, overrides already applied

EPS = {  # clip -> episode tag
    "A": "BIG PINK LOSER · 2001", "AN": "BIG PINK LOSER · 2001", "B": "EMPLOYEE OF THE MONTH · 2000",
    "C": "THE SPONGEBOB SQUAREPANTS MOVIE · 2004", "D": "SQUEAKY BOOTS · 1999", "Y": "SQUEAKY BOOTS · 1999",
    "F": "SQUID ON STRIKE · 2001", "G": "SQUID ON STRIKE · 2001", "H": "SQUID ON STRIKE · 2001",
    "I": "KRUSTY KRAB TRAINING VIDEO · 2002", "J": "PEST OF THE WEST · 2008", "K": "PEST OF THE WEST · 2008",
    "M": "THE ABRASIVE SIDE · 2010", "M2": "THE ABRASIVE SIDE · 2010", "N": "KOOKY COOKS · 2021", "O": "SPONGEBOB ON PARADE · 2023",
    "P": "SPONGEBOB, YOU'RE FIRED · 2013", "Q": "SPONGEBOB, YOU'RE FIRED · 2013", "AM": "SPONGEBOB, YOU'RE FIRED · 2013",
    "S": "WHAT EVER HAPPENED TO SPONGEBOB? · 2008", "T": "KRUSTY DOGS · 2010", "U": "HOME SWEET RUBBLE · 2012",
    "V": "BOSS FOR A DAY · 2020", "W": "BORN AGAIN KRABS · 2003", "X": "BORN AGAIN KRABS · 2003",
    "Z": "BOSSY BOOTS · 2000", "AA": "BOSSY BOOTS · 2000", "AB": "NEW DIGS · 2007",
    "AC": "ONE KRAB'S TRASH · 2002", "AD": "ONE KRAB'S TRASH · 2002", "AE": "SHELL SHOCKED · 2009",
    "AF": "SHELL SHOCKED · 2009", "AG": "SHELL SHOCKED · 2009", "AH": "HOME SWEET PINEAPPLE · 1999",
    "AI": "HOME SWEET PINEAPPLE · 1999", "AJ": "GARY'S PLAYHOUSE · 2023", "AL": "BUBBLESTAND · 1999",
}

# clip -> (chunk, approx VO time where the previous word ends)
CUTS = {
    1: [("A", 11.84), ("B", 73.7), ("C", 78.0)],
    2: [("D", 10.8), ("F", 40.7), ("G", 48.5), ("H", 66.6), ("I", 91.5), ("J", 95.0), ("K", 105.1),
        ("M", 121.0), ("M2", 121.0), ("N", 135.0), ("O", 146.3), ("P", 158.9), ("Q", 165.7)],
    3: [("S", 6.1), ("T", 22.0), ("U", 42.8), ("V", 57.5), ("W", 77.9), ("X", 79.8)],
    4: [("Y", 20.5), ("Z", 32.3), ("AA", 40.0), ("AB", 47.9), ("AC", 70.3), ("AD", 73.9), ("AE", 91.6),
        ("AF", 110.0), ("AG", 115.7)],
    5: [("AH", 13.7), ("AI", 16.5), ("AJ", 43.32), ("AL", 67.1)],
    6: [("AM", 14.7)],
}
CUT_OVERRIDE = {"V": 57.72, "A": 12.0}
CUT_SAME = {"M2": "M"}


def cut_time(c, approx):
    Wd = WORDS[c]
    i = min(range(len(Wd)), key=lambda j: abs(Wd[j]["e"] - approx))
    e = Wd[i]["e"]
    nxt = Wd[i + 1]["s"] if i + 1 < len(Wd) else e + 0.3
    return min((e + nxt) / 2, e + 0.25)


PARTS = {2: ("PART 1", "THE PAYCHECK"), 3: ("PART 2", "THE DEDUCTIONS"),
         4: ("PART 3", "WHERE THE MONEY GOES"), 5: ("PART 4", "WHY HE ISN'T ON THE STREET")}
CARD_DUR = 2.4

# ------------------------------------------------------------------ timeline
SEG = []      # dicts: kind, t (out start), d (duration), + fields
t = 0.0
for c in range(1, 7):
    if c in PARTS:
        SEG.append(dict(kind="card", t=t, d=CARD_DUR, part=PARTS[c]))
        t += CARD_DUR
    v = 0.0
    for k, approx in CUTS[c]:
        cv = v if k in CUT_SAME else CUT_OVERRIDE.get(k, cut_time(c, approx))
        SEG.append(dict(kind="vo", c=c, v0=v, v1=cv, t=t, d=cv - v))
        t += cv - v
        d = CL[k]["tout"] - CL[k]["tin"]
        SEG.append(dict(kind="clip", k=k, t=t, d=d))
        t += d
        v = cv
    if c == 6:
        SEG.append(dict(kind="vo", c=c, v0=v, v1=VO_END[c] - 0.2, t=t, d=VO_END[c] - 0.2 - v))
        t += VO_END[c] - 0.2 - v
        d = CL["AN"]["tout"] - CL["AN"]["tin"]
        SEG.append(dict(kind="clip", k="AN", t=t, d=d))
        t += d
        SEG.append(dict(kind="black", t=t, d=1.2))
        t += 1.2
    else:
        SEG.append(dict(kind="vo", c=c, v0=v, v1=VO_END[c], t=t, d=VO_END[c] - v))
        t += VO_END[c] - v
TOTAL = t


def O(c, v):
    for s in SEG:
        if s["kind"] == "vo" and s["c"] == c and s["v0"] - 1e-6 <= v < s["v1"] + 1e-6:
            return s["t"] + v - s["v0"]
    raise ValueError(f"VO time {c}:{v} not in a VO piece")


# ------------------------------------------------------------------ shot helpers
def is_cap(src):
    return src.startswith("src/")


def win(src, pos="top"):
    """Default camera boxes that keep burned-in captions out of frame."""
    wide = src_info(src)[0] == 1024
    if not is_cap(src):
        return (0.5, 0.5, 1.0), (0.5, 0.47, 0.9)
    if wide:
        return ((0.5, 0.37, 0.74), (0.5, 0.36, 0.68)) if pos == "top" else ((0.5, 0.63, 0.74), (0.5, 0.64, 0.68))
    return ((0.5, 0.375, 1.0), (0.5, 0.375, 0.9)) if pos == "top" else ((0.5, 0.625, 1.0), (0.5, 0.625, 0.9))


def F(src, ss, a=None, b=None, ep=None, pos="top", sfx="whoosh"):
    def mk():
        da, db = win(src, pos)
        s = Footage(a or da, b or db, src=src, ss=ss)
        s.ep = ep
        if sfx:
            s.sfx.append((0, sfx, -21 if sfx == "whoosh" else -20))
        return s
    return mk


def ST(src, tt, a=None, b=None, ep=None, pos="top", items=(), sfx=None):
    def mk():
        da, db = win(src, pos)
        img = grab(src, tt)
        s = Footage(a or da, b or db, still=img)
        s.ep = ep
        sw, sh = img.size
        for it in items:          # ('circle', t_on, nx, ny, w, h)
            if it[0] == "circle":
                s.add(circle_item(it[1], it[2] * sw, it[3] * sh, it[4], it[5]))
                s.sfx.append((it[1], "marker", -23))
        if sfx:
            s.sfx.append((0, sfx, -21))
        return s
    return mk


NAVY = gfx.navy_bg()


def POL(src, tt, caption, crop=None, angle=-2.5, quote=None):
    def mk():
        img = grab(src, tt)
        sw, sh = img.size
        if crop:
            cb = crop
        elif not is_cap(src):
            cb = (0, 0, 1, 1)
        elif sw == 1024:
            cb = (0.12, 0, 0.88, 0.76)
        else:
            cb = (0, 0, 1, 0.75)
        ph = img.crop((int(cb[0] * sw), int(cb[1] * sh), int(cb[2] * sw), int(cb[3] * sh)))
        b = NAVY.copy().convert("RGBA")
        pw = 980 if quote is None else 900
        pol = gfx.polaroid(ph, caption, photo_w=pw, angle=angle)
        cx = W / 2 if quote is None else 760
        paste_center(b, pol, cx, H / 2 + 10)
        s = Scene(b, 1.0, 1.06, focus=(W / 2, H / 2) if quote is None else (900, 540))
        if quote:
            s.add(Item(quote[0], "wipe", gfx.marker_text(quote[1], 84, angle=-6), 1420, 300, dur=0.35))
            s.sfx.append((quote[0], "marker", -23))
        s.sfx.append((0, "pop", -20))
        return s
    return mk


def PART(part, title):
    def mk():
        b = gfx.paper_bg().convert("RGBA")
        s = Scene(b, 1.0, 1.04)
        f_p = gfx.font("SpecialElite", 64)
        title_sp = gfx.marker_text(title, 170 if len(title) < 16 else 130, color=(24, 24, 28), angle=0, fnt="Anton")
        dt0, step = 0.12, 0.07

        def draw_part(c, dt, x, y):
            n = min(len(part), int((dt) / step) + 1)
            d = ImageDraw.Draw(c)
            tw = d.textlength(part, font=f_p)
            d.text(((W - tw) / 2, 300), part[:n], font=f_p, fill=(40, 40, 44, 255))

        s.add(Item(dt0, "func", fn=draw_part))
        t_title = dt0 + len(part) * step + 0.15
        s.add(Item(t_title, "stamp", title_sp, W / 2, 540))
        tw = title_sp.size[0]

        def underline(c, dt, x, y):
            p = max(0, min(1, dt / 0.28))
            d = ImageDraw.Draw(c)
            x0 = W / 2 - tw / 2 + 20
            x1 = x0 + (tw - 40) * p
            pts = [(xx, 680 + 5 * math.sin(xx / 140)) for xx in np.linspace(x0, x1, 40)]
            d.line(pts, fill=gfx.RED + (255,), width=16, joint="curve")

        s.add(Item(t_title + 0.45, "func", fn=underline))
        for i, ch in enumerate(part):
            if ch != " ":
                s.sfx.append((dt0 + i * step, "type%d" % (i % 6), -22))
        s.sfx.append((t_title, "hit", -14))
        s.sfx.append((t_title + 0.45, "marker", -24))
        return s
    return mk


def WALL(roll, t_base):
    """roll: (src, t, caption, pop_vo_time, angle)"""
    def mk():
        b = NAVY.copy().convert("RGBA")
        s = Scene(b, 1.0, 1.07)
        pos = [(370, 300), (960, 290), (1550, 305), (380, 790), (965, 785), (1545, 795)]
        for (src, tt, cap, tv, ang), (x, y) in zip(roll, pos):
            img = grab(src, tt)
            sw, sh = img.size
            cb = (0.08, 0, 0.92, 0.76) if sw == 1024 else (0, 0, 1, 0.75)
            ph = img.crop((int(cb[0] * sw), int(cb[1] * sh), int(cb[2] * sw), int(cb[3] * sh)))
            sp = gfx.polaroid(ph, cap, photo_w=470, angle=ang)
            sp = sp.resize((int(sp.size[0] * 0.92), int(sp.size[1] * 0.92)), Image.LANCZOS)
            s.add(Item(tv - t_base, "pop", sp, x, y))
            s.sfx.append((tv - t_base, "pop", -21))
        return s
    return mk


def subscribe_btn(state):
    w, h = 470, 110
    im = Image.new("RGBA", (w + 40, h + 40), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    col = (204, 0, 0, 255) if state == 0 else (60, 60, 64, 255)
    d.rounded_rectangle((20, 20, 20 + w, 20 + h), radius=24, fill=col)
    f = gfx.font("Oswald", 56)
    txt = "SUBSCRIBE" if state == 0 else "SUBSCRIBED"
    tw = d.textlength(txt, font=f)
    d.text((20 + (w - tw) / 2, 20 + 14), txt, font=f, fill=(255, 255, 255, 255))
    return gfx.shadowed(im, off=(6, 8), blur=10, alpha=120)


def cta_items(shot, t_in, t_click, t_out):
    b0, b1 = subscribe_btn(0), subscribe_btn(1)

    def draw(c, dt, x, y):
        tt = dt + t_in
        if tt > t_out:
            return
        p = min(1, dt / 0.25)
        yy = H - 150 + (1 - E.ease(p)) * 260
        if tt < t_click:
            paste_center(c, b0, W / 2, yy)
        else:
            q = min(1, (tt - t_click) / 0.12)
            paste_center(c, b1, W / 2, yy, 1.0 - 0.06 * math.sin(math.pi * q))
    shot.add(Item(t_in, "func", fn=draw, space="screen"))
    shot.sfx.append((t_in, "pop", -20))
    shot.sfx.append((t_click, "pop", -18))


# ------------------------------------------------------------------ plan (VO-local times)
S2W = "clean/s2d1.mp4"
S1 = "clean/s1d1.mp4"
WIDE = 2957.6
SMILE = (313 / 960, 447 / 720)

PLAN = {1: [
    (0.00, POL(S2W, 2939.3, "Big Pink Loser (2001)")),
    (2.85, ST(S2W, WIDE, (0.5, 0.5, 1.0), (0.36, 0.56, 0.66), sfx="whoosh")),
    (5.05, ST(S2W, WIDE, (0.31, 0.56, 0.52), (0.31, 0.58, 0.46),
              items=[("circle", 7.72 - 5.05, SMILE[0], SMILE[1], 470, 250)])),
    (9.25, F(S2W, 2944.55, ep="BIG PINK LOSER · 2001")),
    (12.00, ST(S2W, WIDE, (0.30, 0.57, 0.56), (0.30, 0.57, 0.50))),
    (14.10, ST(S2W, 2956.9, (0.5, 0.5, 0.95), (0.45, 0.5, 0.82), sfx="whoosh")),
    (17.40, ST(S2W, WIDE, (0.62, 0.55, 0.62), (0.63, 0.55, 0.54))),
    (21.50, ST(S2W, 2962.6, (0.33, 0.5, 0.62), (0.32, 0.48, 0.52), sfx="whoosh")),
    (24.10, ST(S2W, WIDE, (0.31, 0.56, 0.50), (0.31, 0.56, 0.42))),
    (26.55, F(S1, 6903.0, ep="PICKLES · 1999")),
    (29.95, F(S1, 6909.0, (0.45, 0.5, 0.8), (0.5, 0.5, 0.7), sfx=None)),
    (32.30, POL("src/n08.mp4", 4325.5, "Krusty Dogs (2010)", crop=(0, 0, 1, 0.82))),
    (33.95, ST("src/n08.mp4", 4325.5, (0.45, 0.40, 0.80), (0.40, 0.40, 0.70), ep="KRUSTY DOGS · 2010", sfx="whoosh")),
    (35.85, ST("src/n14.mp4", 4165.5, (0.55, 0.37, 0.76), (0.50, 0.37, 0.70), ep="SPONGEBOB, YOU'RE FIRED · 2013", sfx="whoosh")),
    (37.65, ST("src/n14.mp4", 4165.5, (0.26, 0.45, 0.50), (0.24, 0.47, 0.42),
               items=[("circle", 38.95 - 37.65, 0.22, 0.47, 520, 520)])),
    (39.75, WALL([("src/f06.mp4", 776, "Squid on Strike (2001)", 39.80, -4),
                  ("src/f06.mp4", 8926, "One Krab's Trash (2002)", 40.60, 3),
                  ("src/f08.mp4", 627, "Born Again Krabs (2003)", 41.20, -2),
                  ("src/f11.mp4", 6925, "New Digs (2007)", 42.00, 4),
                  ("src/f13.mp4", 1476.3, "Pest of the West (2008)", 42.70, -3),
                  ("src/t07.mp4", 10100.5, "Boss for a Day (2020)", 43.40, 2)], 39.75)),
    (48.95, ST("src/f06.mp4", 8926, (0.62, 0.42, 0.72), (0.64, 0.42, 0.62), ep="ONE KRAB'S TRASH · 2002", sfx="whoosh")),
    (52.85, POL("src/n04.mp4", 6471.5, "Shell Shocked (2009)", crop=(0, 0, 1, 0.75), quote=(53.75 - 52.85, "\"all my savings\""))),
    (55.75, F("src/n14.mp4", 5303.6, (0.5, 0.34, 0.68), (0.55, 0.34, 0.62))),
    (60.35, ST("src/n14.mp4", 5312, (0.40, 0.30, 0.55), (0.465, 0.60, 0.27), sfx="scratch",
               items=[("circle", 61.3 - 60.35, 0.447, 0.616, 560, 600)])),
    (64.00, POL("src/f01.mp4", 212, "Help Wanted (1999)")),
    (65.90, ST("src/f01.mp4", 482.5, (0.5, 0.375, 1.0), (0.48, 0.36, 0.8), ep="HELP WANTED · 1999", sfx="whoosh")),
    (69.80, F("src/f02.mp4", 4752.0, ep="EMPLOYEE OF THE MONTH · 2000")),
    (72.0, F("src/f02.mp4", 4759.5, sfx=None)),
    (74.10, POL("src/movie.mp4", 290, "The SpongeBob SquarePants Movie (2004)", crop=(0, 0.2, 1, 0.8))),
    (79.00, F("src/movie.mp4", 306.0)),
    (82.00, ST("src/movie.mp4", 307.5, (0.35, 0.36, 0.6), (0.3, 0.33, 0.45), sfx="whoosh")),
    (86.60, F(S1, 6930.0)),
    (89.20, ST("src/f01.mp4", 489.3, (0.5, 0.375, 1.0), (0.52, 0.36, 0.8), sfx="whoosh")),
    (92.20, F("src/f01.mp4", 474, sfx=None)),
    (95.20, F(S1, 9733.6)),
    (99.00, F(S1, 9737.0, sfx=None)),
    (103.10, F(S2W, 2950.4)),
], 2: [
    (0.0, F(S1, 9587.0, ep="SQUEAKY BOOTS · 1999")),
    (3.4, ST(S1, 9588.5, (0.6, 0.5, 0.7), (0.62, 0.5, 0.6))),
    (6.8, POL(S1, 9590.0, "Squeaky Boots (1999)")),
    (8.8, F(S1, 9590.5)),
    (11.2, F(S1, 10137.3)),
    (14.2, F(S1, 10140.0, sfx=None)),
    (16.9, F(S1, 10143.0)),
    (19.9, ST(S1, 10140.5, (0.5, 0.55, 0.7), (0.5, 0.58, 0.55))),
    (24.0, ST(S1, 10138.5, (0.5, 0.5, 0.9), (0.45, 0.5, 0.75), sfx="whoosh")),
    (27.0, POL("src/f06.mp4", 745, "Squid on Strike (2001)")),
    (29.0, F("src/f06.mp4", 742.0, ep="SQUID ON STRIKE · 2001")),
    (33.5, F("src/f06.mp4", 745.5, sfx=None)),
    (37.6, F("src/f06.mp4", 754.0)),
    (41.1, F("src/f06.mp4", 760.3, sfx=None)),
    (44.1, F("src/f06.mp4", 762.0)),
    (48.9, F("src/f06.mp4", 773.5)),
    (51.0, ST("src/f06.mp4", 776, (0.45, 0.42, 0.8), (0.44, 0.45, 0.66),
              items=[("circle", 51.84 - 51.0, 0.465, 0.335, 740, 260), ("circle", 53.24 - 51.0, 0.44, 0.498, 740, 250),
                     ("circle", 54.64 - 51.0, 0.39, 0.575, 680, 260)])),
    (56.3, F("src/f06.mp4", 777.5)),
    (61.2, F("src/f06.mp4", 788.0)),
    (67.2, ST("src/f06.mp4", 798.0, (0.5, 0.375, 0.8), (0.5, 0.36, 0.66))),
    (70.4, F("src/f06.mp4", 780.0)),
    (73.4, ST("src/f06.mp4", 783.0, (0.6, 0.375, 0.8), (0.62, 0.36, 0.66))),
    (76.9, F("src/f06.mp4", 789.5)),
    (81.0, ST("src/n08.mp4", 4325.5, (0.45, 0.40, 0.80), (0.42, 0.40, 0.66), sfx="whoosh")),
    (85.6, F("src/f07.mp4", 3866.0, ep="KRUSTY KRAB TRAINING VIDEO · 2002")),
    (88.2, POL("src/f07.mp4", 3876.0, "Krusty Krab Training Video (2002)")),
    (92.0, POL("src/f13.mp4", 1470.0, "Pest of the West (2008)")),
    (93.6, F("src/f13.mp4", 1466.0, ep="PEST OF THE WEST · 2008")),
    (95.4, ST("src/f13.mp4", 1477.3, (0.5, 0.375, 0.9), (0.4, 0.4, 0.6))),
    (99.7, F("src/f13.mp4", 1478.0)),
    (105.5, F("src/n07.mp4", 8337.8, ep="THE ABRASIVE SIDE · 2010")),
    (107.5, POL("src/n07.mp4", 8342.2, "The Abrasive Side (2010)")),
    (109.5, F("src/n07.mp4", 8340.0)),
    (114.0, F("src/n07.mp4", 8346.0, sfx=None)),
    (121.5, ST("src/n07.mp4", 8347.5, (0.5, 0.375, 0.9), (0.5, 0.36, 0.7))),
    (125.3, F("src/n07.mp4", 8360.0)),
    (131.4, POL("src/t08.mp4", 7722.0, "Kooky Cooks (2021)")),
    (133.2, F("src/t08.mp4", 7726.0, ep="KOOKY COOKS · 2021")),
    (135.3, POL("src/t11.mp4", 4025.0, "SpongeBob on Parade (2023)")),
    (137.5, F("src/t11.mp4", 4015.0, ep="SPONGEBOB ON PARADE · 2023")),
    (141.0, F("src/t11.mp4", 4024.0, sfx=None)),
    (146.9, POL("src/n14.mp4", 4147.0, "SpongeBob, You're Fired (2013)")),
    (149.0, F("src/n14.mp4", 4146.0)),
    (151.8, F("src/n14.mp4", 4149.5, sfx=None)),
    (159.3, ST("src/n14.mp4", 4165.5, (0.5, 0.37, 0.74), (0.45, 0.37, 0.6))),
    (162.2, ST("src/n14.mp4", 4168.5, (0.3, 0.37, 0.6), (0.28, 0.37, 0.5), sfx="whoosh")),
    (166.1, ST("src/n14.mp4", 4180.5, (0.5, 0.37, 0.74), (0.5, 0.35, 0.6))),
    (169.0, ST("src/n14.mp4", 4183.0, (0.5, 0.37, 0.7), (0.5, 0.35, 0.56), sfx="whoosh")),
], 3: [
    (0.0, ST("src/n14.mp4", 4165.5, (0.3, 0.42, 0.55), (0.26, 0.45, 0.45))),
    (3.3, POL("src/f13.mp4", 4049.0, "What Ever Happened to SpongeBob? (2008)")),
    (5.0, F("src/f13.mp4", 4049.0, ep="WHAT EVER HAPPENED TO SPONGEBOB? · 2008")),
    (6.4, ST("src/f13.mp4", 4052.0, (0.5, 0.375, 0.85), (0.5, 0.37, 0.7))),
    (9.0, F("src/n08.mp4", 4289.5)),
    (12.0, F("src/n08.mp4", 4299.8)),
    (14.7, F("src/n08.mp4", 4266.9)),
    (19.1, F("src/n08.mp4", 4307.0)),
    (22.4, POL("src/n11.mp4", 6262.0, "Home Sweet Rubble (2012)")),
    (24.4, F("src/n11.mp4", 6262.0, ep="HOME SWEET RUBBLE · 2012")),
    (28.6, F("src/n11.mp4", 6260.0)),
    (33.5, F("src/n11.mp4", 6279.0)),
    (38.4, F("src/n11.mp4", 6284.0, sfx=None)),
    (43.3, ST("src/n11.mp4", 6295.5, (0.5, 0.375, 0.9), (0.5, 0.37, 0.72))),
    (47.8, POL("src/t07.mp4", 10085.0, "Boss for a Day (2020)")),
    (49.8, F("src/t07.mp4", 10080.0, ep="BOSS FOR A DAY · 2020")),
    (53.9, F("src/t07.mp4", 10090.0)),
    (57.72, ST("src/t07.mp4", 10100.5, (0.45, 0.36, 0.6), (0.45, 0.33, 0.5))),
    (59.6, F("src/f06.mp4", 8862.0)),
    (63.0, F("src/f08.mp4", 627.0, sfx=None)),
    (66.7, ST("src/f08.mp4", 627.0, (0.5, 0.33, 0.8), (0.5, 0.3, 0.6))),
    (71.6, POL("src/f08.mp4", 617.0, "Born Again Krabs (2003)")),
    (73.6, F("src/f08.mp4", 607.0, ep="BORN AGAIN KRABS · 2003")),
    (78.3, ST("src/f08.mp4", 647.0)),
    (80.2, F("src/f08.mp4", 662.0)),
    (84.6, F("src/f08.mp4", 680.0)),
    (88.8, ST("src/f08.mp4", 627.0, (0.5, 0.375, 0.9), (0.5, 0.33, 0.62))),
    (91.7, F(S1, 985.0)),
], 4: [
    (0.0, F("src/f11.mp4", 6930.0, ep="NEW DIGS · 2007")),
    (5.5, F(S1, 9587.0)),
    (11.0, F(S1, 9630.0)),
    (16.9, F(S1, 9650.0, sfx=None)),
    (21.0, POL(S2W, 2760.0, "Bossy Boots (2000)")),
    (23.0, F(S2W, 2755.0, ep="BOSSY BOOTS · 2000")),
    (28.7, F(S2W, 2767.0)),
    (32.8, F(S2W, 2780.0)),
    (34.6, ST(S2W, 2777.8, (0.5, 0.5, 1.0), (0.45, 0.33, 0.9),
              items=[("circle", 37.2 - 34.6, 0.12, 0.11, 340, 310), ("circle", 38.8 - 34.6, 0.465, 0.24, 760, 200)])),
    (40.5, POL("src/f11.mp4", 6900.0, "New Digs (2007)")),
    (42.5, F("src/f11.mp4", 6870.0)),
    (48.3, ST("src/f11.mp4", 6933.6, (0.5, 0.375, 1.0), (0.5, 0.3, 0.62))),
    (53.3, POL("src/f06.mp4", 8858.0, "One Krab's Trash (2002)")),
    (55.3, F("src/f06.mp4", 8860.0)),
    (58.7, F("src/f06.mp4", 8866.0, sfx=None)),
    (61.8, F("src/f06.mp4", 8875.0)),
    (67.4, F("src/f06.mp4", 8905.0)),
    (70.7, F("src/f06.mp4", 8932.0)),
    (74.5, ST("src/f06.mp4", 8940.0)),
    (78.2, F("src/f06.mp4", 8878.0)),
    (85.3, F("src/n04.mp4", 6458.0, ep="SHELL SHOCKED · 2009")),
    (88.5, ST("src/n04.mp4", 6462.0, (0.6, 0.375, 0.8), (0.65, 0.36, 0.6))),
    (92.0, F("src/n04.mp4", 6473.5)),
    (96.0, F("src/n04.mp4", 6488.0)),
    (98.3, ST("src/n04.mp4", 6499.5, (0.5, 0.45, 0.8), (0.48, 0.46, 0.72), items=[("circle", 0.3, 0.474, 0.52, 270, 250)])),
    (99.6, F("src/n04.mp4", 6560.0)),
    (104.0, F("src/n04.mp4", 6566.0, sfx=None)),
    (110.4, ST("src/n04.mp4", 6575.0)),
    (116.2, ST("src/n04.mp4", 6585.0)),
    (122.2, F("src/n04.mp4", 6600.0)),
    (126.0, F("src/n04.mp4", 6604.0, sfx=None)),
], 5: [
    (0.0, F(S2W, 2935.0)),
    (3.2, ST(S2W, 2938.0)),
    (5.1, F(S1, 5640.0, ep="HOME SWEET PINEAPPLE · 1999")),
    (7.5, POL(S1, 5661.0, "Home Sweet Pineapple (1999)")),
    (9.5, F(S1, 5630.0)),
    (16.9, F(S1, 6108.0)),
    (20.0, F(S1, 6160.0, sfx=None)),
    (23.6, F(S1, 6166.0)),
    (27.0, ST(S1, 6170.0)),
    (30.7, F(S1, 6172.0)),
    (34.5, F(S1, 6120.0, sfx=None)),
    (39.5, POL("src/t12.mp4", 2100.0, "Gary's Playhouse (2023)")),
    (41.3, F("src/t12.mp4", 2105.0, ep="GARY'S PLAYHOUSE · 2023")),
    (43.32, ST(S1, 6170.0, (0.5, 0.5, 0.9), (0.5, 0.45, 0.6))),
    (49.1, F(S1, 6164.0)),
    (54.6, F(S1, 8221.0, ep="JELLYFISH JAM · 1999")),
    (58.5, F(S1, 8232.0, sfx=None)),
    (61.7, POL(S1, 980.0, "Bubblestand (1999)")),
    (63.7, F(S1, 970.0, ep="BUBBLESTAND · 1999")),
    (67.7, ST(S1, 1006.5)),
    (72.0, F(S1, 1010.0)),
], 6: [
    (0.0, ST("src/n14.mp4", 4165.5, (0.3, 0.42, 0.55), (0.26, 0.45, 0.45))),
    (2.5, F("src/n14.mp4", 5238.0)),
    (6.9, F("src/n14.mp4", 5245.0)),
    (12.2, F("src/n14.mp4", 5253.0, sfx=None)),
    (15.1, ST("src/n14.mp4", 5312, (0.40, 0.30, 0.55), (0.465, 0.60, 0.30), sfx="whoosh",
              items=[("circle", 0.6, 0.447, 0.616, 520, 560)])),
    (18.1, ST("src/n14.mp4", 5300.0, (0.5, 0.37, 0.74), (0.5, 0.36, 0.62))),
    (21.3, F("src/n14.mp4", 5301.0)),
    (25.6, ST("src/n14.mp4", 5310.5, (0.5, 0.37, 0.74), (0.45, 0.4, 0.6), sfx="whoosh")),
    (28.1, POL(S2W, 2939.3, "Big Pink Loser (2001)")),
    (30.5, F(S2W, 2950.4)),
    (33.0, ST(S2W, WIDE, (0.5, 0.5, 1.0), (0.45, 0.52, 0.8))),
    (37.0, F(S2W, 2957.0, sfx=None)),
]}

# clip footage framing overrides (cx, cy, wf) a/b; default = caption-safe window
CLIP_WIN = {}
CLIP_SPLIT = {"C": (300.0, (0.5, 0.63, 0.72), (0.5, 0.63, 0.68))}   # source time, window after it (top captions)


def clip_shot(k):
    c = CL[k]
    src = c["src"]
    pos = CLIP_WIN.get(k, "top")
    if pos == "mid":
        a, b = (0.5, 0.5, 0.75), (0.5, 0.5, 0.7)
    else:
        a, b = win(src, pos)
        b = (b[0], b[1], (a[2] + b[2]) / 2)   # gentler push on character clips
    s = Footage(a, b, src=src, ss=c["tin"])
    s.ep = EPS.get(k)
    s.sfx.append((0, "whoosh", -22))
    return s


def build_shots():
    shots = []
    for s in SEG:
        if s["kind"] == "card":
            sh = PART(*s["part"])()
            sh.t0 = s["t"]
            shots.append(sh)
        elif s["kind"] == "clip":
            sh = clip_shot(s["k"])
            sh.t0 = s["t"]
            shots.append(sh)
            if s["k"] in CLIP_SPLIT:
                ts, a, b = CLIP_SPLIT[s["k"]]
                s2 = Footage(a, b, src=CL[s["k"]]["src"], ss=ts)
                s2.t0 = s["t"] + ts - CL[s["k"]]["tin"]
                shots.append(s2)
        elif s["kind"] == "black":
            sh = Black()
            sh.t0 = s["t"]
            shots.append(sh)
    # VO shots
    for c, plan in PLAN.items():
        plan = sorted(plan, key=lambda x: x[0])
        pieces = [s for s in SEG if s["kind"] == "vo" and s["c"] == c]
        for p in pieces:
            inside = [(v, mk) for v, mk in plan if p["v0"] - 1e-6 <= v < p["v1"] - 0.05]
            before = [(v, mk) for v, mk in plan if v < p["v0"] - 1e-6]
            if inside and p["v0"] + 0.05 < inside[0][0] <= p["v0"] + 1.0:
                inside[0] = (p["v0"], inside[0][1])     # pull a near shot to the piece start
            if not inside or inside[0][0] > p["v0"] + 0.05:
                if before:   # continue the previous VO shot after a clip
                    inside = [(p["v0"], before[-1][1])] + inside
                elif not inside:
                    raise ValueError(f"no shot for chunk {c} piece {p['v0']}")
            for v, mk in inside:
                sh = mk()
                sh.t0 = p["t"] + max(v, p["v0"]) - p["v0"]
                shots.append(sh)
    shots.sort(key=lambda s: s.t0)
    shots = [s for i, s in enumerate(shots)
             if i + 1 == len(shots) or shots[i + 1].t0 - s.t0 >= 1.5 / FPS]   # drop zero-length shots
    # episode tags on first footage use
    seen = set()
    for sh in shots:
        if isinstance(sh, Footage) and sh.ep and sh.ep not in seen:
            sh.add(tag_item(sh.ep))
            seen.add(sh.ep)
    # CTA on the shot under "subscribing"
    t_in, t_click, t_out = O(3, 95.0), O(3, 96.3), O(3, 101.9)
    host = max((s for s in shots if s.t0 <= t_in), key=lambda s: s.t0)
    cta_items(host, t_in - host.t0, t_click - host.t0, t_out - host.t0)
    return shots


# ------------------------------------------------------------------ audio
def render_audio(shots, path):
    n = int(round(TOTAL * SR))
    mix = np.zeros(n, np.float32)
    vo = {c: E.decode(VO_FILE[c]) for c in range(1, 7)}
    lv = np.mean([E.loudness(vo[c], OUT + "_l.wav") for c in range(1, 7)])
    for s in SEG:
        a = int(round(s["t"] * SR))
        if s["kind"] == "vo":
            x = vo[s["c"]][int(s["v0"] * SR): int(s["v1"] * SR)].copy()
            x = E.fade(x, 6)
        elif s["kind"] == "clip":
            x = E.decode(SP + f"clipaudio/{s['k']}.wav")
            x = x[: int(s["d"] * SR)].copy()
            lc = E.loudness(x, OUT + "_l.wav")
            g = 10 ** (np.clip(lv - lc - 1.0, -10, 12) / 20)
            x = E.fade(x * g, 12)
            print(f"clip {s['k']}: {lc:.1f} LUFS, gain {20 * np.log10(g):+.1f} dB", flush=True)
        else:
            continue
        e = min(n, a + len(x))
        mix[a:e] += x[: e - a]
    bank = {"whoosh": S.whoosh(), "pop": S.pop(), "stamp": S.stamp(), "ding": S.ding(), "hit": S.hit(),
            "scratch": S.scratch(), "shutter": S.shutter(), "marker": S.marker()}
    for i in range(6):
        bank["type%d" % i] = S.type_key(seed=100 + i)
    for sh in shots:
        for dt, name, db in sh.sfx:
            x = bank[name] * 10 ** (db / 20)
            a = int((sh.t0 + dt) * SR)
            e = min(n, a + len(x))
            if a < n:
                mix[a:e] += x[: e - a]
    E.write_wav(path, mix)


if __name__ == "__main__":
    what = sys.argv[1] if len(sys.argv) > 1 else "plan"
    shots = build_shots()
    print(f"total {TOTAL:.2f}s ({int(TOTAL // 60)}:{TOTAL % 60:04.1f}), {len(shots)} shots", flush=True)
    if what == "plan":
        for s in SEG:
            print(s["kind"], f"{s['t']:8.2f} {s['d']:6.2f}", s.get("k", ""), s.get("c", ""), s.get("part", ""))
        # chapters
        for s in SEG:
            if s["kind"] == "card":
                print("CHAPTER", s["part"], f"{int(s['t'] // 60)}:{int(s['t'] % 60):02d}")
    elif what == "audio":
        render_audio(shots, OUT + "mix_raw.wav")
    elif what == "video":
        with open(OUT + "video.log", "w") as lg:
            E.render_video(shots, TOTAL, OUT + "video.mp4", log=lg)
    elif what == "frames":
        # midpoint frame of every shot, tiled into review sheets
        shots = sorted(shots, key=lambda s: s.t0)
        ends = [s.t0 for s in shots[1:]] + [TOTAL]
        imgs = []
        for sh, e in zip(shots, ends):
            dur = e - sh.t0
            tm = dur * 0.6
            if isinstance(sh, Footage) and sh.still is None:
                sh.frames = E.read_frames(sh.src, sh.ss + tm, 1)
                img = sh.render(tm, dur, 0)
                sh.frames = None
            else:
                img = sh.render(tm, dur, int(tm * FPS))
            im = img.resize((384, 216))
            ImageDraw.Draw(im).text((4, 2), f"{int(sh.t0 // 60)}:{sh.t0 % 60:05.2f}", fill=(255, 255, 0))
            imgs.append(im)
        per = 40
        for p in range(0, len(imgs), per):
            sheet = Image.new("RGB", (384 * 8, 216 * 5))
            for i, im in enumerate(imgs[p:p + per]):
                sheet.paste(im, ((i % 8) * 384, (i // 8) * 216))
            sheet.save(OUT + f"review_{p // per:02d}.jpg", quality=80)
        print("sheets", (len(imgs) + per - 1) // per)
