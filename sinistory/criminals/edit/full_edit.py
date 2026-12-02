"""Full edit: Why Is Everyone in Bikini Bottom a Criminal?
usage: python3 full_edit.py <out.mp4> [--only SECTION]"""
import sys, os, json, re, random, gc
sys.path.insert(0, "/home/user/main/sinistory/tools/render")
from engine import *
from shots import FootShot, PartCard, QuoteCard, TallyCard, StampCard, Board, Montage, Black, still, SFootage, bw

CR = "/home/user/main/sinistory/criminals/"; EPD = CR + "footage/episodes/"; ARC = CR + "footage/archival/"; SFXD = "/home/user/main/sinistory/assets/sfx/"
out = sys.argv[1]; ONLY = sys.argv[sys.argv.index("--only") + 1] if "--only" in sys.argv else None
R = json.load(open(CR + "verify/results.json")); TRIM = json.load(open(CR + "verify/clip_trims.json"))
EPS = {e["title"]: e for e in json.load(open(CR + "research/main_corpus.json"))}
SEQ = json.load(open(CR + "edit/sequence.json"))
VO = {"COLD OPEN": "VO_T09_10_55", "PART 1": "VO_T09_11_19", "PART 2": "VO_T09_11_52", "PART 3": "VO_T09_12_10", "PART 4": "VO_T09_12_42",
      "PART 5": "VO_T09_13_04", "PART 6": "VO_T09_13_19", "ENDING": "VO_T09_14_04"}
AL = {k: json.load(open(CR + f"vo/raw/{v}.align.json")) for k, v in VO.items()}
random.seed(11)

def slug(t): return re.sub(r"[^A-Za-z0-9]+", "_", t).strip("_")
TITLE = {slug(t): t for t in EPS}
def src(ep): return EPD + ep + ".mp4"
def tag(ep):
    t = TITLE.get(ep, ep.replace("_", " ")); y = EPS.get(t, {}).get("airdate", "")[:4]
    return f"{t.upper()} · {y}" if y else t.upper()
def cap(ep):
    t = TITLE.get(ep); e = EPS[t]; return f"{t}\n(Season {e['season']}, {e['airdate'][:4]})"
def F(ep, t, z0=1.0, z1=1.06, **kw): kw.setdefault("tag", tag(ep)); return FootShot(src(ep), t, z0, z1, **kw)
def S(ep, t, sub=False): return still(src(ep), t, sub)

KS, GOW, SK, SP, DT, KP, HM, OR, BB, PO, DI, SJ, DR, ST, CC, KR, GS, SS, LC = ("The_Krusty_Slammer", "Good_Ol_Whatshisname",
    "Someone_s_in_the_Kitchen_with_Sandy", "The_Smoking_Peanut", "Doing_Time", "The_Krusty_Sponge", "Hall_Monitor", "Oral_Report",
    "Bumper_to_Bumper", "Potato_Puff", "Ditchin", "Summer_Job", "Driven_to_Tears", "SpongeBob_Meets_the_Strangler", "Call_the_Cops",
    "Krabby_Road", "Growth_Spout", "Sweet_and_Sour_Squid", "Life_of_Crime")
CU = ARC + "1946-07-01_Operations_Crossroads_Underway.mpeg"; AB = ARC + "1946-07-08_First_Pictures_Atomic_Blast.mpeg"
ATAG = "UNIVERSAL NEWSREEL · 1946 · PUBLIC DOMAIN"
def ARCH(f, t, z0=1.0, z1=1.06): return FootShot(f, t, z0, z1, tag=ATAG, pillar=True)
def rs(q, off=0.0): return R[q]["ep_start"] + off

# ---------- custom cold-open shots ----------
class DateIntro(Board):
    def __init__(self, photo, caption, typed):
        super().__init__([{"t": 0.12, "kind": "polaroid", "photo": photo, "caption": caption, "x": 1250, "y": 660, "w": 860, "angle": -2.5}])
        self.typed = typed
    def prep(self, dur):
        super().prep(dur); self.ct = [0.35 + i * 0.075 for i in range(len(self.typed))]
        self.sfx += [(self.ct[i], "type_key", -10 + random.uniform(-3, 1)) for i, ch in enumerate(self.typed) if ch != " "]
    def frame(self, t):
        c = super().frame(t); d = ImageDraw.Draw(c); f = font("type", 96)
        d.text((130, 110), "".join(ch for ch, x in zip(self.typed, self.ct) if t >= x), font=f, fill=(236, 232, 222))
        if t >= self.ct[-1] + 0.1:
            k = ease((t - self.ct[-1] - 0.1) / 0.3); full = d.textlength(self.typed, font=f)
            d.line([(128, 232), (128 + full * k, 228 + 3 * math.sin(k * 3))], fill=RED, width=9)
        return c

def pol(t, photo, caption, x, y, w=450, angle=0): return {"t": t, "kind": "polaroid", "photo": photo, "caption": caption, "x": x, "y": y, "w": w, "angle": angle}
def card(t, text, x, y, w=520, q=False): return {"t": t, "kind": "card", "text": text, "x": x, "y": y, "w": w, "q": q}
def stamp(t, text, x, y, size=110, angle=-8): return {"t": t, "kind": "stamp", "text": text, "x": x, "y": y, "size": size, "angle": angle}

class RelBoard(Board):
    """Board whose item times are given as VO anchors; resolved when placed in a paragraph."""
    def __init__(self, items, header=None, push=0.035):
        self.raw = items; super().__init__([dict(i) for i in items], header, push)

# ---------- shot plan: (section, para) -> list of (anchor | None, shot) ----------
P = {}
P[("COLD OPEN", 0)] = [
    (None, DateIntro(S(KS, 13.2), "The Krusty Slammer (Season 12, 2019)", "JANUARY 27, 2019")),
    ("finally caught plankton red handed", F(KS, 11.3, 1.0, 1.07)),
    ("he'd painted insults", F(KS, 23.0, 1.0, 1.08)),
    ("a cop cuffed him", F(KS, 28.2, 1.02, 1.08)),
    ("mr krabs got to gloat", F(KS, 38.6)),
    ("then the officer looked up", F(KS, 56.9, 1.0, 1.03))]
P[("COLD OPEN", 1)] = [(None, F(KS, 64.6))]
P[("COLD OPEN", 2)] = [
    (None, F(KS, 60.3, 1.0, 1.12, cy=0.45, freeze=True)),
    ("if you look at who's taking up the cells", F(KS, 60.3, 1.4, 2.1, cx=0.40, cy=0.62, freeze=True)),
    ("because this isn't a town full of planktons", F(KS, 34.6, 1.05, 1.2, cy=0.4, freeze=True)),
    ("squidward has done time", "BOOKINGS")]
P[("COLD OPEN", 3)] = [
    (None, Board([card(0.3, "660 EPISODES", 700, 430, 640), stamp("cops", "1 IN 4: COPS OR JAIL", 1180, 680, 92, -6)], "TRANSCRIPTS SEARCHED")),
    ("then i went back", F(SP, 289, 1.0, 1.05)),
    ("completely normal way", F(SP, 316, 1.0, 1.08))]
P[("COLD OPEN", 4)] = [
    (None, Board([pol(0.2, S("Jailbreak", 166), "Jailbreak!\n(Season 9, 2013)", 760, 560, 560, -3), stamp("isn't plankton", "NOT HIM", 820, 600, 130, -10)], "LONGEST RECORD IN TOWN")),
    ("at the end", F(KS, 262, 1.0, 1.08)),
    ("that one you can probably guess", F(KS, 271, 1.02, 1.1))]

P[("PART 1", 0)] = [
    (None, Board([pol(0.2, S(GOW, rs("WN02", 7.5)), cap(GOW), 720, 560, 560, -3), card(0.9, "SQUIDWARD TENTACLES", 1330, 420, 560)], "BOOKING #1")),
    ("in good ol' whatshisname", F(GOW, 57.0)),
    ("squidward gets stuck on one guy", F(GOW, 290.0)),
    ("a cop sees a guy", F(GOW, 296.5, 1.0, 1.08))]
P[("PART 1", 1)] = [(None, Board([card(0.05, "CHARGE: READING AN ID", 960, 430, 760), stamp(0.6, "10 YEARS", 960, 650, 140, -7)]))]
P[("PART 1", 2)] = [
    (None, Board([pol(0.2, S(SK, 91.0), cap(SK), 720, 560, 560, 3), card(0.9, "SANDY CHEEKS", 1330, 420, 520)], "BOOKING #2")),
    ("in someone's in the kitchen", F(SK, 90.5)),
    ("while sandy's in the shower", F(SK, 117.0)),
    ("then he wears it around town", F(SK, 259.3)),
    ("sandy tracks him down", F(SK, 398.0)),
    ("right as she catches him", F(SK, rs("SK01", -0.6)))]
P[("PART 1", 3)] = [
    (None, F(SK, 651.0, 1.0, 1.1)),
    ("the guy who was wearing her skin", F(SK, 653.8, 1.05, 1.15, freeze=True)),
    ("the episode ends right there", F(SK, 654.6, 1.0, 1.05, freeze=True, mono=True, grain=6))]
P[("PART 1", 4)] = [
    (None, Board([pol(0.2, S(SP, rs("SP02", 1.0)), cap(SP), 720, 560, 560, -2), card(0.9, "PATRICK STAR", 1330, 420, 500)], "BOOKING #3")),
    ("after somebody threw a peanut", F(SP, 152.0)),
    ("sent her on a rampage", F(SP, 222.0)),
    ("patrick didn't throw the peanut", F(SP, 240.0)),
    ("spongebob threw the peanut", F(SP, 236.0)),
    ("patrick spent the episode investigating", F(SP, 415.0))]
P[("PART 1", 5)] = [
    (None, Board([pol(0.2, S(DT, rs("DT02", 1.0)), cap(DT), 720, 560, 560, 3), card(0.9, "SPONGEBOB SQUAREPANTS", 1330, 420, 600)], "BOOKING #4")),
    ("in doing time", F(DT, 186.0)),
    ("so he walks into", F(DT, rs("DT01", -3.5)))]
P[("PART 1", 6)] = [
    (None, Board([pol(0.2, S(KP, 772.0), cap(KP), 720, 560, 560, -3), card(0.9, "EUGENE H. KRABS", 1330, 420, 520)], "BOOKING #5")),
    ("in the krusty sponge", F(KP, 690.0)),
    ("he starts selling a knockoff patty", F(KP, 750.0)),
    ("everybody who eats one", F(KP, 714.0)),
    ("it goes all the way", F(KP, 771.0)),
    ("the jury is made up", F(KP, 785.2, 1.0, 1.1))]
P[("PART 1", 7)] = [(None, F(KP, 791.0, 1.0, 1.08, freeze=True, mono=True, grain=5))]
P[("PART 1", 8)] = [
    (None, Montage([S(GOW, 298.6), S(SK, 651.6), S(SP, rs("SP02", 2.0)), S(KP, rs("KP02", 0.3)), S(BB, 566.0), S(KS, 33.9)], 0.62)),
    ("the only regulars", Board([pol(0.1, S(GS, 99.0), "Pearl\nGrowth Spout (2009)", 420, 560, 470, -3), pol("gary", S(SP, 331.0), "Gary\nThe Smoking Peanut (2001)", 960, 590, 470, 2),
                                 pol("karen", S(KR, 72.5), "Karen\nKrabby Road (2008)", 1500, 560, 470, -2), stamp("karen", "NO RECORD", 960, 880, 90, -5)], "NEVER BOOKED"))]

P[("PART 2", 0)] = [
    (None, F(KS, 16.0, 1.0, 1.06)),
    ("somebody brings up the bomb", ARCH(AB, 1.0)),
    ("a real ring of islands", ARCH(CU, 15.0)),
    ("set off twenty three", Board([card(0.05, "23 NUCLEAR DEVICES", 960, 420, 700), card(0.8, "1946 – 1958", 960, 600, 420)], "BIKINI ATOLL, MARSHALL ISLANDS")),
    ("starting with operation crossroads", ARCH(CU, 25.0)),
    ("in the summer of", ARCH(AB, 325.0, 1.0, 1.04))]
P[("PART 2", 1)] = [
    (None, ARCH(AB, 375.0, 1.0, 1.05)),
    ("maybe that's why", F(GOW, 298.0)),
    ("tom kenny", Board([card(0.05, "TOM KENNY", 960, 420, 520), card(0.6, "VOICE OF SPONGEBOB · HUFFPOST, FEB 7 2015", 960, 600, 900)], "ON THE RECORD")),
    ("i don't think spongebob", QuoteCard("\"I don't think SpongeBob and his friends are mutations. They just live in their own world where everybody's a mutation.\"",
                                        "Tom Kenny, HuffPost, February 7, 2015", 26))]
P[("PART 2", 2)] = [
    (None, ARCH(AB, 315.0)),
    ("radiation still doesn't explain", F(SK, 651.4, 1.0, 1.1)),
    ("whatever's wrong with this town", F(KS, 17.0)),
    ("pufferfish who teaches driving", F(BB, 44.0))]

P[("PART 3", 0)] = [
    (None, F(DT, 130.0)),
    ("back in season one", F(HM, 163.6)),
    ("tears through half the town", F(HM, 604.0)),
    ("then he gets a good look", F(HM, 640.0, 1.0, 1.1))]
P[("PART 3", 1)] = [(None, F(HM, 652.0)), ("then mrs puff steps forward", F(HM, 655.5))]
P[("PART 3", 2)] = [(None, F(HM, rs("HM04", -4.0))), ("the episode ends with her", F(HM, rs("HM04", -1.2)))]
P[("PART 3", 3)] = [(None, F(DT, 166.0)), ("the police pull up", F(DT, 177.0))]
P[("PART 3", 4)] = [
    (None, Board([card(0.05, "PENAL CODE 26-1", 960, 520, 640, q=True)], "BIKINI BOTTOM LAW")),
    ("in oral report", F(OR, 603.0)),
    ("who has apparently memorized it", F(OR, 620.0))]
P[("PART 3", 5)] = [
    (None, QuoteCard("\"The boating instructor is responsible for any minor's delinquent actions under that teacher's care.\"", "Penal Code 26-1 (Oral Report, 2011)", 34)),
    ("the most dangerous driver", F(DT, 172.0)),
    ("the person who goes to jail", F(DT, 187.0)),
    ("if you ask me", Board([pol(0.1, S(DT, rs("DT02", 1.0)), "SpongeBob SquarePants\n(the actual driver)", 960, 540, 760, -2), stamp("every single time", "GUILTY", 980, 600, 160, -9)], "REAL SUSPECT"))]
P[("PART 3", 6)] = [
    (None, F(SJ, 99.0)),
    ("she gets cuffed outside her own school", F(DI, 581.0, crop_sub=True)),
    ("she gets pulled over", F(BB, 556.0))]
P[("PART 3", 7)] = [(None, F(PO, 637.0, crop_sub=True))]
P[("PART 3", 8)] = [
    (None, "TALLY"),
    ("the longest criminal record", Board([pol(0.1, S(DT, 187.5), "Mrs. Puff\nDoing Time (2002)", 960, 540, 760, 2), stamp(0.9, "LONGEST RECORD", 980, 640, 120, -7)], "BIKINI BOTTOM P.D."))]
P[("PART 3", 9)] = [(None, "CTA")]

P[("PART 4", 0)] = [
    (None, F(DR, 625.0)),
    ("in driven to tears", F(DR, 526.0)),
    ("rubs it in his face", F(DR, 562.0)),
    ("so spongebob rips the license up", F(DR, 574.0)),
    ("right past a cop", F(DR, 580.0))]
P[("PART 4", 1)] = [
    (None, F(DR, 598.0)), ("drives off a cliff", F(DR, 613.0)), ("straight into the jail parking lot", F(DR, 620.0)),
    ("in court he gets ninety days", F(DR, 626.0)), ("spongebob can't live with that", F(DR, 634.0)), ("the judge who has a robe", F(DR, 646.0))]
P[("PART 4", 2)] = [(None, F(DR, 655.0)), ("spongebob does the full", F(DR, 664.0))]
P[("PART 4", 3)] = [(None, F(KP, 785.2)), ("right after the verdict", F(KP, 799.0)), ("krabs notices the judge's gavel", F(KP, 804.6, 1.0, 1.12))]
P[("PART 4", 4)] = [
    (None, F(KP, rs("KP05", -12.0))),
    ("that's how you beat a conviction", Board([card(0.05, "STEP 1: FIND OUT THE JUDGE'S FAVORITE CARTOON", 960, 430, 1300),
                                                 card("it turns out", "STEP 2: EMPLOY HIM", 960, 640, 700)], "HOW TO BEAT A CONVICTION"))]

P[("PART 5", 0)] = [(None, F(ST, 108.0)), ("spongebob turns in a litterbug", F(ST, 75.0)), ("turns out to be a wanted criminal", F(ST, 138.0)), ("officer nancy reassures him", F(ST, 156.0))]
P[("PART 5", 1)] = [(None, F(CC, 137.0)), ("the most honest line", F(CC, rs("CC02", -1.2)))]
P[("PART 5", 2)] = [(None, F(CC, 74.0)), ("dress up as cops", F(CC, 116.0))]
P[("PART 5", 3)] = [(None, F(CC, 170.0)), ("he lets himself into the cell", F(CC, 193.5)), ("by the end", F(CC, rs("CC14", -6.0)))]

P[("PART 6", 0)] = [(None, F(KR, 12.0)), ("watch what it protects", F(KR, 15.0)), ("all the way up to solitary", F(KR, 21.0))]
P[("PART 6", 1)] = [(None, Board([card(0.05, "ROBBING A BANK", 960, 400, 520), card("going after", "STEALING A BURGER RECIPE", 960, 600, 760), stamp("gets you solitary", "SOLITARY", 1180, 700, 110, -8)], "SENTENCING GUIDE"))]
P[("PART 6", 2)] = [(None, F(GS, 96.0)), ("starts breaking into", F(GS, 361.0)), ("to empty their kitchens", F(GS, 394.0)), ("a cop stops him", F(GS, 418.0))]
P[("PART 6", 3)] = [(None, F(GS, 343.0))]
P[("PART 6", 4)] = [(None, F(GS, rs("GS05", -0.3))), ("krabs pays him off", F(GS, 543.0, 1.0, 1.1))]
P[("PART 6", 5)] = [(None, F(SS, 500.0)), ("hundreds of complaints", F(SS, 516.0)), ("holding a clarinet", F(SS, 570.0))]
P[("PART 6", 6)] = [(None, F(SS, 526.0)), ("spongebob starts to explain", F(SS, 586.0))]
P[("PART 6", 7)] = [(None, F(KS, 60.3, 1.0, 1.1, freeze=True)), ("plankton is heading for the door", F(KS, 74.0)), ("the officer mentions", F(KS, 79.0))]
P[("PART 6", 8)] = [(None, F(KS, 82.0)), ("the krusty krab becomes a prison", F(KS, 109.0))]
P[("PART 6", 9)] = [(None, F(KS, 247.0)), ("a better offer", F(KS, 259.0))]
P[("PART 6", 10)] = [(None, F(KS, 301.0, 1.0, 1.1)), ("the new arrivals have opinions", F(KS, 283.0))]
P[("PART 6", 11)] = [(None, F(LC, 88.0)), ("who stood on a barrel", F(LC, 104.0))]
P[("PART 6", 12)] = [(None, F(KS, 262.0)), ("charging the town", F(KS, 268.0, 1.02, 1.1))]
P[("ENDING", 0)] = [(None, F(KS, 364.0)), ("the officer shows up", F(KS, 409.0))]
P[("ENDING", 1)] = [(None, F(KS, 148.0))]

PARTS = {"PART 1": ("PART 1", "THE USUAL SUSPECTS"), "PART 2": ("PART 2", "BLAME THE BOMB?"), "PART 3": ("PART 3", "WRONG PERSON, EVERY TIME"),
         "PART 4": ("PART 4", "THE COURT OF \"OH, WHAT THE HECK\""), "PART 5": ("PART 5", "TO PROTECT AND SERVE"), "PART 6": ("PART 6", "FOLLOW THE MONEY")}
CLIPSRC_OVERRIDE = {"PO01": dict(crop_sub=True)}

# ---------- assembly ----------
def norm_toks(s): return [x for x in re.findall(r"[a-z']+", s.lower().replace("-", " ")) if x != "and"]
def anchor(sec, p, phrase):
    toks = norm_toks(phrase); ws = [w for w in AL[sec]["words"] if w["p"] == p]
    for k in range(len(ws)):
        if [w["w"] for w in ws[k:k + len(toks)]] == toks:
            for w in ws[k:]:
                if w["t"]: return w["t"][0]
    raise ValueError(f"anchor not found {sec} p{p}: {phrase}")

timeline, audio, CLIPI = [], [], []
cur = 0.0
def add_shot(t0, d, shot, extra=()):
    timeline.append([t0, d, shot, list(extra)])

def resolve_items(board, sec, p, ps):
    for it in board.items:
        if isinstance(it["t"], str): it["t"] = anchor(sec, p, it["t"]) - ps - 0.05
    board.items.sort(key=lambda x: x["t"])

def vo_para(sec, p, tail=0.28, lead=0.08):
    global cur
    par = AL[sec]["paragraphs"][p]; ps, pe = max(0, par["start"] - lead), par["end"] + tail
    audio.append((cur, load_audio(CR + f"vo/raw/{VO[sec]}.mp3", ps, pe - ps, 0.01), 0.0))
    plan = P[(sec, p)]; starts = [0.0 if a is None else anchor(sec, p, a) - ps - 0.05 for a, _ in plan]
    prev_src = None
    for i, (a, shot) in enumerate(plan):
        d = (starts[i + 1] if i + 1 < len(plan) else pe - ps) - starts[i]
        if shot == "BOOKINGS":
            rel = lambda ph: anchor(sec, p, ph) - ps - 0.05 - starts[i]
            shot = Board([pol(rel("squidward has done time"), S(GOW, rs("WN02", 7.5)), cap(GOW), 255, 540, 450, -3),
                          pol(rel("sandy has been handcuffed"), S(SK, 653.6), cap(SK), 725, 560, 450, 2.5),
                          pol(rel("mr krabs has been found guilty"), S(KP, 785.4), cap(KP), 1195, 535, 450, -2),
                          pol(rel("mrs puff the boating teacher"), S(BB, 566.6), cap(BB), 1665, 555, 450, 3)], "BIKINI BOTTOM P.D.  ·  BOOKINGS")
        elif shot == "TALLY":
            rel = lambda ph: anchor(sec, p, ph) - ps - 0.05 - starts[i]
            a7, a8 = rel("plankton is at seven"), rel("mrs puff is at eight")
            p0, p1 = rel("every time mrs puff gets arrested"), rel("against every time plankton does")
            q_end = rel("the guy with the evil laugh")
            shot = TallyCard("MRS. PUFF", "PLANKTON", 8, 7, [p0 + (p1 - p0) * k / 8 for k in range(8)], [p1 + (q_end - p1) * k / 7 for k in range(7)],
                             "*arrested or behind bars on screen · main series, Seasons 1–17", tot_r=a7, tot_l=a8)
        elif shot == "CTA":
            shot = StampCard("NOTICE TO VIEWERS", "Subscribing is still legal in Bikini Bottom.\nNo arrests for anything SpongeBob does.\n(Probably.)",
                             "SUBSCRIBED", anchor(sec, p, "subscribing is still legal") - ps - 0.05 - starts[i] + 0.9)
        elif isinstance(shot, Board):
            for it in shot.items:
                if isinstance(it["t"], str): it["t"] = anchor(sec, p, it["t"]) - ps - 0.05 - starts[i]
            shot.items.sort(key=lambda x: x["t"])
        extra = []
        if i > 0 or True:
            s_now = getattr(shot, "src", None)
            if isinstance(shot, FootShot):
                if prev_src is not None and s_now != prev_src: extra.append((0.0, "whoosh", -21))
            elif not isinstance(shot, (Board, QuoteCard, TallyCard, StampCard)): pass
            prev_src = s_now
        add_shot(cur + starts[i], d, shot, extra)
    cur += pe - ps

def clip(q, pre=0.12, post=0.30):
    global cur
    r = R[q]; ep = slug(r["ep"]); s0, e0 = (TRIM[q]["start"], TRIM[q]["end"]) if q in TRIM else (r["ep_start"], r["ep_end"])
    s, e = s0 - pre, e0 + post
    if os.environ.get("NOMUSIC"):   # speech-only stem from vocals_batch.py (music removed)
        a = load_audio(CR + f"audio_clean/{q}.vocals.wav", 0, None, 0.03); n = int(round((e - s) * SR))
        a = a[:n] if len(a) >= n else np.vstack([a, np.zeros((n - len(a), 2), np.float32)])
    else:
        a = load_audio(src(ep), s, e - s, 0.03)
    CLIPI.append(len(audio)); audio.append((cur, a, 0.0))
    add_shot(cur, e - s, FootShot(src(ep), s, 1.0, 1.04, tag=tag(ep), **CLIPSRC_OVERRIDE.get(q, {})))
    cur += e - s

def card_beat(shot, d, sfx=()):
    global cur
    add_shot(cur, d, shot, sfx); cur += d

last_sec = None
for item in SEQ:
    kind, sec = item[0], item[1]
    if ONLY and sec != ONLY: continue
    if sec != last_sec:
        if sec in PARTS: card_beat(PartCard(*PARTS[sec]), 2.6, [(0.0, "whoosh", -16)])
        last_sec = sec
    if kind == "vo": vo_para(sec, item[2])
    else: clip(item[2])
    if kind == "vo" and sec == "COLD OPEN" and item[2] == 4:
        card_beat(PartCard(None, "WHY IS EVERYONE IN BIKINI BOTTOM A CRIMINAL?", 104), 3.4, [(0.0, "whoosh", -14)])
if not ONLY or ONLY == "ENDING":
    card_beat(Black(), 2.2, [(0.05, "stamp", -4)])
total = cur

# clip loudness matching to narration
def speech_db(a):
    m = a.mean(1); n = 2400; fr = m[: len(m) // n * n].reshape(-1, n); db = 20 * np.log10(np.sqrt((fr ** 2).mean(1)) + 1e-9)
    g = db[db > db.max() - 20]; return float(g.mean()) if len(g) else -40.0
vo_db = np.median([speech_db(a) for i, (t, a, g) in enumerate(audio) if i not in CLIPI])
for i in CLIPI:
    t, a, g = audio[i]; audio[i] = (t, a, float(np.clip(vo_db - speech_db(a) - 0.5, -6, 20)))

if os.environ.get("DRY"):
    print("TOTAL", round(total, 2), "s =", f"{int(total//60)}:{total%60:04.1f}", "shots", len(timeline)); sys.exit()
if os.environ.get("AUDIO_ONLY"):   # rebuild soundtrack only; reuse an existing picture (VIDEO_SRC)
    sfx_events = []
    for t0, d, sh, extra in sorted(timeline, key=lambda x: x[0]):
        if not isinstance(sh, FootShot): sh.prep(d)
        for rt, name, db in list(getattr(sh, "sfx", [])) + extra: sfx_events.append((t0 + rt, name, db))
    cache = {}
    for t, name, db in sfx_events:
        if t >= total: continue
        if name not in cache: cache[name] = load_audio(SFXD + name + ".wav", 0, None, 0.0)
        audio.append((t, cache[name], db))
    wav = out.replace(".mp4", ".mix.wav"); mix(audio, total, wav); print("mix written", wav, round(total, 2)); sys.exit()
# ---------- render (lazy prep, free after use) ----------
vid = out.replace(".mp4", ".video.mp4"); wr = Writer(vid); sfx_events = []
timeline.sort(key=lambda x: x[0]); idx = 0; active = None
nframes = int(round(total * FPS))
for fi in range(nframes):
    t = fi / FPS
    while idx + 1 < len(timeline) and timeline[idx + 1][0] <= t + 1e-6: idx += 1
    if active is not idx:
        if active is not None:
            sh = timeline[active][2]
            for attr in ("f", "frames"):
                if hasattr(sh, attr): delattr(sh, attr)
            gc.collect()
        t0, d, sh, extra = timeline[idx]; sh.prep(d)
        for rt, name, db in list(getattr(sh, "sfx", [])) + extra: sfx_events.append((t0 + rt, name, db))
        active = idx
    t0, d, sh, _ = timeline[idx]
    wr.write(sh.frame(t - t0))
    if fi % 900 == 0: print(f"frame {fi}/{nframes}", flush=True)
wr.close()
cache = {}
for t, name, db in sfx_events:
    if t >= total: continue
    if name not in cache: cache[name] = load_audio(SFXD + name + ".wav", 0, None, 0.0)
    audio.append((t, cache[name], db))
wav = out.replace(".mp4", ".mix.wav"); mix(audio, total, wav)
loudnorm_mux(vid, wav, out)
edl = {"total": total, "shots": [(round(a, 2), round(b, 2), type(c).__name__, getattr(c, "src", "").split("/")[-1], round(getattr(c, "s", 0), 2)) for a, b, c, _ in timeline]}
json.dump(edl, open(out.replace(".mp4", ".edl.json"), "w"), indent=1)
print("rendered", out, round(total, 2), "s", measure(out))
