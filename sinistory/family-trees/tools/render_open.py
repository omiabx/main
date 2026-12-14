"""Stage 3: cold-open style test render."""
import sys, subprocess, math, json
import numpy as np, cv2
from PIL import Image, ImageDraw
sys.path.insert(0, '/tmp/claude-0/s/071514733516/scratchpad/tools')
import kit as K
import sfx as S

ROOT = K.ROOT
FT = f'{ROOT}/footage'
OUT = f'{ROOT}/s3'
W, H, FPS, SR = K.W, K.H, K.FPS, S.SR
PREVIEW = '--preview' in sys.argv

# ------------------------------------------------------------------ audio helpers
def load_audio(path, t0=None, dur=None):
    cmd = ['ffmpeg', '-v', 'error']
    if t0 is not None:
        cmd += ['-ss', f'{t0:.3f}']
    cmd += ['-i', path]
    if dur is not None:
        cmd += ['-t', f'{dur:.3f}']
    cmd += ['-ac', '1', '-ar', str(SR), '-f', 'f32le', '-']
    a = np.frombuffer(subprocess.run(cmd, capture_output=True).stdout, np.float32).copy()
    f = int(0.012 * SR)
    if len(a) > 2 * f:
        a[:f] *= np.linspace(0, 1, f)
        a[-f:] *= np.linspace(1, 0, f)
    return a


def speech_rms(a):
    fr = int(0.05 * SR)
    n = len(a) // fr
    r = np.sqrt((a[:n * fr].reshape(n, fr) ** 2).mean(1) + 1e-12)
    th = r.max() * 10 ** (-30 / 20)
    return float(np.sqrt((r[r > th] ** 2).mean()))


VO = load_audio(f'{OUT}/vo_open.mp3')
VO_RMS = speech_rms(VO)


def vo_chunk(a, b):
    x = VO[int(a * SR):int(b * SR)].copy()
    f = int(0.02 * SR)
    x[:f] *= np.linspace(0, 1, f)
    x[-f:] *= np.linspace(1, 0, f)
    return x


def clip_audio(ep, t0, dur, trim_db=-1.0):
    a = load_audio(f'{FT}/{ep}.mp4', t0, dur)
    return a * (VO_RMS / speech_rms(a)) * 10 ** (trim_db / 20)


# ------------------------------------------------------------------ video helpers
def read_frames(path, t0, dur):
    probe = subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v', '-show_entries', 'stream=width,height',
                            '-of', 'csv=p=0', path], capture_output=True, text=True).stdout.strip().split(',')
    sw, sh = int(probe[0]), int(probe[1])
    n = int(round(dur * FPS))
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-ss', f'{t0:.3f}', '-i', path, '-t', f'{dur + 0.2:.3f}',
                          '-vf', f'fps={FPS}', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], stdout=subprocess.PIPE)
    last = None
    for i in range(n):
        buf = p.stdout.read(sw * sh * 3)
        if len(buf) == sw * sh * 3:
            last = np.frombuffer(buf, np.uint8).reshape(sh, sw, 3)
        yield last
    p.stdout.close()
    p.wait()


def fit169(fr, z=1.0, cy=None, cx=None):
    sh, sw = fr.shape[:2]
    cw = sw if sw * 9 / 16 <= sh else sh * 16 / 9
    ch = cw * 9 / 16
    cx = sw / 2 if cx is None else cx
    cy = sh / 2 if cy is None else cy
    cy = min(max(cy, ch / 2 / z), sh - ch / 2 / z)
    s = W / cw * z
    M = np.float32([[s, 0, W / 2 - s * cx], [0, s, H / 2 - s * cy]])
    return cv2.warpAffine(fr, M, (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT).astype(np.float32)


# ------------------------------------------------------------------ timeline
class Seg:
    def __init__(self, dur):
        self.dur = dur
        self.audio = []  # (local_t, array)

    def add(self, t, a):
        self.audio.append((t, a))
        return self


def footage_seg(ep, t0, dur, z0=1.0, z1=1.05, cy=None, tagtxt=None, sound=True, flash=False, hold=0.0, extra=None, fade_out=0.0):
    seg = Seg(dur + hold)
    if sound:
        seg.add(0, clip_audio(ep, t0, dur))
    tag_spr = K.to_sprite(K.tag(tagtxt)) if tagtxt else None

    def frames():
        last = None
        n = int(round(seg.dur * FPS))
        it = read_frames(f'{FT}/{ep}.mp4', t0, dur)
        for i in range(n):
            t = i / FPS
            if t < dur:
                fr = next(it, None)
                last = fr if fr is not None else last
            p = min(t, dur) / max(dur, 1e-3)
            c = fit169(last, z0 + (z1 - z0) * p, cy=cy)
            if tag_spr is not None:
                k = K.ease_out((t - 0.25) / 0.35)
                th, tw = tag_spr.shape[:2]
                K.place(c, tag_spr, 40 + tw / 2 - (1 - k) * 60, 1040 - th / 2, alpha=k)
            if extra:
                c = extra(c, t)
            if flash and t < 0.22:
                c = c + (255 - c) * (1 - t / 0.22) * 0.85
            if fade_out and t > seg.dur - fade_out:
                c = c * max(0.0, (seg.dur - t) / fade_out)
            yield c
    seg.frames = frames
    return seg


# multi-shot muted footage under VO
def multi_footage(shots, dur, extra=None, flash=False, fade_out=0.0):
    """shots: list of (local_start, ep, src_t0, z0, z1, cy, tagtxt)."""
    seg = Seg(dur)
    tags = {i: K.to_sprite(K.tag(s[6])) for i, s in enumerate(shots) if s[6]}

    def frames():
        n = int(round(dur * FPS))
        cur = -1
        it = None
        last = None
        for i in range(n):
            t = i / FPS
            k = max(j for j, s in enumerate(shots) if s[0] <= t + 1e-6)
            ls, ep, s0, z0, z1, cy, _ = shots[k]
            end = shots[k + 1][0] if k + 1 < len(shots) else dur
            if k != cur:
                cur = k
                it = read_frames(f'{FT}/{ep}.mp4', s0, end - ls)
            fr = next(it, None)
            last = fr if fr is not None else last
            p = (t - ls) / max(end - ls, 1e-3)
            c = fit169(last, z0 + (z1 - z0) * p, cy=cy)
            if k in tags:
                kk = K.ease_out((t - ls - 0.25) / 0.35)
                th, tw = tags[k].shape[:2]
                K.place(c, tags[k], 40 + tw / 2 - (1 - kk) * 60, 1040 - th / 2, alpha=kk)
            if extra:
                c = extra(c, t)
            if flash and t < 0.22:
                c = c + (255 - c) * (1 - t / 0.22) * 0.85
            if fade_out and t > dur - fade_out:
                c = c * max(0.0, (dur - t) / fade_out)
            yield c
    seg.frames = frames
    return seg


def gfx_seg(dur, draw, flash=True):
    seg = Seg(dur)

    def frames():
        n = int(round(dur * FPS))
        for i in range(n):
            t = i / FPS
            c = draw(t)
            if flash and t < 0.22:
                c = c + (255 - c) * (1 - t / 0.22) * 0.85
            yield c
    seg.frames = frames
    return seg


def pop_scale(t, t_on, d=0.3):
    if t < t_on:
        return 0.0, 0.0
    x = (t - t_on) / d
    return K.ease_out_back(x), K.clamp(x * 3)


def stamp_anim(t, t_on):
    """scale, alpha for a stamp slam."""
    if t < t_on:
        return 0, 0
    x = K.clamp((t - t_on) / 0.12)
    return 1.9 - 0.9 * K.ease_in(x) ** 0.6, K.clamp(x * 2)


def shake(c, t, t_on, amp=10):
    if t_on <= t < t_on + 0.18:
        k = 1 - (t - t_on) / 0.18
        return K.camera(c, dx=math.sin(t * 90) * amp * k, dy=math.cos(t * 77) * amp * k)
    return c


segs = []

# ---------- 1. polaroid open
photo = K.crop169(K.src_frame(f'{FT}/karensbaby.mp4', 677.6 + 0.5 / FPS))
card, photo_c, card_c, pw = K.polaroid(photo, "KAREN'S BABY (2019)")
card_spr = K.to_sprite(card)
NAVY = K.navy_bg()
P_DUR = 6.25
PUSH0 = 5.55


def draw_polaroid(t):
    rot0 = -2.8
    # drop-in
    k = K.ease_out((t) / 0.55)
    s_in = 0.5 * (1.10 - 0.10 * k)
    rot_in = rot0 - 3.0 * (1 - k)
    drift = 1 + 0.035 * K.clamp(t / PUSH0)
    anchor = card_c
    s, rot = s_in * drift, rot_in
    alpha = K.clamp(t / 0.25)
    if t >= PUSH0:
        x = K.ease_io((t - PUSH0) / (P_DUR - PUSH0 - 1 / FPS))
        s_a, s_b = 0.5 * 1.035, W / pw
        s = s_a * (s_b / s_a) ** x
        rot = rot0 * (1 - x)
        anchor = (card_c[0] + (photo_c[0] - card_c[0]) * x, card_c[1] + (photo_c[1] - card_c[1]) * x)
    spr = card_spr if alpha >= 1 else card_spr * alpha
    return K.polaroid_frame(NAVY, spr, anchor, (W / 2, H / 2), s, rot)


s1 = gfx_seg(P_DUR, draw_polaroid, flash=False)
s1.add(0.35, vo_chunk(0.0, 5.70)).add(0.40, S.pop(-17)).add(PUSH0 - 0.05, S.whoosh(0.75, -16, f0=250, f1=4000, rise=0.8))
segs.append(s1)

# ---------- 2-4. Karen's Baby clips (original audio)
segs.append(footage_seg('karensbaby', 677.6, 4.1, 1.0, 1.05, tagtxt="KAREN'S BABY · 2019"))
segs[-1].add(0.25, S.tick())
segs.append(footage_seg('karensbaby', 685.3, 2.3, 1.03, 1.07))
segs.append(footage_seg('karensbaby', 690.3, 3.6, 1.02, 1.07))

# ---------- 5. VO B over stork drone + reveal (muted)
B0, B_OFF = 5.75, 0.15
s5 = multi_footage([(0.0, 'karensbaby', 718.75, 1.0, 1.04, None, None),
                    (4.0, 'karensbaby', 723.25, 1.0, 1.06, None, None)], 10.1)
s5.add(B_OFF, vo_chunk(5.75, 15.72)).add(0.0, S.whoosh(0.4, -19)).add(5.75, S.ding(-17))
segs.append(s5)

# ---------- 6. Plankton review + freeze + 1 STAR stamp
star = K.to_sprite(K.stamp('1 STAR', size=150, sub='DAD REVIEW'))
T_ST = 3.75


def star_fx(c, t):
    sc, al = stamp_anim(t, T_ST)
    if al > 0:
        K.place(c, star, 1480, 300, s=sc, rot=9, alpha=al)
    return shake(c, t, T_ST + 0.12)


s6 = footage_seg('karensbaby', 731.2, 3.6, 1.02, 1.06, hold=1.15, extra=star_fx)
s6.add(T_ST + 0.08, S.stamp(-11))
segs.append(s6)

# ---------- 7. VO C: Plankton tree -> Krabs+Pearl -> Krabs tree -> Rule of Dumb scroll
C0, C_OFF = 15.75, 0.2
cl = lambda v: v - C0 + C_OFF
PAPERBG = K.paper_bg()
fr = {k: Image.open(f'{OUT}/fr/{k}.png').convert('RGB') for k in
      ['karensbaby_733.0', 'karensbaby_677.6', 'karensbaby_727.6', 'onecoarse_241.0']}
portraits = {
    'plankton': fr['karensbaby_733.0'].crop((304, 90, 604, 390)),
    'karen': fr['karensbaby_677.6'].crop((380, 10, 680, 310)),
    'chip': fr['karensbaby_727.6'].crop((406, 180, 646, 420)),
    'krabs': fr['onecoarse_241.0'].crop((60, 150, 260, 350)),
    'pearl': fr['onecoarse_241.0'].crop((360, 0, 640, 280)),
}
BOX = {
    'plankton': K.to_sprite(K.tree_box(portraits['plankton'], 'PLANKTON', 'copepod', (63, 140, 74))),
    'karen': K.to_sprite(K.tree_box(portraits['karen'], 'KAREN', 'computer', (61, 111, 181))),
    'chip': K.to_sprite(K.tree_box(portraits['chip'], 'CHIP', 'calculator', (196, 86, 150))),
    'krabs': K.to_sprite(K.tree_box(portraits['krabs'], 'MR. KRABS', 'crab', (200, 55, 45))),
    'pearl': K.to_sprite(K.tree_box(portraits['pearl'], 'PEARL', 'whale', (120, 128, 145))),
    'mom': K.to_sprite(K.tree_box(None, 'MOM', '???', (90, 90, 90), unknown=True)),
}
SLOT = K.to_sprite(K.empty_slot())
NORMAL = K.to_sprite(K.stamp('NORMAL', size=130, sub='BY BIKINI BOTTOM STANDARDS'))
LX, RX, TY, CX, CY = 560, 1360, 335, 960, 800
BH = 484


def header(c, text, t, t0=0.15):
    f = K.font('type', 46)
    n = int(max(0, t - t0) * 30)
    if n <= 0:
        return
    im = Image.new('RGBA', (1200, 60), (0, 0, 0, 0))
    ImageDraw.Draw(im).text((0, 0), text[:n], font=f, fill=K.INK + (255,))
    K.place(c, K.to_sprite(im), 70 + 600, 1020)


def tree_scene(t, left, right, child, t_l, t_r, t_c, t_lines, title, right_slot=False):
    c = PAPERBG.copy()
    header(c, title, t)
    # spouse line and descent line
    k1 = K.clamp((t - t_lines) / 0.35)
    k2 = K.clamp((t - t_lines - 0.3) / 0.3)
    K.ink_line(c, (LX + 180, TY), (RX - 180, TY), k1, width=8)
    K.ink_line(c, (CX, TY), (CX, CY - BH / 2 + 30), k2, width=8)
    if right_slot and t < t_r + 0.05:
        K.place(c, SLOT, RX, TY, s=1.1, alpha=K.clamp((t - t_l) / 0.3))
    for spr, x, y, ton in ((BOX[left], LX, TY, t_l), (BOX[right], RX, TY, t_r), (BOX[child], CX, CY, t_c)):
        sc, al = pop_scale(t, ton)
        if al > 0:
            K.place(c, spr, x, y, s=1.1 * sc, alpha=al)
    return c


T7A = cl(23.85)                         # end of Plankton tree
T7B = cl(27.0)                          # end of Krabs+Pearl footage
T7C = cl(31.3)                          # end of Krabs tree
C_END = cl(35.44) + 0.18                # end of chunk speech
T_NORMAL = cl(22.56)
T_MOM = cl(30.2)
krabs_pearl = None


def draw7(t, _cache={}):
    if t < T7A:
        c = tree_scene(t, 'plankton', 'karen', 'chip', cl(16.72), cl(17.80), cl(18.94), cl(17.95), 'FAMILY FILE #1: PLANKTON')
        sc, al = stamp_anim(t, T_NORMAL)
        if al:
            K.place(c, NORMAL, 1500, 820, s=sc * 0.9, rot=-9, alpha=al)
        c = shake(c, t, T_NORMAL + 0.12)
        z = 1 + 0.03 * t / T7A
        return K.camera(c, z=z)
    if t < T7B:
        lt = t - T7A
        if 'kp' not in _cache or _cache['kp_t'] > lt:
            _cache['kp'] = read_frames(f'{FT}/onecoarse.mp4', 240.0, T7B - T7A + 0.1)
        _cache['kp_t'] = lt
        frm = next(_cache['kp'])
        _cache['kp_last'] = frm if frm is not None else _cache['kp_last']
        c = fit169(_cache['kp_last'], 1.0 + 0.06 * lt / (T7B - T7A), cy=200)
        kk = K.ease_out((lt - 0.25) / 0.35)
        tg = _cache.setdefault('tag_ocm', K.to_sprite(K.tag('ONE COARSE MEAL · 2010')))
        th, tw = tg.shape[:2]
        K.place(c, tg, 40 + tw / 2 - (1 - kk) * 60, 1040 - th / 2, alpha=kk)
        return c
    if t < T7C:
        lt = t - T7B
        c = tree_scene(lt, 'krabs', 'mom', 'pearl', 0.1, T_MOM - T7B, 0.35, 0.45, 'FAMILY FILE #2: KRABS', right_slot=True)
        c = shake(c, lt, T_MOM - T7B + 0.1, amp=14)
        c = K.camera(c, z=1 + 0.03 * lt / (T7C - T7B))
        if lt < 0.22:
            c = c + (255 - c) * (1 - lt / 0.22) * 0.85
        return c
    lt = t - T7C
    if 'rd' not in _cache or _cache['rd_t'] > lt:
        _cache['rd'] = read_frames(f'{FT}/ruleofdumb.mp4', 103.6, C_END - T7C + 0.1)
    _cache['rd_t'] = lt
    frm = next(_cache['rd'])
    _cache['rd_last'] = frm if frm is not None else _cache['rd_last']
    c = fit169(_cache['rd_last'], 1.0 + 0.05 * lt / (C_END - T7C), cy=220)
    kk = K.ease_out((lt - 0.25) / 0.35)
    tg = _cache.setdefault('tag_rod', K.to_sprite(K.tag('RULE OF DUMB · 2007')))
    th, tw = tg.shape[:2]
    K.place(c, tg, 40 + tw / 2 - (1 - kk) * 60, 1040 - th / 2, alpha=kk)
    return c


s7 = gfx_seg(C_END, draw7, flash=True)
s7.add(0.0, S.whoosh(0.35, -19)).add(C_OFF, vo_chunk(15.75, 35.62))
for tt in (cl(16.72), cl(17.80), cl(18.94)):
    s7.add(tt, S.pop(-16))
s7.add(T_NORMAL + 0.08, S.stamp(-11))
s7.add(T7A, S.shutter(-16)).add(T7B, S.whoosh(0.3, -20)).add(T7B + 0.1, S.pop(-17)).add(T7B + 0.35, S.pop(-17))
s7.add(T_MOM + 0.06, S.hit(-13)).add(T7C, S.shutter(-16)).add(T7C + 0.25, S.tick())
segs.append(s7)

# ---------- 8. Rule of Dumb: the minister reads the tree (original audio)
segs.append(footage_seg('ruleofdumb', 108.7, 9.3, 1.0, 1.08, cy=220))

# ---------- 9. VO D: quote card + Nickelodeon stamp
D0, D_OFF = 35.64, 0.2
dl = lambda v: v - D0 + D_OFF
D_DUR = dl(40.64) + 0.35
CARD = K.index_card(1400, 640)
NICK = K.to_sprite(K.stamp('NICKELODEON, 2007', size=96))
QUOTE = '"A FEW INBRED GENERATIONS."'
T_TYPE0, T_TYPE1 = dl(35.85), dl(37.6)
T_NICK = dl(39.62)


def draw9(t):
    c = NAVY.copy()
    im = CARD.copy()
    d = ImageDraw.Draw(im)
    d.text((70, 52), 'EXHIBIT A', font=K.font('type', 46), fill=(150, 40, 45))
    n = int(len(QUOTE) * K.clamp((t - T_TYPE0) / (T_TYPE1 - T_TYPE0)))
    d.text((70, 250), QUOTE[:n], font=K.font('type', 86), fill=K.INK)
    if t > T_TYPE1 + 0.2:
        d.text((70, 420), 'The Minister, "Rule of Dumb"', font=K.font('type', 44),
               fill=K.INK + (int(255 * K.clamp((t - T_TYPE1 - 0.2) / 0.3)),))
    K.place(c, K.to_sprite(K.shadowed(im, pad=40)), W / 2, H / 2 + 10, rot=1.2)
    sc, al = stamp_anim(t, T_NICK)
    if al:
        K.place(c, NICK, 1330, 830, s=sc * 0.95, rot=-8, alpha=al)
    c = shake(c, t, T_NICK + 0.12)
    return K.camera(c, z=1 + 0.025 * t / D_DUR)


s9 = gfx_seg(D_DUR, draw9, flash=True)
s9.add(0, S.whoosh(0.35, -19)).add(D_OFF, vo_chunk(35.64, 40.88)).add(T_NICK + 0.08, S.stamp(-11))
nchars = len(QUOTE)
for i in range(nchars):
    if QUOTE[i] != ' ':
        s9.add(T_TYPE0 + (T_TYPE1 - T_TYPE0) * i / nchars, S.key())
segs.append(s9)

# ---------- 10. VO E: tier board -> rule card -> PlanKrab melt
E0, E_OFF = 40.90, 0.2
el = lambda v: v - E0 + E_OFF
TIERS = [('S', (214, 69, 61)), ('A', (232, 137, 58)), ('B', (233, 196, 64)), ('C', (111, 179, 90)), ('D', (79, 134, 198))]
T10A = el(47.15)
T10B = el(52.55)
E_END = el(58.34) + 0.75
T_ROWS = el(42.3)
T_NOTES = el(45.64)


def row_sprite(letter, col):
    im = Image.new('RGBA', (1420, 146), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rectangle([0, 0, 150, 145], fill=col)
    f = K.font('anton', 104)
    d.text(((150 - d.textlength(letter, font=f)) / 2, -6), letter, font=f, fill=(255, 255, 255))
    d.rectangle([150, 0, 1419, 145], fill=(250, 247, 238), outline=(70, 70, 70), width=2)
    d.rectangle([0, 0, 1419, 145], outline=(50, 50, 50), width=3)
    return K.to_sprite(K.shadowed(im, blur=8, off=(5, 7), opacity=0.3, pad=24))


ROWS = [row_sprite(l, c) for l, c in TIERS]


def hand_note(text, color=K.RED, size=58):
    f = K.font('marker', size)
    im = Image.new('RGBA', (int(ImageDraw.Draw(Image.new('RGBA', (1, 1))).textlength(text, font=f)) + 20, size + 30), (0, 0, 0, 0))
    ImageDraw.Draw(im).text((10, 0), text, font=f, fill=color + (255,))
    return K.to_sprite(im)


NOTE_TOP = hand_note('MOST CURSED')
NOTE_BOT = hand_note('LEAST CURSED')
TITLE = K.to_sprite(K.shadowed(
    (lambda: (lambda im: (ImageDraw.Draw(im).text((0, -18), 'BIKINI BOTTOM FAMILIES, RANKED', font=K.font('anton', 96), fill=K.INK), im)[1])(
        Image.new('RGBA', (int(ImageDraw.Draw(Image.new('RGBA', (1, 1))).textlength('BIKINI BOTTOM FAMILIES, RANKED', font=K.font('anton', 96))) + 4, 130), (0, 0, 0, 0))))(), blur=4, off=(3, 4), opacity=0.2, pad=10))
RULECARD = K.index_card(1400, 640)
CLASSIFIED = K.to_sprite(K.stamp('CLASSIFIED', size=110))
RULE_HDR = 'BIKINI BOTTOM BABIES, RULE #1:'
T_HDR0 = el(47.4)
T_BAR = el(51.18)
T_CLS = el(51.85)
_cache10 = {}


def draw10(t):
    if t < T10A:
        c = PAPERBG.copy()
        sc, al = pop_scale(t, 0.25)
        K.place(c, TITLE, W / 2, 110, s=sc, alpha=al)
        for i, r in enumerate(ROWS):
            ton = T_ROWS + i * 0.18
            if t >= ton:
                k = K.ease_out((t - ton) / 0.3)
                K.place(c, r, 960 - (1 - k) * 220, 268 + i * 160, alpha=K.clamp(k * 2))
        if t >= T_NOTES:
            a = K.clamp((t - T_NOTES) / 0.2)
            K.place(c, NOTE_TOP, 1450, 268, rot=4, alpha=a)
            K.place(c, NOTE_BOT, 1450, 268 + 4 * 160, rot=-3, alpha=K.clamp((t - T_NOTES - 0.35) / 0.2))
        return K.camera(c, z=1 + 0.03 * t / T10A)
    if t < T10B:
        lt = t - T10A
        c = NAVY.copy()
        im = RULECARD.copy()
        d = ImageDraw.Draw(im)
        d.text((70, 52), 'CASE NOTES', font=K.font('type', 46), fill=(150, 40, 45))
        n = int(max(0, t - T_HDR0) * 22)
        d.text((70, 240), RULE_HDR[:n], font=K.font('type', 76), fill=K.INK)
        kb = K.ease_out((t - T_BAR) / 0.35)
        if kb > 0:
            d.rectangle([70, 380, 70 + int(1180 * kb), 470], fill=(18, 18, 20))
        K.place(c, K.to_sprite(K.shadowed(im, pad=40)), W / 2, H / 2 + 10, rot=-1.2)
        sc, al = stamp_anim(t, T_CLS)
        if al:
            K.place(c, CLASSIFIED, 1320, 840, s=sc * 0.9, rot=-10, alpha=al)
        c = shake(c, t, T_CLS + 0.12)
        c = K.camera(c, z=1 + 0.025 * lt / (T10B - T10A))
        if lt < 0.22:
            c = c + (255 - c) * (1 - lt / 0.22) * 0.85
        return c
    return None  # footage handled by generator below


def frames10():
    n = int(round(E_END * FPS))
    shots = [(T10B, 'krustybucket', 630.0, 1.0, 1.04, 'THE KRUSTY BUCKET · 2019'),
             (T10B + 1.7, 'krustybucket', 638.6, 1.0, 1.06, None)]
    tg = K.to_sprite(K.tag(shots[0][5]))
    cur = -1
    it = last = None
    for i in range(n):
        t = i / FPS
        c = draw10(t)
        if c is None:
            k = 0 if t < shots[1][0] else 1
            ls, ep, s0, z0, z1, _ = shots[k]
            end = shots[1][0] if k == 0 else E_END
            if k != cur:
                cur = k
                it = read_frames(f'{FT}/{ep}.mp4', s0, end - ls + 0.1)
            frm = next(it, None)
            last = frm if frm is not None else last
            c = fit169(last, z0 + (z1 - z0) * (t - ls) / (end - ls))
            kk = K.ease_out((t - T10B - 0.25) / 0.35) if k == 0 else 1.0
            th, tw = tg.shape[:2]
            K.place(c, tg, 40 + tw / 2 - (1 - kk) * 60, 1040 - th / 2, alpha=kk)
            if t > E_END - 0.6:
                c = c * max(0.0, (E_END - t) / 0.6)
        if t < 0.22:
            c = c + (255 - c) * (1 - t / 0.22) * 0.85
        yield c


s10 = Seg(E_END)
s10.frames = frames10
s10.add(0, S.whoosh(0.35, -19)).add(E_OFF, vo_chunk(40.90, 58.59)).add(0.25, S.pop(-16))
for i in range(5):
    s10.add(T_ROWS + i * 0.18, S.pop(-18, f0=700 + 90 * i, f1=300))
s10.add(T_NOTES, S.tick(-20)).add(T10A, S.whoosh(0.3, -20))
for i, ch in enumerate(RULE_HDR):
    if ch != ' ':
        s10.add(T_HDR0 + i / 22, S.key())
s10.add(T_CLS + 0.08, S.stamp(-11)).add(T10B, S.shutter(-16)).add(T10B + 0.25, S.tick())
s10.add(el(55.25), S.melt(-17))
segs.append(s10)

# ------------------------------------------------------------------ render
total = sum(s.dur for s in segs)
nfr = sum(int(round(s.dur * FPS)) for s in segs)
print(f'total {total:.2f}s, {nfr} frames', flush=True)

# audio mix
mix = np.zeros(int((nfr / FPS + 1) * SR), np.float32)
t_acc = 0.0
starts = []
for s in segs:
    starts.append(t_acc)
    for lt, a in s.audio:
        i0 = int(round((t_acc + lt) * SR))
        mix[i0:i0 + len(a)] += a[:max(0, len(mix) - i0)]
    t_acc += int(round(s.dur * FPS)) / FPS
mix = mix[:int(nfr / FPS * SR)]
mono = (mix * 32767 / max(1.0, np.abs(mix).max() * 1.05)).astype(np.int16)
stereo = np.repeat(mono[:, None], 2, 1)
import wave
with wave.open(f'{OUT}/mix_raw.wav', 'wb') as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(stereo.tobytes())
json.dump({'starts': starts, 'durs': [s.dur for s in segs]}, open(f'{OUT}/timeline.json', 'w'))

if '--audio-only' in sys.argv:
    sys.exit(0)

enc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS),
                        '-i', '-', '-c:v', 'libx264', '-preset', 'medium', '-crf', '17', '-pix_fmt', 'yuv420p',
                        '-r', str(FPS), f'{OUT}/video.mp4'], stdin=subprocess.PIPE)
k = 0
for si, s in enumerate(segs):
    n = int(round(s.dur * FPS))
    for j, c in enumerate(s.frames()):
        if j >= n:
            break
        enc.stdin.write(np.clip(c, 0, 255).astype(np.uint8).tobytes())
        k += 1
    print(f'seg {si + 1}/{len(segs)} done ({k} frames)', flush=True)
enc.stdin.close()
enc.wait()
print('video done', k)
