"""Thumbnails: one huge idea, the ticker, a BULLISH/BEARISH stamp. Same world as the videos."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from props import *
import v04_time_decay as v4


def ticker(p, s, y=250, color=NAVY):
    p.tag('$' + s, 540, y, color, 120, rot=-3)


def t_tsla(p):
    ticker(p, 'TSLA')
    ch = Chart(150, 930, 760, 1180, 280, 430)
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
    p.marker('-10%', 540, 500, 250, RED, -6)
    p.stamp('BEARISH', 540, 1350, RED, 120, -8)


def t_nvda(p):
    ticker(p, 'NVDA', color=GREEN)
    c = p.c
    c.arc(600, 830, 330, 0, 2 * math.pi); p.fill(GREEN_BG); c.arc(600, 830, 330, 0, 2 * math.pi); p.stroke(INK, 9)
    p.text('NVDA', 600, 700, 'Anton', 120, INK)
    p.marker('50x', 600, 880, 250, GREEN, -6)
    c.arc(205, 1030, 62, 0, 2 * math.pi); p.fill(RED_BG); c.arc(205, 1030, 62, 0, 2 * math.pi); p.stroke(INK, 6)
    p.text('AZO', 205, 1030, 'Anton', 48, INK)
    p.price_tag('$3,000', 250, 1150, 64, -5)
    p.stamp('BULLISH', 540, 1330, GREEN, 120, -8)


def t_spy(p):
    ticker(p, 'SPY')
    c = p.c
    c.rectangle(80, 400, 920, 420); p.fill(GREEN_BG, 0.85)
    c.rectangle(80, 820, 920, 420); p.fill(RED_BG, 0.85)
    c.rectangle(80, 400, 920, 840); p.stroke(INK, 8)
    bull(p, 270, 590, 0.8, GREEN, 1.0)
    bear(p, 800, 1080, 0.8, RED)
    p.arrow((800, 740), (800, 470), 1.0, GREEN, 18, 48)
    p.arrow((280, 900), (280, 1170), 1.0, RED, 18, 48)
    p.tag('20%', 540, 830, WHITE, 200, rot=-4, fg=INK, pad=40)
    p.stamp('BULLISH', 540, 1360, GREEN, 120, -8)


def t_aapl(p):
    ticker(p, 'AAPL')
    v4.ice(p, 320, 700, 0.12)
    p.price_tag('$300', 320, 470, 90, -6)
    p.arrow((540, 740), (690, 740), 1.0, RED, 16, 44)
    p.marker('$0', 870, 740, 300, RED, -6)
    calendar(p, 540, 1100, '30', 'DAYS', 230, 240, RED)
    p.stamp('BEARISH', 540, 1360, RED, 120, -8)


def t_amd(p):
    ticker(p, 'AMD', color=RED)
    p.marker('-50%', 540, 760, 330, RED, -6)
    p.price_tag('$1,000', 300, 1040, 80, -5)
    p.arrow((500, 1040), (640, 1040), 1.0, RED, 14, 40)
    p.price_tag('$500', 800, 1040, 80, 4, RED)
    p.stamp('BEARISH', 540, 1330, RED, 120, -8)


THUMBS = dict(_01_stop_loss=t_tsla, _02_market_cap=t_nvda, _03_bull_vs_bear=t_spy, _04_time_decay=t_aapl, _05_margin=t_amd)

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
