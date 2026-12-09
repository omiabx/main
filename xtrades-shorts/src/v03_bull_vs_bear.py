from props import *


def build(v: Video, R: Renderer):
    add_chrome(v, R)
    A = v.at; T = v.content_end
    t_bear0, t_names, t_wall, t_spy = A('a bear market'), A('The names'), A('Wall Street'), A('SPY')
    t_2022, t_drop, t_nov = A('In 2022'), A('A drop of'), A('In November')

    # ---------------- S1 hook: green half climbs, red half falls
    v.scene(0)
    def s1(p, lt, t):
        c = p.c
        c.rectangle(0, 0, W, 960); p.fill(GREEN_BG, 0.85)
        up = [(120, 820), (280, 760), (380, 790), (560, 640), (660, 680), (900, 470)]
        end = p.polyline(up, ease_out(prog(t, 0.15, 1.6)), GREEN, 14)
        if t > 1.6:
            p.arrow_head(up[-1], math.atan2(up[-1][1] - up[-2][1], up[-1][0] - up[-2][0]), 46, GREEN, 14)
        pop(p, t, A('A bull'), 290, 520, lambda p: bull(p, 0, 0, 0.62))
        if t >= t_bear0:
            a = ease_out(prog(t, t_bear0, 0.25))
            c.rectangle(0, 960, W, 960); p.fill(RED_BG, 0.85 * a)
            dn = [(120, 1040), (300, 1080), (400, 1060), (560, 1220), (660, 1190), (900, 1400)]
            p.polyline(dn, ease_out(prog(t, t_bear0 + 0.1, 1.6)), RED, 14)
            if t > t_bear0 + 1.6:
                p.arrow_head(dn[-1], math.atan2(dn[-1][1] - dn[-2][1], dn[-1][0] - dn[-2][0]), 46, RED, 14)
            pop(p, t, t_bear0 + 0.1, 790, 1150, lambda p: bear(p, 0, 0, 0.62))
    v.add(0, t_names, s1)
    v.cue(0.15, 'whoosh', 0.6); v.cue(A('A bull'), 'pop'); v.cue(t_bear0, 'thump', 0.8); v.cue(t_bear0 + 0.1, 'pop'); v.cue(t_bear0 + 0.15, 'whoosh', 0.6)

    # ---------------- S2 horns up, paws down
    v.scene(t_names)
    t_throws, t_bear1, t_swipe = A('throws'), A('a bear swipes'), A('swipes')
    def s2(p, lt, t):
        up = ease_back(prog(t, t_throws, 0.35)) if t >= t_throws else 0
        pop(p, t, t_names + 0.05, 540, 720 - 40 * up, lambda p: bull(p, 0, 0, 1.0, horns_up=up))
        if t >= t_throws:
            for dx in (-230, 230):
                p.arrow((540 + dx, 760), (540 + dx * 1.15, 470), ease_out(prog(t, t_throws, 0.3)), GREEN, 14, 40)
        if t >= t_bear1:
            pop(p, t, t_bear1, 540, 1180, lambda p: bear(p, 0, 0, 0.85))
        if t >= t_swipe:
            claws(p, 790, 1180, ease_out(prog(t, t_swipe, 0.3)), RED, 300)
    v.add(t_names, t_wall, s2)
    v.cue(t_names + 0.05, 'pop'); v.cue(t_throws, 'whoosh', 0.9); v.cue(t_bear1, 'pop'); v.cue(t_swipe, 'whoosh', 1.0)

    # ---------------- S3 the 20% line
    v.scene(t_wall)
    ch = Chart(150, 940, 700, 1330, 0.70, 1.06)
    t20, t_falls, t_bm, t_climbs, t_bull = A('20'), A('falls'), A('call it a bear'), A('climbs'), A('new bull')
    def s3(p, lt, t):
        ch.axes(p)
        p.text('S&P 500', ch.x0 + 10, ch.yt - 10, 'Anton', 56, INK, 'l')
        p.c.arc(ch.x(0.3), ch.y(1.0), 12, 0, 2 * math.pi); p.fill(INK)
        if t >= t20:
            f = ease_out(prog(t, t20, 0.4))
            p.dashed(ch.x0, ch.y(0.8), ch.x1, RED, 7, f)
            p.text('-20%', ch.x1 - 5, ch.y(0.8) + 42, 'Anton', 56, RED, 'r', alpha=f)
        pts = [(0, 0.9), (0.1, 0.93), (0.18, 0.91), (0.3, 1.0)]
        fall = [(0.38, 0.94), (0.44, 0.96), (0.55, 0.8)]
        climb = [(0.65, 0.86), (0.72, 0.84), (0.85, 0.96)]
        n1 = ease_out(prog(lt, 0.1, 0.8))
        f2 = ease_in_out(prog(t, t_falls, 1.0))
        f3 = ease_in_out(prog(t, t_climbs, 1.2))
        allp = pts + fall + climb
        L1 = len(pts); L2 = L1 + len(fall)
        frac = (n1 * (L1 - 1) + f2 * len(fall) + f3 * len(climb)) / (len(allp) - 1)
        p.polyline(ch.path(allp), frac, INK, 11)
        if t >= t_falls + 0.6:
            p.bracket(ch.x(0.3) - 70, ch.y(1.0), ch.y(0.8), RED, 7, ease_out(prog(t, t_falls + 0.6, 0.4)))
        pop(p, t, t_bm, ch.x(0.55), ch.y(0.8) + 140, lambda p: bear(p, 0, 0, 0.4))
        if t >= t_climbs + 0.8:
            p.bracket(ch.x(0.85) + 60, ch.y(0.8), ch.y(0.96), GREEN, 7, ease_out(prog(t, t_climbs + 0.8, 0.4)))
            p.text('+20%', ch.x(0.85) + 40, ch.y(0.96) - 50, 'Anton', 56, GREEN, 'c', alpha=ease_out(prog(t, t_climbs + 0.9, 0.3)))
        pop(p, t, t_bull, ch.x(0.62), ch.yt + 40, lambda p: bull(p, 0, 0, 0.4))
    v.add(t_wall, t_spy, s3)
    v.cue(t20, 'tick'); v.cue(t_falls, 'whoosh', 0.7); v.cue(t_falls + 0.6, 'impact', 0.7); v.cue(t_bm, 'pop')
    v.cue(t_climbs, 'whoosh', 0.7); v.cue(t_climbs + 0.8, 'impact', 0.7); v.cue(t_bull, 'pop')

    # ---------------- S4 SPY follows the S&P 500
    v.scene(t_spy)
    t_fol, t_waves = A('follows'), A('rides')
    wave = [(0, 0.5), (0.15, 0.62), (0.3, 0.45), (0.45, 0.7), (0.6, 0.55), (0.75, 0.82), (0.9, 0.6), (1.0, 0.78)]
    def s4(p, lt, t):
        for i, (cx, lab, col) in enumerate(((290, 'S&P 500', INK), (790, 'SPY', GREEN))):
            t0 = t_fol if i == 0 else t_spy + 0.05
            if t < t0: continue
            k = ease_back(prog(t, t0, 0.35))
            c = p.c; c.save(); c.translate(cx, 900); c.scale(k, k)
            if i == 1:
                p.hatch_box(-210, -260, 420, 520)
            else:
                p.rrect(-210, -260, 420, 520, 8); p.fill(WHITE); p.rrect(-210, -260, 420, 520, 8); p.stroke(INK, 7)
            p.plate(lab, 0, -190, 60)
            mc = Chart(-170, 170, -100, 200, 0, 1)
            p.polyline(mc.path(wave), ease_in_out(prog(t, t_waves - 0.6, 2.2)), col if i == 0 else INK, 9)
            c.restore()
        if t >= t_fol + 0.3:
            p.text('=', 540, 900, 'Anton', 120, INK, alpha=ease_out(prog(t, t_fol + 0.3, 0.3)))
    v.add(t_spy, t_2022, s4)
    v.cue(t_spy + 0.05, 'pop'); v.cue(t_fol, 'pop'); v.cue(t_fol + 0.3, 'tick'); v.cue(t_waves - 0.6, 'whoosh', 0.5)

    # ---------------- S5 2022: -25%
    v.scene(t_2022)
    c5 = Chart(150, 940, 760, 1300, 0.70, 1.04)
    t25, t_jan, t_oct, t_real = A('25'), A('January'), A('October'), A('a real bear')
    path22 = [(0, 1.0), (0.08, 0.95), (0.15, 0.97), (0.25, 0.88), (0.33, 0.92), (0.45, 0.83), (0.55, 0.87), (0.68, 0.80), (0.78, 0.84), (0.9, 0.77), (1.0, 0.75)]
    def s5(p, lt, t):
        c5.axes(p)
        p.text('S&P 500', c5.x0 + 10, c5.yt - 30, 'Anton', 56, INK, 'l')
        p.polyline(c5.path(path22), ease_in_out(prog(lt, 0.4, max(1.0, t25 - t_2022 - 0.3))), RED, 11)
        if t >= t_jan:
            p.text('JAN 2022', c5.x(0.0) + 20, c5.yb + 85, 'Anton', 50, INK, 'l', alpha=ease_out(prog(t, t_jan, 0.3)))
        if t >= t_oct:
            p.text('OCT 2022', c5.x(1.0), c5.yb + 85, 'Anton', 50, INK, 'r', alpha=ease_out(prog(t, t_oct, 0.3)))
        if t >= t25:
            p.dashed(c5.x0, c5.y(1.0), c5.x1, INK, 5, 1.0, 0.5)
            p.bracket(c5.x1 + 25, c5.y(1.0), c5.y(0.75), RED, 8, ease_out(prog(t, t25, 0.3)))
            pop(p, t, t25 + 0.1, 640, 600, lambda p: p.marker('-25%', 0, 0, 150, RED, -6))
        pop(p, t, t_real, 280, 1130, lambda p: bear(p, 0, 0, 0.55))
    v.add(t_2022, t_drop, s5)
    v.cue(t_2022 + 0.4, 'whoosh', 0.5); v.cue(t_jan, 'tick'); v.cue(t_oct, 'tick'); v.cue(t25 + 0.1, 'impact'); v.cue(t_real, 'pop')

    # ---------------- S6 gauge: -10% vs -20%
    v.scene(t_drop)
    t10, t_corr = A('10'), A('correction')
    def s6(p, lt, t):
        x = 420; y0, y20 = 600, 1340
        y10 = (y0 + y20) / 2
        p.rrect(x - 50, y0 - 30, 100, y20 - y0 + 60, 50); p.fill(WHITE); p.rrect(x - 50, y0 - 30, 100, y20 - y0 + 60, 50); p.stroke(INK, 8)
        for yy, lab, col in ((y0, '0%', INK), (y10, '-10%', INK), (y20, '-20%', RED)):
            p.c.move_to(x + 50, yy); p.c.line_to(x + 100, yy); p.stroke(col, 7)
            p.text(lab, x + 125, yy, 'Anton', 70, col, 'l')
        lvl = lerp(y0, y10, ease_in_out(prog(t, t10, 0.7)))
        p.rrect(x - 34, y0 - 14, 68, max(10, lvl - y0 + 14), 30); p.fill(RED_BG)
        p.arrow((x - 210, lvl), (x - 70, lvl), 1.0 if t >= t10 else 0, INK, 10, 30)
        pop(p, t, t_drop + 0.2, 830, y20, lambda p: bear(p, 0, 0, 0.42))
        if t >= t_corr:
            a = ease_out(prog(t, t_corr, 0.3))
            p.c.rectangle(x + 110, y10 - 50, 200, 100); p.fill(YELLOW, 0.6 * a)
            p.text('-10%', x + 125, y10, 'Anton', 70, INK, 'l', alpha=a)
    v.add(t_drop, t_nov, s6)
    v.cue(t_drop + 0.2, 'pop'); v.cue(t10, 'whoosh', 0.7); v.cue(t_corr, 'tick')

    # ---------------- S7 November 2026: -11%, a correction, nowhere near -20%
    v.scene(t_nov)
    c7 = Chart(150, 940, 720, 1330, 0.76, 1.03)
    t_fell, t_more, t_rec, t_short = A('fell'), A('more than 10'), A('record'), A('short')
    path26 = [(0, 0.93), (0.12, 0.97), (0.22, 0.95), (0.32, 1.0), (0.42, 0.96), (0.5, 0.97), (0.6, 0.91), (0.66, 0.93), (0.74, 0.885)]
    rebound = [(0.84, 0.93), (0.92, 0.915), (1.0, 0.95)]
    def s7(p, lt, t):
        c7.axes(p)
        p.dashed(c7.x0, c7.y(0.9), c7.x1, INK, 5, ease_out(prog(lt, 0.2, 0.4)), 0.7)
        p.text('-10%', c7.x0 + 10, c7.y(0.9) - 36, 'Anton', 48, INK, 'l')
        p.dashed(c7.x0, c7.y(0.8), c7.x1, RED, 7, ease_out(prog(lt, 0.3, 0.4)))
        p.text('-20%', c7.x0 + 10, c7.y(0.8) - 36, 'Anton', 48, RED, 'l')
        bear(p, c7.x(0.88), c7.y(0.8) + 95, 0.32)
        a = prog(lt, 0.2, 1.0) * 4 / (len(path26) - 1)
        b = ease_in_out(prog(t, t_fell, 1.0)) * (len(path26) - 1 - 4) / (len(path26) - 1)
        full = path26 + rebound
        frac_main = (a + b) * (len(path26) - 1) / (len(full) - 1)
        frac_reb = ease_in_out(prog(t, A('That was', 2), 1.5)) * len(rebound) / (len(full) - 1)
        p.polyline(c7.path(full), frac_main + frac_reb, INK, 11)
        if t >= t_rec - 0.6 or t >= t_nov + 0.6:
            p.text('OCT 2026', c7.x(0.32), c7.y(1.0) - 50, 'Anton', 46, INK, alpha=ease_out(prog(t, t_nov + 0.6, 0.3)))
        if t >= t_more:
            pop(p, t, t_more, c7.x(0.74) - 10, c7.y(0.885) + 85, lambda p: p.marker('-11%', 0, 0, 90, RED, -6))
            p.text('NOV 2026', c7.x(0.74), c7.yb + 70, 'Anton', 46, INK, alpha=ease_out(prog(t, t_more, 0.3)))
        if t >= t_short:
            p.bracket(c7.x(0.62), c7.y(0.885), c7.y(0.8), GREEN, 8, ease_out(prog(t, t_short, 0.35)))
    v.add(t_nov, T, s7)
    v.cue(t_nov + 0.2, 'tick'); v.cue(t_nov + 0.3, 'tick'); v.cue(t_fell, 'whoosh', 0.7); v.cue(t_more, 'impact'); v.cue(t_short, 'tick')

    add_endcard(v, R)
