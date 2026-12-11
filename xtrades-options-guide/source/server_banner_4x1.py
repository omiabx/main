"""Render the Xtrades Discord server banner (1920x1080, 2x of 960x540)."""
import base64, subprocess, sys
from pathlib import Path

D = Path(__file__).parent
OUT = Path(sys.argv[1])
work = D / "work_server_banner_4x1"
work.mkdir(exist_ok=True)


def datauri(name):
    return "data:image/png;base64," + base64.b64encode((D / "assets" / name).read_bytes()).decode()


WORDMARK, MARK = datauri("wordmark.png"), datauri("mark.png")


def candles(w=860, h=760, n=24, seed=11):
    import random
    random.seed(seed)
    price, data = 100.0, []
    for i in range(n):
        drift = 1.35 if i < n - 1 else 2.2
        o = price
        c = o + random.gauss(drift, 2.4)
        if i in (5, 6, 13, 18):
            c = o - abs(random.gauss(2.2, 0.8))
        hi = max(o, c) + abs(random.gauss(0.9, 0.6))
        lo = min(o, c) - abs(random.gauss(0.9, 0.6))
        data.append((o, hi, lo, c))
        price = c
    lo_all, hi_all = min(d[2] for d in data), max(d[1] for d in data)
    pad_t, pad_b = 70, 40
    Y = lambda v: pad_t + (hi_all - v) / (hi_all - lo_all) * (h - pad_t - pad_b)
    step = w / n
    bw = step * 0.56
    out = [f"<svg viewBox='0 0 {w} {h}' xmlns='http://www.w3.org/2000/svg' style='width:100%;height:auto;overflow:visible'>",
           "<defs><linearGradient id='ma' x1='0' x2='1'><stop offset='0' stop-color='#1ABCE7'/><stop offset='1' stop-color='#7B5CF0'/></linearGradient>"
           "<linearGradient id='ar' x1='0' y1='0' x2='0' y2='1'><stop offset='0' stop-color='#5A2EDE' stop-opacity='.28'/>"
           "<stop offset='1' stop-color='#5A2EDE' stop-opacity='0'/></linearGradient></defs>"]
    # moving average of closes
    ma = []
    for i in range(n):
        win = [d[3] for d in data[max(0, i - 3):i + 1]]
        ma.append(sum(win) / len(win))
    pts = [(step * i + step / 2, Y(v)) for i, v in enumerate(ma)]
    line = " ".join(f"{x:.1f},{y:.1f}" for x, y in pts)
    out.append(f"<polygon points='{pts[0][0]:.1f},{h} {line} {pts[-1][0]:.1f},{h}' fill='url(#ar)'/>")
    for i, (o, hi, lo, c) in enumerate(data):
        x = step * i + step / 2
        col = "#1ABCE7" if c >= o else "#E85331"
        out.append(f"<line x1='{x:.1f}' x2='{x:.1f}' y1='{Y(hi):.1f}' y2='{Y(lo):.1f}' stroke='{col}' stroke-width='3' stroke-linecap='round'/>")
        top, bot = Y(max(o, c)), Y(min(o, c))
        out.append(f"<rect x='{x - bw / 2:.1f}' y='{top:.1f}' width='{bw:.1f}' height='{max(bot - top, 3):.1f}' rx='4' fill='{col}'/>")
    out.append(f"<polyline points='{line}' fill='none' stroke='url(#ma)' stroke-width='5' stroke-linecap='round' stroke-linejoin='round' opacity='.9'/>")
    x, y = pts[-1]
    out.append(f"<circle cx='{x:.1f}' cy='{y:.1f}' r='11' fill='#090F1F' stroke='#7B5CF0' stroke-width='5'/>")
    out.append("</svg>")
    return "".join(out)


HTML = f"""<!DOCTYPE html><html><head><meta charset='utf-8'><style>
html,body{{margin:0;}}
.b{{width:1920px;height:480px;background:#090F1F;position:relative;overflow:hidden;font-family:Inter;color:#fff;}}
.topbar{{position:absolute;left:0;right:0;top:0;height:8px;background:linear-gradient(90deg,#1ABCE7 0 33.3%,#5A2EDE 33.3% 66.6%,#E85331 66.6%);}}
.grid{{position:absolute;inset:0;background-image:linear-gradient(rgba(255,255,255,.035) 1px,transparent 1px),linear-gradient(90deg,rgba(255,255,255,.035) 1px,transparent 1px);background-size:48px 48px;}}
.g1{{position:absolute;right:-200px;top:-420px;width:900px;height:900px;border-radius:50%;background:radial-gradient(circle,rgba(90,46,222,.55),rgba(90,46,222,0) 66%);}}
.g2{{position:absolute;left:-320px;bottom:-640px;width:1000px;height:1000px;border-radius:50%;background:radial-gradient(circle,rgba(26,188,231,.30),rgba(26,188,231,0) 66%);}}
.g3{{position:absolute;right:-80px;bottom:-380px;width:620px;height:620px;border-radius:50%;background:radial-gradient(circle,rgba(232,83,49,.22),rgba(232,83,49,0) 66%);}}
.water{{position:absolute;right:-60px;top:30px;width:620px;opacity:.07;}}
.logo{{position:absolute;left:110px;top:92px;height:54px;}}
h1{{position:absolute;left:110px;top:176px;margin:0;font-family:'Inter Display';font-weight:800;font-size:104px;line-height:1.04;letter-spacing:-3px;}}
.path{{position:absolute;left:1040px;top:44px;width:780px;}}
</style></head><body><div class='b'>
<div class='grid'></div><div class='g1'></div><div class='g2'></div><div class='g3'></div><div class='topbar'></div>
<img class='water' src='{MARK}' alt=''>
<img class='logo' src='{WORDMARK}' alt='Xtrades'>
<h1>Trade Smarter.<br><span style='color:#1ABCE7'>Grow</span> <span style='color:#7B5CF0'>Together.</span></h1>
<div class='path'>{candles(w=1000, h=500)}</div>
</div></body></html>"""

(work / "banner.html").write_text(HTML)
js = r"""
const { chromium } = require('playwright');
(async () => {
  const b = await chromium.launch();
  const p = await b.newPage({ viewport: { width: 1920, height: 480 }, deviceScaleFactor: 2 });
  await p.goto('file://' + process.argv[2]);
  await p.evaluate(() => document.fonts.ready);
  await p.locator('.b').screenshot({ path: process.argv[3] });
  await b.close();
})();
"""
(work / "shot.js").write_text(js)
subprocess.run(["node", str(work / "shot.js"), str(work / "banner.html"), str(OUT)], check=True)
print("saved", OUT)
