from engine import *


class Chart:
    """price chart helper: maps prices to screen y inside a box"""
    def __init__(self, x0=150, x1=940, y_top=720, y_bot=1330, p_lo=280, p_hi=460):
        self.x0, self.x1, self.yt, self.yb, self.lo, self.hi = x0, x1, y_top, y_bot, p_lo, p_hi

    def y(self, p):
        return self.yb - (p - self.lo) / (self.hi - self.lo) * (self.yb - self.yt)

    def x(self, f):
        return self.x0 + f * (self.x1 - self.x0)

    def path(self, pts):
        return [(self.x(f), self.y(p)) for f, p in pts]

    def axes(self, pen, frac=1.0):
        pen.axes(self.x0 - 30, self.yt - 40, self.x1 - self.x0 + 60, self.yb - self.yt + 80, frac)


def build(v: Video, R: Renderer):
    add_chrome(v, R)
    A = v.at
    t_say, t_tell, t_keeps, t_falls = A('Say you buy'), A('You tell'), A('If Tesla keeps'), A('If Tesla falls')
    t_lose, t_without, t_catch, t_bad, t_most = A('You lose'), A('Without a stop'), A("There's one catch"), A('If bad news'), A('Most traders')
    T = v.content_end
    ch = Chart()

    # ---------------- S1 hook: price falls into a stop line, the stock gets sold
    v.scene(0)
    hit = A('drops too far')

    def s1(p, lt, t):
        ch.axes(p, ease_out(prog(lt, 0.05, 0.4)))
        ys = ch.y(360)
        p.dashed(ch.x0, ys, ch.x1, RED, 8, ease_out(prog(lt, 0.2, 0.5)))
        if lt > 0.45:
            s = ease_back(prog(lt, 0.45, 0.35))
            p.c.save(); p.c.translate(ch.x1 - 90, ys - 70); p.c.scale(s, s); p.tag('STOP', 0, 0, RED, 64, rot=-3); p.c.restore()
        path = ch.path([(0, 420), (0.15, 432), (0.3, 418), (0.45, 425), (0.62, 392), (0.75, 372), (0.84, 360), (1.0, 330)])
        f = prog(t, 0.1, max(0.6, hit - 0.1))
        p.polyline(path, f * 0.86 if t < hit + 0.05 else lerp(0.86, 1.0, prog(t, hit + 0.05, 0.5)), INK, 11)
        # stock box above the chart; it flies off when the stop is hit
        bx, by = 540, 560
        out = ease_in_out(prog(t, hit + 0.05, 0.45))
        if out < 1:
            sh = 6 * math.sin(lt * 50) if hit - 0.25 < t < hit + 0.05 else 0
            p.stock_box(bx + out * 700 + sh, by - out * 120, 'TSLA', 250, 170)
        if t > hit + 0.15:
            k = ease_back(prog(t, hit + 0.15, 0.4))
            p.c.save(); p.c.translate(bx, by); p.c.scale(k, k); p.bill(0, 0, 210, 110, -6); p.c.restore()
        if t > hit:
            fl = 1 - prog(t, hit, 0.35)
            p.c.arc(ch.x(0.84), ys, 26 + 60 * (1 - fl), 0, 2 * math.pi); p.stroke(RED, 8, fl)
    v.add(0, t_say, s1)
    v.cue(0.2, 'whoosh', 0.5); v.cue(0.45, 'pop'); v.cue(hit, 'impact', 0.8); v.cue(hit + 0.05, 'whoosh', 0.8); v.cue(hit + 0.15, 'pop', 0.8)

    # ---------------- S2 you buy one share at $400
    v.scene(t_say)
    t400 = A('400')

    def s2_fig(p, lt, t):
        p.stick(300, 980, 1.25)
    def s2_box(p, lt, t):
        k = ease_back(prog(lt, 0, 0.35)); p.c.save(); p.c.translate(650, 900); p.c.scale(k, k); p.stock_box(0, 0, 'TSLA', 300, 210); p.c.restore()
    def s2_tag(p, lt, t):
        k = ease_back(prog(lt, 0, 0.4)); p.c.save(); p.c.translate(700, 1160); p.c.scale(k, k); p.price_tag('$400', 0, 0, 110, -6); p.c.restore()
    v.add(t_say, t_tell, s2_fig)
    v.add(t_say + 0.35, t_tell, s2_box, sfx='pop')
    v.add(t400, t_tell, s2_tag, sfx='impact', gain=0.9)

    # ---------------- S3..S7 the chart: $400 entry, $360 stop
    t360 = A('360'); t10 = A('10%') if True else 0
    t_that = A('That $360') if False else A('That')

    def levels(p, t, stop_alpha=1.0, show_stop_tag=True):
        ch.axes(p)
        y4, y3 = ch.y(400), ch.y(360)
        p.dashed(ch.x0, y4, ch.x1, GREEN, 6)
        p.text('$400', ch.x0 + 10, y4 - 40, 'Anton', 54, GREEN, 'l')
        if t >= t360:
            f = ease_out(prog(t, t360, 0.45))
            p.dashed(ch.x0, y3, ch.x1, RED, 8, f, alpha=stop_alpha)
            p.text('$360', ch.x0 + 10, y3 + 42, 'Anton', 54, RED, 'l', alpha=f * stop_alpha)
        if t >= t10:
            f = ease_out(prog(t, t10, 0.4))
            p.bracket(ch.x1 - 40, y4, y3, INK, 7, f, 18)
            if f > 0.5:
                p.marker('-10%', ch.x1 - 150, (y4 + y3) / 2, 58, RED, rot=-4)
        if t >= t_that and show_stop_tag:
            k = ease_back(prog(t, t_that, 0.4))
            p.c.save(); p.c.translate(ch.x(0.55), y3 + 10); p.c.scale(k, k); p.tag('STOP', 0, 0, RED, 60, rot=-3); p.c.restore()

    v.scene(t_tell)
    def s3(p, lt, t):
        levels(p, t)
        path = ch.path([(0, 400), (0.12, 404), (0.25, 398), (0.38, 402)])
        p.polyline(path, ease_out(prog(lt, 0.1, 0.8)), INK, 11)
    v.add(t_tell, t_keeps, s3)
    v.cue(t_tell + 0.1, 'whoosh', 0.4)
    v.cue(t360, 'pop'); v.cue(t10, 'tick', 0.9); v.cue(t_that, 'pop')

    # S4 price keeps climbing, stop sits there
    def s4(p, lt, t):
        levels(p, t)
        path = ch.path([(0, 400), (0.12, 404), (0.25, 398), (0.38, 402), (0.5, 418), (0.62, 412), (0.78, 436), (0.9, 430), (1.0, 452)])
        p.polyline(path, lerp(0.38, 1.0, ease_in_out(prog(lt, 0.0, 1.8))), INK, 11)
        if lt > 1.6:
            p.arrow((ch.x(0.88), ch.y(400) - 40), (ch.x(0.98), ch.y(455) - 10), ease_out(prog(lt, 1.6, 0.3)), GREEN, 10, 30)
    v.add(t_keeps, t_falls, s4)
    v.cue(t_keeps + 1.6, 'whoosh', 0.6)

    # S5 falls to $360 -> sold right away, even at night
    t_sells, t_asleep = A('your broker sells'), A('asleep')
    def s5(p, lt, t):
        levels(p, t)
        pts = [(0, 400), (0.12, 404), (0.25, 398), (0.38, 402), (0.5, 388), (0.62, 380), (0.74, 371), (0.84, 360)]
        path = ch.path(pts)
        f = ease_in_out(prog(t, t_falls + 0.1, max(0.4, t_sells - t_falls - 0.1)))
        end = p.polyline(path, lerp(0.38, 1.0, f), INK, 11)
        if t >= t_sells:
            k = prog(t, t_sells, 0.35)
            p.c.arc(ch.x(0.84), ch.y(360), 22 + 70 * k, 0, 2 * math.pi); p.stroke(RED, 8, 1 - k)
            out = ease_in_out(prog(t, t_sells + 0.05, 0.5))
            p.stock_box(ch.x(0.84) + out * 260, ch.y(360) - 150 - out * 260, 'TSLA', 190, 130)
        if t >= t_asleep:
            k = ease_back(prog(t, t_asleep, 0.45))
            p.c.save(); p.c.translate(820, 560); p.c.scale(k, k); p.moon(0, 0, 70)
            for i, (dx, dy, s) in enumerate([(-130, -10, 52), (-185, -60, 40), (-225, -100, 30)]):
                if lt > 0 and t > t_asleep + 0.15 * (i + 1):
                    p.text('Z', dx, dy, 'Permanent Marker', s, INK)
            p.c.restore()
    v.add(t_falls, t_lose, s5)
    v.cue(t_falls + 0.1, 'whoosh', 0.5); v.cue(t_sells, 'impact', 0.8); v.cue(t_sells + 0.05, 'whoosh', 0.7); v.cue(t_asleep, 'pop')

    # ---------------- S6 lose $40, keep $360
    v.scene(t_lose)
    t40, t_keep = A('$40') if False else A('40'), A('you keep')
    def s6(p, lt, t):
        # one $400 bar that splits into a $40 slice and a $360 block
        x, w, top, bot = 360, 360, 560, 1300
        scale = (bot - top) / 400
        y40 = top + 40 * scale
        split = ease_out(prog(t, t40, 0.4))
        p.rrect(x, y40 + split * 30, w, bot - y40, 8); p.fill(GREEN_BG)
        p.rrect(x, y40 + split * 30, w, bot - y40, 8); p.stroke(INK, 7)
        p.rrect(x - split * 40, top - split * 30, w, 40 * scale, 6); p.fill(RED_BG)
        p.rrect(x - split * 40, top - split * 30, w, 40 * scale, 6); p.stroke(INK, 7)
        if t >= t40:
            k = ease_back(prog(t, t40, 0.35))
            p.c.save(); p.c.translate(x + w + 150, top + 10); p.c.scale(k, k); p.marker('-$40', 0, 0, 110, RED, -6); p.c.restore()
        if t >= t_keep:
            k = ease_back(prog(t, t_keep, 0.35))
            p.c.save(); p.c.translate(x + w / 2, (y40 + bot) / 2 + 30); p.c.scale(k, k); p.price_tag('$360', 0, 0, 100, -4); p.c.restore()
    v.add(t_lose, t_without, s6)
    v.cue(t40, 'impact', 0.9); v.cue(t_keep, 'pop')

    # ---------------- S7 without a stop: down to $300, lose $100
    v.scene(t_without)
    t300, t100 = A('300'), A('100')
    def s7(p, lt, t):
        levels(p, t, stop_alpha=0.35, show_stop_tag=False)
        p.x_mark(ch.x(0.55), ch.y(360), 55, 0.8, RED, 16, ease_out(prog(lt, 0.15, 0.4)))
        y3 = ch.y(300)
        pts = [(0, 400), (0.12, 404), (0.25, 398), (0.38, 402), (0.5, 388), (0.62, 380), (0.74, 371), (0.84, 352), (0.92, 322), (1.0, 300)]
        p.polyline(ch.path(pts), lerp(0.2, 1.0, ease_in_out(prog(t, t_without + 0.3, max(0.5, t300 - t_without - 0.2)))), INK, 11)
        if t >= t300:
            f = ease_out(prog(t, t300, 0.4))
            p.dashed(ch.x0, y3, ch.x1, INK, 6, f)
            p.text('$300', ch.x0 + 10, y3 + 42, 'Anton', 54, INK, 'l', alpha=f)
        if t >= t100:
            k = ease_back(prog(t, t100, 0.35))
            p.c.save(); p.c.translate(560, 1400 - 60); p.c.scale(k, k); p.marker('-$100', 0, 0, 130, RED, -5); p.c.restore()
    v.add(t_without, t_catch, s7)
    v.cue(t_without + 0.15, 'tick'); v.cue(t300, 'pop'); v.cue(t100, 'impact')

    # ---------------- S8 the catch: in a fast drop the price can skip past your stop
    v.scene(t_catch)
    t_fast = A('really fast'); t_worse = A('worse price')
    t_turns = A('turns into')
    def s8(p, lt, t):
        k = ease_back(prog(lt, 0.1, 0.4))
        c = p.c; c.save(); c.translate(540, 560); c.scale(k * 0.8, k * 0.8)
        c.move_to(0, -140); c.line_to(150, 115); c.line_to(-150, 115); c.close_path(); p.fill(YELLOW)
        c.move_to(0, -140); c.line_to(150, 115); c.line_to(-150, 115); c.close_path(); p.stroke(INK, 10)
        p.text('!', 0, 25, 'Anton', 170, INK)
        c.restore()
        # the stop order becomes a market order once it is hit
        if t >= t_turns - 0.3:
            k = ease_back(prog(t, t_turns - 0.3, 0.35))
            c.save(); c.translate(290, 800); c.scale(k, k); p.tag('STOP', 0, 0, RED, 72, rot=-3); c.restore()
        if t >= t_turns:
            p.arrow((420, 800), (560, 800), ease_out(prog(t, t_turns, 0.3)), INK, 10, 30)
        if t >= t_turns + 0.3:
            k = ease_back(prog(t, t_turns + 0.3, 0.35))
            c.save(); c.translate(770, 800); c.scale(k, k); p.tag('MARKET', 0, 0, NAVY, 72, rot=3); c.restore()
        ys = 1060
        if t >= t_fast - 0.4:
            p.dashed(150, ys, 940, RED, 8, ease_out(prog(t, t_fast - 0.4, 0.3)))
            p.text('$360', 160, ys - 40, 'Anton', 54, RED, 'l')
        if t >= t_fast:
            p.arrow((420, 930), (660, 1270), ease_out(prog(t, t_fast, 0.3)), RED, 16, 46)
        if t >= t_worse:
            k = ease_back(prog(t, t_worse, 0.3))
            p.c.arc(660, 1270, 26 * k, 0, 2 * math.pi); p.fill(RED)
    v.add(t_catch, t_bad, s8)
    v.cue(t_catch + 0.1, 'pop'); v.cue(t_turns - 0.3, 'pop'); v.cue(t_turns, 'whoosh', 0.6); v.cue(t_turns + 0.3, 'pop'); v.cue(t_fast, 'whoosh', 1.0); v.cue(t_worse, 'impact', 0.7)

    # ---------------- S9 overnight gap: closes above the stop, opens at $340
    v.scene(t_bad)
    t_opens, t_near = A('opens at'), A('sell near')
    cg = Chart(150, 940, 760, 1330, 320, 420)
    def candle(p, x, o, c_, hi, lo, w=110, frac=1.0):
        col = GREEN if c_ >= o else RED
        p.c.move_to(x, cg.y(hi)); p.c.line_to(x, cg.y(lo)); p.stroke(INK, 6)
        top, bot = cg.y(max(o, c_)), cg.y(min(o, c_))
        h = (bot - top) * frac
        p.rrect(x - w / 2, top, w, max(4, h), 6); p.fill(col)
        p.rrect(x - w / 2, top, w, max(4, h), 6); p.stroke(INK, 6)
    def s9(p, lt, t):
        cg.axes(p)
        ys = cg.y(360)
        p.dashed(cg.x0, ys, cg.x1, RED, 8)
        p.text('$360', cg.x1 - 10, ys - 40, 'Anton', 54, RED, 'r')
        candle(p, cg.x(0.18), 395, 372, 400, 368, frac=ease_out(prog(lt, 0.1, 0.4)))
        # night between the two days
        k = ease_back(prog(lt, 0.5, 0.4))
        p.c.save(); p.c.translate(cg.x(0.48), 600); p.c.scale(k, k); p.moon(0, 0, 60); p.c.restore()
        # newspaper
        if lt > 0.9:
            k = ease_back(prog(lt, 0.9, 0.35)); c = p.c
            c.save(); c.translate(cg.x(0.48), 860); c.rotate(math.radians(-8)); c.scale(k, k)
            p.rrect(-110, -75, 220, 150, 6); p.fill(WHITE); p.rrect(-110, -75, 220, 150, 6); p.stroke(INK, 6)
            for i, yy in enumerate([-40, -10, 15, 40]):
                c.move_to(-85, yy); c.line_to(85 if i else 20, yy); p.stroke(INK, 8 if i == 0 else 5)
            c.restore()
        if t >= t_opens:
            candle(p, cg.x(0.78), 340, 335, 343, 330, frac=ease_out(prog(t, t_opens, 0.3)))
            p.arrow((cg.x(0.24), cg.y(372)), (cg.x(0.7), cg.y(341)), ease_out(prog(t, t_opens, 0.35)), INK, 7, 26)
        if t >= t_opens + 0.3:
            p.text('$340', cg.x(0.78) + 80, cg.y(340), 'Anton', 64, RED, 'l', alpha=ease_out(prog(t, t_opens + 0.3, 0.3)))
        if t >= t_near:
            k = prog(t, t_near, 0.4)
            p.c.arc(cg.x(0.78), cg.y(340), 30 + 60 * k, 0, 2 * math.pi); p.stroke(RED, 7, 1 - k * 0.6)
    v.add(t_bad, t_most, s9)
    v.cue(t_bad + 0.1, 'pop', 0.7); v.cue(t_bad + 0.5, 'pop', 0.7); v.cue(t_bad + 0.9, 'pop', 0.7)
    v.cue(t_opens, 'whoosh', 0.8); v.cue(t_opens + 0.3, 'impact', 0.8)

    # ---------------- S10 stop picked before the trade: order ticket
    v.scene(t_most)
    rows = [('TSLA', ''), ('BUY', '$400'), ('STOP', '$360')]
    def s10(p, lt, t):
        c = p.c
        k = ease_back(prog(lt, 0.05, 0.35))
        c.save(); c.translate(540, 900); c.rotate(math.radians(-2)); c.scale(k, k)
        p.rrect(-300 + 12, -300 + 14, 600, 600, 18); p.fill((0, 0, 0), 0.22)
        p.rrect(-300, -300, 600, 600, 18); p.fill(WHITE); p.rrect(-300, -300, 600, 600, 18); p.stroke(INK, 7)
        c.rectangle(-300, -300, 600, 130); p.fill(NAVY)
        p.text('TSLA', 0, -235, 'Anton', 90, WHITE)
        for i, (lab, val) in enumerate(rows[1:]):
            y = -80 + i * 170
            t0 = 0.45 + i * 0.75
            n = int(prog(lt, t0, 0.45) * len(lab + val) + 0.999)
            p.text_partial(lab, min(n, len(lab)), -240, y, face='Anton', size=96, color=INK, anchor='l')
            p.text_partial(val, max(0, n - len(lab)), 240, y, face='Anton', size=96, color=GREEN if i == 0 else RED, anchor='r')
            c.move_to(-240, y + 70); c.line_to(240, y + 70); p.stroke(GREY, 3)
        c.restore()
        if lt > 2.2:
            p.check(800, 1330, 70, GREEN, 22, ease_out(prog(lt, 2.2, 0.35)))
    v.add(t_most, T, s10)
    v.cue(t_most + 0.05, 'pop')
    for i, (lab, val) in enumerate(rows[1:]):
        n = len(lab + val)
        for j in range(n):
            v.cue(t_most + 0.45 + i * 0.75 + j * 0.45 / n, 'tick', 0.8)
    v.cue(t_most + 2.2, 'pop', 0.8)

    add_endcard(v, R)
