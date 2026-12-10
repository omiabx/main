"""1080x1920 thumbnails in the video's paper world: one huge idea, ticker chip, BULLISH/BEARISH stamp."""
import math, os
import skia
from engine import *  # noqa

OUT = '/home/user/main/xtrades_shorts/final'


def base():
    surf = skia.Surface(W, H)
    c = surf.getCanvas()
    c.drawImage(background_image(), 0, 0)
    lg = logo_image('navy')
    h = 90
    wl = lg.width() * h / lg.height()
    c.drawImageRect(lg, skia.Rect.MakeXYWH(1020 - wl, 120, wl, h), skia.SamplingOptions(skia.FilterMode.kLinear))
    return surf, c


def s_tag(c, text, x, y, bg, fg=PAPER, size=120, rot=-4, padx=36, pady=20):
    f = font('anton', size)
    tw = f.measureText(text)
    th = -f.getMetrics().fAscent * 0.80
    w, h = tw + 2 * padx, th + 2 * pady
    c.save(); c.translate(x, y); c.rotate(rot)
    r = skia.Rect.MakeXYWH(-w / 2, -h / 2, w, h)
    c.drawRect(r.makeOffset(12, 13), paint(INK, alpha=0.92))
    c.drawRect(r, paint(bg)); c.drawRect(r, paint(INK, stroke=6))
    draw_text(c, text, 0, th / 2 - 2, f, fg)
    c.restore()


def s_hero(c, text, x, y, size, color, rot=-4):
    f = font('anton', size)
    tw = f.measureText(text)
    th = -f.getMetrics().fAscent * 0.78
    c.save(); c.translate(x, y); c.rotate(rot)
    off = size * 0.036
    c.drawString(text, -tw / 2 + off, th / 2 + off * 1.1, f, paint(INK, alpha=0.92))
    c.drawString(text, -tw / 2, th / 2, f, paint(INK, stroke=size * 0.04))
    c.drawString(text, -tw / 2, th / 2, f, paint(color))
    c.restore()


def s_ticker(c, text, x, y, size=150):
    f = font('anton', size)
    tw = f.measureText(text)
    th = -f.getMetrics().fAscent * 0.80
    r = skia.Rect.MakeXYWH(x - tw / 2 - 40, y - th / 2 - 26, tw + 80, th + 52)
    c.save(); c.rotate(0)
    c.drawRRect(skia.RRect.MakeRectXY(r.makeOffset(10, 12), 24, 24), paint(INK, alpha=0.35))
    c.drawRRect(skia.RRect.MakeRectXY(r, 24, 24), paint(NAVY))
    draw_text(c, text, x, y + th / 2 - 2, f, PAPER)
    c.restore()


def s_stamp(c, bullish, x, y, rot=-12, size=120):
    text = 'BULLISH' if bullish else 'BEARISH'
    col = GREEN if bullish else RED
    f = font('anton', size)
    tw = f.measureText(text)
    th = -f.getMetrics().fAscent * 0.78
    c.save(); c.translate(x, y); c.rotate(rot)
    r = skia.Rect.MakeXYWH(-tw / 2 - 34, -th / 2 - 26, tw + 68, th + 52)
    c.drawRRect(skia.RRect.MakeRectXY(r, 18, 18), paint(PAPER, alpha=0.75))
    c.drawRRect(skia.RRect.MakeRectXY(r, 18, 18), paint(col, stroke=13))
    r2 = r.makeInset(16, 16)
    c.drawRRect(skia.RRect.MakeRectXY(r2, 10, 10), paint(col, stroke=4))
    draw_text(c, text, 0, th / 2, f, col)
    c.restore()


def s_line(c, pts, color, width, arrow=False, seed=1, dashed=False):
    wp = wobble_points(pts, seed=seed, amp=2.0)
    p = paint(color, stroke=width)
    if dashed:
        p.setPathEffect(skia.DashPathEffect.Make([34, 22], 0))
    path = path_from(wp)
    c.drawPath(path, p)
    if arrow:
        (px, py), (tx, ty) = end_tangent(path, 1.0)
        a = math.atan2(ty, tx); L = width * 4
        hp = skia.Path(); hp.moveTo(px - L * math.cos(a - 0.5), py - L * math.sin(a - 0.5)); hp.lineTo(px, py)
        hp.lineTo(px - L * math.cos(a + 0.5), py - L * math.sin(a + 0.5))
        c.drawPath(hp, paint(color, stroke=width))


def save(surf, name):
    surf.makeImageSnapshot().save(f'{OUT}/{name}_thumb.png', skia.kPNG)


def t1():
    surf, c = base()
    s_tag(c, 'BID $9.50', 330, 480, GREEN, size=120, rot=-6)
    s_tag(c, 'ASK $10.00', 720, 690, RED, size=120, rot=4)
    s_hero(c, '-$50', 540, 1060, 470, RED, rot=-5)
    s_stamp(c, False, 760, 1350, rot=-10)
    s_ticker(c, '$SPY', 300, 1360)
    save(surf, '01_bid_ask')


def t2():
    surf, c = base()
    s_tag(c, 'CALL', 300, 470, GREEN, size=170, rot=-6)
    s_line(c, [(560, 760), (680, 620), (760, 680), (960, 380)], GREEN, 22, arrow=True, seed=4)
    s_hero(c, '-$100', 540, 1010, 400, RED, rot=-5)
    s_stamp(c, False, 760, 1350, rot=-10)
    s_ticker(c, '$NVDA', 320, 1360)
    save(surf, '02_iv_crush')


def t3():
    surf, c = base()
    s_tag(c, 'CALL', 300, 520, GREEN, size=170, rot=-6)
    # FRI calendar
    c.save(); c.translate(780, 520); c.rotate(6)
    r = skia.Rect.MakeXYWH(-150, -150, 300, 300)
    c.drawRect(r.makeOffset(12, 13), paint(INK, alpha=0.9)); c.drawRect(r, paint(PAPER))
    c.drawRect(skia.Rect.MakeXYWH(-150, -150, 300, 84), paint(RED)); c.drawRect(r, paint(INK, stroke=7))
    for rx in (-75, 75):
        c.drawLine(rx, -175, rx, -125, paint(INK, stroke=12))
    draw_text(c, 'FRI', 0, 105, font('anton', 150), INK)
    c.restore()
    s_hero(c, '$20,000', 540, 1010, 290, RED, rot=-5)
    s_stamp(c, True, 760, 1350, rot=-10)
    s_ticker(c, '$AAPL', 310, 1360)
    save(surf, '03_expiration')


def t4():
    surf, c = base()
    x0, x1 = 90, 990
    yc, yf = 470, 1010
    s_line(c, [(x0, yc), (x1, yc)], RED, 14, seed=2)
    s_line(c, [(x0, yf), (x1, yf)], GREEN, 14, seed=3)
    zz = [(100, 760), (230, yc + 8), (370, yf - 8), (520, yc + 8), (660, yf - 8), (800, yc + 8), (900, 760)]
    s_line(c, zz, INK, 14, seed=5)
    draw_text(c, '$120', x1 - 10, yc - 26, font('anton', 120), RED, align='right')
    s_hero(c, '$100', 760, yf + 130, 230, GREEN, rot=-4)
    s_stamp(c, True, 300, 1360, rot=-10)
    s_ticker(c, '$QQQ', 770, 1360)
    save(surf, '04_support_resistance')


def t5():
    surf, c = base()
    s_hero(c, '1%', 520, 760, 640, GREEN, rot=-5)
    f = font('anton', 170)
    c.save(); c.translate(820, 1120); c.rotate(6)
    draw_text(c, '20%', 0, 60, f, RED)
    c.drawLine(-150, -40, 150, 70, paint(INK, stroke=18))
    c.restore()
    s_stamp(c, True, 330, 1150, rot=-10, size=110)
    s_ticker(c, '$PLTR', 540, 1380)
    save(surf, '05_one_percent')


if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    for f in (t1, t2, t3, t4, t5):
        f()
    from PIL import Image
    ims = [Image.open(f'{OUT}/{k}_thumb.png').resize((360, 640)) for k in
           ('01_bid_ask', '02_iv_crush', '03_expiration', '04_support_resistance', '05_one_percent')]
    sheet = Image.new('RGB', (360 * 5, 640))
    for i, im in enumerate(ims):
        sheet.paste(im.convert('RGB'), (360 * i, 0))
    sheet.save('/home/user/main/xtrades_shorts/stills/thumbs_sheet.png')
    # feed-size check
    small = Image.new('RGB', (110 * 5, 196))
    for i, im in enumerate(ims):
        small.paste(im.convert('RGB').resize((110, 196)), (110 * i, 0))
    small.save('/home/user/main/xtrades_shorts/stills/thumbs_feed.png')
