"""Timelines for the five Shorts. Each build_*() returns a Vid with draw() + sfx events."""
import subprocess
from engine import *
from icons import *

OFF = 0.10   # voice starts 0.1 s in
TAIL = 1.4   # end card hold after last word

def audio_dur(p):
    return float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', p],
                                capture_output=True, text=True).stdout)

class Vid:
    def __init__(self, key, ticker=None):
        self.key = key
        self.words = Words(f'vo/{key}_words.json')
        self.dur = OFF + max(audio_dur(f'vo/{key}.mp3'), self.words.end) + TAIL
        self.ticker = ticker
        self.ev = []
        self.scenes = []   # (t0, fn, step)
        self.end_t = None

    def T(self, phrase, n=1, end=False):
        return self.words.at(phrase, n, end) + OFF

    def sfx(self, kind, t, g=0.0):
        self.ev.append((t, kind, g))
        return t

    def scene(self, t0, step=None):
        def deco(fn):
            self.scenes.append((t0, fn, step))
            self.sfx('thump', t0)
            return fn
        return deco

    def draw(self, c, t):
        cur = None
        for s in self.scenes:
            if t >= s[0]:
                cur = s
        if cur:
            cur[1](c, t)
        if self.end_t is None or t < self.end_t:
            header(c, t, self.dur - t, cur[2] if cur else None, self.ticker)
        if self.end_t is not None:
            end_card(c, t, self.end_t)

    def end(self, t0):
        self.end_t = t0
        self.sfx('thump', t0)
        self.sfx('tick', t0 + 0.35)
        self.sfx('whoosh', t0 + 0.6, -4)

def popat(c, t, t0, x, y, s, fn, d=0.32, rot=0.0):
    k = pop(t, t0, d)
    if k <= 0: return
    c.save(); c.translate(x, y); c.rotate(rot); c.scale(s * k, s * k)
    fn()
    c.restore()

def zig(p0, p1, n, amp, seed):
    r = random.Random(seed)
    pts = []
    for i in range(n + 1):
        f = i / n
        x = lerp(p0[0], p1[0], f); y = lerp(p0[1], p1[1], f)
        if 0 < i < n:
            y += (r.random() - 0.5) * 2 * amp
        pts.append((x, y))
    return pts

# =====================================================================
def build_v1():
    v = Vid('v1_bull_bear', '$SPY')
    T = v.T
    t_bull, t_prices, t_bear, t_down = T('bull'), T('prices'), T('a bear'), T('keep going down')
    v.sfx('tick', t_bull); v.sfx('whoosh', t_prices); v.sfx('tick', t_bear); v.sfx('whoosh', t_down)
    up_pts = zig((470, 840), (960, 520), 7, 40, 3)
    dn_pts = zig((470, 1020), (960, 1340), 7, 40, 4)

    @v.scene(0.0)
    def s1(c, t):
        dashed(c, 90, 930, 990, 930, GREY, 4, 16, 12)
        popat(c, t, t_bull, 280, 700, 1.0, lambda: bull(c, 0, 0, t))
        ink_line(c, up_pts, t, GREEN, 10, eo(prog(t, t_prices, 0.9)), 31)
        popat(c, t, t_bear, 280, 1190, 1.0, lambda: bear(c, 0, 0, t))
        ink_line(c, dn_pts, t, RED, 10, eo(prog(t, t_down, 0.8)), 32)

    t2 = T('the names')
    t_sw, t_up, t_b2, t_swipe = T('swings'), T('up into'), T('bear swipes') - 0.2, T('swipes')
    v.sfx('tick', t2 + 0.15); v.sfx('whoosh', t_up); v.sfx('tick', t_b2); v.sfx('whoosh', t_swipe, 1)

    @v.scene(t2, 'STEP 1 · THE ORIGIN')
    def s2(c, t):
        k = eback(prog(t, t_sw, 0.4))
        popat(c, t, t2 + 0.15, 470, 720 - 50 * k, 1.35, lambda: bull(c, 0, 0, t), rot=-20 * k)
        arrow(c, 830, 860, 830, 470, t, GREEN, 12, eo(prog(t, t_up, 0.4)), 44, 41)
        if t > t_sw:
            for i in range(3):
                a = 1 - prog(t, t_sw + 0.3 + i * 0.05, 0.6)
                ink_line(c, [(300 + i * 60, 560 - i * 20), (330 + i * 60, 500 - i * 20)], t, INK, 5, 1, 60 + i, 1, a)
        kb = eback(prog(t, t_swipe, 0.35))
        popat(c, t, t_b2, 470, 1200, 1.3, lambda: bear(c, 0, 0, t), rot=14 * kb)
        claw_marks(c, 820, 1200, t, eo(prog(t, t_swipe + 0.1, 0.45)))

    t3 = T('wall street')
    t_fall, t_20, t_high = T('fall'), T('20%'), T('last high')
    rise = zig((140, 1160), (560, 560), 6, 30, 11)
    fall = zig((560, 560), (940, 1250), 6, 30, 12)
    v.sfx('whoosh', t3 + 0.1, -4); v.sfx('tick', t3 + 1.0); v.sfx('whoosh', t_fall); v.sfx('impact', t_20); v.sfx('tick', t_high)

    @v.scene(t3, 'STEP 2 · THE RULE')
    def s3(c, t):
        if t > t_20 + 0.5:
            c.drawRect(skia.Rect.MakeLTRB(110, 1040, 970, 1380), fill_paint(LRED, 0.45 * prog(t, t_20 + 0.5, 0.4)))
        ink_line(c, rise, t, INK, 8, eo(prog(t, t3 + 0.1, 1.2)), 51)
        if t > t3 + 1.0:
            star(c, 560, 500, 42, t, GOLD, 52, prog(t, t3 + 1.0, 0.2))
        ink_line(c, fall, t, RED, 9, eo(prog(t, t_fall, 1.0)), 53)
        dashed(c, 110, 1040, 970, 1040, RED, 5, 20, 12, 1, eo(prog(t, t_20, 0.4)))
        hero(c, '-20%', 330, 1170, 150, t, t_20, RED, rot=-4)
        popat(c, t, t_high, 700, 1290, 0.62, lambda: bear(c, 0, 0, t))

    t4 = T('in 2022')
    t_cal, t_sp, t_fell, t_25, t_bm = T('2022'), T('S&P'), T('fell'), T('25%'), T('bear market', 3)
    p22 = zig((150, 820), (930, 1300), 10, 55, 21)
    v.sfx('impact', t_cal, -2); v.sfx('tick', t_sp); v.sfx('whoosh', t_fell); v.sfx('impact', t_25); v.sfx('tick', t_fell + 1.2); v.sfx('tick', t_bm)

    @v.scene(t4, 'STEP 3 · THE PROOF')
    def s4(c, t):
        calendar(c, 250, 610, t, t_cal, 'JAN', '2022')
        card(c, ['S&P 500'], 690, 600, t, t_sp, 74, rot=2)
        ink_line(c, p22, t, RED, 9, eo(prog(t, t_fell, 1.2)), 61)
        if t > t_fell:
            draw_text(c, 'JAN 3', 150, 770, 36, 'courier', INK, 'left', prog(t, t_fell, 0.2))
        if t > t_fell + 1.2:
            draw_text(c, 'OCT 12', 930, 1350, 36, 'courier', INK, 'right', prog(t, t_fell + 1.2, 0.2))
        hero(c, '-25%', 470, 1070, 190, t, t_25, RED, rot=-4)
        popat(c, t, t_bm, 840, 840, 0.55, lambda: bear(c, 0, 0, t))

    t5 = T('in 2020')
    t_c20, t_drop, t_34, t_climb, t_nh, t_aug = T('2020'), T('dropped'), T('34%'), T('climbed'), T('new high'), T('August')
    pre = [(130, 830), (230, 800), (330, 780)]
    crash = zig((330, 780), (520, 1260), 5, 25, 31)
    rec = zig((520, 1260), (900, 740), 8, 35, 32)
    v.sfx('impact', t_c20, -2); v.sfx('whoosh', t_drop); v.sfx('impact', t_34); v.sfx('whoosh', t_climb); v.sfx('tick', t_nh); v.sfx('impact', t_aug, -3)

    @v.scene(t5, 'STEP 4 · THE CRASH')
    def s5(c, t):
        calendar(c, 790, 1220, t, t_c20, 'FEB', '2020', 0.85)
        ink_line(c, pre, t, INK, 8, eo(prog(t, t5 + 0.1, 0.5)), 71)
        ink_line(c, crash, t, RED, 9, eo(prog(t, t_drop, 0.8)), 72)
        if t > t_drop:
            draw_text(c, 'FEB 19', 330, 720, 36, 'courier', INK, 'center', prog(t, t_drop, 0.2))
        if t > t_drop + 0.8:
            draw_text(c, 'MAR 23', 520, 1320, 36, 'courier', INK, 'center', prog(t, t_drop + 0.8, 0.2))
        hero(c, '-34%', 215, 1120, 150, t, t_34, RED, rot=-5)
        dashed(c, 330, 780, 960, 780, GREY, 4, 14, 10, 1, eo(prog(t, t_nh, 0.5)))
        ink_line(c, rec, t, GREEN, 9, eo(prog(t, t_climb, 1.4)), 73)
        if t > t_aug:
            star(c, 900, 735, 44, t, GOLD, 74, prog(t, t_aug, 0.2))
            draw_text(c, 'AUG 18', 880, 660, 40, 'courier', INK, 'center', prog(t, t_aug, 0.2))

    t6 = T('every bear')
    t_nh2 = T('new high', 2)
    rng = random.Random(5)
    lp = []
    dips = [(0.16, 0.10), (0.34, 0.16), (0.52, 0.12), (0.7, 0.2), (0.86, 0.12)]
    for i in range(121):
        f = i / 120
        val = f ** 1.6
        for dc, dd in dips:
            val -= dd * math.exp(-((f - dc) / 0.025) ** 2) * (1 + f)
        lp.append((120 + 830 * f, 1320 - 720 * val + (rng.random() - .5) * 10))
    draw_end = t_nh2 - 0.4
    for dc, dd in dips:
        v.sfx('tick', lerp(t6 + 0.1, draw_end, dc) + 0.05, -2)
    v.sfx('whoosh', t6 + 0.1, -3); v.sfx('impact', t_nh2, -2); v.sfx('whoosh', t_nh2 + 0.1)

    @v.scene(t6, 'STEP 5 · THE PATTERN')
    def s6(c, t):
        f = eio(prog(t, t6 + 0.1, draw_end - t6 - 0.1))
        ink_line(c, lp, t, INK, 8, f, 81, 1.2)
        for j, (dc, dd) in enumerate(dips):
            if f > dc:
                i = int(dc * 120)
                x, y = lp[i]
                ink_line(c, lp[max(0, i - 4):i + 4], t, RED, 10, 1, 90 + j, 1.0)
                popat(c, t, lerp(t6 + 0.1, draw_end, dc) + 0.05, x, y + 85, 0.32, lambda: bear(c, 0, 0, t, seed=400 + j))
        if t > t_nh2:
            star(c, 950, lp[-1][1] - 50, 48, t, GOLD, 95, prog(t, t_nh2, 0.2))
        arrow(c, 760, 760, 900, 560, t, GREEN, 11, eo(prog(t, t_nh2 + 0.1, 0.35)), 40, 96)
        popat(c, t, t_nh2, 860, 1410, 0.7, lambda: stick(c, 0, 0, t, 1, 'cheer', mood='happy'))

    v.end(T('Learn'))
    return v

# =====================================================================
def build_v2():
    v = Vid('v2_itm_otm', '$AAPL')
    T = v.T
    def py(p): return 940 - (p - 200) * 22

    def axis(c, t, t0, apple_pulse=None):
        a = prog(t, t0, 0.25)
        ink_line(c, [(200, 480), (200, 1400)], t, INK, 6, a, 101)
        for p in (180, 190, 200, 210, 220):
            ink_line(c, [(186, py(p)), (214, py(p))], t, INK, 5, a, 102 + p)
            draw_text(c, f'${p}', 170, py(p), 34, 'courier', INK, 'right', a)
        ink_line(c, [(200, py(200)), (960, py(200))], t, INK, 7, eo(prog(t, t0 + 0.2, 0.5)), 110)
        sc = 1.0
        if apple_pulse is not None and t > apple_pulse:
            sc = 1 + 0.25 * math.sin(math.pi * prog(t, apple_pulse, 0.45))
        popat(c, t, t0 + 0.1, 285, 872, 0.55 * sc, lambda: apple_icon(c, 0, 0, t))

    t_in, t_better, t_out, t_not = T('in the money'), T('better'), T('out of'), T('does not')
    v.sfx('tick', t_in + 0.05); v.sfx('tick', t_better); v.sfx('tick', t_out); v.sfx('tick', t_not)

    def check(c, x, y, t, f, col=GREEN):
        ink_line(c, [(x - 40, y), (x - 10, y + 32), (x + 48, y - 40)], t, col, 13, f, 120)

    def xmark(c, x, y, t, f, col=GREY):
        ink_line(c, [(x - 36, y - 36), (x + 36, y + 36)], t, col, 13, clamp(f * 2), 121)
        ink_line(c, [(x + 36, y - 36), (x - 36, y + 36)], t, col, 13, clamp(f * 2 - 1), 122)

    @v.scene(0.0)
    def s1(c, t):
        ticket(c, 470, 720, t, t_in + 0.05, 'ITM', None, 1.2, GREEN, seed=130)
        if t > t_better: check(c, 820, 720, t, eo(prog(t, t_better, 0.35)))
        ticket(c, 470, 1180, t, t_out, 'OTM', None, 1.2, GREY, rot=2, seed=131)
        if t > t_not: xmark(c, 820, 1180, t, eo(prog(t, t_not, 0.4)))

    t2 = T('say apple')
    t_200, t_call, t_strk, t_buy, t_10, t_itm = T('$200'), T('call with'), T('strike'), T('buy at'), T('$10'), T('in the money', 2)
    t_c2, t_s2, t_pay, t_otm = T('$210'), T('strike', 2), T('pay more'), T('out of the money', 2)
    for k, tt in (('tick', t2 + 0.1), ('impact', t_200), ('tick', t_call), ('tick', t_strk), ('whoosh', t_buy), ('impact', t_10 + 0.1),
                  ('impact', t_itm), ('tick', t_c2), ('tick', t_s2), ('whoosh', t_pay), ('impact', t_pay + 0.4), ('impact', t_otm)):
        v.sfx(k, tt, -2 if k == 'impact' and tt in (t_itm, t_otm) else 0)

    @v.scene(t2, 'STEP 1 · THE CALL')
    def s2(c, t):
        axis(c, t, t2)
        card(c, ['$200'], 400, 875, t, t_200, 46, rot=-3, seed=140, pad=22)
        dashed(c, 200, py(190), 640, py(190), GREEN, 5, 18, 10, 1, eo(prog(t, t_strk, 0.4)))
        ticket(c, 800, py(190), t, t_call, 'CALL', '$190', 0.95, seed=141, stamp='ITM', stamp_t=t_itm, stamp_col=GREEN)
        arrow(c, 640, py(190) - 50, 300, py(190) - 10, t, GREEN, 8, eo(prog(t, t_buy, 0.4)), 30, 142, bend=-40)
        if t > t_10:
            bracket_v(c, 570, py(200) + 8, py(190) - 8, t, eo(prog(t, t_10, 0.3)), GREEN, 6, 143, side=-1)
        hero(c, '$10', 470, 1050, 96, t, t_10 + 0.1, GREEN, rot=-4, outline=4, shadow=6)
        dashed(c, 200, py(210), 640, py(210), GREY, 5, 18, 10, 1, eo(prog(t, t_s2, 0.4)))
        ticket(c, 800, py(210), t, t_c2, 'CALL', '$210', 0.95, rot=2, seed=144, stamp='OTM', stamp_t=t_otm, stamp_col=GREY)
        arrow(c, 570, py(200) - 10, 570, py(210) + 14, t, RED, 8, eo(prog(t, t_pay, 0.35)), 26, 145)
        hero(c, '+$10', 470, 775, 72, t, t_pay + 0.4, RED, rot=-4, outline=4, shadow=6)

    t3 = T('puts work')
    t_flip, t_put, t_s3, t_sell, t_ap, t_itm3 = t3 + 0.3, T('put with'), T('strike', 3), T('sell at'), T('apple is at'), T('in the money', 3)
    v.sfx('whoosh', t_flip); v.sfx('tick', t_s3); v.sfx('whoosh', t_sell); v.sfx('tick', t_ap); v.sfx('impact', t_ap + 0.7); v.sfx('impact', t_itm3, -2)

    @v.scene(t3, 'STEP 2 · THE PUT')
    def s3(c, t):
        axis(c, t, t3 - 1.0, apple_pulse=t_ap)
        card(c, ['$200'], 400, 875, t, t3 - 1, 46, rot=-3, seed=140, pad=22)
        p = prog(t, t_flip, 0.6)
        fx = math.cos(math.pi * p)
        top = 'CALL' if p < 0.5 else 'PUT'
        col = INK if p < 0.5 else RED
        dashed(c, 200, py(210), 640, py(210), GREEN, 5, 18, 10, 1, eo(prog(t, t_s3, 0.4)))
        ticket(c, 800, py(210), t, t3, top, '$210', 0.95, col, rot=2, seed=150, flipx=max(0.02, abs(fx)), stamp='ITM', stamp_t=t_itm3, stamp_col=GREEN)
        arrow(c, 640, py(210) - 40, 300, py(210) - 10, t, GREEN, 8, eo(prog(t, t_sell, 0.4)), 30, 151, bend=-40)
        if t > t_ap + 0.5:
            bracket_v(c, 570, py(210) + 8, py(200) - 8, t, eo(prog(t, t_ap + 0.5, 0.3)), GREEN, 6, 152, side=-1)
        hero(c, '+$10', 470, 775, 72, t, t_ap + 0.7, GREEN, rot=-4, outline=4, shadow=6)

    t4 = T('when the strike')
    t_atm = T('at the money')
    v.sfx('tick', t4 + 0.1); v.sfx('impact', t_atm, -2)

    @v.scene(t4, 'STEP 3 · THE MIDDLE')
    def s4(c, t):
        axis(c, t, t4 - 1.0)
        card(c, ['$200'], 400, 875, t, t4 - 1, 46, rot=-3, seed=140, pad=22)
        dashed(c, 200, py(200) + 14, 640, py(200) + 14, BLUE, 5, 18, 10, 1, eo(prog(t, t4 + 0.3, 0.4)))
        ticket(c, 800, py(200) + 60, t, t4 + 0.1, 'CALL', '$200', 0.95, seed=160, stamp='ATM', stamp_t=t_atm, stamp_col=BLUE)

    t5 = T('if an option')
    t_exp, t_zero = T('expires'), T('worth nothing')
    v.sfx('tick', t5 + 0.1); v.sfx('tick', t_exp); v.sfx('impact', t_zero)

    @v.scene(t5, 'STEP 4 · THE CLOCK')
    def s5(c, t):
        popat(c, t, t5 + 0.1, 270, 800, 1.0, lambda: hourglass(c, 0, 0, t, prog(t, t5 + 0.1, t_exp - t5 + 0.3)))
        g = prog(t, t_zero, 0.4)
        ticket(c, 700, 800, t, t5 + 0.1, 'CALL', '$210', 1.0, rot=3, seed=170, stamp='OTM', stamp_t=t5 + 0.1, stamp_col=GREY, grey=g)
        hero(c, '$0', 540, 1180, 230, t, t_zero, RED, rot=-4)

    v.end(T('Learn'))
    return v

# =====================================================================
def build_v3():
    v = Vid('v3_time_decay')
    T = v.T
    tick_ts = [0.45 + 0.38 * i for i in range(9)]
    for tt in tick_ts: v.sfx('tick', tt, -3)
    t_stk = T('stock')
    flat = zig((140, 1150), (940, 1150), 10, 14, 201)
    v.sfx('tick', 0.15); v.sfx('whoosh', t_stk, -4); v.sfx('tick', t_stk + 0.9)

    @v.scene(0.0)
    def s1(c, t):
        n = sum(1 for tt in tick_ts if t >= tt)
        ticket(c, 540, 720, t, 0.1, 'CALL', f'${3.00 - 0.03 * n:.2f}', 1.3, seed=210)
        ink_line(c, flat, t, INK, 8, eo(prog(t, t_stk, 0.9)), 211)
        card(c, ['0.0%'], 800, 1040, t, t_stk + 0.9, 56, rot=3, seed=212)

    t2 = T('traders call')
    t_td = T('time decay')
    v.sfx('tick', t2 + 0.1); v.sfx('tick', t_td)

    @v.scene(t2)
    def s2(c, t):
        popat(c, t, t2 + 0.1, 540, 860, 1.4, lambda: hourglass(c, 0, 0, t, prog(t, t2 + 0.1, 2.6)))
        card(c, ['THETA'], 540, 1240, t, t_td, 80, rot=-3, seed=220)

    t3 = T('think of')
    t_ice, t_melt, t_exp = T('ice cube'), T('melts'), T('expires')
    day_ts = [lerp(t_melt, t_exp + 0.3, i / 5) for i in range(6)]
    v.sfx('tick', t_ice)
    for tt in day_ts: v.sfx('tick', tt, -3)

    @v.scene(t3)
    def s3(c, t):
        melt = 0.5 * eio(prog(t, t_melt, t_exp + 0.4 - t_melt))
        popat(c, t, t_ice, 540, 1330, 1.35, lambda: ice_cube(c, 0, 0, t, melt, 1, label='CALL'))
        n = 1 + sum(1 for tt in day_ts[1:] if t >= tt)
        if t >= t_melt:
            calendar(c, 790, 600, t, t_melt, 'DAY', str(n), 0.8)

    t4 = T('say you buy')
    t_call, t_3, t_30, t_sits = T('call for'), T('$3'), T('30'), T('sits')
    t_2w, t_2, t_expd, t_0 = T('after two weeks'), T('about $2'), T('on expiration'), T('$0')
    for k, tt, g in (('tick', t_call, 0), ('impact', t_3, -2), ('tick', t_30, 0), ('whoosh', t_sits, -4), ('impact', t_2 + 0.35, 0), ('impact', t_0, 0)):
        v.sfx(k, tt, g)
    d1 = [lerp(t_2w + 0.2, t_2w + 1.0, i / 14) for i in range(15)]
    d2 = [lerp(t_expd + 0.2, t_expd + 0.9, i / 16) for i in range(17)]
    for tt in d1 + d2: v.sfx('tick', tt, -6)
    sline = zig((140, 1010), (940, 1010), 12, 12, 241)

    def days_left(t):
        if t < t_2w + 0.2: return 30
        if t < t_expd + 0.2: return 30 - min(14, sum(1 for tt in d1 if t >= tt))
        return 16 - min(16, sum(1 for tt in d2 if t >= tt))

    @v.scene(t4, 'STEP 1 · THE EXAMPLE')
    def s4(c, t):
        val = '$3.00'
        if t >= t_2 + 0.35: val = '$2.00'
        if t >= t_0: val = '$0.00'
        ticket(c, 330, 620, t, t_call, 'CALL', val, 0.9, seed=240)
        calendar(c, 800, 620, t, t_30, 'DAYS', str(days_left(t)), 0.85)
        dashed(c, 140, 1010, 940, 1010, GREY, 4, 16, 10, 1, eo(prog(t, t_sits, 0.4)))
        ink_line(c, sline, t, INK, 8, eo(prog(t, t_sits, 1.0)), 242)
        melt = 0.0
        if t > t_2w + 0.2: melt = 0.33 * eio(prog(t, t_2w + 0.2, 0.9))
        if t > t_expd + 0.2: melt = lerp(0.33, 1.0, eio(prog(t, t_expd + 0.2, 0.8)))
        lab = '$3' if t < t_2 + 0.35 else ('$2' if t < t_0 else '')
        popat(c, t, t_3, 540, 1410, 0.75, lambda: ice_cube(c, 0, 0, t, melt, 1, label=lab))
        hero(c, '$2', 540, 830, 150, t, t_2 + 0.35, INK, out_t=t_expd, rot=-4)
        hero(c, '$0', 540, 830, 170, t, t_0, RED, rot=-4)

    t5 = T('the melting')
    t_lw, t_fast = T('last week'), T('fastest')
    def X(d): return 170 + (30 - d) / 30 * 770
    def Y(val): return 1300 - val / 3 * 640
    curve = [(X(d), Y(3 * math.sqrt(d / 30))) for d in np.linspace(30, 0, 61)]
    v.sfx('whoosh', t5 + 0.2, -3); v.sfx('tick', t5 + 1.6); v.sfx('tick', t_lw); v.sfx('impact', t_fast, -2)

    @v.scene(t5, 'STEP 2 · THE CURVE')
    def s5(c, t):
        a = prog(t, t5, 0.2)
        ink_line(c, [(170, 600), (170, 1300), (950, 1300)], t, INK, 6, a, 251)
        for d in (30, 23, 7, 0):
            draw_text(c, str(d), X(d), 1345, 36, 'courier', INK, 'center', a)
        draw_text(c, 'DAYS LEFT', 560, 1395, 30, 'courier', INK, 'center', a)
        draw_text(c, '$3', 150, Y(3), 36, 'courier', INK, 'right', a)
        draw_text(c, '$0', 150, Y(0), 36, 'courier', INK, 'right', a)
        if t > t_lw:
            poly = [(X(7), 1300)] + [p for p in curve if p[0] >= X(7) - 1] + [(X(0), 1300)]
            c.drawPath(wobble_path(poly, 1.0, 5, closed=True, dens=False), fill_paint(LRED, 0.6 * prog(t, t_lw, 0.3)))
        ink_line(c, curve, t, RED, 10, eio(prog(t, t5 + 0.2, 1.6)), 252)
        card(c, ['-$1.55'], 430, 1110, t, t5 + 1.6, 64, rot=-3, seed=253)
        card(c, ['-$1.45'], 830, 700, t, t_lw, 64, rot=3, seed=254, col=RED)
        if t > t_fast:
            ink_circle(c, X(3), Y(3 * math.sqrt(3 / 30)), 115, t, None, RED, 6, 255, frac=eo(prog(t, t_fast, 0.4)))

    t6 = T('this is why')
    t_up, t_lose = T('go up'), T('lose money')
    up = zig((140, 1080), (500, 1000), 6, 14, 261)
    v.sfx('whoosh', t_up, -4); v.sfx('impact', t_up + 0.3, -3); v.sfx('impact', t_lose); v.sfx('tick', t_lose + 0.5)

    @v.scene(t6, 'STEP 3 · THE TRAP')
    def s6(c, t):
        ink_line(c, up, t, GREEN, 9, eo(prog(t, t_up, 0.5)), 262)
        card(c, ['XYZ', '+1%'], 320, 760, t, t_up + 0.3, 70, rot=-3, seed=263, text_cols=[INK, GREEN])
        ticket(c, 760, 760, t, t_lose, 'CALL', '-12%', 0.85, seed=264)
        popat(c, t, t_lose + 0.5, 760, 1350, 0.9, lambda: stick(c, 0, 0, t, 1, 'shrug', mood='sad'))
        if t > t_lose + 0.5:
            draw_text(c, '?', 840, 1030, 90, 'anton', RED, alpha=prog(t, t_lose + 0.6, 0.2))

    v.end(T('Learn'))
    return v

# =====================================================================
def build_v4():
    v = Vid('v4_volume')
    T = v.T
    t_day = T('one day')
    cnt_ts = [0.1 + 0.12 * i for i in range(int((t_day + 0.2) / 0.12))]
    for tt in cnt_ts: v.sfx('tick', tt, -7)
    v.sfx('tick', t_day + 0.1); v.sfx('tick', t_day + 0.25)

    @v.scene(0.0)
    def s1(c, t):
        f = eo(prog(t, 0.1, t_day + 0.1))
        n = int(48213907 * f)
        draw_text(c, f'{n:,}', 540, 860, 150, 'anton', INK, shadow=7, shadow_col=skia.Color(150, 146, 138), rot=-3)
        card(c, ['9:30 AM'], 310, 1140, t, t_day + 0.1, 64, rot=-4, seed=301)
        card(c, ['4:00 PM'], 770, 1140, t, t_day + 0.25, 64, rot=3, seed=302)
        arrow(c, 440, 1145, 630, 1145, t, INK, 7, eo(prog(t, t_day + 0.2, 0.3)), 24, 303)

    t2 = T('every time')
    t_p, t_sell, t_buy, t_one = T('one person'), T('sells'), T('buys'), T('by one')
    v.sfx('tick', t_p); v.sfx('tick', T('someone')); v.sfx('whoosh', t_sell); v.sfx('whoosh', t_buy, -4); v.sfx('impact', t_one)

    @v.scene(t2)
    def s2(c, t):
        popat(c, t, t_p, 210, 1330, 1.0, lambda: stick(c, 0, 0, t, 1, 'point'))
        popat(c, t, T('someone'), 870, 1330, 1.0, lambda: stick(c, 0, 0, t, 1, 'stand', mood='happy'))
        f = eio(prog(t, t_sell, t_buy - t_sell + 0.3))
        if t > t_sell:
            share_doc(c, lerp(330, 760, f), 1000 - 120 * math.sin(math.pi * f), t, 0.9)
        g = eio(prog(t, t_buy, 0.9))
        if t > t_buy:
            coin(c, lerp(760, 330, g), 1180 + 80 * math.sin(math.pi * g), 34, t)
        num = '1' if t >= t_one else '0'
        hero(c, num, 540, 640, 260, t if t < t_one else t, t2 + 0.1 if t < t_one else t_one, INK if t < t_one else GREEN, rot=-3)

    t3 = T('on most')
    t_bars, t_bot = T('little bars'), T('bottom')
    rng = random.Random(9)
    candles = []
    pv = 760
    for i in range(14):
        o = pv; cl = o + rng.uniform(-60, 55); hi = min(o, cl) - rng.uniform(10, 40); lo = max(o, cl) + rng.uniform(10, 40)
        candles.append((o, cl, hi, lo, rng.uniform(60, 220))); pv = cl
    bar_ts = [lerp(t3 + 0.3, t_bars, i / 13) for i in range(14)]
    for tt in bar_ts: v.sfx('tick', tt, -4)
    v.sfx('impact', t_bot, -4)

    def chart(c, t, t0, hl=None):
        for i, (o, cl, hi, lo, vol) in enumerate(candles):
            x = 150 + i * 56
            a = prog(t, t0, 0.15)
            if a <= 0: continue
            col = GREEN if cl < o else RED
            ink_line(c, [(x + 18, hi), (x + 18, lo)], t, INK, 4, 1, 310 + i, 0.6, a)
            ink_rect(c, x, min(o, cl), 36, max(6, abs(cl - o)), t, col, INK, 3, 330 + i, 0, a)

    @v.scene(t3)
    def s3(c, t):
        chart(c, t, t3)
        for i, (o, cl, hi, lo, vol) in enumerate(candles):
            if t >= bar_ts[i]:
                hl = t > t_bot
                bar(c, 150 + i * 56, 1360, 36, vol * eo(prog(t, bar_ts[i], 0.2)), t, GOLD if hl else TAN, 350 + i)
        if t > t_bot:
            ink_rect(c, 125, 1100, 830, 290, t, None, RED, 6, 370, 0, prog(t, t_bot, 0.2))

    t4 = T('say a stock')
    t_1m, t_5m, t_jump, t_8 = T('1 million'), T('5 million'), T('jumps'), T('8%')
    for k, tt, g in (('tick', t4 + 0.2, -2), ('impact', t_1m, -1), ('whoosh', t_5m, -4), ('impact', t_5m + 0.4, 0), ('whoosh', t_jump, 0), ('impact', t_8, 0)):
        v.sfx(k, tt, g)
    price = zig((140, 800), (790, 800), 11, 16, 401)

    def vol_scene(c, t, t0, big_t, big_h, big_label, jump_t, pct_t, fade_t=None):
        for i in range(12):
            bar(c, 140 + i * 56, 1380, 38, 90 + 6 * math.sin(i * 1.7), t, TAN, 410 + i, prog(t, t0 + 0.05 * i, 0.15))
        dashed(c, 120, 1290, 900, 1290, INK, 4, 14, 8, 1, prog(t, t0 + 0.6, 0.4))
        card(c, ['AVG 1M'], 260, 1200, t, t0 + 0.6 if t_1m < t0 else t_1m, 46, rot=-3, seed=430)
        if t > big_t:
            bar(c, 840, 1380, 70, big_h * eback(prog(t, big_t, 0.5)), t, GREEN, 431)
        if t > big_t + 0.4:
            hero(c, big_label, 875, 1380 - big_h - 70, 92, t, big_t + 0.4, GREEN if big_h > 200 else GREY, rot=-3, outline=4, shadow=6)
        ink_line(c, price, t, INK, 8, eo(prog(t, t0, 0.6)), 432)
        jump = [(790, 800), (830, 710), (870, 600), (910, 510)]
        ink_line(c, jump, t, GREEN, 10, eo(prog(t, jump_t, 0.35)), 433)
        hero(c, '+8%', 600, 560, 140, t, pct_t, GREEN, rot=-4)
        if fade_t:
            fade = [(910, 510), (930, 600), (945, 720), (960, 810)]
            ink_line(c, fade, t, RED, 10, eo(prog(t, fade_t, 0.5)), 434)

    @v.scene(t4, 'STEP 1 · THE EXAMPLE')
    def s4(c, t):
        vol_scene(c, t, t4 + 0.2, t_5m, 450, '5M', t_jump, t_8)

    t5 = T('that much')
    t_lot = T('a lot of')
    crowd = [(x, y) for y in (1190, 1390) for x in (160, 310, 460, 610, 760, 910)]
    cts = [lerp(t_lot, t_lot + 1.1, i / 11) for i in range(12)]
    for tt in cts: v.sfx('tick', tt, -4)
    v.sfx('whoosh', T('behind')); v.sfx('impact', T('seriously'), -3)

    @v.scene(t5)
    def s5(c, t):
        ink_rect(c, 440, 520, 200, 330, t, GREEN, INK, 6, 450, 10, prog(t, t5 + 0.1, 0.2))
        ink_line(c, [(540, 470), (540, 520)], t, INK, 6, 1, 451, 1, prog(t, t5 + 0.1, 0.2))
        ink_line(c, [(540, 850), (540, 900)], t, INK, 6, 1, 452, 1, prog(t, t5 + 0.1, 0.2))
        for i, (x, y) in enumerate(crowd):
            popat(c, t, cts[i], x, y, 0.55, lambda: stick(c, 0, 0, t, 1, 'cheer' if i % 2 else 'up', mood='happy', seed=460 + i))
        arrow(c, 790, 800, 790, 520, t, GREEN, 11, eo(prog(t, T('behind'), 0.35)), 36, 470)
        hero(c, '5M', 270, 690, 120, t, T('seriously'), GREEN, rot=-4)

    t6 = T('if the same')
    t_j2, t_200k, t_few, t_fade = T('jump'), T('200,000'), T('very few'), T('fade')
    v.sfx('whoosh', t_j2); v.sfx('impact', t_j2 + 0.3, -3); v.sfx('whoosh', t_200k - 0.2, -6); v.sfx('impact', t_200k + 0.3); v.sfx('tick', t_few); v.sfx('tick', t_few + 0.25); v.sfx('whoosh', t_fade); v.sfx('impact', t_fade + 0.3, -4)

    @v.scene(t6, 'STEP 2 · THE FAKEOUT')
    def s6(c, t):
        vol_scene(c, t, t6 - 2.0, t_200k - 0.2, 18, '200K', t_j2, t_j2 + 0.3, t_fade)
        popat(c, t, t_few, 560, 1215, 0.42, lambda: stick(c, 0, 0, t, 1, 'stand', seed=480))
        popat(c, t, t_few + 0.25, 640, 1215, 0.42, lambda: stick(c, 0, 0, t, 1, 'shrug', seed=481))
        if t > t_fade + 0.3:
            draw_text(c, '-8%', 860, 900, 70, 'anton', RED, outline=3, shadow=5, alpha=prog(t, t_fade + 0.3, 0.2), rot=-4)

    t7 = T('many traders')
    t_chk = T('check volume')
    v.sfx('whoosh', t_chk); v.sfx('tick', t_chk + 0.5)

    @v.scene(t7)
    def s7(c, t):
        for i in range(12):
            h = 90 + 6 * math.sin(i * 1.7)
            bar(c, 140 + i * 56, 1380, 38, h, t, TAN, 410 + i)
        bar(c, 840, 1380, 70, 450, t, GREEN, 431)
        k = eo(prog(t, t_chk, 0.6))
        magnifier(c, lerp(1200, 875, k), lerp(600, 1040, k), t, 1.2)
        if t > t_chk + 0.5:
            check_pts = [(260, 700), (320, 770), (440, 610)]
            ink_line(c, check_pts, t, GREEN, 16, eo(prog(t, t_chk + 0.5, 0.35)), 490)

    v.end(T('Learn'))
    return v

# =====================================================================
def build_v5():
    v = Vid('v5_risk')
    T = v.T
    BX, BW, BB, BH = 380, 300, 1380, 760
    t_1, t_2 = T('1%'), T('2%')
    v.sfx('tick', 0.15); v.sfx('tick', 0.35); v.sfx('impact', t_1); v.sfx('impact', t_2)

    def acct(c, t, t0, x=BX, frac=1.0, risk=0.0, label=None):
        h = BH * frac
        if pop(t, t0, 0.3) <= 0: return
        k = eo(prog(t, t0, 0.4))
        bar(c, x, BB, BW, h * k, t, LGREEN, 501, 1.0, 10)
        if risk > 0 and k >= 1:
            rh = max(8, BH * risk)
            ink_rect(c, x, BB - h, BW, rh, t, RED, INK, 4, 502, 0)
        if label:
            draw_text(c, label, x + BW / 2, BB - h * k / 2, 96, 'anton', INK, rot=-90 if False else 0)

    @v.scene(0.0)
    def s1(c, t):
        popat(c, t, 0.15, 190, 1380, 1.0, lambda: stick(c, 0, 0, t, 1, 'point', mood='happy'))
        r = 0.0
        if t > t_1: r = 0.01
        if t > t_2: r = 0.02
        acct(c, t, 0.35, risk=r)
        if t > t_1:
            arrow(c, 810, 760, 700, BB - BH + 6, t, RED, 7, eo(prog(t, t_1, 0.3)), 26, 510)
        hero(c, '1%', 850, 860, 130, t, t_1, RED, rot=-4)
        hero(c, '2%', 850, 1040, 130, t, t_2, RED, rot=-4)

    t2 = T('say you have')
    t_5k, t_50, t_most = T('$5,000'), T('$50'), T('the most')
    v.sfx('tick', t2 + 0.1); v.sfx('impact', t_5k); v.sfx('impact', t_50); v.sfx('impact', t_most + 0.3, -2)

    @v.scene(t2, 'STEP 1 · THE MATH')
    def s2(c, t):
        acct(c, t, t2 + 0.1, risk=0.01 if t > t_50 else 0.0)
        if t > t_5k: draw_text(c, '$5,000', 530, 1000, 96, 'anton', INK, scale=pop(t, t_5k, 0.3), rot=-3)
        card(c, ['1% = $50'], 800, 600, t, t_50, 62, rot=4, seed=520)
        if t > t_50:
            arrow(c, 760, 660, 690, BB - BH + 4, t, RED, 7, eo(prog(t, t_50 + 0.1, 0.3)), 24, 521)
        hero(c, '-$50', 830, 860, 120, t, t_most + 0.3, RED, rot=-4)

    t3 = T('you can still')
    t_more, t_1k, t_sl, t_5p, t_falls, t_lose = T('more than $50'), T('$1,000'), T('stop loss'), T('5%'), T('falls'), T('lose $50')
    for k, tt, g in (('tick', t_more + 0.2, 0), ('impact', t_1k, 0), ('whoosh', t_1k + 0.2, -5), ('tick', t_sl, 0), ('impact', t_5p, -2), ('whoosh', t_falls, 0), ('thump', t_falls + 0.6, -2), ('impact', t_lose, 0)):
        v.sfx(k, tt, g)
    entry = zig((140, 760), (600, 760), 8, 22, 531)
    drop = zig((600, 760), (900, 1000), 4, 16, 532)

    @v.scene(t3, 'STEP 2 · THE SETUP')
    def s3(c, t):
        card(c, ['$50+'], 540, 620, t, t_more + 0.2, 70, rot=-3, seed=530, out_t=t_1k - 0.1)
        card(c, ['$1,000'], 300, 600, t, t_1k, 80, rot=-3, seed=533)
        ink_line(c, entry, t, INK, 8, eo(prog(t, t_1k + 0.2, 0.9)), 534)
        dashed(c, 140, 1000, 960, 1000, RED, 5, 18, 10, 1, eo(prog(t, t_sl, 0.4)))
        hero(c, '-5%', 700, 1075, 90, t, t_5p, RED, rot=-3, outline=4, shadow=6)
        ink_line(c, drop, t, RED, 9, eo(prog(t, t_falls, 0.6)), 535)
        if t > t_falls + 0.6:
            k = eback(prog(t, t_falls + 0.6, 0.3))
            c.save(); c.translate(900, 1000); c.scale(k, k)
            ink_line(c, [(-26, -26), (26, 26)], t, RED, 10, 1, 536); ink_line(c, [(26, -26), (-26, 26)], t, RED, 10, 1, 537)
            c.restore()
        card(c, ['$1,000 x 5% = -$50'], 540, 1240, t, t_lose, 66, rot=2, seed=538)

    t4 = T('with this rule')
    t_10, t_10p = T('10 losing'), T('10%')
    chip_ts = [lerp(t_10, t_10p - 0.2, i / 9) for i in range(10)]
    for tt in chip_ts: v.sfx('tick', tt, -2)
    v.sfx('impact', t_10p); v.sfx('tick', t_10p + 0.5)

    @v.scene(t4, 'STEP 3 · THE STREAK')
    def s4(c, t):
        n = sum(1 for tt in chip_ts if t >= tt)
        frac = 0.99 ** n
        acct(c, t, t4 - 1, x=150, frac=frac)
        for i in range(10):
            if t >= chip_ts[i]:
                x = 560 + (i % 5) * 92; y = 720 + (i // 5) * 110
                k = eback(prog(t, chip_ts[i], 0.25))
                c.save(); c.translate(x, y); c.scale(k, k)
                ink_circle(c, 0, 0, 40, t, LRED, INK, 4, 540 + i)
                draw_text(c, '-1%', 0, 0, 34, 'anton', RED)
                c.restore()
        hero(c, '-9.6%', 740, 1120, 150, t, t_10p, RED, rot=-4)
        if t > t_10p + 0.5:
            draw_text(c, '$4,522', 300, BB - BH * frac + 70, 64, 'anton', INK, alpha=prog(t, t_10p + 0.5, 0.2))

    t5 = T('if you risk')
    t_1250, t_four, t_wipe = T('$1,250'), T('four'), T('wipe')
    loss_ts = [t_four + 0.05 + i * 0.42 for i in range(4)]
    v.sfx('impact', t_1250)
    for tt in loss_ts: v.sfx('thump', tt, 1); v.sfx('whoosh', tt + 0.02, -6)
    v.sfx('impact', t_wipe + 0.2, 2); v.sfx('tick', t_wipe + 0.6)

    @v.scene(t5, 'STEP 4 · THE DANGER')
    def s5(c, t):
        n = sum(1 for tt in loss_ts if t >= tt)
        acct(c, t, t5 - 1, x=150, frac=max(0.0, 1 - 0.25 * n))
        for i in range(4):
            if t >= loss_ts[i]:
                f = eo(prog(t, loss_ts[i], 0.5))
                y0 = BB - BH * (1 - 0.25 * i) + BH * 0.125
                x = lerp(300, 800, f); y = lerp(y0, 1330 - i * 95, f)
                ink_rect(c, x - 70, y - 40, 140, 80, t, LRED, INK, 4, 560 + i, 6, 1 - 0.5 * prog(t, t_wipe + 0.2, 0.3))
        card(c, ['-$1,250'], 730, 620, t, t_1250, 80, rot=3, seed=570, col=RED)
        hero(c, '$0', 620, 880, 240, t, t_wipe + 0.2, RED, rot=-4)
        popat(c, t, t_wipe + 0.6, 300, 1380, 0.9, lambda: stick(c, 0, 0, t, 1, 'head', mood='sad'))

    v.end(T('Learn'))
    return v

BUILDERS = {'v1_bull_bear': build_v1, 'v2_itm_otm': build_v2, 'v3_time_decay': build_v3, 'v4_volume': build_v4, 'v5_risk': build_v5}
