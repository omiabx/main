import re, sys, os, subprocess, json, html
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from charts import payoff_svg, theta_svg, level_bar, roadmap_svg, GREEN, RED, GOLD, NAVY
from pypdf import PdfReader, PdfWriter

D = Path(__file__).parent
OUT = Path(sys.argv[1])
css = (D / "style.css").read_text()
body = (D / "body.html").read_text()

charts = {
    "{{CALLCHART}}": payoff_svg(lambda s: max(s - 105, 0) * 100 - 170, 92, 116,
                                [(105, "Strike $105", "#475467"), (106.7, "Breakeven $106.70", GREEN)],
                                "Long XYZ 105 call @ $1.70: profit/loss at expiration", xstep=4),
    "{{PUTCHART}}": payoff_svg(lambda s: max(95 - s, 0) * 100 - 135, 84, 108,
                               [(95, "Strike $95", "#475467"), (93.65, "Breakeven $93.65", GREEN)],
                               "Long XYZ 95 put @ $1.35: profit/loss at expiration", xstep=4),
    "{{SPREADCHART}}": payoff_svg(lambda s: (max(s - 100, 0) - max(s - 105, 0)) * 100 - 203, 94, 111,
                                  [(100, "Long 100C", "#475467"), (102.03, "Breakeven $102.03", GREEN), (105, "Short 105C", GOLD)],
                                  "XYZ 100/105 bull call spread @ $2.03 debit", xstep=2, ystep=100),
    "{{THETACHART}}": theta_svg(),
    "{{ROADMAP}}": roadmap_svg([(1, "Options Foundations"), (2, "How Prices Move"), (3, "Your First Trade"),
                                (4, "Risk Management"), (5, "XTrades Alerts"), (6, "Strategies & Mindset")]),
}
for k, v in charts.items():
    body = body.replace(k, v)
body = re.sub(r"\{\{BAR:(\d)\}\}", lambda m: level_bar(int(m.group(1))), body)

TOC_KEYS = re.findall(r"\{\{P:(.+?)\}\}", body)


def page(content):
    return f"<!DOCTYPE html><html><head><meta charset='utf-8'><style>{css}</style></head><body>{content}</body></html>"


COVER = """<!DOCTYPE html><html><head><meta charset='utf-8'><style>
@page { size: Letter; margin: 0; }
html,body{margin:0;-webkit-print-color-adjust:exact;print-color-adjust:exact;}
body{width:8.5in;height:10.98in;background:#0B1530;font-family:Inter;color:#fff;position:relative;overflow:hidden;}
.glow{position:absolute;right:-1.6in;top:-1.4in;width:6in;height:6in;border-radius:50%;background:radial-gradient(circle,rgba(18,183,106,.45),rgba(18,183,106,0) 68%);}
.glow2{position:absolute;left:-2in;bottom:-2.4in;width:6in;height:6in;border-radius:50%;background:radial-gradient(circle,rgba(122,90,248,.32),rgba(122,90,248,0) 68%);}
.grid{position:absolute;inset:0;background-image:linear-gradient(rgba(255,255,255,.04) 1px,transparent 1px),linear-gradient(90deg,rgba(255,255,255,.04) 1px,transparent 1px);background-size:.5in .5in;}
.wrap{position:absolute;left:.85in;right:.85in;top:.8in;bottom:.8in;display:flex;flex-direction:column;}
.brand{font-family:'Inter Display';font-weight:800;font-size:20pt;letter-spacing:-.3px;}
.brand span{color:#32D583;}
.tag{display:inline-block;margin-top:2.0in;border:1.5px solid #32D583;color:#32D583;border-radius:30px;padding:5px 14px;font-weight:700;font-size:9pt;letter-spacing:2px;text-transform:uppercase;width:max-content;}
h1{font-family:'Inter Display';font-size:50pt;line-height:1.0;font-weight:800;letter-spacing:-1.5px;margin:18px 0 0;}
h1 em{font-style:normal;color:#32D583;}
.sub{font-size:14pt;color:#D0D5DD;margin-top:18px;max-width:5.6in;line-height:1.45;}
.spark{margin-top:.45in;}
.foot{margin-top:auto;display:flex;justify-content:space-between;align-items:flex-end;border-top:1px solid rgba(255,255,255,.15);padding-top:16px;}
.lv{display:flex;gap:8px;}
.lv div{width:.62in;text-align:center;font-size:7pt;font-weight:700;letter-spacing:1px;color:#98A2B3;}
.lv div b{display:block;height:6px;border-radius:3px;background:#32D583;margin-bottom:6px;}
.ed{font-size:8.5pt;color:#98A2B3;text-align:right;line-height:1.5;}
</style></head><body><div class='grid'></div><div class='glow'></div><div class='glow2'></div>
<div class='wrap'>
<div class='brand'>X<span>Trades</span></div>
<div class='tag'>Beginner Options Playbook</div>
<h1>Options Trading,<br><em>Level by Level.</em></h1>
<div class='sub'>Everything a new trader needs to go from "what's a call?" to reading alerts, sizing trades, and placing a well-planned first order.</div>
<div class='spark'>SPARK</div>
<div class='foot'>
<div class='lv'><div><b></b>LEVEL 1</div><div><b style='opacity:.85'></b>LEVEL 2</div><div><b style='opacity:.7'></b>LEVEL 3</div><div><b style='opacity:.55'></b>LEVEL 4</div><div><b style='opacity:.4'></b>LEVEL 5</div><div><b style='opacity:.25'></b>LEVEL 6</div></div>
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
            f"<defs><linearGradient id='g' x1='0' y1='0' x2='0' y2='1'><stop offset='0' stop-color='#32D583' stop-opacity='.35'/>"
            f"<stop offset='1' stop-color='#32D583' stop-opacity='0'/></linearGradient></defs>"
            f"<polygon points='{area}' fill='url(#g)'/><polyline points='{line}' fill='none' stroke='#32D583' stroke-width='2.5'/>"
            f"<circle cx='{xy[-1][0]-3:.1f}' cy='{xy[-1][1]:.1f}' r='5' fill='#32D583'/></svg>")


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
(work / "cover.html").write_text(COVER.replace("SPARK", spark()))


def render(body_html, overlay=""):
    (work / "body.html").write_text(page(body_html))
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
      "font-size:7.5pt;color:#98A2B3;border-top:1px solid #EAECF0;padding-top:7px}.f b{color:#0B1530}</style></head><body>"]
for i in range(npages):
    ov.append(f"<div class='pg'><div class='f'><span>XTrades &middot; Beginner Options Playbook</span>"
              f"<span>Educational only &middot; Not financial advice &nbsp;&middot;&nbsp; <b>{i+2}</b></span></div></div>")
ov.append("</body></html>")
(work / "overlay.html").write_text("".join(ov))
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
