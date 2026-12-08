// Xtrades Shorts motion-graphics engine. Deterministic: renderAt(t) draws frame at time t (seconds).
const W = 1080, H = 1920;
const C = { G: '#7CF06A', R: '#FF5252', B: '#4DA3FF', N: '#D9DED9', D: '#8A938D', DG: '#6E9A62', BG: '#07090A' };
const FONT = { dot: '"Doto"', hero: '"Archivo Black"', mono: '"Space Mono"' };
let ctx, buf, bctx, T = 0, COLLECT = null, MODE = 'video';
let WORDS = [];
const SAFE_BOTTOM = 1420; // keep content above (Shorts UI covers ~bottom 25%)

// ---------- utils ----------
const clamp = (v, a = 0, b = 1) => Math.max(a, Math.min(b, v));
const ease = x => 1 - Math.pow(1 - clamp(x), 3);
const easeIO = x => { x = clamp(x); return x < .5 ? 4 * x * x * x : 1 - Math.pow(-2 * x + 2, 3) / 2; };
const easeBack = x => { x = clamp(x); const c1 = 1.9, c3 = c1 + 1; return 1 + c3 * Math.pow(x - 1, 3) + c1 * Math.pow(x - 1, 2); };
const lerp = (a, b, k) => a + (b - a) * k;
function at(i) { return WORDS[i].s; }
function atE(i) { return WORDS[i].e; }
function prog(t0, dur = 0.4) { return clamp((T - t0) / dur); }
function vis(t0) { return T >= t0; }
function mulberry(a) { return function () { a |= 0; a = a + 0x6D2B79F5 | 0; let t = Math.imul(a ^ a >>> 15, 1 | a); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; }; }
let CRANGE = null;
function reg(type, t0, extra) { if (COLLECT && t0 != null && isFinite(t0) && (!CRANGE || (t0 >= CRANGE[0] - 0.01 && t0 < CRANGE[1]))) COLLECT.push(Object.assign({ type, t: +t0.toFixed(3) }, extra || {})); }
function drift(id, amp = 7) { return [Math.sin(T * 0.55 + id * 1.7) * amp, Math.cos(T * 0.43 + id * 2.3) * amp * 0.8]; }
function rgba(hex, a) { const n = parseInt(hex.slice(1), 16); return `rgba(${n >> 16},${n >> 8 & 255},${n & 255},${a})`; }

// ---------- iso primitives ----------
const IC = Math.cos(Math.PI / 6), IS = Math.sin(Math.PI / 6);
function P(ox, oy, u, x, y, z) { return [ox + (x - y) * IC * u, oy + (x + y) * IS * u - z * u]; }
function poly(pts, close = true) { ctx.beginPath(); ctx.moveTo(pts[0][0], pts[0][1]); for (let i = 1; i < pts.length; i++) ctx.lineTo(pts[i][0], pts[i][1]); if (close) ctx.closePath(); }
function glow(color, blur = 14) { ctx.shadowColor = color; ctx.shadowBlur = blur; }
function noGlow() { ctx.shadowBlur = 0; }

// Wireframe box. (x,y) = screen position of base centre. w,d,h in units, u px/unit.
function isoBox(o) {
  const { x, y, w = 1, d = 1, h = 1, u = 60, color = C.G, floors = 0, alpha = 1, t0 = 0, dur = 0.5, id = 0, grow = true, fillA = 0.07, lw = 2.2, hatch = 0 } = o;
  if (T < t0) return; reg('appear', t0);
  const k = grow ? easeBack(prog(t0, dur)) : 1;
  const [dx, dy] = o.still ? [0, 0] : drift(id, 5);
  const ox = x + dx, oy = y + dy, hh = h * Math.max(k, 0.02);
  const a = alpha * clamp(prog(t0, 0.15));
  const X0 = -w / 2, X1 = w / 2, Y0 = -d / 2, Y1 = d / 2;
  const p = (X, Y, Z) => P(ox, oy, u, X, Y, Z);
  ctx.save(); ctx.globalAlpha = a; ctx.lineJoin = 'round';
  // faces fill
  ctx.fillStyle = rgba(color, fillA); poly([p(X1, Y0, 0), p(X1, Y1, 0), p(X1, Y1, hh), p(X1, Y0, hh)]); ctx.fill();
  ctx.fillStyle = rgba(color, fillA * 0.6); poly([p(X0, Y1, 0), p(X1, Y1, 0), p(X1, Y1, hh), p(X0, Y1, hh)]); ctx.fill();
  ctx.fillStyle = rgba(color, fillA * 1.6); poly([p(X0, Y0, hh), p(X1, Y0, hh), p(X1, Y1, hh), p(X0, Y1, hh)]); ctx.fill();
  // hidden edges
  ctx.strokeStyle = rgba(color, 0.22); ctx.lineWidth = 1.2; ctx.setLineDash([4, 6]);
  poly([p(X0, Y0, 0), p(X1, Y0, 0)], false); ctx.stroke(); poly([p(X0, Y0, 0), p(X0, Y1, 0)], false); ctx.stroke(); poly([p(X0, Y0, 0), p(X0, Y0, hh)], false); ctx.stroke();
  ctx.setLineDash([]);
  // floors / hatch
  ctx.strokeStyle = rgba(color, 0.45); ctx.lineWidth = 1.1;
  if (floors > 0) for (let i = 1; i < floors; i++) { const z = hh * i / floors; poly([p(X1, Y0, z), p(X1, Y1, z), p(X0, Y1, z)], false); ctx.stroke(); }
  if (hatch > 0) for (let i = 1; i < hatch; i++) { const yy = Y0 + (Y1 - Y0) * i / hatch; poly([p(X1, yy, 0), p(X1, yy, hh)], false); ctx.stroke(); }
  // visible edges
  glow(color, 16); ctx.strokeStyle = color; ctx.lineWidth = lw;
  poly([p(X0, Y0, hh), p(X1, Y0, hh), p(X1, Y1, hh), p(X0, Y1, hh)]); ctx.stroke();
  poly([p(X1, Y0, 0), p(X1, Y1, 0), p(X0, Y1, 0)], false); ctx.stroke();
  for (const [X, Y] of [[X1, Y0], [X1, Y1], [X0, Y1]]) { poly([p(X, Y, 0), p(X, Y, hh)], false); ctx.stroke(); }
  noGlow(); ctx.restore();
  return { top: P(ox, oy, u, 0, 0, hh), base: [ox, oy], right: P(ox, oy, u, X1, Y1, hh / 2) };
}

// Grid of unit cubes. colorFn(i,j,k,n) -> color or null
function cubeGrid(o) {
  const { x, y, cols, rows, layers = 1, u = 26, gap = 0.18, colorFn = () => C.G, t0 = 0, stagger = 0.012, id = 0, recolorT = null } = o;
  if (T < t0) return; reg('appear', t0);
  const [dx, dy] = drift(id, 5); let n = 0; const s = 1 + gap;
  const cx = (cols - 1) * s / 2, cy = (rows - 1) * s / 2;
  for (let k = 0; k < layers; k++) for (let j = 0; j < rows; j++) for (let i = 0; i < cols; i++) {
    const ti = t0 + n * stagger; const col = colorFn(i, j, k, n); n++;
    if (!col || T < ti) continue;
    const [sx, sy] = P(x + dx, y + dy, u, i * s - cx, j * s - cy, k * s);
    isoBox({ x: sx, y: sy, w: 1, d: 1, h: 1, u, color: col, t0: ti, dur: 0.25, still: true, fillA: 0.06, lw: 1.5 });
  }
}

function person(x, y, sz, color, t0 = 0, id = 0) {
  if (T < t0) return; reg('appear', t0);
  const a = ease(prog(t0, 0.3)); const [dx, dy] = drift(id, 4);
  ctx.save(); ctx.globalAlpha = a; ctx.strokeStyle = color; ctx.lineWidth = 3; glow(color, 10);
  x += dx; y += dy + (1 - a) * 20;
  ctx.beginPath(); ctx.arc(x, y - sz * 0.62, sz * 0.24, 0, Math.PI * 2); ctx.stroke();
  ctx.beginPath(); ctx.moveTo(x - sz * 0.42, y); ctx.bezierCurveTo(x - sz * 0.42, y - sz * 0.38, x + sz * 0.42, y - sz * 0.38, x + sz * 0.42, y); ctx.closePath(); ctx.stroke();
  noGlow(); ctx.restore();
}

// ---------- text ----------
function setFont(fam, size, weight = '') { ctx.font = `${weight} ${size}px ${fam}`.trim(); }
function mono(text, x, y, o = {}) {
  const { size = 26, color = C.N, align = 'center', spacing = 5, t0 = 0, cps = 40, id = 0, bold = false, alpha = 1, lint = true, noDrift = false } = o;
  if (T < t0) return; reg('type', t0, { n: text.length, cps }); if (lint) reg('text', t0, { text, kind: 'label' });
  const n = Math.floor((T - t0) * cps) + 1; const s = text.slice(0, n);
  const [dx, dy] = noDrift ? [0, 0] : drift(id, 3);
  ctx.save(); ctx.globalAlpha = alpha; setFont(FONT.mono, size, bold ? 'bold' : ''); ctx.letterSpacing = spacing + 'px'; ctx.textAlign = align; ctx.textBaseline = 'alphabetic';
  ctx.fillStyle = color; glow(color, 8); ctx.fillText(s, x + dx, y + dy); noGlow(); ctx.restore();
}
function heroText(text, x, y, o = {}) {
  const { size = 210, color = C.G, t0 = 0, id = 0, align = 'center', font = FONT.hero, sfx = 'impact', lint = true, alpha = 1 } = o;
  if (T < t0) return; if (sfx) reg(sfx, t0); if (lint) reg('text', t0, { text, kind: 'hero' });
  const k = prog(t0, 0.28); const sc = lerp(1.35, 1, easeBack(k)); const flash = 1 - ease(prog(t0, 0.35));
  const [dx, dy] = drift(id, 6);
  ctx.save(); ctx.translate(x + dx, y + dy); ctx.scale(sc, sc); ctx.globalAlpha = alpha * clamp(k * 3);
  setFont(font, size); ctx.textAlign = align; ctx.textBaseline = 'middle';
  const off = 5 + flash * 18;
  ctx.globalCompositeOperation = 'lighter';
  ctx.globalAlpha = alpha * 0.55; ctx.fillStyle = '#ff2050'; ctx.fillText(text, -off, 0);
  ctx.fillStyle = '#2090ff'; ctx.fillText(text, off, 0);
  ctx.globalCompositeOperation = 'source-over'; ctx.globalAlpha = alpha * clamp(k * 3);
  glow(color, 46); ctx.fillStyle = color; ctx.fillText(text, 0, 0); ctx.shadowBlur = 18; ctx.fillText(text, 0, 0);
  noGlow(); ctx.globalAlpha = alpha * 0.35 * clamp(k * 3); ctx.fillStyle = '#ffffff'; ctx.fillText(text, 0, 0);
  if (flash > 0) { ctx.globalAlpha = flash * 0.5; ctx.fillStyle = '#fff'; ctx.fillText(text, 0, 0); }
  ctx.restore();
}
function tag(text, x, y, o = {}) { heroText(text, x, y, Object.assign({ size: 56, sfx: 'tick' }, o)); }
function stamp(word, x, y, t0, o = {}) {
  if (T < t0) return; reg('impact', t0); reg('text', t0, { text: word, kind: 'stamp' });
  const color = word === 'BULLISH' ? C.G : C.R; const k = prog(t0, 0.22); const sc = lerp(2.4, 1, ease(k));
  const [dx, dy] = drift(o.id || 9, 3); const size = o.size || 110;
  ctx.save(); ctx.translate(x + dx, y + dy); ctx.rotate(-0.12); ctx.scale(sc, sc); ctx.globalAlpha = clamp(k * 2);
  setFont(FONT.hero, size); ctx.textAlign = 'center'; ctx.textBaseline = 'middle'; ctx.letterSpacing = '6px';
  const w = ctx.measureText(word).width + 70, h = size * 1.45;
  glow(color, 30); ctx.strokeStyle = color; ctx.lineWidth = 8; ctx.strokeRect(-w / 2, -h / 2, w, h);
  ctx.lineWidth = 2.5; ctx.strokeRect(-w / 2 + 14, -h / 2 + 14, w - 28, h - 28);
  ctx.fillStyle = color; ctx.fillText(word, 0, 6);
  noGlow(); ctx.restore();
}

// ---------- lines ----------
function dashLine(x1, y1, x2, y2, o = {}) {
  const { color = C.B, t0 = 0, dur = 0.4, dash = [14, 10], lw = 3, alpha = 1, sfx = null } = o;
  if (T < t0) return; if (sfx) reg(sfx, t0);
  const k = ease(prog(t0, dur)); ctx.save(); ctx.globalAlpha = alpha; ctx.strokeStyle = color; ctx.lineWidth = lw; ctx.setLineDash(dash); glow(color, 10);
  ctx.beginPath(); ctx.moveTo(x1, y1); ctx.lineTo(lerp(x1, x2, k), lerp(y1, y2, k)); ctx.stroke(); noGlow(); ctx.restore();
}
function dotted(x1, y1, x2, y2, o = {}) { // square dots like the channel
  const { color = C.R, t0 = 0, dur = 0.5, step = 22, size = 7, sfx = 'whoosh' } = o;
  if (T < t0) return; if (sfx) reg(sfx, t0);
  const k = ease(prog(t0, dur)); const L = Math.hypot(x2 - x1, y2 - y1); const n = Math.floor(L / step * k);
  ctx.save(); ctx.fillStyle = color; glow(color, 10);
  for (let i = 0; i <= n; i++) { const f = i * step / L; ctx.fillRect(lerp(x1, x2, f) - size / 2, lerp(y1, y2, f) - size / 2, size, size); }
  noGlow(); ctx.restore();
}
function arrow(x1, y1, x2, y2, o = {}) {
  const { color = C.G, t0 = 0, dur = 0.45, lw = 5, head = 26, dashed = false } = o;
  if (T < t0) return; reg('whoosh', t0);
  const k = ease(prog(t0, dur)); const ex = lerp(x1, x2, k), ey = lerp(y1, y2, k); const ang = Math.atan2(y2 - y1, x2 - x1);
  ctx.save(); ctx.strokeStyle = color; ctx.fillStyle = color; ctx.lineWidth = lw; glow(color, 14); if (dashed) ctx.setLineDash([16, 12]);
  ctx.beginPath(); ctx.moveTo(x1, y1); ctx.lineTo(ex, ey); ctx.stroke(); ctx.setLineDash([]);
  if (k > 0.2) { ctx.beginPath(); ctx.moveTo(ex, ey); ctx.lineTo(ex - head * Math.cos(ang - 0.45), ey - head * Math.sin(ang - 0.45)); ctx.lineTo(ex - head * Math.cos(ang + 0.45), ey - head * Math.sin(ang + 0.45)); ctx.closePath(); ctx.fill(); }
  noGlow(); ctx.restore();
}
// polyline chart that draws progressively. pts in screen coords
function pathLine(pts, o = {}) {
  const { color = C.G, t0 = 0, dur = 1, lw = 4, sfx = 'whoosh', dots = true } = o;
  if (T < t0) return; if (sfx) reg(sfx, t0);
  const k = ease(prog(t0, dur)); let L = 0; const seg = []; for (let i = 1; i < pts.length; i++) { const l = Math.hypot(pts[i][0] - pts[i - 1][0], pts[i][1] - pts[i - 1][1]); seg.push(l); L += l; }
  let rem = L * k; ctx.save(); ctx.strokeStyle = color; ctx.lineWidth = lw; ctx.lineJoin = 'round'; glow(color, 14); ctx.beginPath(); ctx.moveTo(pts[0][0], pts[0][1]);
  let last = pts[0];
  for (let i = 1; i < pts.length && rem > 0; i++) { const f = Math.min(1, rem / seg[i - 1]); last = [lerp(pts[i - 1][0], pts[i][0], f), lerp(pts[i - 1][1], pts[i][1], f)]; ctx.lineTo(last[0], last[1]); rem -= seg[i - 1]; }
  ctx.stroke(); if (dots) { ctx.fillStyle = color; ctx.beginPath(); ctx.arc(last[0], last[1], 9, 0, 7); ctx.fill(); }
  noGlow(); ctx.restore(); return last;
}
function dot(x, y, color, t0, r = 12) { if (T < t0) return; reg('appear', t0); const k = easeBack(prog(t0, 0.3)); ctx.save(); ctx.fillStyle = color; glow(color, 20); ctx.beginPath(); ctx.arc(x, y, r * k, 0, 7); ctx.fill(); ctx.globalAlpha = 0.5 * (1 - prog(t0, 0.8)); ctx.strokeStyle = color; ctx.lineWidth = 3; ctx.beginPath(); ctx.arc(x, y, r + 40 * prog(t0, 0.8), 0, 7); ctx.stroke(); noGlow(); ctx.restore(); }
function cross(x, y, s, color, t0) { if (T < t0) return; reg('impact', t0); const k = ease(prog(t0, 0.25)); ctx.save(); ctx.strokeStyle = color; ctx.lineWidth = 8; glow(color, 18); ctx.beginPath(); ctx.moveTo(x - s * k, y - s * k); ctx.lineTo(x + s * k, y + s * k); ctx.moveTo(x + s * k, y - s * k); ctx.lineTo(x - s * k, y + s * k); ctx.stroke(); noGlow(); ctx.restore(); }

// ---------- header / chrome ----------
let LOGO = null;
function currentDate() { let d = SHORT.dates[0]; for (const x of SHORT.dates) if (x.t <= T) d = x; return d; }
function drawHeader(scene) {
  const d = currentDate(); const cps = 14;
  const n = MODE === 'thumb' ? 99 : Math.floor((T - d.t) * cps) + 1; const s = d.text.slice(0, n);
  ctx.save(); setFont(FONT.dot, 104, '900'); ctx.textBaseline = 'alphabetic'; ctx.letterSpacing = '4px'; ctx.fillStyle = C.G; glow(C.G, 18);
  ctx.fillText(s, 58, 172);
  if (n <= d.text.length && Math.floor(T * 6) % 2 === 0 && MODE !== 'thumb') { const w = ctx.measureText(s).width; ctx.globalAlpha = 0.85; ctx.fillRect(58 + w + 8, 92, 40, 82); }
  noGlow(); ctx.restore();
  if (scene && scene.step) {
    const [a, b] = scene.step.split(' · '); const t0 = scene.t; const k = MODE === 'thumb' ? 99 : Math.floor((T - t0) * 45) + 1;
    ctx.save(); setFont(FONT.mono, 24); ctx.letterSpacing = '5px'; ctx.fillStyle = C.DG; ctx.textBaseline = 'alphabetic';
    const full = a + '   ·   ' + (b || ''); ctx.fillText(full.slice(0, k), 66, 222);
    const wa = ctx.measureText(a).width; ctx.strokeStyle = C.DG; ctx.lineWidth = 2; ctx.setLineDash([6, 5]); ctx.beginPath(); ctx.moveTo(66, 234); ctx.lineTo(66 + Math.min(wa, wa * k / a.length), 234); ctx.stroke(); ctx.restore();
  }
  if (LOGO) { const lw = 132, lh = lw * LOGO.height / LOGO.width; ctx.drawImage(LOGO, W - 62 - lw, 70, lw, lh);
    ctx.save(); setFont(FONT.mono, 30); ctx.letterSpacing = '3px'; ctx.textAlign = 'center'; ctx.fillStyle = C.N; ctx.fillText(SHORT.ticker, W - 62 - lw / 2, 70 + lh + 42); ctx.restore(); }
}

// ---------- background & overlays ----------
let NOISE = [], SCAN = null, VIG = null;
function initOverlays() {
  const r = mulberry(7);
  for (let k = 0; k < 6; k++) { const c = document.createElement('canvas'); c.width = 540; c.height = 960; const g = c.getContext('2d'); const im = g.createImageData(540, 960);
    for (let i = 0; i < im.data.length; i += 4) { const v = r() * 255; im.data[i] = im.data[i + 1] = im.data[i + 2] = v; im.data[i + 3] = 255; } g.putImageData(im, 0, 0); NOISE.push(c); }
  const s = document.createElement('canvas'); s.width = 4; s.height = 4; const g = s.getContext('2d'); g.fillStyle = 'rgba(0,0,0,0.28)'; g.fillRect(0, 0, 4, 2); SCAN = s;
}
function drawBG() {
  ctx.fillStyle = C.BG; ctx.fillRect(0, 0, W, H);
  ctx.save(); ctx.strokeStyle = 'rgba(140,175,150,0.05)'; ctx.lineWidth = 1; const g = 60, off = (T * 6) % g;
  ctx.beginPath(); for (let x = 0; x <= W; x += g) { ctx.moveTo(x + 0.5, 0); ctx.lineTo(x + 0.5, H); } for (let y = -g; y <= H; y += g) { ctx.moveTo(0, y + off + 0.5); ctx.lineTo(W, y + off + 0.5); } ctx.stroke(); ctx.restore();
}
function drawOverlays() {
  ctx.save(); ctx.fillStyle = ctx.createPattern(SCAN, 'repeat'); ctx.globalAlpha = 0.55; ctx.fillRect(0, 0, W, H);
  // rolling bright band
  const by = ((T * 260) % (H + 400)) - 200; const gr = ctx.createLinearGradient(0, by - 120, 0, by + 120); gr.addColorStop(0, 'rgba(255,255,255,0)'); gr.addColorStop(.5, 'rgba(200,255,210,0.025)'); gr.addColorStop(1, 'rgba(255,255,255,0)'); ctx.globalAlpha = 1; ctx.fillStyle = gr; ctx.fillRect(0, by - 120, W, 240);
  ctx.globalCompositeOperation = 'overlay'; ctx.globalAlpha = 0.13; ctx.drawImage(NOISE[Math.floor(T * 30) % NOISE.length], 0, 0, W, H);
  ctx.globalCompositeOperation = 'source-over'; ctx.globalAlpha = 1;
  const v = ctx.createRadialGradient(W / 2, H * 0.45, H * 0.22, W / 2, H * 0.5, H * 0.75); v.addColorStop(0, 'rgba(0,0,0,0)'); v.addColorStop(1, 'rgba(0,0,0,0.78)'); ctx.fillStyle = v; ctx.fillRect(0, 0, W, H);
  ctx.restore();
}

// ---------- end card ----------
function endCard(t0) {
  const k = ease(prog(t0, 0.5));
  if (LOGO) { const lw = 300 * lerp(0.8, 1, k), lh = lw * LOGO.height / LOGO.width; const [dx, dy] = drift(77, 4); ctx.save(); ctx.globalAlpha = k; ctx.shadowColor = 'rgba(120,180,255,0.5)'; ctx.shadowBlur = 40; ctx.drawImage(LOGO, W / 2 - lw / 2 + dx, 560 - lh / 2 + dy, lw, lh); ctx.restore(); }
  heroText('FREE XTRADES', W / 2, 820, { size: 112, color: C.G, t0: t0 + 0.25, id: 3, lint: false });
  heroText('SERVER', W / 2, 950, { size: 112, color: C.G, t0: t0 + 0.35, id: 3, sfx: null, lint: false });
  mono('LINK IN CAPTION ↓', W / 2, 1090, { size: 40, color: C.N, t0: t0 + 0.7, spacing: 7, lint: false, bold: true });
  mono('NOT FINANCIAL ADVICE', W / 2, 1360, { size: 18, color: C.D, t0: t0 + 0.9, spacing: 5, lint: false });
}

// ---------- frame ----------
function sceneAt(t) { let cur = null, idx = -1; SHORT.scenes.forEach((s, i) => { if (s.t <= t) { cur = s; idx = i; } }); return [cur, idx]; }
function renderAt(t) {
  T = t; const main = ctx;
  ctx = bctx; drawBG();
  const [sc, i] = sceneAt(t);
  if (sc) { if (sc.end) endCard(sc.t); else sc.draw(t - sc.t); }
  if (!(sc && sc.end)) drawHeader(sc);
  ctx = main;
  // glitch on cut
  const gt = sc ? t - sc.t : 9; const G = (MODE !== 'thumb' && i > 0 && gt < 0.2) ? 1 - gt / 0.2 : 0;
  if (G > 0) {
    const r = mulberry(Math.floor(t * 30) + 11); ctx.drawImage(buf, 0, 0);
    for (let k = 0; k < 14; k++) { const y = r() * H, h = 10 + r() * 90, off = (r() - 0.5) * 120 * G; ctx.drawImage(buf, 0, y, W, h, off, y, W, h); }
    ctx.globalCompositeOperation = 'lighter'; ctx.globalAlpha = 0.35 * G; ctx.drawImage(buf, 14 * G, 0); ctx.drawImage(buf, -14 * G, 0); ctx.globalAlpha = 1; ctx.globalCompositeOperation = 'source-over';
    for (let k = 0; k < 5; k++) { ctx.fillStyle = r() > .5 ? 'rgba(255,40,80,0.25)' : 'rgba(40,160,255,0.25)'; ctx.fillRect(0, r() * H, W, 2 + r() * 8); }
  } else ctx.drawImage(buf, 0, 0);
  drawOverlays();
}
// collect sfx + on-screen text by sweeping scene draws at end of each scene
function collect() {
  COLLECT = []; const save = ctx; const c = document.createElement('canvas'); c.width = W; c.height = H; ctx = c.getContext('2d');
  SHORT.scenes.forEach((s, i) => { const end = i + 1 < SHORT.scenes.length ? SHORT.scenes[i + 1].t : s.t + 8; T = end - 0.001; CRANGE = [s.t, end]; reg('cut', s.t, { scene: i, step: s.step || '' }); if (s.end) endCard(s.t); else s.draw(T - s.t); });
  CRANGE = null; for (let k = 0; k < SHORT.dates.length; k++) reg('type', SHORT.dates[k].t, { n: SHORT.dates[k].text.length, cps: 14, date: SHORT.dates[k].text });
  const out = COLLECT; COLLECT = null; ctx = save;
  const seen = new Set(); return out.filter(e => { const k = e.type + '@' + e.t + (e.text || ''); if (seen.has(k)) return false; seen.add(k); return true; }).sort((a, b) => a.t - b.t);
}

async function boot() {
  WORDS = window.__WORDS || []; MODE = window.__MODE || 'video';
  const cv = document.getElementById('c'); cv.width = W; cv.height = H; ctx = cv.getContext('2d');
  buf = document.createElement('canvas'); buf.width = W; buf.height = H; bctx = buf.getContext('2d');
  await Promise.all([document.fonts.load('900 104px "Doto"'), document.fonts.load('100px "Archivo Black"'), document.fonts.load('26px "Space Mono"'), document.fonts.load('bold 26px "Space Mono"')]);
  LOGO = new Image(); LOGO.src = 'xtrades-logo.png'; await LOGO.decode();
  initOverlays(); SHORT.build && SHORT.build(); SHORT.scenes.sort((a, b) => a.t - b.t);
  window.ready = true;
}

function renderThumb() {
  T = 999; MODE = 'thumb'; if (SHORT.thumbDate) SHORT.dates = [{ t: 0, text: SHORT.thumbDate }]; const main = ctx; ctx = bctx; drawBG(); SHORT.thumb(); drawHeader(null); ctx = main; ctx.drawImage(buf, 0, 0); drawOverlays();
}
