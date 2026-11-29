"""The Sinistory render engine: EDL -> 1080p30 H.264 + mixed audio at -14 LUFS."""
import os, subprocess, json, math, numpy as np, cv2, soundfile as sf, pyloudnorm as pyln
from PIL import Image, ImageDraw, ImageFont, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
SCR = os.path.dirname(HERE)
W, H, FPS, SR = 1920, 1080, 30, 48000
FONT = {k: os.path.join(HERE, 'fonts', v) for k, v in dict(
    anton='Anton-Regular.ttf', type='SpecialElite-Regular.ttf', hand='PermanentMarker-Regular.ttf').items()}
C = dict(navy_c=(18, 24, 43), navy_e=(11, 15, 28), cream_c=(220, 213, 197), cream_e=(176, 171, 157),
         card=(243, 238, 224), ink=(20, 18, 16), red=(199, 35, 36), grey=(116, 109, 93), polaroid=(246, 243, 236))
SRC = {k: os.path.join(SCR, 'eps', 'seg', v) for k, v in dict(
    chum='chum.mp4', strike='strike.mp4', training='training.mp4', bornagain='bornagain.mp4', bummer='bummer.mp4',
    fired='fired.mp4', helpwanted='helpwanted.mp4', naturepants='naturepants.mp4', movie='movie.mkv',
    movie2='movie2.mkv', rail1946='../archival/railstrike1946.mpeg').items()}
# per-source picture geometry: border crop (l,r,t,b) in source px, display aspect, burned captions -> keep top fraction
GEO = dict(default=dict(crop=(8, 8, 2, 2), dar=4 / 3, keep=1.0),
           fired=dict(crop=(4, 4, 0, 0), dar=16 / 9, keep=1.0),
           movie=dict(crop=(0, 0, 0, 0), dar=16 / 9, keep=1.0), movie2=dict(crop=(0, 0, 0, 0), dar=16 / 9, keep=1.0),
           helpwanted=dict(crop=(8, 8, 2, 2), dar=4 / 3, keep=0.72), naturepants=dict(crop=(8, 8, 2, 2), dar=4 / 3, keep=0.72),
           rail1946=dict(crop=(12, 12, 6, 6), dar=4 / 3, keep=1.0))

def geo(src): return GEO.get(src, GEO['default'])

# ---------------------------------------------------------------- backgrounds / texture
_grain = None
def grain(i, amt=7):
    global _grain
    if _grain is None:
        rng = np.random.default_rng(1)
        _grain = [cv2.GaussianBlur(rng.normal(0, 1, (H, W)).astype(np.float32), (0, 0), 0.7) for _ in range(6)]
    return _grain[i % 6] * amt

def radial(c_center, c_edge):
    y, x = np.mgrid[0:H, 0:W].astype(np.float32)
    d = np.sqrt(((x - W / 2) / (W / 2)) ** 2 + ((y - H / 2) / (H / 2)) ** 2) / math.sqrt(2)
    d = np.clip(d, 0, 1) ** 1.4
    a, b = np.array(c_center, np.float32), np.array(c_edge, np.float32)
    return (a * (1 - d[..., None]) + b * d[..., None])
_bg = {}
def bg(kind):
    if kind not in _bg:
        _bg[kind] = radial(C['navy_c'], C['navy_e']) if kind == 'navy' else radial(C['cream_c'], C['cream_e'])
    return _bg[kind]

def font(k, size): return ImageFont.truetype(FONT[k], size)

def ease(p): p = min(max(p, 0), 1); return 1 - (1 - p) ** 3

# ---------------------------------------------------------------- source decoding
def decode(src, t0, dur, out_w, out_h):
    """Yield RGB frames of the source picture (borders and captions cropped) scaled to out_w x out_h."""
    g = geo(src)
    l, r, t, b = g['crop']
    vf = f"crop=iw-{l + r}:ih-{t + b}:{l}:{t}"
    if g['keep'] < 1: vf += f",crop=iw:ih*{g['keep']}:0:0"
    vf += f",scale={out_w}:{out_h}:flags=lanczos,setsar=1,fps={FPS}"
    cmd = ['ffmpeg', '-v', 'error', '-ss', f'{t0:.3f}', '-i', SRC[src], '-t', f'{dur + 0.2:.3f}', '-vf', vf,
           '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-']
    p = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL)
    n = out_w * out_h * 3; last = None
    try:
        while True:
            buf = p.stdout.read(n)
            if len(buf) < n: break
            last = np.frombuffer(buf, np.uint8).reshape(out_h, out_w, 3); yield last
        p.wait()
        while last is not None: yield last  # pad if source ran short
    finally:
        if p.poll() is None: p.kill()
        p.stdout.close(); p.wait()

def src_aspect(src):
    g = geo(src); return g['dar'] / g['keep'] if g['keep'] < 1 else g['dar']

def still(src, t, w=None):
    a = src_aspect(src); w = w or 1280; h = int(round(w / a / 2) * 2)
    return next(decode(src, t, 0.1, w, h))

# ---------------------------------------------------------------- shot renderers (each returns a frame generator)
def shot_clip(s, nframes):
    """mode fill: cover 16:9 with slow push; mode pillar: full picture centred on black."""
    src, mode = s['src'], s.get('mode', 'fill')
    a = src_aspect(src)
    z0, z1 = s.get('z', (1.0, 1.06 if mode == 'fill' else 1.0))
    fy = s.get('fy', 0.5); fx = s.get('fx', 0.5)
    if mode == 'pillar':
        ph = H; pw = int(round(H * a / 2) * 2)
        if pw > W: pw = W; ph = int(round(W / a / 2) * 2)
        gen = decode(src, s['in'], nframes / FPS, pw, ph)
        for i in range(nframes):
            f = next(gen); fr = np.zeros((H, W, 3), np.uint8)
            y0 = (H - ph) // 2; x0 = (W - pw) // 2; fr[y0:y0 + ph, x0:x0 + pw] = f; yield fr
        return
    zmax = max(z0, z1)
    if a >= W / H: bh = int(H * zmax); bw = int(round(bh * a))
    else: bw = int(W * zmax); bh = int(round(bw / a))
    bw += bw % 2; bh += bh % 2
    gen = decode(src, s['in'], (0.1 if s.get('freeze') else nframes / FPS), bw, bh)
    frz = next(gen).copy() if s.get('freeze') else None
    if frz is not None: gen.close()
    circ = s.get('circle')
    for i in range(nframes):
        f = frz.copy() if frz is not None else next(gen); p = i / max(1, nframes - 1); z = z0 + (z1 - z0) * p
        for cc in (circ if isinstance(circ, list) else ([circ] if circ else [])):
            if i / FPS < cc['t']: continue
            q = ease((i / FPS - cc['t']) / 0.45)
            c = (int(cc['cx'] * bw), int(cc['cy'] * bh)); ax = (int(cc['rx'] * bw), int(cc['ry'] * bh))
            f = np.ascontiguousarray(f.copy())
            cv2.ellipse(f, c, ax, cc.get('ang', -4), -200, -200 + 380 * q, (199, 35, 36), max(4, bw // 170), cv2.LINE_AA)
        cw = W * zmax / z; ch = H * zmax / z
        cw = min(cw, bw); ch = min(ch, bh)
        x = (bw - cw) * fx; y = (bh - ch) * fy
        M = np.float32([[W / cw, 0, -x * W / cw], [0, H / ch, -y * H / ch]])
        yield cv2.warpAffine(f, M, (W, H), flags=cv2.INTER_AREA if z < 1.2 else cv2.INTER_CUBIC)

def rotated_card(img, angle, shadow=True):
    """Rotate an RGBA card and add a soft drop shadow; returns RGBA."""
    pad = 60
    canvas = Image.new('RGBA', (img.width + pad * 2, img.height + pad * 2), (0, 0, 0, 0))
    if shadow:
        sh = Image.new('RGBA', canvas.size, (0, 0, 0, 0))
        ImageDraw.Draw(sh).rectangle([pad + 10, pad + 16, pad + img.width + 10, pad + img.height + 16], fill=(0, 0, 0, 150))
        sh = sh.filter(ImageFilter.GaussianBlur(16)); canvas.alpha_composite(sh)
    canvas.alpha_composite(img, (pad, pad))
    return canvas.rotate(angle, resample=Image.BICUBIC, expand=True)

def paste_scaled(base, rgba, cx, cy, scale):
    """Alpha-composite rgba (PIL) onto base (float32 HxWx3) centred at cx,cy with scale."""
    if scale != 1: rgba = rgba.resize((max(1, int(rgba.width * scale)), max(1, int(rgba.height * scale))), Image.BICUBIC)
    arr = np.asarray(rgba).astype(np.float32); x0 = int(cx - rgba.width / 2); y0 = int(cy - rgba.height / 2)
    xs, ys = max(0, x0), max(0, y0); xe, ye = min(W, x0 + rgba.width), min(H, y0 + rgba.height)
    if xe <= xs or ye <= ys: return
    sub = arr[ys - y0:ye - y0, xs - x0:xe - x0]; al = sub[..., 3:4] / 255
    base[ys:ye, xs:xe] = base[ys:ye, xs:xe] * (1 - al) + sub[..., :3] * al

def pushpin(d, x, y, r=17):
    d.ellipse([x - r + 3, y - r + 5, x + r + 3, y + r + 5], fill=(0, 0, 0, 90))
    d.ellipse([x - r, y - r, x + r, y + r], fill=(196, 30, 36, 255))
    d.ellipse([x - r * 0.45 - 3, y - r * 0.45 - 4, x - r * 0.05, y - r * 0.05 - 3], fill=(255, 150, 150, 230))

def shot_polaroid(s, nframes):
    photo = Image.fromarray(still(s['src'], s['t'], 1180)).convert('RGBA')
    ph_w, ph_h = 1180, int(1180 * 9 / 16)
    photo = photo.crop((0, (photo.height - ph_h) // 2, ph_w, (photo.height - ph_h) // 2 + ph_h)) if photo.height > ph_h else photo.resize((ph_w, ph_h))
    m = 36; cap_h = 130
    card = Image.new('RGBA', (ph_w + m * 2, ph_h + m + cap_h), C['polaroid'] + (255,))
    card.alpha_composite(photo, (m, m))
    d = ImageDraw.Draw(card); f = font('hand', 46)
    bb = d.textbbox((0, 0), s['caption'], font=f)
    d.text(((card.width - bb[2]) / 2, ph_h + m + (cap_h - bb[3]) / 2 - 6), s['caption'], font=f, fill=C['ink'] + (255,))
    pushpin(d, card.width // 2, 22)
    card = rotated_card(card, s.get('angle', 2.5))
    base0 = bg('navy')
    for i in range(nframes):
        t = i / FPS; fr = base0.copy()
        sc = 0.95 * (1.06 - 0.06 * ease(t / 0.35)) * (1 + 0.035 * i / max(1, nframes))
        paste_scaled(fr, card, W / 2, H / 2 + 6, sc)
        fr += grain(i)[..., None]; yield np.clip(fr, 0, 255).astype(np.uint8)

def text_img(text, f, fill, pad=4):
    bb = f.getbbox(text); im = Image.new('RGBA', (bb[2] + pad * 2, bb[3] + pad * 2), (0, 0, 0, 0))
    ImageDraw.Draw(im).text((pad, pad), text, font=f, fill=fill); return im

def shot_contract(s, nframes):
    """Cream contract slip on navy; typed lines; red 'LOST' marker slam."""
    cw, chh = 1100, 560
    lines = s['lines']; typed_at = s.get('type_t', 0.35); cps = s.get('cps', 26); stamp_t = s.get('stamp_t', 1e9)
    head = text_img(s['title'], font('anton', 92), C['ink'] + (255,))
    ft = font('type', 44)
    mark = text_img(s['stamp'], font('hand', 170), C['red'] + (255,)).rotate(-9, resample=Image.BICUBIC, expand=True) if s.get('stamp') else None
    cw, chh = s.get('size', (cw, chh)); ft = font('type', s.get('fs', 44)); lh = s.get('lh', 78)
    base0 = bg('navy')
    for i in range(nframes):
        t = i / FPS; fr = base0.copy()
        card = Image.new('RGBA', (cw, chh), C['card'] + (255,)); d = ImageDraw.Draw(card)
        card.alpha_composite(head, (70, 50)); d.line([(76, 175), (cw - 76, 175)], fill=C['ink'] + (255,), width=4)
        nch = int(max(0, t - typed_at) * cps); y = 220
        for ln in lines:
            shown = ln[:max(0, nch)]; nch -= len(ln) + 3
            d.text((78, y), shown, font=ft, fill=(40, 36, 32, 255)); y += lh
        rc = rotated_card(card, s.get('angle', -2.0))
        sc = 0.98 + 0.02 * ease(t / 0.3) + 0.02 * t / (nframes / FPS)
        paste_scaled(fr, rc, W / 2, H / 2 + 10, sc)
        if mark is not None and t >= stamp_t:
            p = ease((t - stamp_t) / 0.12); paste_scaled(fr, mark, W / 2 + 250, H / 2 + 150, 1.45 - 0.45 * p)
        fr += grain(i)[..., None]; yield np.clip(fr, 0, 255).astype(np.uint8)


def card_canvas(w, h, color=None):
    return Image.new('RGBA', (w, h), (color or C['card']) + (255,))

def marker_line(d, x0, x1, y, prog, width=7, seed=0):
    rng = np.random.default_rng(seed); n = 24
    xs = np.linspace(x0, x0 + (x1 - x0) * prog, n); ys = y + np.cumsum(rng.normal(0, 0.7, n))
    if prog > 0.01: d.line(list(zip(xs, ys)), fill=C['red'] + (255,), width=width, joint='curve')

def finish(fr, i):
    fr = fr + grain(i)[..., None]; return np.clip(fr, 0, 255).astype(np.uint8)

def shot_partcard(s, nframes):
    """Cream paper: 'PART N' typewriter + Anton headline + red marker underline (matches reference)."""
    base = bg('cream'); top = text_img(s['label'], font('type', 54), C['grey'] + (255,))
    fs = 150; head = text_img(s['title'], font('anton', fs), C['ink'] + (255,))
    while head.width > W - 220: fs -= 8; head = text_img(s['title'], font('anton', fs), C['ink'] + (255,))
    for i in range(nframes):
        t = i / FPS; fr = base.copy(); sc = 1.035 - 0.035 * ease(t / 0.4) + 0.012 * t
        paste_scaled(fr, top, W / 2, H / 2 - head.height / 2 - 70, sc)
        paste_scaled(fr, head, W / 2, H / 2 + 10, sc)
        ul = Image.new('RGBA', (W, 40), (0, 0, 0, 0)); d = ImageDraw.Draw(ul)
        marker_line(d, (W - head.width) / 2 + 10, (W + head.width) / 2 - 10, 18, ease((t - 0.35) / 0.4), 9, 3)
        paste_scaled(fr, ul, W / 2, H / 2 + head.height / 2 + 26, sc)
        yield finish(fr, i)

def tally_marks(d, x, y, n, f, color):
    s = '|' * (n % 5); groups = n // 5
    d.text((x, y), ('卌 ' * 0) + s if n else '', font=f, fill=color)

def shot_tally(s, nframes):
    """Lined notebook page: LEFT | CAME BACK with red marker numbers; newest value lands at t=0.3."""
    pw, ph = 1100, 760; base = bg('navy')
    def page(lv, rv, q):
        im = card_canvas(pw, ph, (247, 244, 232)); d = ImageDraw.Draw(im)
        for y in range(150, ph, 62): d.line([(0, y), (pw, y)], fill=(150, 185, 215, 255), width=2)
        d.line([(90, 0), (90, ph)], fill=(220, 120, 120, 255), width=3)
        d.line([(pw / 2 + 40, 110), (pw / 2 + 40, ph - 40)], fill=C['ink'] + (255,), width=4)
        fh = font('anton', 72)
        for txt, cx in (('LEFT', pw * 0.30), ('CAME BACK', pw * 0.76)):
            bb = d.textbbox((0, 0), txt, font=fh); d.text((cx - bb[2] / 2, 40), txt, font=fh, fill=C['ink'] + (255,))
        fm = ImageFont.truetype(os.path.join(HERE, 'fonts', 'CaveatBrush-Regular.ttf'), 300)
        for val, cx, new in ((lv, pw * 0.30, s.get('new_left', True)), (rv, pw * 0.76, s.get('new_right', True))):
            if val is None: continue
            a = 255 if not new else int(255 * q)
            bb = d.textbbox((0, 0), str(val), font=fm); d.text((cx - bb[2] / 2, 250), str(val), font=fm, fill=C['red'] + (a,))
        return rotated_card(im, s.get('angle', -1.5))
    old = page(s.get('prev_left'), s.get('prev_right'), 1.0) if 'prev_left' in s else None
    for i in range(nframes):
        t = i / FPS; fr = base.copy(); q = ease((t - 0.25) / 0.12)
        pg = page(s['left'], s['right'], q) if q > 0 or old is None else old
        paste_scaled(fr, pg, W / 2, H / 2 + 8, 1.0 + 0.02 * t)
        yield finish(fr, i)

def shot_tags(s, nframes):
    """Price tags pinned to navy board, each appearing at its own time with a small drop."""
    base = bg('navy'); built = []
    for k, tg in enumerate(s['tags']):
        im = card_canvas(620, 330); d = ImageDraw.Draw(im)
        fa = font('anton', 120 if len(tg['big']) < 8 else 84)
        bb = d.textbbox((0, 0), tg['big'], font=fa); d.text(((620 - bb[2]) / 2, 50), tg['big'], font=fa, fill=C['ink'] + (255,))
        ft = font('type', 30); bb = d.textbbox((0, 0), tg['small'], font=ft); d.text(((620 - bb[2]) / 2, 250), tg['small'], font=ft, fill=(60, 55, 50, 255))
        d.ellipse([290, 14, 330, 54], fill=(0, 0, 0, 0), outline=(150, 140, 120, 255), width=4)
        pushpin(d, 310, 34, 15)
        built.append(rotated_card(im, tg.get('angle', 0)))
    pos = [(W * 0.28, H * 0.29), (W * 0.72, H * 0.29), (W * 0.28, H * 0.72), (W * 0.72, H * 0.72)]
    for i in range(nframes):
        t = i / FPS; fr = base.copy()
        for k, tg in enumerate(s['tags']):
            if t >= tg['t']:
                q = ease((t - tg['t']) / 0.18); paste_scaled(fr, built[k], pos[k][0], pos[k][1] - 30 * (1 - q), 0.92 + 0.08 * q)
        yield finish(fr, i)

def shot_slips(s, nframes):
    """Two typed slips on navy; optional red marker check marks landing at given times."""
    base = bg('navy'); slips = []
    for k, txt in enumerate(s['texts']):
        im = card_canvas(1300, 190); d = ImageDraw.Draw(im); fa = font('anton', 92)
        d.text((60, 40), f"{k + 1}.  {txt}", font=fa, fill=C['ink'] + (255,)); slips.append(rotated_card(im, (-1.2, 1.0)[k]))
    chk = text_img('✓', ImageFont.truetype(os.path.join(HERE, 'fonts', 'PermanentMarker-Regular.ttf'), 10), C['red'] + (255,))
    for i in range(nframes):
        t = i / FPS; fr = base.copy()
        for k in range(len(slips)):
            at = s.get('show', [0, 0])[k]
            if t >= at:
                q = ease((t - at) / 0.2); paste_scaled(fr, slips[k], W / 2 - 60, H * (0.33, 0.67)[k] - 25 * (1 - q), 0.95 + 0.05 * q)
            ct = s.get('checks', [None, None])[k]
            if ct is not None and t >= ct:
                q = ease((t - ct) / 0.25); ov = Image.new('RGBA', (260, 220), (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
                pts = [(30, 120), (95, 190), (240, 20)]; n = q * 2
                seg = [pts[0], (pts[0][0] + (pts[1][0] - pts[0][0]) * min(1, n), pts[0][1] + (pts[1][1] - pts[0][1]) * min(1, n))]
                d.line(seg, fill=C['red'] + (255,), width=22, joint='curve')
                if n > 1: d.line([pts[1], (pts[1][0] + (pts[2][0] - pts[1][0]) * (n - 1), pts[1][1] + (pts[2][1] - pts[1][1]) * (n - 1))], fill=C['red'] + (255,), width=22, joint='curve')
                paste_scaled(fr, ov, W / 2 + 660, H * (0.33, 0.67)[k] - 10, 1.0)
        yield finish(fr, i)

def shot_black(s, nframes):
    for i in range(nframes): yield np.zeros((H, W, 3), np.uint8)

def shot_contract2(s, nframes):
    """Typed card (generic): title + typed lines, optional stamp. Width adapts."""
    return shot_contract(s, nframes)

SHOTS = dict(clip=shot_clip, polaroid=shot_polaroid, contract=shot_contract, typed=shot_contract, partcard=shot_partcard, tally=shot_tally, tags=shot_tags, slips=shot_slips, black=shot_black)

# ---------------------------------------------------------------- overlays
def tag_overlay(fr, text, t_rel, dur):
    """Lower-left episode tag: black box + white typewriter caps (matches reference)."""
    a = min(1, t_rel / 0.2, max(0, (dur - t_rel) / 0.2))
    if a <= 0: return fr
    f = font('type', 31); bb = f.getbbox(text)
    bw, bh = bb[2] + 64, 66; x0, y0 = 52, H - 52 - bh
    im = Image.new('RGBA', (bw, bh), (24, 24, 24, int(235 * a))); d = ImageDraw.Draw(im)
    d.text((32, (bh - bb[3]) / 2 - 2), text, font=f, fill=(238, 236, 230, int(255 * a)))
    out = fr.astype(np.float32); paste_scaled(out, im, x0 + bw / 2, y0 + bh / 2, 1)
    return out.astype(np.uint8)

# ---------------------------------------------------------------- audio
def load_audio(path, t0=0.0, dur=None):
    cmd = ['ffmpeg', '-v', 'error', '-ss', f'{t0:.3f}', '-i', path] + (['-t', f'{dur:.3f}'] if dur else []) + \
          ['-ac', '2', '-ar', str(SR), '-f', 'f32le', '-']
    return np.frombuffer(subprocess.run(cmd, capture_output=True).stdout, np.float32).reshape(-1, 2).copy()

def fade(x, ms=12):
    n = min(len(x) // 2, int(SR * ms / 1000))
    if n > 0: r = np.linspace(0, 1, n)[:, None]; x[:n] *= r; x[-n:] *= r[::-1]
    return x

METER = pyln.Meter(SR)
def lufs(x):
    try: return METER.integrated_loudness(x)
    except Exception: return -70

def mix(edl, total):
    out = np.zeros((int(total * SR) + SR, 2), np.float32)
    vo_target = -16.0
    for a in edl['audio']:
        x = fade(load_audio(a['path'], a['in'], a['out'] - a['in']), a.get('fade_ms', 12))
        L = lufs(x) if len(x) > SR * 0.5 else -20
        tgt = vo_target if a['kind'] == 'vo' else vo_target + a.get('rel_db', -1.0)
        g = 10 ** ((tgt - L) / 20) if L > -60 else 1.0
        s = int(a['at'] * SR); out[s:s + len(x)] += x[:len(out) - s] * g
    for e in edl['sfx']:
        x, sr = sf.read(os.path.join(HERE, 'sfx', e['name'] + '.wav'), dtype='float32')
        g = 10 ** (e.get('db', -14) / 20); s = int(e['at'] * SR); out[s:s + len(x)] += x[:len(out) - s] * g
    return out[:int(total * SR)]

def measure(path):
    r = subprocess.run(['ffmpeg', '-hide_banner', '-i', path, '-af', 'ebur128=peak=true', '-f', 'null', '-'],
                       capture_output=True, text=True).stderr
    s = r[r.rfind('Summary:'):]
    I = float(s.split('I:')[1].split('LUFS')[0]); tp = float(s.split('Peak:')[1].split('dBFS')[0])
    return I, tp

def master(x, path, target=-14.0, tp_ceiling=-1.0):
    """Gain to target integrated loudness, brickwall limiter below the true-peak ceiling, re-measure and trim."""
    tmp = path + '.pre.wav'; sf.write(tmp, x, SR, subtype='FLOAT')
    I0, _ = measure(tmp); g = target - I0; lim = 10 ** ((tp_ceiling - 1.0) / 20)
    for _ in range(4):
        af = f"volume={g:.3f}dB,alimiter=limit={lim:.4f}:attack=1:release=80:level=false:asc=1,aresample=192000,aresample=48000"
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', tmp, '-af', af, '-c:a', 'pcm_s24le', path], check=True)
        I, tp = measure(path)
        if abs(I - target) <= 0.05 and tp <= tp_ceiling: break
        g += target - I
        if tp > tp_ceiling: lim *= 10 ** ((tp_ceiling - tp - 0.1) / 20)
    os.remove(tmp); return dict(input_i=I0, output_i=I, output_tp=tp, gain_db=g)

# ---------------------------------------------------------------- main render
def render(edl, out_path):
    total = edl['duration']; nfr = int(round(total * FPS))
    enc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS),
                            '-i', '-', '-c:v', 'libx264', '-preset', 'medium', '-crf', '19', '-pix_fmt', 'yuv420p',
                            '-profile:v', 'high', '-movflags', '+faststart', out_path + '.video.mp4'], stdin=subprocess.PIPE)
    shots = sorted(edl['shots'], key=lambda s: s['at'])
    fi = 0
    for k, s in enumerate(shots):
        end = shots[k + 1]['at'] if k + 1 < len(shots) else total
        n = int(round(end * FPS)) - int(round(s['at'] * FPS))
        gen = SHOTS[s['type']](s, n)
        for j in range(n):
            fr = next(gen); t = (fi) / FPS
            if j == n - 1: gen.close()
            for o in edl.get('tags', []):
                if o['at'] <= t < o['at'] + o['dur']: fr = tag_overlay(fr, o['text'], t - o['at'], o['dur'])
            enc.stdin.write(np.ascontiguousarray(fr).tobytes()); fi += 1
    while fi < nfr: enc.stdin.write(np.zeros((H, W, 3), np.uint8).tobytes()); fi += 1
    enc.stdin.close(); enc.wait()
    audio = mix(edl, total); wav = out_path + '.mix.wav'; m = master(audio, wav)
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', out_path + '.video.mp4', '-i', wav, '-map', '0:v', '-map', '1:a',
                    '-c:v', 'copy', '-c:a', 'aac', '-b:a', '320k', '-ar', '48000', '-shortest', '-movflags', '+faststart', out_path], check=True)
    for _ in range(3):  # trim for AAC encoder drift, measured on the delivered file
        I, tp = measure(out_path)
        if abs(I + 14.0) <= 0.05 and tp <= -1.0: break
        d = -14.0 - I - (0.15 if tp > -1.0 else 0)
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', out_path + '.video.mp4', '-i', wav, '-map', '0:v', '-map', '1:a',
                        '-c:v', 'copy', '-af', f'volume={m.setdefault("trim", 0) + d:.3f}dB', '-c:a', 'aac', '-b:a', '320k', '-ar', '48000',
                        '-shortest', '-movflags', '+faststart', out_path], check=True)
        m['trim'] += d
    m['final_i'], m['final_tp'] = measure(out_path)
    os.remove(out_path + '.video.mp4'); os.remove(wav)
    return m
