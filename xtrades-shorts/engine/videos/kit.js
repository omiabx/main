// Extra props for batch 2.
const L = require('../lib'); const { C, S, P, pop, lerp } = L;
const check = (x, y, r, o = {}) => L.line([[x - r, y], [x - r * .25, y + r * .7], [x + r, y - r * .8]], { col: C.green, w: 16, id: 'ck' + x, amp: 3, step: 999, ...o });
const curve = (x0, y0, x1, y1, id, o = {}) => { const p = [], n = 14; for (let i = 0; i <= n; i++) { const u = i / n; p.push([lerp(x0, x1, u), lerp(y0, y1, u) + (o.wob || 26) * Math.sin(u * 11 + 1) * Math.sin(u * 3.14)]); } return L.line(p, { id, w: 11, amp: 4, step: 99, ...o }); };
// shop / office block, base centre at x,y
const building = (x, y, w, h, { s = 1, lit = true, sign, fill = C.tan, id = 'bd', signCol = C.ink, cols = 4, rows = 2 } = {}) => L.at(x, y, { s }, () => { L.rect(-w / 2, -h, w, h, { id, fill, shadow: 12, step: 160 }); const gx = w * .8 / cols;
  for (let i = 0; i < cols * rows; i++) L.rect(-w * .4 + (i % cols) * gx + gx * .14, -h * .74 + Math.floor(i / cols) * h * .22, gx * .72, h * .15, { id: id + 'w' + i, fill: lit ? '#ffe07a' : '#55524e', w: 4, amp: 3 }); L.rect(-w * .1, -h * .24, w * .2, h * .24, { id: id + 'd', fill: C.ink });
  if (sign) { const z = Math.min(h * .13, w * .85 / L.tw(sign, 1)); L.text(sign, 0, -h * .87, z, { col: signCol }); } });
const box = (x, y, w, h, o = {}) => L.rect(x - w / 2, y - h / 2, w, h, { shadow: 10, fill: C.card, step: 180, ...o });
const loop = (x, y, rx, ry, k, o = {}) => { const p = []; for (let i = 0; i <= 20; i++) { const a = -1.5 + i / 20 * 6.7; p.push([x + Math.cos(a) * rx, y + Math.sin(a) * ry]); } L.line(p, { id: 'lp' + x, w: 12, col: C.red, step: 99, amp: 5, k, ...o }); };
const dust = (x, y, k, id) => { const r = L.rng(id); for (let j = 0; j < 12; j++) L.at(x + (r() - .5) * 220 * k, y - 60 * k + (r() - .5) * 200 * k, { a: 1 - k }, () => L.circle(0, 0, 11 * (1 - k * .6), { id: id + j, fill: C.card, w: 3 })); };
const lever = (x, y, z, k, s = 1) => L.at(x, y, { s }, () => { L.rect(-z * .5, -z * .75, z, z * 1.5, { id: 'lv', fill: C.card, shadow: 13, step: 200 }); L.text('ON', 0, -z * .57, z * .22, { col: k < .5 ? C.green : C.grey }); L.text('OFF', 0, z * .57, z * .22, { col: k > .5 ? C.red : C.grey }); L.rect(-z * .13, -z * .36, z * .26, z * .72, { id: 'sl', fill: C.ink }); const e = lerp(-z * .3, z * .3, k); L.line([[0, 0], [0, e]], { id: 'ls', w: z * .1, col: C.grey, amp: 2, step: 999 }); L.rect(-z * .34, e - z * .09, z * .68, z * .18, { id: 'lh', fill: k > .5 ? C.red : C.green, shadow: 8 }); });
module.exports = { lever, check, curve, building, box, loop, dust };
