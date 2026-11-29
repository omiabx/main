"""Stage 3: 60-second style test (cold open up to Krabs's 'fifty bucks' line)."""
import glob, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import engine as E

VO1 = glob.glob(os.path.join(E.SCR, 'vo', 'in', '7fc54467*.mp3'))[0]
CHUM = E.SRC['chum']
GAP = 0.12

audio, shots, sfx, tags = [], [], [], []
t = 0.30  # VO starts just after the polaroid shutter

def vo(a, b):
    global t
    audio.append(dict(kind='vo', path=VO1, **{'in': a, 'out': b}, at=t)); st = t; t += (b - a); return st

def clip(src_in, src_out, mode='pillar', **kw):
    global t
    t += GAP; st = t
    audio.append(dict(kind='clip', path=CHUM, **{'in': src_in, 'out': src_out}, at=st, rel_db=-1.0))
    shots.append(dict(type='clip', src='chum', **{'in': src_in}, at=st, mode=mode, **kw))
    t += (src_out - src_in) + GAP

def broll(vo_start_abs, vo_file0, plan):
    """plan: list of (file_time, shot-dict) -> placed at VO-relative absolute time."""
    for ft, s in plan:
        s = dict(s); s['at'] = vo_start_abs + (ft - vo_file0); shots.append(s)

def C(src_in, **kw): return dict(type='clip', src='chum', **{'in': src_in}, mode='fill', **kw)

# ---- A: "On January twenty-first ... in a card game."
a0 = vo(0.00, 5.95)
shots.append(dict(type='polaroid', src='chum', t=17.6, caption='Welcome to the Chum Bucket (2002)', angle=2.5, at=0.0))
sfx.append(dict(name='shutter', at=0.02, db=-11))
shots.append(dict(C(42.1, z=(1.04, 1.10)), at=2.9)); sfx.append(dict(name='whoosh', at=2.78, db=-19))
tags.append(dict(text='WELCOME TO THE CHUM BUCKET · 2002', at=3.05, dur=3.2))

# ---- clip: "I bet your contract, and I lost."
clip(86.95, 90.40)

# ---- B: "He'd been playing cards ... a single patty."
b0 = vo(6.10, 45.33)
broll(b0, 6.10, [
    (6.10, C(19.4)),                     # Krabs heads for the Chum Bucket
    (8.90, C(46.9, z=(1.0, 1.08))),      # $$ eyes: "he never lost"
    (12.00, dict(type='contract', title='EMPLOYEE CONTRACT',
                 lines=['EMPLOYEE:  SPONGEBOB SQUAREPANTS', 'POSITION:  FRY COOK', 'EMPLOYER:  MR. KRABS'],
                 stamp='LOST', stamp_t=3.25, type_t=0.45, cps=30)),
    (16.35, C(163.3, fy=0.35)),          # Plankton gloating
    (18.90, C(166.4, fy=0.35)),          # Plankton pointing: threw the games
    (21.90, C(179.2)),                   # cage flying to the Chum Bucket
    (23.60, C(197.3)),                   # SpongeBob in the spotlight
    (25.00, C(203.2, z=(1.0, 1.05))),    # 'SCIENCE!' calendar
    (26.55, C(435.9)),                   # replica kitchen reveal
    (28.40, C(445.1)),                   # SpongeBob at the fryer
    (30.45, C(469.1, fy=0.7)),           # fancy shoes
    (32.40, C(478.5)),                   # bubble bath + ice cream
    (34.60, C(483.3)),                   # toy seahorse
    (36.45, C(488.9)),                   # bedtime story
    (38.05, C(495.6, fy=0.3)),           # Plankton loses it (mallet)
    (40.00, C(535.0, fy=0.3)),           # Plankton's steaming hands
    (42.30, C(526.5)),                   # 'nah'
])
cut_t = lambda ft: b0 + ft - 6.10
sfx += [dict(name='whoosh', at=cut_t(11.92), db=-19), dict(name='typewriter', at=cut_t(12.45), db=-17),
        dict(name='typewriter', at=cut_t(13.30), db=-17), dict(name='stamp', at=cut_t(15.25), db=-9),
        dict(name='pop', at=cut_t(30.45), db=-20), dict(name='pop', at=cut_t(32.40), db=-20),
        dict(name='pop', at=cut_t(34.60), db=-20), dict(name='pop', at=cut_t(36.45), db=-20)]

# ---- clip: "Tell you what, half-pint, why don't you ask me later?"
clip(536.55, 539.15)

# ---- C: "Eventually ... one condition."
c0 = vo(45.45, 52.40)
broll(c0, 45.45, [
    (45.45, C(598.2)),                   # Krusty Krab exterior
    (47.00, C(603.0)),                   # Krabs + OUT OF BUSINESS sign
    (49.00, C(607.0, fy=0.3)),           # Plankton begging on Krabs's nose
    (50.30, C(616.3)),                   # Krabs eyes the sign
])

# ---- clip: "How 'bout you give me fifty bucks, and I'll take him off your hands."
clip(629.45, 633.75)
EDL = dict(audio=audio, shots=shots, sfx=sfx, tags=tags, duration=round(t + 0.25, 2))

if __name__ == '__main__':
    out = sys.argv[1]
    import time; t0 = time.time()
    m = E.render(EDL, out)
    print('rendered', out, EDL['duration'], 's in', round(time.time() - t0), 's | final', m['final_i'], 'LUFS, TP', m['final_tp'])
