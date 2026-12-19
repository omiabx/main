"""Graphics for the full video that the style test didn't need.

Every function returns (n_frames, frame(k)) like the shots in sinlib.
Nothing here is stock or AI: cards, diagrams and boards are drawn in PIL,
stills come from the episodes, the record screenshot or the artist's portfolio.
"""
import math, os
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageChops
from sinlib import *

INK = (34, 32, 34, 255)
RED = (200, 38, 38, 255)
GREY = (110, 108, 112, 255)
ART = os.path.join(G, 'media', 'concept_art')


def _n(dur): return int(round(dur * FPS))


def still(name, t, crop169=True):
    im = read_frames(name, t, 0.1)[0]
    if crop169:
        fw, fh = im.size; ch = fw * 9 / 16
        if ch < fh:
            im = im.crop((0, int((fh - ch) / 2), fw, int((fh - ch) / 2 + ch)))
    return im


def source_line(bg, text):
    ImageDraw.Draw(bg).text((40, H - 66), text, font=COURIER(30), fill=(225, 225, 220, 255))


def pop_in(t, t0, dur=0.18, amp=0.35):
    """Scale factor for a stamp-like arrival."""
    if t < t0: return None
    return 1.0 + amp * (1 - ease((t - t0) / dur))


# ---------------------------------------------------------------- search window
def search_shot(dur, header, query, t_query, results=None, t_result=None, counter=None, big=None):
    """A plain search window: header bar, typed query, optional ticking counter, result line(s).

    counter = (t0, t1, N, label); results = list of strings; big = big red result text."""
    n = _n(dur)
    cw, chh = 1440, 760
    def frame(k):
        t = k / FPS
        card = Image.new('RGBA', (cw, chh), (250, 250, 247, 255))
        d = ImageDraw.Draw(card)
        d.rectangle((0, 0, cw, 86), fill=(36, 44, 66, 255))
        for i, c in enumerate(((232, 92, 80), (240, 190, 70), (110, 190, 100))):
            d.ellipse((26 + i * 36, 30, 50 + i * 36, 54), fill=c + (255,))
        d.text((150, 22), header, font=COURIER(36), fill=(236, 236, 240, 255))
        d.rounded_rectangle((60, 130, cw - 60, 220), radius=14, outline=(150, 150, 160, 255), width=4, fill=(255, 255, 255, 255))
        d.ellipse((86, 152, 124, 190), outline=GREY, width=5); d.line((118, 186, 134, 204), fill=GREY, width=6)
        if query:
            shown = query[:int(len(query) * ease((t - t_query) / max(0.2, 0.045 * len(query))) + 0.5)] if t >= t_query else ''
            d.text((160, 146), shown, font=COURIER(50), fill=INK)
            if t >= t_query and int(t * 2.4) % 2 == 0 and len(shown) < len(query) + 1:
                x = 160 + COURIER(50).getlength(shown) + 4
                d.line((x, 152, x, 202), fill=INK, width=3)
        if counter:
            t0, t1, N, label = counter
            v = int(round(N * ease((t - t0) / (t1 - t0)))) if t >= t0 else 0
            s = f'{v:,}'
            f = ANTON(230); tw = f.getlength(s)
            d.text(((cw - tw) / 2, 250), s, font=f, fill=INK if v < N else RED)
            f2 = COURIER(44); lw = f2.getlength(label)
            d.text(((cw - lw) / 2, 560), label, font=f2, fill=GREY)
        if t_result is not None and t >= t_result:
            p = ease((t - t_result) / 0.2)
            if big:
                f = ANTON(150); tw = f.getlength(big)
                d.text(((cw - tw) / 2, 262), big, font=f, fill=(RED[0], RED[1], RED[2], int(255 * p)))
            for i, r in enumerate(results or []):
                d.text((110, 470 + i * 72), r, font=COURIER(46), fill=(INK[0], INK[1], INK[2], int(255 * p)))
        bg = NAVY.copy().convert('RGBA')
        place(bg, shadowed(card), W / 2, H / 2 - 10, 1.0 + 0.025 * t / dur)
        return bg
    return n, frame


# ---------------------------------------------------------------- note / fact cards
def note_shot(dur, title, lines, times, source=None, stamp=None, t_stamp=None, tint=None, size=62, angle=-1.2):
    """Index card whose lines appear at the given times (seconds into the shot)."""
    n = _n(dur)
    st = stamp_img(stamp, 110) if stamp else None
    hgt = 210 + 92 * len(lines) + 40
    base = NAVY if tint == 'dark' else PARCH
    def frame(k):
        t = k / FPS
        card = index_card(1380, max(560, hgt), title)
        d = ImageDraw.Draw(card)
        for i, (ln, tt) in enumerate(zip(lines, times)):
            if t >= tt:
                p = ease((t - tt) / 0.18)
                col = ln[1] if isinstance(ln, tuple) else INK
                txt = ln[0] if isinstance(ln, tuple) else ln
                d.text((70 + (1 - p) * 40, 170 + 92 * i), txt, font=ELITE(size), fill=col[:3] + (int(255 * p),))
        bg = base.copy().convert('RGBA')
        place(bg, shadowed(card), W / 2, H / 2 - 10, 1.0 + 0.02 * t / dur, angle)
        if st is not None:
            s = pop_in(t, t_stamp, 0.1, 0.55)
            if s: place(bg, st, W / 2 + 380, H / 2 + 230, 0.95 * s, 8)
        if source: source_line(bg, source)
        return bg
    return n, frame


def clipping_shot(dur, t_under):
    """Obituary-style clipping for Hillenburg. A paraphrase card with its sources, not a quote."""
    n = _n(dur)
    paper = noise_tex((238, 232, 214), 8, 11).crop((0, 0, 1300, 700)).convert('RGBA')
    d = ImageDraw.Draw(paper)
    d.text((60, 40), 'OBITUARY  ·  NOVEMBER 2018', font=COURIER(34), fill=GREY)
    d.line((60, 96, 1240, 96), fill=INK, width=3)
    d.text((60, 120), 'STEPHEN HILLENBURG', font=ANTON(120), fill=INK)
    d.text((60, 280), 'Creator of SpongeBob SquarePants, 1961–2018', font=ELITE(48), fill=INK)
    body = ['Before animation, he taught', 'marine biology at the Orange County', 'Marine Institute.']
    for i, ln in enumerate(body):
        d.text((60, 380 + i * 74), ln, font=ELITE(56), fill=INK)
    paper = paper.rotate(0)
    def frame(k):
        t = k / FPS
        card = paper.copy()
        dd = ImageDraw.Draw(card)
        if t >= t_under:
            p = ease((t - t_under) / 0.3)
            x0 = 60 + ELITE(56).getlength('Before animation, he taught')
            # underline "marine biology" (start of line 2)
            x1 = 60 + ELITE(56).getlength('marine biology') * p
            for o in range(5):
                dd.line((60, 520 + o, x1, 518 + o), fill=RED, width=2)
        bg = PARCH.copy().convert('RGBA')
        place(bg, shadowed(card), W / 2, H / 2 - 10, 1.0 + 0.025 * t / dur, 1.5)
        source_line(bg, 'SOURCES: NPR · THE HOLLYWOOD REPORTER (2018)')
        return bg
    return n, frame


# ---------------------------------------------------------------- snail eye diagram
def _snail(d, x, y, s, eyes):
    """Line drawing of a snail facing right; eyes='tip' (land) or 'base' (many sea snails)."""
    ink = (40, 38, 40, 255)
    # foot / body
    d.rounded_rectangle((x - 230 * s, y + 40 * s, x + 260 * s, y + 110 * s), radius=int(36 * s), fill=(214, 196, 160, 255), outline=ink, width=max(3, int(5 * s)))
    # head
    d.ellipse((x + 170 * s, y - 20 * s, x + 300 * s, y + 100 * s), fill=(214, 196, 160, 255), outline=ink, width=max(3, int(5 * s)))
    # shell: spiral of shrinking circles
    cx, cy, r = x - 60 * s, y - 40 * s, 150 * s
    d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=(196, 120, 96, 255), outline=ink, width=max(3, int(6 * s)))
    pts = []
    for a in np.linspace(0, 6 * math.pi, 220):
        rr = r * (1 - a / (6.6 * math.pi))
        pts.append((cx + rr * math.cos(a), cy + rr * math.sin(a)))
    d.line(pts, fill=ink, width=max(3, int(5 * s)))
    eyes_at = []
    if eyes == 'tip':
        for dx, ln in ((20, 190), (80, 170)):
            bx, by = x + (200 + dx) * s, y - 5 * s
            tx, ty = bx + 70 * s + dx * 0.2 * s, by - ln * s
            d.line((bx, by, tx, ty), fill=ink, width=max(4, int(9 * s)))
            d.ellipse((tx - 16 * s, ty - 16 * s, tx + 16 * s, ty + 16 * s), fill=(20, 20, 22, 255))
            eyes_at.append((tx, ty))
    else:
        for dx in (20, 80):
            bx, by = x + (200 + dx) * s, y - 5 * s
            tx, ty = bx + 90 * s, by - 130 * s
            d.line((bx, by, tx, ty), fill=ink, width=max(4, int(8 * s)))
            ex, ey = bx + 14 * s, by - 18 * s
            d.ellipse((ex - 14 * s, ey - 14 * s, ex + 14 * s, ey + 14 * s), fill=(20, 20, 22, 255))
            eyes_at.append((ex, ey))
    return eyes_at


def eye_diagram_shot(dur, t_sea):
    n = _n(dur)
    def panel(eyes, title, caption):
        p = Image.new('RGBA', (820, 700), (252, 251, 246, 255))
        d = ImageDraw.Draw(p)
        d.text((40, 30), title, font=ANTON(70), fill=INK)
        ey = _snail(d, 330, 400, 1.15, eyes)
        for ex, eyy in ey:
            d.ellipse((ex - 40, eyy - 40, ex + 40, eyy + 40), outline=RED, width=7)
        d.text((40, 610), caption, font=COURIER(40), fill=RED)
        return shadowed(p)
    left = panel('tip', 'LAND SNAILS', 'EYES AT THE TIPS')
    right = panel('base', 'MANY SEA SNAILS', 'EYES AT THE BASE')
    def frame(k):
        t = k / FPS
        bg = PARCH.copy().convert('RGBA')
        zl = 1.0 + 0.02 * t / dur
        if t < t_sea:
            place(bg, left, W / 2, H / 2 - 20, zl * (1.04 - 0.04 * ease(t / 0.25)), -1)
        else:
            p = ease((t - t_sea) / 0.3)
            place(bg, left, W / 2 - 470 * p, H / 2 - 20, zl * (1 - 0.1 * p), -1)
            place(bg, right, W / 2 + 470 + (1 - p) * 900, H / 2 - 20, zl * 0.9, 1)
        source_line(bg, 'SOURCE: NATURAL HISTORY MUSEUM, LONDON')
        return bg
    return n, frame


# ---------------------------------------------------------------- end screen / ranking / fight
def fake_end_shot(dur, thumbs):
    n = _n(dur)
    tiles = [shadowed(Image.fromarray(np.array(th.resize((640, 360), Image.LANCZOS))).convert('RGBA')) for th in thumbs]
    def frame(k):
        t = k / FPS
        bg = Image.new('RGBA', (W, H), (12, 12, 16, 255))
        bg.alpha_composite(NAVY.convert('RGBA').point(lambda v: v // 2))
        d = ImageDraw.Draw(bg)
        p = ease(t / 0.35)
        f = ANTON(150); s = 'THANKS FOR WATCHING'; tw = f.getlength(s)
        d.text(((W - tw) / 2, 110 - (1 - p) * 60), s, font=f, fill=(245, 245, 240, int(255 * p)))
        for i, tl in enumerate(tiles):
            place(bg, tl, W / 2 - 380 + i * 760, 640 + (1 - p) * 80)
        d.ellipse((W / 2 - 80, 560, W / 2 + 80, 720), fill=(200, 38, 38, int(255 * p)))
        f2 = COURIER(30); lab = 'SUBSCRIBE'; d.text((W / 2 - f2.getlength(lab) / 2, 732), lab, font=f2, fill=(240, 240, 240, int(255 * p)))
        return bg
    return n, frame


def ranking_shot(dur, t1, t2):
    n = _n(dur)
    def frame(k):
        t = k / FPS
        card = index_card(1300, 700, 'OFFICIAL RANKING (FROM WHAT\'S ON SCREEN)')
        d = ImageDraw.Draw(card)
        d.text((70, 150), 'SMARTEST IN BIKINI BOTTOM', font=ANTON(96), fill=INK)
        for i, (txt, tt) in enumerate((('1.  GARY', t1), ('2.  SANDY', t2))):
            s = pop_in(t, tt, 0.12, 0.4)
            if s:
                f = MARKER(int(120 * s))
                d.text((90, 330 + i * 170), txt, font=f, fill=RED if i == 0 else INK)
        bg = PARCH.copy().convert('RGBA')
        place(bg, shadowed(card), W / 2, H / 2 - 10, 1.0 + 0.02 * t / dur, -1.5)
        return bg
    return n, frame


def fight_shot(dur):
    n = _n(dur)
    def frame(k):
        t = k / FPS
        bg = NAVY.copy().convert('RGBA')
        d = ImageDraw.Draw(bg)
        sh = (1 - ease(t / 0.25)) * 18
        ox, oy = math.sin(t * 90) * sh, math.cos(t * 70) * sh
        f = ANTON(300); s = 'FIGHT ME'; tw = f.getlength(s)
        d.text(((W - tw) / 2 + ox + 8, 250 + oy + 10), s, font=f, fill=(0, 0, 0, 160))
        d.text(((W - tw) / 2 + ox, 250 + oy), s, font=f, fill=(222, 44, 44, 255))
        f2 = MARKER(96); s2 = 'in the comments'; d.text(((W - f2.getlength(s2)) / 2, 640), s2, font=f2, fill=(245, 240, 230, 255))
        return bg
    return n, frame


# ---------------------------------------------------------------- red-string board
def string_board_shot(dur, items, times):
    """items = [(still_image, label)]; each pinned card appears at its time, string after all three."""
    n = _n(dur)
    cards = []
    for im, lab in items:
        c = Image.new('RGBA', (520, 470), (252, 251, 246, 255))
        c.paste(im.resize((460, 259), Image.LANCZOS), (30, 30))
        d = ImageDraw.Draw(c)
        f = ANTON(92); d.text(((520 - f.getlength(lab)) / 2, 310), lab, font=f, fill=INK)
        cards.append(shadowed(c))
    pos = [(400, 430, -4), (W / 2, 600, 2), (W - 400, 430, -2)]
    def frame(k):
        t = k / FPS
        bg = noise_tex if False else None
        bg = BOARD.copy()
        d = ImageDraw.Draw(bg)
        for i, ((x, y, a), tt) in enumerate(zip(pos, times)):
            s = pop_in(t, tt, 0.14, 0.25)
            if s: place(bg, cards[i], x, y, 0.95 * s, a)
        pins = [(x, y - 215) for x, y, a in pos]
        if t >= times[-1] + 0.35:
            p = ease((t - times[-1] - 0.35) / 0.5)
            for (x0, y0), (x1, y1) in zip(pins, pins[1:]):
                xm = x0 + (x1 - x0) * p; ym = y0 + (y1 - y0) * p + 40 * math.sin(math.pi * p)
                pts = [(x0 + (xm - x0) * u, y0 + (ym - y0) * u + 30 * math.sin(math.pi * u)) for u in np.linspace(0, 1, 30)]
                d.line(pts, fill=(196, 28, 28, 255), width=7)
        for i, ((x, y), tt) in enumerate(zip(pins, times)):
            if t >= tt:
                d.ellipse((x - 16, y - 16, x + 16, y + 16), fill=(210, 40, 40, 255), outline=(90, 10, 10, 255), width=3)
        return bg
    return n, frame

BOARD = noise_tex((150, 112, 76), 14, 21).convert('RGBA')


# ---------------------------------------------------------------- record + quote
def record_pan_shot(dur, box, hls=(), label='U.S. COPYRIGHT OFFICE  ·  PRE000011276', z=(1.0, 1.04)):
    """Zoom into a region of the Copyright Office record; hls = [(box, t)] marker highlights."""
    n = _n(dur)
    x0, y0, x1, y1 = box
    bw = x1 - x0; bh = bw * 9 / 16
    cy = (y0 + y1) / 2
    base = RECORD.copy()
    white = Image.new('RGBA', base.size, (255, 255, 255, 255))
    def frame(k):
        t = k / FPS
        ov = Image.new('RGBA', base.size, (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
        for (a, b, c, e), th in hls:
            if t >= th:
                p = ease((t - th) / 0.3)
                d.rectangle((a, b, a + (c - a) * p, e), fill=(255, 226, 60, 255))
        page = ImageChops.multiply(base, Image.alpha_composite(white, ov).convert('RGB')) if hls else base
        zz = z[0] + (z[1] - z[0]) * t / dur
        cw, ch = bw / zz, bh / zz
        xx = x0 + (bw - cw) / 2; yy = cy - ch / 2
        xx = min(max(0, xx), base.width - cw); yy = min(max(0, yy), base.height - ch)
        im = page.resize((W, H), Image.BICUBIC, box=(xx, yy, xx + cw, yy + ch)).convert('RGBA')
        b = bug(label); im.alpha_composite(b, (32, H - 32 - b.height))
        return im
    return n, frame


def quote_shot(dur, words, t_words, header='DESCRIPTION OF WORK  ·  PRE000011276'):
    """The record's description, set large, each word lighting up as the voiceover reads it."""
    n = _n(dur)
    f = ELITE(60); lh = 84; maxw = 1560
    lines, cur, x = [], [], 0
    for i, w in enumerate(words):
        wl = f.getlength(w + ' ')
        if x + wl > maxw and cur:
            lines.append(cur); cur, x = [], 0
        cur.append((i, w, x)); x += wl
    lines.append(cur)
    ch = 170 + lh * len(lines) + 70
    def frame(k):
        t = k / FPS
        card = Image.new('RGBA', (1700, ch), (252, 252, 250, 255))
        d = ImageDraw.Draw(card)
        d.text((70, 50), header, font=COURIER(36), fill=GREY)
        d.line((70, 108, 1630, 108), fill=(200, 200, 205, 255), width=2)
        for li, ln in enumerate(lines):
            y = 150 + li * lh
            for i, w, xx in ln:
                on = t >= t_words[i]
                if on:
                    p = ease((t - t_words[i]) / 0.12)
                    d.rectangle((70 + xx - 4, y + 6, 70 + xx + f.getlength(w) * p + 4, y + 70), fill=(255, 226, 60, 255))
                d.text((70 + xx, y), w, font=f, fill=INK if on else (150, 150, 155, 255))
        bg = NAVY.copy().convert('RGBA')
        place(bg, shadowed(card), W / 2, H / 2 - 10, 1.0 + 0.02 * t / dur)
        source_line(bg, 'U.S. COPYRIGHT OFFICE  ·  PUBLIC RECORDS SYSTEM')
        return bg
    return n, frame


# ---------------------------------------------------------------- stills (concept art)
def art(name):
    return Image.open(os.path.join(ART, name)).convert('RGB')


def still_shot(img, dur, label, box=None, z=(1.0, 1.08), anchor=(0.5, 0.5), stamp=None, t_stamp=None,
               circle=None, t_circle=None, framed=True):
    """Ken Burns move on a still. framed=True shows it as a mounted print on navy with a source label."""
    n = _n(dur)
    if box: img = img.crop(box)
    st = stamp_img(stamp, 150) if stamp else None
    iw, ih = img.size
    def frame(k):
        t = k / FPS
        zz = z[0] + (z[1] - z[0]) * ease(k / max(1, n - 1))
        if framed:
            bg = NAVY.copy().convert('RGBA')
            maxw, maxh = W * 0.9, H * 0.8
            sc = min(maxw / iw, maxh / ih)
            tw, th = int(iw * sc), int(ih * sc)
            cw, chh = iw / zz, ih / zz
            cx = (iw - cw) * anchor[0]; cy = (ih - chh) * anchor[1]
            pic = img.resize((tw, th), Image.BICUBIC, box=(cx, cy, cx + cw, cy + chh))
            card = Image.new('RGBA', (tw + 24, th + 24), (240, 238, 232, 255)); card.paste(pic, (12, 12))
            place(bg, shadowed(card), W / 2, H / 2 - 20)
            ox, oy, s = W / 2 - tw / 2, H / 2 - 20 - th / 2, sc * zz
            mapxy = lambda x, y: (ox + (x - cx) * tw / cw, oy + (y - cy) * th / chh)
        else:
            aw = iw; ah = iw * 9 / 16
            if ah > ih: ah = ih; aw = ih * 16 / 9
            cw, chh = aw / zz, ah / zz
            cx = (iw - cw) * anchor[0]; cy = (ih - chh) * anchor[1]
            bg = img.resize((W, H), Image.BICUBIC, box=(cx, cy, cx + cw, cy + chh)).convert('RGBA')
            mapxy = lambda x, y: ((x - cx) * W / cw, (y - cy) * H / chh)
        if circle and t >= t_circle:
            p = ease((t - t_circle) / 0.3)
            (ax, ay), (bx, by) = mapxy(circle[0], circle[1]), mapxy(circle[2], circle[3])
            ccx, ccy, rx, ry = (ax + bx) / 2, (ay + by) / 2, (bx - ax) / 2, (by - ay) / 2
            pts = [(ccx + rx * math.cos(a) * (1 + 0.03 * math.sin(3 * a)), ccy + ry * math.sin(a))
                   for a in np.linspace(-2.2, -2.2 + 2 * math.pi * 1.08 * p, 90)]
            if len(pts) > 1:
                dd = ImageDraw.Draw(bg)
                dd.line([(x + 3, y + 3) for x, y in pts], fill=(0, 0, 0, 90), width=14, joint='curve')
                dd.line(pts, fill=(232, 28, 28, 255), width=12, joint='curve')
        if st is not None:
            s = pop_in(t, t_stamp, 0.1, 0.6)
            if s: place(bg, st, W / 2, H / 2, s, -9)
        b = bug(label); bg.alpha_composite(b, (32, H - 32 - b.height))
        return bg
    return n, frame


def sfx_ding():
    n = int(0.9 * SR); t = np.arange(n) / SR
    y = sum(a * np.sin(2 * np.pi * 1318.5 * r * t) * np.exp(-t / dcy)
            for r, a, dcy in ((1, 1.0, 0.35), (2.76, 0.35, 0.12), (5.4, 0.15, 0.05)))
    return y * np.minimum(1, t / 0.002)
