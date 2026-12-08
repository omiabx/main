// V1: Market order vs limit order ($ACN)
(() => {
const dur = WORDS[WORDS.length - 1].e + 1.0;
const tEnd = cue('for more lessons');
// ---- beats (each lands on its trigger word) ----
const s1 = 0, b_mkt = beat(0.12, 'pop'), b_lim = beat(cue('limit'), 'pop'), b_fig = beat(cue('buy or sell'), 'pop', 0.8), b_cost = beat(cue('cost you'), 'whoosh');
const s2 = cue('a market order means'), b_now = beat(cue('right now'), 'whoosh'), b_any = beat(cue('any price'), 'pop');
const b_lim2 = beat(cue('a limit order means'), 'pop'), b_only = beat(cue('only'), 'pop'), b_my = beat(cue('my price'), 'pop'), b_better = beat(cue('better'), 'whoosh', 0.7);
const s3 = cue('on a normal day'), b_n1 = beat(cue('normal'), 'pop'), b_n2 = beat(cue('end up'), 'pop'), b_same = beat(cue('same'), 'tick', 1), b_may = beat(cue('may'), 'impact'), b_not = beat(cue('not'), 'whoosh');
const s4 = cue('accenture'), b_40 = beat(cue('$40'), 'impact'), b_drop = beat(cue('dropped'), 'whoosh'), b_buy = beat(cue('buyers'), 'pop'), b_dis = beat(cue('disappeared'), 'pop', 0.7);
const s5 = cue('sell orders'), b_took = beat(cue('took'), 'whoosh'), b_cent = beat(cue('one cent'), 'impact');
const s6 = cue('a limit order to sell'), b_38 = beat(cue('$38'), 'impact'), b_wait = beat(cue('waited'), 'pop'), b_nob = beat(cue('no buyer'), 'pop'), b_38b = beat(cue('$38', 2), 'whoosh', 0.7);
const s7 = cue('exchanges'), b_tr = beat(cue('those trades'), 'pop'), b_later = beat(cue('later'), 'whoosh'), b_knew = beat(cue('nobody'), 'pop');
const s8 = cue('that is why'), b_lot = beat(cue('a lot of traders'), 'pop'), b_type = cue('type in'), b_want = beat(cue('want'), 'pop');
registerType(b_type, '$38.00', 9, 0.8);
const ladder = ['$39.90', '$39.50', '$37.00', '$30.00', '$12.00', '$0.01'];
const rowY = i => 560 + i * 112;
ladder.forEach((_, i) => i > 0 && i < 5 && beat(b_took + 0.25 * i, 'tick', 0.6));

defineVideo({ dur, ticker: '$ACN', endStart: tEnd, scenes: [
  sc(s1, 'STEP 1 · TWO ORDERS', null, t => {
    pop(t, 0, 540, 760, () => { card(540, 760, 820, 470); text('ORDER', 175, 580, { font: F.mono, size: 34, align: 'left', spacing: 4 }); mline([[175, 610], [345, 610]], { w: 4, dash: [10, 8], wob: 0 }); }, { seed: 11, d: 0.3 });
    pop(t, b_mkt, 345, 790, () => tag('MARKET', 345, 790, { bg: C.red, size: 70, rot: -0.03 }), { seed: 12 });
    pop(t, b_lim, 745, 790, () => tag('LIMIT', 745, 790, { bg: C.green, size: 70, rot: 0.025 }), { seed: 13 });
    pop(t, b_fig, 220, 1300, () => stick(220, 1300, 0.85, { pose: t > b_cost + 0.6 ? 'sad' : 'point' }), { seed: 14 });
    if (t >= b_cost) { const p = ease.outCubic(prog(t, b_cost, 0.9)); arrow([[330, 1190], [lerp(330, 820, p), lerp(1190, 1260, p)]], { color: C.red, w: 9, dash: [18, 14], head: 28, prog: 1, wob: 0 }); pop(t, b_cost, 0, 0, () => coin(lerp(330, 880, p), lerp(1190, 1265, p), 52, { color: C.gold }), { seed: 15, from: 1 }); }
  }),
  sc(s2, 'STEP 2 · THE RULES', 'splitRev', t => {
    pop(t, s2, 300, 560, () => tag('MARKET', 300, 560, { bg: C.red, size: 74 }), { seed: 21 });
    if (t >= b_now) arrow([[130, 790], [lerp(130, 560, ease.outCubic(prog(t, b_now, 0.35))), 790]], { color: C.red, w: 14, head: 38 });
    pop(t, b_any, 790, 700, () => priceTag('$ ?', 790, 700, { size: 120, rot: 0.05 }), { seed: 22 });
    pop(t, b_lim2, 300, 1050, () => tag('LIMIT', 300, 1050, { bg: C.green, size: 74, rot: 0.02 }), { seed: 23 });
    pop(t, b_only, 300, 1290, () => padlock(300, 1260, 0.9, { color: C.green }), { seed: 24 });
    pop(t, b_my, 720, 1230, () => priceTag('$38', 720, 1230, { size: 120, rot: -0.04 }), { seed: 25 });
    pop(t, b_better, 930, 1210, () => upArrow(930, 1210, 1.2), { seed: 26 });
  }),
  sc(s3, 'STEP 3 · FLASH CRASH', null, t => {
    pop(t, b_n1, 300, 640, () => priceTag('$40.00', 300, 640, { size: 84, rot: -0.05 }), { seed: 31 });
    pop(t, b_n2, 790, 640, () => priceTag('$40.01', 790, 640, { size: 84, rot: 0.04 }), { seed: 32 });
    pop(t, b_same, 545, 650, () => text('≈', 545, 650, { font: F.block, size: 110 }), { seed: 33 });
    pop(t, b_may, 540, 1080, () => calendar(540, 1080, { month: 'MAY', day: '6', year: '2010', s: 1.35 }), { seed: 34, d: 0.45 });
    if (t >= b_not) cross(545, 650, 1.3, C.red, prog(t, b_not, 0.4));
  }),
  sc(s4, 'STEP 4 · THE DROP', null, t => {
    pop(t, s4, 250, 740, () => building(250, 740, 250, 290, { label: 'ACCENTURE' }), { seed: 41 });
    hero(t, b_40, '$40', 720, 600, { size: 230, seed: 42 });
    if (t >= s4 + 0.2) { axes(120, 1170, 840, 330);
      mline([[130, 950], [250, 935], [370, 955], [490, 940], [600, 948]], { w: 11, prog: prog(t, s4 + 0.2, 1.6), seed: 43 });
      if (t >= b_drop) mline([[600, 948], [660, 1010], [700, 990], [760, 1110], [800, 1090], [860, 1160]], { w: 12, color: C.red, prog: ease.outCubic(prog(t, b_drop, 0.9)), seed: 44 });
    }
    for (let i = 0; i < 4; i++) { const x = 270 + i * 180; const out = b_dis + 0.15 + i * 0.18; pop(t, b_buy + i * 0.07, x, 1330, () => stick(x, 1330, 0.48, { color: C.blue }), { seed: 45 + i, out }); }
  }),
  sc(s5, 'STEP 5 · THE FILL', null, t => {
    pop(t, s5, 230, 560, () => tag('MARKET', 230, 560, { bg: C.red, size: 60, rot: -0.04 }), { seed: 51 });
    text('BIDS', 680, 470, { font: F.mono, size: 34, spacing: 6 });
    ladder.forEach((v, i) => {
      pop(t, s5 + 0.1 + i * 0.06, 680, rowY(i), () => {
        const hit = t >= b_took + 0.25 * i; const last = i === ladder.length - 1;
        box(500, rowY(i) - 42, 360, 84, { fill: last && t >= b_cent ? '#F6D4CF' : C.white, lw: 7, r: 6 });
        text(v, 680, rowY(i) + 3, { font: F.num, size: 58, color: last ? C.red : C.ink });
        if (hit && !last) mline([[520, rowY(i)], [840, rowY(i)]], { w: 7, color: C.red, prog: prog(t, b_took + 0.25 * i, 0.2), wob: 0.5, seed: 52 + i });
      }, { seed: 60 + i, amp: 2 });
    });
    if (t >= b_took) { const p = ease.inOutCubic(prog(t, b_took, 0.25 * 5)); arrow([[420, 600], [420, lerp(600, rowY(5), p)]], { color: C.red, w: 14, head: 34, wob: 0 }); }
    hero(t, b_cent, '$0.01', 540, 1300, { size: 200, color: C.red, seed: 53 });
  }),
  sc(s6, 'STEP 6 · THE WAIT', 'green', t => {
    pop(t, s6, 290, 570, () => tag('LIMIT', 290, 570, { bg: C.green, size: 74 }), { seed: 61 });
    hero(t, b_38, '$38', 750, 580, { size: 200, seed: 62 });
    pop(t, s6 + 0.3, 300, 1150, () => stick(300, 1150, 0.9, { color: C.green, pose: 'hold' }), { seed: 63 });
    pop(t, b_wait, 300, 820, () => padlock(300, 850, 0.9, { color: C.green }), { seed: 64 });
    pop(t, b_nob, 760, 1150, () => { X.globalAlpha *= 0.85; dashedStick(760, 1150, 0.9, C.blue); }, { seed: 65 });
    pop(t, b_38b, 760, 860, () => { priceTag('$38', 760, 860, { size: 80, rot: 0.05, shadow: 6 }); cross(740, 860, 1.1, C.red, prog(t, b_38b + 0.25, 0.35)); }, { seed: 66 });
  }),
  sc(s7, 'STEP 7 · AFTER', null, t => {
    pop(t, s7, 540, 760, () => bank(540, 760, 1.25, { color: C.blue }), { seed: 71 });
    [300, 540, 780].forEach((x, i) => pop(t, b_tr + i * 0.1, x, 1020, () => { box(x - 105, 970, 210, 100, { fill: C.white, lw: 7, shadow: 7, r: 8 }); text('$0.01', x, 1022, { font: F.num, size: 56, color: C.red }); if (t >= b_later + i * 0.12) cross(x, 1020, 0.9, C.ink, prog(t, b_later + i * 0.12, 0.3)); }, { seed: 72 + i }));
    pop(t, b_knew, 540, 1340, () => { stick(540, 1340, 0.6, { color: C.ink, pose: 'stand' }); text('?', 610, 1180, { font: F.mark, size: 90, color: C.ink }); }, { seed: 76 });
  }),
  sc(s8, 'STEP 8 · THE HABIT', null, t => {
    [260, 540, 820].forEach((x, i) => pop(t, b_lot + i * 0.1, x, 760, () => stick(x, 760, 0.62, { color: C.green, pose: 'happy' }), { seed: 81 + i }));
    if (t >= b_lot) { sfx; }
    pop(t, b_lot + 0.5, 540, 1150, () => {
      card(540, 1150, 820, 300);
      tag('LIMIT', 290, 1150, { bg: C.green, size: 60, rot: -0.02, shadow: 6 });
      box(470, 1095, 380, 110, { fill: '#FBFAF5', lw: 6, r: 8 });
      const s = typed(t, b_type, '$38.00', 9); text(s + ((Math.floor(t * 2.5) % 2 && s.length < 6) ? '|' : ''), 500, 1152, { font: F.num, size: 76, align: 'left' });
      if (t >= b_want) check(920, 1150, 0.9, C.green, prog(t, b_want, 0.35));
    }, { seed: 85 });
  }),
]});
})();
THUMB = { stamp: 'BEARISH', draw: () => {
  calendar(250, 560, { month: 'MAY', day: '6', year: '2010', s: 1.05, rot: -0.07 });
  priceTag('$40', 730, 600, { size: 140, rot: 0.05 }); cross(700, 600, 1.6, C.red, 1);
  arrow([[540, 760], [540, 900]], { color: C.red, w: 18, head: 50, wob: 0 });
  X.save(); X.translate(540, 1110); X.rotate(-0.03);
  X.globalAlpha = 0.6; text('$0.01', -12, 0, { font: F.num, size: 380, color: '#3FB6D9' }); text('$0.01', 12, 0, { font: F.num, size: 380, color: '#E0457B' }); X.globalAlpha = 1;
  text('$0.01', 0, 0, { font: F.num, size: 380, color: C.red, shadow: 10 }); X.restore();
}};
