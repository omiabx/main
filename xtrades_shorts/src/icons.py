"""Reusable hand-drawn props."""
from engine import *

def ellipse_pts(cx, cy, rx, ry, n=28, a0=0, a1=360):
    return [(cx + rx * math.cos(math.radians(a0 + (a1 - a0) * i / n)), cy + ry * math.sin(math.radians(a0 + (a1 - a0) * i / n))) for i in range(n + 1)]

def bull(c, x, y, t, s=1.0, rot=0.0, alpha=1.0, seed=300):
    c.save(); c.translate(x, y); c.rotate(rot); c.scale(s, s)
    # horns (outlined)
    for sx in (-1, 1):
        pts = [(sx * 52, -52), (sx * 105, -58), (sx * 138, -88), (sx * 145, -132)]
        ink_line(c, pts, t, INK, 22, 1, seed + 1 + sx, 1.2, alpha)
        ink_line(c, pts, t, PAPER, 11, 1, seed + 1 + sx, 1.2, alpha)
    # ears
    for sx in (-1, 1):
        ink_poly(c, [(sx * 62, -30), (sx * 112, -18), (sx * 66, 2)], t, LGREEN, INK, 5, seed + 4 + sx, 1.0, alpha)
    face = [(-62, -72), (62, -72), (74, -20), (48, 58), (30, 92), (-30, 92), (-48, 58), (-74, -20)]
    ink_poly(c, face, t, LGREEN, INK, 6, seed + 7, 1.6, alpha)
    ink_poly(c, ellipse_pts(0, 70, 50, 30)[:-1], t, skia.Color(206, 232, 200), INK, 5, seed + 8, 1.0, alpha)
    for sx in (-1, 1):
        c.drawCircle(sx * 18, 70, 7, fill_paint(INK, alpha))
        c.drawCircle(sx * 28, -12, 8, fill_paint(INK, alpha))
    # brow lines (determined look)
    for sx in (-1, 1):
        ink_line(c, [(sx * 14, -30), (sx * 42, -38)], t, INK, 5, 1, seed + 12 + sx, 0.8, alpha)
    c.restore()

def bear(c, x, y, t, s=1.0, rot=0.0, alpha=1.0, seed=400):
    c.save(); c.translate(x, y); c.rotate(rot); c.scale(s, s)
    for sx in (-1, 1):
        ink_circle(c, sx * 60, -62, 28, t, LRED, INK, 5, seed + sx, alpha)
        ink_circle(c, sx * 60, -62, 12, t, skia.Color(250, 214, 208), None, 0, seed + 3 + sx, alpha)
    ink_circle(c, 0, 0, 82, t, LRED, INK, 6, seed + 6, alpha, amp=2.2)
    ink_poly(c, ellipse_pts(0, 32, 40, 30)[:-1], t, skia.Color(250, 220, 212), INK, 5, seed + 7, 1.0, alpha)
    c.drawOval(skia.Rect.MakeXYWH(-14, 14, 28, 18), fill_paint(INK, alpha))
    for sx in (-1, 1):
        c.drawCircle(sx * 30, -16, 8, fill_paint(INK, alpha))
        ink_line(c, [(sx * 16, -38), (sx * 44, -30)], t, INK, 5, 1, seed + 9 + sx, 0.8, alpha)
    c.restore()

def claw_marks(c, x, y, t, frac, col=RED, s=1.0, seed=450):
    for i in range(3):
        f = clamp(frac * 1.6 - i * 0.3)
        if f <= 0: continue
        x0 = x + (i - 1) * 46 * s
        ink_line(c, [(x0 - 40 * s, y - 120 * s), (x0 + 30 * s, y + 120 * s)], t, col, 13 * s, f, seed + i, 2.5)

def calendar(c, cx, cy, t, t0, month, year, s=1.0, seed=500, out_t=None):
    sc = pop(t, t0, 0.32) * s
    a = 1.0 if out_t is None else 1 - prog(t, out_t, 0.2)
    if sc <= 0 or a <= 0: return
    c.save(); c.translate(cx, cy); c.rotate(-3); c.scale(sc, sc)
    ink_rect(c, -120, -110, 240, 230, t, PAPER, INK, 6, seed, 10, a)
    ink_rect(c, -120, -110, 240, 66, t, RED, INK, 6, seed + 1, 0, a)
    for sx in (-1, 1):
        ink_rect(c, sx * 60 - 7, -135, 14, 46, t, INK, INK, 2, seed + 2 + sx, 0, a)
    draw_text(c, month, 0, -77, 44, 'interblack', PAPER, alpha=a)
    draw_text(c, year, 0, 42, 110, 'anton', INK, alpha=a)
    c.restore()

def ticket(c, cx, cy, t, t0, top, bottom=None, s=1.0, col=INK, fill=PAPER, rot=-3, seed=600, out_t=None, flipx=1.0, stamp=None, stamp_t=99, stamp_col=GREEN, grey=0.0):
    """option ticket: perforated card with big label and smaller line."""
    sc = pop(t, t0, 0.3) * s
    a = 1.0 if out_t is None else 1 - prog(t, out_t, 0.2)
    if sc <= 0 or a <= 0: return
    c.save(); c.translate(cx, cy); c.rotate(rot); c.scale(sc * flipx, sc)
    w, h = 330, 200
    f = fill if grey <= 0 else skia.Color(int(lerp(skia.ColorGetR(fill), 205, grey)), int(lerp(skia.ColorGetG(fill), 202, grey)), int(lerp(skia.ColorGetB(fill), 196, grey)))
    ink_rect(c, -w / 2, -h / 2, w, h, t, f, INK, 6, seed, 11, a)
    dashed(c, -w / 2 + 80, -h / 2 + 12, -w / 2 + 80, h / 2 - 12, INK, 4, 10, 8, a)
    ink_circle(c, -w / 2 + 40, 0, 18, t, None, INK, 4, seed + 1, a)
    if abs(flipx) > 0.15:
        tc = col if grey <= 0 else GREY
        draw_text(c, top, 40, -30 if bottom else 0, 74, 'anton', tc, alpha=a)
        if bottom:
            draw_text(c, bottom, 40, 50, 52, 'anton', INK if grey <= 0 else GREY, alpha=a)
    if stamp and t >= stamp_t:
        ss = 1 + 1.2 * (1 - eo(prog(t, stamp_t, 0.18)))
        sa = prog(t, stamp_t, 0.1) * a
        c.save(); c.translate(150, -105); c.rotate(-12); c.scale(ss * 0.62, ss * 0.62)
        fnt = font('anton', 84)
        ww = fnt.measureText(stamp)
        p = stroke_paint(stamp_col, 8, sa * 0.95)
        c.drawRoundRect(skia.Rect.MakeXYWH(-ww / 2 - 22, -58, ww + 44, 116), 14, 14, p)
        draw_text(c, stamp, 0, 0, 84, 'anton', stamp_col, alpha=sa * 0.95)
        c.restore()
    c.restore()

def apple_icon(c, cx, cy, t, s=1.0, alpha=1.0, seed=700):
    c.save(); c.translate(cx, cy); c.scale(s, s)
    pts = []
    for i in range(40):
        a = 2 * math.pi * i / 40
        r = 60 * (1 - 0.18 * max(0, math.cos(a + math.pi / 2)) ** 6)
        x = 66 * math.cos(a); y = 60 * math.sin(a) * (1.05 if math.sin(a) > 0 else 1)
        if abs(x) < 16 and y < 0: y += 12 * (1 - abs(x) / 16)
        pts.append((x, y))
    ink_poly(c, pts, t, RED, INK, 5, seed, 1.4, alpha)
    ink_line(c, [(0, -48), (6, -80)], t, INK, 7, 1, seed + 1, 1, alpha)
    ink_poly(c, ellipse_pts(30, -78, 24, 11, 16)[:-1], t, GREEN, INK, 4, seed + 2, 0.8, alpha)
    c.restore()

def hourglass(c, cx, cy, t, frac, s=1.0, seed=800, alpha=1.0):
    c.save(); c.translate(cx, cy); c.scale(s, s)
    ink_rect(c, -90, -150, 180, 22, t, TAN, INK, 5, seed, 0, alpha)
    ink_rect(c, -90, 128, 180, 22, t, TAN, INK, 5, seed + 1, 0, alpha)
    top = [(-70, -128), (70, -128), (8, -6), (-8, -6)]
    bot = [(-8, 6), (8, 6), (70, 128), (-70, 128)]
    # sand
    st = 1 - frac
    if st > 0.02:
        yy = -6 - 110 * st
        wx = 8 + 62 * st
        ink_poly(c, [(-wx, yy), (wx, yy), (8, -6), (-8, -6)], t, GOLD, None, 0, seed + 2, 0.5, alpha)
    if frac > 0.02:
        hh = 120 * math.sqrt(frac)
        ww = 70 * (hh / 122)
        ink_poly(c, [(-70 + (70 - ww) * 0.0, 128), (70, 128), (ww * 0.5, 128 - hh), (-ww * 0.5, 128 - hh)], t, GOLD, None, 0, seed + 3, 0.5, alpha)
        if frac < 0.98:
            dashed(c, 0, -6, 0, 128 - hh, GOLD, 4, 8, 6, alpha)
    ink_poly(c, top, t, None, INK, 6, seed + 4, 1.0, alpha)
    ink_poly(c, bot, t, None, INK, 6, seed + 5, 1.0, alpha)
    c.restore()

def ice_cube(c, cx, base_y, t, melt, s=1.0, seed=900, label='$3'):
    """melt 0..1; cube shrinks, puddle grows."""
    c.save(); c.translate(cx, base_y); c.scale(s, s)
    pw = 120 + 230 * melt
    ink_poly(c, ellipse_pts(0, 0, pw, 22 + 18 * melt, 30)[:-1], t, skia.Color(170, 214, 240), INK, 4, seed, 1.0)
    k = (1 - melt) ** 0.8
    if k > 0.03:
        sz = 230 * k
        d = 50 * k
        x0, y0 = -sz / 2, -sz - 8
        front = rect_pts(x0, y0, sz, sz)
        ink_poly(c, [(x0, y0), (x0 + d, y0 - d), (x0 + sz + d, y0 - d), (x0 + sz, y0)], t, skia.Color(222, 242, 252), INK, 5, seed + 1, 1.2)
        ink_poly(c, [(x0 + sz, y0), (x0 + sz + d, y0 - d), (x0 + sz + d, y0 + sz - d), (x0 + sz, y0 + sz)], t, skia.Color(160, 205, 232), INK, 5, seed + 2, 1.2)
        ink_poly(c, front, t, skia.Color(196, 230, 248), INK, 6, seed + 3, 1.4)
        ink_line(c, [(x0 + sz * 0.18, y0 + sz * 0.2), (x0 + sz * 0.18, y0 + sz * 0.45)], t, PAPER, 9, 1, seed + 4, 0.8)
        if label:
            draw_text(c, label, 0, y0 + sz / 2, 120 * k, 'anton', BLUE)
        # drips
        for i, dx in enumerate((-0.3, 0.15, 0.38)):
            ph = (t * 1.3 + i * 0.37) % 1
            if melt > 0.05:
                c.drawCircle(x0 + sz * (0.5 + dx), y0 + sz + 6 + ph * 20, 6, fill_paint(skia.Color(120, 180, 225), 1 - ph))
    c.restore()

def magnifier(c, cx, cy, t, s=1.0, seed=950):
    c.save(); c.translate(cx, cy); c.scale(s, s)
    ink_line(c, [(60, 60), (140, 140)], t, INK, 26, 1, seed, 1.0)
    ink_circle(c, 0, 0, 86, t, skia.Color(230, 244, 250, 120) if False else None, INK, 10, seed + 1)
    c.drawCircle(0, 0, 80, fill_paint(skia.Color(200, 228, 245), 0.35))
    c.restore()

def share_doc(c, cx, cy, t, s=1.0, seed=980, text='XYZ'):
    c.save(); c.translate(cx, cy); c.rotate(-4); c.scale(s, s)
    ink_rect(c, -70, -90, 140, 180, t, PAPER, INK, 5, seed, 7)
    draw_text(c, text, 0, -40, 44, 'anton', INK)
    for i in range(3):
        ink_line(c, [(-45, 10 + i * 24), (45, 10 + i * 24)], t, GREY, 4, 1, seed + 1 + i, 1)
    c.restore()

def bracket_v(c, x, y0, y1, t, frac=1.0, col=INK, w=6, seed=990, side=1):
    """vertical bracket at x from y0 to y1, ticks pointing toward -side."""
    pts = [(x - side * 22, y0), (x, y0), (x, y1), (x - side * 22, y1)]
    ink_line(c, pts, t, col, w, frac, seed, 1.0)

def bar(c, x, y_base, w, h, t, fill, seed=1000, alpha=1.0, shadow=0):
    if h <= 1: return
    ink_rect(c, x, y_base - h, w, h, t, fill, INK, 5, seed, shadow, alpha)
