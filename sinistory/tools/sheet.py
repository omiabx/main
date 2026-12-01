# sheet.py <out.jpg> <ID> [ID...] : stack verify/frames/<ID>.jpg strips with labels
import sys
from PIL import Image, ImageDraw, ImageFont
F="/home/user/main/sinistory/criminals/verify/frames/"
ims=[Image.open(F+i+".jpg") for i in sys.argv[2:]]
W=max(i.width for i in ims); H=sum(i.height for i in ims)
out=Image.new("RGB",(W,H)); y=0
try: font=ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",26)
except: font=ImageFont.load_default()
for idx,im in zip(sys.argv[2:],ims):
    out.paste(im,(0,y)); d=ImageDraw.Draw(out); d.rectangle([0,y,90,y+34],fill="black"); d.text((6,y+3),idx,fill="yellow",font=font); y+=im.height
out.save(sys.argv[1],quality=80)
