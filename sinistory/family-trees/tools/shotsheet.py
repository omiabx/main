import sys
sys.path.insert(0,'/tmp/claude-0/s/071514733516/scratchpad/tools')
import engine as E
from timeline import tl
from PIL import Image, ImageDraw
E.load_vo(['vo2','vo3','vo4','vo4p','vo5','vo6'])
blocks, ev, nfr = E.build_timeline(tl())
rows=[]
for b in blocks:
    if isinstance(b, E.VOBlock):
        for s0,s1,sh in b.shot_ranges:
            if isinstance(sh, E.Footage):
                d=(s1-s0)*sh.speed
                rows.append((f'{b.t_start+s0:.0f}s {sh.ep}', sh.ep, [sh.t0+0.1, sh.t0+d/2, sh.t0+d-0.1]))
W=3; tw,th=320,180
sheet=Image.new('RGB',(tw*W+260, th*len(rows)),(30,30,30))
d=ImageDraw.Draw(sheet)
for i,(lab,ep,ts) in enumerate(rows):
    d.text((4,i*th+80),lab,fill=(255,255,0))
    for j,t in enumerate(ts):
        im=E.src_frame(ep,t); im.thumbnail((tw,th))
        sheet.paste(im,(260+j*tw,i*th))
        d.text((262+j*tw,i*th+2),f'{t:.1f}',fill=(255,255,0))
sheet.save('look/x_shots.jpg',quality=80)
print(len(rows))
