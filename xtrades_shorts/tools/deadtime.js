// Reports, per scene, how long after the cut the first element appears (with real VO timings).
const fs = require('fs'), path = require('path');
global.window = {}; global.document = { fonts: {} };
require(path.resolve('engine/engine.js'));
const [spec, words] = [require(path.resolve(process.argv[2])), JSON.parse(fs.readFileSync(process.argv[3]))];
window.XT.compile(spec, words);
spec.scenes.forEach((sc, i) => {
  const first = Math.min(...(sc.els || []).map(e => e.t)); const dead = first - sc.t;
  if (dead > 0.5) console.log(`scene ${i + 1} (${sc.t.toFixed(1)}s, "${words[sc.idx].w} ${words[sc.idx + 1].w}..."): empty for ${dead.toFixed(1)}s of ${(sc.end - sc.t).toFixed(1)}s`);
});
