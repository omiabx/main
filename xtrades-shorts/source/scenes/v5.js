// V5: What is short selling ($GME)
(() => {
const dur = WORDS[WORDS.length - 1].e + 1.0, tEnd = cue('for more lessons');
const b_money = beat(cue('money'), 'pop'), b_down = beat(cue('down'), 'whoosh');
const s2 = cue('you borrow'), b_brk = beat(cue('broker'), 'pop'), b_sell = beat(cue('sell'), 'whoosh'), b_20 = beat(cue('$20'), 'impact', 0.8);
const s3 = cue('later you'), b_cheap = beat(cue('cheaper'), 'whoosh'), b_5 = beat(cue('$5'), 'pop'), b_hand = beat(cue('hand'), 'whoosh'), b_15 = beat(cue('$15'), 'impact'), b_prof = beat(cue('profit'), 'pop');
const s4 = cue('the danger'), b_zero = beat(cue('zero'), 'pop'), b_climb = beat(cue('climbing'), 'whoosh'), b_ceil = beat(cue('ceiling'), 'impact', 0.8), b_nolim = beat(cue('no limit'), 'impact');
const s5 = cue('that is what'), b_gme = beat(cue('gamestop'), 'pop'), b_jan = beat(cue('january'), 'pop'), b_funds = beat(cue('big funds'), 'pop'), b_short = beat(cue('shorted'), 'whoosh', 0.7), b_start = beat(cue('start of the month'), 'pop'), b_17 = beat(cue('$17'), 'impact');
const s6 = cue('regular traders'), b_kept = beat(cue('kept buying'), 'pop'), b_ss = beat(cue('short sellers'), 'pop'), b_back = beat(cue('buy shares back'), 'whoosh'), b_push = beat(cue('pushed'), 'whoosh'), b_high = beat(cue('higher'), 'pop');
const s7 = cue('on january'), b_28 = beat(cue('28'), 'impact', 0.8), b_400 = beat(cue('$400'), 'impact'), b_fund = beat(cue('one hedge fund'), 'pop'), b_53 = beat(cue('53%'), 'impact');
const s8 = cue('when short sellers'), b_forced = beat(cue('forced'), 'whoosh'), b_sq = beat(cue('squeeze'), 'impact');
for (let i = 0; i < 6; i++) beat(s6 + 0.1 + i * 0.22, 'tick', 0.5);

defineVideo({ dur, ticker: '$GME', endStart: tEnd, scenes: [
  sc(0, 'STEP 1 · THE BET', null, t => {
    axes(170, 1080, 520, 480);
    mline([[190, 640], [300, 680], [380, 660], [470, 820], [560, 880], [660, 1010]], { w: 12, color: C.red, prog: ease.outCubic(prog(t, 0.1, 3.4)), seed: 11 });
    pop(t, b_down, 600, 760, () => downArrow(600, 760, 1.2, C.red), { seed: 12 });
    pop(t, b_money, 850, 1060, () => stick(850, 1060, 0.95, { color: C.green, pose: t > b_down ? 'happy' : 'stand' }), { seed: 13 });
    if (t >= b_money) { const p = ease.outBack(prog(t, b_money + 0.3, 0.4)); if (p > 0) coin(850, 690, 55 * p); }
  }),
  sc(s2, 'STEP 2 · THE LOAN', null, t => {
    pop(t, s2 + 0.05, 240, 900, () => bank(240, 900, 1.0, { color: C.blue }), { seed: 21 });
    pop(t, s2 + 0.2, 540, 1080, () => stick(540, 1080, 0.85, { color: C.green }), { seed: 22 });
    pop(t, b_sell - 0.3, 860, 1080, () => stick(860, 1080, 0.85, { color: C.blue }), { seed: 23 });
    if (t >= b_brk) { const p1 = ease.inOutCubic(prog(t, b_brk, 0.6)), p2 = ease.inOutCubic(prog(t, b_sell + 0.1, 0.6));
      const x = p2 > 0 ? lerp(540, 860, p2) : lerp(240, 540, p1), y = (p2 > 0 ? 830 : lerp(780, 830, p1)) - Math.sin((p2 > 0 ? p2 : p1) * Math.PI) * 100; crate(x, y, 120, 96, null); }
    if (t >= b_sell + 0.5) { const p = ease.inOutCubic(prog(t, b_sell + 0.5, 0.6)); coin(lerp(860, 540, p), 690 - Math.sin(p * Math.PI) * 100, 42); }
    pop(t, b_20, 700, 560, () => priceTag('$20', 700, 560, { size: 100, rot: 0.04 }), { seed: 24 });
  }),
  sc(s3, 'STEP 3 · THE RETURN', null, t => {
    axes(140, 1000, 620, 460);
    mline([[160, 600], [280, 640], [380, 720], [480, 800], [600, 880], [720, 900]], { w: 12, color: C.green, prog: ease.outCubic(prog(t, s3 + 0.1, b_5 - s3)), seed: 31 });
    pop(t, s3 + 0.05, 160, 560, () => tag('$20', 200, 530, { bg: C.blue, size: 50, font: F.num }), { seed: 32 });
    pop(t, b_5, 720, 960, () => tag('$5', 790, 960, { bg: C.blue, size: 50, font: F.num }), { seed: 33 });
    pop(t, b_hand - 0.2, 930, 1390, () => bank(930, 1390, 0.55, { color: C.blue }), { seed: 35 });
    if (t >= b_hand) { const p = ease.inOutCubic(prog(t, b_hand, 0.8)); if (p < 1) crate(lerp(720, 930, p), lerp(840, 1300, p) - Math.sin(p * Math.PI) * 120, 100, 80, null); }
    if (t >= b_15) bracket(820, 600, 900, C.green, prog(t, b_15, 0.4));
    hero(t, b_15, '+$15', 400, 1240, { size: 220, color: C.green, seed: 34 });
    if (t >= b_prof) check(680, 1250, 1.2, C.green, prog(t, b_prof, 0.35));
  }),
  sc(s4, 'STEP 4 · THE RISK', 'red', t => {
    const floorY = 1320, ceilY = 620;
    pop(t, b_zero, 540, floorY, () => { mline([[120, floorY], [960, floorY]], { w: 12, wob: 0.4, seed: 41 }); tag('$0', 180, floorY + 70, { bg: C.ink, size: 50, font: F.num }); }, { seed: 42 });
    if (t >= s4 + 0.2) mline([[180, 1060], [300, 1120], [380, 1240]], { w: 12, color: C.green, prog: prog(t, s4 + 0.2, 1.4), seed: 43 });
    if (t >= b_climb - 0.3) mline([[120, ceilY], [960, ceilY]], { w: 8, dash: [24, 18], color: C.ink, wob: 0, prog: prog(t, b_climb - 0.3, 0.5) });
    if (t >= b_climb) mline([[460, 1240], [540, 1080], [610, 1110], [700, 860], [770, 890], [850, 620], [900, 470]], { w: 13, color: C.red, prog: ease.outCubic(prog(t, b_climb, b_nolim - b_climb + 0.4)), seed: 44 });
    if (t >= b_ceil + 0.2) { const p = ease.outBack(prog(t, b_ceil + 0.2, 0.4)); scribbleStar(850, 620, 50 * p, C.red); }
    pop(t, b_nolim, 900, 470, () => upArrow(940, 480, 1.4, C.red), { seed: 45 });
  }),
  sc(s5, 'STEP 5 · GAMESTOP', null, t => {
    pop(t, b_gme, 280, 1020, () => building(280, 1020, 300, 420, { color: C.blue, label: 'GAMESTOP' }), { seed: 51 });
    pop(t, b_jan, 760, 620, () => calendar(760, 620, { month: 'JAN', day: '2021', year: '', s: 0.95, rot: 0.05 }), { seed: 52 });
    for (let i = 0; i < 2; i++) { const x = 640 + i * 250; pop(t, b_funds + i * 0.15, x, 1120, () => { bank(x, 1120, 0.75, { color: C.red }); }, { seed: 53 + i }); }
    if (t >= b_short) for (let i = 0; i < 2; i++) { const p = ease.outBack(prog(t, b_short + i * 0.12, 0.4)); if (p > 0) downArrow(640 + i * 250, 880, 0.9 * p, C.red); }
    hero(t, b_17, '$17', 280, 1260, { size: 150, seed: 55 });
    if (t >= b_17 + 0.4) text('PRE-SPLIT PRICES', 280, 1370, { font: F.mono, size: 26, color: 'rgba(22,22,22,0.6)' });
  }),
  sc(s6, 'STEP 6 · THE RUSH', null, t => {
    for (let i = 0; i < 6; i++) { const x = 140 + (i % 3) * 110, y = 820 + Math.floor(i / 3) * 210; pop(t, s6 + 0.1 + i * 0.22, x, y, () => stick(x, y, 0.55, { color: C.green, pose: 'happy' }), { seed: 60 + i, amp: 3 }); }
    for (let i = 0; i < 3; i++) { const x = 220 + i * 140, y = 1360; pop(t, b_ss + i * 0.1, x, y, () => stick(x, y, 0.55, { color: C.red, pose: t > b_back ? 'sad' : 'stand' }), { seed: 70 + i }); }
    axes(560, 1360, 420, 720);
    const p = ease.inOutCubic(prog(t, s6 + 0.4, b_high + 0.6 - s6 - 0.4));
    mline([[580, 1300], [650, 1250], [700, 1200], [760, 1080], [820, 1020], [870, 860], [920, 760], [960, 600]], { w: 12, color: C.green, prog: p, seed: 73 });
    if (t >= b_back) for (let i = 0; i < 3; i++) { const q = ease.inOutCubic(prog(t, b_back + i * 0.15, 0.6)); if (q > 0 && q < 1) coin(lerp(220 + i * 140, 760, q), lerp(1240, 1080, q) - Math.sin(q * Math.PI) * 120, 32, { color: C.red, label: '' }); }
    pop(t, b_push, 760, 560, () => upArrow(760, 600, 1.2, C.green), { seed: 74 });
  }),
  sc(s7, 'STEP 7 · THE PEAK', null, t => {
    pop(t, b_28, 270, 640, () => calendar(270, 640, { month: 'JAN', day: '28', year: '2021', s: 1.0, rot: -0.05 }), { seed: 81 });
    hero(t, b_400, '$400+', 720, 650, { size: 180, color: C.green, seed: 82 });
    pop(t, b_fund, 300, 1260, () => bank(300, 1260, 1.0, { color: C.red }), { seed: 83 });
    hero(t, b_53, '−53%', 740, 1170, { size: 210, color: C.red, seed: 84 });
  }),
  sc(s8, 'STEP 8 · THE TRAP', null, t => {
    const gap = 380 - 160 * ease.outBack(prog(t, b_sq, 0.35));
    for (let i = 0; i < 3; i++) { const x = 440 + i * 100; pop(t, s8 + 0.1 + i * 0.1, x, 1000, () => stick(x, 1000, 0.6, { color: C.red, pose: t > b_forced ? 'sad' : 'stand' }), { seed: 90 + i }); }
    pop(t, s8 + 0.05, 540, 900, () => {
      box(540 - gap - 140, 720, 140, 360, { fill: '#8C8C8C', lw: 9 }); box(540 + gap, 720, 140, 360, { fill: '#8C8C8C', lw: 9 });
      mline([[540 - gap - 70, 1080], [540 - gap - 70, 1240], [540 + gap + 70, 1240], [540 + gap + 70, 1080]], { w: 12, wob: 0 });
    }, { seed: 94 });
    if (t >= b_forced) { const p = ease.outCubic(prog(t, b_forced, 0.5)); arrow([[140, 640], [140 + 200 * p, 640]], { color: C.ink, w: 12, head: 34, wob: 0 }); arrow([[940, 640], [940 - 200 * p, 640]], { color: C.ink, w: 12, head: 34, wob: 0 }); }
    if (t >= b_sq) { const p = ease.outBack(prog(t, b_sq + 0.1, 0.4)); scribbleStar(540, 1340, 70 * p, C.red); }
  }),
]});
THUMB = { stamp: 'BEARISH', stampY: 1450, draw: () => {
  axes(150, 1000, 760, 500);
  mline([[170, 960], [330, 930], [460, 880], [560, 800], [650, 700], [740, 620], [830, 520]], { w: 16, color: C.green, seed: 3 });
  upArrow(880, 530, 1.4, C.green);
  priceTag('$17', 300, 800, { size: 90, rot: -0.05 }); priceTag('$400+', 620, 560, { size: 90, rot: 0.04 });
  X.save(); X.translate(540, 1200); X.globalAlpha = 0.6; text('−53%', -12, 0, { font: F.num, size: 280, color: '#3FB6D9' }); text('−53%', 12, 0, { font: F.num, size: 280, color: '#E0457B' }); X.globalAlpha = 1;
  text('−53%', 0, 0, { font: F.num, size: 280, color: C.red, shadow: 8 }); X.restore();
}};
})();
