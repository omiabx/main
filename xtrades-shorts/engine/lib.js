// Hand-drawn "paper notebook" motion-graphics kit that matches the Xtrades Shorts look.
const { createCanvas, loadImage, GlobalFonts, Path2D } = require('@napi-rs/canvas');
const path = require('path');
const A = p => path.join(__dirname, 'assets', p);
GlobalFonts.registerFromPath(A('Anton.ttf'), 'Anton');
GlobalFonts.registerFromPath(A('CourierPrime-Bold.ttf'), 'CourierP');
GlobalFonts.registerFromPath(A('JetBrainsMono.ttf'), 'JBMono');

const W = 1080, H = 1920, FPS = 30;
const C = { ink: '#1a191c', card: '#f5efe6', green: '#279547', lgreen: '#b0d8a8', red: '#d02d25', lred: '#f1b0aa',
  tan: '#e0d19f', gold: '#dfa32b', grey: '#8b877f', navy: '#1a1b33', cyan: '#1cbde8', purple: '#5a2fdb', orange: '#e75130', white: '#fbf8f0', night: '#2b2d4a' };

// ---------- helpers ----------
const clamp = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x));
const lerp = (a, b, k) => a + (b - a) * k;
const ease = k => { k = clamp(k); return k < .5 ? 4 * k * k * k : 1 - Math.pow(-2 * k + 2, 3) / 2; };
const out = k => 1 - Math.pow(1 - clamp(k), 3);
const back = k => { k = clamp(k); const c = 1.9; return 1 + (c + 1) * Math.pow(k - 1, 3) + c * Math.pow(k - 1, 2); };
function hash(s) { let h = 2166136261; for (let i = 0; i < s.length; i++) { h ^= s.charCodeAt(i); h = Math.imul(h, 16777619); } return h >>> 0; }
function rng(seed) { let a = typeof seed === 'string' ? hash(seed) : seed; return () => { a |= 0; a = a + 0x6D2B79F5 | 0; let t = Math.imul(a ^ a >>> 15, 1 | a); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; }; }

let g = null, S = { t: 0, ph: 0 };          // drawing context + frame state
const use = (ctx, t) => { g = ctx; S.t = t; S.ph = Math.floor(t * FPS / 4) % 5; };
// progress / pop-in relative to an absolute start time
const P = (t0, d = .4) => clamp((S.t - t0) / d);
const pop = (t0, d = .26) => S.t < t0 ? 0 : back(P(t0, d));
function at(x, y, o, fn) { if (typeof o === 'function') { fn = o; o = {}; }
  const s = o.s === undefined ? 1 : o.s; if (s <= 0.001 || o.a === 0) return;
  g.save(); g.translate(x, y); if (o.r) g.rotate(o.r * Math.PI / 180); g.scale(s, s); if (o.a !== undefined) g.globalAlpha *= clamp(o.a); fn(); g.restore(); }

// ---------- rough strokes ----------
function jitter(pts, id, amp, step = 70) {
  const base = rng(id), b2 = rng(id + ':' + S.ph), res = [];
  for (let i = 0; i < pts.length - 1; i++) {
    const [x0, y0] = pts[i], [x1, y1] = pts[i + 1], L = Math.hypot(x1 - x0, y1 - y0), n = Math.max(1, Math.round(L / step));
    for (let k = i ? 1 : 0; k <= n; k++) { const u = k / n, m = (k === 0 || k === n) ? .55 : 1;
      res.push([lerp(x0, x1, u) + ((base() - .5) * 1.5 + (b2() - .5) * .75) * amp * m, lerp(y0, y1, u) + ((base() - .5) * 1.5 + (b2() - .5) * .75) * amp * m]); }
  } return res; }
function smooth(p, pts, close) {
  if (close) { const n = pts.length, mid = (a, b) => [(a[0] + b[0]) / 2, (a[1] + b[1]) / 2]; let m = mid(pts[n - 1], pts[0]); p.moveTo(...m);
    for (let i = 0; i < n; i++) p.quadraticCurveTo(...pts[i], ...mid(pts[i], pts[(i + 1) % n])); p.closePath(); return; }
  p.moveTo(...pts[0]); if (pts.length === 2) { p.lineTo(...pts[1]); return; }
  for (let i = 1; i < pts.length - 1; i++) { const m = [(pts[i][0] + pts[i + 1][0]) / 2, (pts[i][1] + pts[i + 1][1]) / 2]; p.quadraticCurveTo(...pts[i], ...m); }
  p.lineTo(...pts[pts.length - 1]); }
// open line; k = how much of it has been drawn (0..1)
function line(pts, { id = 'l', w = 6, col = C.ink, k = 1, amp = 5, dash, step } = {}) {
  if (k <= 0) return pts[0]; let q = jitter(pts, id, amp, step);
  if (k < 1) { let L = 0, seg = []; for (let i = 1; i < q.length; i++) { const d = Math.hypot(q[i][0] - q[i - 1][0], q[i][1] - q[i - 1][1]); seg.push(d); L += d; }
    let r = L * k, o = [q[0]]; for (let i = 1; i < q.length; i++) { if (r >= seg[i - 1]) { o.push(q[i]); r -= seg[i - 1]; } else { const u = r / seg[i - 1]; o.push([lerp(q[i - 1][0], q[i][0], u), lerp(q[i - 1][1], q[i][1], u)]); break; } } q = o; }
  if (q.length < 2) return q[0];
  const p = new Path2D(); smooth(p, q); g.save(); g.strokeStyle = col; g.lineWidth = w; g.lineCap = dash ? 'butt' : 'round'; g.lineJoin = 'round'; if (dash) g.setLineDash(dash); g.stroke(p); g.restore(); return q[q.length - 1]; }
function shape(pts, { id = 's', fill, stroke = C.ink, w = 5, amp = 5, shadow = 0, round = false, step } = {}) {
  const q = jitter([...pts, pts[0]], id, amp, step); q.pop(); const mk = (dx, dy) => { const p = new Path2D();
    if (round) smooth(p, q.map(([x, y]) => [x + dx, y + dy]), true); else { q.forEach(([x, y], i) => i ? p.lineTo(x + dx, y + dy) : p.moveTo(x + dx, y + dy)); p.closePath(); } return p; };
  g.save(); g.lineJoin = 'round'; g.lineWidth = w;
  if (shadow) { const p = mk(shadow, shadow); g.fillStyle = C.ink; g.strokeStyle = C.ink; g.fill(p); g.stroke(p); }
  const p = mk(0, 0); if (fill) { g.fillStyle = fill; g.fill(p); } if (stroke) { g.strokeStyle = stroke; g.stroke(p); } g.restore(); }
const rect = (x, y, w, h, o = {}) => shape([[x, y], [x + w, y], [x + w, y + h], [x, y + h]], o);
function circle(x, y, r, o = {}) { const n = 12, pts = []; for (let i = 0; i < n; i++) pts.push([x + Math.cos(i / n * 6.283) * r * 1.03, y + Math.sin(i / n * 6.283) * r * 1.03]); shape(pts, { amp: r * .06, round: true, step: 999, ...o }); }
function arrow(x0, y0, x1, y1, { col = C.red, w = 9, k = 1, id = 'a', head = 34, amp = 7 } = {}) {
  const e = line([[x0, y0], [x1, y1]], { id, w, col, k: clamp(k / .8), amp, step: 60 }); if (k > .75) { const a = Math.atan2(y1 - y0, x1 - x0), h = head * clamp((k - .75) * 4);
    for (const d of [2.5, -2.5]) line([[e[0], e[1]], [e[0] + Math.cos(a + d) * h, e[1] + Math.sin(a + d) * h]], { id: id + d, w, col, amp: 2 }); } }
function cross(x, y, r, o = {}) { const k = o.k === undefined ? 1 : o.k; line([[x - r, y - r], [x + r, y + r]], { col: C.red, w: 9, id: 'x1', ...o, k: clamp(k * 2) }); line([[x + r, y - r], [x - r, y + r]], { col: C.red, w: 9, id: 'x2', ...o, k: clamp(k * 2 - 1) }); }

// ---------- type ----------
function text(str, x, y, size, { font = 'Anton', col = C.ink, align = 'center', a = 1 } = {}) { g.save(); g.globalAlpha *= a; g.font = `${size}px ${font}`; g.textAlign = align; g.textBaseline = 'middle'; g.fillStyle = col; g.fillText(str, x, y); g.restore(); }
const tw = (str, size, font = 'Anton') => { g.save(); g.font = `${size}px ${font}`; const w = g.measureText(str).width; g.restore(); return w; };
// big coloured number with ink outline + block shadow
function hero(str, x, y, size, col, { s = 1, r = -4, a } = {}) { at(x, y, { s, r: r + (S.ph % 2 ? .35 : -.35), a }, () => {
  g.font = `${size}px Anton`; g.textAlign = 'center'; g.textBaseline = 'middle'; g.lineJoin = 'round'; const d = size * .07, black = col === C.ink;
  if (black) { g.fillStyle = 'rgba(26,25,28,.35)'; g.fillText(str, d, d); g.fillStyle = C.ink; g.fillText(str, 0, 0); return; }
  g.strokeStyle = C.ink; g.fillStyle = C.ink; g.lineWidth = size * .1; for (let i = 1; i <= 4; i++) g.strokeText(str, d * i / 4, d * i / 4); g.strokeText(str, 0, 0); g.fillStyle = col; g.fillText(str, 0, 0); }); }
// paper card with a label
function card(str, x, y, size, { s = 1, r = -2, a, fill = C.card, col = C.ink, id, pad = .45 } = {}) { at(x, y, { s, r, a }, () => { const w = tw(str, size) + size * pad * 2, h = size * 1.55;
  rect(-w / 2, -h / 2, w, h, { id: id || 'c' + str, fill, shadow: Math.max(6, size * .13), amp: 6, step: 160 }); text(str, 0, size * .03, size, { col }); }); }

// ---------- objects ----------
function stick(x, y, h, { pose = 'idle', face = 'smile', id = 'p', s = 1, w = 6, flip = false, walk = 0, col = C.ink, a, headFill } = {}) { at(x, y, { s, a }, () => { if (flip) g.scale(-1, 1);
  const hr = h * .125, neck = -h + hr * 2, hip = -h * .38, sh = neck + h * .1, L = (p, i) => line(p, { id: id + i, w, col, amp: 4, step: 50 }), sw = Math.sin(walk * 9) * h * .13;
  circle(0, -h + hr, hr, { id: id + 'h', w, stroke: col, fill: headFill });
  const fy = -h + hr; if (face === 'smile') line([[-hr * .45, fy + hr * .2], [0, fy + hr * .5], [hr * .45, fy + hr * .2]], { id: id + 'm', w: w * .7, amp: 1, col });
  if (face === 'none') line([[-hr * .32, fy + hr * .4], [hr * .32, fy + hr * .4]], { id: id + 'm', w: w * .7, amp: 1, col });
  if (face === 'sad') line([[-hr * .45, fy + hr * .55], [0, fy + hr * .25], [hr * .45, fy + hr * .55]], { id: id + 'm', w: w * .7, amp: 1, col });
  if (face === 'shock') circle(0, fy + hr * .4, hr * .22, { id: id + 'm', w: w * .6, stroke: col, fill: col });
  if (face) for (const d of [-1, 1]) { g.fillStyle = col; g.beginPath(); g.arc(d * hr * .35, fy - hr * .15, w * .55, 0, 7); g.fill(); }
  L([[0, neck], [0, hip]], 'b'); L([[0, hip], [-h * .13 + sw, 0]], 'l1'); L([[0, hip], [h * .13 - sw, 0]], 'l2');
  const arms = { idle: [[-.17, .22], [.17, .22]], point: [[-.17, .22], [.33, .0]], up: [[-.24, -.24], [.24, -.24]], hold: [[.26, .06], [.3, .02]], shrug: [[-.26, .0], [.26, .0]], one: [[-.17, .22], [.2, -.26]], down: [[-.17, .22], [.24, .3]] }[pose];
  if (pose === 'head') { L([[0, sh], [-h * .2, sh - h * .06], [-hr * .95, fy]], 'a1'); L([[0, sh], [h * .2, sh - h * .06], [hr * .95, fy]], 'a2'); }
  else if (arms) arms.forEach(([dx, dy], i) => { const ex = i ? 1 : -1, bend = pose === 'shrug' ? .08 : 0; L([[0, sh], [dx * h * .55, sh + dy * h * .5 + (pose === 'shrug' ? h * .07 : 0)], [dx * h, sh + dy * h]], 'a' + i); });
}); }
function coin(x, y, r = 34, { s = 1, label = '$', a } = {}) { at(x, y, { s, a }, () => { circle(0, 0, r, { id: 'coin', fill: C.gold, w: 5 }); text(label, 0, 2, r * 1.05); }); }
function bill(x, y, w = 150, { s = 1, r = 0, a, label = '$100', id = 'bill' } = {}) { at(x, y, { s, r, a }, () => { const h = w * .5; rect(-w / 2, -h / 2, w, h, { id, fill: C.lgreen, w: 5, shadow: 6, amp: 4, step: 200 }); text(label, 0, 2, h * .56); }); }
function paper(x, y, { s = 1, r = -3, a, head = 'XYZ', price, w = 150, col = C.ink } = {}) { at(x, y, { s, r, a }, () => { const h = w * 1.28; rect(-w / 2, -h / 2, w, h, { id: 'pp', fill: C.card, shadow: 8, amp: 5, step: 200 }); text(head, 0, -h * .3, w * .27);
  if (price) text(price, 0, h * .02, w * .36, { col }); for (let i = 0; i < (price ? 1 : 3); i++) line([[-w * .32, h * (price ? .33 : .02 + i * .15)], [w * .32, h * (price ? .33 : .02 + i * .15)]], { id: 'pl' + i, w: 3, amp: 2, col: C.grey }); }); }
function lock(x, y, size, { s = 1, open = 0, r = 0, fill = C.gold } = {}) { at(x, y, { s, r }, () => { const b = size; g.save(); g.translate(0, -open * b * .28);
  const p = []; for (let i = 0; i <= 8; i++) { const an = Math.PI + i / 8 * Math.PI; p.push([Math.cos(an) * b * .3, -b * .42 + Math.sin(an) * b * .34]); } if (true) line([[-b * .3, -b * .1], ...p, [b * .3, open > .05 ? -b * .3 : -b * .1]], { id: 'shk', w: size * .13, amp: 2 }); g.restore();
  rect(-b * .46, -b * .22, b * .92, b * .74, { id: 'lk', fill, w: 6, shadow: size * .07, amp: 5, step: 200 }); circle(0, b * .08, b * .09, { id: 'kh', fill: C.ink }); line([[0, b * .1], [0, b * .28]], { w: b * .08, amp: 1, id: 'kh2' }); }); }
function calendar(x, y, w, label, { s = 1, r = -3, flip = 1, col = C.ink, a } = {}) { at(x, y, { s, r, a }, () => { const h = w * 1.05; rect(-w / 2, -h / 2, w, h, { id: 'cal', fill: C.card, shadow: 9, amp: 5, step: 200 }); rect(-w / 2, -h / 2, w, h * .26, { id: 'cal2', fill: C.red, amp: 4, step: 200 });
  for (const d of [-.25, .25]) line([[d * w, -h * .58], [d * w, -h * .42]], { id: 'cr' + d, w: 8, amp: 1 }); g.save(); g.translate(0, h * .13); g.scale(1, Math.max(.05, flip)); text(label, 0, 2, w * (label.length > 3 ? .3 : .4), { col }); g.restore(); }); }
function ticket(x, y, w, { s = 1, r = -4, price = '$100', fill = C.gold, a, top = 'ADMIT ONE', col = C.ink } = {}) { at(x, y, { s, r, a }, () => { const h = w * .48; rect(-w / 2, -h / 2, w, h, { id: 'tk', fill, shadow: 10, amp: 5, step: 160 });
  line([[w * .24, -h * .46], [w * .24, h * .46]], { id: 'td', w: 4, dash: [12, 9], amp: 2 }); text(top, -w * .13, -h * .31, h * .17, { font: 'CourierP' }); text(price, -w * .13, h * .14, h * .5, { col }); g.save(); g.translate(w * .37, 0); g.rotate(-Math.PI / 2); text('XYZ', 0, 0, h * .24); g.restore(); }); }
function clock(x, y, r, hours, { s = 1, fill = C.card } = {}) { at(x, y, { s }, () => { circle(0, 0, r, { id: 'ck', fill, w: 7 }); for (let i = 0; i < 12; i++) { const a = i / 12 * 6.283; line([[Math.cos(a) * r * .8, Math.sin(a) * r * .8], [Math.cos(a) * r * .9, Math.sin(a) * r * .9]], { id: 'ct' + i, w: 4, amp: 1 }); }
  const ha = hours / 12 * 6.283 - 1.571, ma = (hours % 1) * 6.283 - 1.571; line([[0, 0], [Math.cos(ha) * r * .48, Math.sin(ha) * r * .48]], { id: 'hh', w: 10, amp: 2 }); line([[0, 0], [Math.cos(ma) * r * .72, Math.sin(ma) * r * .72]], { id: 'mh', w: 6, amp: 2, col: C.red }); }); }
function phone(x, y, w, { s = 1, r = 0 } = {}, inner) { at(x, y, { s, r }, () => { const h = w * 1.75; rect(-w / 2, -h / 2, w, h, { id: 'ph', fill: C.ink, shadow: 12, amp: 5, step: 260 }); rect(-w * .44, -h * .455, w * .88, h * .91, { id: 'ph2', fill: C.white, w: 3, amp: 3, step: 300 }); inner && inner(w, h); }); }
function moon(x, y, r, { s = 1 } = {}) { at(x, y, { s }, () => { const p = []; for (let i = 0; i <= 10; i++) { const a = -1.9 + i / 10 * 3.8 + Math.PI; p.push([Math.cos(a) * r, Math.sin(a) * r]); } for (let i = 10; i >= 0; i--) { const a = -1.35 + i / 10 * 2.7 + Math.PI; p.push([Math.cos(a) * r * .86 + r * .42, Math.sin(a) * r * .97]); } shape(p, { id: 'mn', fill: C.gold, amp: 3, step: 999 }); }); }
function bed(x, y, w, { s = 1, t = 0 } = {}) { at(x, y, { s }, () => { const h = w * .3; line([[-w / 2, -h * 1.5], [-w / 2, h * .5]], { id: 'b1', w: 9 }); line([[w / 2, -h * .8], [w / 2, h * .5]], { id: 'b2', w: 9 }); rect(-w / 2, -h * .35, w, h * .45, { id: 'b3', fill: C.card }); rect(-w * .45, -h * .75, w * .22, h * .42, { id: 'b4', fill: C.white }); circle(-w * .3, -h * .85, w * .07, { id: 'b5', fill: C.white });
  const b = Math.sin(S.t * 2.4) * 5; shape([[-w * .22, -h * .35], [-w * .18, -h * .85 - b], [w * .1, -h * .95 - b], [w * .46, -h * .7], [w * .48, -h * .35]], { id: 'b6', fill: C.cyan, round: false, amp: 5 });
  for (let i = 0; i < 3; i++) { const k = ((S.t * .5 + i / 3) % 1); text('Z', -w * .2 + k * 70, -h * 1.3 - k * 120, 34 + k * 26, { a: Math.sin(k * Math.PI) }); } }); }
function news(x, y, w, { s = 1, r = -5, head = 'XYZ' } = {}) { at(x, y, { s, r }, () => { const h = w * .78; rect(-w / 2, -h / 2, w, h, { id: 'nw', fill: C.card, shadow: 11, amp: 6, step: 200 }); text(head, 0, -h * .33, h * .2); line([[-w * .42, -h * .19], [w * .42, -h * .19]], { id: 'n0', w: 5, amp: 2 });
  rect(-w * .42, -h * .1, w * .38, h * .5, { id: 'nb', fill: C.lred, w: 4, amp: 3 }); line([[-w * .38, -h * .02], [-w * .3, h * .08], [-w * .22, h * .04], [-w * .08, h * .34]], { id: 'nc', w: 6, col: C.red, amp: 2 }); for (let i = 0; i < 5; i++) line([[w * .03, -h * .05 + i * h * .1], [w * (.42 - (i === 4 ? .15 : 0)), -h * .05 + i * h * .1]], { id: 'nl' + i, w: 4, amp: 2, col: C.grey }); }); }
function magnifier(x, y, r, { s = 1, label } = {}) { at(x, y, { s }, () => { line([[r * .72, r * .72], [r * 1.6, r * 1.6]], { id: 'mg', w: 22, amp: 2 }); g.save(); g.globalAlpha *= .08; circle(0, 0, r, { id: 'mg2', fill: C.cyan, stroke: null }); g.restore(); circle(0, 0, r, { id: 'mg2', w: 11, fill: label ? '#fff' : undefined }); if (label) text(label, 0, 4, r * .56, { col: C.red }); }); }

// ---------- page furniture ----------
let paperCv, logoCv;
async function init() {
  const c = createCanvas(W, H), x = c.getContext('2d'), im = x.createImageData(W, H), r = rng(7), d = im.data;
  for (let j = 0, i = 0; j < H; j++) for (let k = 0; k < W; k++, i += 4) { const dx = (k - W / 2) / (W / 2), dy = (j - H * .47) / (H / 2), m = Math.sqrt(dx * dx * .95 + dy * dy * .55), q = clamp(1 - m), v = Math.pow(clamp((m - .35) / 1.0), 1.6), n = (r() - .5) * 15;
    d[i] = 223 + q * 8 - v * 31 + n; d[i + 1] = 218 + q * 4 - v * 31 + n; d[i + 2] = 206 + q * 3 - v * 31 + n; d[i + 3] = 255; }
  x.putImageData(im, 0, 0); x.strokeStyle = 'rgba(110,100,80,.16)'; x.lineWidth = 2; for (let k = 1; k < W; k += 45) { x.beginPath(); x.moveTo(k, 0); x.lineTo(k, H); x.stroke(); } for (let k = 1; k < H; k += 45) { x.beginPath(); x.moveTo(0, k); x.lineTo(W, k); x.stroke(); }
  paperCv = c;
  // the site logo has a white X for dark pages; recolour it navy like the channel does
  const im2 = await loadImage(A('xtrades-logo.png')); const l = createCanvas(im2.width, im2.height), lx = l.getContext('2d'); lx.drawImage(im2, 0, 0); const ld = lx.getImageData(0, 0, l.width, l.height);
  for (let i = 0; i < ld.data.length; i += 4) { const a = ld.data; if (Math.min(a[i], a[i + 1], a[i + 2]) > 150 && Math.max(a[i], a[i + 1], a[i + 2]) - Math.min(a[i], a[i + 1], a[i + 2]) < 40) { a[i] = 26; a[i + 1] = 27; a[i + 2] = 51; } } lx.putImageData(ld, 0, 0); logoCv = l; }
const bg = () => g.drawImage(paperCv, 0, 0);
const logo = (x, y, w, s = 1) => at(x, y, { s }, () => { const h = w * logoCv.height / logoCv.width; g.imageSmoothingQuality = 'high'; g.drawImage(logoCv, -w / 2, -h / 2, w, h); });
function chrome(left, step, stepT) { // countdown timer, corner logo, step label
  circle(160, 300, 76, { id: 'tm', fill: '#f3eee2', w: 6, amp: 6 }); shape([[141, 190], [178, 194], [176, 213], [143, 213]], { id: 'tb', fill: C.ink, amp: 3, round: false }); text('0:' + String(Math.max(0, Math.ceil(left))).padStart(2, '0'), 160, 302, 45, { font: 'JBMono' }); logo(960, 205, 118);
  if (step) { const n = Math.floor(clamp((S.t - stepT) / .55) * step.length); text(step.slice(0, n), 268, 287, 30, { font: 'CourierP', align: 'left' }); line([[268, 312], [468, 312]], { w: 2.5, dash: [8, 6], amp: 0, k: P(stepT, .4) }); } }
function endcard(T) { // T = {logo, server, link}
  logo(540, 640, 430, pop(T.logo, .35)); const b = 1 + .012 * Math.sin((S.t - T.server) * 5);
  card('FREE XTRADES SERVER', 540, 1000, 104, { s: pop(T.server, .3) * b, r: -1.5, id: 'fx' }); hero('LINK IN DESCRIPTION', 505, 1180, 68, C.red, { s: pop(T.link, .26), r: 0 });
  const y = Math.max(0, Math.sin((S.t - T.link) * 6)) * 14; arrow(800, 1145 + y, 800, 1232 + y, { k: P(T.link + .12, .3), id: 'ea', w: 8, head: 26 }); text('NOT FINANCIAL ADVICE', 540, 1365, 21, { font: 'CourierP', col: '#5c584f', a: P(T.server + .3, .3) }); }

module.exports = { W, H, FPS, C, S, clamp, lerp, ease, out, back, rng, use, P, pop, at, line, shape, rect, circle, arrow, cross, text, tw, hero, card, stick, coin, bill, paper, lock, calendar, ticket, clock, phone, moon, bed, news, magnifier, init, bg, logo, chrome, endcard, createCanvas, ctx: () => g };
