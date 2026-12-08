// Usage: node render.js <videoId> <outDir> [workers] [--frames a,b,c (stills only)] [--thumb]
// Renders frames by calling window.renderFrame(t) in headless Chromium and pipes JPEGs to ffmpeg.
const { chromium } = require('playwright');
const { spawn } = require('child_process');
const fs = require('fs');
const path = require('path');

const WORK = __dirname;
const [vid, outDirArg, workersArg] = process.argv.slice(2);
const outDir = path.resolve(outDirArg);
const args = process.argv.slice(2);
const stills = args.includes('--frames') ? args[args.indexOf('--frames') + 1].split(',').map(Number) : null;
const thumb = args.includes('--thumb');
const WORKERS = parseInt(workersArg || '4', 10);
fs.mkdirSync(outDir, { recursive: true });

async function openPage(browser) {
  const page = await browser.newPage({ viewport: { width: 1080, height: 1920 } });
  page.on('console', m => { if (m.type() === 'error') console.error('[page]', m.text()); });
  page.on('pageerror', e => { console.error('[pageerror]', e.message); });
  await page.goto('file://' + path.join(WORK, 'page.html') + '?v=' + vid);
  await page.waitForFunction('window.READY === true || window.FAIL', null, { timeout: 60000 });
  const fail = await page.evaluate('window.FAIL'); if (fail) throw new Error(fail);
  return page;
}
async function grab(page, t, i, q = 0.95) {
  const b64 = await page.evaluate(([t, i, q]) => { renderFrame(t, i); return document.getElementById('c').toDataURL('image/jpeg', q).split(',')[1]; }, [t, i, q]);
  return Buffer.from(b64, 'base64');
}

(async () => {
  const browser = await chromium.launch({ args: ['--allow-file-access-from-files', '--disable-gpu-vsync', '--disable-frame-rate-limit'] });
  const p0 = await openPage(browser);
  const meta = await p0.evaluate(() => ({ dur: VIDEO.dur, events: EVENTS, fps: FPS }));
  fs.writeFileSync(path.join(outDir, 'events.json'), JSON.stringify(meta.events, null, 1));
  if (thumb) {
    const b64 = await p0.evaluate(() => { renderThumb(); return document.getElementById('c').toDataURL('image/png').split(',')[1]; });
    fs.writeFileSync(path.join(outDir, 'thumbnail.png'), Buffer.from(b64, 'base64'));
    console.log('thumb written'); await browser.close(); return;
  }
  if (stills) {
    for (const s of stills) { const buf = await grab(p0, s, Math.round(s * 30), 0.9); fs.writeFileSync(path.join(outDir, `still_${String(s).replace('.', '_')}.jpg`), buf); }
    console.log('stills written'); await browser.close(); return;
  }
  const N = Math.ceil(meta.dur * meta.fps);
  const per = Math.ceil(N / WORKERS);
  console.log(`dur=${meta.dur.toFixed(2)} frames=${N} workers=${WORKERS}`);
  const t0 = Date.now();
  const pages = [p0]; for (let w = 1; w < WORKERS; w++) pages.push(await openPage(browser));
  await Promise.all(pages.map(async (page, w) => {
    const a = w * per, b = Math.min(N, a + per); if (a >= b) return;
    const seg = path.join(outDir, `seg_${w}.mp4`);
    const ff = spawn('ffmpeg', ['-y', '-loglevel', 'error', '-f', 'image2pipe', '-framerate', '30', '-c:v', 'mjpeg', '-i', '-',
      '-c:v', 'libx264', '-preset', 'medium', '-crf', '20', '-pix_fmt', 'yuv420p', '-r', '30', seg], { stdio: ['pipe', 'inherit', 'inherit'] });
    for (let i = a; i < b; i++) {
      const buf = await grab(page, i / 30, i);
      if (!ff.stdin.write(buf)) await new Promise(r => ff.stdin.once('drain', r));
      if (w === 0 && i % 150 === 0) console.log(`  frame ${i}/${b} ${((Date.now() - t0) / 1000).toFixed(0)}s`);
    }
    ff.stdin.end(); await new Promise(r => ff.on('close', r));
  }));
  const list = pages.map((_, w) => `file '${path.join(outDir, `seg_${w}.mp4`)}'`).filter((_, w) => w * per < N).join('\n');
  fs.writeFileSync(path.join(outDir, 'segs.txt'), list);
  await new Promise(r => spawn('ffmpeg', ['-y', '-loglevel', 'error', '-f', 'concat', '-safe', '0', '-i', path.join(outDir, 'segs.txt'), '-c', 'copy', path.join(outDir, 'video_silent.mp4')], { stdio: 'inherit' }).on('close', r));
  console.log(`done in ${((Date.now() - t0) / 1000).toFixed(0)}s`);
  await browser.close();
})().catch(e => { console.error(e); process.exit(1); });
