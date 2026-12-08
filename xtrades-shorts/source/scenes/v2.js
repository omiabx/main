// V2: What is a stock split ($NVDA)
(() => {
const dur = WORDS[WORDS.length - 1].e + 1.0, tEnd = cue('for more lessons');
const b_split = beat(cue('split'), 'whoosh'), b_cheap = beat(cue('cheaper'), 'pop'), b_same = beat(cue('same amount'), 'pop');
const s2 = cue('think of a pizza'), b_pz = beat(cue('pizza'), 'pop'), b_ten = beat(cue('ten slices'), 'whoosh'), b_samep = beat(cue('same pizza'), 'pop');
const s3 = cue('nvidia'), b_june = beat(cue('june'), 'impact');
const s4 = cue('the friday before'), b_1200 = beat(cue('$1,200'), 'impact'), b_mon = beat(cue('on monday'), 'pop'), b_tens = beat(cue('ten shares'), 'whoosh'), b_120 = beat(cue('$120'), 'impact');
const s5 = cue('if you owned'), b_e1 = beat(cue('$1,200', 2), 'pop'), b_e2 = beat(cue('$120', 2), 'pop'), b_still = beat(cue('$1,200', 3), 'impact');
const s6 = cue('the whole company'), b_too = beat(cue('too'), 'pop');
const s7 = cue('companies split'), b_reg = beat(cue('regular people'), 'pop'), b_p1200 = beat(cue('a price of'), 'pop'), b_scare = beat(cue('scares'), 'whoosh'), b_p120 = beat(cue('$120', 3), 'pop'), b_easy = beat(cue('easy'), 'pop');
const s8 = cue('there is also'), b_rev = beat(cue('reverse'), 'pop'), b_glue = beat(cue('glues'), 'whoosh'), b_few = beat(cue('fewer'), 'impact', 0.8), b_fall = beat(cue('fallen'), 'whoosh'), b_warn = beat(cue('warning'), 'impact');
for (let i = 0; i < 10; i++) beat(b_tens + 0.06 * i, 'tick', 0.5);
const grid = (i, cx, cy, sp = 150) => [cx + ((i % 5) - 2) * sp, cy + Math.floor(i / 5) * 140];
const mini = (x, y, s = 1) => crate(x, y, 120 * s, 100 * s, null);

defineVideo({ dur, ticker: '$NVDA', endStart: tEnd, scenes: [
  sc(0, 'STEP 1 · THE BASICS', null, t => {
    // one big share crate that splits into ten
    if (t < b_split + 0.25) pop(t, 0.02, 540, 720, () => { crate(540, 720, 440, 330, 'SHARE', { size: 60 }); }, { seed: 11, d: 0.3 });
    for (let i = 0; i < 10; i++) { if (t < b_split + 0.2) break; const [gx, gy] = grid(i, 540, 700); const p = ease.outBack(prog(t, b_split + 0.2 + i * 0.03, 0.4));
      X.save(); X.globalAlpha *= clamp(p * 2); const d = drift(20 + i, t, 3); X.translate(lerp(540, gx, p) + d.x, lerp(720, gy, p) + d.y); X.scale(lerp(0.5, 1, p), lerp(0.5, 1, p)); mini(0, 0); X.restore(); }
    pop(t, b_cheap, 830, 960, () => downArrow(830, 960, 1.3, C.green), { seed: 13 });
    pop(t, b_same, 540, 1250, () => { coinStack(330, 1300, 5, 70); text('=', 540, 1230, { font: F.block, size: 130, color: C.green }); coinStack(750, 1300, 5, 70); }, { seed: 14 });
  }),
  sc(s2, 'STEP 2 · THE PIZZA', null, t => {
    const p = prog(t, b_ten, 0.6); const cuts = t < b_ten ? 1 : 10;
    pop(t, b_pz, 540, 860, () => pizza(540, 860, 300, cuts, { spread: 36 * ease.outBack(p) }), { seed: 21 });
    if (t >= b_samep) { check(880, 1280, 1.3, C.green, prog(t, b_samep, 0.35)); }
  }),
  sc(s3, 'STEP 3 · NVIDIA', null, t => {
    pop(t, s3, 300, 1130, () => building(300, 1130, 300, 420, { color: C.green, fill: 'rgba(30,158,85,0.12)', label: 'NVIDIA' }), { seed: 31 });
    pop(t, b_june, 760, 960, () => calendar(760, 960, { month: 'JUNE', day: '10', year: '2024', s: 1.3, rot: 0.05 }), { seed: 32, d: 0.45 });
  }),
  sc(s4, 'STEP 4 · FRI VS MON', null, t => {
    pop(t, s4, 250, 560, () => tag('FRI', 250, 560, { bg: C.blue, size: 60 }), { seed: 41 });
    pop(t, s4 + 0.15, 250, 760, () => crate(250, 760, 260, 200, 'NVDA', { size: 44 }), { seed: 42 });
    hero(t, b_1200, '$1,200', 720, 720, { size: 190, seed: 43 });
    pop(t, b_mon, 250, 1000, () => tag('MON', 250, 1000, { bg: C.blue, size: 60 }), { seed: 44 });
    for (let i = 0; i < 10; i++) { const x = 470 + (i % 5) * 110, y = 1020 + Math.floor(i / 5) * 105; pop(t, b_tens + 0.06 * i, x, y, () => mini(x, y, 0.75), { seed: 45 + i, amp: 2 }); }
    hero(t, b_120, '$120', 720, 1320, { size: 170, color: C.green, seed: 56 });
  }),
  sc(s5, 'STEP 5 · YOUR MONEY', null, t => {
    pop(t, s5 + 0.1, 540, 600, () => text('1 × $1,200', 540, 600, { font: F.num, size: 130 }), { seed: 51 });
    if (t >= b_e1) mline([[230, 690], [850, 690]], { w: 6, dash: [12, 10], wob: 0, prog: prog(t, b_e1, 0.4) });
    pop(t, b_e2, 540, 820, () => text('10 × $120', 540, 820, { font: F.num, size: 130 }), { seed: 52 });
    hero(t, b_still, '= $1,200', 540, 1120, { size: 190, color: C.green, seed: 53 });
    if (t >= b_still + 0.3) check(540, 1330, 1.1, C.green, prog(t, b_still + 0.3, 0.35));
  }),
  sc(s6, 'STEP 6 · THE COMPANY', null, t => {
    pop(t, s6, 280, 1050, () => { building(280, 1050, 280, 430, { color: C.blue, label: 'FRI' }); }, { seed: 61 });
    pop(t, s6 + 0.25, 800, 1050, () => { building(800, 1050, 280, 430, { color: C.blue, label: 'MON' }); }, { seed: 62 });
    pop(t, b_too, 540, 830, () => text('=', 540, 830, { font: F.block, size: 160, color: C.green }), { seed: 63 });
  }),
  sc(s7, 'STEP 7 · THE PRICE TAG', 'splitRev', t => {
    pop(t, b_p1200, 270, 560, () => priceTag('$1,200', 270, 560, { size: 90 }), { seed: 71 });
    for (let i = 0; i < 3; i++) { const x0 = 620 + i * 140; const p = ease.inOutCubic(prog(t, b_scare + i * 0.1, 0.9)); pop(t, b_reg + i * 0.08, x0, 820, () => { X.save(); X.globalAlpha *= 1 - 0.7 * p; stick(x0 + p * 120, 820, 0.55, { color: C.red, pose: t > b_scare ? 'sad' : 'stand' }); X.restore(); }, { seed: 72 + i }); }
    pop(t, b_p120, 270, 1060, () => priceTag('$120', 270, 1060, { size: 90, rot: 0.04 }), { seed: 76 });
    for (let i = 0; i < 3; i++) { const x = 620 + i * 140; pop(t, b_easy + i * 0.08, x, 1320, () => stick(x, 1320, 0.55, { color: C.green, pose: 'happy' }), { seed: 77 + i }); }
  }),
  sc(s8, 'STEP 8 · THE OPPOSITE', null, t => {
    const p = ease.inOutCubic(prog(t, b_glue, 1.2));
    if (t < b_few + 0.1) for (let i = 0; i < 10; i++) { const [gx, gy] = grid(i, 540, 600, 140); pop(t, b_rev + i * 0.03, gx, gy, () => { X.save(); X.translate(lerp(gx, 540, p), lerp(gy, 680, p)); mini(0, 0, 0.85); X.restore(); }, { seed: 80 + i, amp: 2 }); }
    pop(t, b_few, 540, 680, () => crate(540, 680, 380, 260, 'SHARE', { size: 54 }), { seed: 91 });
    if (t >= b_fall - 0.4) { axes(130, 1360, 520, 330); mline([[150, 1060], [260, 1120], [340, 1100], [430, 1220], [520, 1210], [620, 1330]], { w: 11, color: C.red, prog: ease.outCubic(prog(t, b_fall - 0.4, 1.0)), seed: 92 }); }
    pop(t, b_warn, 830, 1180, () => warnSign(830, 1180, 1.1), { seed: 93 });
  }),
]});
THUMB = { stamp: 'BULLISH', stampY: 1440, draw: () => {
  crate(300, 560, 300, 230, 'NVDA', { size: 50 }); priceTag('$1,200', 760, 560, { size: 110, rot: 0.05 });
  arrow([[540, 720], [540, 840]], { color: C.ink, w: 16, head: 46, wob: 0 });
  for (let i = 0; i < 10; i++) { const x = 300 + (i % 5) * 120, y = 940 + Math.floor(i / 5) * 105; crate(x, y, 100, 84, null); }
  X.save(); X.translate(540, 1215); X.globalAlpha = 0.6; text('10 × $120', -10, 0, { font: F.num, size: 190, color: '#3FB6D9' }); text('10 × $120', 10, 0, { font: F.num, size: 190, color: '#E0457B' }); X.globalAlpha = 1;
  text('10 × $120', 0, 0, { font: F.num, size: 190, color: C.green, shadow: 8 }); X.restore();
}};
})();
