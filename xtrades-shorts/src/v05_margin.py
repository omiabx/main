from props import *

LOANC = (0.74, 0.78, 0.86)
UNIT = 0.24  # px per dollar
BASE = 1350
BX, BW = 330, 300


def stack(p, yours, loan, loan_dx=0.0, loan_alpha=1.0, yours_label=None, loan_label=True, red_outline=0.0):
    """your money (green) at the bottom, broker loan (blue-grey) on top"""
    hy = yours * UNIT; hl = loan * UNIT
    if yours > 1:
        money_block(p, BX, BASE - hy, BW, hy, GREEN_BG if yours >= 999 else (0.86, 0.80, 0.62), yours_label, size=80)
    if loan > 1 and loan_alpha > 0:
        c = p.c; c.save(); c.translate(loan_dx, 0)
        money_block(p, BX, BASE - hy - hl, BW, hl, LOANC, None)
        if loan_label:
            p.text('LOAN', BX + BW / 2, BASE - hy - hl / 2 - 35, 'Anton', 60, NAVY)
            p.text('$1,000', BX + BW / 2, BASE - hy - hl / 2 + 40, 'Anton', 60, NAVY)
        if red_outline > 0:
            p.rrect(BX - 8, BASE - hy - hl - 8, BW + 16, hl + 16, 14); p.stroke(RED, 10, red_outline)
        c.restore()


def total_bracket(p, top, label, frac, color=INK):
    x = BX + BW + 50
    p.bracket(x, BASE, top, color, 8, frac, 22)
    if frac >= 1:
        p.text(label, x + 40, (BASE + top) / 2, 'Anton', 90, color, 'l')


def build(v: Video, R: Renderer):
    add_chrome(v, R)
    A = v.at; T = v.content_end
    t_say, t_up, t_now, t_a25 = A('Say you have'), A('If AMD goes'), A('Now'), A('A 25')
    t_keeps, t_also = A('If the price keeps'), A('You also pay')

    # ---------------- S1 hook: broker hands you extra money, you buy more stock
    v.scene(0)
    t_borrow, t_buy = A('borrowing'), A('buy more')
    def s1(p, lt, t):
        pop(p, t, 0.05, 280, 820, lambda p: (building(p, 0, 0, 320, 240), p.plate('BROKER', 0, 200, 56)))
        p.stick(800, 1040, 1.1) if t > 0.3 else None
        if t >= t_borrow:
            for i in range(3):
                f = ease_in_out(prog(t, t_borrow + i * 0.22, 0.6))
                if f > 0:
                    x = lerp(380, 700, f); y = lerp(760, 900, f) - 160 * math.sin(f * math.pi)
                    p.bill(x, y + i * 8, 150, 80, -10 + 10 * i)
        if t >= t_buy:
            for i in range(3):
                pop(p, t, t_buy + i * 0.25, 620 + (i % 2) * 70, 1290 - i * 120, lambda p: p.stock_box(0, 0, 'AMD', 170, 115))
    v.add(0, t_say, s1)
    v.cue(0.05, 'pop')
    for i in range(3): v.cue(t_borrow + i * 0.22, 'whoosh', 0.5)
    for i in range(3): v.cue(t_buy + i * 0.25, 'pop', 0.8)

    # ---------------- S2 $1,000 + $1,000 loan = $2,000 of AMD
    v.scene(t_say)
    t1k, t_another, t2k, t_amd = A('1'), A('another'), A('2'), A('of AMD')
    def s2(p, lt, t):
        y = 1000 if t >= t1k else 0
        l = 1000 if t >= t_another + 0.2 else 0
        if y:
            k = ease_back(prog(t, t1k, 0.35)); p.c.save(); p.c.translate(BX + BW / 2, BASE); p.c.scale(1, k); p.c.translate(-BX - BW / 2, -BASE)
            stack(p, y, 0, yours_label='$1,000'); p.c.restore()
        if l:
            k = ease_out(prog(t, t_another + 0.2, 0.35))
            stack(p, 0, 0)
            p.c.save(); p.c.translate(0, -(1 - k) * 300)
            hy = 1000 * UNIT; money_block(p, BX, BASE - hy - 1000 * UNIT, BW, 1000 * UNIT, LOANC)
            p.text('LOAN', BX + BW / 2, BASE - hy - 120 - 35, 'Anton', 60, NAVY); p.text('$1,000', BX + BW / 2, BASE - hy - 120 + 40, 'Anton', 60, NAVY)
            p.c.restore()
        if t >= t2k:
            total_bracket(p, BASE - 2000 * UNIT, '$2,000', ease_out(prog(t, t2k, 0.35)))
        pop(p, t, t_amd, BX + BW / 2, BASE - 2000 * UNIT - 110, lambda p: p.stock_box(0, 0, 'AMD', 240, 150))
    v.add(t_say, t_up, s2)
    v.cue(t1k, 'impact', 0.8); v.cue(t_another + 0.2, 'whoosh', 0.7); v.cue(t2k, 'impact', 0.8); v.cue(t_amd, 'pop')

    # ---------------- S3 AMD +25%: $2,500, repay $1,000, keep $1,500 = +50%
    v.scene(t_up)
    t25, t2500, t_pay, t1500, t50 = A('25'), A('2', 2), A('pay back'), A('keep'), A('50')
    def s3(p, lt, t):
        g = ease_in_out(prog(t, t25, 0.8))
        yours = 1000 + 500 * g
        out = ease_in_out(prog(t, t_pay + 0.2, 0.6))
        stack(p, yours, 1000, loan_dx=out * 700, loan_alpha=1.0, yours_label='$1,500' if t >= t1500 else None)
        p.stock_box(BX + BW / 2 + out * 0, BASE - (yours + 1000 * (1 - out)) * UNIT - 110, 'AMD', 240, 150)
        if t >= t25:
            pop(p, t, t25, 860, 560, lambda p: p.marker('+25%', 0, 0, 100, GREEN, -6))
        if t >= t2500 and t < t_pay + 0.2:
            total_bracket(p, BASE - 2500 * UNIT, '$2,500', ease_out(prog(t, t2500, 0.35)))
        if t >= t50:
            pop(p, t, t50, 840, 1150, lambda p: p.tag('+50%', 0, 0, GREEN, 120, rot=-4))
    v.add(t_up, t_now, s3)
    v.cue(t25, 'whoosh', 0.7); v.cue(t2500, 'impact', 0.8); v.cue(t_pay + 0.2, 'whoosh', 0.9); v.cue(t1500, 'pop'); v.cue(t50, 'impact', 1.0)

    # ---------------- S4 flip it: AMD -25%: $1,500, still owe $1,000, only $500 is yours
    v.scene(t_now)
    t_flip, t_d25, t_w1500, t_owe, t_500 = A('flip'), A('25', 2), A('worth', 2), A('still owe'), A('only 500')
    def s4(p, lt, t):
        f = prog(t, t_flip, 0.5)
        sy = math.cos(f * math.pi * 2) if 0 < f < 1 else 1
        c = p.c; c.save(); c.translate(0, 980); c.scale(1, sy if abs(sy) > 0.02 else 0.02); c.translate(0, -980)
        g = ease_in_out(prog(t, t_d25, 0.8))
        yours = 1000 - 500 * g
        stack(p, yours, 1000, yours_label='$500' if t >= t_500 else None, red_outline=ease_out(prog(t, t_owe, 0.3)) if t >= t_owe else 0)
        p.stock_box(BX + BW / 2, BASE - (yours + 1000) * UNIT - 110, 'AMD', 240, 150)
        c.restore()
        if t >= t_d25:
            pop(p, t, t_d25, 860, 560, lambda p: p.marker('-25%', 0, 0, 100, RED, -6))
        if t >= t_w1500:
            total_bracket(p, BASE - 1500 * UNIT, '$1,500', ease_out(prog(t, t_w1500, 0.35)))
        if t >= t_500:
            k = prog(t, t_500, 0.5)
            p.c.arc(BX + BW / 2, BASE - 250 * UNIT, 60 + 80 * k, 0, 2 * math.pi); p.stroke(RED, 8, 1 - k)
    v.add(t_now, t_a25, s4)
    v.cue(t_flip, 'whoosh', 1.0); v.cue(t_d25, 'whoosh', 0.7); v.cue(t_w1500, 'impact', 0.8); v.cue(t_owe, 'tick'); v.cue(t_500, 'impact', 1.0)

    # ---------------- S5 the stock fell 25%, your money fell 50%
    v.scene(t_a25)
    t_half = A('half')
    def s5(p, lt, t):
        for i, (cx, lab, drop, t0) in enumerate(((330, 'AMD', 0.25, t_a25 + 0.1), (750, '$', 0.5, t_a25 + 0.6))):
            top, bot = 620, 1300
            h = bot - top
            g = ease_in_out(prog(t, t0, 0.8))
            p.rrect(cx - 110, top, 220, h, 10); p.stroke(GREY, 5, 0.6, dash=[18, 12])
            hh = h * (1 - drop * g)
            p.rrect(cx - 110, bot - hh, 220, hh, 10); p.fill(GREEN_BG if i == 0 else (0.86, 0.80, 0.62))
            p.rrect(cx - 110, bot - hh, 220, hh, 10); p.stroke(INK, 7)
            if i == 0:
                p.plate('AMD', cx, bot + 70, 60)
                if g > 0.5: p.text('-25%', cx, bot - hh - 60, 'Anton', 80, RED)
            else:
                p.coin(cx, bot + 70, 44)
        pop(p, t, t_half, 750, 690, lambda p: p.marker('-50%', 0, 0, 150, RED, -6))
    v.add(t_a25, t_keeps, s5)
    v.cue(t_a25 + 0.1, 'whoosh', 0.6); v.cue(t_a25 + 0.6, 'whoosh', 0.6); v.cue(t_half, 'impact', 1.0)

    # ---------------- S6 margin call: add cash or the broker sells
    v.scene(t_keeps)
    t_call, t_cash, t_sell = A('margin call'), A('add cash'), A('sell your shares')
    def s6(p, lt, t):
        ch = Chart(150, 940, 560, 760, 0, 1)
        ch.axes(p)
        p.text('AMD', 170, 525, 'Anton', 56, INK, 'l')
        p.polyline(ch.path([(0, 0.95), (0.2, 0.8), (0.35, 0.85), (0.55, 0.55), (0.7, 0.6), (1.0, 0.1)]), ease_out(prog(lt, 0.1, 1.2)), RED, 11)
        if t >= t_call:
            ring = (t - t_call) if t < t_cash else 0
            pop(p, t, t_call, 300, 1110, lambda p: phone(p, 0, 0, 'BROKER', ring))
        if t >= t_cash:
            for i in range(3):
                f = ease_in_out(prog(t, t_cash + i * 0.18, 0.5))
                if 0 < f < 1:
                    p.bill(lerp(620, 330, f), lerp(1000, 1100, f) - 120 * math.sin(f * math.pi), 130, 70, 10)
        if t >= t_sell - 0.4:
            pop(p, t, t_sell - 0.4, 760, 1110, lambda p: p.stock_box(0, 0, 'AMD', 260, 180))
        if t >= t_sell:
            p.x_mark(760, 1110, 120, 0.75, RED, 36, ease_out(prog(t, t_sell, 0.35)))
    v.add(t_keeps, t_also, s6)
    v.cue(t_keeps + 0.1, 'whoosh', 0.5); v.cue(t_call, 'pop')
    for i in range(6): v.cue(t_call + 0.15 + i * 0.12, 'tick', 0.7)
    for i in range(3): v.cue(t_cash + i * 0.18, 'whoosh', 0.4)
    v.cue(t_sell - 0.4, 'pop', 0.7); v.cue(t_sell, 'impact', 0.9)

    # ---------------- S7 interest every day the loan is open
    v.scene(t_also)
    t_int, t_every = A('interest'), A('every day')
    def s7(p, lt, t):
        money_block(p, 220, 640, 300, 240, LOANC, None)
        p.text('LOAN', 370, 720, 'Anton', 60, NAVY); p.text('$1,000', 370, 800, 'Anton', 60, NAVY)
        pop(p, t, t_int, 370, 560, lambda p: p.tag('%', 0, 0, RED, 80, rot=-6, pad=24))
        n = int(max(0, t - t_every) / 0.35) + 1 if t >= t_every else 0
        calendar(p, 790, 760, max(1, min(n, 9)), label='DAY', w=220, h=230)
        for i in range(min(n, 9)):
            ph = clamp((t - t_every - i * 0.35) / 0.6)
            p.coin(300 + (i % 4) * 50, lerp(900, 1240 - (i // 4) * 30, ease_out(ph)), 28)
        pop(p, t, t_every - 0.3, 760, 1200, lambda p: building(p, 0, 0, 260, 170))
    v.add(t_also, T, s7)
    v.cue(t_int, 'pop')
    v.cue(t_every - 0.3, 'pop', 0.7)
    for i in range(9):
        tt = t_every + i * 0.35
        if tt < T - 0.1: v.cue(tt, 'tick', 0.9)

    add_endcard(v, R)
