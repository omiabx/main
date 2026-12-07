// node render.js <short> collect|frames|thumb|video <out> [t1 t2 ...]
const { chromium } = require('playwright');
const fs = require('fs'), path = require('path'), { spawn } = require('child_process');
const [short, mode, out, ...rest] = process.argv.slice(2);
const ROOT = __dirname;
(async () => {
  const words = JSON.parse(fs.readFileSync(path.join(ROOT, '..', 'vo', `vo_${short}.words.json`)));
  const ctaFile = path.join(ROOT, '..', 'vo', `vo_${short}.cta.json`); // optional CTA re-timing after splice
  const browser = await chromium.launch({ args: ['--disable-web-security', '--allow-file-access-from-files'] });
  const page = await browser.newPage({ viewport: { width: 1080, height: 1920 }, deviceScaleFactor: 1 });
  await page.goto('file://' + path.join(ROOT, 'engine.html'));
  await page.evaluate(([w, m]) => { window.__WORDS = w; window.__MODE = m; }, [words, mode === 'thumb' ? 'thumb' : 'video']);
  await page.addScriptTag({ path: path.join(ROOT, 'shorts', `${short}.js`) });
  await page.evaluate(() => boot());
  if (mode === 'collect') {
    const ev = await page.evaluate(() => collect()); fs.writeFileSync(out, JSON.stringify(ev, null, 0)); console.log('events', ev.length);
  } else if (mode === 'thumb') {
    await page.evaluate(() => renderThumb()); await page.locator('#c').screenshot({ path: out }); console.log('thumb', out);
  } else if (mode === 'frames') {
    fs.mkdirSync(out, { recursive: true });
    for (const t of rest) { await page.evaluate(t => renderAt(+t), t); await page.locator('#c').screenshot({ path: path.join(out, `f_${(+t).toFixed(2)}.png`) }); }
    console.log('frames', rest.length);
  } else if (mode === 'video') {
    const dur = +rest[0], fps = 30, N = Math.ceil(dur * fps);
    const ff = spawn('ffmpeg', ['-y', '-v', 'error', '-f', 'image2pipe', '-framerate', String(fps), '-c:v', 'mjpeg', '-i', '-', '-c:v', 'libx264', '-preset', 'medium', '-crf', '16', '-pix_fmt', 'yuv420p', '-r', String(fps), out], { stdio: ['pipe', 'inherit', 'inherit'] });
    const t0 = Date.now();
    for (let i = 0; i < N; i++) {
      await page.evaluate(t => renderAt(t), i / fps);
      const b = await page.locator('#c').screenshot({ type: 'jpeg', quality: 95 });
      if (!ff.stdin.write(b)) await new Promise(r => ff.stdin.once('drain', r));
      if (i % 300 === 0) console.log(`${short} frame ${i}/${N} ${((Date.now() - t0) / 1000).toFixed(0)}s`);
    }
    ff.stdin.end(); await new Promise(r => ff.on('close', r));
  }
  await browser.close();
})().catch(e => { console.error(e); process.exit(1); });
