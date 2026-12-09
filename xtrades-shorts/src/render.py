import sys, os, json, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import build, audio
from engine import Renderer, ROOT

if __name__ == '__main__':
    name = sys.argv[1]
    test = len(sys.argv) > 2 and sys.argv[2] == 'test'
    R = Renderer()
    v = build.make(name, R)
    os.makedirs(os.path.join(ROOT, 'out'), exist_ok=True)
    wav = os.path.join(ROOT, 'audio', f'{name}.mix.wav')
    rep = audio.mix(os.path.join(ROOT, 'audio', f'{name}.final.wav'), v.sfx, v.total, wav)
    t0 = time.time()
    if test:
        rc = R.render(v, os.path.join(ROOT, 'out', f'_test_{name}.mp4'), wav, t_range=(0, 2))
    else:
        os.makedirs(os.path.join(ROOT, 'out', 'master'), exist_ok=True)
        rc = R.render(v, os.path.join(ROOT, 'out', 'master', f'{name}.mp4'), wav)  # CRF 18 master; src/finalize.py makes the upload copy
    rep.update(render_s=round(time.time() - t0, 1), rc=rc, total=v.total, cta=v.content_end)
    json.dump(rep, open(os.path.join(ROOT, 'out', f'{name}.report.json'), 'w'), indent=1)
    print(name, rep)
