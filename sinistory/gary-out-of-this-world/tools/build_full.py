"""Stage 4: the full video.

  python3 build_full.py --preview          contact sheet of every shot's middle frame
  python3 build_full.py --chunk I N        render chunk I of N (run N of these in parallel)
  python3 build_full.py --assemble N       concat the chunks, mix the audio, master, write renders/full.mp4

The edit is a list of items anchored to phrases in each section's voiceover
(word timestamps in media/vo/full/*.words.json), so cuts land on words and a
re-voiced section only needs a new words file.
"""
import json, os, sys, wave, subprocess
import numpy as np
from PIL import Image, ImageDraw
from sinlib import *
import fullgfx as fx

VO_DIR = os.path.join(G, 'media', 'vo', 'full')
ARCH = '/tmp/claude-0/s/228113931728/scratchpad/archival/explorer1958.mpeg'

# ---------------------------------------------------------------- labels (US air dates, Wikipedia season pages)
SL = 'SLEEPY TIME · 2000'; JH = 'JELLYFISH HUNTER · 2001'; TS = 'TUTOR SAUCE · 2015'
PI = 'PINEAPPLE INVASION · 2016'; SU = "YOUR SHOE'S UNTIED · 2001"; GB = 'GARY TAKES A BATH · 2003'
TR = 'TREATS! · 2012'; CS = 'CULTURE SHOCK · 1999'; SS = 'SOMETHING SMELLS · 2000'; PA = 'THE PAPER · 2000'
LC = 'LIBRARY CARDS · 2018'; OD = 'OPPOSITE DAY · 1999'; KI = 'KARATE ISLAND · 2006'; PP = "PLANKTON'S PET · 2013"
SR_ = 'SPONGE ON THE RUN · 2020'; HY = 'HAVE YOU SEEN THIS SNAIL? · 2005'; CG = 'CHATTERBOX GARY · 2018'
CA = 'CONCEPT ART · KRISTINA VARDAZARYAN'
KIF = 'karate_island_dvd_cc.mp4'; HYF = 'wheres_gary.mp4'   # captioned copies: always crop from the top (y=0)

CLIPS = {  # key: (file, in, out, label, y)
    'cold_beware': ('s1d2.mp4', 8226.3, 8229.9, SL, 60),
    'jelly_bill': ('s2d3.mp4', 4582.85, 4586.2, JH, None),
    'tutor_pet': ('s9d2.mp4', 6489.45, 6493.85, TS, None),
    'tutor_go': ('s9d2.mp4', 6499.62, 6502.93, TS, None),
    'tutor_cop1': ('s9d2.mp4', 6535.95, 6540.1, TS, None),
    'tutor_cop2': ('s9d2.mp4', 6549.8, 6555.35, TS, None),
    'pi_entrust': ('s9d4.mp4', 4276.6, 4280.6, PI, None),
    'shoe_attn': ('s2d1.mp4', 676.9, 681.7, SU, None),
    'bath_skin': ('s2d2.mp4', 6745.25, 6751.4, GB, None),
    'treats_4am': ('s8d4.mp4', 1616.1, 1621.9, TR, None),
    'treats_photo': ('s8d4.mp4', 1970.55, 1977.9, TR, None),
    'treats_nice': ('s8d4.mp4', 1983.45, 1985.95, TR, None),
    'culture_poetry': ('s1d2.mp4', 1789.9, 1806.3, CS, None),
    'sleepy_salt': ('s1d2.mp4', 8059.45, 8064.9, SL, None),
    'opp_spirit': ('s1d2.mp4', 924.5, 928.2, OD, None),
    'pi_shell': ('s9d4.mp4', 4513.8, 4518.5, PI, None),
    'pi_lost': ('s9d4.mp4', 4588.1, 4592.5, PI, None),
    'pi_center': ('s9d4.mp4', 4598.45, 4603.7, PI, None),
    'ppet_shelter': ('s9d2.mp4', 877.05, 881.1, PP, None),
    'sotr_firstday': ('sotr_07.mp4', 56.6, 66.7, SR_, None),
    'sotr_hello': ('sotr_07.mp4', 83.7, 86.3, SR_, None),
    'hysts_run': (HYF, 1254.72, 1256.28, HY, 0),
    'sotr_royal': ('sotr_06.mp4', 95.1, 104.6, SR_, None),
    'sotr_another': ('sotr_06.mp4', 112.2, 116.4, SR_, None),
    'sotr_depleted': ('sotr_06.mp4', 123.95, 133.25, SR_, None),
    'chatter_dream': ('t4_4.mp4', 134.5, 147.3, CG, None),
    'end_beware': ('s1d2.mp4', 8226.3, 8229.9, SL, 60),
    'end_meow': ('s1d2.mp4', 923.35, 924.3, OD, None),
}
PAD = 0.12   # silence around each inserted clip

# ---------------------------------------------------------------- edit-list items
class Item:
    def __init__(self, kind, **kw): self.kind = kind; self.__dict__.update(kw)
def SEC(name, lead=0.3): return Item('sec', name=name, lead=lead)
def V(phrase, maker, sfx=(), d=0.0): return Item('v', phrase=phrase, maker=maker, sfx=sfx, d=d)
def CL(key, after=None, maker=None, sfx=()): return Item('clip', key=key, after=after, maker=maker, sfx=sfx)
def GAP(after, dur, maker=None, sfx=()): return Item('gap', after=after, dur=dur, maker=maker, sfx=sfx)

def VID(src, t, label, **kw): return lambda c: video_shot(src, t, c.dur, label, **kw)
def FRZ(src, t, label, **kw): return lambda c: video_shot(src, t, c.dur, label, freeze=True, **kw)

def POL(src, t, caption, top=False, angle=-3.0):
    def mk(c):
        im = fx.still(src, t)
        if top:
            raw = read_frames(src, t, 0.1)[0]; fw, fh = raw.size
            im = raw.crop((0, 0, fw, int(fw * 9 / 16)))
        card = polaroid(im, caption)
        n = int(round(c.dur * FPS))
        def frame(k):
            tt = k / FPS
            bg = NAVY.copy().convert('RGBA')
            s = 1.12 - 0.12 * ease(tt / 0.14) + 0.025 * (tt / c.dur)
            place(bg, card, W / 2, H / 2 + 10, s, angle)
            if tt < 0.12:
                bg.alpha_composite(Image.new('RGBA', (W, H), (255, 255, 255, int(170 * (1 - tt / 0.12)))))
            return bg
        return n, frame
    return mk

def ART(name, **kw): return lambda c: fx.still_shot(fx.art(name), c.dur, CA, **kw)

# SFX shorthands
def S(name, at=None, peak=None):
    return (name, at, peak)
SOUNDS = {
    'shutter': (sfx_shutter, 0.45), 'whoosh': (sfx_whoosh, 0.30), 'stamp': (sfx_stamp, 0.65), 'pop': (sfx_pop, 0.28),
    'ding': (fx.sfx_ding, 0.30), 'scratch': (sfx_scratch, 0.42), 'type': (lambda: sfx_typewriter(1.2), 0.28),
}
SHUT = (S('shutter'),); WHOOSH = (S('whoosh', -0.02),); STAMP = (S('stamp'),)

# ---------------------------------------------------------------- the edit
EDL = [
    # ---------------- COLD OPEN (the approved style-test cut)
    SEC('s0_cold_open', lead=0.0),
    V('Gary is supposed', VID('s1d2.mp4', 8056.0, SL, y=100)),
    V("He's a pet", VID('s2d1.mp4', 666.0, SU, y=60)),
    V('But in season', POL('s1d2.mp4', 8150.0, 'Sleepy Time, 2000'), SHUT),
    V('SpongeBob climbs', VID('s1d2.mp4', 8155.0, SL, y=80), d=-0.03),
    V('and Gary is standing', VID('s1d2.mp4', 8180.0, SL, y=40), d=-0.01),
    V('reading poetry', VID('s1d2.mp4', 8195.0, SL, y=50, z=(1.0, 1.08)), d=-0.04),
    CL('cold_beware', after='says this'),
    V('Poriferan is', lambda c: dictionary_shot(c.dur, t_under=c.at('sponge')), (S('type', 0.05), S('pop', 'sponge'))),
    V('So Gary knows', VID('s1d2.mp4', 8210.0, SL, y=20), d=-0.02),
    V('and his owner', VID('s2d1.mp4', 680.0, SU, y=120), d=-0.01),
    V('forgets how', VID('s2d1.mp4', 683.0, SU, y=70, z=(1.0, 1.06)), d=-0.03),
    GAP('own shoes', 0.4, VID('s9d4.mp4', 4586.0, PI, z=(1.0, 1.10), anchor=(0.6, 0.5)), (S('scratch', -0.02),)),
    V('In twenty twenty', lambda c: record_wide_shot(c.dur, t_stamp=c.at('government')), (S('whoosh', -0.02), S('stamp', 'government'))),
    V("is Gary's", lambda c: record_close_shot(c.dur, c.at("Gary's"), c.at('ancient')), (S('pop', "Gary's"), S('pop', 'ancient')), d=-0.05),
    V("So let's figure", VID('s9d4.mp4', 4463.3, PI, z=(1.0, 1.06), anchor=(0.7, 0.6)), d=-0.03),
    V('Part one', lambda c: chapter_shot(c.dur, 'PART 1', ['WHO ACTUALLY RUNS', 'THE PINEAPPLE?']), WHOOSH, d=-0.02),
    V('Because honestly', lambda c: with_circle(video_shot('s9d4.mp4', 4318.3, c.dur, PI, z=(1.0, 1.08), anchor=(0.45, 0.5), freeze=True),
                                                c.at('Gary'), (830, 330, 1170, 720)), (S('pop', 'Gary'),), d=-0.01),

    # ---------------- PART ONE
    SEC('s1_part1', lead=0.35),
    V('I went through', lambda c: fx.search_shot(c.dur, 'SPONGEBOB WIKI  ·  CATEGORY: TRANSCRIPTS', None, 0,
                                                  counter=(c.at('all'), c.at('transcripts'), 1180, 'TRANSCRIPTS SEARCHED')),
      (S('ding', 'transcripts'),)),
    V('Take the season two', POL('s2d3.mp4', 4578.0, 'Jellyfish Hunter, 2001'), SHUT),
    V('Somebody cuts', VID('s2d3.mp4', 4578.0, JH)),
    V('and SpongeBob already', VID('s2d3.mp4', 4580.0, JH)),
    CL('jelly_bill', after='who to blame'),
    V('Paying the bills', VID('s2d3.mp4', 4586.3, JH, z=(1.0, 1.08))),
    V('In the season nine episode Tutor', POL('s9d2.mp4', 6493.5, 'Tutor Sauce, 2015'), SHUT),
    V('Mr. Krabs tries', VID('s9d2.mp4', 6466.0, TS)),
    V('and when that goes', VID('s9d2.mp4', 6520.0, TS)),
    V('he tries a pep', VID('s9d2.mp4', 6485.0, TS)),
    CL('tutor_pet', after='pep talk'),
    V('SpongeBob thinks', VID('s9d2.mp4', 6493.9, TS)),
    V('Mr. Krabs means it', VID('s9d2.mp4', 6496.0, TS)),
    CL('tutor_go', after='steering wheel'),
    V('And Gary just does it', FRZ('s9d2.mp4', 6509.3, TS, z=(1.0, 1.1))),
    V('He takes the boat', VID('s9d2.mp4', 6503.5, TS, z=(1.0, 1.08))),
    V('while the actual student', FRZ('s9d2.mp4', 6511.2, TS, z=(1.0, 1.08))),
    V('And of course', VID('s9d2.mp4', 6532.0, TS)),
    CL('tutor_cop1', after='whole thing'),
    CL('tutor_cop2'),
    V("What's crazy", VID('s9d2.mp4', 6541.0, TS)),
    V('The whole complaint', FRZ('s9d2.mp4', 6506.4, TS, z=(1.12, 1.0))),
    V('Then in Pineapple Invasion', POL('s9d4.mp4', 4275.0, 'Pineapple Invasion, 2016'), SHUT),
    V('SpongeBob takes the Krabby', VID('s9d4.mp4', 4271.5, PI)),
    CL('pi_entrust', after='in charge of it'),
    V('Plankton shows up', VID('s9d4.mp4', 4291.0, PI)),
    V('and Gary slams', VID('s9d4.mp4', 4299.0, PI)),
    V('then goes back', VID('s9d4.mp4', 4318.0, PI, z=(1.0, 1.08))),
    V('When Plankton finally', VID('s9d4.mp4', 4375.0, PI)),
    V('a light bulb', VID('s9d4.mp4', 4463.3, PI, z=(1.0, 1.06), anchor=(0.7, 0.6)), (S('ding', 0.25),)),
    V('and he builds', VID('s9d4.mp4', 4471.0, PI)),
    V('the ceiling fan', VID('s9d4.mp4', 4472.2, PI)),
    V('and a basketball', FRZ('s9d4.mp4', 4473.9, PI, z=(1.0, 1.08))),
    V('Think about that', VID('s9d4.mp4', 4500.0, PI)),
    V('Gary did it', FRZ('s9d4.mp4', 4477.9, PI, z=(1.0, 1.1))),
    V('Now, remember SpongeBob', POL('s2d1.mp4', 692.0, "Your Shoe's Untied, 2001"), SHUT),
    V('SpongeBob gives up', VID('s2d1.mp4', 672.0, SU)),
    V('and Gary meows', VID('s2d1.mp4', 674.0, SU)),
    CL('shoe_attn', after='being nice'),
    V('Gary ties the shoes', VID('s2d1.mp4', 685.5, SU)),
    V('Then he lifts', VID('s2d1.mp4', 690.4, SU)),
    V("and he's wearing", FRZ('s2d1.mp4', 691.4, SU, z=(1.0, 1.1), anchor=(0.5, 0.8))),
    V('He lifts it again', VID('s2d1.mp4', 695.0, SU)),
    V('Keep that shell', FRZ('s2d1.mp4', 696.5, SU, z=(1.0, 1.15))),

    # ---------------- PART TWO
    SEC('s2_part2', lead=0.45),
    V('Part two', lambda c: chapter_shot(c.dur, 'PART 2', ['HE KNOWS EXACTLY', "WHAT HE'S DOING"]), WHOOSH),
    V('So Gary can', VID('sotr_01.mp4', 211.5, SR_)),
    V('But does he ever', VID('s8d4.mp4', 1460.0, TR)),
    V('In the season two episode Gary', POL('s2d2.mp4', 6744.0, 'Gary Takes a Bath, 2003'), SHUT),
    V('SpongeBob hears', VID('s2d2.mp4', 6726.0, GB)),
    V('and blasts it', VID('s2d2.mp4', 6736.0, GB)),
    V('Because what', VID('s2d2.mp4', 6743.0, GB, z=(1.0, 1.1))),
    V('with the horn', VID('s2d2.mp4', 6744.5, GB, z=(1.0, 1.12), anchor=(0.5, 0.3))),
    V("SpongeBob's first", VID('s2d2.mp4', 6741.0, GB)),
    CL('bath_skin', after='is this'),
    V('Come on', VID('s2d2.mp4', 6751.5, GB)),
    V('Meanwhile', VID('s2d2.mp4', 6757.8, GB)),
    V("and SpongeBob's stuck", VID('s2d2.mp4', 6755.0, GB)),
    V('Then in the season eight', POL('s8d4.mp4', 1622.5, 'Treats!, 2012'), SHUT),
    V('Gary gets hooked', VID('s8d4.mp4', 1400.0, TR)),
    V('and when SpongeBob tries', VID('s8d4.mp4', 1592.0, TR)),
    V('Gary writes', lambda c: with_circle(video_shot('s8d4.mp4', 1622.5, c.dur, TR, freeze=True, z=(1.0, 1.05)),
                                           c.at('slime'), (140, 60, 1440, 470)), (S('stamp', 'slime'),)),
    CL('treats_4am', after='in the morning'),
    V("But that's not", VID('s8d4.mp4', 1545.0, TR)),
    V('When SpongeBob finally', VID('s8d4.mp4', 1966.0, TR)),
    CL('treats_photo', after='framed picture'),
    V('And SpongeBob almost', VID('s8d4.mp4', 1978.2, TR)),
    CL('treats_nice', after='it clicks'),
    V('This snail kept', FRZ('s8d4.mp4', 1973.5, TR, z=(1.0, 1.12))),
    V('Also in this episode', VID('s8d4.mp4', 1592.0, TR, z=(1.0, 1.06))),
    V('And yeah', lambda c: fx.search_shot(c.dur, 'SPONGEBOB WIKI  ·  ALL 1,180 TRANSCRIPTS', '"Gary Wilson"', 0.15,
                                           results=['Treats! (2012)'], t_result=c.at('exactly'), big='1 RESULT'),
      (S('ding', 'exactly'),)),
    V('And when', POL('s1d2.mp4', 1795.0, 'Culture Shock, 1999', angle=3), SHUT),
    CL('culture_poetry', after='talent show'),
    V('He plays the violin', POL('s2d1.mp4', 1479.0, 'Something Smells, 2000', angle=-4), SHUT),
    V('while SpongeBob cries', VID('s2d1.mp4', 1482.0, SS)),
    V('He plays a clarinet', POL('s1d2.mp4', 10704.8, 'The Paper, 2000', angle=2.5, top=True), SHUT),
    V('And in the season eleven', POL('library_cards.mp4', 94.3, 'Library Cards, 2018', angle=-2), SHUT),
    V("he's chilling", FRZ('library_cards.mp4', 94.3, LC, z=(1.0, 1.1))),
    V('Now, salt', VID('s1d2.mp4', 8051.0, SL)),
    V('and SpongeBob knows', VID('s1d2.mp4', 8056.0, SL, y=60)),
    CL('sleepy_salt', after='at bedtime'),
    V('So Gary went', FRZ('library_cards.mp4', 94.6, LC, z=(1.1, 1.3), anchor=(0.75, 0.5))),

    # ---------------- FAKE ENDING
    SEC('s3_fake_ending', lead=0.5),
    V("So that's it", lambda c: fx.fake_end_shot(c.dur, [fx.still('s9d4.mp4', 4478.0), fx.still('s2d1.mp4', 692.0)]), (S('ding'),)),
    GAP('Thanks for watching', 0.55, None, (S('scratch', 0.05),)),
    V("Is what I'd say", FRZ('sotr_01.mp4', 296.5, SR_, z=(1.0, 1.12))),

    # ---------------- PART THREE
    SEC('s4_part3', lead=0.5),
    V('Part three', lambda c: chapter_shot(c.dur, 'PART 3', ['IS GARY', 'EVEN A SNAIL?']), WHOOSH),
    V('Stephen Hillenburg', lambda c: fx.clipping_shot(c.dur, c.at('marine')), (S('type', 0.05),)),
    V('He knew exactly', VID('sotr_01.mp4', 210.0, SR_)),
    V('On land snails', lambda c: fx.eye_diagram_shot(c.dur, c.at('A lot')), (S('pop'), S('pop', 'A lot'))),
    V("Gary's eyes are", lambda c: with_circle(video_shot('sotr_01.mp4', 307.5, c.dur, SR_, freeze=True), c.at('tips'), (700, 40, 1300, 560)),
      (S('pop', 'tips'),)),
    V('And before this floods', lambda c: fx.note_shot(c.dur, 'BEFORE YOU COMMENT',
                                                       ['Yes, conchs carry their eyes', 'up on stalks too.'],
                                                       [c.at('yes'), c.at('conchs')], stamp='1 DEFENSE', t_stamp=c.at('defense')),
      (S('stamp', 'defense'),)),
    V("Then there's the noise", VID('s2d1.mp4', 674.0, SU)),
    V('and in the season one', POL('s1d2.mp4', 922.0, 'Opposite Day, 1999'), SHUT),
    CL('opp_spirit', after='of a cat'),
    V('I also searched', lambda c: fx.search_shot(c.dur, 'SPONGEBOB WIKI  ·  ALL 1,180 TRANSCRIPTS', 'speaker: Gary (full sentences)', 0.2,
                                                  results=['Sleepy Time: Dream Gary', "Chatterbox Gary: Gary's collar"],
                                                  t_result=c.at('twice'), big='2 RESULTS'), (S('ding', 'twice'),)),
    V('Everything else', VID('s2d1.mp4', 674.0, SU, z=(1.0, 1.08))),
    V("And then there's the shell", POL(KIF, 3320.0, 'Karate Island, 2006', top=True), SHUT),
    V('Remember how', VID(KIF, 3302.0, KI, y=0)),
    V('In the season four', VID(KIF, 3311.0, KI, y=0)),
    V('and climbs in', VID(KIF, 3316.0, KI, y=0)),
    V("and there's a room", VID(KIF, 3319.0, KI, y=0, z=(1.0, 1.1), anchor=(0.6, 0.0))),
    V("It's still a mess", VID(KIF, 3323.8, KI, y=0)),
    V('and SpongeBob finds', VID(KIF, 3329.0, KI, y=0)),
    V('Then in Pineapple', VID('s9d4.mp4', 4509.0, PI)),
    CL('pi_shell', after='the formula is'),
    V('And it goes', VID('s9d4.mp4', 4518.7, PI)),
    V('then a spiral', VID('s9d4.mp4', 4586.0, PI, z=(1.0, 1.1))),
    CL('pi_lost', after='gets lost'),
    V('Then he falls', VID('s9d4.mp4', 4593.0, PI)),
    CL('pi_center', after='at the bottom'),
    V('In a real snail', VID('s9d4.mp4', 4603.8, PI)),
    V('Gary keeps', FRZ(KIF, 3330.0, KI, y=0, z=(1.0, 1.1))),
    V("You're telling me", FRZ('sotr_01.mp4', 231.3, SR_, z=(1.0, 1.1))),
    V('Quick side note', lambda c: fx.note_shot(c.dur, 'QUICK SIDE NOTE', [], [], stamp='DARK FACT', t_stamp=0.05, tint='dark'),
      (S('stamp', 0.05),)),
    V("If Gary isn't", VID(KIF, 3305.0, KI, y=0, z=(1.0, 1.1))),
    V('Cone snails', lambda c: fx.note_shot(c.dur, 'DARK FACT: CONE SNAILS',
                                            [('Hunt with a venom harpoon.', fx.INK), ('No antivenom.', fx.INK),
                                             ('36 recorded human deaths,', fx.RED), ('most from the geographic cone.', fx.INK)],
                                            [c.at('harpoon'), c.at('antivenom'), c.at('thirty-six'), c.at('geographic')],
                                            source='NIH / NCBI STATPEARLS  ·  PUBMED 27285461 (2016 REVIEW)', tint='dark'),
      (S('pop', 'harpoon'), S('pop', 'antivenom'), S('pop', 'thirty-six'), S('pop', 'geographic'))),
    V('So yeah, Bikini', FRZ('s1d2.mp4', 10705.0, PA, y=0, z=(1.0, 1.08))),

    # ---------------- RAGEBAIT + CTA
    SEC('s5_cta', lead=0.5),
    V("So if we're", lambda c: fx.ranking_shot(c.dur, c.at('Gary'), c.at("Sandy's")), (S('stamp', 'Gary'), S('stamp', "Sandy's"))),
    V('Fight me', lambda c: fx.fight_shot(c.dur), STAMP),
    V("And if you're enjoying", FRZ('s9d4.mp4', 4318.3, PI, z=(1.08, 1.0))),
    V("but somebody's", VID('s2d3.mp4', 4580.5, JH)),

    # ---------------- PART FOUR
    SEC('s6_part4', lead=0.5),
    V('Part four', lambda c: chapter_shot(c.dur, 'PART 4', ['WHERE DID', 'GARY COME FROM?']), WHOOSH),
    V("You'd think", VID('sotr_01.mp4', 215.0, SR_)),
    V("In the season nine episode Plankton's", POL('s9d2.mp4', 879.8, "Plankton's Pet, 2013"), SHUT),
    V('SpongeBob helps', VID('s9d2.mp4', 870.0, PP)),
    CL('ppet_shelter', after='says this'),
    V('Okay, a shelter', FRZ('s9d2.mp4', 879.8, PP, z=(1.0, 1.1))),
    V('But remember the framed', FRZ('s8d4.mp4', 1973.5, TR, z=(1.0, 1.08))),
    V('But then the twenty twenty', POL('sotr_07.mp4', 60.0, 'Sponge on the Run, 2020'), SHUT),
    CL('sotr_firstday', after='neither of those'),
    V('Young SpongeBob', lambda c: with_circle(video_shot('sotr_07.mp4', 67.0, c.dur, SR_), c.at('summer'), (540, 10, 1540, 250))),
    V('eating a Krabby', VID('sotr_07.mp4', 78.0, SR_)),
    V('and a pair', VID('sotr_07.mp4', 81.5, SR_)),
    V("It's baby Gary", VID('sotr_07.mp4', 86.5, SR_)),
    CL('sotr_hello', after='no paperwork'),
    V('Remember this one', VID('sotr_07.mp4', 88.0, SR_, z=(1.0, 1.1))),
    V('So depending', lambda c: fx.string_board_shot(c.dur, [(fx.still('s9d2.mp4', 879.8), 'SHELTER'),
                                                             (fx.still('s8d4.mp4', 1973.5), 'POUND'),
                                                             (fx.still('sotr_07.mp4', 88.0), 'THE WILD')],
                                                     [c.at('shelter'), c.at('pound'), c.at('behind')]),
      (S('pop', 'shelter'), S('pop', 'pound'), S('pop', 'behind'))),
    V("And the show's", POL(HYF, 740.0, 'Have You Seen This Snail?, 2005', top=True), SHUT),
    V('Gary runs away', VID(HYF, 660.0, HY, y=0)),
    V('and gets taken', VID(HYF, 730.0, HY, y=0)),
    V('and feeds him', VID(HYF, 750.0, HY, y=0)),
    V("While she's checking", VID(HYF, 1224.0, HY, y=0)),
    V('Gary opens', VID(HYF, 1231.5, HY, y=0)),
    V('and a pile', VID(HYF, 1233.5, HY, y=0)),
    V('By now', VID(HYF, 1251.0, HY, y=0)),
    V('Then a photo', FRZ(HYF, 1255.6, HY, y=0, z=(1.0, 1.12))),
    CL('hysts_run', after='piece of advice'),
    V('And the episode', VID(HYF, 1235.0, HY, y=0, z=(1.0, 1.08))),

    # ---------------- PART FIVE
    SEC('s7_part5', lead=0.5),
    V('Part five', lambda c: chapter_shot(c.dur, 'PART 5', ['THE FILE']), WHOOSH),
    V('Now, people', FRZ('sotr_01.mp4', 297.5, SR_, z=(1.15, 1.0))),
    V("What doesn't", lambda c: fx.record_pan_shot(c.dur, (100, 380, 2700, 900), z=(1.08, 1.0))),
    V('On February', lambda c: record_wide_shot(c.dur, t_stamp=c.at('Copyright')), (S('whoosh', -0.02), S('stamp', 'Copyright'))),
    V('Basically', lambda c: fx.record_pan_shot(c.dur, (300, 860, 2600, 1140), [((812, 996, 1262, 1040), 0.3)])),
    V('Here it is', lambda c: fx.quote_shot(c.dur, c.words('When', 'world.'), c.word_times('When', 'world.'))),
    GAP('save the world', 0.5, None, (S('scratch', 0.03),)),
    V('Did you catch', lambda c: record_close_shot(c.dur, c.at('cats'), c.at('god'))),
    V('Work on it', lambda c: fx.record_pan_shot(c.dur, (300, 960, 2400, 1200), [((812, 1076, 1172, 1118), c.at('June'))]),
      (S('pop', 'June'),)),
    V('and if you search', lambda c: fx.search_shot(c.dur, 'U.S. COPYRIGHT OFFICE  ·  PUBLIC RECORDS SYSTEM', 'Galcatacus', 0.2,
                                                    results=['PRE000011276', 'The SpongeBob Movie: Sponge on the Run'],
                                                    t_result=c.at('only'), big='1 RECORD'), (S('ding', 'only'),)),
    V('So why would', ART('_vardazaryan_portfolio_sheet.jpg', box=(0, 1195, 415, 1440), z=(1.0, 1.1))),
    V('But the concept', lambda c: fx.note_shot(c.dur, "SOURCE: ARTIST'S PORTFOLIO",
                                               ['Kristina Vardazaryan', 'page: "Sponge Bob Movie"'], [0.1, 0.4],
                                               source='KRISTINAVART.COM / SPONGE-BOB-MOVIE'), (S('type', 0.05),)),
    V('An artist named', ART('_vardazaryan_portfolio_sheet.jpg', z=(1.0, 1.05))),
    V('There are cats', ART('_vardazaryan_portfolio_sheet.jpg', box=(0, 1195, 415, 1440), z=(1.0, 1.12))),
    V('so we know', ART('_vardazaryan_portfolio_sheet.jpg', box=(470, 1195, 790, 1440), z=(1.0, 1.1))),
    V('On that same page', ART('vardazaryan_snail_world_1.jpg', z=(1.0, 1.1), anchor=(0.3, 0.5))),
    V('with houses', ART('vardazaryan_snail_world_2.jpg', z=(1.0, 1.1), anchor=(0.6, 0.5))),
    V("There's an escape", ART('vardazaryan_escape_pod.jpg', z=(1.0, 1.1))),
    V("and there's Gary", ART('vardazaryan_gary_in_dome.jpg', z=(1.0, 1.12))),
    V("And then there's", ART('vardazaryan_gary_parents_cliff.jpg', z=(1.0, 1.1), anchor=(0.6, 0.5))),
    V('In a closer', ART('vardazaryan_gary_crowned_parents.jpg', z=(1.0, 1.15), anchor=(0.5, 0.4))),
    V('Remember baby Gary', VID('sotr_07.mp4', 88.0, SR_, z=(1.1, 1.0))),
    V('In this version', ART('vardazaryan_gary_crowned_parents.jpg', z=(1.15, 1.25), anchor=(0.5, 0.4))),
    V('Now, put those', VID(ARCH, 70.0, 'UNIVERSAL NEWSREEL · 1958 · PUBLIC DOMAIN', fit=True, z=(1.0, 1.04)), WHOOSH),
    V('and you basically', VID(ARCH, 74.0, 'UNIVERSAL NEWSREEL · 1958 · PUBLIC DOMAIN', fit=True, z=(1.0, 1.06))),
    V('A royal baby', ART('vardazaryan_snail_world_3.jpg', z=(1.0, 1.1))),
    V('gets sent away', ART('vardazaryan_escape_pod.jpg', z=(1.1, 1.2), anchor=(0.6, 0.5))),
    V('and raised by', VID('s9d2.mp4', 6505.0, TS)),
    V('To be clear', ART('_vardazaryan_portfolio_sheet.jpg', z=(1.05, 1.0))),
    V('The crowns are real', ART('vardazaryan_gary_crowned_parents.jpg', z=(1.0, 1.05))),
    V('But that version', ART('vardazaryan_snail_world_1.jpg', z=(1.0, 1.04), stamp='SCRAPPED', t_stamp=0.25), (S('stamp', 0.25),)),
    V('The Sponge on the Run', VID('sotr_01.mp4', 230.0, SR_)),
    V('Except look', VID('sotr_03.mp4', 85.0, SR_)),
    V('this time for King', VID('sotr_06.mp4', 90.0, SR_)),
    CL('sotr_royal', after='for the slime'),
    V('And when a snail', VID('sotr_06.mp4', 105.0, SR_)),
    CL('sotr_another', after='a new one'),
    CL('sotr_depleted'),
    V("That's why", FRZ('sotr_01.mp4', 308.8, SR_, z=(1.0, 1.15))),
    V('So even after', VID('sotr_06.mp4', 96.0, SR_)),
    V('and the word', lambda c: fx.note_shot(c.dur, 'WHERE "ROYAL" WENT',
                                            ['Concept art: his parents wear crowns.', 'Final movie: "Your royal snail."'],
                                            [0.1, c.at('job')], stamp='ROYAL', t_stamp=c.at('royal')),
      (S('stamp', 'royal'),)),

    # ---------------- ENDING
    SEC('s8_ending', lead=0.5),
    V('Which brings', VID('t4_4.mp4', 107.0, CG)),
    V('In the season eleven', POL('t4_4.mp4', 111.0, 'Chatterbox Gary, 2018'), SHUT),
    V('SpongeBob buys', VID('t4_4.mp4', 96.0, CG)),
    V('and after a mic', VID('t4_4.mp4', 109.0, CG)),
    V('SpongeBob is thrilled', VID('t4_4.mp4', 117.0, CG)),
    CL('chatter_dream', after='dreams about'),
    V('SpongeBob gulps', VID('t4_4.mp4', 162.0, CG)),
    V('By the way', VID('t4_4.mp4', 157.5, CG)),
    V('Eighteen years', VID('s1d2.mp4', 8180.0, SL, y=40)),
    V('Gary had already', VID('s1d2.mp4', 8195.0, SL, y=50, z=(1.0, 1.08))),
    CL('end_beware', after='warned him'),
    CL('end_meow'),
]
TAIL = 1.6

# ---------------------------------------------------------------- timeline resolution
def nw(s): return s.lower().strip('.,?!"“”:;…()')

class Sec:
    def __init__(self, name):
        self.name = name
        self.mp3 = os.path.join(VO_DIR, name + '.mp3')
        self.words = json.load(open(os.path.join(VO_DIR, name + '.words.json')))
        self.toks = [nw(w[0]) for w in self.words]
        r = subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', self.mp3],
                           capture_output=True, text=True)
        self.dur = float(r.stdout)
        self.inserts = []      # (cut_vo_t, dur)
        self.out0 = 0.0
    def find(self, phrase, cur):
        p = [nw(x) for x in phrase.split()]
        for i in range(cur, len(self.toks) - len(p) + 1):
            if self.toks[i:i + len(p)] == p: return i
        raise SystemExit(f'{self.name}: phrase not found after word {cur}: {phrase!r}')
    def out(self, vo_t, strict_before=False):
        return self.out0 + vo_t + sum(d for c, d in self.inserts if (c < vo_t if strict_before else c <= vo_t))

class Ctx:
    def __init__(self, sec, cur, t0, dur): self.sec, self.cur, self.t0, self.dur = sec, cur, t0, dur
    def at(self, phrase, end=False):
        i = self.sec.find(phrase, self.cur)
        j = i + len(phrase.split()) - 1
        t = self.sec.words[j][2] if end else self.sec.words[i][1]
        return self.sec.out(t) - self.t0
    def words(self, a, b):
        i = self.sec.find(a, self.cur); j = self.sec.find(b, i)
        return [w[0] for w in self.sec.words[i:j + 1]]
    def word_times(self, a, b):
        i = self.sec.find(a, self.cur); j = self.sec.find(b, i)
        return [self.sec.out(w[1]) - self.t0 for w in self.sec.words[i:j + 1]]

def resolve():
    secs, shots, clips, sfx = [], [], [], []
    pending = []   # (item, sec, cur) for second pass
    sec, cur = None, 0
    # pass 1: word indices and cut points
    for it in EDL:
        if it.kind == 'sec':
            sec = Sec(it.name); sec.lead = it.lead; secs.append(sec); cur = 0; continue
        if it.kind == 'v':
            cur = sec.find(it.phrase, cur); it.idx = cur
        elif it.kind in ('clip', 'gap'):
            if it.after:
                i = sec.find(it.after, cur); j = i + len(it.after.split()) - 1
                nxt = sec.words[j + 1][1] if j + 1 < len(sec.words) else sec.dur
                it.cut = (sec.words[j][2] + nxt) / 2; cur = j + 1
            else:
                it.cut = pending[-1][0].cut      # back-to-back with the previous insert
            d = (CLIPS[it.key][2] - CLIPS[it.key][1] + PAD) if it.kind == 'clip' else it.dur
            it.ins = len(sec.inserts); sec.inserts.append((it.cut, d)); it.dur_ins = d
        pending.append((it, sec, cur))
    # section placement
    t = 0.0
    for s in secs:
        s.out0 = t + s.lead
        t = s.out0 + s.dur + sum(d for c, d in s.inserts)
    total = t + TAIL
    # pass 2: out times
    starts = []
    for it, s, c in pending:
        if it.kind == 'v':
            t0 = s.out(s.words[it.idx][1]) + it.d
            starts.append([t0, it, s, c])
        else:
            prior = sum(d for k, (cc, d) in enumerate(s.inserts) if k < it.ins and cc <= it.cut)
            t0 = s.out0 + it.cut + prior
            it.t0 = t0
            if it.kind == 'clip':
                f, a, b, lab, y = CLIPS[it.key]
                clips.append((t0 + PAD / 2, f, a, b - a))
                mk = it.maker or (lambda c, f=f, a=a, lab=lab, y=y: video_shot(f, a - PAD / 2, c.dur, lab, y=y, z=(1.0, 1.03)))
                starts.append([t0, Item('v', maker=mk, sfx=it.sfx), s, c, t0 + it.dur_ins])
            else:
                if it.maker: starts.append([t0, Item('v', maker=it.maker, sfx=()), s, c])
                for name, at, peak in it.sfx:
                    sfx.append((t0 + (at or 0.0), name, peak))
    # snap a shot that starts just after a clip to the clip's end
    for k in range(1, len(starts)):
        prev = starts[k - 1]
        if len(prev) == 5 and 0 <= starts[k][0] - prev[4] < 0.8:
            starts[k][0] = prev[4]
    for k, st in enumerate(starts):
        t0, it, s, c = st[:4]
        t1 = starts[k + 1][0] if k + 1 < len(starts) else total
        ctx = Ctx(s, c, t0, t1 - t0)
        shots.append((t0, t1, it.maker, ctx))
        for name, at, peak in it.sfx:
            tt = t0 + (ctx.at(at) if isinstance(at, str) else (at or 0.0))
            sfx.append((tt, name, peak))
    return secs, shots, clips, sfx, total

SECS, SHOTS, CLIPS_AT, SFX_AT, TOTAL = resolve()

# ---------------------------------------------------------------- audio
def active_rms(y):
    k = int(0.05 * SR); n = len(y) // k
    r = np.sqrt(np.mean(y[:n * k].reshape(n, k) ** 2, axis=1))
    r = r[r > r.max() * 0.1]
    return np.sqrt(np.mean(r ** 2)) if len(r) else 1e-9

def build_audio(path):
    mix = np.zeros(int((TOTAL + 1) * SR))
    def add(t, y):
        s = int(round(t * SR)); e = min(len(mix), s + len(y)); mix[s:e] += y[:e - s]
    vo_rms = []
    for s in SECS:
        vo = decode(s.mp3) * 0.7
        vo_rms.append(active_rms(vo))
        cuts = sorted(set(c for c, d in s.inserts))
        edges = [0.0] + cuts + [s.dur]
        for a, b in zip(edges, edges[1:]):
            seg = vo[int(a * SR):int(b * SR)]
            add(s.out(a), fade(seg, 8))
    ref = float(np.median(vo_rms))
    for t, f, a, d in CLIPS_AT:
        clip = decode(f if os.path.isabs(f) else os.path.join(EP, f), a, d)
        clip = clip / active_rms(clip) * ref * 0.95
        add(t, fade(clip, 30))
    for t, name, peak in SFX_AT:
        gen, pk = SOUNDS[name]
        add(t, norm(gen(), peak or pk))
    mix = mix[:int(TOTAL * SR)]
    mix *= min(1.0, 0.89 / np.abs(mix).max())   # headroom only; mastering sets the level
    with wave.open(path, 'wb') as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes((np.clip(mix, -1, 1) * 32767).astype(np.int16).tobytes())

# ---------------------------------------------------------------- render
def frames_of(k):
    a, b = SHOTS[k][0], SHOTS[k][1]
    return int(round(b * FPS)) - int(round(a * FPS))

def chunk_ranges(n):
    tot = int(round(TOTAL * FPS)); bounds = [0]
    acc = 0
    for k in range(len(SHOTS)):
        acc += frames_of(k)
        if len(bounds) < n and acc >= tot * len(bounds) / n: bounds.append(k + 1)
    bounds.append(len(SHOTS))
    return [(bounds[i], bounds[i + 1]) for i in range(n)]

def render_chunk(i, n):
    a, b = chunk_ranges(n)[i]
    out = os.path.join(OUT, f'_full_part{i}.mp4')
    enc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}',
                            '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-preset', 'fast', '-crf', '17',
                            '-pix_fmt', 'yuv420p', '-threads', '2', out], stdin=subprocess.PIPE)
    fade0 = TOTAL - 0.9
    for k in range(a, b):
        t0, t1, mk, ctx = SHOTS[k]
        n_t = frames_of(k)
        nn, f = mk(ctx)
        g0 = int(round(t0 * FPS))
        for j in range(n_t):
            im = f(min(j, nn - 1)).convert('RGB')
            tt = (g0 + j) / FPS
            if tt > fade0:
                im = Image.eval(im, lambda v, m=max(0.0, 1 - (tt - fade0) / 0.8): int(v * m))
            enc.stdin.write(im.tobytes())
        close_streams()
        print(f'[{i}] shot {k} {t0:7.2f}-{t1:7.2f} ok', flush=True)
    enc.stdin.close(); enc.wait()

def preview():
    tiles = []
    for k, (t0, t1, mk, ctx) in enumerate(SHOTS):
        nn, f = mk(ctx)
        im = f(min(nn - 1, max(0, int(nn * 0.6)))).convert('RGB').resize((384, 216))
        close_streams()
        d = ImageDraw.Draw(im)
        d.rectangle((0, 0, 384, 22), fill=(0, 0, 0))
        d.text((4, 2), f'{k} {t0:.1f}-{t1:.1f} {ctx.sec.name[:3]}', font=COURIER(17), fill=(255, 255, 0))
        tiles.append(im)
        print(k, flush=True)
    cols = 8
    for p in range(0, len(tiles), 48):
        part = tiles[p:p + 48]
        S = Image.new('RGB', (384 * cols, 216 * ((len(part) + cols - 1) // cols)))
        for i, im in enumerate(part): S.paste(im, ((i % cols) * 384, (i // cols) * 216))
        S.save(os.path.join(OUT, f'_preview_{p // 48}.jpg'), quality=85)

def assemble(n):
    lst = os.path.join(OUT, '_parts.txt')
    open(lst, 'w').write(''.join(f"file '_full_part{i}.mp4'\n" for i in range(n)))
    vpath = os.path.join(OUT, '_full_video.mp4')
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', lst, '-c', 'copy', vpath], check=True)
    apath = os.path.join(OUT, '_full_mix.wav')
    build_audio(apath)
    master(vpath, apath, os.path.join(OUT, 'full.mp4'))

if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    a = sys.argv[1:]
    print(f'total {TOTAL:.2f}s, {len(SHOTS)} shots, {len(CLIPS_AT)} clips, {len(SFX_AT)} sfx', flush=True)
    if '--preview' in a: preview()
    elif '--chunk' in a: render_chunk(int(a[a.index('--chunk') + 1]), int(a[a.index('--chunk') + 2]))
    elif '--assemble' in a: assemble(int(a[a.index('--assemble') + 1]))
    elif '--audio-only' in a: build_audio(os.path.join(OUT, '_full_mix.wav'))
