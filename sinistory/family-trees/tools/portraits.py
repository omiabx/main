import sys, io, subprocess
sys.path.insert(0, '/tmp/claude-0/s/071514733516/scratchpad/tools')
from PIL import Image
ROOT='/tmp/claude-0/s/071514733516/scratchpad'
P = {
 'plankton': ('karensbaby', 733.0, (304, 90, 604, 390)),
 'karen': ('karensbaby', 677.6, (380, 10, 680, 310)),
 'chip': ('karensbaby', 727.6, (406, 180, 646, 420)),
 'krabs': ('onecoarse', 241.0, (60, 150, 260, 350)),
 'pearl': ('onecoarse', 241.0, (360, 0, 640, 280)),
 'spongebob': ('krustylove', 65.0, (35, 70, 365, 400)),
 'margaret': ('sheldon_cc', 117.5, (172, 160, 492, 480)),
 'harold': ('sheldon_cc', 117.5, (520, 60, 940, 480)),
 'squidward': ('patrickgame', 475.5, (370, 60, 650, 340)),
 'mrspuff': ('krustylove', 74.5, (50, 0, 350, 300)),
 'pufflamp': ('krustylove', 86.5, (57, 23, 377, 343)),
 'mamakrabs': ('enemyinlaw', 579.5, (420, 50, 640, 270)),
 'cashina': ('marriedmoney', 800.0, (250, 72, 550, 372)),
 'karenball': ('dunces', 772.5, (47, 30, 387, 370)),
 'emilp': ('singlecell', 644.5, (137, 20, 497, 380)),
 'chipatm': ('karensbaby', 1297.0, (548, 126, 828, 406)),
 'chipteen': ('karensbaby', 937.5, (552, 70, 812, 330)),
 'gary': ('ruleofdumb', 637.0, (120, 53, 480, 413)),
 'patrick': ('ruleofdumb', 116.6, (100, 20, 480, 400)),
 'herb': ('ruleofdumb', 114.3, (170, 200, 370, 400)),
 'margie': ('ruleofdumb', 114.3, (300, 200, 500, 400)),
 'sluggo': ('ruleofdumb', 114.3, (0, 260, 200, 460)),
 'billybob': ('ruleofdumb', 113.6, (150, 250, 370, 470)),
 'amoeba': ('ruleofdumb', 109.5, (165, 50, 365, 250)),
 'squidina': ('witch_cc', 256.0, (200, 200, 500, 500)),
 'agnes': ('witch_cc', 304.0, (512, 40, 872, 400)),
 'bunny': ('witch_cc', 256.0, (480, 100, 800, 420)),
 'cecil': ('witch_cc', 270.0, (327, 60, 687, 420)),
 'plankrab': ('krustybucket', 155.0, (382, 94, 682, 394)),
 'sheldon': ('sheldon_cc', 133.0, (353, 60, 713, 420)),
}
_cache = {}
def frame(ep, t):
    k = (ep, t)
    if k not in _cache:
        raw = subprocess.run(['ffmpeg','-v','error','-ss',f'{t:.3f}','-i',f'{ROOT}/footage/{ep}.mp4','-frames:v','1',
            '-vf','scale=trunc(iw*sar/2)*2:ih,setsar=1','-f','image2pipe','-vcodec','png','-'],capture_output=True).stdout
        _cache[k] = Image.open(io.BytesIO(raw)).convert('RGB')
    return _cache[k]
def portrait(key):
    ep, t, box = P[key]
    return frame(ep, t).crop(box)
if __name__ == '__main__':
    keys = list(P)
    W = 8
    sheet = Image.new('RGB', (W * 200, 220 * ((len(keys) + W - 1) // W)), (40, 40, 40))
    from PIL import ImageDraw
    d = ImageDraw.Draw(sheet)
    for i, k in enumerate(keys):
        im = portrait(k).resize((200, 200))
        sheet.paste(im, ((i % W) * 200, (i // W) * 220))
        d.text(((i % W) * 200 + 4, (i // W) * 220 + 202), k, fill=(255, 255, 0))
    sheet.save(f'{ROOT}/look/portraits.jpg', quality=85)
