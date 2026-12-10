import re, sys, os, subprocess, json, html
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from charts import payoff_svg, theta_svg, level_bar, roadmap_svg, GREEN, RED, GOLD, NAVY, PURPLE, CYAN
import base64
from pypdf import PdfReader, PdfWriter
sys.path.insert(0, str(Path(__file__).parent))
from fonts import font_face_css
_FF = "<style>" + font_face_css() + "</style>"


def _inject(html_text):
    return html_text.replace("<meta charset='utf-8'>", "<meta charset='utf-8'>" + _FF, 1)

D = Path(__file__).parent
OUT = Path(sys.argv[1])
css = (D / "style.css").read_text()
body = (D / "body.html").read_text()

charts = {
    "{{CALLCHART}}": payoff_svg(lambda s: max(s - 105, 0) * 100 - 170, 92, 116,
                                [(105, "Strike $105", "#475467"), (106.7, "Breakeven $106.70", PURPLE)],
                                "Long XYZ 105 call @ $1.70: profit/loss at expiration", xstep=4),
    "{{PUTCHART}}": payoff_svg(lambda s: max(95 - s, 0) * 100 - 135, 84, 108,
                               [(95, "Strike $95", "#475467"), (93.65, "Breakeven $93.65", PURPLE)],
                               "Long XYZ 95 put @ $1.35: profit/loss at expiration", xstep=4),
    "{{SPREADCHART}}": payoff_svg(lambda s: (max(s - 100, 0) - max(s - 105, 0)) * 100 - 203, 94, 111,
                                  [(100, "Long 100C", "#475467"), (102.03, "Breakeven $102.03", PURPLE), (105, "Short 105C", GOLD)],
                                  "XYZ 100/105 bull call spread @ $2.03 debit", xstep=2, ystep=100),
    "{{THETACHART}}": theta_svg(),
    "{{ROADMAP}}": roadmap_svg([(1, "Options Foundations"), (2, "How Prices Move"), (3, "Your First Trade"),
                                (4, "Risk Management"), (5, "XTrades Alerts"), (6, "Strategies & Mindset")]),
}
for k, v in charts.items():
    body = body.replace(k, v)
def datauri(name):
    return "data:image/png;base64," + base64.b64encode((D / "assets" / name).read_bytes()).decode()
WORDMARK, MARK, CHIP = datauri("wordmark.png"), datauri("mark.png"), datauri("wordmark_chip.png")
body = body.replace("{{WORDMARK}}", WORDMARK)
body = body.replace('<div class="banner">', f'<div class="banner"><img class="bmark" src="{MARK}" alt="">')
body = re.sub(r"\{\{BAR:(\d)\}\}", lambda m: level_bar(int(m.group(1))), body)

TOC_KEYS = re.findall(r"\{\{P:(.+?)\}\}", body)


def page(content):
    return f"<!DOCTYPE html><html><head><meta charset='utf-8'><style>{css}</style></head><body>{content}</body></html>"


COVER = """<!DOCTYPE html><html><head><meta charset='utf-8'><style>
@page { size: Letter; margin: 0; }
html,body{margin:0;-webkit-print-color-adjust:exact;print-color-adjust:exact;}
html{overflow:hidden;background:#090F1F;}
body{width:8.5in;height:10.98in;background:#090F1F;font-family:Inter;color:#fff;position:relative;overflow:hidden;}
.topbar{position:absolute;left:0;right:0;top:0;height:8px;background:linear-gradient(90deg,#1ABCE7 0 33.3%,#5A2EDE 33.3% 66.6%,#E85331 66.6%);}
.glow{position:absolute;right:-1.8in;top:-1.2in;width:6.5in;height:6.5in;border-radius:50%;background:radial-gradient(circle,rgba(90,46,222,.55),rgba(90,46,222,0) 66%);}
.glow2{position:absolute;left:-2.2in;bottom:-2.4in;width:6.5in;height:6.5in;border-radius:50%;background:radial-gradient(circle,rgba(26,188,231,.30),rgba(26,188,231,0) 66%);}
.glow3{position:absolute;right:-1in;bottom:1.2in;width:3.4in;height:3.4in;border-radius:50%;background:radial-gradient(circle,rgba(232,83,49,.22),rgba(232,83,49,0) 66%);}
.grid{position:absolute;inset:0;background-image:linear-gradient(rgba(255,255,255,.035) 1px,transparent 1px),linear-gradient(90deg,rgba(255,255,255,.035) 1px,transparent 1px);background-size:.5in .5in;}
.water{position:absolute;right:-0.9in;top:2.6in;width:5.6in;opacity:.08;}
.wrap{position:absolute;left:.85in;right:.85in;top:.85in;bottom:.8in;display:flex;flex-direction:column;}
.logo{height:.46in;width:auto;align-self:flex-start;}
.tag{display:inline-block;margin-top:1.85in;border:1.5px solid #1ABCE7;color:#1ABCE7;border-radius:30px;padding:5px 14px;font-weight:700;font-size:9pt;letter-spacing:2px;text-transform:uppercase;width:max-content;}
h1{font-family:'Inter Display';font-size:52pt;line-height:1.0;font-weight:800;letter-spacing:-1.5px;margin:18px 0 0;}
h1 .h1g{display:block;width:5.42in;height:auto;margin-top:2px;overflow:visible;}
.sub{font-size:14pt;color:#C9CEDB;margin-top:18px;max-width:5.6in;line-height:1.45;}
.spark{margin-top:.45in;}
.foot{margin-top:auto;display:flex;justify-content:space-between;align-items:flex-end;border-top:1px solid rgba(255,255,255,.14);padding-top:16px;}
.lv{display:flex;gap:8px;}
.lv div{width:.62in;text-align:center;font-size:7pt;font-weight:700;letter-spacing:1px;color:#98A2B3;}
.lv div b{display:block;height:6px;border-radius:3px;margin-bottom:6px;}
.ed{font-size:8.5pt;color:#98A2B3;text-align:right;line-height:1.5;}
</style></head><body><div class='grid'></div><div class='glow'></div><div class='glow2'></div><div class='glow3'></div><div class='topbar'></div>
<img class='water' src='MARKURI' alt=''>
<div class='wrap'>
<img class='logo' src='WORDURI' alt='Xtrades'>
<div class='tag'>Beginner Options Playbook</div>
<h1>Options Trading,<br><span style='color:#1ABCE7'>Level</span> <span style='color:#4E8DEB'>by</span> <span style='color:#7B5CF0'>Level.</span></h1>
<div class='sub'>Everything a new trader needs to go from "what's a call?" to reading alerts, sizing trades, and placing a well-planned first order.</div>
<div class='spark'>SPARK</div>
<div class='foot'>
<div class='lv'><div><b style='background:#1ABCE7'></b>LEVEL 1</div><div><b style='background:#5A2EDE'></b>LEVEL 2</div><div><b style='background:#E85331'></b>LEVEL 3</div><div><b style='background:#1ABCE7'></b>LEVEL 4</div><div><b style='background:#5A2EDE'></b>LEVEL 5</div><div><b style='background:#E85331'></b>LEVEL 6</div></div>
<div class='ed'>Includes 30 beginner FAQs,<br>glossary &amp; 30-day roadmap</div>
</div></div></body></html>"""


def spark():
    import random
    random.seed(7)
    pts, v = [], 60.0
    for i in range(90):
        v += random.gauss(0.55, 2.6)
        pts.append(v)
    lo, hi = min(pts), max(pts)
    w, h = 620, 120
    xy = [(i * w / 89, h - 8 - (p - lo) / (hi - lo) * (h - 16)) for i, p in enumerate(pts)]
    line = " ".join(f"{x:.1f},{y:.1f}" for x, y in xy)
    area = f"0,{h} " + line + f" {w},{h}"
    return (f"<svg width='6.8in' viewBox='0 0 {w} {h}' xmlns='http://www.w3.org/2000/svg'>"
            f"<defs><linearGradient id='g' x1='0' y1='0' x2='0' y2='1'><stop offset='0' stop-color='#1ABCE7' stop-opacity='.32'/>"
            f"<stop offset='1' stop-color='#5A2EDE' stop-opacity='0'/></linearGradient>"
            f"<linearGradient id='l' x1='0' y1='0' x2='1' y2='0'><stop offset='0' stop-color='#1ABCE7'/><stop offset='1' stop-color='#7B5CF0'/></linearGradient></defs>"
            f"<polygon points='{area}' fill='url(#g)'/><polyline points='{line}' fill='none' stroke='url(#l)' stroke-width='2.8'/>"
            f"<circle cx='{xy[-1][0]-3:.1f}' cy='{xy[-1][1]:.1f}' r='5.5' fill='#E85331'/></svg>")


FOOTER = ("<div style='width:100%;font-family:Inter,sans-serif;font-size:7.5pt;color:#98A2B3;padding:0 0.78in;"
          "display:flex;justify-content:space-between;'><span>XTrades &middot; Beginner Options Playbook</span>"
          "<span>Educational only &middot; Not financial advice &middot; <b style=\"color:#0B1530\" class='pageNumber'></b></span></div>")

render_js = r"""
const { chromium } = require('playwright');
const fs = require('fs');
(async () => {
  const [coverHtml, bodyHtml, coverPdf, bodyPdf, footer] = process.argv.slice(2);
  const b = await chromium.launch();
  const p = await b.newPage();
  await p.setContent(fs.readFileSync(coverHtml, 'utf8'), { waitUntil: 'networkidle' });
  await p.pdf({ path: coverPdf, format: 'Letter', printBackground: true, preferCSSPageSize: true });
  await p.setContent(fs.readFileSync(bodyHtml, 'utf8'), { waitUntil: 'networkidle' });
  await p.evaluate(() => document.fonts.ready);
  await p.pdf({ path: bodyPdf, format: 'Letter', printBackground: true, preferCSSPageSize: true,
  });
  const ov = process.argv[7];
  if (ov) {
    await p.setContent(fs.readFileSync(ov, 'utf8'), { waitUntil: 'networkidle' });
    await p.pdf({ path: ov.replace('.html', '.pdf'), format: 'Letter', printBackground: false, preferCSSPageSize: true });
  }
  await b.close();
})();
"""
work = D / "work"
work.mkdir(exist_ok=True)
(work / "render.js").write_text(render_js)
(work / "cover.html").write_text(_inject(COVER.replace("SPARK", spark()).replace("MARKURI", MARK).replace("WORDURI", WORDMARK)))


def render(body_html, overlay=""):
    (work / "body.html").write_text(_inject(page(body_html)))
    subprocess.run(["node", str(work / "render.js"), str(work / "cover.html"), str(work / "body.html"),
                    str(work / "cover.pdf"), str(work / "body.pdf"), FOOTER, overlay], check=True)
    return PdfReader(str(work / "body.pdf"))


def norm(s):
    return re.sub(r"\s+", " ", html.unescape(s)).strip()


# pass 1 with placeholder numbers
first = render(re.sub(r"\{\{P:(.+?)\}\}", "00", body))
texts = [norm(pg.extract_text() or "") for pg in first.pages]
nums = {}
last = 0
for key in TOC_KEYS:
    target = norm(key)
    for i, t in enumerate(texts):
        if i == 0:
            continue
        if target in t and i + 2 > last:
            nums[key] = i + 2  # +1 for 1-based, +1 for the cover page
            last = nums[key]
            break
    else:
        print("NOT FOUND", key)
print(nums)
final_body = re.sub(r"\{\{P:(.+?)\}\}", lambda m: str(nums.get(m.group(1), "")), body)
npages = len(first.pages)
ov = ["<!DOCTYPE html><html><head><meta charset='utf-8'><style>@page{size:Letter;margin:0}body{margin:0;font-family:Inter}"
      ".pg{width:8.5in;height:11in;position:relative;break-after:page}"
      ".f{position:absolute;left:.78in;right:.78in;bottom:.4in;display:flex;justify-content:space-between;"
      "font-size:7.5pt;color:#98A2B3;border-top:1px solid #EAECF0;padding-top:7px}.f b{color:#090F1F}.f .lg{display:flex;align-items:center;gap:8px}"
      ".f .chip{height:15px}</style></head><body>"]
for i in range(npages):
    ov.append(f"<div class='pg'><div class='f'><span class='lg'><img class='chip' src='{CHIP}'>Beginner Options Playbook</span>"
              f"<span>Educational only &middot; Not financial advice &nbsp;&middot;&nbsp; <b>{i+2}</b></span></div></div>")
ov.append("</body></html>")
(work / "overlay.html").write_text(_inject("".join(ov)))
second = render(final_body, str(work / "overlay.html"))
assert len(second.pages) == npages, (len(second.pages), npages)
over = PdfReader(str(work / "overlay.pdf"))
for pg, o in zip(second.pages, over.pages):
    pg.merge_page(o)

w = PdfWriter()
w.add_page(PdfReader(str(work / "cover.pdf")).pages[0])
for pg in second.pages:
    w.add_page(pg)
w.add_metadata({"/Title": "XTrades Beginner Options Playbook", "/Subject": "Options trading guide for beginners",
                "/Author": "XTrades"})
with open(OUT, "wb") as f:
    w.write(f)
print("pages:", len(PdfReader(str(OUT)).pages))
