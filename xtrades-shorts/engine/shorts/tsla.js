// $TSLA: What is a stop-loss? Word indices refer to vo/vo_tsla.words.json
var SHORT = {
  ticker: '$TSLA',
  build() {
    const A = at;
    this.ctaIdx = 153;
    this.dates = [{ t: 0, text: 'DEC 7' }, { t: A(39), text: 'DEC 4' }, { t: A(44), text: 'DEC 7' }, { t: A(116), text: 'NOV 20' }, { t: A(133), text: 'DEC 7' }, { t: A(143), text: 'DEC 18' }];
    const yP = p => 640 + (420 - p) * 12.5; // price chart scale for scene 4
    this.scenes = [
      { t: 0, step: 'STEP 1 · THE DROP', draw() {
          heroText('−10.4%', 540, 520, { color: C.R, t0: A(2), size: 230, id: 1 });
          mono('TSLA · CLOSE $368.12', 540, 650, { t0: A(5), color: C.D, size: 26 });
          dashLine(150, 900, 930, 900, { color: C.B, t0: A(11), sfx: 'whoosh' });
          mono('$400.00', 845, 880, { t0: A(11), color: C.B, size: 30, bold: true, noDrift: true });
          arrow(420, 915, 520, 1150, { color: C.R, t0: A(17) - 0.15 });
          dot(540, 1185, C.R, A(17));
          tag('$370.61', 740, 1185, { color: C.R, t0: A(17), size: 64, sfx: 'impact' });
        } },
      { t: A(18), step: 'STEP 2 · THE ORDER', draw() {
          person(250, 820, 170, C.N, A(18), 2);
          arrow(360, 760, 560, 760, { color: C.N, t0: A(25), dashed: true });
          ticket(780, 760, A(27));
          const b = isoBox({ x: 540, y: 1330, w: 2.2, d: 2.2, h: lerp(6.2, 4.6, ease(prog(A(33), 0.8))), u: 62, color: C.G, floors: 8, t0: A(31), id: 4 });
          dashLine(170, 1090, 910, 1090, { color: C.B, t0: A(36) });
          mono('$400.00', 845, 1072, { t0: A(36), color: C.B, size: 30, bold: true, noDrift: true });
        } },
      { t: A(39), step: 'STEP 3 · THE NEWS', draw() {
          heroText('$410.65', 540, 480, { color: C.G, t0: A(43), size: 200, id: 1, alpha: 1 - 0.75 * ease(prog(A(46), 0.4)) });
          isoBox({ x: 310, y: 1080, w: 2, d: 2, h: 3, u: 72, color: C.R, floors: 5, t0: A(47), id: 5 });
          mono('TESLA', 310, 1190, { t0: A(47), color: C.R, size: 30 });
          isoBox({ x: 770, y: 1080, w: 2, d: 2, h: 3.6, u: 72, color: C.B, floors: 6, t0: A(53), id: 6 });
          mono('SPACEX', 770, 1190, { t0: A(53), color: C.B, size: 30 });
          dotted(420, 900, 660, 900, { color: C.B, t0: A(50), sfx: 'whoosh' });
          cross(540, 900, 38, C.R, A(55));
          mono('“UNABLE TO REACH AGREEMENT”', 540, 1320, { t0: A(53) + 0.2, color: C.N, size: 30, spacing: 2, cps: 70 });
          mono('TESLA SEC FILING · DEC 7', 540, 1370, { t0: A(53) + 0.6, color: C.D, size: 20 });
        } },
      { t: A(56), step: 'STEP 4 · THE FILL', draw() {
          pathLine([[150, yP(424.76)], [260, yP(420.31)], [340, yP(410.65)]], { color: C.G, t0: A(56), dur: 0.6, sfx: null });
          mono('$410.65', 400, yP(410.65) - 40, { t0: A(56) + 0.5, color: C.G, size: 26, bold: true, noDrift: true });
          dashLine(130, yP(400), 950, yP(400), { color: C.B, t0: A(56) + 0.2 });
          mono('$400.00', 880, yP(400) - 16, { t0: A(56) + 0.2, color: C.B, size: 26, bold: true, noDrift: true });
          if (vis(A(58))) { ctx.save(); ctx.fillStyle = rgba(C.R, 0.08 * ease(prog(A(58), 0.5))); ctx.fillRect(340, yP(410.65), 230, yP(370.61) - yP(410.65)); ctx.restore(); }
          dot(570, yP(370.61), C.R, A(58));
          tag('$370.61', 360, yP(370.61) + 70, { color: C.R, t0: A(60), size: 60, sfx: 'impact' });
          pathLine([[570, yP(370.61)], [640, yP(371.6)], [760, yP(357.7)], [900, yP(368.12)]], { color: C.R, t0: A(61), dur: 1.0, sfx: null });
          mono('HIGH $371.60', 760, yP(371.6) - 80, { t0: A(62), color: C.N, size: 24, noDrift: true });
          arrow(470, yP(400) + 8, 556, yP(370.61) - 18, { color: C.R, t0: A(77) });
          heroText('−$29.39', 540, 420, { color: C.R, t0: A(90), size: 150, id: 3 });
        } },
      { t: A(94), step: 'STEP 5 · THE GAP', draw() {
          const fb = isoBox({ x: 330, y: 1250, w: 2, d: 2, h: (410.65 - 300) / 18, u: 62, color: C.G, floors: 6, t0: A(94), id: 7 });
          const mb = isoBox({ x: 750, y: 1250, w: 2, d: 2, h: (370.61 - 300) / 18, u: 62, color: C.R, floors: 4, t0: A(94) + 0.15, id: 8 });
          mono('$410.65', 330, 1350, { t0: A(94) + 0.2, color: C.G, size: 28, bold: true });
          mono('$370.61', 750, 1350, { t0: A(94) + 0.3, color: C.R, size: 28, bold: true });
          if (fb && mb) dotted(fb.top[0] + 60, fb.top[1], mb.top[0] - 60, mb.top[1], { color: C.R, t0: A(95) });
          if (vis(A(108))) timeline(A(108));
        } },
      { t: A(113), step: 'STEP 6 · THE RUN', draw() {
          const yQ = p => 1240 - (p - 340) * 8.6; const p0 = [170, yQ(345.82)], p1 = [690, yQ(424.76)], p2 = [910, yQ(368.12)];
          pathLine([p0, [300, yQ(360)], [430, yQ(389)], [560, yQ(410.0)], p1], { color: C.G, t0: A(114), dur: 1.4, sfx: 'whoosh' });
          tag('$345.82', 230, yQ(345.82) + 70, { color: C.G, t0: A(116), size: 50, sfx: 'impact' });
          tag('$424.76', 640, yQ(424.76) - 70, { color: C.G, t0: A(119), size: 50 });
          mono('DEC 3', 640, yQ(424.76) - 125, { t0: A(119) + 0.2, color: C.D, size: 22 });
          pathLine([p1, [780, yQ(410.65)], p2], { color: C.R, t0: A(133), dur: 0.8, sfx: 'whoosh' });
          tag('$368.12', 880, yQ(368.12) + 70, { color: C.R, t0: A(133) + 0.6, size: 50 });
        } },
      { t: A(136), step: 'STEP 7 · MY BIAS', draw() {
          stamp('BEARISH', 540, 560, A(141));
          dashLine(130, 1000, 950, 1000, { color: C.G, t0: A(146), sfx: 'whoosh' });
          tag('$410.65', 540, 940, { color: C.G, t0: A(150), size: 72, sfx: 'impact' });
          mono('DEC 4', 540, 1060, { t0: A(150) + 0.3, color: C.D, size: 22 });
          isoBox({ x: 540, y: 1360, w: 1.8, d: 1.8, h: 2.2, u: 56, color: C.R, floors: 3, t0: A(137), id: 9 });
          mono('$368.12', 760, 1320, { t0: A(137) + 0.2, color: C.R, size: 26, bold: true });
        } },
      { t: A(153), end: true },
    ];
  },
  thumbDate: 'DEC 7',
  thumb() {
    // one idea: the stop line at $400 and the fill at $370
    dashLine(110, 760, 970, 760, { color: C.B, t0: -1, lw: 6, dash: [26, 16] });
    mono('STOP $400', 540, 700, { t0: -9, color: C.B, size: 56, bold: true, lint: false, noDrift: true });
    arrow(540, 800, 540, 1010, { color: C.R, t0: -9, lw: 10, head: 50 });
    heroText('$370', 540, 1160, { color: C.R, t0: -9, size: 300, sfx: null, lint: false });
    stamp('BEARISH', 540, 1400, -9, { size: 96 });
    mono('TSLA', 540, 1560, { t0: -9, color: C.N, size: 64, bold: true, lint: false, noDrift: true });
  },
};
function ticket(x, y, t0) {
  if (T < t0) return; reg('appear', t0); const k = easeBack(prog(t0, 0.35)); const [dx, dy] = drift(21, 4);
  ctx.save(); ctx.translate(x + dx, y + dy); ctx.scale(k, k); ctx.strokeStyle = C.B; ctx.lineWidth = 3; glow(C.B, 14);
  ctx.fillStyle = rgba(C.B, 0.07); ctx.beginPath(); ctx.roundRect(-170, -120, 340, 240, 14); ctx.fill(); ctx.stroke(); noGlow();
  ctx.setLineDash([6, 6]); ctx.lineWidth = 1.5; ctx.beginPath(); ctx.moveTo(-150, -50); ctx.lineTo(150, -50); ctx.stroke(); ctx.restore();
  mono('TSLA', x, y - 68, { t0: t0 + 0.1, color: C.N, size: 34, bold: true, id: 21 });
  mono('TYPE   STP', x, y + 4, { t0: t0 + 0.2, color: C.B, size: 28, id: 21 });
  mono('TRIG $400.00', x, y + 64, { t0: t0 + 0.3, color: C.B, size: 28, id: 21 });
}
function timeline(t0) {
  const y = 620; reg('appear', t0);
  mono('FRI 4:00 PM', 225, y, { t0, color: C.G, size: 30, bold: true });
  mono('MON 9:30 AM', 855, y, { t0: t0 + 0.2, color: C.R, size: 30, bold: true });
  if (T < t0) return; const k = ease(prog(t0, 0.6));
  ctx.save(); ctx.fillStyle = rgba(C.B, 0.10); ctx.fillRect(400, y - 34, 280 * k, 44); ctx.strokeStyle = rgba(C.B, 0.6); ctx.setLineDash([6, 6]); ctx.strokeRect(400, y - 34, 280 * k, 44); ctx.restore();
  mono('65.5 HOURS', 540, y + 70, { t0: t0 + 0.5, color: C.D, size: 20 });
}
