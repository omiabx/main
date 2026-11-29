"""Stage 4: full edit. Times in plans are VO-file seconds; clip in/out are verified source seconds (see 02_verification.md)."""
import glob, os, sys, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import engine as E

VO = {k: glob.glob(os.path.join(E.SCR, 'vo', 'in', k + '*.mp3'))[0] for k in
      ['7fc54467', '82c0fa19', '4938ddd1', '8ebdf751', 'c49d91cb', 'fcc7cb84', '9cf90c71']}
GAP = 0.12
audio, shots, sfx, tags, chapters = [], [], [], [], []
T = [0.0]
def now(): return T[0]

def S(src, t, **kw):
    d = dict(type='clip', src=src, mode=kw.pop('mode', 'fill')); d['in'] = t; d.update(kw); return d

def place(shot, at): s = dict(shot); s['at'] = at; shots.append(s)
def fx(name, at, db=None):
    D = dict(whoosh=-19, pop=-19, stamp=-10, typewriter=-17, ding=-16, hit=-9, scratch=-14, shutter=-11)
    sfx.append(dict(name=name, at=at, db=D[name] if db is None else db))
def tag(text, at, dur=3.2): tags.append(dict(text=text, at=at, dur=dur))

def vo(key, a, b, plan, cues=()):
    """plan: [(file_t, shot[, tagtext])]; cues: [(file_t, sfxname)]"""
    st = now(); audio.append(dict(kind='vo', path=VO[key], **{'in': a, 'out': b}, at=st))
    for k, item in enumerate(plan):
        ft, shot = item[0], item[1]
        at = st if k == 0 else st + (ft - a); place(shot, at)
        if len(item) > 2 and item[2]: tag(item[2], at + 0.15)
    for ft, name in cues: fx(name, st + (ft - a))
    T[0] = st + (b - a)

def clip(src, a, b, mode='pillar', tagtext=None, **kw):
    T[0] += GAP; st = now()
    path = E.SRC[src]
    audio.append(dict(kind='clip', path=path, **{'in': a, 'out': b}, at=st, rel_db=-1.0))
    place(S(src, a, mode=mode, **kw), st)
    if tagtext: tag(tagtext, st + 0.15)
    T[0] = st + (b - a) + GAP

def card(shot, dur, cues=()):
    st = now(); place(shot, st)
    for rt, name in cues: fx(name, st + rt)
    T[0] = st + dur

def part(n, title):
    chapters.append((now(), title))
    card(dict(type='partcard', label=f'PART {n}', title=title), 2.3, [(0.05, 'typewriter'), (0.78, 'stamp')])

def tally(l, r, pl=None, pr=None, new_left=True, new_right=True):
    s = dict(type='tally', left=l, right=r, new_left=new_left, new_right=new_right)
    if pl is not None or pr is not None: s.update(prev_left=pl, prev_right=pr)
    card(s, 1.45, [(0.25, 'ding')])

# ============================================================ COLD OPEN (chunk 1)
chapters.append((0.0, 'The card game'))
K = '7fc54467'
place(dict(type='polaroid', src='chum', t=17.6, caption='Welcome to the Chum Bucket (2002)', angle=2.5), 0.0); fx('shutter', 0.02)
T[0] = 0.30
vo(K, 0.00, 5.95, [(0.00, dict(type='black')), (2.60, S('chum', 42.1, z=(1.04, 1.10)), 'WELCOME TO THE CHUM BUCKET · 2002')], [(2.48, 'whoosh')])
shots[-1]['at'] = shots[-2]['at'] + 2.60; shots.pop(-2)  # keep polaroid under first 2.6 s
clip('chum', 86.95, 90.40)
vo(K, 6.10, 45.33, [
    (6.10, S('chum', 19.4)), (8.90, S('chum', 46.9, z=(1.0, 1.08))),
    (12.00, dict(type='contract', title='EMPLOYEE CONTRACT', lines=['EMPLOYEE:  SPONGEBOB SQUAREPANTS', 'POSITION:  FRY COOK', 'EMPLOYER:  MR. KRABS'], stamp='LOST', stamp_t=3.25, type_t=0.45, cps=30)),
    (16.35, S('chum', 163.3, fy=0.35)), (18.90, S('chum', 166.4, fy=0.35)), (21.90, S('chum', 179.2)),
    (23.60, S('chum', 197.3)), (25.00, S('chum', 203.2, z=(1.0, 1.05))), (26.55, S('chum', 435.9)), (28.40, S('chum', 445.1)),
    (30.45, S('chum', 469.1, fy=0.7)), (32.40, S('chum', 478.5)), (34.60, S('chum', 483.3)), (36.45, S('chum', 488.9)),
    (38.05, S('chum', 495.6, fy=0.3)), (40.00, S('chum', 535.0, fy=0.3)), (42.30, S('chum', 526.5))],
    [(11.92, 'whoosh'), (12.45, 'typewriter'), (13.30, 'typewriter'), (15.25, 'stamp'), (30.45, 'pop'), (32.40, 'pop'), (34.60, 'pop'), (36.45, 'pop')])
clip('chum', 536.55, 539.15)
vo(K, 45.45, 52.40, [(45.45, S('chum', 598.2)), (47.00, S('chum', 603.0)), (49.00, S('chum', 607.0, fy=0.3)), (50.30, S('chum', 616.3))])
clip('chum', 629.45, 633.75)
vo(K, 52.58, 66.60, [(52.58, S('chum', 633.9)), (53.64, S('chum', 43.0)), (56.90, S('chum', 634.6, z=(1.05, 1.12))),
                     (60.19, S('chum', 645.2)), (63.60, S('chum', 649.6))])
clip('chum', 663.00, 667.65)
vo(K, 67.07, 82.62, [(67.07, S('strike', 179.6)), (69.50, S('fired', 187.6)), (71.50, S('bummer', 155.6)),
                     (73.46, S('strike', 586.6)), (76.00, S('strike', 147.6)),
                     (79.09, S('strike', 703.8, freeze=True, z=(1.0, 1.08)))])
T[0] += 0.35

# ============================================================ PART 1 (chunk 2)
K = '82c0fa19'
part(1, 'MAY I TAKE YOUR ORDER?')
vo(K, 0.00, 13.41, [(0.00, S('helpwanted', 126.0)), (3.19, S('helpwanted', 145.5), 'HELP WANTED · 1999'),
                    (7.66, S('helpwanted', 149.3, z=(1.0, 1.10))), (10.50, S('helpwanted', 158.2))])
clip('helpwanted', 151.40, 153.35)
vo(K, 13.77, 26.14, [(13.77, S('helpwanted', 159.3)), (16.70, S('helpwanted', 171.0)), (19.60, S('helpwanted', 162.5)), (22.50, S('helpwanted', 166.6))])
clip('helpwanted', 173.75, 177.30)
vo(K, 26.53, 36.28, [(26.53, S('helpwanted', 180.2)), (29.00, S('helpwanted', 188.7)), (32.87, S('chum', 46.9, z=(1.0, 1.1)))])
T[0] += 0.3

# ============================================================ PART 2 (chunk 3)
K = '4938ddd1'
part(2, 'THE PAYCHECK')
vo(K, 0.00, 20.87, [(0.00, S('strike', 16.0)), (4.68, S('strike', 21.6)), (10.43, S('strike', 60.3), 'SQUID ON STRIKE · 2001'),
                    (12.97, S('strike', 64.9)), (16.41, S('strike', 73.6))])
clip('strike', 76.55, 81.50)
bill = S('strike', 84.6, freeze=True, z=(1.0, 1.10), fy=0.45,
         circle=[dict(cx=0.56, cy=0.345, rx=0.21, ry=0.065, ang=9, t=3.3), dict(cx=0.475, cy=0.625, rx=0.21, ry=0.07, ang=12, t=4.7)])
vo(K, 21.25, 39.54, [(21.25, S('strike', 81.7)), (24.38, S('strike', 92.6)), (28.63, bill), (34.92, S('strike', 98.6))],
   [(28.63 + 3.3, 'pop'), (28.63 + 4.7, 'pop')])
clip('strike', 97.95, 107.00)
vo(K, 39.87, 43.32, [(39.87, S('strike', 105.6, freeze=True, z=(1.0, 1.15)))])
vo(K, 43.78, 53.95, [(43.78, S('bummer', 13.0), 'BUMMER VACATION · 2006'), (46.40, S('bummer', 29.6)), (50.40, S('bummer', 632.0)), (51.82, S('bummer', 635.3))])
clip('bummer', 636.30, 642.80)
chair = lambda z, fx_, fy_: S('training', 415.6, freeze=True, z=z, fx=fx_, fy=fy_)
vo(K, 54.34, 70.13, [(54.34, S('training', 397.0), 'KRUSTY KRAB TRAINING VIDEO · 2002'), (57.33, S('training', 400.2)),
                     (60.90, chair((1.0, 1.08), 0.5, 0.5)), (66.64, chair((1.45, 1.55), 0.42, 0.85)), (68.40, chair((1.6, 1.72), 0.85, 0.75))],
   [(65.95, 'hit')])
clip('training', 417.35, 421.90)
vo(K, 70.53, 97.68, [(70.53, S('training', 418.0)), (73.50, S('training', 420.6)), (77.26, S('bornagain', 585.3), 'BORN AGAIN KRABS · 2003'),
                     (81.56, S('bornagain', 578.5)), (85.40, S('bornagain', 575.3)), (90.50, S('bornagain', 553.0)),
                     (93.50, S('bornagain', 546.0)), (96.08, S('bornagain', 585.7))])
clip('bornagain', 584.45, 591.40)
vo(K, 98.03, 104.40, [(98.03, S('bornagain', 606.0)), (101.90, S('bornagain', 604.6))])
clip('bornagain', 612.90, 614.35)
card(dict(type='tags', tags=[dict(big='62¢', small='BORN AGAIN KRABS (2003)', t=0.2, angle=2),
                             dict(big='A NICKEL', small="YOU'RE FIRED (2013)", t=1.0, angle=-2),
                             dict(big='$50', small='PAID TO KRABS · CHUM BUCKET (2002)', t=1.8, angle=-1.5),
                             dict(big='ONE COIN', small="> A YEAR'S PAY · BUMMER VACATION (2006)", t=2.6, angle=1.5)]),
     4.6, [(0.2, 'pop'), (1.0, 'pop'), (1.8, 'pop'), (2.6, 'pop')])

# ============================================================ PART 3 (chunk 4)
K = '8ebdf751'
part(3, 'EVERY TIME THE DOOR OPENED')
vo(K, 0.00, 37.57, [(0.00, dict(type='tally', left=None, right=None)), (6.05, S('naturepants', 193.6)),
                    (12.27, S('naturepants', 136.6), 'NATURE PANTS · 1999'), (17.24, S('naturepants', 143.6)), (22.38, S('naturepants', 151.6)),
                    (24.80, S('naturepants', 155.6)), (28.47, S('naturepants', 158.8)), (31.70, S('naturepants', 196.6)),
                    (34.87, S('naturepants', 200.0)), (36.58, S('naturepants', 201.3))])
clip('naturepants', 202.45, 206.45)
vo(K, 38.00, 48.76, [(38.00, S('naturepants', 581.0)), (40.84, S('naturepants', 597.4)), (43.04, S('naturepants', 649.6)),
                     (45.00, S('naturepants', 657.6)), (46.03, S('naturepants', 658.6))])
clip('naturepants', 669.70, 673.20)
tally(1, 1)
vo(K, 49.24, 63.52, [(49.24, S('naturepants', 674.6)), (52.39, S('bummer', 155.6)), (55.67, S('chum', 44.0)),
                     (58.64, S('chum', 178.6)), (60.50, S('chum', 297.6))])
clip('chum', 296.85, 302.45)
tally(2, 2, 1, 1)
vo(K, 63.91, 70.26, [(63.91, S('bornagain', 589.4, z=(1.0, 1.1))), (66.00, S('bornagain', 621.6)), (68.30, S('bornagain', 640.3))])
tally(3, 3, 2, 2)
vo(K, 70.68, 79.87, [(70.68, S('bummer', 29.0)), (74.00, S('bummer', 33.6)), (77.80, S('bummer', 39.6))])
clip('bummer', 95.95, 99.75)
vo(K, 80.26, 91.75, [(80.26, S('bummer', 123.0)), (81.90, S('bummer', 136.6)), (83.32, S('bummer', 155.7)),
                     (85.37, S('bummer', 609.4)), (89.16, S('bummer', 605.0))])
clip('bummer', 614.85, 622.40)
tally(4, 4, 3, 3)
vo(K, 92.24, 100.27, [(92.24, S('fired', 128.6), "SPONGEBOB, YOU'RE FIRED · 2013"), (95.07, S('fired', 141.6)), (97.54, S('fired', 152.0))])
clip('fired', 158.35, 163.15)
clip('fired', 180.70, 186.45)
vo(K, 100.62, 107.08, [(100.62, S('fired', 433.6)), (104.11, S('fired', 472.0))])
clip('fired', 689.10, 692.15)
vo(K, 107.49, 116.25, [(107.49, S('fired', 810.0)), (109.00, S('fired', 885.6)), (110.50, S('fired', 926.2)), (111.37, S('fired', 947.6)),
                       (112.90, S('fired', 1055.0)), (114.57, S('fired', 1059.4))])
clip('fired', 1077.25, 1078.85)
vo(K, 116.66, 120.70, [(116.66, S('fired', 1238.6))])
clip('fired', 1247.50, 1250.30)
vo(K, 121.11, 124.66, [(121.11, S('fired', 1301.6))])
tally(5, 5, 4, 4)
vo(K, 125.10, 138.86, [(125.10, S('movie', 384.0), 'THE SPONGEBOB SQUAREPANTS MOVIE · 2004'), (129.80, S('movie', 17.0)), (132.50, S('movie', 39.6)),
                       (134.60, S('movie', 30.0)), (137.07, S('movie', 425.6))])
clip('movie', 507.85, 512.10)
vo(K, 139.29, 148.99, [(139.29, S('movie', 841.0)), (141.60, S('movie', 875.6)), (144.29, S('movie', 888.6)), (146.50, S('movie', 893.0))])
clip('movie', 904.90, 906.05)
vo(K, 149.41, 162.30, [(149.41, S('movie2', 157.6)), (153.40, S('movie2', 214.0)), (155.69, S('movie2', 258.6)),
                       (157.84, S('movie2', 262.0)), (160.66, S('movie2', 226.6))])
clip('movie2', 248.80, 253.75)
T[0] += 0.3

# ============================================================ DETOUR: THE NEWS (chunk 5)
K = 'c49d91cb'
chapters.append((now(), 'SpongeBob makes the news'))
vo(K, 0.00, 32.95, [
    (0.00, S('fired', 690.0)),
    (3.17, dict(type='typed', title='NEW YORK POST · OCT. 30, 2013', lines=['"...MOOCHING OFF THE SOCIAL', '    SERVICES OF BIKINI BOTTOM..."'], size=(1500, 460), fs=52, lh=90, cps=38, type_t=0.3)),
    (12.02, dict(type='typed', title='CABLE NEWS, 2013', lines=['FOX & FRIENDS: "MOOCHING OFF', '               SOCIAL SERVICES"', 'MSNBC: AL SHARPTON ANSWERS BACK'], size=(1500, 520), fs=46, lh=84, cps=45, type_t=0.25, angle=1.5)),
    (17.14, S('fired', 633.0)), (21.00, S('fired', 681.0)), (24.02, S('fired', 437.0)), (26.45, S('fired', 1241.0)), (30.00, S('fired', 184.0))],
    [(0.00, 'scratch'), (3.10, 'whoosh'), (3.50, 'typewriter'), (4.40, 'typewriter'), (12.00, 'whoosh'), (12.30, 'typewriter'), (13.20, 'typewriter')])
T[0] += 0.3

# ============================================================ PART 4 (chunk 6)
K = 'fcc7cb84'
part(4, 'THE PASSION TAX')
slips_txt = ['WOULD HAVE VOLUNTEERED', 'THE WORK IS ITS OWN REWARD']
vo(K, 0.00, 39.76, [
    (0.00, dict(type='typed', title='THE STUDY · 2020', lines=['KIM, CAMPBELL, SHEPHERD & KAY', 'JOURNAL OF PERSONALITY AND SOCIAL PSYCHOLOGY',
                                                              '"UNDERSTANDING CONTEMPORARY FORMS', '    OF EXPLOITATION"'], size=(1560, 600), fs=40, lh=74, cps=42, type_t=0.3)),
    (12.43, S('strike', 100.6)), (14.30, S('chum', 450.0)), (17.00, S('fired', 1067.6)), (21.68, S('strike', 80.7, freeze=True, z=(1.0, 1.1))),
    (25.82, dict(type='slips', texts=slips_txt, show=[2.82, 7.2], checks=[None, None]))],
    [(0.3, 'typewriter'), (1.2, 'typewriter'), (25.82 + 2.82, 'pop'), (25.82 + 7.2, 'pop')])
clip('chum', 663.10, 665.20)
card(dict(type='slips', texts=slips_txt, show=[-1, -1], checks=[0.15, None]), 1.3, [(0.15, 'stamp')])
clip('strike', 76.55, 81.50)
card(dict(type='slips', texts=slips_txt, show=[-1, -1], checks=[-1, 0.15]), 1.3, [(0.15, 'stamp')])
vo(K, 40.00, 67.90, [(40.00, dict(type='slips', texts=slips_txt, show=[-1, -1], checks=[-1, -1])), (43.83, S('strike', 179.6)),
                     (47.20, S('bummer', 616.6)), (50.10, S('strike', 105.6, freeze=True, z=(1.1, 1.2))), (54.36, S('naturepants', 159.0)),
                     (57.00, S('naturepants', 196.9)), (59.69, S('naturepants', 199.6)), (62.67, S('naturepants', 203.2, z=(1.0, 1.1))),
                     (66.42, S('naturepants', 670.6))])
T[0] += 0.3

# ============================================================ PART 5 (chunk 7)
K = '9cf90c71'
part(5, 'ONE ETERNITY LATER')
vo(K, 0.00, 12.37, [(0.00, S('strike', 147.6)), (3.86, S('strike', 586.6)), (8.14, S('strike', 110.6))])
clip('strike', 120.35, 125.80)
vo(K, 12.69, 14.56, [(12.69, S('strike', 129.6))])
clip('strike', 147.10, 151.80)
vo(K, 15.06, 23.51, [(15.06, S('strike', 155.0)), (17.85, S('strike', 174.6)), (20.59, S('strike', 177.6))])
clip('strike', 176.90, 182.20)
tally(6, '?', 5, 5, new_left=True, new_right=True)
vo(K, 24.01, 33.86, [(24.01, S('rail1946', 15.6)), (26.84, S('rail1946', 1.0), 'UNIVERSAL NEWSREEL · MAY 23, 1946'),
                     (28.63, S('rail1946', 11.6)), (31.75, S('rail1946', 22.6))], [(24.01, 'whoosh')])
clip('rail1946', 54.00, 62.30)
vo(K, 34.31, 45.64, [(34.31, S('strike', 535.3)), (37.60, S('strike', 538.0)), (41.75, S('strike', 553.0)), (43.66, S('strike', 577.0))])
clip('strike', 549.15, 551.75)
vo(K, 46.03, 55.67, [(46.03, S('strike', 587.0)), (48.07, S('strike', 596.6)), (51.93, S('strike', 601.6)), (53.90, S('strike', 603.0))])
clip('strike', 604.60, 608.35)
clip('strike', 613.35, 620.10)
vo(K, 56.08, 64.12, [(56.08, S('strike', 629.6)), (59.48, S('strike', 639.3)), (62.08, S('strike', 657.6))])
clip('strike', 681.65, 689.05)
vo(K, 64.47, 73.87, [(64.47, dict(type='typed', title='DEBT BONDAGE', lines=['UN SUPPLEMENTARY CONVENTION, 1956:', '"...THE LENGTH AND NATURE OF THOSE',
                                                                        ' SERVICES ARE NOT RESPECTIVELY', ' LIMITED AND DEFINED"'], size=(1400, 600), fs=42, lh=80, cps=40, type_t=0.3)),
                     (69.79, S('strike', 688.4))], [(64.47, 'whoosh'), (64.80, 'typewriter'), (65.80, 'typewriter')])
clip('strike', 690.65, 699.30)
tally(6, 6, 6, '?', new_left=False, new_right=True)
# narrator card + skeleton reveal (original audio), then the last VO line over a slow push on the skeletons
T[0] += GAP; st = now()
audio.append(dict(kind='clip', path=E.SRC['strike'], **{'in': 700.45, 'out': 704.60}, at=st, rel_db=-1.0, fade_ms=200))
place(S('strike', 700.45, mode='pillar'), st)
T[0] = st + 4.15
vo(K, 73.87, 78.35, [(73.87, S('strike', 704.4, freeze=True, z=(1.0, 1.07)))])
T[0] += 1.1  # hold a beat
place(dict(type='black'), now()); T[0] += 1.0

EDL = dict(audio=audio, shots=shots, sfx=sfx, tags=tags, duration=round(now(), 2))

if __name__ == '__main__':
    print('duration', EDL['duration'], 'shots', len(shots), 'sfx', len(sfx))
    for t, n in chapters: print(f'{int(t // 60)}:{int(t % 60):02d} {n}')
    json.dump(dict(chapters=chapters, duration=EDL['duration']), open(os.path.join(E.HERE, 'chapters.json'), 'w'))
    if len(sys.argv) > 1:
        import time; t0 = time.time(); m = E.render(EDL, sys.argv[1])
        print('rendered in', round(time.time() - t0), 's | final', m['final_i'], 'LUFS, TP', m['final_tp'])
