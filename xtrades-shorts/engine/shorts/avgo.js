// $AVGO: why options lose money after earnings (IV crush). Indices: vo/vo_avgo.words.json
var SHORT = {
  ticker: '$AVGO',
  build() {
    const A = at; this.ctaIdx = 166;
    this.dates = [{ t: 0, text: 'DEC 7' }, { t: A(6), text: 'DEC 9' }, { t: A(62), text: 'DEC 10' }, { t: A(103), text: 'DEC 7' }, { t: A(152), text: 'DEC 18' }];
    this.scenes = [
      { t: 0, step: 'STEP 1 · THE TRAP', draw() {
          mono('FISCAL Q4 · DEC 9 · AFTER CLOSE', 540, 470, { t0: A(6), color: C.B, size: 28 });
          arrow(300, 1250, 300, 820, { color: C.G, t0: A(15) - 0.1, lw: 8, head: 40 });
          mono('AVGO', 300, 1320, { t0: A(15), color: C.G, size: 32, bold: true });
          optBox(760, 1260, { t0: A(1), base: 2.2, top: lerp(2.2, 0.35, ease(prog(A(8), 0.9))), topColor: prog(A(8), 0.5) > 0.5 ? C.R : C.G, id: 12 });
        } },
      { t: A(17), step: 'STEP 2 · THE PRICE', draw() {
          const top = vis(A(23)) ? lerp(1.4, 3.6, ease(prog(A(45), 0.8))) : 0;
          const r = optBox(540, 1300, { t0: A(20), base: 2.4, top, topT0: A(23), id: 13 });
          mono('INTRINSIC', 830, 1240, { t0: A(21), color: C.B, size: 26 });
          mono('TIME VALUE', 830, 1240 - 2.4 * 80 - 40, { t0: A(23) + 0.2, color: C.G, size: 26 });
        } },
      { t: A(47), step: 'STEP 3 · THE PRICE TAG', draw() {
          heroText('±7%', 540, 500, { color: C.B, t0: A(56), size: 280, id: 1 });
          mono('BLOOMBERG DATA · DEC 2', 540, 650, { t0: A(56) + 0.4, color: C.D, size: 24 });
          dashLine(140, 960, 940, 960, { color: C.G, t0: A(59), sfx: 'whoosh' });
          dashLine(140, 1300, 940, 1300, { color: C.R, t0: A(59) + 0.1 });
          pathLine([[140, 1130], [300, 1110], [460, 1150], [560, 1130]], { color: C.N, t0: A(49), dur: 0.8, sfx: null });
          arrow(560, 1110, 560, 985, { color: C.G, t0: A(60) });
          arrow(560, 1150, 560, 1275, { color: C.R, t0: A(60) + 0.1 });
          mono('+7%', 860, 940, { t0: A(59), color: C.G, size: 30, bold: true, noDrift: true });
          mono('−7%', 860, 1340, { t0: A(59) + 0.1, color: C.R, size: 30, bold: true, noDrift: true });
        } },
      { t: A(62), step: 'STEP 4 · THE CRUSH', draw() {
          const crushK = ease(prog(A(77), 0.25));
          const top = lerp(3.6, 0.25, Math.max(ease(prog(A(70), 0.9)) * 0.7, crushK));
          optBox(540, 1320, { t0: A(62) - 1, base: 2.4, top, topColor: vis(A(70)) ? C.R : C.G, grow: false, id: 14 });
          // press plate slams down on the word "crush"
          const yTop = 1320 - (2.4 + top) * 80; const py = lerp(520, yTop, crushK);
          isoBox({ x: 540, y: py, w: 3.4, d: 3.4, h: 0.35, u: 80, color: C.B, t0: A(74), floors: 0, id: 14, still: true });
          if (vis(A(77))) reg('impact', A(77) + 0.25);
        } },
      { t: A(83), step: 'STEP 5 · THE MATH', draw() {
          isoBox({ x: 330, y: 1300, w: 1.8, d: 1.8, h: 3 * 0.75, u: 70, color: C.G, floors: 3, t0: A(87), id: 15 });
          tag('+3%', 330, 1070, { color: C.G, t0: A(87), size: 90, sfx: 'impact' });
          isoBox({ x: 760, y: 1300, w: 1.8, d: 1.8, h: 7 * 0.75, u: 70, color: C.B, floors: 7, t0: A(99), id: 16, fillA: 0.03 });
          tag('7%', 760, 860, { color: C.B, t0: A(99), size: 90 });
          mono('AVGO', 330, 1390, { t0: A(87), color: C.G, size: 24 });
          mono('PRICED IN', 760, 1390, { t0: A(99), color: C.B, size: 24 });
        } },
      { t: A(101), step: 'STEP 6 · THE SETUP', draw() {
          heroText('−9.8%', 540, 480, { color: C.R, t0: A(107), size: 220, id: 1 });
          isoBox({ x: 330, y: 1280, w: 2, d: 2, h: (344.08 - 260) / 14, u: 66, color: C.G, floors: 6, t0: A(101), id: 17 });
          isoBox({ x: 760, y: 1280, w: 2, d: 2, h: (310.22 - 260) / 14, u: 66, color: C.R, floors: 4, t0: A(105), id: 18 });
          mono('$344.08', 330, 1370, { t0: A(101) + 0.2, color: C.G, size: 30, bold: true });
          mono('DEC 3', 330, 1410, { t0: A(101) + 0.4, color: C.D, size: 22 });
          mono('$310.22', 760, 1370, { t0: A(105), color: C.R, size: 30, bold: true });
          mono('DEC 7', 760, 1410, { t0: A(105) + 0.2, color: C.D, size: 22 });
        } },
      { t: A(113), step: 'STEP 7 · THE HISTORY', draw() {
          const hits = { 0: ['DEC 2024', '31.8%', 'vs 6.1%'], 3: ['SEP 2025', '11.5%', 'vs 6.9%'] };
          for (let i = 0; i < 8; i++) {
            const x = 130 + i * 117, lit = hits[i] && vis(A(126));
            isoBox({ x, y: 1020, w: 1, d: 1, h: lit ? 2.6 : 1, u: 58, color: lit ? C.R : C.D, t0: A(116) + i * 0.06, id: 30 + i, still: true, floors: lit ? 3 : 0 });
          }
          for (const k in hits) { const x = 130 + k * 117; const [d, m, v] = hits[k];
            tag(m, k == 0 ? 220 : x, 680, { color: C.R, t0: A(126) + (k == 0 ? 0 : 0.25), size: 64 });
            mono(d, k == 0 ? 220 : x, 760, { t0: A(126) + 0.3, color: C.N, size: 22 });
            mono('IMPLIED ' + v.replace('vs ', ''), k == 0 ? 220 : x, 795, { t0: A(126) + 0.5, color: C.D, size: 18, spacing: 2 }); }
          mono('DEC 2024 → SEP 2026 · BLOOMBERG', 540, 1250, { t0: A(116) + 0.5, color: C.D, size: 22 });
        } },
      { t: A(128), step: 'STEP 8 · MY BIAS', draw() {
          const by = lerp(780, 1010, ease(prog(A(139), 0.7)));
          dashLine(160, by, 920, by, { color: C.B, t0: A(128), sfx: null }); if (vis(A(139))) reg('whoosh', A(139));
          isoBox({ x: 540, y: 1330, w: 1.8, d: 1.8, h: 4.2, u: 66, color: C.G, floors: 5, t0: A(129), id: 19 });
          stamp('BULLISH', 540, 560, A(150));
          dashLine(160, 1385, 920, 1385, { color: C.R, t0: A(156), sfx: 'whoosh' });
          mono('−7%', 870, 1365, { t0: A(159), color: C.R, size: 30, bold: true, noDrift: true });
        } },
      { t: A(166), end: true },
    ];
  },
  thumbDate: 'DEC 9',
  thumb() {
    optBox(540, 1260, { t0: -9, base: 2.4, top: 0.3, topColor: C.R, grow: false, id: 14 });
    isoBox({ x: 540, y: 1260 - 2.7 * 80 - 4, w: 3.4, d: 3.4, h: 0.35, u: 80, color: C.B, t0: -9, id: 14, still: true });
    heroText('±7%', 540, 560, { color: C.B, t0: -9, size: 330, sfx: null, lint: false });
    stamp('BULLISH', 540, 1430, -9, { size: 92 });
    mono('AVGO', 540, 1590, { t0: -9, color: C.N, size: 64, bold: true, lint: false, noDrift: true });
  },
};
// two-part option box: base (intrinsic, blue) + top (time value)
function optBox(x, y, o) {
  const { t0, base, top = 0, topT0 = t0, topColor = C.G, id, grow = true } = o; const u = 80;
  isoBox({ x, y, w: 2.2, d: 2.2, h: base, u, color: C.B, floors: 3, t0, id, grow });
  if (top > 0.01 && T >= topT0) isoBox({ x, y: y - base * u, w: 2.2, d: 2.2, h: top, u, color: topColor, floors: Math.max(1, Math.round(top * 2)), t0: topT0, id, grow, fillA: 0.12 });
}
