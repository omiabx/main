"""Build storyboard sheet: one frame per scene + timing, VO text and on-screen text. Usage: storyboard.py <short> <title>"""
import json, subprocess, sys, os, textwrap
from PIL import Image, ImageDraw, ImageFont
short, title = sys.argv[1], sys.argv[2]
R = os.path.dirname(os.path.abspath(__file__)) + '/..'
ev = json.load(open(f'{R}/build/events_{short}.json')); words = json.load(open(f'{R}/vo/vo_{short}.words.json'))
dur = float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', f'{R}/vo/vo_{short}.mp3'], capture_output=True, text=True).stdout)
cuts = sorted({e['t'] for e in ev if e['type'] == 'cut'})
ends = cuts[1:] + [dur]
shots = [min(e - 0.3, s + 3.0) if i == len(cuts) - 1 else e - 0.3 for i, (s, e) in enumerate(zip(cuts, ends))]
fdir = f'{R}/build/sb_{short}'
subprocess.run(['node', f'{R}/engine/render.js', short, 'frames', fdir] + [f'{t:.2f}' for t in shots], check=True, capture_output=True)
mono = lambda s: ImageFont.truetype(f'{R}/engine/fonts/SpaceMono.ttf', s); bold = lambda s: ImageFont.truetype(f'{R}/engine/fonts/SpaceMono-Bold.ttf', s)
CW, CH, CAP, COLS = 360, 640, 300, 4
rows = (len(cuts) + COLS - 1) // COLS
sheet = Image.new('RGB', (COLS * (CW + 24) + 24, 110 + rows * (CH + CAP + 24)), (14, 16, 17)); d = ImageDraw.Draw(sheet)
d.text((24, 22), title, font=bold(30), fill=(124, 240, 106)); d.text((24, 66), f'{dur:.1f}s · {len(cuts)} scenes · frame shown = end of each scene', font=mono(18), fill=(138, 147, 141))
for i, (s, e, shot) in enumerate(zip(cuts, ends, shots)):
    x = 24 + (i % COLS) * (CW + 24); y = 110 + (i // COLS) * (CH + CAP + 24)
    im = Image.open(f'{fdir}/f_{shot:.2f}.png').convert('RGB').resize((CW, CH)); sheet.paste(im, (x, y))
    d.rectangle([x, y + int(CH * 0.75), x + CW, y + CH], outline=(255, 82, 82)); d.text((x + 6, y + int(CH * 0.75) + 4), 'SHORTS UI ZONE', font=mono(12), fill=(255, 82, 82))
    ty = y + CH + 8
    d.text((x, ty), f'S{i+1}  {int(s//60)}:{s%60:04.1f} to {int(e//60)}:{e%60:04.1f}', font=bold(17), fill=(217, 222, 217)); ty += 26
    vo = ' '.join(w['w'] for w in words if s - 0.05 <= w['s'] < e - 0.05)
    for ln in textwrap.wrap('VO: ' + vo, 40)[:7]: d.text((x, ty), ln, font=mono(14), fill=(170, 178, 172)); ty += 19
    ty += 6
    labels = [t['text'] for t in ev if t['type'] == 'text' and s - 0.05 <= t['t'] < e]
    if i == len(cuts) - 1: labels = ['logo', 'FREE XTRADES SERVER', 'LINK IN CAPTION ↓', 'NOT FINANCIAL ADVICE']
    for ln in textwrap.wrap('ON SCREEN: ' + '  |  '.join(labels), 40)[:6]: d.text((x, ty), ln, font=mono(14), fill=(77, 163, 255)); ty += 19
out = f'{R}/storyboards/storyboard_{short}.png'; os.makedirs(os.path.dirname(out), exist_ok=True); sheet.save(out); print(out)
