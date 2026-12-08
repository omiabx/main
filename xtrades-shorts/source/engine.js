// Notebook-style motion graphics engine for Xtrades beginner Shorts.
// Pure canvas 2D, deterministic: renderFrame(t) draws exactly the frame at time t.
'use strict';
const W = 1080, H = 1920, FPS = 30;
const C = {
  ink: '#161616', paper: '#E7E2D3', green: '#1E9E55', red: '#DE3A2E', blue: '#2F6BD6',
  tan: '#C89A5A', white: '#F8F6EF', greenTint: 'rgba(70,170,100,0.20)', redTint: 'rgba(225,80,60,0.18)',
  blueTint: 'rgba(60,110,210,0.14)', gold: '#D9A63A', grey: '#8B877C'
};
const F = { num: 'Anton', mark: 'PermanentMarker', mono: 'CourierPrimeBold', block: 'ArchivoBlack' };

let cv, ctx, sceneCv, sctx, paperCv, grainCvs = [];
let LOGO = null;

// ---------- math / easing ----------
const clamp = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x));
const lerp = (a, b, p) => a + (b - a) * p;
const prog = (t, t0, d) => clamp((t - t0) / d);
const ease = {
  outCubic: p => 1 - Math.pow(1 - p, 3),
  inOutCubic: p => p < .5 ? 4 * p * p * p : 1 - Math.pow(-2 * p + 2, 3) / 2,
  outBack: p => { const c1 = 1.9, c3 = c1 + 1; return 1 + c3 * Math.pow(p - 1, 3) + c1 * Math.pow(p - 1, 2); },
  outElastic: p => p === 0 ? 0 : p === 1 ? 1 : Math.pow(2, -10 * p) * Math.sin((p * 10 - .75) * (2 * Math.PI / 3)) + 1,
};
function mulberry(a) { return function () { a |= 0; a = a + 0x6D2B79F5 | 0; let t = Math.imul(a ^ a >>> 15, 1 | a); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; }; }
function hashStr(s) { let h = 2166136261; for (let i = 0; i < s.length; i++) { h ^= s.charCodeAt(i); h = Math.imul(h, 16777619); } return h >>> 0; }
// gentle drift so nothing sits frozen
function drift(seed, t, amp = 5) {
  const r = mulberry(seed)(); const r2 = mulberry(seed + 7)();
  return {
    x: Math.sin(t * (0.55 + r * 0.4) + r * 6.28) * amp,
    y: Math.cos(t * (0.45 + r2 * 0.4) + r2 * 6.28) * amp,
    r: Math.sin(t * (0.35 + r * 0.3) + r2 * 3) * 0.008,
  };
}

// ---------- SFX event registry (collected once per video) ----------
let EVENTS = [];
function sfx(type, time, gain = 1) { EVENTS.push({ type, time: +time.toFixed(3), gain }); }

// ---------- setup ----------
async function initEngine(logoUrl) {
  cv = document.getElementById('c'); cv.width = W; cv.height = H; ctx = cv.getContext('2d');
  sceneCv = document.createElement('canvas'); sceneCv.width = W; sceneCv.height = H; sctx = sceneCv.getContext('2d');
  const fontDefs = [[F.num, 'assets/Anton-Regular.ttf'], [F.mark, 'assets/PermanentMarker-Regular.ttf'], [F.mono, 'assets/CourierPrime-Bold.ttf'], [F.block, 'assets/ArchivoBlack-Regular.ttf']];
  for (const [n, u] of fontDefs) { const ff = new FontFace(n, `url(${u})`); await ff.load(); document.fonts.add(ff); }
  LOGO = await new Promise(res => { const i = new Image(); i.onload = () => res(i); i.src = logoUrl; });
  buildPaper(); buildGrain();
}
function buildPaper() {
  paperCv = document.createElement('canvas'); paperCv.width = W; paperCv.height = H; const p = paperCv.getContext('2d');
  p.fillStyle = C.paper; p.fillRect(0, 0, W, H);
  // low-frequency mottling
  const rnd = mulberry(42);
  for (let i = 0; i < 90; i++) {
    const x = rnd() * W, y = rnd() * H, r = 120 + rnd() * 380;
    const g = p.createRadialGradient(x, y, 0, x, y, r);
    const dark = rnd() < 0.5;
    g.addColorStop(0, dark ? 'rgba(120,100,60,0.012)' : 'rgba(255,255,245,0.03)'); g.addColorStop(1, 'rgba(0,0,0,0)');
    p.fillStyle = g; p.fillRect(x - r, y - r, 2 * r, 2 * r);
  }
  // grid (40px like the reference)
  p.lineWidth = 2; p.strokeStyle = 'rgba(60,55,40,0.075)';
  for (let x = 20; x < W; x += 40) { p.beginPath(); p.moveTo(x, 0); p.lineTo(x, H); p.stroke(); }
  for (let y = 0; y < H; y += 40) { p.beginPath(); p.moveTo(0, y); p.lineTo(W, y); p.stroke(); }
  // vignette
  const v = p.createRadialGradient(W / 2, H * 0.45, H * 0.25, W / 2, H * 0.5, H * 0.78);
  v.addColorStop(0, 'rgba(0,0,0,0)'); v.addColorStop(1, 'rgba(40,30,10,0.16)');
  p.fillStyle = v; p.fillRect(0, 0, W, H);
}
function buildGrain() {
  for (let k = 0; k < 4; k++) {
    const g = document.createElement('canvas'); g.width = 540; g.height = 960; const gc = g.getContext('2d');
    const im = gc.createImageData(540, 960); const rnd = mulberry(100 + k);
    for (let i = 0; i < im.data.length; i += 4) { const v = rnd() * 255; im.data[i] = im.data[i + 1] = im.data[i + 2] = v; im.data[i + 3] = 26; }
    gc.putImageData(im, 0, 0); grainCvs.push(g);
  }
}

// ---------- primitive drawing (all on `sctx` via X) ----------
let X; // current drawing context (scene canvas)
function wobblePts(pts, seed, amp = 1.6, step = 26) {
  const rnd = mulberry(seed); const out = [];
  for (let i = 0; i < pts.length - 1; i++) {
    const [x1, y1] = pts[i], [x2, y2] = pts[i + 1]; const L = Math.hypot(x2 - x1, y2 - y1); const n = Math.max(1, Math.round(L / step));
    const nx = -(y2 - y1) / (L || 1), ny = (x2 - x1) / (L || 1);
    for (let k = 0; k < n; k++) { const f = k / n; const o = (i === 0 && k === 0) ? 0 : (rnd() - .5) * 2 * amp; out.push([x1 + (x2 - x1) * f + nx * o, y1 + (y2 - y1) * f + ny * o]); }
  }
  out.push(pts[pts.length - 1]); return out;
}
function polyLen(p) { let L = 0; for (let i = 1; i < p.length; i++) L += Math.hypot(p[i][0] - p[i - 1][0], p[i][1] - p[i - 1][1]); return L; }
function partial(p, f) {
  if (f >= 1) return p; const tot = polyLen(p) * f; const out = [p[0]]; let acc = 0;
  for (let i = 1; i < p.length; i++) {
    const s = Math.hypot(p[i][0] - p[i - 1][0], p[i][1] - p[i - 1][1]);
    if (acc + s >= tot) { const r = (tot - acc) / (s || 1); out.push([lerp(p[i - 1][0], p[i][0], r), lerp(p[i - 1][1], p[i][1], r)]); return out; }
    acc += s; out.push(p[i]);
  }
  return out;
}
function mline(pts, o = {}) {
  const { w = 12, color = C.ink, prog: pr = 1, seed = 1, wob = 1.4, dash = null, cap = 'round' } = o;
  if (pr <= 0) return null; let p = wob > 0 ? wobblePts(pts, seed, wob) : pts; p = partial(p, pr);
  X.save(); X.lineWidth = w; X.strokeStyle = color; X.lineCap = cap; X.lineJoin = 'round'; if (dash) X.setLineDash(dash);
  X.beginPath(); X.moveTo(p[0][0], p[0][1]); for (let i = 1; i < p.length; i++) X.lineTo(p[i][0], p[i][1]); X.stroke(); X.restore();
  return p[p.length - 1];
}
function arrowHead(x, y, ang, size, color, w) {
  mline([[x - Math.cos(ang - 0.5) * size, y - Math.sin(ang - 0.5) * size], [x, y], [x - Math.cos(ang + 0.5) * size, y - Math.sin(ang + 0.5) * size]], { w, color, wob: 0 });
}
function arrow(pts, o = {}) {
  const { color = C.ink, w = 12, prog: pr = 1, head = 40 } = o;
  const end = mline(pts, { ...o, w, color, prog: pr });
  if (end && pr >= 0.98) { const a = pts[pts.length - 2], b = pts[pts.length - 1]; arrowHead(b[0], b[1], Math.atan2(b[1] - a[1], b[0] - a[0]), head, color, w); }
}
function circ(x, y, r, o = {}) {
  const { w = 10, color = C.ink, fill = null, prog: pr = 1, seed = 3 } = o;
  const pts = []; const rnd = mulberry(seed); const n = 48;
  for (let i = 0; i <= n; i++) { const a = -Math.PI / 2 + i / n * Math.PI * 2; const rr = r + (rnd() - .5) * 2.2; pts.push([x + Math.cos(a) * rr, y + Math.sin(a) * rr]); }
  if (fill && pr >= 1) { X.save(); X.fillStyle = fill; X.beginPath(); X.arc(x, y, r, 0, Math.PI * 2); X.fill(); X.restore(); }
  mline(pts, { w, color, prog: pr, wob: 0 });
}
function rrect(x, y, w, h, r) { X.beginPath(); X.moveTo(x + r, y); X.arcTo(x + w, y, x + w, y + h, r); X.arcTo(x + w, y + h, x, y + h, r); X.arcTo(x, y + h, x, y, r); X.arcTo(x, y, x + w, y, r); X.closePath(); }
function box(x, y, w, h, o = {}) {
  const { fill = null, stroke = C.ink, lw = 9, shadow = 0, r = 4 } = o;
  if (shadow) { X.save(); X.fillStyle = 'rgba(22,22,22,0.92)'; rrect(x + shadow, y + shadow, w, h, r); X.fill(); X.restore(); }
  if (fill) { X.save(); X.fillStyle = fill; rrect(x, y, w, h, r); X.fill(); X.restore(); }
  if (stroke) { X.save(); X.lineWidth = lw; X.strokeStyle = stroke; X.lineJoin = 'round'; rrect(x, y, w, h, r); X.stroke(); X.restore(); }
}
function text(str, x, y, o = {}) {
  const { font = F.num, size = 80, color = C.ink, align = 'center', base = 'middle', stroke = null, sw = 0, spacing = 0, shadow = 0, shadowColor = 'rgba(22,22,22,0.9)' } = o;
  X.save(); X.font = `${size}px ${font}`; X.textAlign = align; X.textBaseline = base;
  if (spacing) X.letterSpacing = spacing + 'px';
  if (shadow) { X.fillStyle = shadowColor; X.fillText(str, x + shadow, y + shadow); }
  if (stroke) { X.lineWidth = sw; X.strokeStyle = stroke; X.lineJoin = 'round'; X.strokeText(str, x, y); }
  X.fillStyle = color; X.fillText(str, x, y); X.restore();
}
function measure(str, font, size, spacing = 0) { X.save(); X.font = `${size}px ${font}`; if (spacing) X.letterSpacing = spacing + 'px'; const m = X.measureText(str).width; X.restore(); return m; }
// colored marker tag like CALL / PUT in the reference
function tag(str, x, y, o = {}) {
  const { bg = C.green, fg = C.white, size = 78, font = F.mark, padX = 40, padY = 26, rot = -0.03, shadow = 9, lw = 7 } = o;
  const tw = measure(str, font, size); const w = tw + padX * 2, h = size + padY * 2;
  X.save(); X.translate(x, y); X.rotate(rot);
  box(-w / 2, -h / 2, w, h, { fill: bg, lw, shadow, r: 3 });
  text(str, 0, 4, { font, size, color: fg });
  X.restore(); return { w, h };
}
// white price tag with hole, like "$100 o"
function priceTag(str, x, y, o = {}) {
  const { size = 96, color = C.ink, rot = -0.06, font = F.num, shadow = 10 } = o;
  const tw = measure(str, font, size); const w = tw + 130, h = size * 1.35;
  X.save(); X.translate(x, y); X.rotate(rot);
  box(-w / 2, -h / 2, w, h, { fill: C.white, lw: 8, shadow, r: h * 0.32 });
  text(str, -28, 4, { font, size, color });
  circ(w / 2 - 44, 0, 10, { w: 6, seed: 9 });
  X.restore(); return { w, h };
}
// tan hatched crate with a white label strip (reference "STOCK" box)
function crate(x, y, w, h, label, o = {}) {
  const { hatch = C.tan, size = 52, labelColor = C.ink } = o;
  X.save(); X.translate(x, y);
  X.save(); rrect(-w / 2, -h / 2, w, h, 3); X.clip(); X.fillStyle = '#E9DCC4'; X.fillRect(-w / 2, -h / 2, w, h);
  X.strokeStyle = hatch; X.lineWidth = 7; for (let k = -h; k < w + h; k += 30) { X.beginPath(); X.moveTo(-w / 2 + k, -h / 2); X.lineTo(-w / 2 + k - h, h / 2); X.stroke(); }
  X.restore();
  box(-w / 2, -h / 2, w, h, { lw: 9 });
  if (label) { const lw = measure(label, F.block, size) + 50; box(-lw / 2, -size * 0.75, lw, size * 1.5, { fill: C.white, lw: 6 }); text(label, 0, 3, { font: F.block, size, color: labelColor }); }
  X.restore();
}
function stick(x, y, s = 1, o = {}) {
  const { color = C.ink, pose = 'stand', prog: pr = 1, w = 11 } = o;
  X.save(); X.translate(x, y); X.scale(s, s);
  const segs = [];
  const head = () => circ(0, -150, 46, { w: w / s * s, color, seed: 21 });
  // body points relative to hip at (0,0)
  segs.push([[0, -104], [0, 20]]);
  if (pose === 'happy') { segs.push([[0, -70], [-62, -130]]); segs.push([[0, -70], [62, -130]]); }
  else if (pose === 'sad') { segs.push([[0, -70], [-40, 0]]); segs.push([[0, -70], [40, 0]]); }
  else if (pose === 'point') { segs.push([[0, -70], [-60, -20]]); segs.push([[0, -70], [85, -80]]); }
  else if (pose === 'hold') { segs.push([[0, -70], [-55, -60], [-30, -40]]); segs.push([[0, -70], [70, -55]]); }
  else { segs.push([[0, -70], [-60, -25]]); segs.push([[0, -70], [60, -25]]); }
  segs.push([[0, 20], [-48, 125]]); segs.push([[0, 20], [48, 125]]);
  const n = segs.length + 1; const each = 1 / n;
  if (pr > 0) head();
  segs.forEach((sg, i) => mline(sg, { w, color, prog: clamp((pr - each * (i + 1)) / each), seed: 30 + i, wob: 0.8 }));
  if (pose === 'sad' && pr >= 1) { mline([[-16, -128], [0, -138], [16, -128]], { w: 6, color, wob: 0 }); }
  if (pose === 'happy' && pr >= 1) { mline([[-16, -140], [0, -128], [16, -140]], { w: 6, color, wob: 0 }); }
  X.restore();
}
function padlock(x, y, s = 1, o = {}) {
  const { color = C.green, open = 0 } = o;
  X.save(); X.translate(x, y); X.scale(s, s);
  X.save(); X.translate(0, -open * 30); X.lineWidth = 12; X.strokeStyle = C.ink; X.beginPath(); X.arc(0, -40, 52, Math.PI, 0); X.lineTo(52, 0); X.moveTo(-52, -40); X.lineTo(-52, 0); X.stroke(); X.restore();
  box(-80, -10, 160, 130, { fill: color, lw: 9, r: 8 });
  X.fillStyle = C.ink; X.beginPath(); X.arc(0, 40, 14, 0, Math.PI * 2); X.fill(); X.fillRect(-5, 40, 10, 38);
  X.restore();
}
function coin(x, y, r = 45, o = {}) {
  const { color = C.gold, label = '$' } = o;
  X.save(); X.fillStyle = 'rgba(22,22,22,0.9)'; X.beginPath(); X.ellipse(x + 6, y + 6, r, r, 0, 0, 7); X.fill();
  X.fillStyle = color; X.beginPath(); X.ellipse(x, y, r, r, 0, 0, 7); X.fill(); X.restore();
  circ(x, y, r, { w: 7, seed: 77 }); circ(x, y, r * 0.72, { w: 3, seed: 78, color: 'rgba(22,22,22,0.5)' });
  text(label, x, y + 3, { font: F.num, size: r * 1.05, color: C.ink });
}
function building(x, y, w, h, o = {}) {
  const { color = C.blue, label = null, fill = 'rgba(47,107,214,0.12)' } = o;
  X.save(); X.translate(x, y);
  box(-w / 2, -h, w, h, { fill, stroke: color, lw: 9 });
  X.strokeStyle = color; X.lineWidth = 6;
  for (let r = 0; r < Math.floor((h - 40) / 60); r++) for (let c = 0; c < Math.floor((w - 30) / 55); c++) { X.strokeRect(-w / 2 + 25 + c * 55, -h + 25 + r * 60, 28, 32); }
  if (label) text(label, 0, 46, { font: F.mono, size: 34, color });
  X.restore();
}
function bank(x, y, s = 1, o = {}) {
  const { color = C.blue, label = null } = o;
  X.save(); X.translate(x, y); X.scale(s, s);
  mline([[-120, -150], [0, -220], [120, -150], [-120, -150]], { w: 9, color, wob: 0.6, seed: 5 });
  for (let i = 0; i < 4; i++) mline([[-84 + i * 56, -130], [-84 + i * 56, -20]], { w: 9, color, wob: 0.5, seed: 6 + i });
  mline([[-135, 0], [135, 0]], { w: 10, color, wob: 0.5, seed: 12 });
  mline([[-120, -12], [120, -12]], { w: 6, color, wob: 0.5, seed: 13 });
  X.restore();
  if (label) text(label, x, y + 46 * s, { font: F.mono, size: 34, color });
}
function calendar(x, y, o = {}) {
  const { month = 'MAY', day = '6', year = '2010', s = 1, rot = -0.04 } = o;
  X.save(); X.translate(x, y); X.rotate(rot); X.scale(s, s);
  box(-120, -130, 240, 270, { fill: C.white, lw: 8, shadow: 10, r: 10 });
  X.save(); rrect(-120, -130, 240, 70, 10); X.clip(); X.fillStyle = C.red; X.fillRect(-120, -130, 240, 70); X.restore();
  box(-120, -130, 240, 270, { lw: 8, r: 10 });
  mline([[-120, -60], [120, -60]], { w: 8, wob: 0 });
  text(month, 0, -94, { font: F.block, size: 40, color: C.white });
  text(day, 0, 22, { font: F.num, size: 120 });
  text(year, 0, 102, { font: F.mono, size: 36 });
  for (const rx of [-60, 60]) { X.fillStyle = C.ink; X.fillRect(rx - 6, -150, 12, 40); }
  X.restore();
}
function stopwatch(x, y, label, s = 1) {
  X.save(); X.translate(x, y); X.scale(s, s);
  box(-22, -118, 44, 26, { fill: C.ink, lw: 0, stroke: null, r: 4 });
  X.fillStyle = C.ink; X.fillRect(-10, -100, 20, 14);
  X.fillStyle = '#F2EFE6'; X.beginPath(); X.ellipse(0, 0, 88, 98, 0, 0, 7); X.fill();
  X.lineWidth = 9; X.strokeStyle = C.ink; X.beginPath(); X.ellipse(0, 0, 88, 98, 0, 0, 7); X.stroke();
  text(label, 0, 4, { font: F.mono, size: 60, color: C.ink });
  X.restore();
}
function pizza(x, y, r, cuts, o = {}) {
  const { pr = 1, spread = 0 } = o;
  for (let i = 0; i < Math.max(1, cuts); i++) {
    const a0 = (i / Math.max(1, cuts)) * Math.PI * 2 - Math.PI / 2, a1 = ((i + 1) / Math.max(1, cuts)) * Math.PI * 2 - Math.PI / 2;
    const am = (a0 + a1) / 2; const dx = Math.cos(am) * spread, dy = Math.sin(am) * spread;
    X.save(); X.translate(x + dx, y + dy);
    X.fillStyle = '#E8B04B'; X.beginPath(); X.moveTo(0, 0); X.arc(0, 0, r, a0, a1); X.closePath(); X.fill();
    X.fillStyle = '#D9533F'; const rnd = mulberry(i + 5);
    for (let k = 0; k < 2; k++) { const aa = lerp(a0, a1, 0.25 + rnd() * 0.5), rr = r * (0.35 + rnd() * 0.45); X.beginPath(); X.arc(Math.cos(aa) * rr, Math.sin(aa) * rr, r * 0.09, 0, 7); X.fill(); }
    X.lineWidth = 9; X.strokeStyle = C.ink; X.lineJoin = 'round'; X.beginPath(); if (cuts > 1) X.moveTo(0, 0); X.arc(0, 0, r, a0, a1); if (cuts > 1) X.closePath(); X.stroke();
    X.restore();
  }
}
function basket(x, y, w, h, o = {}) {
  const { color = C.tan } = o;
  X.save(); X.translate(x, y);
  X.beginPath(); X.moveTo(-w / 2, -h / 2); X.lineTo(w / 2, -h / 2); X.lineTo(w / 2 - 40, h / 2); X.lineTo(-w / 2 + 40, h / 2); X.closePath();
  X.save(); X.clip(); X.fillStyle = '#EAD9B8'; X.fillRect(-w / 2, -h / 2, w, h); X.strokeStyle = color; X.lineWidth = 6;
  for (let k = -h / 2 + 22; k < h / 2; k += 34) { X.beginPath(); X.moveTo(-w / 2, k); X.lineTo(w / 2, k); X.stroke(); }
  for (let k = -w / 2 + 30; k < w / 2; k += 46) { X.beginPath(); X.moveTo(k, -h / 2); X.lineTo(k * 0.92, h / 2); X.stroke(); }
  X.restore();
  X.lineWidth = 10; X.strokeStyle = C.ink; X.lineJoin = 'round'; X.beginPath(); X.moveTo(-w / 2, -h / 2); X.lineTo(w / 2, -h / 2); X.lineTo(w / 2 - 40, h / 2); X.lineTo(-w / 2 + 40, h / 2); X.closePath(); X.stroke();
  X.restore();
}
function check(x, y, s = 1, color = C.green, pr = 1) { mline([[x - 40 * s, y], [x - 10 * s, y + 32 * s], [x + 48 * s, y - 40 * s]], { w: 14 * s, color, prog: pr, wob: 0.6 }); }
function cross(x, y, s = 1, color = C.red, pr = 1) { mline([[x - 40 * s, y - 40 * s], [x + 40 * s, y + 40 * s]], { w: 14 * s, color, prog: clamp(pr * 2), wob: 0.6, seed: 2 }); mline([[x + 40 * s, y - 40 * s], [x - 40 * s, y + 40 * s]], { w: 14 * s, color, prog: clamp(pr * 2 - 1), wob: 0.6, seed: 3 }); }
function bracket(x, y1, y2, color = C.green, pr = 1) { mline([[x - 26, y1], [x + 26, y1]], { w: 9, color, wob: 0, prog: pr }); mline([[x, y1], [x, y2]], { w: 9, color, wob: 0, prog: pr }); mline([[x - 26, y2], [x + 26, y2]], { w: 9, color, wob: 0, prog: pr }); }
function axes(x, y, w, h) { mline([[x, y - h], [x, y], [x + w, y]], { w: 8, wob: 0.6, seed: 61 }); }
function scribbleStar(x, y, r, color) { const pts = []; for (let i = 0; i <= 10; i++) { const a = -Math.PI / 2 + i * Math.PI / 5; const rr = i % 2 ? r * 0.45 : r; pts.push([x + Math.cos(a) * rr, y + Math.sin(a) * rr]); } mline(pts, { w: 8, color, wob: 0.8 }); }

// ---------- animated wrappers ----------
// pop in with overshoot around anchor (ax, ay), with drift. returns false if not yet visible
function pop(t, t0, ax, ay, fn, o = {}) {
  const { d = 0.38, seed = 1, amp = 5, out = null, from = 0.55, rot = 0 } = o;
  if (t < t0) return false;
  let p = prog(t, t0, d); let s = lerp(from, 1, ease.outBack(p)); let a = clamp(p * 3);
  if (out !== null && t > out) { const q = prog(t, out, 0.25); s *= 1 - ease.inOutCubic(q) * 0.4; a *= 1 - q; if (q >= 1) return false; }
  const dr = drift(seed, t, amp);
  X.save(); X.globalAlpha *= a; X.translate(ax + dr.x, ay + dr.y); X.rotate(dr.r + rot * (1 - ease.outCubic(p))); X.scale(s, s); X.translate(-ax, -ay); fn(p); X.restore();
  return true;
}
// slide in from offset
function slide(t, t0, dx, dy, fn, o = {}) {
  const { d = 0.45, seed = 2, amp = 4, out = null } = o; if (t < t0) return false;
  const p = ease.outCubic(prog(t, t0, d)); let a = clamp((t - t0) / 0.15);
  if (out !== null && t > out) { const q = prog(t, out, 0.25); a *= 1 - q; if (q >= 1) return false; }
  const dr = drift(seed, t, amp); X.save(); X.globalAlpha *= a; X.translate(dx * (1 - p) + dr.x, dy * (1 - p) + dr.y); fn(p); X.restore(); return true;
}
// hero number: slam in with print misregistration (the paper-world version of an RGB split)
function hero(t, t0, str, x, y, o = {}) {
  const { size = 220, color = C.ink, seed = 9, font = F.num, shadow = 0, out = null, align = 'center' } = o;
  if (t < t0) return false;
  const p = prog(t, t0, 0.42); const s = lerp(1.45, 1, ease.outBack(p)); let a = clamp(p * 4);
  if (out !== null && t > out) { const q = prog(t, out, 0.22); a *= 1 - q; if (q >= 1) return false; }
  const dr = drift(seed, t, 4); const mis = 3 + 16 * Math.exp(-(t - t0) * 7);
  X.save(); X.globalAlpha *= a; X.translate(x + dr.x, y + dr.y); X.rotate(dr.r); X.scale(s, s);
  X.globalAlpha *= 0.55; text(str, -mis, 0, { font, size, color: '#3FB6D9', align }); text(str, mis, 0, { font, size, color: '#E0457B', align }); X.globalAlpha /= 0.55;
  text(str, 0, 0, { font, size, color, align, shadow });
  X.restore(); return true;
}
// typewriter text, returns visible string; emits ticks via registerType at setup
function typed(t, t0, str, cps = 22) { if (t < t0) return ''; return str.slice(0, Math.floor((t - t0) * cps) + 1); }
function registerType(t0, str, cps = 22, gain = 0.6) { for (let i = 0; i < str.length; i++) if (str[i] !== ' ') sfx('tick', t0 + i / cps, gain); }

// ---------- frame composition ----------
let VIDEO = null; // {dur, ticker, scenes:[{start,end,step,tint,draw(t)}], endStart}
function stepLabelAt(t) { let cur = null; for (const s of VIDEO.scenes) if (t >= s.start && s.step) cur = s; return cur; }
function drawHUD(t) {
  // stopwatch counting down the time left, like the reference
  const left = Math.max(0, Math.ceil(VIDEO.dur - t)); const lbl = `0:${String(Math.min(59, left)).padStart(2, '0')}`;
  const dr = drift(404, t, 2.5);
  stopwatch(168 + dr.x, 290 + dr.y, left >= 60 ? `1:${String(left - 60).padStart(2, '0')}` : lbl, 1);
  // step label, retyped letter by letter when it changes
  const sc = stepLabelAt(t);
  if (sc) {
    const str = sc.step; const shown = typed(t, sc.start + 0.15, str, 24);
    text(shown, 290, 266, { font: F.mono, size: 34, align: 'left', color: C.ink, spacing: 2 });
    const full = measure(str.split('·')[0].trim(), F.mono, 34, 2);
    if (shown.length > 0) mline([[290, 294], [290 + full * clamp(shown.length / 6), 294]], { w: 3, dash: [9, 7], wob: 0 });
  }
  // logo + ticker top-right
  const lw = 110, lh = lw * LOGO.height / LOGO.width; const d2 = drift(505, t, 2);
  X.drawImage(LOGO, 1040 - lw + d2.x, 190 + d2.y, lw, lh);
  text(VIDEO.ticker, 1040 + d2.x, 190 + lh + 34 + d2.y, { font: F.num, size: 44, align: 'right', color: C.ink, spacing: 1 });
}
function drawTint(kind, a = 1) {
  X.save(); X.globalAlpha *= a;
  if (kind === 'splitRev') { X.fillStyle = C.redTint; X.fillRect(0, 0, W, 930); X.fillStyle = C.greenTint; X.fillRect(0, 930, W, H - 930); }
  else if (kind === 'split') { X.fillStyle = C.greenTint; X.fillRect(0, 0, W, 930); X.fillStyle = C.redTint; X.fillRect(0, 930, W, H - 930); }
  else if (kind === 'green') { X.fillStyle = C.greenTint; X.fillRect(0, 0, W, H); }
  else if (kind === 'red') { X.fillStyle = C.redTint; X.fillRect(0, 0, W, H); }
  else if (kind === 'blue') { X.fillStyle = C.blueTint; X.fillRect(0, 0, W, H); }
  X.restore();
}
function endCard(t, t0) {
  const p = prog(t, t0, 0.5);
  X.save(); X.globalAlpha = ease.outCubic(p); X.drawImage(paperCv, 0, 0); X.restore();
  pop(t, t0 + 0.05, 540, 560, () => { const lw = 420, lh = lw * LOGO.height / LOGO.width; X.drawImage(LOGO, 540 - lw / 2, 560 - lh / 2, lw, lh); }, { seed: 801, amp: 4 });
  pop(t, t0 + 0.35, 540, 900, () => { tag('FREE XTRADES SERVER', 540, 900, { bg: C.green, fg: C.white, font: F.num, size: 92, padX: 46, padY: 22, rot: -0.025 }); }, { seed: 802 });
  pop(t, t0 + 0.75, 540, 1075, () => { text('LINK IN DESCRIPTION ↓', 540, 1075, { font: F.mark, size: 62, color: C.ink }); }, { seed: 803 });
  if (t >= t0 + 0.9) text('NOT FINANCIAL ADVICE', 540, 1330, { font: F.mono, size: 24, color: 'rgba(22,22,22,0.6)', spacing: 3 });
}
function sceneAt(t) { let s = VIDEO.scenes[0]; for (const sc of VIDEO.scenes) if (t >= sc.start) s = sc; return s; }

function renderFrame(t, frameIdx) {
  X = sctx;
  X.setTransform(1, 0, 0, 1, 0, 0); X.globalAlpha = 1;
  X.drawImage(paperCv, 0, 0);
  const sc = sceneAt(t);
  if (sc.tint) drawTint(sc.tint, clamp((t - sc.start) / 0.25));
  X.save(); sc.draw(t); X.restore();
  if (VIDEO.endStart && t >= VIDEO.endStart) endCard(t, VIDEO.endStart);
  if (!VIDEO.endStart || t < VIDEO.endStart + 0.12) drawHUD(t);
  // compose with glitch on cuts
  ctx.setTransform(1, 0, 0, 1, 0, 0);
  let g = 0; for (const s of VIDEO.scenes.concat(VIDEO.endStart ? [{ start: VIDEO.endStart }] : [])) { if (s.start > 0.05 && t >= s.start && t < s.start + 0.17) g = 1 - (t - s.start) / 0.17; }
  if (g > 0) {
    ctx.drawImage(sceneCv, 0, 0); const rnd = mulberry(frameIdx * 31 + 7);
    for (let k = 0; k < 9; k++) { const y = rnd() * H, h = 30 + rnd() * 140, dx = (rnd() - .5) * 90 * g; ctx.drawImage(sceneCv, 0, y, W, h, dx, y, W, h); }
    ctx.save(); ctx.globalAlpha = 0.35 * g; ctx.globalCompositeOperation = 'multiply'; ctx.fillStyle = '#4FC3E8'; ctx.drawImage(sceneCv, -10 * g, 0); ctx.restore();
  } else ctx.drawImage(sceneCv, 0, 0);
  // grain (alternating tiles) + slight paper flicker
  const gi = grainCvs[frameIdx % 4]; ctx.save(); ctx.globalCompositeOperation = 'overlay'; ctx.drawImage(gi, 0, 0, W, H); ctx.restore();
}

// word cues from VO timings
let WORDS = [];
function norm(s) { return s.toLowerCase().replace(/[^a-z0-9$%.,]/g, '').replace(/[.,]+$/, '').replace(/^[.,]+/, ''); }
function cue(phrase, nth = 1, which = 'start') {
  const toks = phrase.split(/\s+/).map(norm); let found = 0;
  for (let i = 0; i <= WORDS.length - toks.length; i++) {
    let ok = true; for (let k = 0; k < toks.length; k++) if (norm(WORDS[i + k].w) !== toks[k]) { ok = false; break; }
    if (ok && ++found === nth) return which === 'end' ? WORDS[i + toks.length - 1].e : WORDS[i].s;
  }
  throw new Error('cue not found: ' + phrase + ' #' + nth);
}

// ---------- scene-authoring helpers ----------
function beat(t, type = 'pop', gain = 1) { sfx(type, t, gain); return t; }
function defineVideo(v) {
  VIDEO = v;
  v.scenes.forEach((s, i) => { if (i > 0) sfx('thump', s.start, 1); if (s.step) registerType(s.start + 0.15, s.step, 24, 0.3); });
  if (v.endStart) { sfx('thump', v.endStart, 1); sfx('pop', v.endStart + 0.35, 0.9); sfx('pop', v.endStart + 0.75, 0.7); }
  EVENTS.sort((a, b) => a.time - b.time);
}
function sc(start, step, tint, draw) { return { start, step, tint, draw }; }
// white card with title label (an "object")
function card(x, y, w, h, o = {}) { box(x - w / 2, y - h / 2, w, h, { fill: C.white, lw: 9, shadow: 12, r: 14, ...o }); }
function dashedStick(x, y, s = 1, color = C.blue) {
  X.save(); X.translate(x, y); X.scale(s, s); X.setLineDash([14, 12]); X.lineWidth = 9; X.strokeStyle = color; X.lineCap = 'round';
  X.beginPath(); X.arc(0, -150, 46, 0, 7); X.stroke();
  X.beginPath(); X.moveTo(0, -104); X.lineTo(0, 20); X.moveTo(0, -70); X.lineTo(-60, -25); X.moveTo(0, -70); X.lineTo(60, -25); X.moveTo(0, 20); X.lineTo(-48, 125); X.moveTo(0, 20); X.lineTo(48, 125); X.stroke(); X.restore();
}
function upArrow(x, y, s = 1, color = C.green) { arrow([[x, y + 50 * s], [x, y - 50 * s]], { color, w: 12 * s, head: 30 * s, wob: 0 }); }
function downArrow(x, y, s = 1, color = C.red) { arrow([[x, y - 50 * s], [x, y + 50 * s]], { color, w: 12 * s, head: 30 * s, wob: 0 }); }

// ---------- extra primitives ----------
function warnSign(x, y, s = 1) {
  X.save(); X.translate(x, y); X.scale(s, s);
  X.fillStyle = 'rgba(22,22,22,0.9)'; X.beginPath(); X.moveTo(8, -112); X.lineTo(128, 98); X.lineTo(-112, 98); X.closePath(); X.fill();
  X.fillStyle = '#F2C94C'; X.beginPath(); X.moveTo(0, -120); X.lineTo(120, 90); X.lineTo(-120, 90); X.closePath(); X.fill();
  X.lineWidth = 10; X.strokeStyle = C.ink; X.lineJoin = 'round'; X.stroke();
  text('!', 0, 22, { font: F.num, size: 140, color: C.ink }); X.restore();
}
function phone(x, y, s = 1) {
  X.save(); X.translate(x, y); X.scale(s, s);
  box(-150, -280, 300, 560, { fill: C.white, lw: 10, shadow: 12, r: 40 });
  mline([[-40, -250], [40, -250]], { w: 8, wob: 0 }); circ(0, 250, 14, { w: 6 });
  X.restore();
}
function magnifier(x, y, s = 1, color = C.ink) {
  X.save(); X.translate(x, y); X.scale(s, s);
  X.fillStyle = 'rgba(255,255,255,0.35)'; X.beginPath(); X.arc(0, 0, 80, 0, 7); X.fill();
  circ(0, 0, 80, { w: 12, color, seed: 91 }); mline([[58, 58], [150, 150]], { w: 22, color, wob: 0 }); X.restore();
}
function coinStack(x, y, n, r = 60, color = C.gold) {
  for (let i = 0; i < n; i++) { const yy = y - i * 22;
    X.fillStyle = 'rgba(22,22,22,0.9)'; X.beginPath(); X.ellipse(x + 5, yy + 5, r, r * 0.38, 0, 0, 7); X.fill();
    X.fillStyle = color; X.beginPath(); X.ellipse(x, yy, r, r * 0.38, 0, 0, 7); X.fill(); X.lineWidth = 6; X.strokeStyle = C.ink; X.stroke(); }
}
function stamp(str, x, y, color, rot = -0.14, size = 120) {
  X.save(); X.translate(x, y); X.rotate(rot);
  const w = measure(str, F.block, size, 6) + 70, h = size * 1.45;
  X.globalAlpha *= 0.92; X.lineWidth = 14; X.strokeStyle = color; rrect(-w / 2, -h / 2, w, h, 14); X.stroke();
  X.lineWidth = 5; rrect(-w / 2 + 16, -h / 2 + 16, w - 32, h - 32, 8); X.stroke();
  text(str, 0, 6, { font: F.block, size, color, spacing: 6 });
  // ink wear
  X.globalCompositeOperation = 'destination-out'; const rnd = mulberry(hashStr(str));
  for (let i = 0; i < 260; i++) { X.globalAlpha = 0.5 * rnd(); X.beginPath(); X.arc((rnd() - .5) * w, (rnd() - .5) * h, 1 + rnd() * 5, 0, 7); X.fill(); }
  X.restore();
}
// thumbnail compositor: same paper world, bigger logo + ticker, stamp
let THUMB = null;
function renderThumb() {
  X = sctx; X.setTransform(1, 0, 0, 1, 0, 0); X.globalAlpha = 1; X.drawImage(paperCv, 0, 0);
  if (THUMB.tint) drawTint(THUMB.tint, 1);
  X.save(); THUMB.draw(); X.restore();
  const lw = 220, lh = lw * LOGO.height / LOGO.width; X.drawImage(LOGO, 1010 - lw, 150, lw, lh);
  text(VIDEO.ticker, 1010, 150 + lh + 70, { font: F.num, size: 104, align: 'right', color: C.ink, spacing: 2 });
  stamp(THUMB.stamp, THUMB.stampX || 540, THUMB.stampY || 1430, THUMB.stamp === 'BULLISH' ? C.green : C.red, THUMB.stampRot || -0.12, 116);
  ctx.setTransform(1, 0, 0, 1, 0, 0); ctx.drawImage(sceneCv, 0, 0);
  ctx.save(); ctx.globalCompositeOperation = 'overlay'; ctx.drawImage(grainCvs[0], 0, 0, W, H); ctx.restore();
}
