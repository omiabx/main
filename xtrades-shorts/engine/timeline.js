// Turns a storyboard + word timings into scenes and a sound-effect list.
const fs = require('fs'), path = require('path'), L = require('./lib');
const LEAD = .1, TAIL = .55, COVER = 3;               // seconds before voice, seconds after, thumbnail frames at the very end
const norm = s => s.toLowerCase().replace(/[^a-z0-9$.'-]/g, '').replace(/\.+$/, '');
module.exports = n => {
  const words = JSON.parse(fs.readFileSync(path.join(__dirname, 'vo', `v${n}.json`))).map(x => ({ t: norm(x.text), s: x.start + LEAD, e: x.end + LEAD }));
  let cur = 0; const w = q => { const p = q.split(' ').map(norm); for (let i = cur; i < words.length; i++) if (p.every((x, j) => words[i + j] && words[i + j].t === x)) { cur = i + 1; return words[i].s; } throw new Error(`v${n}: "${q}" not found after word ${cur} (${words.slice(cur, cur + 6).map(x => x.t)})`); };
  const scenes = [], sfx = []; const fx = (type, t, g = 1) => sfx.push({ type, t: +Math.max(0, t).toFixed(3), g });
  const scene = (t0, step, draw) => { scenes.push({ t0, step, draw }); if (t0 > 0) fx('thump', t0, .8); };
  require(`./videos/v${n}`)({ w, scene, fx });
  const learn = w('Learn how') - .06, server = w('free'), link = w('link'); scenes.push({ t0: learn, end: { logo: learn - .06, server, link } });
  fx('thump', learn); fx('impact', learn + .1, .8); fx('impact', server + .1); fx('pop', link); fx('whoosh', link + .15, .8);
  let prev = null; for (const s of scenes) { if (s.step && s.step !== prev) for (let i = 0; i < s.step.length; i += 2) fx('type', s.t0 + .05 + i / s.step.length * .55, .8); s.type0 = s.step && s.step === prev ? -9 : s.t0 + .02; prev = s.step; }
  const endVoice = words[words.length - 1].e, main = Math.ceil((endVoice + TAIL) * L.FPS), frames = main + COVER;
  scenes.sort((a, b) => a.t0 - b.t0);
  const draw = (ctx, f) => { const t = f / L.FPS; L.use(ctx, t); L.bg(); let s = scenes[0]; for (const q of scenes) if (q.t0 <= t) s = q; if (s.end) return L.endcard(s.end);
    const k = s.t0 > 0 ? 1 + .05 * (1 - L.out((t - s.t0) / .16)) : 1; ctx.save(); ctx.translate(540, 900); ctx.scale(k, k); ctx.translate(-540, -900); s.draw(); ctx.restore(); L.chrome(main / L.FPS - t, s.step, s.type0); };
  return { scenes, sfx: sfx.sort((a, b) => a.t - b.t), main, frames, draw, LEAD, cover: main };
};
