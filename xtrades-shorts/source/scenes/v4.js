// V4: What is an ETF ($SPY)
(() => {
const dur = WORDS[WORDS.length - 1].e + 1.0, tEnd = cue('for more lessons');
const b_bask = beat(cue('basket'), 'whoosh');
const s2 = cue('the most famous'), b_spy = beat(cue('spy'), 'pop'), b_one = beat(cue('one share'), 'pop'), b_500 = beat(cue('500'), 'impact'), b_apple = beat(cue('apple'), 'pop'), b_nv = beat(cue('nvidia'), 'pop');
const s3 = cue('it started'), b_jan = beat(cue('january'), 'impact'), b_first = beat(cue('first'), 'pop');
const s4 = cue('when you own'), b_crash = beat(cue('crashes'), 'whoosh'), b_dropw = beat(cue('drop'), 'impact', 0.8), b_inside = beat(cue('when one company'), 'pop'), b_bad = beat(cue('bad day'), 'whoosh', 0.7), b_soft = beat(cue('softens'), 'pop');
const s5 = cue('etfs trade'), b_app = beat(cue('any trading app'), 'pop'), b_open = beat(cue('market is open'), 'pop');
const s6 = cue('they do charge'), b_er = beat(cue('expense ratio'), 'pop'), b_pct = beat(cue('less than a tenth'), 'impact'), b_9 = beat(cue('$9'), 'impact', 0.8), b_10k = beat(cue('$10,000'), 'pop');
const s7 = cue('there are etfs'), b_gold = beat(cue('gold'), 'pop'), b_tech = beat(cue('tech'), 'pop'), b_check = beat(cue('check'), 'whoosh');
const T0 = 0.45; for (let i = 0; i < 6; i++) beat(T0 + i * 0.32 + 0.4, 'tick', 0.5);
registerType(b_open + 0.1, '9:30 AM - 4:00 PM ET', 26, 0.4);

defineVideo({ dur, ticker: '$SPY', endStart: tEnd, scenes: [
  sc(0, 'STEP 1 · THE BUNDLE', null, t => {
    pop(t, 0.05, 540, 1060, () => basket(540, 1060, 600, 300), { seed: 11 });
    for (let i = 0; i < 6; i++) { const t0 = T0 + i * 0.32; if (t < t0) continue; const p = ease.outCubic(prog(t, t0, 0.4)); const tx = 380 + (i % 3) * 160, ty = 940 + Math.floor(i / 3) * 90;
      X.save(); X.translate(lerp(tx, tx + (i % 2 ? 40 : -40), 1 - p), lerp(430, ty, p)); X.rotate((1 - p) * (i % 2 ? 0.4 : -0.4)); crate(0, 0, 130, 100, null); X.restore(); }
    if (t >= b_bask) { const p = prog(t, b_bask, 0.4); scribbleStar(860, 820, 40 * ease.outBack(p), C.gold); }
  }),
  sc(s2, 'STEP 2 · SPY', null, t => {
    pop(t, s2 + 0.1, 290, 640, () => crate(290, 640, 330, 240, 'SPY', { size: 70 }), { seed: 21 });
    hero(t, b_500, '≈500', 760, 640, { size: 200, color: C.green, seed: 22 });
    for (let i = 0; i < 10; i++) { const x = 160 + (i % 5) * 190, y = 1060 + Math.floor(i / 5) * 190; pop(t, b_500 + 0.25 + i * 0.05, x, y, () => building(x, y, 130, 170, { color: C.blue }), { seed: 30 + i, amp: 2 }); }
    pop(t, b_apple, 350, 1380, () => tag('APPLE', 350, 1380, { bg: C.ink, size: 50, font: F.block }), { seed: 41 });
    pop(t, b_nv, 730, 1380, () => tag('NVIDIA', 730, 1380, { bg: C.green, size: 50, font: F.block, rot: 0.03 }), { seed: 42 });
  }),
  sc(s3, 'STEP 3 · THE ORIGIN', null, t => {
    pop(t, b_jan, 540, 820, () => calendar(540, 820, { month: 'JAN', day: '1993', year: '', s: 1.6, rot: -0.04 }), { seed: 51, d: 0.45 });
    pop(t, s3 + 0.1, 540, 1290, () => crate(540, 1290, 300, 200, 'SPY', { size: 64 }), { seed: 52 });
    if (t >= b_first) { const p = ease.outBack(prog(t, b_first, 0.4)); scribbleStar(840, 560, 70 * p, C.gold); scribbleStar(240, 1080, 50 * p, C.gold); }
  }),
  sc(s4, 'STEP 4 · THE CUSHION', 'splitRev', t => {
    pop(t, s4 + 0.1, 220, 700, () => crate(220, 700, 200, 150, null), { seed: 61 });
    if (t >= s4 + 0.4) { axes(400, 860, 560, 330); mline([[420, 600], [560, 590], [640, 620], [700, 610], [760, 820], [930, 840]], { w: 11, color: C.red, prog: ease.outCubic(prog(t, s4 + 0.4, 2.4)), seed: 62 }); }
    pop(t, b_dropw, 860, 680, () => downArrow(860, 680, 1.3, C.red), { seed: 63 });
    pop(t, b_inside, 220, 1250, () => { basket(220, 1250, 300, 170); for (let i = 0; i < 3; i++) crate(150 + i * 70, 1150, 60, 50, null); }, { seed: 64 });
    if (t >= b_inside + 0.3) { axes(400, 1400, 560, 330); mline([[420, 1170], [560, 1150], [660, 1170], [720, 1200], [800, 1170], [930, 1130]], { w: 11, color: C.green, prog: ease.outCubic(prog(t, b_inside + 0.3, 3.0)), seed: 65 }); }
    if (t >= b_soft) bracket(980, 1140, 1210, C.green, prog(t, b_soft, 0.35));
  }),
  sc(s5, 'STEP 5 · HOW TO BUY', null, t => {
    pop(t, s5 + 0.1, 540, 820, () => { phone(540, 820, 1.05); crate(540, 700, 220, 150, 'SPY', { size: 48 }); }, { seed: 71 });
    pop(t, b_app, 540, 950, () => tag('BUY', 540, 950, { bg: C.green, size: 70, font: F.block }), { seed: 72 });
    if (t >= b_open) { const s = typed(t, b_open + 0.1, '9:30 AM - 4:00 PM ET', 26); text(s, 540, 1320, { font: F.mono, size: 56, color: C.blue }); }
  }),
  sc(s6, 'STEP 6 · THE FEE', null, t => {
    pop(t, s6 + 0.1, 270, 600, () => crate(270, 600, 300, 220, 'SPY', { size: 60 }), { seed: 80 });
    if (t >= b_er) { const p = ease.outCubic(prog(t, b_er, 0.7)); coin(lerp(330, 420, p), lerp(560, 470, p), 40, { color: C.red, label: '' }); }
    hero(t, b_pct, '0.0945%', 720, 610, { size: 130, color: C.red, seed: 81 });
    pop(t, b_pct, 270, 1000, () => coinStack(270, 1080, 10, 90), { seed: 82 });
    hero(t, b_10k, '$10,000', 690, 860, { size: 150, seed: 83 });
    if (t >= b_9) { const p = ease.inOutCubic(prog(t, b_9, 0.8)); coin(lerp(280, 700, p), lerp(860, 1220, p) - Math.sin(p * Math.PI) * 120, 75, { color: C.red, label: '$9' }); }
  }),
  sc(s7, 'STEP 7 · LOOK FIRST', null, t => {
    pop(t, s7 + 0.1, 300, 900, () => basket(300, 900, 360, 220), { seed: 91 });
    pop(t, b_gold, 300, 760, () => { for (let i = 0; i < 4; i++) coin(210 + i * 60, 770 - (i % 2) * 20, 40); tag('GLD', 300, 1090, { bg: C.gold, fg: C.ink, size: 54, font: F.block }); }, { seed: 92 });
    pop(t, s7 + 0.4, 780, 900, () => basket(780, 900, 360, 220), { seed: 93 });
    pop(t, b_tech, 780, 760, () => { for (let i = 0; i < 3; i++) { X.save(); X.translate(700 + i * 80, 760); X.scale(0.22, 0.22); phone(0, 0, 1); X.restore(); } tag('XLK', 780, 1090, { bg: C.blue, size: 54, font: F.block }); }, { seed: 94 });
    if (t >= b_check) { const p = ease.inOutCubic(prog(t, b_check, 1.0)); magnifier(lerp(300, 760, p), 1300 - Math.sin(p * Math.PI) * 120, 1.0); }
  }),
]});
THUMB = { stamp: 'BULLISH', draw: () => {
  basket(540, 820, 620, 320);
  for (let i = 0; i < 7; i++) crate(330 + (i % 4) * 140 + (i > 3 ? 70 : 0), 640 + (i > 3 ? 70 : 0), 120, 96, null);
  X.save(); X.translate(540, 1170); X.globalAlpha = 0.6; text('500 IN 1', -10, 0, { font: F.num, size: 230, color: '#3FB6D9' }); text('500 IN 1', 10, 0, { font: F.num, size: 230, color: '#E0457B' }); X.globalAlpha = 1;
  text('500 IN 1', 0, 0, { font: F.num, size: 230, color: C.green, shadow: 8 }); X.restore();
}};
})();
