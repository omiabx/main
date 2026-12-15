import sys; sys.path.insert(0,'.')
from videos import *
from PIL import Image
key=sys.argv[1]
v=BUILDERS[key]()
ts=[float(x) for x in sys.argv[2:]] if len(sys.argv)>2 else None
if not ts:
    ts=[]
    starts=[s[0] for s in v.scenes]+[v.end_t]
    for a,b in zip(starts[:-1],starts[1:]): ts.append(b-0.15)
    ts.append(v.end_t+1.2)
ims=[]
for i,t in enumerate(ts):
    p=f'/tmp/claude-0/s/859803441216/scratchpad/work/st_{key}_{i}.png'; still(v.draw,t,p); ims.append(Image.open(p).convert('RGB').resize((360,640)))
sheet=Image.new('RGB',(360*min(5,len(ims)),640*((len(ims)+4)//5)),'white')
for i,im in enumerate(ims): sheet.paste(im,((i%5)*360,(i//5)*640))
sheet.save(f'sheet_{key}.png'); print(key, 'dur',round(v.dur,2),'end',round(v.end_t,2),'ts',[round(x,1) for x in ts])
