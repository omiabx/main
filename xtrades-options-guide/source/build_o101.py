"""Build the trade troubleshooting guide PDF, reusing the playbook's styles and branding."""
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
work = D / "work_o101"
work.mkdir(exist_ok=True)


def datauri(name):
    return "data:image/png;base64," + base64.b64encode((D / "assets" / name).read_bytes()).decode()


WORDMARK, MARK, CHIP = datauri("wordmark.png"), datauri("mark.png"), datauri("wordmark_chip.png")
css = (D / "style.css").read_text() + (D / "ts.css").read_text() + (D / "tss.css").read_text() + (D / "o101.css").read_text()
body = (D / "o101_body.html").read_text()


body = body.replace("{{WORDMARK}}", WORDMARK)
body = body.replace('<div class="banner">', f'<div class="banner"><img class="bmark" src="{MARK}" alt="">')

# ---- cover: reuse the playbook cover's stylesheet ----
cover_css = re.search(r'COVER = """.*?<style>(.*?)</style>', (D / "build.py").read_text(), re.S).group(1)


CAT = {1: ("#1ABCE7", "#E3F6FC", "#0A7FA6"), 2: ("#5A2EDE", "#EEE9FD", "#4A22C4"), 3: ("#E85331", "#FDECE7", "#C23C1C"),
       4: ("#D92D20", "#FEE4E2", "#B42318"), 5: ("#F79009", "#FEF0C7", "#B54708"), 6: ("#0E9384", "#CCFBEF", "#107569")}


def flowchart():
    W = 680
    qx, qw, qh = 20, 410, 58
    rx, rw = 482, 178
    y0, step = 70, 84
    Q = [
        (["Did you write down your target, stop, time stop,", "and size before you entered?"], "NO", "YES",
         2, "ENTRY FAILURE", ["No plan to judge it by.", "Entry fixes, p. 2"]),
        (["Was your risk within your rule (1–2% of your", "account), counting related positions together?"], "NO", "YES",
         4, "SIZING FAILURE", ["Too big or too", "concentrated. Sizing, p. 2"]),
        (["Did the stock move your way, but the option", "still lost money?"], "YES", "NO",
         1, "PRICING FAILURE", ["Right idea, wrong option.", "Pricing, p. 2"]),
        (["Was it a real setup at your planned price?", "(No chasing, no FOMO, not fighting the market)"], "NO", "YES",
         2, "ENTRY FAILURE", ["Flawed from the start.", "Entry, p. 2"]),
        (["Did you follow your exit plan exactly:", "stop, target, and time stop?"], "NO", "YES",
         3, "EXIT FAILURE", ["The plan broke in the", "moment. Exit, p. 2"]),
    ]
    H = y0 + step * 5 + 160
    o = [f"<svg viewBox='0 0 {W} {H}' xmlns='http://www.w3.org/2000/svg' font-family='Inter'>",
         "<defs><marker id='ah' viewBox='0 0 10 10' refX='8' refY='5' markerWidth='7' markerHeight='7' orient='auto-start-reverse'>"
         "<path d='M0,0 L10,5 L0,10 z' fill='#98A2B3'/></marker></defs>"]
    cx = qx + qw / 2
    # start pill
    o.append(f"<rect x='{cx-130}' y='8' width='260' height='40' rx='20' fill='#FDECE7' stroke='#E85331' stroke-width='1.6'/>")
    o.append(f"<text x='{cx}' y='33' text-anchor='middle' font-size='14' font-weight='800' fill='#C23C1C'>Your trade lost money</text>")
    o.append(f"<line x1='{cx}' y1='48' x2='{cx}' y2='{y0-2}' stroke='#98A2B3' stroke-width='2' marker-end='url(#ah)'/>")
    for i, (lines, side, down, cat, title, sub) in enumerate(Q):
        y = y0 + i * step
        o.append(f"<rect x='{qx}' y='{y}' width='{qw}' height='{qh}' rx='12' fill='#090F1F'/>")
        o.append(f"<rect x='{qx}' y='{y}' width='5' height='{qh}' rx='2' fill='#1ABCE7'/>")
        o.append(f"<text x='{qx+22}' y='{y+34}' font-size='14' font-weight='800' fill='#1ABCE7'>Q{i+1}</text>")
        for j, ln in enumerate(lines):
            o.append(f"<text x='{qx+62}' y='{y+25+j*18}' font-size='12.6' font-weight='500' fill='#fff'>{ln}</text>")
        # side arrow + result
        c, tint, dark = CAT[cat]
        my = y + qh / 2
        o.append(f"<line x1='{qx+qw}' y1='{my}' x2='{rx-4}' y2='{my}' stroke='#98A2B3' stroke-width='2' marker-end='url(#ah)'/>")
        o.append(f"<text x='{(qx+qw+rx)/2}' y='{my-7}' text-anchor='middle' font-size='10.5' font-weight='800' fill='{dark}' letter-spacing='1'>{side}</text>")
        o.append(f"<rect x='{rx}' y='{y+2}' width='{rw}' height='{qh-4}' rx='10' fill='{tint}'/>")
        o.append(f"<rect x='{rx}' y='{y+2}' width='5' height='{qh-4}' rx='2' fill='{c}'/>")
        o.append(f"<text x='{rx+16}' y='{y+20}' font-size='10.5' font-weight='800' fill='{dark}' letter-spacing='1'>{title}</text>")
        for j, ln in enumerate(sub):
            o.append(f"<text x='{rx+16}' y='{y+35+j*14}' font-size='11' fill='#344054'>{ln}</text>")
        # down arrow
        ny = y + step
        o.append(f"<line x1='{cx}' y1='{y+qh}' x2='{cx}' y2='{ny-2}' stroke='#98A2B3' stroke-width='2' marker-end='url(#ah)'/>")
        o.append(f"<text x='{cx+10}' y='{y+qh+22}' font-size='10.5' font-weight='800' fill='#475467' letter-spacing='1'>{down}</text>")
    # good loss end
    y = y0 + 5 * step
    o.append(f"<rect x='{qx}' y='{y}' width='{qw}' height='60' rx='12' fill='#E3F6FC' stroke='#1ABCE7' stroke-width='1.8'/>")
    o.append(f"<text x='{qx+22}' y='{y+26}' font-size='14' font-weight='800' fill='#0A7FA6' letter-spacing='1'>GOOD LOSS</text>")
    o.append(f"<text x='{qx+22}' y='{y+45}' font-size='12' fill='#344054'>Your process worked. Log it and change nothing.</text>")
    # side notes
    y += 74
    notes = [(5, "ALSO ASK", ["Was it a revenge, FOMO, or boredom", "trade? Were you tired or distracted?"], "Mindset fixes, p. 2"),
             (6, "FOLLOWING AN ALERT?", ["Compare your entry, size, and exits", "with the trader's."], "Alerts fixes, p. 2")]
    bw = (W - 2 * qx - 16) / 2
    for k, (cat, ttl, lines, go) in enumerate(notes):
        c, tint, dark = CAT[cat]
        x = qx + k * (bw + 16)
        o.append(f"<rect x='{x}' y='{y}' width='{bw}' height='84' rx='12' fill='{tint}' stroke='{c}' stroke-width='1.6' stroke-dasharray='6 5'/>")
        o.append(f"<text x='{x+16}' y='{y+24}' font-size='10.5' font-weight='800' fill='{dark}' letter-spacing='1'>{ttl}</text>")
        for j, ln in enumerate(lines):
            o.append(f"<text x='{x+16}' y='{y+40+j*15}' font-size='11.5' fill='#344054'>{ln}</text>")
        o.append(f"<text x='{x+16}' y='{y+73}' font-size='11.5' font-weight='800' fill='{dark}'>&#8594; {go}</text>")
    o.append("</svg>")
    return "".join(o)


def cover_chart():
    import random
    random.seed(5)
    w, h, n = 620, 170, 30
    price, data = 100.0, []
    for i in range(n):
        o = price
        drift = 0.9 if i < 9 else -1.5
        c = o + random.gauss(drift, 1.6)
        if i in (12, 17, 23):
            c = o + abs(random.gauss(1.2, 0.5))
        hi = max(o, c) + abs(random.gauss(0.6, 0.4))
        lo = min(o, c) - abs(random.gauss(0.6, 0.4))
        data.append((o, hi, lo, c))
        price = c
    lo_all, hi_all = min(d[2] for d in data), max(d[1] for d in data)
    Y = lambda v: 12 + (hi_all - v) / (hi_all - lo_all) * (h - 24)
    stp = w / n
    bw = stp * 0.55
    out = [f"<svg width='6.8in' viewBox='0 0 {w} {h}' xmlns='http://www.w3.org/2000/svg' style='overflow:visible'>"]
    for i, (o, hi, lo, c) in enumerate(data):
        x = stp * i + stp / 2
        col = "#1ABCE7" if c >= o else "#E85331"
        op = "1" if 14 <= i <= 21 else ".55"
        out.append(f"<g opacity='{op}'><line x1='{x:.1f}' x2='{x:.1f}' y1='{Y(hi):.1f}' y2='{Y(lo):.1f}' stroke='{col}' stroke-width='2'/>")
        out.append(f"<rect x='{x-bw/2:.1f}' y='{Y(max(o,c)):.1f}' width='{bw:.1f}' height='{max(Y(min(o,c))-Y(max(o,c)),2):.1f}' rx='2' fill='{col}'/></g>")
    mx = stp * 17.5
    my = (Y(data[15][0]) + Y(data[20][3])) / 2
    r = 66
    out.append(f"<circle cx='{mx:.1f}' cy='{my:.1f}' r='{r}' fill='rgba(26,188,231,.08)' stroke='#1ABCE7' stroke-width='5'/>")
    hx, hy = mx + r * 0.72, my + r * 0.72
    out.append(f"<line x1='{hx:.1f}' y1='{hy:.1f}' x2='{hx+46:.1f}' y2='{hy+46:.1f}' stroke='#7B5CF0' stroke-width='13' stroke-linecap='round'/>")
    out.append("</svg>")
    return out and "".join(out)


COVER = f"""<!DOCTYPE html><html><head><meta charset='utf-8'><style>{cover_css}</style></head><body>
<div class='grid'></div><div class='glow'></div><div class='glow2'></div><div class='glow3'></div><div class='topbar'></div>
<img class='water' src='{MARK}' alt=''>
<div class='wrap'>
<img class='logo' src='{WORDMARK}' alt='Xtrades'>
<div class='tag'>Trade Troubleshooting Guide</div>
<h1>Why Did My<br><span style='color:#1ABCE7'>Trade</span> <span style='color:#7B5CF0'>Fail?</span></h1>
<div class='sub'>A step-by-step system for finding exactly what went wrong with a losing trade, and fixing it so it doesn't happen again.</div>
<div class='spark'>{cover_chart()}</div>
<div class='foot'>
<div class='lv'>{''.join(f"<div><b style='background:{CAT[i][0]}'></b>{t}</div>" for i, t in enumerate(['PRICING','ENTRY','EXIT','SIZING','MINDSET','ALERTS'], 1))}</div>
<div class='ed'>Includes 22 failure fixes,<br>4 case files &amp; worksheets</div>
</div></div></body></html>"""

from charts import payoff_svg, GREEN, RED, GOLD, PURPLE
body = body.replace("{{CALLCHART}}", payoff_svg(lambda x: max(x - 105, 0) * 100 - 200, 90, 118,
    [(105, "Strike $105", PURPLE), (107, "Breakeven $107", GOLD)], "1 XYZ $105 call bought for $2.00 ($200): profit/loss at expiration", h=230))




def write_body(b):
    (work / "body.html").write_text(_inject(f"<!DOCTYPE html><html><head><meta charset='utf-8'><style>{css}</style></head><body>{b}</body></html>"))


write_body(re.sub(r"\{\{P:(.+?)\}\}", "00", body))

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
subprocess.run(["node", str(work / "render.js"), "", str(work / "body.html")], check=True)
texts = [re.sub(r"\s+", " ", p.extract_text() or "") for p in PdfReader(str(work / "body.pdf")).pages]
refs = {}
for key in re.findall(r"\{\{P:(.+?)\}\}", body):
    refs[key] = next(i + 2 for i, t in enumerate(texts) if key in t)
print("page refs:", refs)
n0 = len(texts)
write_body(re.sub(r"\{\{P:(.+?)\}\}", lambda m: str(refs[m.group(1)]), body))
subprocess.run(["node", str(work / "render.js"), "", str(work / "body.html")], check=True)
bodypdf = PdfReader(str(work / "body.pdf"))
assert len(bodypdf.pages) == n0
n = len(bodypdf.pages)

ov = ["<!DOCTYPE html><html><head><meta charset='utf-8'><style>@page{size:Letter;margin:0}body{margin:0;font-family:Inter}"
      ".pg{width:8.5in;height:11in;position:relative;break-after:page}"
      ".f{position:absolute;left:.78in;right:.78in;bottom:.4in;display:flex;justify-content:space-between;align-items:center;"
      "font-size:7.5pt;color:#98A2B3;border-top:1px solid #EAECF0;padding-top:7px}.f b{color:#090F1F}"
      ".f .dc{color:#5A2EDE;font-weight:700;text-decoration:underline;text-underline-offset:2px;text-decoration-thickness:1px}.f .lg{display:flex;align-items:center;gap:8px}.f .chip{height:15px}</style></head><body>"]
for i in range(n):
    ov.append(f"<div class='pg'><div class='f'><span class='lg'><img class='chip' src='{CHIP}'>Options 101</span>"
              f"<a class='dc' href='https://discord.gg/3TKwgWMTQa'>Discord Server</a>"
              f"<span>Educational only &middot; Not financial advice &nbsp;&middot;&nbsp; <b>{i+1}</b></span></div></div>")
ov.append("</body></html>")
(work / "overlay.html").write_text(_inject("".join(ov)))
subprocess.run(["node", str(work / "render.js"), "", "", str(work / "overlay.html")], check=True)
over = PdfReader(str(work / "overlay.pdf"))

w = PdfWriter()
for pg, o in zip(bodypdf.pages, over.pages):
    pg.merge_page(o)
    w.add_page(pg)
w.add_metadata({"/Title": "XTrades Options 101", "/Author": "XTrades",
                "/Subject": "What options are, explained for beginners"})
with open(OUT, "wb") as f:
    w.write(f)
print("pages:", n)
