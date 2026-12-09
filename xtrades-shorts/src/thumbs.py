"""Thumbnails: one huge idea and a BULLISH/BEARISH stamp, no ticker (the stock in each video is only an example)."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from props import *
import v04_time_decay as v4


def t_stop_loss(p):
    ch = Chart(150, 930, 700, 1140, 280, 430)
    ch.axes(p)
    ys = ch.y(360)
    p.dashed(ch.x0 - 20, ys, ch.x1 + 10, RED, 9)
    p.price_tag('$360', 330, ys + 75, 64, -4, RED)
    pts = ch.path([(0, 380), (0.15, 400), (0.28, 392), (0.42, 410), (0.55, 398), (0.68, 372), (0.8, 330), (0.92, 300), (1.0, 288)])
    p.polyline(pts, 1.0, RED, 16)
    p.arrow(pts[-2], pts[-1], 1.0, RED, 16, 44)
    p.price_tag('$400', 290, ch.y(400) - 80, 64, -5)
    # sell point where the line crosses the stop
    xc = ch.x(0.7)
    p.c.arc(xc, ys, 26, 0, 2 * math.pi); p.fill(YELLOW); p.c.arc(xc, ys, 26, 0, 2 * math.pi); p.stroke(INK, 7)
    p.marker('-10%', 540, 420, 300, RED, -6)
    p.stamp('BEARISH', 540, 1330, RED, 120, -8)


def t_market_cap(p):
    c = p.c
    c.arc(610, 700, 370, 0, 2 * math.pi); p.fill(GREEN_BG); c.arc(610, 700, 370, 0, 2 * math.pi); p.stroke(INK, 9)
    p.marker('50x', 610, 710, 320, GREEN, -6)
    c.arc(190, 1040, 62, 0, 2 * math.pi); p.fill(RED_BG); c.arc(190, 1040, 62, 0, 2 * math.pi); p.stroke(INK, 6)
    p.price_tag('$3,000', 250, 1160, 70, -5)
    p.stamp('BULLISH', 640, 1320, GREEN, 120, -8)


def t_bull_bear(p):
    c = p.c
    c.rectangle(80, 320, 920, 420); p.fill(GREEN_BG, 0.85)
    c.rectangle(80, 740, 920, 420); p.fill(RED_BG, 0.85)
    c.rectangle(80, 320, 920, 840); p.stroke(INK, 8)
    bull(p, 270, 520, 0.8, GREEN, 1.0)
    bear(p, 800, 1000, 0.8, RED)
    p.arrow((800, 660), (800, 390), 1.0, GREEN, 18, 48)
    p.arrow((280, 820), (280, 1090), 1.0, RED, 18, 48)
    p.tag('20%', 540, 750, WHITE, 220, rot=-4, fg=INK, pad=40)
    p.stamp('BULLISH', 540, 1310, GREEN, 120, -8)


def t_time_decay(p):
    v4.ice(p, 320, 600, 0.12)
    p.price_tag('$300', 320, 360, 100, -6)
    p.arrow((520, 640), (650, 640), 1.0, RED, 16, 44)
    p.marker('$0', 850, 640, 300, RED, -6)
    calendar(p, 540, 1020, '30', 'DAYS', 250, 260, RED)
    p.stamp('BEARISH', 540, 1310, RED, 120, -8)


def t_margin(p):
    p.marker('-50%', 540, 620, 320, RED, -6)
    p.price_tag('$1,000', 290, 960, 90, -5)
    p.arrow((510, 960), (640, 960), 1.0, RED, 14, 40)
    p.price_tag('$500', 810, 960, 90, 4, RED)
    p.stamp('BEARISH', 540, 1250, RED, 120, -8)


THUMBS = dict(_01_stop_loss=t_stop_loss, _02_market_cap=t_market_cap, _03_bull_vs_bear=t_bull_bear, _04_time_decay=t_time_decay, _05_margin=t_margin)

if __name__ == '__main__':
    R = Renderer()
    os.makedirs(os.path.join(ROOT, 'thumbs'), exist_ok=True)
    for key, fn in THUMBS.items():
        name = key[1:]
        v = Video(name, [], 1.0, 1.0)
        v.add(0, 1, lambda p, lt, t, fn=fn: fn(p))
        v.add(0, 1, lambda p, lt, t: p.image(R.logos['dark'], 990, 214, 112), z=50)
        R.still(v, 0.0, os.path.join(ROOT, 'thumbs', f'{name}.png'))
        print('ok', name)
