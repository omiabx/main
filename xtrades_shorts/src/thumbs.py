import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from engine import *
from icons import *

T = 10.0  # static frame time (for wobble seeds)
DS = skia.Color(30, 30, 30)

def headline(c, lines, y, size, cols, rot=-3, gap=1.02):
    for i, (l, col) in enumerate(zip(lines, cols)):
        sz = min(size, size * 960 / font('anton', size).measureText(l))
        if col == INK:
            draw_text(c, l, W / 2, y + i * size * gap, sz, 'anton', INK, shadow=9, shadow_col=skia.Color(160, 154, 140), rot=rot)
        else:
            draw_text(c, l, W / 2, y + i * size * gap, sz, 'anton', col, outline=6, outline_col=INK, shadow=12, shadow_col=DS, rot=rot)

def highlight(c, x, y, w, h, col=skia.Color(255, 214, 64), rot=-3):
    c.save(); c.translate(x, y); c.rotate(rot)
    ink_rect(c, -w / 2, -h / 2, w, h, T, col, None, 0, 999, 0)
    c.restore()

def big_arrow(c, x0, y0, x1, y1, col, w=16):
    arrow(c, x0, y0, x1, y1, T, col, w, 1, 50, 1234)

def t1(c):
    highlight(c, W / 2, 400, 860, 210)
    headline(c, ['BULL OR BEAR?'], 400, 190, [INK])
    bull(c, 400, 830, T, 1.55, rot=-12)
    big_arrow(c, 760, 980, 800, 600, GREEN, 18)
    bear(c, 720, 1230, T, 1.6, rot=10)
    claw_marks(c, 320, 1240, T, 1.0, RED, 1.1)
    card(c, ['-34% IN 1 MONTH'], W / 2, 1520, T, 0, 84, rot=3, text_cols=[RED])

def t2(c):
    highlight(c, W / 2, 380, 900, 200, skia.Color(170, 220, 160))
    headline(c, ['IN THE MONEY?'], 380, 180, [INK])
    apple_icon(c, W / 2, 680, T, 1.5)
    ticket(c, 310, 1000, T, 0, 'CALL', '$190', 1.25, seed=1, stamp='ITM', stamp_t=0, stamp_col=GREEN, rot=-5)
    ticket(c, 770, 1240, T, 0, 'CALL', '$210', 1.25, seed=2, stamp='OTM', stamp_t=0, stamp_col=GREY, rot=4)
    hero(c, '$0?', 300, 1380, 200, T, 0, RED, rot=-6)

def t3(c):
    headline(c, ['YOUR OPTION', 'IS MELTING'], 330, 170, [INK, RED])
    ice_cube(c, W / 2, 1180, T, 0.45, 1.6, label='CALL')
    draw_text(c, '$3', 250, 1440, 190, 'anton', INK, shadow=9, shadow_col=skia.Color(160, 154, 140), rot=-5)
    big_arrow(c, 380, 1440, 640, 1440, RED, 16)
    draw_text(c, '$0', 820, 1440, 230, 'anton', RED, outline=6, shadow=12, shadow_col=DS, rot=-5)

def t4(c):
    highlight(c, W / 2, 370, 940, 200)
    headline(c, ['SAME +8%.', 'ONE IS FAKE.'], 370, 175, [GREEN, RED])
    base = 1560
    bar(c, 220, base, 220, 700, T, GREEN, 11, shadow=12)
    bar(c, 650, base, 220, 40, T, GREY, 12, shadow=8)
    draw_text(c, '5M', 330, base - 760, 120, 'anton', GREEN, outline=5, shadow=9, shadow_col=DS, rot=-3)
    draw_text(c, '200K', 760, base - 110, 110, 'anton', GREY, outline=5, shadow=9, shadow_col=DS, rot=-3)
    draw_text(c, '?', 760, 1080, 300, 'anton', RED, outline=6, shadow=12, shadow_col=DS, rot=8)

def t5(c):
    headline(c, ['$5,000', '→ $0'], 420, 230, [INK, RED])
    card(c, ['IN 4 TRADES'], W / 2, 860, T, 0, 110, rot=3)
    bar(c, 160, 1560, 260, 520, T, LGREEN, 21, shadow=12)
    for i in range(4):
        ink_rect(c, 560 + (i % 2) * 190, 1080 + (i // 2) * 150, 170, 120, T, LRED, INK, 5, 30 + i, 8)
        draw_text(c, '-$1,250', 645 + (i % 2) * 190, 1140 + (i // 2) * 150, 44, 'anton', RED)
    stick(c, 760, 1690, T, 0.75, 'head', mood='sad')

THUMBS = {'v1_bull_bear': t1, 'v2_itm_otm': t2, 'v3_time_decay': t3, 'v4_volume': t4, 'v5_risk': t5}

def draw_thumb(fn):
    def d(c, t):
        fn(c)
        draw_logo(c, 960, 170, 150)
    return d

if __name__ == '__main__':
    os.makedirs('out', exist_ok=True)
    for k, fn in THUMBS.items():
        still(draw_thumb(fn), T, f'out/{k}_thumb.png')
        print('ok', k)
