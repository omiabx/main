from props import *


def build(v: Video, R: Renderer):
    add_chrome(v, R)
    A = v.at; T = v.content_end
    t_azo, t_get, t_has, t_nv = A('One AutoZone'), A('To get'), A('AutoZone has'), A('NVIDIA has')
    t_makes, t_split, t_cmp = A('That makes'), A('A company can'), A('When you compare')

    # ---------------- S1 hook: one share vs the whole company
    v.scene(0)
    t_share = A('share price')
    def s1(p, lt, t):
        pop(p, t, 0.05, 560, 760, lambda p: building(p, 0, 0, 440, 340))
        if t > 0.5:
            k = ease_back(prog(t, 0.5, 0.4))
            c = p.c; c.save(); c.translate(560, 600); c.scale(k, k)
            c.move_to(0, -200); c.line_to(170, -40); p.stroke(INK, 5)
            p.price_tag('$$$', 230, 30, 120, -8)
            c.restore()
        pop(p, t, t_share, 300, 1240, lambda p: p.stock_box(0, 0, 'SHARE', 210, 150))
        pop(p, t, t_share + 0.3, 470, 1300, lambda p: p.price_tag('$', 0, 0, 60, 8))
        if t > A('trick'):
            p.marker('?', 760, 1250, 170, RED, 10, alpha=ease_out(prog(t, A('trick'), 0.3)))
    v.add(0, t_azo, s1)
    v.cue(0.05, 'pop'); v.cue(0.5, 'pop'); v.cue(t_share, 'pop'); v.cue(t_share + 0.3, 'pop', 0.7); v.cue(A('trick'), 'tick')

    # ---------------- S2 AutoZone $3,000 vs Nvidia much cheaper
    v.scene(t_azo)
    t3k, t_less, t_guess = A('3'), A('way less'), A('guess')
    def s2(p, lt, t):
        pop(p, t, t_azo + 0.05, 290, 700, lambda p: p.stock_box(0, 0, 'AZO', 300, 210))
        pop(p, t, t3k, 290, 930, lambda p: p.price_tag('$3,000', 0, 0, 100, -5))
        pop(p, t, A('NVIDIA share'), 790, 700, lambda p: p.stock_box(0, 0, 'NVDA', 300, 210))
        if t >= t_less:
            pop(p, t, t_less, 790, 920, lambda p: p.price_tag('$', 0, 0, 70, 6))
            p.arrow((930, 860), (930, 990), ease_out(prog(t, t_less, 0.3)), RED, 12, 34)
        if t >= t_guess:
            p.stick(250, 1290, 0.95, pose='point')
            k = ease_back(prog(t, A('bigger'), 0.4)) if t >= A('bigger') else 0
            if k:
                c = p.c; c.save(); c.translate(290, 520); c.scale(k, k)
                c.move_to(-90, 50); c.line_to(-90, -30); c.line_to(-45, 10); c.line_to(0, -50); c.line_to(45, 10); c.line_to(90, -30); c.line_to(90, 50); c.close_path(); p.fill(YELLOW)
                c.move_to(-90, 50); c.line_to(-90, -30); c.line_to(-45, 10); c.line_to(0, -50); c.line_to(45, 10); c.line_to(90, -30); c.line_to(90, 50); c.close_path(); p.stroke(INK, 7)
                c.restore()
                p.marker('?', 420, 470, 120, INK, 10)
    v.add(t_azo, t_get, s2)
    v.cue(t_azo + 0.05, 'pop'); v.cue(t3k, 'impact'); v.cue(A('NVIDIA share'), 'pop'); v.cue(t_less, 'whoosh', 0.7); v.cue(t_guess, 'pop', 0.6); v.cue(A('bigger'), 'pop')

    # ---------------- S3 price x shares = market cap (icons only)
    v.scene(t_get)
    t_mul, t_num = A('multiply'), A('number of shares')
    def s3(p, lt, t):
        pop(p, t, t_get + 0.1, 540, 1080, lambda p: building(p, 0, 0, 380, 280))
        pop(p, t, t_mul, 230, 640, lambda p: p.price_tag('$', 0, 0, 90, -6))
        if t >= t_mul + 0.3:
            a = ease_out(prog(t, t_mul + 0.3, 0.2)); p.c.move_to(390, 610); p.c.line_to(450, 670); p.c.move_to(450, 610); p.c.line_to(390, 670); p.stroke(INK, 12, a)
        if t >= t_num:
            n = int(clamp(prog(t, t_num, 0.8)) * 12)
            box_grid(p, 520, 545, 4, 3, 62, 12, n)
        if t >= t_num + 0.6:
            p.arrow((540, 790), (540, 880), ease_out(prog(t, t_num + 0.6, 0.3)), INK, 10, 30)
    v.add(t_get, t_has, s3)
    v.cue(t_get + 0.1, 'pop'); v.cue(t_mul, 'pop'); v.cue(t_mul + 0.3, 'tick')
    for i in range(12): v.cue(t_num + i * 0.8 / 12, 'tick', 0.5)
    v.cue(t_num + 0.6, 'whoosh', 0.6)

    # ---------------- S4 AutoZone: $3,000 x 16M = ~$50B
    v.scene(t_has)
    t16, t_calc, t50 = A('16'), A('3', 2), A('50')
    def s4(p, lt, t):
        p.stock_box(540, 560, 'AZO', 260, 170)
        if t >= t16:
            n = int(clamp(prog(t, t16, 0.9)) * 16)
            box_grid(p, 300, 700, 8, 2, 50, 10, n)
            p.text('16,000,000', 540, 860, 'Anton', 84, INK, alpha=ease_out(prog(t, t16 + 0.3, 0.3)))
        if t >= t_calc:
            s = '$3,000 x 16M'
            n = int(prog(t, t_calc, 1.2) * len(s) + 0.999)
            p.text_partial(s, n, 540, 1030, face='Anton', size=104, color=INK)
        if t >= t50:
            pop(p, t, t50, 540, 1230, lambda p: p.tag('$50B', 0, 0, GREEN, 120, rot=-3))
    v.add(t_has, t_nv, s4)
    v.cue(t16, 'pop')
    for i in range(16): v.cue(t16 + i * 0.9 / 16, 'tick', 0.45)
    for i in range(12): v.cue(t_calc + i * 1.2 / 12, 'tick', 0.8)
    v.cue(t50, 'impact')

    # ---------------- S5 Nvidia: 24B shares -> trillions
    v.scene(t_nv)
    t24, t_low, t_tril = A('24'), A('much lower'), A('trillions')
    def s5(p, lt, t):
        p.stock_box(540, 560, 'NVDA', 260, 170)
        if t >= t24:
            n = int(clamp(prog(t, t24, 1.4)) * 160)
            box_grid(p, 140, 690, 20, 8, 30, 6, n)
            p.text('24,000,000,000', 540, 1010, 'Anton', 84, INK, alpha=ease_out(prog(t, t24 + 0.3, 0.3)))
        pop(p, t, t_low, 880, 560, lambda p: p.price_tag('$', 0, 0, 60, 6))
        if t >= t_tril:
            s = '$1,000,000,000,000+'
            n = int(prog(t, t_tril, 0.9) * len(s) + 0.999)
            p.text_partial(s, n, 540, 1200, face='Anton', size=96, color=GREEN)
    v.add(t_nv, t_makes, s5)
    v.cue(t24, 'pop')
    for i in range(20): v.cue(t24 + i * 1.4 / 20, 'tick', 0.4)
    v.cue(t_low, 'pop', 0.7)
    for i in range(19): v.cue(t_tril + i * 0.9 / 19, 'tick', 0.8)
    v.cue(t_tril + 0.95, 'impact', 0.9)

    # ---------------- S6 size comparison: 50x+
    v.scene(t_makes)
    t_fifty = A('than 50')
    def s6(p, lt, t):
        g = ease_out(prog(lt, 0.1, 0.9))
        R_big = 330 * g; R_small = R_big / math.sqrt(50)
        c = p.c
        c.arc(600, 860, max(R_big, 1), 0, 2 * math.pi); p.fill(GREEN_BG); c.arc(600, 860, max(R_big, 1), 0, 2 * math.pi); p.stroke(INK, 8)
        p.text('NVDA', 600, 860, 'Anton', 110 * g + 1, INK)
        c.arc(185, 1080, max(R_small, 1), 0, 2 * math.pi); p.fill(RED_BG); c.arc(185, 1080, max(R_small, 1), 0, 2 * math.pi); p.stroke(INK, 6)
        p.text('AZO', 185, 1080 + 80, 'Anton', 44, INK, alpha=g)
        pop(p, t, t_fifty, 760, 1300, lambda p: p.marker('50x+', 0, 0, 140, GREEN, -6))
    v.add(t_makes, t_split, s6)
    v.cue(t_makes + 0.1, 'whoosh', 0.6); v.cue(t_fifty, 'impact')

    # ---------------- S7 a split: cheaper shares, same company value
    v.scene(t_split)
    t_sp, t_same = A('split'), A('stays the same')
    def s7(p, lt, t):
        f = ease_in_out(prog(t, t_sp + 0.1, 0.5))
        if f < 1:
            p.stock_box(540, 640, 'STOCK', 260, 180)
            pop(p, t, t_split + 0.1, 540, 820, lambda p: p.price_tag('$100', 0, 0, 80, -4))
        if f > 0:
            for sd in (-1, 1):
                x = 540 + sd * 230 * f
                p.stock_box(x, 640, 'STOCK', 200, 140)
                p.price_tag('$50', x, 800, 70, -4 * sd)
        if t >= t_same:
            pop(p, t, t_same, 540, 1150, lambda p: building(p, 0, 0, 300, 200))
            p.check(800, 1170, 60, GREEN, 20, ease_out(prog(t, t_same + 0.3, 0.3)))
    v.add(t_split, t_cmp, s7)
    v.cue(t_split + 0.1, 'pop'); v.cue(t_sp + 0.1, 'whoosh', 0.8); v.cue(t_same, 'pop'); v.cue(t_same + 0.3, 'tick')

    # ---------------- S8 compare by market cap: balance tips to Nvidia
    v.scene(t_cmp)
    def s8(p, lt, t):
        tilt = 0.32 * ease_back(prog(lt, 0.3, 0.9), 1.4)
        def left(p, x, y):
            p.c.arc(x, y - 30, 32, 0, 2 * math.pi); p.fill(RED_BG); p.c.arc(x, y - 30, 32, 0, 2 * math.pi); p.stroke(INK, 5)
            p.text('AZO', x, y + 75, 'Anton', 48, INK)
        def right(p, x, y):
            p.c.arc(x, y - 105, 105, 0, 2 * math.pi); p.fill(GREEN_BG); p.c.arc(x, y - 105, 105, 0, 2 * math.pi); p.stroke(INK, 6)
            p.text('NVDA', x, y - 105, 'Anton', 58, INK)
        scale_balance(p, 540, 760, tilt, left, right)
    v.add(t_cmp, T, s8)
    v.cue(t_cmp + 0.3, 'whoosh', 0.6); v.cue(t_cmp + 1.1, 'thump', 0.7)

    add_endcard(v, R)
