"""Small SVG chart helpers for the guide."""

GREEN = "#12B76A"
RED = "#F04438"
NAVY = "#090F1F"
INK = "#1D2939"
MUTED = "#667085"
GRID = "#E4E7EC"
GOLD = "#E85331"
PURPLE = "#5A2EDE"
CYAN = "#1ABCE7"


def _fmt_money(v):
    s = f"${abs(v):,.0f}"
    return ("-" if v < 0 else ("+" if v > 0 else "")) + s


def payoff_svg(pnl, xmin, xmax, marks, title, w=560, h=250, xstep=5, ystep=None):
    """pnl: function(S)->P/L in dollars. marks: list of (x, label, color)."""
    pad_l, pad_r, pad_t, pad_b = 62, 18, 30, 40
    pw, ph = w - pad_l - pad_r, h - pad_t - pad_b
    n = 400
    xs = [xmin + (xmax - xmin) * i / n for i in range(n + 1)]
    ys = [pnl(x) for x in xs]
    ymin, ymax = min(ys + [0]), max(ys + [0])
    span = ymax - ymin
    ymin -= span * 0.12
    ymax += span * 0.12
    if ystep is None:
        raw = span / 4
        for s in (50, 100, 200, 250, 500, 1000):
            if s >= raw:
                ystep = s
                break

    def X(x):
        return pad_l + (x - xmin) / (xmax - xmin) * pw

    def Y(y):
        return pad_t + (ymax - y) / (ymax - ymin) * ph

    out = [f'<svg viewBox="0 0 {w} {h}" xmlns="http://www.w3.org/2000/svg" class="chart">']
    out.append(f'<text x="{pad_l}" y="18" class="ct">{title}</text>')
    # grid + y labels
    import math
    y0 = math.ceil(ymin / ystep) * ystep
    y = y0
    while y <= ymax:
        out.append(f'<line x1="{pad_l}" x2="{w-pad_r}" y1="{Y(y):.1f}" y2="{Y(y):.1f}" stroke="{GRID}" stroke-width="1"/>')
        out.append(f'<text x="{pad_l-8}" y="{Y(y)+4:.1f}" text-anchor="end" class="cl">{_fmt_money(y)}</text>')
        y += ystep
    # x labels
    x = math.ceil(xmin / xstep) * xstep
    while x <= xmax:
        out.append(f'<text x="{X(x):.1f}" y="{h-pad_b+18}" text-anchor="middle" class="cl">${x:g}</text>')
        x += xstep
    out.append(f'<text x="{pad_l+pw/2}" y="{h-6}" text-anchor="middle" class="cl">Stock price at expiration</text>')
    # zero line
    out.append(f'<line x1="{pad_l}" x2="{w-pad_r}" y1="{Y(0):.1f}" y2="{Y(0):.1f}" stroke="{INK}" stroke-width="1.2"/>')
    # fills
    pos = " ".join(f"{X(a):.1f},{Y(max(b,0)):.1f}" for a, b in zip(xs, ys))
    neg = " ".join(f"{X(a):.1f},{Y(min(b,0)):.1f}" for a, b in zip(xs, ys))
    out.append(f'<polygon points="{X(xmin):.1f},{Y(0):.1f} {pos} {X(xmax):.1f},{Y(0):.1f}" fill="{GREEN}" fill-opacity="0.14"/>')
    out.append(f'<polygon points="{X(xmin):.1f},{Y(0):.1f} {neg} {X(xmax):.1f},{Y(0):.1f}" fill="{RED}" fill-opacity="0.12"/>')
    line = " ".join(f"{X(a):.1f},{Y(b):.1f}" for a, b in zip(xs, ys))
    out.append(f'<polyline points="{line}" fill="none" stroke="{NAVY}" stroke-width="2.6" stroke-linejoin="round"/>')
    # marks
    for i, (mx, label, color) in enumerate(marks):
        out.append(f'<line x1="{X(mx):.1f}" x2="{X(mx):.1f}" y1="{pad_t}" y2="{h-pad_b}" stroke="{color}" stroke-width="1.4" stroke-dasharray="4 4"/>')
        ty = pad_t + 12 + i * 15
        anchor = "start"
        tx = X(mx) + 6
        if X(mx) > pad_l + pw * 0.72:
            anchor, tx = "end", X(mx) - 6
        out.append(f'<text x="{tx:.1f}" y="{ty}" text-anchor="{anchor}" class="cm" fill="{color}">{label}</text>')
    out.append(f'<text x="{w-pad_r-4}" y="{Y(ymax)+14:.1f}" text-anchor="end" class="cz" fill="{GREEN}">PROFIT ZONE</text>')
    out.append(f'<text x="{pad_l+6}" y="{Y(ymin)-6:.1f}" class="cz" fill="{RED}">LOSS ZONE</text>')
    out.append("</svg>")
    return "".join(out)


def theta_svg(w=560, h=240):
    pad_l, pad_r, pad_t, pad_b = 52, 20, 30, 42
    pw, ph = w - pad_l - pad_r, h - pad_t - pad_b

    def X(d):  # d = days to expiration, 90 on left -> 0 on right
        return pad_l + (90 - d) / 90 * pw

    def Y(v):
        return pad_t + (100 - v) / 100 * ph

    pts = [(d, (d / 90) ** 0.5 * 100) for d in [90 - i * 0.25 for i in range(361)]]
    out = [f'<svg viewBox="0 0 {w} {h}" xmlns="http://www.w3.org/2000/svg" class="chart">']
    out.append(f'<text x="{pad_l}" y="18" class="ct">How time value melts away (same stock price, nothing else changes)</text>')
    out.append(f'<rect x="{X(30):.1f}" y="{pad_t}" width="{X(0)-X(30):.1f}" height="{ph}" fill="{RED}" fill-opacity="0.08"/>')
    out.append(f'<text x="{(X(30)+X(0))/2:.1f}" y="{pad_t+16}" text-anchor="middle" class="cm" fill="{RED}">Decay speeds up</text>')
    out.append(f'<text x="{(X(30)+X(0))/2:.1f}" y="{pad_t+30}" text-anchor="middle" class="cm" fill="{RED}">in the last 30 days</text>')
    for v in (0, 25, 50, 75, 100):
        out.append(f'<line x1="{pad_l}" x2="{w-pad_r}" y1="{Y(v):.1f}" y2="{Y(v):.1f}" stroke="{GRID}"/>')
        out.append(f'<text x="{pad_l-8}" y="{Y(v)+4:.1f}" text-anchor="end" class="cl">{v}%</text>')
    for d in (90, 75, 60, 45, 30, 15, 0):
        out.append(f'<text x="{X(d):.1f}" y="{h-pad_b+18}" text-anchor="middle" class="cl">{d}</text>')
    out.append(f'<text x="{pad_l+pw/2}" y="{h-6}" text-anchor="middle" class="cl">Days until expiration</text>')
    out.append(f'<text transform="translate(14,{pad_t+ph/2}) rotate(-90)" text-anchor="middle" class="cl">Time value left</text>')
    line = " ".join(f"{X(d):.1f},{Y(v):.1f}" for d, v in pts)
    out.append(f'<polyline points="{line}" fill="none" stroke="{NAVY}" stroke-width="2.6"/>')
    for d in (60, 30, 7):
        v = (d / 90) ** 0.5 * 100
        out.append(f'<circle cx="{X(d):.1f}" cy="{Y(v):.1f}" r="4" fill="{GOLD}"/>')
        out.append(f'<text x="{X(d)-8:.1f}" y="{Y(v)+18:.1f}" text-anchor="end" class="cm" fill="{INK}">{d}d: {v:.0f}%</text>')
    out.append("</svg>")
    return "".join(out)


def level_bar(n, total=6):
    segs = []
    for i in range(1, total + 1):
        cls = "seg on" if i <= n else "seg"
        segs.append(f'<span class="{cls}"></span>')
    return f'<div class="lvbar">{"".join(segs)}<span class="lvtxt">{n} of {total}</span></div>'


def roadmap_svg(levels, w=640, h=150):
    out = [f'<svg viewBox="0 0 {w} {h}" xmlns="http://www.w3.org/2000/svg" class="chart">']
    n = len(levels)
    x0, x1, cy = 50, w - 50, 52
    out.append(f'<line x1="{x0}" x2="{x1}" y1="{cy}" y2="{cy}" stroke="{GRID}" stroke-width="6" stroke-linecap="round"/>')
    out.append(f'<line x1="{x0}" x2="{x1}" y1="{cy}" y2="{cy}" stroke="{PURPLE}" stroke-width="6" stroke-linecap="round" stroke-dasharray="2 14" opacity="0.7"/>')
    for i, (num, name) in enumerate(levels):
        x = x0 + (x1 - x0) * i / (n - 1)
        out.append(f'<circle cx="{x:.1f}" cy="{cy}" r="22" fill="{NAVY}"/>')
        out.append(f'<circle cx="{x:.1f}" cy="{cy}" r="22" fill="none" stroke="{[CYAN, PURPLE, GOLD][i % 3]}" stroke-width="3"/>')
        out.append(f'<text x="{x:.1f}" y="{cy+6}" text-anchor="middle" class="rn">{num}</text>')
        words = name.split(" ")
        lines, cur = [], ""
        for wd in words:
            if len(cur) + len(wd) > 12 and cur:
                lines.append(cur)
                cur = wd
            else:
                cur = (cur + " " + wd).strip()
        lines.append(cur)
        for j, ln in enumerate(lines):
            out.append(f'<text x="{x:.1f}" y="{cy+44+j*14}" text-anchor="middle" class="rl">{ln}</text>')
    out.append("</svg>")
    return "".join(out)
