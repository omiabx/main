"""Build the 14-day trial roadmap PDF, reusing the playbook's styles and branding."""
import re, sys, base64, subprocess
from pathlib import Path
from pypdf import PdfReader, PdfWriter
sys.path.insert(0, str(Path(__file__).parent))
from fonts import font_face_css
_FF = "<style>" + font_face_css() + "</style>"


def _inject(html_text):
    return html_text.replace("<meta charset='utf-8'>", "<meta charset='utf-8'>" + _FF, 1)

D = Path(__file__).parent
OUT = Path(sys.argv[1])
work = D / "work_trial"
work.mkdir(exist_ok=True)


def datauri(name):
    return "data:image/png;base64," + base64.b64encode((D / "assets" / name).read_bytes()).decode()


WORDMARK, MARK, CHIP = datauri("wordmark.png"), datauri("mark.png"), datauri("wordmark_chip.png")
css = (D / "style.css").read_text() + (D / "trial.css").read_text()
body = (D / "trial_body.html").read_text()


def bar14(n):
    segs = "".join(f'<span class="seg{" on" if i <= n else ""}"></span>' for i in range(1, 15))
    label = "Day 0 of 14" if n == 0 else f"Day {n} of 14"
    return f'<div class="lvbar d14">{segs}<span class="lvtxt">{label}</span></div>'


body = re.sub(r"\{\{BAR14:(\d+)\}\}", lambda m: bar14(int(m.group(1))), body)
body = body.replace("{{WORDMARK}}", WORDMARK)
body = body.replace('<div class="banner">', f'<div class="banner"><img class="bmark" src="{MARK}" alt="">')

# ---- cover: reuse the playbook cover's stylesheet ----
cover_css = re.search(r'COVER = """.*?<style>(.*?)</style>', (D / "build.py").read_text(), re.S).group(1)


def path14():
    w, h = 620, 150
    colors = ["#1ABCE7", "#5A2EDE", "#E85331"]
    pts = []
    for i in range(14):
        x = 22 + i * (w - 44) / 13
        y = h - 30 - (i / 13) ** 1.6 * (h - 62) + (8 if i % 2 else -4) * (1 - i / 13)
        pts.append((x, y))
    line = " ".join(f"{x:.1f},{y:.1f}" for x, y in pts)
    out = [f"<svg width='6.8in' viewBox='0 0 {w} {h}' xmlns='http://www.w3.org/2000/svg'>",
           "<defs><linearGradient id='l' x1='0' x2='1'><stop offset='0' stop-color='#1ABCE7'/>"
           "<stop offset='1' stop-color='#7B5CF0'/></linearGradient></defs>",
           f"<polyline points='{line}' fill='none' stroke='url(#l)' stroke-width='3' stroke-dasharray='2 7' stroke-linecap='round'/>"]
    for i, (x, y) in enumerate(pts):
        r = 13 if i in (6, 13) else 9.5
        c = colors[i % 3]
        out.append(f"<circle cx='{x:.1f}' cy='{y:.1f}' r='{r}' fill='#090F1F' stroke='{c}' stroke-width='2.6'/>")
        out.append(f"<text x='{x:.1f}' y='{y+3.8:.1f}' text-anchor='middle' font-family='Inter' font-weight='800' "
                   f"font-size='{10.5 if r > 10 else 8.5}' fill='#fff'>{i+1}</text>")
    x, y = pts[6]
    out.append(f"<text x='{x:.1f}' y='{y+32:.1f}' text-anchor='middle' font-family='Inter' font-weight='700' font-size='9' fill='#98A2B3' letter-spacing='1'>WEEK 1</text>")
    x, y = pts[13]
    out.append(f"<text x='{x-4:.1f}' y='{y-20:.1f}' text-anchor='end' font-family='Inter' font-weight='700' font-size='9' fill='#1ABCE7' letter-spacing='1'>GRADUATE</text>")
    out.append("</svg>")
    return "".join(out)


COVER = f"""<!DOCTYPE html><html><head><meta charset='utf-8'><style>{cover_css}</style></head><body>
<div class='grid'></div><div class='glow'></div><div class='glow2'></div><div class='glow3'></div><div class='topbar'></div>
<img class='water' src='{MARK}' alt=''>
<div class='wrap'>
<img class='logo' src='{WORDMARK}' alt='Xtrades'>
<div class='tag'>14-Day Trial Roadmap</div>
<h1>Your First<br><span style='color:#1ABCE7'>14</span> <span style='color:#7B5CF0'>Days.</span></h1>
<div class='sub'>A day-by-day plan for your XTrades trial. About 30 minutes a day to go from brand new to reading alerts, sizing trades, and practicing with confidence.</div>
<div class='spark'>{path14()}</div>
<div class='foot'>
<div class='lv'><div><b style='background:#1ABCE7'></b>LEARN</div><div><b style='background:#5A2EDE'></b>DO</div><div><b style='background:#E85331'></b>SERVER</div></div>
<div class='ed'>Companion to the XTrades<br>Beginner Options Playbook</div>
</div></div></body></html>"""

page = f"<!DOCTYPE html><html><head><meta charset='utf-8'><style>{css}</style></head><body>{body}</body></html>"
(work / "cover.html").write_text(_inject(COVER))
(work / "body.html").write_text(_inject(page))

render_js = r"""
const { chromium } = require('playwright');
const fs = require('fs');
(async () => {
  const [a, b, c] = process.argv.slice(2);
  const br = await chromium.launch(); const p = await br.newPage();
  for (const [html, bg] of [[a, true], [b, true], [c, false]]) {
    if (!html) continue;
    await p.setContent(fs.readFileSync(html, 'utf8'), { waitUntil: 'networkidle' });
    await p.evaluate(() => document.fonts.ready);
    await p.pdf({ path: html.replace('.html', '.pdf'), format: 'Letter', printBackground: bg, preferCSSPageSize: true });
  }
  await br.close();
})();
"""
(work / "render.js").write_text(render_js)
subprocess.run(["node", str(work / "render.js"), str(work / "cover.html"), str(work / "body.html")], check=True)
bodypdf = PdfReader(str(work / "body.pdf"))
n = len(bodypdf.pages)

ov = ["<!DOCTYPE html><html><head><meta charset='utf-8'><style>@page{size:Letter;margin:0}body{margin:0;font-family:Inter}"
      ".pg{width:8.5in;height:11in;position:relative;break-after:page}"
      ".f{position:absolute;left:.78in;right:.78in;bottom:.4in;display:flex;justify-content:space-between;align-items:center;"
      "font-size:7.5pt;color:#98A2B3;border-top:1px solid #EAECF0;padding-top:7px}.f b{color:#090F1F}"
      ".f .lg{display:flex;align-items:center;gap:8px}.f .chip{height:15px}</style></head><body>"]
for i in range(n):
    ov.append(f"<div class='pg'><div class='f'><span class='lg'><img class='chip' src='{CHIP}'>14-Day Trial Roadmap</span>"
              f"<span>Educational only &middot; Not financial advice &nbsp;&middot;&nbsp; <b>{i+2}</b></span></div></div>")
ov.append("</body></html>")
(work / "overlay.html").write_text(_inject("".join(ov)))
subprocess.run(["node", str(work / "render.js"), "", "", str(work / "overlay.html")], check=True)
over = PdfReader(str(work / "overlay.pdf"))

w = PdfWriter()
w.add_page(PdfReader(str(work / "cover.pdf")).pages[0])
for pg, o in zip(bodypdf.pages, over.pages):
    pg.merge_page(o)
    w.add_page(pg)
w.add_metadata({"/Title": "XTrades 14-Day Trial Roadmap", "/Author": "XTrades",
                "/Subject": "A day-by-day plan for new options traders during the XTrades trial"})
with open(OUT, "wb") as f:
    w.write(f)
print("pages:", n + 1)
