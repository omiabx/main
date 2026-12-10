"""Storyboards for the five Shorts. Every element is keyed to a spoken word time."""
import json, math
import numpy as np
import skia
from engine import *  # noqa

ROOT = '/home/user/main/xtrades_shorts'


def load_words(key):
    ws = json.load(open(f'{ROOT}/words/{key}.final.json'))
    return [dict(w, start=float(w['start']), end=float(w['end'])) for w in ws if w.get('type', 'word') == 'word']


class Chart:
    def __init__(self, x, y, w, h, pmin, pmax):
        self.x, self.y, self.w, self.h, self.pmin, self.pmax = x, y, w, h, pmin, pmax

    def Y(self, p):
        return self.y + self.h - (p - self.pmin) / (self.pmax - self.pmin) * self.h

    def X(self, f):
        return self.x + f * self.w

    def pts(self, seq):
        """seq of (frac_x, price)"""
        return [(self.X(fx), self.Y(p)) for fx, p in seq]


def level(v, t0, t1, ch, price, color, label, side='left', dashed=True, sfx='draw', z=2, lsize=58, draw=0.45):
    y = ch.Y(price)
    line(v, t0, t1, [(ch.x + 10, y), (ch.x + ch.w, y)], color=color, width=6, draw=draw, dashed=dashed, sfx=sfx, z=z, wobble=0)
    if label:
        lx = ch.x + 26 if side == 'left' else ch.x + ch.w - 10
        f = font('anton', lsize)

        def fn(c, lt, gt):
            a = clamp(lt / 0.25)
            draw_text(c, label, lx, y - 16, f, color, align='left' if side == 'left' else 'right', alpha=a)
        v.add(t0 + 0.15, t1, fn, z + 1)


def calendar(v, t0, t1, text, x, y, size=1.0, rot=4, z=5, top=RED):
    v.cue(t0, 'pop')

    def fn(c, lt, gt):
        k = back_out(lt / 0.3) * size
        c.save(); c.translate(x, y); c.rotate(rot); c.scale(k, k)
        r = skia.Rect.MakeXYWH(-110, -110, 220, 220)
        c.drawRect(r.makeOffset(9, 10), paint(INK, alpha=0.9))
        c.drawRect(r, paint(PAPER))
        c.drawRect(skia.Rect.MakeXYWH(-110, -110, 220, 62), paint(top))
        c.drawRect(r, paint(INK, stroke=5))
        for rx in (-55, 55):
            c.drawLine(rx, -128, rx, -92, paint(INK, stroke=9))
        draw_text(c, text, 0, 75, font('anton', 112), INK)
        c.restore()
    v.add(t0, t1, fn, z)


def box_shape(v, t0, t1, x, y, w, h, label, fill, squash_at=None, z=5, lsize=110):
    """Tall labelled block, optionally squashed flat at squash_at (global time)."""
    v.cue(t0, 'pop')
    if squash_at is not None:
        v.cue(squash_at, 'impact')

    def fn(c, lt, gt):
        k = back_out(lt / 0.3)
        sq = 1.0
        if squash_at is not None and gt >= squash_at:
            q = clamp((gt - squash_at) / 0.25)
            sq = 1 - 0.78 * back_out(q, 1.2)
        hh = h * sq
        c.save(); c.translate(x, y); c.scale(k * (1 + (1 - sq) * 0.25), k)
        r = skia.Rect.MakeXYWH(-w / 2, -hh, w, hh)
        c.drawRect(r.makeOffset(10, 0), paint(INK, alpha=0.9))
        c.drawRect(r, paint(fill))
        c.drawRect(r, paint(INK, stroke=6))
        fs = lsize * (0.55 + 0.45 * sq)
        draw_text(c, label, 0, -hh / 2 + fs * 0.36, font('anton', fs), INK)
        c.restore()
    v.add(t0, t1, fn, z)


def bar(v, t0, t1, x, base, w, h_from, h_to, t_change, color, z=4):
    def fn(c, lt, gt):
        k = ease_out(lt / 0.4)
        hh = h_from * k
        if gt >= t_change:
            hh = h_from + (h_to - h_from) * ease_in_out((gt - t_change) / 0.8)
        r = skia.Rect.MakeXYWH(x - w / 2, base - hh, w, hh)
        c.drawRect(r.makeOffset(8, 0), paint(INK, alpha=0.9))
        c.drawRect(r, paint(color))
        c.drawRect(r, paint(INK, stroke=6))
    v.add(t0, t1, fn, z)
    v.cue(t_change, 'whoosh', 0.8)


def ball(v, t0, t1, x, keys, r=34, color=YELLOW, z=6, bounce_sfx=()):
    """keys: list of (global_t, y). Linear between keys with ease; sfx at bounce times."""
    for bt in bounce_sfx:
        v.cue(bt, 'thump', 0.7)

    def fn(c, lt, gt):
        y = keys[0][1]
        for (ta, ya), (tb, yb) in zip(keys, keys[1:]):
            if ta <= gt <= tb:
                f = (gt - ta) / max(tb - ta, 1e-3)
                f = f * f if yb > ya else 1 - (1 - f) * (1 - f)  # gravity-ish
                y = ya + (yb - ya) * f
                break
            if gt > tb:
                y = yb
        c.drawCircle(x + 6, y + 7, r, paint(INK, alpha=0.9))
        c.drawCircle(x, y, r, paint(color))
        c.drawCircle(x, y, r, paint(INK, stroke=6))
    v.add(t0, t1, fn, z)


def trash(v, t0, t1, x, y, z=3):
    def fn(c, lt, gt):
        k = back_out(lt / 0.3)
        c.save(); c.translate(x, y); c.scale(k, k)
        body = path_from(wobble_points([(-95, 0), (-75, 230), (75, 230), (95, 0)], seed=4, amp=1.2), close=True)
        c.drawPath(body, paint(skia.Color(214, 206, 188)))
        c.drawPath(body, paint(INK, stroke=7))
        for i in range(-2, 3):
            c.drawLine(i * 32, 20, i * 26, 210, paint(INK, stroke=3, alpha=0.5))
        c.drawRect(skia.Rect.MakeXYWH(-110, -26, 220, 26), paint(GREY))
        c.drawRect(skia.Rect.MakeXYWH(-110, -26, 220, 26), paint(INK, stroke=6))
        c.restore()
    v.add(t0, t1, fn, z)
    v.cue(t0, 'pop')


def falling_card(v, t0, t1, text, x, y0, y1, z=6):
    v.cue(t0, 'whoosh')
    f = font('anton', 84)

    def fn(c, lt, gt):
        k = clamp(lt / 0.7)
        y = y0 + (y1 - y0) * k * k
        rot = -6 + 50 * k * k
        a = 1 - clamp((k - 0.85) / 0.15)
        c.save(); c.translate(x, y); c.rotate(rot)
        r = skia.Rect.MakeXYWH(-150, -70, 300, 140)
        c.drawRect(r.makeOffset(8, 9), paint(INK, alpha=0.9 * a))
        c.drawRect(r, paint(GREEN, alpha=a))
        c.drawRect(r, paint(INK, stroke=5, alpha=a))
        draw_text(c, text, 0, 30, f, PAPER, alpha=a)
        c.restore()
    v.add(t0, t1, fn, z)


def clock(v, t0, t1, x, y, h_from, h_to, z=5):
    v.cue(t0, 'pop')

    def fn(c, lt, gt):
        k = back_out(lt / 0.3)
        c.save(); c.translate(x, y); c.scale(k, k)
        c.drawCircle(8, 9, 150, paint(INK, alpha=0.9))
        c.drawCircle(0, 0, 150, paint(PAPER))
        c.drawCircle(0, 0, 150, paint(INK, stroke=8))
        for i in range(12):
            a = i / 12 * 2 * math.pi
            c.drawLine(120 * math.sin(a), -120 * math.cos(a), 136 * math.sin(a), -136 * math.cos(a), paint(INK, stroke=6))
        hr = h_from + (h_to - h_from) * ease_in_out((lt - 0.3) / 1.6)
        ah = hr / 12 * 2 * math.pi
        am = (hr % 1) * 2 * math.pi
        c.drawLine(0, 0, 70 * math.sin(ah), -70 * math.cos(ah), paint(INK, stroke=12))
        c.drawLine(0, 0, 110 * math.sin(am), -110 * math.cos(am), paint(RED, stroke=8))
        c.drawCircle(0, 0, 10, paint(INK))
        c.restore()
    v.add(t0, t1, fn, z)


def xs_row(v, t0, t1, x0, y, n=10, gap=78, dur=0.9, s=0.38, z=7):
    for i in range(n):
        ti = t0 + dur * i / n
        line(v, ti, t1, [(x0 + i * gap - 30 * s * 2, y - 30 * s * 2), (x0 + i * gap + 30 * s * 2, y + 30 * s * 2)], color=RED, width=9, draw=0.08, sfx='tick', z=z, wobble=0)
        line(v, ti + 0.04, t1, [(x0 + i * gap + 30 * s * 2, y - 30 * s * 2), (x0 + i * gap - 30 * s * 2, y + 30 * s * 2)], color=RED, width=9, draw=0.08, sfx=None, z=z, wobble=0)


def shade(v, t0, t1, rect, color, alpha=0.35, z=1, sfx=None):
    if sfx:
        v.cue(t0, sfx)
    x, y, w, h = rect

    def fn(c, lt, gt):
        c.drawRect(skia.Rect.MakeXYWH(x, y, w * ease_out(lt / 0.4), h), paint(color, alpha=alpha))
    v.add(t0, t1, fn, z)


def shares_grid(v, t0, t1, x0, y0, n, cols, cell=46, z=5):
    for i in range(n):
        r, cidx = divmod(i, cols)
        ti = t0 + 0.6 * i / n

        def fn(c, lt, gt, r=r, cidx=cidx):
            k = back_out(lt / 0.2)
            c.save(); c.translate(x0 + cidx * cell, y0 + r * cell); c.scale(k, k)
            rr = skia.Rect.MakeXYWH(-cell * 0.4, -cell * 0.4, cell * 0.8, cell * 0.8)
            c.drawRect(rr, paint(skia.Color(226, 196, 150)))
            c.drawRect(rr, paint(INK, stroke=4))
            c.restore()
        v.add(ti, t1, fn, z)
        if i % 3 == 0:
            v.cue(ti, 'tick', 0.9)


def fan(v, t0, t1, x, y, length, spread, z=3):
    """Cone of possible price paths from a point (expected move)."""
    rng = np.random.default_rng(3)
    for i in range(7):
        end = y - spread + 2 * spread * i / 6
        pts = [(x, y)]
        for k in range(1, 9):
            f = k / 8
            pts.append((x + length * f, y + (end - y) * f + rng.normal(0, 10) * (1 - f) * 2))
        col = GREEN if end < y - 5 else (RED if end > y + 5 else INK)
        line(v, t0 + 0.08 * i, t1, pts, color=col, width=5, draw=0.5, sfx='draw' if i == 0 else None, z=z, wobble=0, alpha=0.85)


# ======================================================================= V1
def v1():
    key = '01_bid_ask'
    words = load_words(key)
    vo = words[-1]['end']
    v = Video(key, words, vo_dur=59.28)
    T = lambda tok, n=1: v.w(tok, n)
    P = v.phrase
    S = [0, P('the bid is') - 0.15, P('say a small') - 0.1, P('if you sell') - 0.1, P('that gap is') - 0.1, P('stocks that trade') - 0.1, P('a limit order') - 0.1, P('join the free') - 0.05]
    # S: hook | bid/ask figures | quote | sell | spread | spy vs small | limit | end
    # Scene 0 hook
    e = S[1]
    tag(v, T('bid'), e, 'BID $9.50', 330, 720, bg=GREEN, size=104, rot=-5)
    tag(v, T('ask'), e, 'ASK $10.00', 720, 930, bg=RED, size=104, rot=4)
    line(v, T('gap'), e, [(380, 800), (420, 880), (560, 905)], color=INK, width=8, draw=0.35, arrow=True, seed=2)
    hero(v, T('costs'), e, '-$0.50', 540, 1210, size=200, color=RED, rot=-3)
    # Scene 1 buyer/seller
    v.cut(S[1]); e = S[2]
    stick(v, S[1] + 0.05, e, 290, 760, s=1.15, head=GREEN, seed=1)
    tag(v, T('pay'), e, '$9.50', 290, 590, bg=GREEN, size=92, rot=-6)
    stick(v, T('ask', 2), e, 790, 760, s=1.15, head=RED, seed=2)
    tag(v, T('take'), e, '$10.00', 790, 590, bg=RED, size=92, rot=5)
    # Scene 2 quote + buy
    v.cut(S[2]); e = S[3]
    card(v, S[2] + 0.05, e, [('BID', 'anton', 96, GREEN, -25, T('bid', 3), 'left'), ('$9.50', 'anton', 96, GREEN, -25, T('bid', 3) + 0.2, 'right'),
                             ('ASK', 'anton', 96, RED, 95, T('ask', 3), 'left'), ('$10.00', 'anton', 96, RED, 95, T('ask', 3) + 0.2, 'right')],
         540, 620, 620, 300, rot=-2)
    card(v, T('buy', 2), e, [('100 x $10.00', 'anton', 92, INK, 32, T('buy', 2) + 0.1, 'center')], 540, 960, 620, 150, rot=2)
    hero(v, T('$1'), e, '$1,000', 540, 1210, size=210, color=INK, rot=-3)
    # Scene 3 sell
    v.cut(S[3]); e = S[4]
    card(v, S[3] + 0.05, e, [('100 x $9.50', 'anton', 92, INK, 32, T('sell') + 0.1, 'center')], 540, 560, 620, 150, rot=-2)
    hero(v, T('$950'), e, '$950', 540, 790, size=190, color=INK, rot=2)
    hero(v, T('$50'), e, '-$50', 540, 1050, size=300, color=RED, rot=-4)
    line(v, T('chart'), e, [(110, 1320), (970, 1320)], color=INK, width=8, draw=0.8, seed=8, sfx='draw', wobble=3.5)
    # Scene 4 spread
    v.cut(S[4]); e = S[5]
    level(v, S[4] + 0.05, e, Chart(100, 600, 880, 500, 9.4, 10.1), 10.0, RED, '$10.00', side='left', dashed=False, lsize=72)
    level(v, S[4] + 0.25, e, Chart(100, 600, 880, 500, 9.4, 10.1), 9.5, GREEN, '$9.50', side='left', dashed=False, lsize=72)
    ch = Chart(100, 600, 880, 500, 9.4, 10.1)
    bracket(v, T('spread'), e, 760, ch.Y(10.0) + 8, ch.Y(9.5) - 8, color=INK, width=8)
    hero(v, T('spread') + 0.3, e, '$0.50', 560, (ch.Y(10.0) + ch.Y(9.5)) / 2, size=130, color=INK, rot=-4, sfx='pop')
    # Scene 5 SPY vs small stock
    v.cut(S[5]); e = S[6]
    panel(v, S[5], e, (0, 400, W, 520), GREEN_TINT)
    panel(v, T('small', 2) - 0.1, e, (0, 920, W, 520), RED_TINT, slide='up')
    tag(v, T('s') if any(w['text'] == 'S' for w in words) else T('spread', 3), e, 'SPY', 250, 560, bg=GREEN, size=110, rot=-5)
    line(v, T('tiny'), e, [(480, 640), (960, 640)], color=INK, width=7, draw=0.3, wobble=0)
    line(v, T('tiny') + 0.1, e, [(480, 664), (960, 664)], color=INK, width=7, draw=0.3, wobble=0, sfx=None)
    hero(v, T('cent'), e, '$0.01', 720, 800, size=150, color=GREEN, rot=-3)
    line(v, T('big'), e, [(480, 1010), (960, 1010)], color=INK, width=7, draw=0.3, wobble=0)
    line(v, T('big') + 0.1, e, [(480, 1250), (960, 1250)], color=INK, width=7, draw=0.3, wobble=0, sfx=None)
    bracket(v, T('big') + 0.3, e, 400, 1016, 1244, color=RED)
    hero(v, T('spreads', 2), e, '$0.50', 230, 1130, size=130, color=RED, rot=-4)
    # Scene 6 limit order ticket
    v.cut(S[6]); e = S[7]
    card(v, S[6] + 0.05, e, [('BUY 100', 'anton', 100, INK, -40, T('limit'), 'left'),
                             ('LIMIT $9.60', 'anton', 100, GREEN, 90, T('pick'), 'left')], 520, 760, 700, 340, rot=-2)
    check(v, T('price', 4), e, 820, 1050, s=1.3)
    end_card(v, S[7])
    return v


# ======================================================================= V2
def v2():
    key = '02_iv_crush'
    words = load_words(key)
    v = Video(key, words, vo_dur=67.81)
    T = lambda tok, n=1: v.w(tok, n)
    P = v.phrase
    S = [0, P('iv stands') - 0.2, P('before earnings nobody') - 0.2, P('say a stock') - 0.2, P('the company reports') - 0.1, P('your call drops') - 0.2,
         P('the surprise is') - 0.15, P('for this trade') - 0.15, P('this happens') - 0.15, P('join the free') - 0.05]
    ch = Chart(110, 560, 860, 640, 94, 110)
    # Scene 0 hook: CALL tag, stock up arrow, -$100
    e = S[1]
    tag(v, 0.05, e, 'CALL', 300, 640, bg=GREEN, size=130, rot=-5)
    hero(v, T('lose'), e, '-$100', 330, 900, size=190, color=RED, rot=-4)
    line(v, T('stock'), e, [(560, 1180), (660, 1060), (740, 1110), (900, 820)], color=GREEN, width=11, draw=0.5, arrow=True, seed=3)
    # Scene 1: IV box (tall), then the expected-move fan
    v.cut(S[1]); e = S[2]
    box_shape(v, S[1] + 0.05, e, 300, 1100, 240, 420, 'IV', YELLOW)
    fan(v, T('measures'), e, 520, 900, 420, 240)
    line(v, T('measures') - 0.3, e, [(470, 960), (500, 930), (520, 900)], color=INK, width=8, draw=0.2, wobble=0, sfx=None)
    # Scene 2: before earnings, nobody knows -> prices pumped
    v.cut(S[2]); e = S[3]
    calendar(v, S[2] + 0.05, e, 'EPS', 760, 620, rot=5)
    stick(v, T('nobody'), e, 300, 640, s=1.1, seed=4, arms='shrug')
    marker_text(v, T('knows'), e, '???', 300, 560, size=90, rot=-4, color=RED)

    def pumped(c, lt, gt):
        k = back_out(lt / 0.3)
        g = 1.0 + 0.5 * ease_out((gt - T('pumped')) / 0.6) if gt >= T('pumped') else 1.0
        c.save(); c.translate(540, 1160); c.rotate(-4); c.scale(k * g, k * g)
        r = skia.Rect.MakeXYWH(-130, -70, 260, 140)
        c.drawRect(r.makeOffset(9, 10), paint(INK, alpha=0.9)); c.drawRect(r, paint(PAPER)); c.drawRect(r, paint(INK, stroke=5))
        draw_text(c, '$5.00', 0, 40, font('anton', 110), GREEN)
        c.restore()
    custom(v, T('option', 2), e, pumped, z=6, sfx='pop')
    v.cue(T('pumped'), 'whoosh')
    # Scene 3: stock $100, pay $5 for $100 call, $500
    v.cut(S[3]); e = S[4]
    axes(v, S[3] + 0.05, e, ch.x, ch.y, ch.w, ch.h)
    line(v, S[3] + 0.3, e, ch.pts([(0.02, 98), (0.15, 99.5), (0.3, 98.8), (0.45, 100)]), color=INK, width=9, draw=0.6, seed=5)
    level(v, T('$100'), e, ch, 100, INK, '$100', side='right')
    tag(v, T('$5'), e, 'CALL $5', 320, 470, bg=GREEN, size=90, rot=-4)
    hero(v, T('$500'), e, '$500', 720, 1340, size=150, color=INK, rot=-3)
    marker_text(v, T('contract') - 0.2, e, 'x100 shares', 290, 1330, size=52, rot=-4)
    # Scene 4: company reports, stock to $103, call $4, -$100
    v.cut(S[4]); e = S[5]
    axes(v, S[4] + 0.05, e, ch.x, ch.y, ch.w, ch.h, sfx=None)
    line(v, S[4] + 0.05, e, ch.pts([(0.02, 98), (0.15, 99.5), (0.3, 98.8), (0.45, 100)]), color=INK, width=9, draw=0.01, seed=5, sfx=None)
    level(v, S[4] + 0.05, e, ch, 100, INK, '$100', side='right', sfx=None)
    line(v, T('up', 3), e, ch.pts([(0.45, 100), (0.62, 103)]), color=GREEN, width=10, draw=0.4, arrow=True, seed=6)
    hero(v, T('$103'), e, '$103', 760, ch.Y(103) - 90, size=120, color=GREEN, rot=-3, sfx='pop')
    v.cut(S[5]); e = S[6]
    card(v, S[5] + 0.05, e, [('CALL', 'anton', 90, INK, -10, None, 'center')], 540, 560, 360, 150, rot=-3)

    def price_swap(c, lt, gt):
        f = font('anton', 200)
        c.save(); c.translate(540, 860); c.rotate(-3)
        draw_text(c, '$5', -170, 70, f, INK)
        if gt >= T('drops'):
            k = clamp((gt - T('drops')) / 0.25)
            c.drawLine(-280, 20, -280 + 220 * k, -10, paint(RED, stroke=16))
        if gt >= T('$4'):
            k = back_out((gt - T('$4')) / 0.3)
            c.save(); c.translate(170, 0); c.scale(k, k); draw_text(c, '$4', 0, 70, f, RED); c.restore()
        c.restore()
    custom(v, S[5] + 0.3, e, price_swap, z=6)
    v.cue(T('drops'), 'whoosh'); v.cue(T('$4'), 'impact')
    hero(v, T('lost'), e, '-$100', 540, 1210, size=230, color=RED, rot=-4)
    # Scene 6: surprise over -> IV squashed
    v.cut(S[6]); e = S[7]
    box_shape(v, S[6] + 0.05, e, 540, 1250, 300, 620, 'IV', YELLOW, squash_at=T('disappears'))
    # Scene 7: break-even $105
    v.cut(S[7]); e = S[8]
    axes(v, S[7] + 0.05, e, ch.x, ch.y, ch.w, ch.h)
    level(v, S[7] + 0.2, e, ch, 100, INK, '$100', side='left')
    level(v, T('$105'), e, ch, 105, GREEN, '$105', side='left', dashed=False)
    shade(v, T('$105') + 0.2, e, (ch.x + 10, ch.y, ch.w - 10, ch.Y(105) - ch.y), GREEN, alpha=0.25)
    card(v, T('strike'), e, [('$100 + $5 = $105', 'anton', 84, INK, 30, T('strike'), 'center')], 540, 1330, 720, 150, rot=-2)
    # Scene 8: Nvidia + check the priced-in move
    v.cut(S[8]); e = S[9]
    tag(v, T('nvidia'), e, 'NVDA', 330, 620, bg=GREEN, size=150, rot=-5)
    calendar(v, T('season'), e, 'EPS', 760, 640, rot=6)
    fan(v, T('check'), e, 300, 1130, 460, 190)

    def magnifier(c, lt, gt):
        k = back_out(lt / 0.3)
        c.save(); c.translate(700, 1120); c.scale(k, k)
        c.drawCircle(0, 0, 120, paint(INK, stroke=12))
        c.drawLine(85, 85, 170, 170, paint(INK, stroke=22))
        c.restore()
    custom(v, T('priced'), e, magnifier, z=7, sfx='pop')
    end_card(v, S[9])
    return v


# ======================================================================= V3
def v3():
    key = '03_expiration'
    words = load_words(key)
    v = Video(key, words, vo_dur=69.30)
    T = lambda tok, n=1: v.w(tok, n)
    P = v.phrase
    S = [0, P('say you own') - 0.2, P('if apple closes') - 0.15, P('one contract covers') - 0.15, P('your broker') - 0.15, P('if apple closes', 2) - 0.15,
         P('this is why') - 0.15, P('selling lets') - 0.15, P('some brokers') - 0.15, P('join the free') - 0.05]
    ch = Chart(110, 560, 860, 680, 188, 216)
    # Scene 0 hook
    e = S[1]
    tag(v, 0.05, e, 'CALL', 310, 620, bg=GREEN, size=130, rot=-5)
    calendar(v, T('expires'), e, 'FRI', 770, 640, rot=6)
    panel(v, T('two'), e, (0, 900, W / 2, 380), GREEN_TINT, slide='side')
    panel(v, T('two') + 0.15, e, (W / 2, 900, W / 2, 380), RED_TINT, slide='side')
    marker_text(v, T('two') + 0.1, e, '1', 270, 1130, size=150, type_on=False, sfx=None)
    marker_text(v, T('two') + 0.25, e, '2', 810, 1130, size=150, type_on=False, sfx=None)
    hero(v, T('$20,000'), e, '$20,000', 540, 1100, size=210, color=RED, rot=-4)
    # Scene 1 own one Apple call
    v.cut(S[1]); e = S[2]
    tag(v, T('apple'), e, 'AAPL', 330, 620, bg=INK, size=140, rot=-5)
    card(v, T('$200'), e, [('$200', 'anton', 140, GREEN, 30, None, 'center'), ('STRIKE', 'anton', 60, INK, 110, None, 'center')], 400, 980, 380, 300, rot=3)
    calendar(v, T('friday'), e, 'FRI', 790, 900, rot=6)
    # Scene 2 closes at $210 -> in the money, $10
    v.cut(S[2]); e = S[3]
    axes(v, S[2] + 0.05, e, ch.x, ch.y, ch.w, ch.h)
    level(v, S[2] + 0.2, e, ch, 200, INK, '$200', side='right')
    line(v, T('closes'), e, ch.pts([(0.02, 196), (0.2, 199), (0.35, 197.5), (0.55, 203), (0.7, 205), (0.85, 210)]), color=GREEN, width=10, draw=0.9, seed=9)
    hero(v, T('$210'), e, '$210', 700, ch.Y(210) - 40, size=110, color=GREEN, rot=-3, sfx='pop')
    shade(v, T('money'), e, (ch.x + 10, ch.Y(210), ch.w - 10, ch.Y(200) - ch.Y(210)), GREEN, alpha=0.3, sfx='whoosh')
    bracket(v, T('worth'), e, 330, ch.Y(210) + 8, ch.Y(200) - 8, color=INK)
    hero(v, T('$10'), e, '$10', 205, (ch.Y(210) + ch.Y(200)) / 2, size=110, color=INK, rot=-4)
    # Scene 3 100 shares -> $1,000
    v.cut(S[3]); e = S[4]
    card(v, S[3] + 0.05, e, [('100 x $10', 'anton', 110, INK, 38, T('covers'), 'center')], 540, 640, 640, 180, rot=-2)
    shares_grid(v, T('100'), e, 300, 860, 100, 12, cell=40)
    hero(v, T('$1,000'), e, '$1,000', 540, 1330, size=180, color=GREEN, rot=-3)
    # Scene 4 auto exercise -> $20,000
    v.cut(S[4]); e = S[5]
    card(v, T('buying'), e, [('BUY 100 AAPL', 'anton', 84, INK, -20, T('buying'), 'center'), ('@ $200', 'anton', 84, INK, 80, T('$200', 2), 'center')], 540, 700, 620, 260, rot=2)
    hero(v, T('$20,000', 2), e, '$20,000', 540, 1000, size=200, color=RED, rot=-3)
    stick(v, T("don't"), e, 540, 1150, s=0.6, seed=6, arms='shrug', head=None)
    # Scene 5 closes at $195 -> worthless, card into trash
    v.cut(S[5]); e = T('money', 3) - 0.1
    axes(v, S[5] + 0.05, e, ch.x, ch.y, ch.w, ch.h)
    level(v, S[5] + 0.2, e, ch, 200, INK, '$200', side='left')
    line(v, T('closes', 2), e, ch.pts([(0.02, 203), (0.2, 201), (0.35, 202), (0.55, 198), (0.7, 199), (0.85, 195)]), color=RED, width=10, draw=0.9, seed=10)
    hero(v, T('$195'), e, '$195', 820, ch.Y(195) + 90, size=110, color=RED, rot=-3, sfx='pop')
    hero(v, T('zero'), e, '$0', 560, 470, size=200, color=RED, rot=-4)
    v.cut(e)
    e2 = S[6]
    hero(v, e + 0.05, e2, '$0', 540, 560, size=200, color=RED, rot=-4, sfx=None)
    trash(v, T('money', 3), e2, 540, 1080, z=8)
    falling_card(v, T('gone') - 0.35, e2, 'CALL', 540, 600, 1100, z=9)
    e = e2
    # Scene 6 sell before the last day
    v.cut(S[6]); e = S[7]
    days = ['MON', 'TUE', 'WED', 'THU', 'FRI']
    for i, d in enumerate(days):
        calendar(v, S[6] + 0.06 * i, e, d, 150 + i * 195, 820, size=0.78, rot=[-4, 3, -2, 4, -3][i])
    line(v, T('sell'), e, [(735 + 125 * math.cos(a), 830 + 150 * math.sin(a)) for a in np.linspace(-2.2, 2 * math.pi - 1.9, 40)], color=GREEN, width=9, draw=0.6, seed=12, wobble=2.5)
    cross(v, T('end', 1), e, 930, 820, s=1.3)
    # Scene 7 take $1,000 vs need $20,000
    v.cut(S[7]); e = S[8]
    tag(v, T('$1,000', 2), e, '+$1,000', 540, 660, bg=GREEN, size=150, rot=-4)
    check(v, T('$1,000', 2) + 0.3, e, 900, 640, s=1.2)
    tag(v, T('$20,000', 3), e, '$20,000', 540, 1040, bg=PAPER, fg=INK, size=150, rot=3)
    cross(v, T('$20,000', 3) + 0.4, e, 540, 1040, s=2.2)
    # Scene 8 broker closes it on the last afternoon
    v.cut(S[8]); e = S[9]
    clock(v, S[8] + 0.05, e, 400, 820, 10.0, 15.5)
    calendar(v, T('last', 2), e, 'FRI', 800, 700, rot=6)
    tag(v, T('trade', 1) - 0.4, e, 'CALL', 680, 1180, bg=GREEN, size=110, rot=-4)
    cross(v, T('close'), e, 680, 1180, s=1.6)
    end_card(v, S[9])
    return v


# ======================================================================= V4
def v4():
    key = '04_support_resistance'
    words = load_words(key)
    v = Video(key, words, vo_dur=62.58)
    T = lambda tok, n=1: v.w(tok, n)
    P = v.phrase
    S = [0, P('support is a') - 0.2, P('say a stock') - 0.2, P('resistance is a') - 0.2, P('say the same') - 0.2, P('people who bought') - 0.15,
         P('when a level') - 0.15, P('many traders') - 0.15, P('treat each') - 0.15, P('join the free') - 0.05]
    ch = Chart(110, 520, 860, 760, 92, 126)
    # Scene 0 hook: zig-zag between floor and ceiling
    e = S[1]
    axes(v, 0.05, e, ch.x, ch.y, ch.w, ch.h)
    level(v, T('support'), e, ch, 100, GREEN, '$100', side='right', dashed=False)
    level(v, T('resistance'), e, ch, 120, RED, '$120', side='right', dashed=False)
    zz = [(0.02, 108), (0.14, 119.6), (0.27, 100.4), (0.42, 119.7), (0.56, 100.3), (0.7, 119.5), (0.84, 100.5), (0.95, 110)]
    line(v, T('prices'), e, ch.pts(zz), color=INK, width=9, draw=2.6, seed=13)
    for bt in (T('stock') + 0.05, T('keeps') + 0.2, T('stopping') + 0.1, T('stopping') + 0.5):
        v.cue(bt, 'tick', 1.0)
    # Scene 1 floor + bouncing ball
    v.cut(S[1]); e = S[2]
    line(v, S[1] + 0.05, e, [(140, 1180), (940, 1180)], color=GREEN, width=16, draw=0.35, wobble=1.5, seed=14)
    b1, b2 = T('where', 2) + 0.1, T('stepping')
    ball(v, S[1] + 0.2, e, 540, [(S[1] + 0.2, 560), (b1, 1146), (b1 + 0.5, 820), (b2, 1146), (b2 + 0.45, 900), (b2 + 0.9, 1146), (e, 1146)],
         bounce_sfx=(b1, b2, b2 + 0.9))
    for i, x in enumerate((300, 780)):
        stick(v, T('buyers') + 0.1 * i, e, x, 1240, s=0.55, head=GREEN, seed=20 + i, arms='up')
    # Scene 2 chart bounces twice at $100 + buy orders
    v.cut(S[2]); e = S[3]
    axes(v, S[2] + 0.05, e, ch.x, ch.y, ch.w, ch.h)
    level(v, T('$100'), e, ch, 100, GREEN, '$100', side='right')
    line(v, S[2] + 0.3, e, ch.pts([(0.02, 116), (0.12, 111), (0.2, 113), (0.34, 100.3)]), color=INK, width=9, draw=T('$100') - S[2] - 0.2, seed=15, sfx=None)
    line(v, T('bounces'), e, ch.pts([(0.34, 100.3), (0.45, 109), (0.52, 106)]), color=INK, width=9, draw=0.5, seed=16, sfx='draw')
    line(v, T('again'), e, ch.pts([(0.52, 106), (0.62, 100.3), (0.75, 110), (0.82, 108)]), color=INK, width=9, draw=0.8, seed=17, sfx='draw')
    for i, (bx, bt) in enumerate(((0.34, T('bounces')), (0.62, T('again') + 0.25))):
        def ring(c, lt, gt, bx=bx):
            k = back_out(lt / 0.3)
            c.drawCircle(ch.X(bx), ch.Y(100.3), 46 * k, paint(GREEN, stroke=7))
        custom(v, bt, e, ring, z=5, sfx='pop')
    for i in range(3):
        tag(v, T('orders') - 0.2 + 0.18 * i, e, 'BUY $100', 280 + i * 250, 1390, bg=GREEN, size=56, rot=[-5, 3, -2][i], padx=20, pady=12)
    # Scene 3 ceiling + ball thrown up
    v.cut(S[3]); e = S[4]
    line(v, S[3] + 0.05, e, [(140, 640), (940, 640)], color=RED, width=16, draw=0.35, wobble=1.5, seed=18)
    h1, h2 = T('sellers') + 0.1, T('showing')
    ball(v, S[3] + 0.3, e, 540, [(S[3] + 0.3, 1300), (h1, 674), (h1 + 0.6, 1150), (h2 + 0.2, 674), (h2 + 0.8, 1300), (e, 1300)],
         bounce_sfx=(h1, h2 + 0.2))
    for i, x in enumerate((300, 780)):
        stick(v, T('sellers') + 0.1 * i, e, x, 380 + 0 * i, s=0.5, head=RED, seed=30 + i, arms='down')
    # Scene 4 three tops at $120
    v.cut(S[4]); e = S[5]
    axes(v, S[4] + 0.05, e, ch.x, ch.y, ch.w, ch.h)
    level(v, T('$120'), e, ch, 120, RED, '$120', side='right')
    path = [(0.02, 104), (0.15, 119.7), (0.25, 110), (0.42, 119.7), (0.52, 109), (0.7, 119.7), (0.85, 106)]
    line(v, S[4] + 0.3, e, ch.pts(path), color=INK, width=9, draw=T('times') - S[4] + 0.4, seed=19, sfx='draw')
    for i, fx in enumerate((0.15, 0.42, 0.7)):
        line(v, T('pushed') + 0.15 * i, e, [(ch.X(fx) + 30, ch.Y(119) + 20), (ch.X(fx) + 50, ch.Y(113))], color=RED, width=8, draw=0.25, arrow=True, wobble=0)
    # Scene 5 bag-holders sell at break-even
    v.cut(S[5]); e = S[6]
    stick(v, S[5] + 0.05, e, 360, 720, s=1.15, head=RED, seed=40, arms='shrug')
    tag(v, T('$120', 2), e, '$120', 360, 520, bg=PAPER, fg=INK, size=90, rot=-4)
    line(v, T('fall'), e, [(620, 640), (700, 860), (760, 1000)], color=RED, width=9, draw=0.5, arrow=True, seed=41)
    tag(v, T('sell'), e, 'SELL $120', 700, 1180, bg=RED, size=90, rot=3)
    # Scene 6 floor breaks and flips to ceiling
    v.cut(S[6]); e = S[7]
    axes(v, S[6] + 0.05, e, ch.x, ch.y, ch.w, ch.h)

    def flipping_level(c, lt, gt):
        y = ch.Y(100)
        col = GREEN
        if gt >= T('become'):
            col = RED
        p = paint(col, stroke=7); p.setPathEffect(skia.DashPathEffect.Make([26, 18], 0))
        c.drawLine(ch.x + 10, y, ch.x + ch.w, y, p)
        draw_text(c, '$100', ch.x + ch.w - 10, y - 16, font('anton', 58), col, align='right')
    custom(v, S[6] + 0.1, e, flipping_level, z=2, sfx='draw')
    v.cue(T('become'), 'pop')
    brk = [(0.02, 112), (0.15, 100.4), (0.25, 106), (0.38, 100.5), (0.5, 96)]
    line(v, S[6] + 0.3, e, ch.pts(brk), color=INK, width=9, draw=T('under') - S[6], seed=21, sfx='draw')
    line(v, T('$100', 3), e, ch.pts([(0.5, 96), (0.62, 99.7), (0.72, 95), (0.9, 93.5)]), color=RED, width=9, draw=1.4, seed=22, sfx=None)
    line(v, T('flips'), e, [(820, 760), (900, 860), (860, 960)], color=INK, width=9, draw=0.35, arrow=True, seed=23)
    def ring2(c, lt, gt):
        c.drawCircle(ch.X(0.62), ch.Y(99.7), 46 * back_out(lt / 0.3), paint(RED, stroke=7))
    custom(v, T('ceiling', 2) - 0.1, e, ring2, z=5, sfx='pop')
    # Scene 7 QQQ lines
    v.cut(S[7]); e = S[8]
    tag(v, T('q-q-q') if any(w['text'].lower() == 'q-q-q' for w in words) else T('lines') + 0.4, e, 'QQQ', 300, 600, bg=INK, size=140, rot=-5)
    qq = Chart(110, 760, 860, 560, 0, 10)
    qpath = [(0.02, 3), (0.1, 6), (0.18, 4.2), (0.28, 8.1), (0.38, 5.4), (0.48, 8.0), (0.58, 4.2), (0.7, 6.5), (0.8, 4.1), (0.95, 7.6)]
    line(v, S[7] + 0.1, e, qq.pts(qpath), color=INK, width=8, draw=0.8, seed=24, sfx='draw')
    line(v, T('draw'), e, [(qq.x, qq.Y(8.05)), (qq.x + qq.w, qq.Y(8.05))], color=RED, width=8, draw=0.4, seed=25, wobble=1.5)
    line(v, T('draw') + 0.4, e, [(qq.x, qq.Y(4.15)), (qq.x + qq.w, qq.Y(4.15))], color=GREEN, width=8, draw=0.4, seed=26, wobble=1.5)
    # Scene 8 zones
    v.cut(S[8]); e = S[9]
    axes(v, S[8] + 0.05, e, ch.x, ch.y, ch.w, ch.h)
    zl, zh = 98.8, 101.2
    shade(v, T('zone'), e, (ch.x + 10, ch.Y(zh), ch.w - 10, ch.Y(zl) - ch.Y(zh)), GREEN, alpha=0.4, sfx='whoosh')
    level(v, S[8] + 0.2, e, ch, 100, GREEN, '', side='right')
    marker_text(v, T('zone') + 0.3, e, '$99 - $101', ch.x + ch.w - 20, ch.Y(zh) - 24, size=52, align='right', rot=0, color=GREEN)
    zp = [(0.02, 114), (0.15, 104), (0.25, 99.2), (0.35, 107), (0.48, 101.0), (0.6, 110), (0.72, 98.9), (0.86, 113)]
    line(v, S[8] + 0.4, e, ch.pts(zp), color=INK, width=9, draw=3.4, seed=27, sfx='draw')
    end_card(v, S[9])
    return v


# ======================================================================= V5
def v5():
    key = '05_one_percent'
    words = load_words(key)
    v = Video(key, words, vo_dur=67.84)
    T = lambda tok, n=1: v.w(tok, n)
    P = v.phrase
    S = [0, P('it says') - 0.2, P('say you want') - 0.2, P('you divide') - 0.15, P('a tighter stop') - 0.15, P('now picture') - 0.15, P('getting back from') - 0.15, P('join the free') - 0.05]
    # Scene 0 hook: 1% hero, losing staircase stopped
    e = S[1]
    hero(v, T('1%'), e, '1%', 540, 760, size=420, color=GREEN, rot=-4)
    stairs = [(150, 1000), (260, 1000), (260, 1080), (380, 1080), (380, 1160), (500, 1160), (500, 1240), (620, 1240), (620, 1320), (760, 1320)]
    line(v, T('losing'), e, stairs, color=RED, width=10, draw=0.8, arrow=True, seed=31)
    line(v, T('account') - 0.2, e, [(840, 1180), (840, 1420)], color=INK, width=18, draw=0.2, wobble=0, sfx='thump')
    # Scene 1 account bar with 1% slice -> $5,000 / $50
    v.cut(S[1]); e = S[2]

    def acct(c, lt, gt):
        k = ease_out(lt / 0.4)
        r = skia.Rect.MakeXYWH(140, 760, 800 * k, 200)
        c.drawRect(r.makeOffset(9, 10), paint(INK, alpha=0.9)); c.drawRect(r, paint(GREEN_TINT)); c.drawRect(r, paint(INK, stroke=6))
        if gt >= T('1%', 2):
            q = ease_out((gt - T('1%', 2)) / 0.3)
            rr = skia.Rect.MakeXYWH(940 - 40 * q, 760, 40 * q, 200)
            c.drawRect(rr, paint(RED)); c.drawRect(rr, paint(INK, stroke=6))
    custom(v, S[1] + 0.05, e, acct, z=4, sfx='whoosh')
    v.cue(T('1%', 2), 'pop')
    hero(v, T('$5,000'), e, '$5,000', 450, 620, size=170, color=INK, rot=-3)
    line(v, T('$50') - 0.4, e, [(920, 980), (880, 1080), (760, 1140)], color=RED, width=8, draw=0.3, arrow=False, seed=32)
    hero(v, T('$50'), e, '$50', 620, 1180, size=200, color=RED, rot=-4)
    # Scene 2 PLTR stop $2 -> 25 shares, stop hit -> -$50
    v.cut(S[2]); e = S[3]
    tag(v, T('palantir'), e, 'PLTR', 300, 560, bg=INK, size=130, rot=-5)
    ch = Chart(110, 720, 860, 560, 94, 104)
    line(v, T('put'), e, [(ch.x, ch.Y(100)), (ch.x + ch.w, ch.Y(100))], color=GREEN, width=8, draw=0.4, wobble=0)
    level(v, T('stop-loss') if any(w['text'].lower() == 'stop-loss' for w in words) else T('put') + 0.4, e, ch, 98, RED, '', side='right')
    bracket(v, T('$2'), e, ch.x + ch.w - 80, ch.Y(100) + 8, ch.Y(98) - 8, color=INK)
    hero(v, T('$2') + 0.2, e, '$2', ch.x + ch.w - 250, ch.Y(99), size=110, color=INK, rot=-3, sfx='pop')
    v.cut(S[3]); e = S[4]
    card(v, S[3] + 0.05, e, [('$50 / $2 = 25', 'anton', 120, INK, 44, T('divide'), 'center')], 540, 600, 760, 190, rot=-2)
    shares_grid(v, T('25'), e, 360, 820, 25, 5, cell=90)
    cross(v, T('hit'), e, 540, 1010, s=3.0)
    hero(v, T('$50', 3), e, '-$50', 540, 1320, size=170, color=RED, rot=-3)
    line(v, T('move'), e, [(720, 1320), (980, 1320)], color=INK, width=9, draw=0.3, arrow=True, wobble=0)
    # Scene 3 tighter stop $1 -> 50 shares
    v.cut(S[4]); e = S[5]
    ch2 = Chart(110, 560, 860, 340, 98, 101)
    line(v, S[4] + 0.05, e, [(ch2.x, ch2.Y(100)), (ch2.x + ch2.w, ch2.Y(100))], color=GREEN, width=8, draw=0.3, wobble=0)
    level(v, T('$1'), e, ch2, 99, RED, '', side='right')
    bracket(v, T('$1') + 0.1, e, ch2.x + ch2.w - 80, ch2.Y(100) + 8, ch2.Y(99) - 8, color=INK)
    hero(v, T('$1') + 0.3, e, '$1', ch2.x + ch2.w - 250, ch2.Y(99.5), size=100, color=INK, rot=-3, sfx='pop')
    card(v, T('buy', 3), e, [('$50 / $1 = 50', 'anton', 120, INK, 44, T('buy', 3), 'center')], 540, 1040, 760, 190, rot=2)
    shares_grid(v, T('50'), e, 220, 1230, 50, 17, cell=38)
    # Scene 4 two traders, ten losses
    v.cut(S[5]); e = S[6]
    stick(v, T('two') - 0.1, e, 290, 580, s=0.7, head=GREEN, seed=50)
    stick(v, T('two') + 0.05, e, 790, 580, s=0.7, head=RED, seed=51)
    xs_row(v, T('10'), e, 190, 850, n=10, gap=78, dur=0.9)
    tag(v, T('1%', 3), e, '1%', 420, 520, bg=GREEN, size=80, rot=-5)
    base = 1420
    bar(v, T('1%', 3) + 0.2, e, 290, base, 220, 420, 380, T('$4,500'), GREEN)
    hero(v, T('$4,500') + 0.4, e, '$4,522', 290, base - 470, size=110, color=GREEN, rot=-3)
    tag(v, T('20%'), e, '20%', 930, 520, bg=RED, size=80, rot=4)
    bar(v, T('20%') + 0.2, e, 790, base, 220, 420, 45, T('$540'), RED)
    hero(v, T('$540') + 0.4, e, '$537', 790, base - 140, size=110, color=RED, rot=-3)
    # Scene 5 recovery math
    v.cut(S[6]); e = S[7]
    tag(v, S[6] + 0.05, e, '$4,522', 300, 620, bg=GREEN, size=96, rot=-5)
    line(v, T('takes'), e, [(300, 1020), (300, 760)], color=GREEN, width=12, draw=0.3, arrow=True, wobble=0)
    hero(v, T('11%'), e, '+11%', 300, 1170, size=170, color=GREEN, rot=-3)
    tag(v, T('getting', 2), e, '$537', 790, 620, bg=RED, size=96, rot=4)
    line(v, T('growing'), e, [(790, 1020), (790, 760)], color=RED, width=12, draw=0.3, arrow=True, wobble=0)
    hero(v, T('nine'), e, 'x9.3', 790, 1170, size=170, color=RED, rot=-3)
    end_card(v, S[7])
    return v


VIDEOS = {'01_bid_ask': v1, '02_iv_crush': v2, '03_expiration': v3, '04_support_resistance': v4, '05_one_percent': v5}
