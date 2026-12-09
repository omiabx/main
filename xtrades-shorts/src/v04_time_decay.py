from props import *


def ticket(p, cx, cy, price, s=1.0, price_color=INK):
    c = p.c; c.save(); c.translate(cx, cy); c.scale(s, s); c.rotate(math.radians(-2))
    p.rrect(-260 + 12, -200 + 14, 520, 400, 18); p.fill((0, 0, 0), 0.22)
    p.rrect(-260, -200, 520, 400, 18); p.fill(WHITE)
    c.save(); p.rrect(-260, -200, 520, 400, 18); c.clip(); c.rectangle(-260, -200, 520, 120); p.fill(NAVY); c.restore()
    p.rrect(-260, -200, 520, 400, 18); p.stroke(INK, 7)
    p.text('AAPL CALL', 0, -140, 'Anton', 84, WHITE)
    if price:
        p.text(price, 0, 55, 'Anton', 190, price_color)
    c.restore()


def ice(p, cx, cy, melt):
    """ice cube with a $ frozen inside; melt 0..1"""
    c = p.c
    h = 300 * (1 - 0.75 * melt); w = 300 * (1 - 0.15 * melt)
    pw = 220 + 300 * melt
    c.save(); c.translate(cx, cy + 150); c.scale(1, 0.18); c.arc(0, 0, pw / 2, 0, 2 * math.pi); c.restore(); p.fill((0.70, 0.86, 0.95))
    c.save(); c.translate(cx, cy + 150); c.scale(1, 0.18); c.arc(0, 0, pw / 2, 0, 2 * math.pi); c.restore(); p.stroke(INK, 5)
    p.rrect(cx - w / 2, cy + 150 - h, w, h, 30); p.fill((0.82, 0.93, 0.99))
    p.rrect(cx - w / 2, cy + 150 - h, w, h, 30); p.stroke(INK, 7)
    c.move_to(cx - w / 2 + 30, cy + 150 - h + 40); c.line_to(cx - w / 2 + 70, cy + 150 - h + 25); p.stroke(WHITE, 10)
    p.text('$', cx, cy + 150 - h / 2, 'Anton', 170 * (h / 300) + 10, GREEN)
    for i in range(3):
        ph = (melt * 6 + i / 3) % 1
        y = cy + 150 - h * 0.2 + ph * 60
        c.arc(cx - w / 2 + 40 + i * 90, y, 9 * (1 - ph) + 2, 0, 2 * math.pi); p.fill((0.55, 0.78, 0.92), 1 - ph)


def tile(p, x, y, s, crossed=0.0):
    p.rrect(x, y, s, s, 8); p.fill(GREEN_BG); p.rrect(x, y, s, s, 8); p.stroke(INK, 4)
    p.arrow((x + s / 2, y + s * 0.78), (x + s / 2, y + s * 0.22), 1.0, GREEN, 6, 14)
    if crossed > 0:
        p.x_mark(x + s / 2, y + s / 2, s * 0.38, 0.9, RED, 9, crossed)


def build(v: Video, R: Renderer):
    add_chrome(v, R)
    A = v.at; T = v.content_end
    t_say, t_part, t_each, t_if = A('Say you pay'), A('Part of'), A('Each day that'), A("If Apple doesn't")
    t_decay, t_still, t_person, t_when = A('The decay'), A('If Apple still'), A('The person'), A('When you buy')

    # ---------------- S1 hook: value melts while the stock sits flat
    v.scene(0)
    t_never, t_td = A('never moves'), A('time decay')
    def s1(p, lt, t):
        ice(p, 540, 660, ease_in_out(prog(t, 0.2, t_say - 0.4)))
        if t >= A('stock never') - 0.2:
            t0 = A('stock never') - 0.2
            ch = Chart(170, 910, 1080, 1300, 0, 1)
            ch.axes(p, ease_out(prog(t, t0, 0.3)))
            p.polyline(ch.path([(0, 0.5), (0.2, 0.55), (0.4, 0.47), (0.6, 0.53), (0.8, 0.48), (1, 0.51)]), ease_out(prog(t, t0 + 0.1, 1.0)), INK, 10)
            p.text('AAPL', 190, 1040, 'Anton', 56, INK, 'l', alpha=ease_out(prog(t, t0, 0.3)))
        pop(p, t, t_td, 860, 520, lambda p: hourglass(p, 0, 0, 0.6, prog(t, t_td, 3.0)))
    v.add(0, t_say, s1)
    v.cue(0.2, 'pop'); v.cue(A('stock never') - 0.2, 'whoosh', 0.5); v.cue(t_td, 'pop')

    # ---------------- S2 the example: $300 call, 30 days
    v.scene(t_say)
    t300, t30 = A('300'), A('30')
    def s2(p, lt, t):
        pop(p, t, t_say + 0.05, 500, 700, lambda p: ticket(p, 0, 0, '$300' if t >= t300 else ''))
        pop(p, t, t30, 760, 1140, lambda p: calendar(p, 0, 0, 30))
    v.add(t_say, t_part, s2)
    v.cue(t_say + 0.05, 'pop'); v.cue(t300, 'impact'); v.cue(t30, 'pop')

    # ---------------- S3 + S4: 30 chances, crossed out day by day
    v.scene(t_part)
    t_time, t_buy30, t_gone = A('for time'), A('buying 30'), A('chances is gone')
    COLS, ROWS, S, G, X0, Y0 = 6, 5, 110, 22, 540 - (6 * 110 + 5 * 22) / 2, 830
    def grid(p, t, crossed_n, cross_t0):
        n = int(clamp(prog(t, t_buy30, 1.0)) * 30 + 0.999) if t >= t_buy30 else 0
        for i in range(n):
            r, q = divmod(i, COLS)
            cr = 0.0
            if i < crossed_n(t):
                cr = 1.0
            tile(p, X0 + q * (S + G), Y0 + r * (S + G), S, cr)
    def s3(p, lt, t):
        ticket(p, 360, 560, '$300', 0.6)
        pop(p, t, t_time, 790, 560, lambda p: hourglass(p, 0, 0, 0.55, 0.15))
        grid(p, t, lambda t: 0, 0)
    v.add(t_part, t_each, s3)
    v.cue(t_time, 'pop')
    for i in range(30): v.cue(t_buy30 + i / 30, 'tick', 0.5)

    days_cross = [A('passes') + 0.2 + i * 0.6 for i in range(5)]
    t_less = A('a little less')
    def s4(p, lt, t):
        ticket(p, 360, 560, '', 0.6)
        n = sum(1 for d in days_cross if t >= d)
        p.text('$300', 360, 593, 'Anton', 114, INK)
        if t >= t_less:
            p.arrow((620, 470), (620, 640), ease_out(prog(t, t_less, 0.3)), RED, 14, 36)
        calendar(p, 820, 560, 30 - n, w=190, h=200)
        grid(p, t, lambda t: n, 0)
    v.add(t_each, t_if, s4)
    for d in days_cross: v.cue(d, 'tick', 1.0)
    v.cue(t_less, 'whoosh', 0.6)

    # ---------------- S5 a flat week: $260
    v.scene(t_if)
    t_week, t260 = A('week'), A('260')
    def s5(p, lt, t):
        ch = Chart(170, 910, 560, 760, 0, 1)
        ch.axes(p)
        p.polyline(ch.path([(0, 0.5), (0.2, 0.56), (0.4, 0.46), (0.6, 0.54), (0.8, 0.47), (1, 0.51)]), ease_out(prog(lt, 0.1, 1.0)), INK, 10)
        p.text('AAPL', 190, 520, 'Anton', 56, INK, 'l')
        d = 25 - int(clamp(prog(t, t_week - 0.3, 0.5)) * 2) if t >= t_week - 0.3 else 25
        calendar(p, 790, 1080, d, w=220, h=230)
        ticket(p, 360, 1080, '$260' if t >= t260 else '', 0.6, RED)
    v.add(t_if, t_decay, s5)
    for i in range(2): v.cue(t_week - 0.3 + i * 0.25, 'tick', 0.8)
    v.cue(t260, 'impact')

    # ---------------- S6 + S7 decay curve: $300 -> $260 -> $145 -> $0
    v.scene(t_decay)
    ch = Chart(190, 930, 640, 1250, 0, 320)
    def X(d): return ch.x(1 - d / 30)
    def Vd(d): return 300 * math.sqrt(max(d, 0) / 30)
    t7, t145, t_exp, t0 = A('seven'), A('145'), A('expiration'), A('nothing')
    def curve(p, d_end, color=INK, width=11, frm=30):
        pts = []; d = frm
        while d >= d_end:
            pts.append((X(d), ch.y(Vd(d)))); d -= 0.25
        pts.append((X(d_end), ch.y(Vd(d_end))))
        p.polyline(pts, 1.0, color, width)
    def decay_scene(p, lt, t):
        ch.axes(p)
        p.text('30', X(30), ch.yb + 80, 'Anton', 56, INK)
        p.text('0', X(0), ch.yb + 80, 'Anton', 56, INK)
        p.text('DAYS LEFT', 540, ch.yb + 80, 'Anton', 44, GREY)
        # draw curve from 30 days down to the current marker
        if t < t7:
            dend = lerp(30, 23, ease_out(prog(lt, 0.1, 0.8)))
        elif t < t_still:
            dend = lerp(23, 7, ease_in_out(prog(t, t7, 1.0)))
        else:
            dend = lerp(7, 0, ease_in_out(prog(t, t_still + 0.5, max(0.8, t0 - t_still - 0.6))))
        curve(p, max(7, dend) if dend >= 7 else 7)
        if dend < 7:
            curve(p, dend, RED, 13, frm=7)
        if t >= A('speeds up'):
            p.marker('!', X(3), ch.y(250), 140, RED, 8, alpha=ease_out(prog(t, A('speeds up'), 0.3)))
        for d, lab, t_on, col in ((30, '$300', t_decay, INK), (23, '$260', t_decay + 0.6, INK), (7, '$145', t145, RED), (0, '$0', t0, RED)):
            if t >= t_on:
                k = ease_back(prog(t, t_on, 0.3))
                p.c.arc(X(d), ch.y(Vd(d)), 16 * k, 0, 2 * math.pi); p.fill(col)
                off = (-20, -60) if d else (-20, -60)
                p.text(lab, X(d) + (40 if d == 30 else -10), ch.y(Vd(d)) - 55, 'Anton', 66 if d > 0 else 110, col, 'l' if d == 30 else 'r' if d == 0 else 'c', alpha=k)
        if t >= t7 - 0.2 and t < t_still + 2:
            p.dashed(X(7), ch.yt - 20, X(7), RED, 4)
            p.c.move_to(X(7), ch.yt); p.c.line_to(X(7), ch.yb); p.stroke(RED, 4, 0.5, dash=[14, 12])
            p.text('7', X(7), ch.yb + 80, 'Anton', 56, RED, alpha=ease_out(prog(t, t7, 0.3)))
    v.add(t_decay, t_person, decay_scene)
    v.cue(t_decay + 0.1, 'whoosh', 0.5); v.cue(t_decay + 0.6, 'pop', 0.7); v.cue(A('speeds up'), 'tick'); v.cue(t7, 'whoosh', 0.6)
    v.cue(t145, 'impact'); v.cue(t_still + 0.5, 'whoosh', 0.7); v.cue(t0, 'impact', 1.0)

    # ---------------- S8 the seller collects the decay
    v.scene(t_person)
    t_sold, t_coll, t_prof = A('sold'), A('collects'), A('profit')
    def s8(p, lt, t):
        p.stick(230, 1080, 1.1)
        pop(p, t, t_sold, 850, 1080, lambda p: p.stick(0, 0, 1.1, head_fill=YELLOW, pose='arms_up'))
        ticket(p, 540, 640, '', 0.55)
        if t >= t_coll:
            for i in range(4):
                f = ease_in_out(prog(t, t_coll + i * 0.25, 0.6))
                if f > 0:
                    x = lerp(540, 850, f); y = lerp(720, 850, f) - 120 * math.sin(f * math.pi)
                    p.coin(x, y, 30)
        if t >= t_prof:
            pop(p, t, t_prof, 850, 1350, lambda p: p.marker('+$', 0, 0, 110, GREEN, -6))
    v.add(t_person, t_when, s8)
    v.cue(t_sold, 'pop')
    for i in range(4): v.cue(t_coll + i * 0.25, 'whoosh', 0.45)
    v.cue(t_prof, 'impact', 0.8)

    # ---------------- S9 you need up, and soon
    v.scene(t_when)
    t_up, t_fast = A('go up', 2), A('fast enough')
    def s9(p, lt, t):
        ch = Chart(150, 620, 620, 900, 0, 1)
        ch.axes(p)
        p.text('AAPL', 170, 580, 'Anton', 56, INK, 'l')
        p.polyline(ch.path([(0, 0.1), (0.3, 0.2), (0.5, 0.15), (0.75, 0.6), (1.0, 0.95)]), ease_out(prog(t, t_up - 0.3, 0.6)), GREEN, 12)
        if t >= t_up:
            p.check(840, 780, 80, GREEN, 26, ease_out(prog(t, t_up, 0.35)))
        pop(p, t, t_fast - 0.3, 390, 1180, lambda p: hourglass(p, 0, 0, 0.8, 0.85))
        if t >= t_fast:
            p.check(840, 1180, 80, GREEN, 26, ease_out(prog(t, t_fast, 0.35)))
    v.add(t_when, T, s9)
    v.cue(t_up - 0.3, 'whoosh', 0.6); v.cue(t_up, 'tick'); v.cue(t_fast - 0.3, 'pop'); v.cue(t_fast, 'tick')

    add_endcard(v, R)
