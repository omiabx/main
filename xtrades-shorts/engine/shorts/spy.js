// $SPY: what is the VIX? Indices: vo/vo_spy.words.json
var SHORT = {
  ticker: '$SPY',
  build() {
    const A = at; this.ctaIdx = 164;
    this.dates = [{ t: 0, text: 'DEC 7' }, { t: A(56), text: 'DEC 3' }, { t: A(64), text: 'DEC 7' }, { t: A(109), text: 'DEC 9' }];
    this.scenes = [
      { t: 0, step: 'STEP 1 · THE GAUGE', draw() {
          gauge(540, 1130, 320, A(0), vis(A(8)) ? lerp(10, 23.26, easeBack(prog(A(8), 0.8))) : 10);
          heroText('23.26', 540, 470, { color: C.R, t0: A(8), size: 240, id: 1 });
          mono('CBOE VOLATILITY INDEX', 540, 1200, { t0: A(5), color: C.D, size: 22 });
          mono('FOMC · DEC 9 · 2:00 PM ET', 540, 1340, { t0: A(16), color: C.B, size: 30, bold: true });
        } },
      { t: A(20), step: 'STEP 2 · THE MATH', draw() {
          cubeGrid({ x: 540, y: 650, cols: 20, rows: 25, u: 12, gap: 0.75, t0: A(28), stagger: 0.0016, colorFn: () => C.B, id: 2 });
          mono('S&P 500', 540, 860, { t0: A(28), color: C.B, size: 30, bold: true });
          for (let i = 0; i < 30; i++) { const t0 = A(36) + i * 0.012; if (!vis(t0)) continue; const x = 150 + (i % 15) * 56, y = 980 + Math.floor(i / 15) * 56;
            ctx.save(); ctx.strokeStyle = C.N; ctx.globalAlpha = 0.8 * ease(prog(t0, 0.2)); ctx.lineWidth = 2; ctx.strokeRect(x, y, 42, 42); ctx.restore(); }
          if (vis(A(36))) reg('appear', A(36));
          tag('30', 540, 1170, { color: C.N, t0: A(36), size: 60 });
          for (let i = 0; i < 3; i++) { person(330 + i * 190, 1380, 100, C.N, A(50) + i * 0.08, 60 + i); shield(390 + i * 190, 1335, A(54) + i * 0.08); }
        } },
      { t: A(55), step: 'STEP 3 · THE JUMP', draw() {
          heroText('+26%', 540, 470, { color: C.R, t0: A(66), size: 250, id: 1 });
          isoBox({ x: 330, y: 1250, w: 2, d: 2, h: 18.46 / 4, u: 64, color: C.B, floors: 4, t0: A(57), id: 3 });
          tag('18.46', 330, 1360, { color: C.B, t0: A(60), size: 56 });
          isoBox({ x: 760, y: 1250, w: 2, d: 2, h: 23.26 / 4, u: 64, color: C.R, floors: 6, t0: A(64), id: 4 });
          tag('23.26', 760, 1360, { color: C.R, t0: A(64) + 0.1, size: 56 });
        } },
      { t: A(72), step: 'STEP 4 · THE MIRROR', draw() {
          const xs = [200, 540, 880];
          const vix = [18.46, 21.67, 23.26].map(v => 1060 - (v - 17) * 55); const spy = [739.18, 728.08, 721.14].map(v => 640 + (739.18 - v) * 22);
          pathLine(xs.map((x, i) => [x, vix[i]]), { color: C.R, t0: A(75), dur: 1 });
          pathLine(xs.map((x, i) => [x, spy[i]]), { color: C.R, t0: A(86), dur: 1 });
          mono('VIX', 960, vix[2] + 10, { t0: A(75) + 0.8, color: C.R, size: 26, bold: true, noDrift: true });
          mono('S&P 500', 930, spy[2] - 30, { t0: A(86) + 0.8, color: C.R, size: 26, bold: true, noDrift: true });
          mono('DEC 3', 200, 1120, { t0: A(75), color: C.D, size: 20 }); mono('DEC 4', 540, 1120, { t0: A(75), color: C.D, size: 20 }); mono('DEC 7', 880, 1120, { t0: A(75), color: C.D, size: 20 });
          heroText('−1.02%', 540, 470, { color: C.R, t0: A(88), size: 200, id: 1 });
          isoBox({ x: 330, y: 1390, w: 1.6, d: 1.6, h: 1.6, u: 58, color: C.B, floors: 2, t0: A(89), id: 5 });
          mono('SPY', 330, 1230, { t0: A(89), color: C.B, size: 30, bold: true });
          tag('$721.14', 720, 1320, { color: C.R, t0: A(103), size: 70, sfx: 'impact' });
        } },
      { t: A(108), step: 'STEP 5 · THE FED', draw() {
          heroText('94.9%', 540, 470, { color: C.B, t0: A(119), size: 250, id: 1 });
          mono('CME FEDWATCH · +0.25%', 540, 610, { t0: A(119) + 0.3, color: C.D, size: 24 });
          isoBox({ x: 330, y: 1280, w: 2.4, d: 2.4, h: 3.4, u: 62, color: C.B, floors: 4, hatch: 5, t0: A(108), id: 6 });
          mono('FOMC', 330, 1380, { t0: A(108) + 0.2, color: C.B, size: 30, bold: true });
          isoBox({ x: 780, y: 1280, w: 1.8, d: 1.8, h: lerp(4.2, 2.6, ease(prog(A(130), 0.8))), u: 62, color: vis(A(130)) ? C.R : C.G, floors: 5, t0: A(124), id: 7, grow: true });
          arrow(560, 960, 680, 960, { color: C.B, t0: A(124), dashed: true });
          arrow(920, 800, 920, 1040, { color: C.R, t0: A(130) });
        } },
      { t: A(133), step: 'STEP 6 · MY BIAS', draw() {
          stamp('BEARISH', 540, 560, A(140));
          gauge(540, 1260, 260, A(144), vis(A(161)) ? lerp(23.26, 15, easeIO(prog(A(161), 0.6))) : 23.26, 0.8);
          if (vis(A(161))) reg('whoosh', A(161));
        } },
      { t: A(164), end: true },
    ];
  },
  thumbDate: 'DEC 9',
  thumb() {
    gauge(540, 1180, 380, -9, 23.26, 1, true);
    heroText('23.26', 540, 560, { color: C.R, t0: -9, size: 300, sfx: null, lint: false });
    stamp('BEARISH', 540, 1420, -9, { size: 96 });
    mono('SPY', 540, 1580, { t0: -9, color: C.N, size: 64, bold: true, lint: false, noDrift: true });
  },
};
function gauge(cx, cy, r, t0, val, alpha = 1, still = false) {
  if (T < t0) return; reg('appear', t0); const k = ease(prog(t0, 0.5)); const [dx, dy] = still ? [0, 0] : drift(70, 4); cx += dx; cy += dy;
  const v2a = v => Math.PI + (clamp((v - 10) / 30)) * Math.PI; // 10..40 -> left..right
  ctx.save(); ctx.globalAlpha = alpha * k; ctx.lineWidth = 4;
  const segs = [[10, 20, C.G], [20, 30, C.B], [30, 40, C.R]];
  for (const [a, b, col] of segs) { ctx.strokeStyle = col; glow(col, 14); ctx.beginPath(); ctx.arc(cx, cy, r, v2a(a) + 0.02, v2a(b) - 0.02); ctx.stroke(); ctx.globalAlpha = alpha * k * 0.35; ctx.beginPath(); ctx.arc(cx, cy, r - 30, v2a(a) + 0.02, v2a(b) - 0.02); ctx.stroke(); ctx.globalAlpha = alpha * k; }
  noGlow(); ctx.strokeStyle = rgba(C.N, 0.6); ctx.lineWidth = 2;
  for (let v = 10; v <= 40; v += 2.5) { const a = v2a(v), l = v % 10 === 0 ? 34 : 16; ctx.beginPath(); ctx.moveTo(cx + Math.cos(a) * (r + 10), cy + Math.sin(a) * (r + 10)); ctx.lineTo(cx + Math.cos(a) * (r + 10 + l), cy + Math.sin(a) * (r + 10 + l)); ctx.stroke(); }
  setFont(FONT.mono, 26); ctx.fillStyle = C.D; ctx.textAlign = 'center';
  for (const v of [10, 20, 30, 40]) { const a = v2a(v); ctx.fillText(String(v), cx + Math.cos(a) * (r + 72), cy + Math.sin(a) * (r + 72) + 8); }
  const a = v2a(val), col = val >= 20 ? C.R : C.G; ctx.strokeStyle = col; ctx.lineWidth = 7; glow(col, 18);
  ctx.beginPath(); ctx.moveTo(cx, cy); ctx.lineTo(cx + Math.cos(a) * (r - 40), cy + Math.sin(a) * (r - 40)); ctx.stroke();
  ctx.fillStyle = col; ctx.beginPath(); ctx.arc(cx, cy, 14, 0, 7); ctx.fill(); noGlow(); ctx.restore();
}
function shield(x, y, t0) {
  if (T < t0) return; const k = easeBack(prog(t0, 0.3)); ctx.save(); ctx.translate(x, y); ctx.scale(k, k); ctx.strokeStyle = C.G; ctx.lineWidth = 3; glow(C.G, 12);
  ctx.beginPath(); ctx.moveTo(0, -28); ctx.lineTo(24, -18); ctx.lineTo(22, 8); ctx.quadraticCurveTo(14, 26, 0, 32); ctx.quadraticCurveTo(-14, 26, -22, 8); ctx.lineTo(-24, -18); ctx.closePath(); ctx.stroke(); noGlow(); ctx.restore();
}
