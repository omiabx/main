"""Render the 14-day trial cover as a horizontal 1920x1080 banner PNG."""
import base64, subprocess, sys
from pathlib import Path

D = Path(__file__).parent
OUT = Path(sys.argv[1])
work = D / "work_banner_4x1"
work.mkdir(exist_ok=True)


def datauri(name):
    return "data:image/png;base64," + base64.b64encode((D / "assets" / name).read_bytes()).decode()


WORDMARK, MARK = datauri("wordmark.png"), datauri("mark.png")


def path14(w=820, h=560):
    colors = ["#1ABCE7", "#5A2EDE", "#E85331"]
    pts = []
    for i in range(14):
        x = 40 + i * (w - 80) / 13
        y = h - 60 - (i / 13) ** 1.5 * (h - 140) + (14 if i % 2 else -6) * (1 - i / 13)
        pts.append((x, y))
    line = " ".join(f"{x:.1f},{y:.1f}" for x, y in pts)
    out = [f"<svg viewBox='0 0 {w} {h}' xmlns='http://www.w3.org/2000/svg' style='width:100%;height:auto;overflow:visible'>",
           "<defs><linearGradient id='l' x1='0' x2='1'><stop offset='0' stop-color='#1ABCE7'/>"
           "<stop offset='1' stop-color='#7B5CF0'/></linearGradient></defs>",
           f"<polyline points='{line}' fill='none' stroke='url(#l)' stroke-width='5' stroke-dasharray='3 12' stroke-linecap='round'/>"]
    for i, (x, y) in enumerate(pts):
        big = i in (6, 13)
        r = 27 if big else 20
        out.append(f"<circle cx='{x:.1f}' cy='{y:.1f}' r='{r}' fill='#090F1F' stroke='{colors[i % 3]}' stroke-width='4.5'/>")
        out.append(f"<text x='{x:.1f}' y='{y + (8 if big else 6.5):.1f}' text-anchor='middle' font-family='Inter' "
                   f"font-weight='800' font-size='{22 if big else 17}' fill='#fff'>{i + 1}</text>")
    x, y = pts[6]
    out.append(f"<text x='{x:.1f}' y='{y - 44:.1f}' text-anchor='middle' font-family='Inter' font-weight='700' "
               f"font-size='17' fill='#98A2B3' letter-spacing='2'>WEEK 1</text>")
    x, y = pts[13]
    out.append(f"<text x='{x:.1f}' y='{y - 44:.1f}' text-anchor='middle' font-family='Inter' font-weight='700' "
               f"font-size='17' fill='#1ABCE7' letter-spacing='2'>GRADUATE</text>")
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
.path{{position:absolute;left:880px;top:34px;width:940px;}}
</style></head><body><div class='b'>
<div class='grid'></div><div class='g1'></div><div class='g2'></div><div class='g3'></div><div class='topbar'></div>
<img class='water' src='{MARK}' alt=''>
<img class='logo' src='{WORDMARK}' alt='Xtrades'>
<h1>Your First<br><span style='color:#1ABCE7'>14</span> <span style='color:#7B5CF0'>Days.</span></h1>
<div class='path'>{path14(w=1000, h=430)}</div>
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
