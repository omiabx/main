import sys, glob
from PIL import Image
d = sys.argv[1]; out = sys.argv[2]; cols = int(sys.argv[3]) if len(sys.argv) > 3 else 6
fs = sorted(glob.glob(d + '/*.png'))
w, h = 270, 480
rows = (len(fs) + cols - 1) // cols
sheet = Image.new('RGB', (w * cols, h * rows), 'white')
for i, f in enumerate(fs):
    sheet.paste(Image.open(f).convert('RGB').resize((w, h)), ((i % cols) * w, (i // cols) * h))
sheet.save(out)
