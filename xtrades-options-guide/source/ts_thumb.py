"""Render a 1920x1080 promo thumbnail for the Trade Troubleshooting Guide."""
import base64, io, subprocess, sys
from pathlib import Path
import pypdfium2 as pdfium

D = Path(__file__).parent
PDF, OUT = Path(sys.argv[1]), Path(sys.argv[2])
work = D / "work_ts_thumb"
work.mkdir(exist_ok=True)


def b64png(img):
    buf = io.BytesIO(); img.save(buf, "PNG")
    return "data:image/png;base64," + base64.b64encode(buf.getvalue()).decode()


def asset(name):
    return "data:image/png;base64," + base64.b64encode((D / "assets" / name).read_bytes()).decode()


doc = pdfium.PdfDocument(str(PDF))
pages = [b64png(doc[i].render(scale=1.8).to_pil()) for i in range(len(doc))]
WORDMARK, MARK = asset("wordmark.png"), asset("mark.png")

HTML = f"""<!DOCTYPE html><html><head><meta charset='utf-8'><style>
html,body{{margin:0;}}
.b{{width:1920px;height:1080px;background:#090F1F;position:relative;overflow:hidden;font-family:Inter;color:#fff;}}
.topbar{{position:absolute;left:0;right:0;top:0;height:14px;background:linear-gradient(90deg,#1ABCE7 0 33.3%,#5A2EDE 33.3% 66.6%,#E85331 66.6%);}}
.grid{{position:absolute;inset:0;background-image:linear-gradient(rgba(255,255,255,.035) 1px,transparent 1px),linear-gradient(90deg,rgba(255,255,255,.035) 1px,transparent 1px);background-size:64px 64px;}}
.g1{{position:absolute;right:-200px;top:-260px;width:1200px;height:1200px;border-radius:50%;background:radial-gradient(circle,rgba(90,46,222,.55),rgba(90,46,222,0) 66%);}}
.g2{{position:absolute;left:-380px;bottom:-560px;width:1200px;height:1200px;border-radius:50%;background:radial-gradient(circle,rgba(26,188,231,.28),rgba(26,188,231,0) 66%);}}
.g3{{position:absolute;right:-100px;bottom:-300px;width:800px;height:800px;border-radius:50%;background:radial-gradient(circle,rgba(232,83,49,.25),rgba(232,83,49,0) 66%);}}
.water{{position:absolute;left:-180px;top:330px;width:900px;opacity:.05;}}
.logo{{position:absolute;left:120px;top:150px;height:70px;}}
.tag{{position:absolute;left:120px;top:300px;font-weight:800;font-size:24px;letter-spacing:5px;color:#1ABCE7;text-transform:uppercase;
  border:2px solid rgba(26,188,231,.55);border-radius:40px;padding:12px 26px;background:rgba(26,188,231,.08);}}
h1{{position:absolute;left:120px;top:380px;margin:0;font-family:'Inter Display';font-weight:800;font-size:128px;line-height:1.02;letter-spacing:-4px;}}
.sub{{position:absolute;left:124px;top:665px;width:760px;font-size:36px;line-height:1.35;color:#C9CFDD;font-weight:500;}}
.chips{{position:absolute;left:120px;top:810px;display:flex;gap:16px;}}
.chips div{{font-size:25px;font-weight:700;padding:13px 22px;border-radius:12px;background:rgba(255,255,255,.07);border:1.5px solid rgba(255,255,255,.14);display:flex;align-items:center;gap:12px;}}
.chips b{{width:12px;height:12px;border-radius:3px;display:inline-block;}}
.pg{{position:absolute;width:560px;border-radius:10px;box-shadow:0 40px 90px rgba(0,0,0,.6),0 0 0 1px rgba(255,255,255,.08);}}
.p3{{left:1300px;top:150px;transform:rotate(8deg);}}
.p2{{left:1150px;top:170px;transform:rotate(1deg);}}
.p1{{left:990px;top:200px;transform:rotate(-6deg);}}
.badge{{position:absolute;left:1560px;top:820px;width:230px;height:230px;border-radius:50%;background:#E85331;color:#fff;
  display:flex;flex-direction:column;align-items:center;justify-content:center;transform:rotate(-10deg);
  box-shadow:0 20px 50px rgba(232,83,49,.45);font-family:'Inter Display';text-align:center;}}
.badge .n{{font-size:96px;font-weight:800;line-height:.9;}}
.badge .t{{font-size:26px;font-weight:800;letter-spacing:2px;text-transform:uppercase;}}
</style></head><body><div class='b'>
<div class='grid'></div><div class='g1'></div><div class='g2'></div><div class='g3'></div><div class='topbar'></div>
<img class='water' src='{MARK}' alt=''>
<img class='logo' src='{WORDMARK}' alt='Xtrades'>
<div class='tag'>Trade Troubleshooting Guide</div>
<h1>Why Did My<br><span style='color:#1ABCE7'>Trade</span> <span style='color:#7B5CF0'>Fail?</span></h1>
<div class='sub'>Find exactly what went wrong with a losing trade, and fix it so it never happens again.</div>
<div class='chips'>
<div><b style='background:#1ABCE7'></b>60-sec flowchart</div>
<div><b style='background:#7B5CF0'></b>18 fixes</div>
<div><b style='background:#E85331'></b>Post-mortem sheet</div>
</div>
<img class='pg p3' src='{pages[2]}'><img class='pg p2' src='{pages[1]}'><img class='pg p1' src='{pages[0]}'>
<div class='badge'><div class='n'>3</div><div class='t'>Pages</div></div>
</div></body></html>"""

(work / "thumb.html").write_text(HTML)
js = r"""
const { chromium } = require('playwright');
(async () => {
  const b = await chromium.launch();
  const p = await b.newPage({ viewport: { width: 1920, height: 1080 }, deviceScaleFactor: 1 });
  await p.goto('file://' + process.argv[2]);
  await p.evaluate(() => document.fonts.ready);
  await p.locator('.b').screenshot({ path: process.argv[3] });
  await b.close();
})();
"""
(work / "shot.js").write_text(js)
subprocess.run(["node", str(work / "shot.js"), str(work / "thumb.html"), str(OUT.resolve())], check=True)
print("saved", OUT)
