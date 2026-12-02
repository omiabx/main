"""Style test: first ~60 s of the cold open.
usage: python3 opening.py <vo_chunk.wav> <out.mp4>   (vo_chunk.wav must have a matching .align.json from vo_check.py)"""
import sys, os, json, re, random
sys.path.insert(0, "/home/user/main/sinistory/tools/render")
from engine import *

CR = "/home/user/main/sinistory/criminals/"; EP = CR + "footage/episodes/"; SFX = "/home/user/main/sinistory/assets/sfx/"
vo_wav, out = sys.argv[1], sys.argv[2]
al = json.load(open(os.path.splitext(vo_wav)[0] + ".align.json"))
R = json.load(open(CR + "verify/results.json"))
KS = EP + "The_Krusty_Slammer.mp4"
random.seed(4)

def para_words(p): return [(i, w) for i, w in enumerate(al["words"]) if w["p"] == p]
def anchor_time(p, phrase):
    toks = [x for x in re.findall(r"[a-z']+", phrase.lower()) if x != "and"]; ws = para_words(p)
    for k in range(len(ws)):
        if [w["w"] for _, w in ws[k:k + len(toks)]] == toks:
            for _, w in ws[k:]:
                if w["t"]: return w["t"][0]
    raise ValueError(f"anchor not found: {phrase}")
PARA = {p["para"]: p for p in al["paragraphs"]}

# ---------------- shot types ----------------
class FootShot:
    def __init__(self, src, s, z0=1.0, z1=1.05, cx=0.5, cy=0.5, tag=None, freeze=False):
        self.src, self.s, self.z, self.c, self.tag, self.freeze = src, s, (z0, z1), (cx, cy), tag, freeze
    def prep(self, dur): self.dur = dur; self.f = Footage(self.src, self.s, 0.2 if self.freeze else dur)
    def frame(self, t):
        z = self.z[0] + (self.z[1] - self.z[0]) * ease(t / max(self.dur, 0.01))
        img = fill_frame(self.f.frame(0 if self.freeze else t), z, *self.c).convert("RGBA")
        if self.tag: episode_tag(img, self.tag, min(1, t / 0.25))
        return img

def still(src, t, crop=None):
    f = Footage(src, t, 0.1).frame(0)
    return f.crop(crop) if crop else f

class BoardIntro:
    """Navy board, one pinned polaroid, a typed date stamp."""
    def __init__(self, photo, caption, typed, sfx_list):
        self.pol = polaroid(photo, caption, 860, -2.5); self.typed = typed; self.sfx = sfx_list
    def prep(self, dur):
        self.dur = dur; n = len(self.typed); self.char_t = [0.35 + i * 0.075 for i in range(n)]
        for i, ch in enumerate(self.typed):
            if ch != " ": self.sfx.append((self.char_t[i], "type_key", -10 + random.uniform(-3, 1)))
        self.sfx.append((0.12, "pin", -6))
    def frame(self, t):
        c = bg_navy().convert("RGBA"); k = ease_out_back(t / 0.25)
        place(c, self.pol, 1250, 660, 1.18 - 0.18 * k, min(1, t / 0.15))
        d = ImageDraw.Draw(c); txt = "".join(ch for ch, ct in zip(self.typed, self.char_t) if t >= ct)
        f = font("type", 96); d.text((130, 110), txt, font=f, fill=(236, 232, 222))
        if t >= self.char_t[-1] + 0.1:
            k = ease((t - self.char_t[-1] - 0.1) / 0.3); full = d.textlength(self.typed, font=f)
            d.line([(128, 232), (128 + full * k, 228 + 3 * math.sin(k * 3))], fill=RED, width=9)
        z = 1.0 + 0.045 * ease(t / self.dur)
        return c.resize((int(W * z), int(H * z)), Image.BILINEAR).crop((int((W * z - W) / 2), int((H * z - H) / 2), int((W * z - W) / 2) + W, int((H * z - H) / 2) + H))

class SuspectBoard:
    """Polaroids pinned one by one at given times; slow push."""
    def __init__(self, header, items, sfx_list):
        self.header = header; self.items = items; self.sfx = sfx_list  # items: (t_appear, photo, caption, x, y, angle)
        self.pols = [(ta, polaroid(ph, cap, 450, ang), x, y) for ta, ph, cap, x, y, ang in items]
    def prep(self, dur):
        self.dur = dur; self.char_t = [0.15 + i * 0.05 for i in range(len(self.header))]
        for i, ch in enumerate(self.header):
            if ch != " " and i % 2 == 0: self.sfx.append((self.char_t[i], "type_key", -12 + random.uniform(-3, 1)))
        for ta, *_ in self.pols: self.sfx += [(ta, "whoosh", -16), (ta + 0.17, "pin", -5)]
    def frame(self, t):
        c = bg_navy().convert("RGBA"); d = ImageDraw.Draw(c)
        txt = "".join(ch for ch, ct in zip(self.header, self.char_t) if t >= ct)
        d.text((130, 96), txt, font=font("type", 56), fill=(232, 228, 218))
        for ta, pol, x, y in self.pols:
            if t >= ta:
                k = ease_out_back((t - ta) / 0.22); place(c, pol, x, y, 1.25 - 0.25 * k, min(1, (t - ta) / 0.12))
        z = 1.0 + 0.035 * ease(t / self.dur)
        return c.resize((int(W * z), int(H * z)), Image.BILINEAR).crop((int((W * z - W) / 2), int((H * z - H) / 2), int((W * z - W) / 2) + W, int((H * z - H) / 2) + H))

# ---------------- timeline ----------------
TAG = "THE KRUSTY SLAMMER · 2019"
timeline = []   # (t0, dur, shot, shot_sfx(list of (rel_t,name,db)))
audio = []      # (t, array, gain_db)
cur = 0.0

def vo_beat(p, shots, tail=0.30, lead=0.10):
    """shots: list of (anchor phrase or None, shot, cut_sfx or None)."""
    global cur
    ps, pe = PARA[p]["start"] - lead, PARA[p]["end"] + tail
    audio.append((cur, load_audio(vo_wav, ps, pe - ps, 0.01), 0.0))
    starts = [0.0 if a is None else anchor_time(p, a) - ps - 0.06 for a, _, _ in shots]
    for i, (a, shot, cut) in enumerate(shots):
        d = (starts[i + 1] if i + 1 < len(shots) else pe - ps) - starts[i]
        sfx = [] if not hasattr(shot, "sfx") else shot.sfx
        if cut: sfx.append((0.0, cut[0], cut[1]))
        timeline.append((cur + starts[i], d, shot, sfx))
    cur += pe - ps

def speech_db(a):
    m = a.mean(1); n = 2400; fr = m[: len(m) // n * n].reshape(-1, n); r = np.sqrt((fr ** 2).mean(1) + 1e-12)
    db = 20 * np.log10(r); g = db[db > db.max() - 20]; return float(np.mean(g)) if len(g) else -40.0
CLIP_IDX = []
def clip_beat(qid, pre=0.12, post=0.32, shot=None, cut=("whoosh", -18), gain=0.0):
    global cur
    CLIP_IDX.append(len(audio))
    r = R[qid]; s, e = r["ep_start"] - pre, r["ep_end"] + post; src = EP + re.sub(r"[^A-Za-z0-9]+", "_", r["ep"]).strip("_") + ".mp4"
    audio.append((cur, load_audio(src, s, e - s, 0.03), gain))
    shot = shot or FootShot(src, s, 1.0, 1.04, tag=TAG)
    if shot.__class__ is FootShot: shot.s = s
    timeline.append((cur, e - s, shot, [cut] if cut else []))
    cur += e - s

# Cold open, paragraph 0
vo_beat(0, [
    (None, BoardIntro(still(KS, 13.2), "The Krusty Slammer (Season 12, 2019)", "JANUARY 27, 2019", []), None),
    ("finally caught plankton red handed", FootShot(KS, 11.3, 1.0, 1.07, tag=TAG), ("whoosh", -16)),
    ("he'd painted insults", FootShot(KS, 23.0, 1.0, 1.08, tag=TAG), ("pop", -16)),
    ("and a cop cuffed him", FootShot(KS, 28.2, 1.02, 1.08, tag=TAG), ("pop", -14)),
    ("mr krabs got to gloat", FootShot(KS, 38.6, 1.0, 1.06, tag=TAG), None),
    ("and then the officer looked up", FootShot(KS, 56.9, 1.0, 1.03, tag=TAG), None),
])
# cuff click synced to the cuff landing in the 28.2 s shot (lands about 1.8 s in)
cuff_shot = [x for x in timeline if isinstance(x[2], FootShot) and abs(x[2].s - 28.2) < 0.01][0]; cuff_shot[3].append((1.75, "cuff", -8))
clip_beat("KS03", cut=None)
vo_beat(1, [(None, FootShot(KS, 64.6, 1.0, 1.05, tag=TAG), None)])
clip_beat("KS05", cut=None)
clip_beat("KS06", cut=None, post=0.6)
# paragraph 2: jail, then suspects board
WN = EP + "Good_Ol_Whatshisname.mp4"; SK = EP + "Someone_s_in_the_Kitchen_with_Sandy.mp4"; KP = EP + "The_Krusty_Sponge.mp4"; BB = EP + "Bumper_to_Bumper.mp4"
p2s = PARA[2]["start"] - 0.10
rel = lambda a: anchor_time(2, a) - p2s - 0.06
board_items = [
    (rel("squidward has done time"), still(WN, R["WN02"]["ep_start"] + 7.5), "Good Ol' Whatshisname\n(Season 5, 2007)", 255, 540, -3),
    (rel("sandy has been handcuffed"), still(SK, 653.6), "Someone's in the Kitchen with Sandy\n(Season 7, 2009)", 725, 560, 2.5),
    (rel("mr krabs has been found guilty"), still(KP, 785.4), "The Krusty Sponge\n(Season 5, 2007)", 1195, 535, -2),
    (rel("and mrs puff the boating teacher"), still(BB, 566.6), "Bumper to Bumper\n(Season 9, 2012)", 1665, 555, 3),
]
board_start = rel("squidward has done time")
board_items = [(ta - board_start, *rest) for ta, *rest in board_items]
vo_beat(2, [
    (None, FootShot(KS, 60.3, 1.0, 1.12, cx=0.5, cy=0.45, tag=TAG, freeze=True), ("whoosh", -18)),
    ("and if you look at who's taking up the cells", FootShot(KS, 60.3, 1.4, 2.1, cx=0.40, cy=0.62, tag=TAG, freeze=True), None),
    ("because this isn't a town full of planktons", FootShot(KS, 34.6, 1.05, 1.2, cx=0.5, cy=0.4, tag=TAG, freeze=True), ("pop", -16)),
    ("squidward has done time", SuspectBoard("BIKINI BOTTOM P.D.  ·  BOOKINGS", board_items, []), ("whoosh", -14)),
], tail=1.0)
total = cur
# match each clip's speech level to the narration level
vo_db = np.mean([speech_db(a) for i, (t, a, g) in enumerate(audio) if i not in CLIP_IDX])
for i in CLIP_IDX:
    t, a, g = audio[i]; audio[i] = (t, a, g + (vo_db - speech_db(a)) - 0.5)
    print("clip gain", round(audio[i][2], 1), "dB")

# ---------------- render ----------------
vid = out.replace(".mp4", ".video.mp4"); wr = Writer(vid); sfx_events = []
for t0, d, shot, sfx in timeline:
    shot.prep(d)
    for rt, name, db in sfx: sfx_events.append((t0 + rt, name, db))
order = sorted(timeline, key=lambda x: x[0])
for fi in range(int(round(total * FPS))):
    t = fi / FPS
    cand = [x for x in order if x[0] <= t + 1e-6]; t0, d, shot, _ = cand[-1]
    wr.write(shot.frame(t - t0))
wr.close()
cache = {}
for t, name, db in sfx_events:
    if name not in cache: cache[name] = load_audio(SFX + name + ".wav", 0, None, 0.0)
    audio.append((t, cache[name], db))
wav = out.replace(".mp4", ".mix.wav"); mix(audio, total, wav)
loudnorm_mux(vid, wav, out)
print("rendered", out, round(total, 2), "s", measure(out))
json.dump({"total": total, "shots": [(round(a, 2), round(b, 2), type(c).__name__) for a, b, c, _ in timeline], "sfx": sfx_events},
          open(out.replace(".mp4", ".edl.json"), "w"), indent=1)
