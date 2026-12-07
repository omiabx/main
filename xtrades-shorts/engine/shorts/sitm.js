// $SITM: what is a stock split? Indices: vo/vo_sitm.words.json
var SHORT = {
  ticker: '$SITM',
  build() {
    const A = at; this.ctaIdx = 141;
    this.dates = [{ t: 0, text: 'DEC 7' }, { t: A(50), text: 'DEC 4' }, { t: A(55), text: 'DEC 7' }, { t: A(115), text: 'Q3 2026' }, { t: A(128), text: 'DEC 31' }];
    this.scenes = [
      { t: 0, step: 'STEP 1 · THE SPLIT', draw() {
          heroText('3-FOR-1', 540, 470, { color: C.G, t0: A(4), size: 200, id: 1 });
          const k = ease(prog(A(14), 0.6));
          if (k < 1) isoBox({ x: 540, y: 1300, w: 2.2, d: 2.2, h: 6, u: 66, color: C.G, floors: 9, t0: A(0), id: 2, alpha: 1 - k });
          if (vis(A(14))) { reg('whoosh', A(14)); for (let i = 0; i < 3; i++) isoBox({ x: lerp(540, 250 + i * 290, k), y: 1300, w: 2.2, d: 2.2, h: 2, u: 66, color: C.G, floors: 3, t0: A(14) + i * 0.08, id: 3 + i }); }
        } },
      { t: A(18), step: 'STEP 2 · THE PIZZA', draw() {
          pizza(540, 1000, 330, A(18), A(27), A(31), A(44));
        } },
      { t: A(48), step: 'STEP 3 · THE MATH', draw() {
          heroText('$424.31', 540, 470, { color: C.G, t0: A(53), size: 190, id: 1, alpha: 1 - ease(prog(A(60), 0.3)) });
          tag('÷ 3', 540, 650, { color: C.N, t0: A(60), size: 90, alpha: 1 - ease(prog(A(67), 0.3)) });
          heroText('$141.44', 540, 470, { color: C.G, t0: A(64), size: 190, id: 1, alpha: 1 - ease(prog(A(67), 0.3)) });
          heroText('−8.0%', 540, 470, { color: C.R, t0: A(68), size: 200, id: 1 });
          tag('$130.09', 540, 650, { color: C.R, t0: A(73), size: 90, sfx: 'impact' });
          isoBox({ x: 230, y: 1300, w: 1.8, d: 1.8, h: 5.4, u: 60, color: C.G, floors: 8, t0: A(53), id: 6, alpha: vis(A(64)) ? 0.4 : 1 });
          const red = vis(A(67)); const h = red ? lerp(1.8, 1.66, ease(prog(A(67), 0.5))) : 1.8;
          for (let i = 0; i < 3; i++) isoBox({ x: 540 + i * 170, y: 1300, w: 1.8, d: 1.8, h, u: 60, color: red ? C.R : C.G, floors: 2, t0: A(64) + i * 0.08, id: 7 + i });
        } },
      { t: A(74), step: 'STEP 4 · THE VALUE', draw() {
          isoBox({ x: 260, y: 1250, w: 1.8, d: 1.8, h: 5.4, u: 60, color: C.G, floors: 8, t0: A(74), id: 6 });
          mono('1 × $424.31', 260, 1350, { t0: A(74) + 0.2, color: C.G, size: 28, bold: true });
          tag('=', 470, 1000, { color: C.N, t0: A(78), size: 110 });
          for (let i = 0; i < 3; i++) isoBox({ x: 700 + (i - 1) * 0 , y: 1250 - i * 1.8 * 60, w: 1.8, d: 1.8, h: 1.8, u: 60, color: vis(A(84)) && i === 2 ? C.R : C.G, floors: 2, t0: A(75) + i * 0.1, id: 6 });
          mono('3 × $141.44', 700, 1350, { t0: A(75) + 0.3, color: C.G, size: 28, bold: true });
          tag('−8.0%', 860, 820, { color: C.R, t0: A(84), size: 64 });
        } },
      { t: A(91), step: 'STEP 5 · THE REASON', draw() {
          isoBox({ x: 270, y: 1180, w: 1.8, d: 1.8, h: 6, u: 60, color: C.R, floors: 9, t0: A(97), id: 10 });
          tag('$424.31', 270, 1280, { color: C.R, t0: A(99), size: 56 });
          isoBox({ x: 800, y: 1180, w: 1.8, d: 1.8, h: 2, u: 60, color: C.G, floors: 3, t0: A(103), id: 11 });
          tag('$141.44', 800, 1280, { color: C.G, t0: A(105), size: 56 });
          person(540, 1390, 130, C.N, A(92), 12);
          arrow(610, 1300, 730, 1210, { color: C.G, t0: A(107) });
        } },
      { t: A(108), step: 'STEP 6 · THE BUSINESS', draw() {
          heroText('+257%', 540, 470, { color: C.G, t0: A(120), size: 250, id: 1 });
          mono('$298.7M · SITIME Q3 RELEASE', 540, 610, { t0: A(120) + 0.4, color: C.D, size: 24 });
          isoBox({ x: 330, y: 1320, w: 1.8, d: 1.8, h: 1.6, u: 62, color: C.D, floors: 2, t0: A(113), id: 13 });
          mono('Q3 2025', 330, 1410, { t0: A(113), color: C.D, size: 22 });
          isoBox({ x: 760, y: 1320, w: 1.8, d: 1.8, h: 1.6 * 3.57, u: 62, color: C.G, floors: 7, t0: A(119), id: 14 });
          mono('Q3 2026', 760, 1410, { t0: A(119), color: C.G, size: 22 });
        } },
      { t: A(121), step: 'STEP 7 · MY BIAS', draw() {
          stamp('BULLISH', 540, 560, A(126));
          isoBox({ x: 540, y: 1180, w: 1.8, d: 1.8, h: 1.8, u: 60, color: C.G, floors: 2, t0: A(121), id: 15 });
          mono('$130.09', 760, 1110, { t0: A(121) + 0.2, color: C.G, size: 28, bold: true });
          dashLine(140, 1260, 940, 1260, { color: C.R, t0: A(134), sfx: 'whoosh' });
          tag('$128.09', 540, 1340, { color: C.R, t0: A(134), size: 60 });
          mono('DEC 7', 540, 1405, { t0: A(137), color: C.D, size: 22 });
        } },
      { t: A(141), end: true },
    ];
  },
  thumbDate: 'DEC 7',
  thumb() {
    isoBox({ x: 230, y: 1230, w: 1.8, d: 1.8, h: 6, u: 60, color: C.G, floors: 9, t0: -9, still: true });
    arrow(370, 1000, 470, 1000, { color: C.N, t0: -9, lw: 8, head: 36 });
    for (let i = 0; i < 3; i++) isoBox({ x: 600 + i * 150, y: 1230, w: 1.8, d: 1.8, h: 2, u: 60, color: C.G, floors: 3, t0: -9, still: true });
    heroText('÷3', 540, 560, { color: C.G, t0: -9, size: 340, sfx: null, lint: false });
    stamp('BULLISH', 540, 1430, -9, { size: 92 });
    mono('SITM', 540, 1590, { t0: -9, color: C.N, size: 64, bold: true, lint: false, noDrift: true });
  },
};
// isometric pizza: disc that gets cut into 3 slices, slices separate, then a dashed ring shows the same total
function pizza(cx, cy, R, t0, tCut, tSep, tSame) {
  if (T < t0) return; reg('appear', t0); const k = easeBack(prog(t0, 0.5)); const [dx, dy] = drift(80, 5); cx += dx; cy += dy;
  const sep = vis(tSep) ? 46 * ease(prog(tSep, 0.6)) : 0; if (vis(tSep)) reg('whoosh', tSep);
  const th = 0.12; const pt = (a, r, z) => P(cx, cy, R * k, Math.cos(a) * r, Math.sin(a) * r, z);
  ctx.save(); ctx.lineJoin = 'round';
  for (let s = 0; s < 3; s++) {
    const a0 = s * 2 * Math.PI / 3 - Math.PI / 2, a1 = a0 + 2 * Math.PI / 3, am = (a0 + a1) / 2;
    const ox = Math.cos(am) * sep, oy = Math.sin(am) * sep * 0.58;
    const cut = vis(tCut);
    ctx.save(); ctx.translate(ox, oy);
    const arc = z => { const pts = []; for (let i = 0; i <= 30; i++) pts.push(pt(lerp(a0, a1, i / 30), 1, z)); return pts; };
    const top = arc(0), bot = arc(-th);
    ctx.fillStyle = rgba(C.G, 0.07); poly([pt(0, 0, 0), ...top]); ctx.fill();
    glow(C.G, 14); ctx.strokeStyle = C.G; ctx.lineWidth = 2.4;
    poly(top, false); ctx.stroke(); poly(bot, false); ctx.globalAlpha = 0.5; ctx.stroke(); ctx.globalAlpha = 1;
    for (let i = 0; i <= 30; i += 6) { poly([top[i], bot[i]], false); ctx.globalAlpha = 0.4; ctx.stroke(); ctx.globalAlpha = 1; }
    if (cut) { const ck = ease(prog(tCut + s * 0.12, 0.3)); ctx.strokeStyle = C.N; glow(C.N, 10); const c0 = pt(0, 0, 0), e = pt(a0, 1, 0); poly([c0, [lerp(c0[0], e[0], ck), lerp(c0[1], e[1], ck)]], false); ctx.stroke(); }
    // toppings
    noGlow(); ctx.fillStyle = rgba(C.G, 0.5);
    for (let j = 0; j < 4; j++) { const aa = lerp(a0, a1, (j + 0.5) / 4), rr = 0.35 + 0.4 * ((j * 37 + s * 11) % 10) / 10; const q = pt(aa, rr, 0); ctx.beginPath(); ctx.ellipse(q[0], q[1], 14, 8, 0, 0, 7); ctx.fill(); }
    ctx.restore();
  }
  if (vis(tCut)) reg('tick', tCut);
  if (vis(tSame)) { const kk = ease(prog(tSame, 0.6)); ctx.setLineDash([12, 10]); ctx.strokeStyle = rgba(C.B, 0.9 * kk); ctx.lineWidth = 3; glow(C.B, 12); const pts = []; for (let i = 0; i <= 60; i++) pts.push(pt(i / 60 * Math.PI * 2, 1 + 0.32, 0)); poly(pts); ctx.stroke(); reg('whoosh', tSame); }
  noGlow(); ctx.restore();
}
