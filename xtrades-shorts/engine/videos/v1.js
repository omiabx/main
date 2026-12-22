const L = require('../lib'); const { C, S, P, pop, ease, out, lerp, clamp } = L;
const live = (x, t, a = 1) => a * (70 * Math.sin(x * .011 + t * 2.1) + 45 * Math.sin(x * .023 - t * 3.3) + 22 * Math.sin(x * .05 + t * 4.7));
module.exports = ({ w, scene, fx }) => {
  { // hook: a jumping price gets padlocked
    const a = w('locks in'), b = w('decide later'), c = w('buy or sell');
    fx('impact', a + .12); fx('pop', b); fx('tick', b + .35); fx('tick', b + .6); fx('tick', b + .85); fx('pop', c);
    scene(0, null, () => { const tt = S.t, Y = 760, pts = []; for (let x = 90; x <= 990; x += 45) pts.push([x, Y + live(x, tt) * out(P(-.2, .5))]); L.line(pts, { id: 'lv', w: 8, amp: 3, step: 99, col: tt < a ? C.ink : C.grey });
      const locked = tt >= a, py = locked ? Y : Y + live(660, tt), val = locked ? 100 : Math.round(100 - live(660, tt) * .16);
      if (locked) L.line([[90, Y], [990, Y]], { id: 'dl', w: 6, dash: [20, 14], col: C.green, amp: 1, k: P(a, .3) });
      L.card('$' + val, 620, py, 150, { r: -3, id: 'tag' }); const d = P(a, .14); if (locked) L.lock(855, lerp(Y - 420, Y - 10, d * d), 190, { open: 1 - P(a + .12, .08), r: 6 });
      if (tt > b) { L.calendar(270, 1170, 230, String(1 + Math.min(29, Math.floor((tt - b) * 14))), { s: pop(b), flip: Math.abs(Math.cos(tt * 14)) * .5 + .5 }); }
      if (tt > c - .1) L.stick(690, 1390, 330, { s: pop(c - .1), pose: 'shrug', id: 'h' }); if (tt > c + .15) L.hero('?', 850, 1080, 150, C.gold, { s: pop(c + .15), r: 8 }); }); }
  { const t0 = w('Say a concert') - .06, p = w('$100'), d = w("don't know"), f = w('$5'), h = w('holds that'), fr = w('Friday');
    fx('pop', t0 + .15); fx('impact', p, .7); fx('pop', d); fx('whoosh', f); fx('coin', f + .45); fx('click', h + .15); fx('thump', fr);
    scene(t0, 'STEP 1 · THE DEPOSIT', () => { L.ticket(560, 600, 540, { s: pop(t0 + .1), price: S.t > p ? '$100' : '' });
      L.stick(250, 1390, 400, { s: pop(t0 + .3), id: 'me', pose: S.t > f ? 'point' : S.t > d ? 'shrug' : 'idle', face: S.t > d && S.t < f ? 'none' : 'smile' }); if (S.t > d && S.t < f) L.hero('?', 390, 960, 150, C.gold, { s: pop(d) });
      if (S.t > f - .3) L.stick(840, 1390, 400, { s: pop(f - .3), id: 'sl', flip: true }); const k = ease(P(f, .5)); if (S.t > f) { L.coin(lerp(400, 730, k), 1130 - Math.sin(k * 3.14) * 130, 52, { label: '$5' }); }
      if (S.t > h) L.lock(815, 640, 150, { s: pop(h), open: 1 - P(h + .15, .1), r: 8 }); if (S.t > fr - .1) L.calendar(560, 935, 210, 'FRI', { s: pop(fr - .1), r: 4 }); }); }
  { const t0 = w('If the show') - .06, j = w('jump to'), v = w('$250'), s = w('still pay'), h = w('$100');
    fx('whoosh', j); fx('impact', v, .9); fx('click', s); fx('impact', h + .3); for (let i = 0; i < 8; i++) fx('tick', t0 + .1 + i * .09, .6);
    scene(t0, 'STEP 2 · THE CROWD', () => { for (let i = 0; i < 12; i++) L.stick(140 + (i % 6) * 155 + (i > 5 ? 40 : 0), (i > 5 ? 1400 : 1240) + Math.abs(Math.sin(S.t * 7 + i)) * -16, 190, { s: pop(t0 + .1 + i * .06), pose: 'up', id: 'cr' + i, w: 5, a: S.t > h ? .3 : 1 });
      const k = ease(P(j, v - j + .1)); if (S.t < h + .3) { L.hero('$' + Math.round(lerp(100, 250, k)), 480, lerp(720, 600, k), 210, k > 0 ? C.red : C.ink, { r: -3 }); if (S.t > j) L.arrow(840, 860, 840, 480, { k: P(j, .4), col: C.red, w: 14, head: 54 }); }
      if (S.t > s) L.ticket(S.t > h + .3 ? 420 : 420, S.t > h + .3 ? 560 : 930, 430, { s: pop(s) }); if (S.t > s) L.lock(S.t > h + .3 ? 640 : 640, S.t > h + .3 ? 590 : 960, 125, { s: pop(s + .1) });
      if (S.t > h + .3) { L.card('$250 - $100 - $5', 540, 830, 84, { s: pop(h + .3), r: 1 }); L.hero('+$145', 540, 1050, 230, C.green, { s: pop(h + .45) }); } }); fx('pop', h + .45); }
  { const t0 = w('If the price') - .06, d = w('$40'), a = w('walk away'), l = w('only lose'), f = w('$5');
    fx('whoosh', d - .3); fx('impact', d, .8); fx('step', a); fx('step', a + .22); fx('step', a + .44); fx('step', a + .66); fx('impact', f);
    scene(t0, 'STEP 3 · THE OTHER WAY', () => { const k = ease(P(d - .35, .4)); L.line([[120, 660], [330, 640], [480, 670]], { id: 'f1', w: 8 }); L.line([[480, 670], [600, 780], [680, 770], [800, 920]], { id: 'f2', w: 10, col: C.red, k: P(d - .35, .45) }); L.hero('$' + Math.round(lerp(100, 40, k)), lerp(330, 830, k), lerp(530, 650, k), 170, k > .5 ? C.red : C.ink, { r: 3 });
      L.ticket(270, 940, 340, { a: S.t > a ? .35 : 1, price: '$100' }); L.stick(lerp(430, 900, P(a, 2.2)), 1390, 360, { id: 'wa', walk: S.t > a ? S.t - a : 0, pose: S.t > a ? 'idle' : 'shrug' }); if (S.t > f - .05) L.hero('-$5', 400, 1230, 230, C.red, { s: pop(f - .05) }); }); }
  { const t0 = w('Stock options') - .06, p = w('premium'), c = w('one contract'), h = w('100 shares');
    fx('pop', t0 + .1); fx('whoosh', p - .35); fx('coin', p + .1); fx('pop', c); for (let i = 0; i < 10; i++) fx('tick', c + .2 + i * .09, .7); fx('impact', h);
    scene(t0, 'STEP 4 · THE REAL VERSION', () => { L.paper(lerp(540, 300, ease(P(c - .2, .4))), 700, { s: pop(t0 + .1) * 1.9, price: '$100' });
      if (S.t < c) { L.stick(170, 1390, 380, { id: 'b', pose: 'point' }); const k = ease(P(p - .35, .5)); if (S.t > p - .4) L.coin(lerp(330, 540, k), lerp(1130, 900, k) - Math.sin(k * 3) * 60, 60); }
      else { const n = Math.floor(P(c + .2, .95) * 100); for (let i = 0; i < n; i++) L.rect(545 + (i % 10) * 44, 500 + Math.floor(i / 10) * 44, 35, 35, { id: 'g' + i, fill: C.lgreen, w: 3, amp: 2 }); if (S.t > h) L.hero('x100', 540, 1150, 240, C.green, { s: pop(h) }); } }); }
  { const t0 = w('Every option') - .06, e = w('end date'), n = w('never gets'), x = w('expire worth'), z = w('nothing');
    fx('pop', t0 + .1); for (let i = 0; i < 6; i++) fx('tick', e + i * .28); fx('whoosh', n); fx('crumple', x); fx('impact', z);
    scene(t0, 'STEP 5 · THE CATCH', () => { const left = Math.max(0, 30 - Math.floor(P(e, z - e) * 30)); L.calendar(250, 620, 260, String(left), { s: pop(t0 + .1), col: left < 6 ? C.red : C.ink, flip: S.t > e && left > 0 ? .7 + .3 * Math.abs(Math.cos(S.t * 11)) : 1 });
      L.line([[110, 900], [960, 900]], { id: 'st', w: 6, dash: [20, 14], col: C.green, amp: 1, k: P(t0 + .3, .5) }); L.card('$100', 860, 830, 62, { s: pop(t0 + .5), r: 2 }); const pts = []; for (let x2 = 110; x2 <= 950; x2 += 42) pts.push([x2, 1090 + 60 * Math.sin(x2 * .012) + 35 * Math.sin(x2 * .031) - x2 * .05]); L.line(pts, { id: 'pr', w: 8, amp: 4, step: 99, k: P(n - 1, z - n + 1) });
      if (S.t > e) { const c = P(x, .5); L.paper(640, 640, { s: pop(e) * lerp(1.4, .55, c), r: -3 + c * 40, price: '$100', a: 1 - c * .45 }); } if (S.t > z - .05) L.hero('$0', 540, 1290, 240, C.red, { s: pop(z - .05) }); }); }
};
