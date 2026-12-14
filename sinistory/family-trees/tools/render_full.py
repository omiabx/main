"""Usage: render_full.py check | audio | video K N"""
import sys, json, time
sys.path.insert(0, '/tmp/claude-0/s/071514733516/scratchpad/tools')
import engine as E
from timeline import tl
import numpy as np

OUT = f'{E.ROOT}/s4'
import os
os.makedirs(OUT, exist_ok=True)

E.load_vo(['vo2', 'vo3', 'vo4', 'vo4p', 'vo5', 'vo6'])
blocks, events, nfr = E.build_timeline(tl())
mode = sys.argv[1]

if mode == 'check':
    t = 0
    for b in blocks:
        extra = ''
        if isinstance(b, E.VOBlock):
            extra = f'{b.n} {b.p0!r}..{b.p1!r} match={b.match[0]:.2f}/{b.match[1]:.2f} vo={b.va:.2f}-{b.vb:.2f}'
        elif isinstance(b, E.ClipBlock):
            extra = f'{b.ep} {b.t0}-{b.t1}'
        print(f'{b.t_start:7.2f} {b.dur:6.2f} {type(b).__name__:9s} {extra}')
        for s0, s1, sh in b.shot_ranges:
            print(f'          {s0:6.2f}-{s1:6.2f} {type(sh).__name__} {getattr(sh, "ep", "")} {getattr(sh, "t0", "") if hasattr(sh, "t0") else ""}')
    print('TOTAL', nfr / E.FPS)
elif mode == 'audio':
    mix = E.mix_events(events, nfr / E.FPS)
    np.save(f'{OUT}/mix_body_float.npy', mix)
    tlj = [dict(label=b.label, start=b.t_start, dur=b.dur, kind=type(b).__name__) for b in blocks]
    json.dump(dict(frames=nfr, blocks=tlj), open(f'{OUT}/timeline.json', 'w'), indent=1)
    print('audio ok', len(mix) / E.SR, 'peak', np.abs(mix).max())
elif mode == 'video':
    k, n = int(sys.argv[2]), int(sys.argv[3])
    sel = sys.argv[4] if len(sys.argv) > 4 else None
    cum = np.cumsum([b.nfr for b in blocks])
    tot = cum[-1]
    groups = [[] for _ in range(n)]
    for i, b in enumerate(blocks):
        g = min(n - 1, int((cum[i] - b.nfr / 2) / tot * n))
        groups[g].append(b)
    t0 = time.time()
    E.render_blocks(groups[k], f'{OUT}/part{k}.mp4')
    print('part', k, 'frames', sum(b.nfr for b in groups[k]), 'took', time.time() - t0)
elif mode == 'range':
    # render a slice of blocks by index for previews: range i0 i1 out
    i0, i1 = int(sys.argv[2]), int(sys.argv[3])
    E.render_blocks(blocks[i0:i1], sys.argv[4], preset='veryfast')
elif mode == 'stills':
    from PIL import Image
    ts = [float(x) for x in sys.argv[3:]]
    tiles = []
    for T in ts:
        for b in blocks:
            if b.t_start <= T < b.t_start + b.nfr / E.FPS:
                lt = T - b.t_start
                for s0, s1, sh in b.shot_ranges:
                    if s0 <= lt < s1:
                        if isinstance(sh, E.Footage):
                            sh.it = E.read_frames(f'{E.FT}/{sh.ep}.mp4', sh.t0 + (lt - s0) * sh.speed, 0.1)
                        c = sh.frame(lt - s0)
                        break
                break
        im = Image.fromarray(np.clip(c, 0, 255).astype(np.uint8)).resize((640, 360))
        tiles.append((T, im))
    from PIL import ImageDraw
    cols = 4
    sheet = Image.new('RGB', (640 * cols, 360 * ((len(tiles) + cols - 1) // cols)))
    for i, (T, im) in enumerate(tiles):
        ImageDraw.Draw(im).text((6, 4), f'{T:.1f}', fill=(255, 0, 0))
        sheet.paste(im, ((i % cols) * 640, (i // cols) * 360))
    sheet.save(sys.argv[2], quality=85)
