"""Reusable hand-drawn props."""
from engine import *


class Chart:
    def __init__(self, x0=150, x1=940, y_top=720, y_bot=1330, p_lo=0.0, p_hi=1.0):
        self.x0, self.x1, self.yt, self.yb, self.lo, self.hi = x0, x1, y_top, y_bot, p_lo, p_hi

    def y(self, p):
        return self.yb - (p - self.lo) / (self.hi - self.lo) * (self.yb - self.yt)

    def x(self, f):
        return self.x0 + f * (self.x1 - self.x0)

    def path(self, pts):
        return [(self.x(f), self.y(p)) for f, p in pts]

    def axes(self, pen, frac=1.0):
        pen.axes(self.x0 - 30, self.yt - 40, self.x1 - self.x0 + 60, self.yb - self.yt + 80, frac)


def pop(p, t, t0, cx, cy, fn, dur=0.35):
    """scale-in wrapper: fn(p) draws centred at origin"""
    if t < t0:
        return
    k = ease_back(prog(t, t0, dur))
    p.c.save(); p.c.translate(cx, cy); p.c.scale(max(k, 0.001), max(k, 0.001)); fn(p); p.c.restore()


def building(p, cx, cy, w=360, h=300, color=WHITE):
    c = p.c
    # roof
    c.move_to(cx - w / 2 - 20, cy - h / 2); c.line_to(cx, cy - h / 2 - 110); c.line_to(cx + w / 2 + 20, cy - h / 2); c.close_path()
    p.fill(color); c.move_to(cx - w / 2 - 20, cy - h / 2); c.line_to(cx, cy - h / 2 - 110); c.line_to(cx + w / 2 + 20, cy - h / 2); c.close_path(); p.stroke(INK, 7)
    p.rrect(cx - w / 2, cy - h / 2, w, h, 4); p.fill(color); p.rrect(cx - w / 2, cy - h / 2, w, h, 4); p.stroke(INK, 7)
    n = 4
    for i in range(n):
        x = cx - w / 2 + (i + 0.5) * w / n
        c.move_to(x, cy - h / 2 + 25); c.line_to(x, cy + h / 2 - 10); p.stroke(INK, 14)
    c.move_to(cx - w / 2 - 25, cy + h / 2); c.line_to(cx + w / 2 + 25, cy + h / 2); p.stroke(INK, 9)


def calendar(p, cx, cy, num, label='DAYS', w=260, h=270, color=RED):
    c = p.c
    p.rrect(cx - w / 2 + 10, cy - h / 2 + 12, w, h, 16); p.fill((0, 0, 0), 0.22)
    p.rrect(cx - w / 2, cy - h / 2, w, h, 16); p.fill(WHITE)
    c.save(); p.rrect(cx - w / 2, cy - h / 2, w, h, 16); c.clip(); c.rectangle(cx - w / 2, cy - h / 2, w, 70); p.fill(color); c.restore()
    p.rrect(cx - w / 2, cy - h / 2, w, h, 16); p.stroke(INK, 7)
    for dx in (-60, 60):
        p.rrect(cx + dx - 9, cy - h / 2 - 22, 18, 44, 6); p.fill(INK)
    p.text(label, cx, cy - h / 2 + 36, 'Anton', 40, WHITE)
    p.text(str(num), cx, cy + 40, 'Anton', 140, INK)


def phone(p, cx, cy, caller='BROKER', ring=0.0):
    c = p.c
    c.save(); c.translate(cx, cy); c.rotate(math.radians(8 * math.sin(ring * 40) if ring else 0))
    p.rrect(-120, -220, 240, 440, 36); p.fill(NAVY); p.rrect(-120, -220, 240, 440, 36); p.stroke(INK, 7)
    p.rrect(-100, -180, 200, 340, 12); p.fill((0.85, 0.90, 0.95))
    c.arc(0, -70, 46, 0, 2 * math.pi); p.fill(GREY)
    p.text(caller, 0, 20, 'Anton', 46, INK)
    c.arc(-50, 110, 28, 0, 2 * math.pi); p.fill(RED); c.arc(50, 110, 28, 0, 2 * math.pi); p.fill(GREEN)
    c.restore()
    if ring:
        for i in range(3):
            r = 150 + i * 40 + 20 * math.sin(ring * 12)
            for s in (-1, 1):
                c.arc(cx, cy - 60, r, -math.pi / 2 + s * 0.9 - 0.25, -math.pi / 2 + s * 0.9 + 0.25)
                p.stroke(INK, 7, 0.8 - i * 0.2)


def bull(p, cx, cy, s=1.0, color=GREEN, horns_up=0.0):
    """simple bull head; horns_up 0..1 tilts horns upward"""
    c = p.c; c.save(); c.translate(cx, cy); c.scale(s, s)
    lift = -40 * horns_up
    for sd in (-1, 1):
        c.move_to(sd * 85, -60); c.curve_to(sd * 170, -70 + lift, sd * 200, -150 + lift * 2, sd * 150, -210 + lift * 2)
        p.stroke(INK, 26); c.move_to(sd * 85, -60); c.curve_to(sd * 170, -70 + lift, sd * 200, -150 + lift * 2, sd * 150, -210 + lift * 2); p.stroke(WHITE, 14)
        c.save(); c.translate(sd * 120, -20); c.rotate(sd * 0.5); c.scale(1.6, 0.8); c.arc(0, 0, 30, 0, 2 * math.pi); c.restore(); p.fill(color)
        c.save(); c.translate(sd * 120, -20); c.rotate(sd * 0.5); c.scale(1.6, 0.8); c.arc(0, 0, 30, 0, 2 * math.pi); c.restore(); p.stroke(INK, 6)
    c.move_to(-95, -80); c.curve_to(-120, 60, -70, 150, 0, 150); c.curve_to(70, 150, 120, 60, 95, -80); c.curve_to(40, -120, -40, -120, -95, -80); c.close_path()
    p.fill(color); c.move_to(-95, -80); c.curve_to(-120, 60, -70, 150, 0, 150); c.curve_to(70, 150, 120, 60, 95, -80); c.curve_to(40, -120, -40, -120, -95, -80); c.close_path(); p.stroke(INK, 8)
    c.save(); c.translate(0, 105); c.scale(1.4, 0.75); c.arc(0, 0, 50, 0, 2 * math.pi); c.restore(); p.fill((0.95, 0.80, 0.75))
    c.save(); c.translate(0, 105); c.scale(1.4, 0.75); c.arc(0, 0, 50, 0, 2 * math.pi); c.restore(); p.stroke(INK, 6)
    for sd in (-1, 1):
        c.arc(sd * 25, 105, 9, 0, 2 * math.pi); p.fill(INK)
        c.arc(sd * 45, -10, 12, 0, 2 * math.pi); p.fill(INK)
    c.arc(0, 150, 26, 0.2, math.pi - 0.2); p.stroke(YELLOW, 8)
    c.restore()


def bear(p, cx, cy, s=1.0, color=RED):
    c = p.c; c.save(); c.translate(cx, cy); c.scale(s, s)
    for sd in (-1, 1):
        c.arc(sd * 95, -95, 48, 0, 2 * math.pi); p.fill(color); c.arc(sd * 95, -95, 48, 0, 2 * math.pi); p.stroke(INK, 8)
        c.arc(sd * 95, -95, 22, 0, 2 * math.pi); p.fill((0.95, 0.80, 0.75))
    c.arc(0, 0, 135, 0, 2 * math.pi); p.fill(color); c.arc(0, 0, 135, 0, 2 * math.pi); p.stroke(INK, 8)
    c.save(); c.translate(0, 55); c.scale(1.25, 0.9); c.arc(0, 0, 55, 0, 2 * math.pi); c.restore(); p.fill((0.95, 0.80, 0.75))
    c.save(); c.translate(0, 55); c.scale(1.25, 0.9); c.arc(0, 0, 55, 0, 2 * math.pi); c.restore(); p.stroke(INK, 6)
    c.save(); c.translate(0, 35); c.scale(1.4, 1); c.arc(0, 0, 16, 0, 2 * math.pi); c.restore(); p.fill(INK)
    for sd in (-1, 1):
        c.arc(sd * 50, -25, 13, 0, 2 * math.pi); p.fill(INK)
    c.move_to(-20, 78); c.curve_to(-10, 90, 10, 90, 20, 78); p.stroke(INK, 6)
    c.restore()


def claws(p, cx, cy, frac, color=RED, length=260):
    for i, dx in enumerate((-60, 0, 60)):
        f = clamp(frac * 1.3 - i * 0.15)
        if f > 0:
            p.c.move_to(cx + dx - 40, cy - length / 2); p.c.line_to(cx + dx - 40 + 80 * f, cy - length / 2 + length * f)
            p.stroke(color, 18)


def hourglass(p, cx, cy, s=1.0, sand=0.5):
    c = p.c; c.save(); c.translate(cx, cy); c.scale(s, s)
    c.rectangle(-110, -170, 220, 26); p.fill(TAN); c.rectangle(-110, -170, 220, 26); p.stroke(INK, 6)
    c.rectangle(-110, 144, 220, 26); p.fill(TAN); c.rectangle(-110, 144, 220, 26); p.stroke(INK, 6)
    glass = [(-85, -144), (85, -144), (12, 0), (85, 144), (-85, 144), (-12, 0)]
    c.move_to(*glass[0]);
    for pt in glass[1:]: c.line_to(*pt)
    c.close_path(); p.fill((0.95, 0.97, 1.0))
    # sand top (shrinks) and bottom (grows)
    top = 1 - sand
    if top > 0.02:
        yy = -144 + (1 - top) * 130; half = 85 - (yy + 144) / 144 * 73
        c.move_to(-half, yy); c.line_to(half, yy); c.line_to(0, -4); c.close_path(); p.fill(YELLOW)
    if sand > 0.02:
        hh = 130 * sand
        c.move_to(-85, 144); c.line_to(85, 144); c.line_to(85 - hh * 0.3, 144 - hh); c.line_to(-85 + hh * 0.3, 144 - hh); c.close_path(); p.fill(YELLOW)
        c.move_to(0, 0); c.line_to(0, 144 - hh); p.stroke(YELLOW, 4)
    c.move_to(*glass[0]);
    for pt in glass[1:]: c.line_to(*pt)
    c.close_path(); p.stroke(INK, 7)
    c.restore()


def scale_balance(p, cx, cy, tilt, left_fn, right_fn):
    """balance scale; tilt in radians (+ = right side down)"""
    c = p.c
    c.move_to(cx, cy); c.line_to(cx, cy + 420); p.stroke(INK, 12)
    c.move_to(cx - 120, cy + 420); c.line_to(cx + 120, cy + 420); p.stroke(INK, 14)
    c.arc(cx, cy, 16, 0, 2 * math.pi); p.fill(INK)
    L = 330
    lx, ly = cx - L * math.cos(tilt), cy - L * math.sin(tilt)
    rx, ry = cx + L * math.cos(tilt), cy + L * math.sin(tilt)
    c.move_to(lx, ly); c.line_to(rx, ry); p.stroke(INK, 12)
    for (x, y, fn) in ((lx, ly, left_fn), (rx, ry, right_fn)):
        c.move_to(x, y); c.line_to(x - 90, y + 150); c.move_to(x, y); c.line_to(x + 90, y + 150); p.stroke(INK, 5)
        c.move_to(x - 120, y + 150); c.curve_to(x - 90, y + 200, x + 90, y + 200, x + 120, y + 150); c.close_path(); p.fill(WHITE)
        c.move_to(x - 120, y + 150); c.curve_to(x - 90, y + 200, x + 90, y + 200, x + 120, y + 150); c.close_path(); p.stroke(INK, 7)
        fn(p, x, y + 150)


def box_grid(p, x0, y0, cols, rows, cell, gap, n_visible, color=TAN):
    k = 0
    for r in range(rows):
        for q in range(cols):
            if k >= n_visible: return
            x = x0 + q * (cell + gap); y = y0 + r * (cell + gap)
            p.rrect(x, y, cell, cell, 3); p.fill((0.93, 0.86, 0.74)); p.rrect(x, y, cell, cell, 3); p.stroke(INK, 3)
            k += 1


def money_block(p, x, y, w, h, color, label=None, label_color=INK, size=70):
    p.rrect(x + 8, y + 10, w, h, 10); p.fill((0, 0, 0), 0.2)
    p.rrect(x, y, w, h, 10); p.fill(color); p.rrect(x, y, w, h, 10); p.stroke(INK, 7)
    if label and h > size * 0.9:
        p.text(label, x + w / 2, y + h / 2, 'Anton', size, label_color)
