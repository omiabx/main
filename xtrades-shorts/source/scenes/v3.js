// V3: What is a dividend ($KO)
(() => {
const dur = WORDS[WORDS.length - 1].e + 1.0, tEnd = cue('for more lessons');
const b_cash = beat(cue('cash'), 'pop'), b_comp = beat(cue('company'), 'pop'), b_pays = beat(cue('pays'), 'whoosh'), b_own = beat(cue('owning'), 'pop');
const s2 = cue('coca-cola'), b_yr = beat(cue('2026'), 'pop'), b_53c = beat(cue('53'), 'impact'), b_4x = beat(cue('four times'), 'pop');
const s3 = cue('so if you own'), b_100 = beat(cue('100'), 'pop'), b_53 = beat(cue('$53'), 'impact'), b_3m = beat(cue('three months'), 'pop'), b_212 = beat(cue('$212'), 'impact'), b_never = beat(cue('never'), 'pop');
const s4 = cue('coca-cola', 2), b_64 = beat(cue('64'), 'impact');
const s5 = cue('to get paid'), b_ex = beat(cue('ex-dividend'), 'impact', 0.8), b_buy = beat(cue('if you buy'), 'pop'), b_person = beat(cue('person'), 'whoosh');
const s6 = cue('new traders'), b_price = beat(cue('price'), 'pop'), b_drop = beat(cue('drops'), 'whoosh'), b_amt = beat(cue('dividend amount'), 'pop'), b_leave = beat(cue('leaving'), 'whoosh');
const s7 = cue('dividend investors'), b_years = beat(cue('years'), 'pop'), b_pile = beat(cue('pile'), 'impact', 0.8);
const s8 = cue('not every'), b_fast = beat(cue('fast growing'), 'pop'), b_keep = beat(cue('keep the cash'), 'pop'), b_grow = beat(cue('grow the business'), 'whoosh');
for (let i = 0; i < 4; i++) beat(b_4x + 0.12 * i, 'tick', 0.6);
for (let i = 0; i < 10; i++) beat(b_years + 0.45 + i * 0.13, 'tick', 0.5);
const fly = (t, t0, x0, y0, x1, y1, r = 45, d = 0.7) => { if (t < t0) return; const p = ease.inOutCubic(prog(t, t0, d)); coin(lerp(x0, x1, p), lerp(y0, y1, p) - Math.sin(p * Math.PI) * 120, r); };

defineVideo({ dur, ticker: '$KO', endStart: tEnd, scenes: [
  sc(0, 'STEP 1 · THE PAYOUT', null, t => {
    pop(t, b_comp, 300, 1080, () => building(300, 1080, 300, 460, { color: C.blue }), { seed: 11 });
    pop(t, b_own, 790, 1060, () => { stick(790, 1060, 0.95, { color: C.green, pose: t > b_pays + 0.8 ? 'happy' : 'stand' }); crate(790, 1150, 150, 110, null); }, { seed: 12 });
    for (let i = 0; i < 3; i++) fly(t, b_pays + i * 0.2, 300, 760, 700 + i * 90, 620, 42);
    pop(t, b_cash, 540, 560, () => {}, {});
  }),
  sc(s2, 'STEP 2 · COCA-COLA', null, t => {
    pop(t, s2, 280, 960, () => building(280, 960, 280, 420, { color: C.red, fill: 'rgba(222,58,46,0.10)', label: 'COCA-COLA' }), { seed: 21 });
    pop(t, b_yr, 760, 600, () => tag('2026', 760, 600, { bg: C.blue, size: 64, font: F.num }), { seed: 22 });
    hero(t, b_53c, '$0.53', 760, 860, { size: 200, color: C.green, seed: 23 });
    for (let i = 0; i < 4; i++) pop(t, b_4x + 0.12 * i, 260 + i * 185, 1260, () => coin(260 + i * 185, 1260, 62, { label: 'Q' + (i + 1) }), { seed: 24 + i });
  }),
  sc(s3, 'STEP 3 · THE MATH', null, t => {
    pop(t, b_100, 540, 560, () => text('100 × $0.53', 540, 560, { font: F.num, size: 120 }), { seed: 31 });
    hero(t, b_53, '$53', 300, 830, { size: 190, color: C.green, seed: 32 });
    pop(t, b_3m, 720, 830, () => text('× 4', 720, 830, { font: F.num, size: 150, color: C.blue }), { seed: 33 });
    if (t >= b_212 - 0.1) mline([[180, 960], [900, 960]], { w: 7, wob: 0.4, prog: prog(t, b_212 - 0.1, 0.3) });
    hero(t, b_212, '$212', 540, 1130, { size: 190, color: C.green, seed: 34 });
    pop(t, b_never, 540, 1340, () => { crate(470, 1340, 150, 110, null); padlock(620, 1340, 0.6); }, { seed: 35 });
  }),
  sc(s4, 'STEP 4 · THE STREAK', null, t => {
    hero(t, b_64, '64', 300, 760, { size: 340, color: C.green, seed: 41 });
    for (let i = 0; i < 8; i++) { const h = 70 + i * 50, x = 540 + i * 62; const p = ease.outCubic(prog(t, s4 + 0.3 + i * 0.12, 0.4)); if (p > 0) box(x, 1360 - h * p, 46, h * p, { fill: C.green, lw: 6 }); }
    if (t > s4 + 1.4) upArrow(980, 900, 1.2, C.green);
    axes(510, 1380, 520, 520);
  }),
  sc(s5, 'STEP 5 · THE DATE', null, t => {
    const days = ['', 'EX', ''];
    for (let i = 0; i < 3; i++) { const x = 220 + i * 320; pop(t, s5 + 0.15 + i * 0.12, x, 640, () => { X.save(); X.translate(x, 640); X.scale(0.85, 0.85); calendar(0, 0, { month: '', day: days[i], year: '', rot: 0 }); if (i === 1) { X.globalAlpha *= 0.25; X.fillStyle = C.red; X.fillRect(-116, -56, 232, 192); } X.restore(); }, { seed: 51 + i }); }
    if (t >= b_ex + 0.3) { check(220, 870, 1, C.green, prog(t, b_ex + 0.3, 0.3)); }
    if (t >= b_buy) { cross(860, 870, 1, C.red, prog(t, b_buy, 0.3)); }
    pop(t, b_buy, 820, 1180, () => stick(820, 1180, 0.85, { color: C.blue, pose: 'sad' }), { seed: 56 });
    pop(t, b_buy, 260, 1180, () => stick(260, 1180, 0.85, { color: C.green, pose: t > b_person + 0.6 ? 'happy' : 'stand' }), { seed: 57 });
    if (t >= b_person) { const p = ease.inOutCubic(prog(t, b_person, 0.8)); coin(lerp(820, 300, p), 960 - Math.sin(p * Math.PI) * 140, 48); }
  }),
  sc(s6, 'STEP 6 · THE DROP', null, t => {
    axes(140, 1100, 560, 520);
    const yA = 700, yB = 790, xg = 420;
    if (t >= b_price) mline([[160, yA + 20], [300, yA - 10], [xg, yA]], { w: 11, color: C.ink, prog: prog(t, b_price, 0.5), seed: 61 });
    if (t >= b_drop) { mline([[xg, yA], [xg, yB]], { w: 6, color: C.red, dash: [10, 10], wob: 0, prog: prog(t, b_drop, 0.3) }); mline([[xg, yB], [560, yB + 10], [680, yB - 20]], { w: 11, color: C.ink, prog: prog(t, b_drop + 0.3, 0.5), seed: 62 }); }
    pop(t, b_amt, 560, 640, () => tag('−$0.53', 560, 640, { bg: C.red, size: 54, font: F.num }), { seed: 63 });
    pop(t, b_leave - 0.4, 820, 1390, () => building(820, 1390, 240, 330, { color: C.blue }), { seed: 64 });
    for (let i = 0; i < 3; i++) fly(t, b_leave + i * 0.15, 820, 1220, 560 + i * 120, 1310, 38);
  }),
  sc(s7, 'STEP 7 · THE LONG GAME', null, t => {
    pop(t, b_years - 0.3, 540, 760, () => stick(540, 760, 1.0, { color: C.green, pose: 'happy' }), { seed: 71 });
    const n = Math.floor(clamp((t - b_years - 0.45) / 0.13, 0, 10));
    for (let k = 0; k < 3; k++) { const m = Math.max(0, n - k * 2); if (m > 0) coinStack(300 + k * 240, 1320, Math.min(m + k, 12), 80); }
    if (t > b_pile) upArrow(940, 1000, 1.2, C.green);
  }),
  sc(s8, 'STEP 8 · NOT ALL', null, t => {
    pop(t, s8 + 0.1, 280, 860, () => building(280, 860, 240, 360, { color: C.blue }), { seed: 81 });
    pop(t, s8 + 0.4, 760, 860, () => { coin(760, 640, 56); cross(760, 640, 1.3, C.red, prog(t, s8 + 0.6, 0.3)); }, { seed: 82 });
    pop(t, b_fast, 280, 1370, () => building(280, 1370, 240, 360, { color: C.green, fill: 'rgba(30,158,85,0.12)' }), { seed: 83 });
    if (t >= b_keep) { coin(280, 1240, 44); }
    if (t >= b_grow) { const p = ease.outCubic(prog(t, b_grow, 0.6)); arrow([[560, 1330], [560 + 280 * p, 1330 - 280 * p]], { color: C.green, w: 14, head: 40, wob: 0 }); }
  }),
]});
THUMB = { stamp: 'BULLISH', draw: () => {
  building(270, 900, 280, 380, { color: C.red, fill: 'rgba(222,58,46,0.10)' });
  for (let i = 0; i < 3; i++) coin(540 + i * 120, 560 + (i % 2) * 50, 56);
  coinStack(820, 900, 9, 90);
  X.save(); X.translate(540, 1170); X.globalAlpha = 0.6; text('$212/YR', -10, 0, { font: F.num, size: 230, color: '#3FB6D9' }); text('$212/YR', 10, 0, { font: F.num, size: 230, color: '#E0457B' }); X.globalAlpha = 1;
  text('$212/YR', 0, 0, { font: F.num, size: 230, color: C.green, shadow: 8 }); X.restore();
}};
})();
