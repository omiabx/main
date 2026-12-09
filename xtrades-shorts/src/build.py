import sys, json, os, importlib, subprocess
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from engine import Video, Renderer, ROOT

MODS = {'01_stop_loss': 'v01_stop_loss', '02_market_cap': 'v02_market_cap', '03_bull_vs_bear': 'v03_bull_vs_bear',
        '04_time_decay': 'v04_time_decay', '05_margin': 'v05_margin'}
TAIL = 1.0  # end card hold after the last word


def make(name, R):
    words = json.load(open(os.path.join(ROOT, 'audio', f'{name}.words.json')))
    dur = float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0',
                                os.path.join(ROOT, 'audio', f'{name}.final.wav')], capture_output=True, text=True).stdout)
    # end card starts with the CTA sentence ("For more beginner lessons")
    i = len(words) - 2
    while not (words[i]['w'].lower() == 'for' and words[i + 1]['w'].lower() == 'more'):
        i -= 1
    cta = words[i]['s'] - 0.05
    v = Video(name, words, round(dur + TAIL, 2), cta)
    importlib.import_module(MODS[name]).build(v, R)
    return v


if __name__ == '__main__':
    name = sys.argv[1]
    R = Renderer()
    v = make(name, R)
    os.makedirs(os.path.join(ROOT, 'preview', name), exist_ok=True)
    times = [float(x) for x in sys.argv[2:]] or [i + 0.5 for i in range(0, int(v.total), 3)]
    for t in times:
        R.still(v, t, os.path.join(ROOT, 'preview', name, f't{t:05.1f}.png'))
    print('total', v.total, 'cta', v.content_end, 'sfx', len(v.sfx), 'scenes', [round(s, 2) for s in v.scene_starts])
