// $WOLF: what is short selling? Indices: vo/vo_wolf.words.json
var SHORT = {
  ticker: '$WOLF',
  build() {
    const A = at; this.ctaIdx = 170;
    this.dates = [{ t: 0, text: 'DEC 4' }, { t: A(113), text: 'DEC 7' }, { t: A(134), text: 'DEC 31' }, { t: A(149), text: 'OCT 7' }];
    this.scenes = [
      { t: 0, step: 'STEP 1 · THE BET', draw() {
          heroText('54.6%', 540, 470, { color: C.R, t0: A(2), size: 240, id: 1 });
          mono('S&P GLOBAL MARKET INTELLIGENCE', 540, 610, { t0: A(5), color: C.D, size: 22 });
          cubeGrid({ x: 540, y: 870, cols: 10, rows: 10, u: 30, t0: A(8), stagger: 0.006, colorFn: (i, j, k, n) => (n < 55 ? C.R : C.D), id: 2 });
          for (let i = 0; i < 5; i++) person(260 + i * 140, 1340, 110, C.R, A(14) + i * 0.07, 40 + i);
        } },
      { t: A(20), step: 'STEP 2 · THE SHORT', draw() {
          const brokerX = 200, youX = 540, mktX = 880, y = 820;
          isoBox({ x: brokerX, y: y + 60, w: 1.8, d: 1.8, h: 2.6, u: 58, color: C.B, floors: 4, t0: A(20), id: 3 });
          person(youX, y + 40, 140, C.N, A(24), 4);
          for (let i = 0; i < 3; i++) person(mktX - 50 + i * 50, y + 40, 80, C.D, A(32), 5 + i);
          // the share cube travels broker -> you -> market
          if (vis(A(25))) { const k1 = ease(prog(A(25), 0.7)), k2 = ease(prog(A(32), 0.6));
            const cx = k2 > 0 ? lerp(youX + 90, mktX - 60, k2) : lerp(brokerX + 60, youX + 90, k1), cy = y - 40;
            isoBox({ x: cx, y: cy, w: 0.9, d: 0.9, h: 0.9, u: 50, color: C.B, t0: A(25), still: true }); reg('whoosh', A(25)); reg('whoosh', A(32)); }
          // outcomes
          arrow(320, 1060, 320, 1290, { color: C.G, t0: A(39), lw: 7, head: 34 });
          isoBox({ x: 470, y: 1300, w: 0.9, d: 0.9, h: 0.9, u: 50, color: C.G, t0: A(46), id: 9 });
          arrow(760, 1290, 760, 1060, { color: C.R, t0: A(52), lw: 7, head: 34 });
          heroText('∞', 900, 1150, { color: C.R, t0: A(57), size: 170, id: 10, font: FONT.mono });
        } },
      { t: A(59), step: 'STEP 3 · THE CROWD', draw() {
          heroText('29M', 540, 460, { color: C.R, t0: A(60), size: 250, id: 1 });
          mono('S&P GLOBAL · DEC 4', 540, 600, { t0: A(68), color: C.D, size: 22 });
          cubeGrid({ x: 330, y: 1030, cols: 6, rows: 6, layers: 3, u: 30, t0: A(62), stagger: 0.008, colorFn: () => C.R, id: 2 });
          cubeGrid({ x: 820, y: 1130, cols: 1, rows: 1, layers: 1, u: 30, t0: A(80), colorFn: () => C.B, id: 3 });
          tag('300K', 820, 920, { color: C.B, t0: A(80), size: 84, sfx: 'impact' });
          mono('INTERACTIVE BROKERS DATA', 820, 1290, { t0: A(82), color: C.D, size: 18, spacing: 2 });
        } },
      { t: A(87), step: 'STEP 4 · THE SQUEEZE', draw() {
          for (let r = 0; r < 2; r++) for (let i = 0; i < 6; i++) { const x = 170 + i * 148, y = 1140 + r * 170; const up = vis(A(99) + i * 0.05);
            person(x, y, 100, up ? C.G : C.R, A(90) + (r * 6 + i) * 0.04, 50 + r * 6 + i);
            if (up) arrow(x + 52, y - 40, x + 52, y - 120, { color: C.G, t0: A(99) + i * 0.05, lw: 4, head: 16 }); }
          dot(540, 560, C.G, A(93), 18);
          isoBox({ x: 540, y: 960, w: 1.6, d: 1.6, h: lerp(0.6, 4.6, ease(prog(A(105), 1.0))), u: 62, color: C.G, floors: 6, t0: A(96), id: 6, grow: false });
          if (vis(A(105))) reg('whoosh', A(105));
        } },
      { t: A(111), step: 'STEP 5 · THE PRICE', draw() {
          heroText('$18.98', 540, 480, { color: C.R, t0: A(116), size: 220, id: 1 });
          tag('−7.4%', 540, 650, { color: C.R, t0: A(118), size: 80, sfx: 'impact' });
          isoBox({ x: 330, y: 1280, w: 2, d: 2, h: 20.5 / 4, u: 60, color: C.G, floors: 5, t0: A(111), id: 7 });
          isoBox({ x: 760, y: 1280, w: 2, d: 2, h: 18.98 / 4, u: 60, color: C.R, floors: 5, t0: A(116), id: 8 });
          mono('$20.50 · DEC 4', 330, 1375, { t0: A(111) + 0.2, color: C.G, size: 24 });
          mono('$18.98 · DEC 7', 760, 1375, { t0: A(116) + 0.2, color: C.R, size: 24 });
        } },
      { t: A(127), step: 'STEP 6 · MY BIAS', draw() {
          stamp('BEARISH', 540, 700, A(132));
          isoBox({ x: 540, y: 1330, w: 2, d: 2, h: 18.98 / 4, u: 60, color: C.R, floors: 5, t0: A(127), id: 8 });
          mono('$18.98', 800, 1180, { t0: A(127) + 0.2, color: C.R, size: 28, bold: true });
        } },
      { t: A(136), step: 'STEP 7 · THE RISK', draw() {
          heroText('$1.5B', 540, 470, { color: C.B, t0: A(145), size: 240, id: 1 });
          isoBox({ x: 540, y: 1210, w: 2.6, d: 2.6, h: 3.2, u: 66, color: C.B, floors: 5, hatch: 4, t0: A(137), id: 9 });
          mono('DEPT. OF WAR · OFFICE OF STRATEGIC CAPITAL', 540, 1310, { t0: A(137) + 0.2, color: C.B, size: 20, spacing: 2 });
          mono('CONDITIONAL COMMITMENT · 8-K', 540, 620, { t0: A(153), color: C.D, size: 24 });
          arrow(880, 1250, 880, 930, { color: C.G, t0: A(167), lw: 7, head: 34, dashed: true });
        } },
      { t: A(170), end: true },
    ];
  },
  thumbDate: 'DEC 7',
  thumb() {
    heroText('54.6%', 540, 560, { color: C.R, t0: -9, size: 270, sfx: null, lint: false });
    cubeGrid({ x: 540, y: 960, cols: 10, rows: 10, layers: 2, u: 34, t0: -99, stagger: 0, colorFn: (i, j) => (j * 10 + i < 55 ? C.R : C.D), id: 2 });
    stamp('BEARISH', 540, 1400, -9, { size: 96 });
    mono('WOLF', 540, 1560, { t0: -9, color: C.N, size: 64, bold: true, lint: false, noDrift: true });
  },
};
