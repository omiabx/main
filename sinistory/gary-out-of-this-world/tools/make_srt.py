"""Write the full video's subtitles (renders/full.srt) from the VO word timings and the EDL.

Voiceover cues come from each section's word timestamps, placed on the final timeline the
same way build_full.py places them. Character lines use the verified wording from
02_script.md, timed inside each clip.
"""
import os, re, sys
sys.path.insert(0, os.path.dirname(__file__))
import build_full as B

# clip key -> [(start, end, text)] in seconds from the clip's in-point
CLIP_LINES = {
    'cold_beware':   [(0.0, 3.3, 'Beware of your wandering eye,\nyou little poriferan.')],
    'jelly_bill':    [(0.0, 3.0, 'I guess Gary forgot\nto pay the electric bill!')],
    'tutor_pet':     [(0.0, 2.9, 'Why, your little pet snail\ncould do it.'), (3.6, 4.3, 'Meow.')],
    'tutor_go':      [(0.0, 2.0, "But he's also gonna teach you\nhow to drive."), (2.25, 3.2, 'Now, go!')],
    'tutor_cop1':    [(0.0, 4.0, 'Did I just see you let a snail negotiate this\nvehicle through a dangerous intersection?')],
    'tutor_cop2':    [(0.0, 1.8, 'By putting a snail behind the wheel.'),
                      (2.0, 5.4, 'Well, I mean, really, he was more\non top of the wheel.')],
    'pi_entrust':    [(0.0, 3.85, "Now remember, Gary. I'm entrusting you\nwith the secret formula.")],
    'shoe_attn':     [(0.0, 2.3, '[Gary roars]'), (2.4, 4.7, 'Okay, Gary, you have my attention.')],
    'bath_skin':     [(0.8, 2.3, 'Oh, no!'), (2.6, 6.0, 'I bathed Gary too hard\nand removed his skin.')],
    'treats_4am':    [(0.0, 2.8, "Gary, it is four o'clock in the morning."),
                      (2.95, 5.7, 'What exactly do you want from me?')],
    'treats_photo':  [(0.0, 3.4, "It's a framed photo of the moment\nI picked you out of the pound."),
                      (3.8, 6.0, 'I remember that day\nlike it was yesterday.'),
                      (6.3, 7.3, 'Oh, and a photo of the...')],
    'treats_nice':   [(0.0, 2.3, 'Oh! Nice try, Gary.')],
    'culture_poetry': [(0.0, 5.6, 'And now, poetry. By... Gary.'),
                       (6.7, 11.9, 'Meow, meow, meow, meow.'),
                       (12.1, 16.2, 'Oh, he has such a way with words.')],
    'sleepy_salt':   [(0.0, 3.3, 'Oh, Gary, you know what they say.'), (3.55, 5.3, 'Curiosity salted the snail.')],
    'opp_spirit':    [(0.0, 2.8, "Gary, where's your holiday spirit?"), (3.05, 3.65, 'Woof.')],
    'pi_shell':      [(0.0, 4.5, "SpongeBob's hidden the secret formula\ninside Gary's shell!")],
    'pi_lost':       [(0.0, 2.5, 'Ha! I lost him!'), (2.7, 4.3, "And now I'm lost!")],
    'pi_center':     [(0.0, 1.5, 'My head!'), (2.2, 5.1, 'I must be in the center of the shell!')],
    'ppet_shelter':  [(0.0, 2.1, 'You should try the local animal shelter.'), (2.25, 3.9, "That's where I found my Gary.")],
    'sotr_firstday': [(1.0, 3.2, 'Oh, Gary...'), (6.5, 9.95, 'I loved you since the first day we met.')],
    'sotr_hello':    [(0.6, 2.45, 'Hello, little snail.')],
    'hysts_run':     [(0.0, 1.45, 'Run!')],
    'sotr_royal':    [(0.0, 2.95, 'Here you go, sire. Your royal snail.'),
                      (3.5, 5.3, 'Oh, oh, oh, thank you.'),
                      (5.45, 9.3, 'This mollusk has the rejuvenating power\nof a thousand facials.')],
    'sotr_another':  [(0.6, 1.9, 'Take it away!'), (2.0, 4.0, 'Bring me another sea snail at once!')],
    'sotr_depleted': [(0.0, 1.75, "We're out of snails."), (1.78, 2.4, 'What?'),
                      (2.6, 6.3, 'In fact, the entire snail population\nhas been...'),
                      (6.55, 9.2, "What's the word? Oh yeah, depleted.")],
    'chatter_dream': [(0.0, 3.7, "Mostly, I dream I'm flying above it all."),
                      (3.75, 4.9, "Oh, that's sweet."),
                      (4.95, 8.6, 'While I breathe fiery destruction\nupon my enemies.')],
    'end_beware':    [(0.0, 3.3, 'Beware of your wandering eye,\nyou little poriferan.')],
    'end_meow':      [(0.0, 0.9, 'Meow.')],
}

MAX_CHARS, LINE, MAX_DUR, GAP = 84, 42, 6.0, 0.6
WEAK = set('a an the in on of to at by for with from into his her its my your their our and or but that this is was'.split())
ABBREV = {'U.S.', 'Mr.', 'Mrs.', 'Dr.', 'Jr.', 'St.'}

def wrap(text):
    if len(text) <= LINE: return text
    mid = len(text) // 2
    spaces = [m.start() for m in re.finditer(' ', text)]
    ok = lambda i: max(i, len(text) - i - 1) <= LINE + 4
    # prefer a break after a comma near the middle, else the space nearest the middle
    commas = [i for i in spaces if text[i - 1] in ',;:' and ok(i)]
    k = min(commas or spaces, key=lambda i: abs(i - mid))
    return text[:k] + '\n' + text[k + 1:]

def split_run(run):
    """Split a run of (word, start, end) into balanced cues, preferring clause breaks."""
    text = ' '.join(w for w, _, _ in run)
    if len(text) <= MAX_CHARS and run[-1][2] - run[0][1] <= MAX_DUR: return [run]
    n = len(text); best = None
    pos = 0
    for k in range(1, len(run)):
        pos += len(run[k - 1][0]) + 1
        frac = pos / n
        if not 0.25 <= frac <= 0.75: continue
        prev = run[k - 1][0]
        score = abs(frac - 0.5) - (0.2 if prev[-1] in ',;:' else 0) + (0.2 if prev.lower() in WEAK else 0)
        if best is None or score < best[0]: best = (score, k)
    k = best[1] if best else len(run) // 2
    return split_run(run[:k]) + split_run(run[k:])

def vo_cues():
    cues = []
    for s in B.SECS:
        runs, cur = [], []
        for w, a, b in s.words:
            ta, tb = s.out(a), s.out(b, strict_before=True)
            if cur:
                last = cur[-1][0]
                sentence_end = last[-1] in '.?!…' and last not in ABBREV and not last.startswith('Treats!')
                if ta - cur[-1][2] > GAP or sentence_end:
                    runs.append(cur); cur = []
            cur.append((w, ta, tb))
        if cur: runs.append(cur)
        # glue very short sentences onto the next one when they share a cue comfortably
        merged = []
        for r in runs:
            if merged:
                prev = merged[-1]
                t = ' '.join(w for w, _, _ in prev + r)
                if (len(' '.join(w for w, _, _ in prev)) < 16 and len(t) <= MAX_CHARS
                        and r[0][1] - prev[-1][2] <= GAP and r[-1][2] - prev[0][1] <= MAX_DUR):
                    merged[-1] = prev + r; continue
            merged.append(r)
        for r in merged:
            for c in split_run(r):
                cues.append([c[0][1], c[-1][2], wrap(' '.join(w for w, _, _ in c))])
    return cues

def clip_cues():
    cues = []
    for it in B.EDL:
        if it.kind == 'clip':
            t = it.t0 + B.PAD / 2
            for a, b, text in CLIP_LINES[it.key]:
                cues.append([t + a, t + b, text])
    return cues

def ts(t):
    ms = int(round(t * 1000)); h, ms = divmod(ms, 3600000); m, ms = divmod(ms, 60000); s, ms = divmod(ms, 1000)
    return f'{h:02}:{m:02}:{s:02},{ms:03}'

cues = sorted(vo_cues() + clip_cues())
for k in range(len(cues)):           # minimum 0.9 s on screen, never overlapping the next cue
    nxt = cues[k + 1][0] - 0.04 if k + 1 < len(cues) else B.TOTAL
    end = max(cues[k][1] + 0.15, cues[k][0] + 0.9)
    if nxt - end < 0.5: end = nxt          # bridge short gaps so captions don't flicker
    cues[k][1] = min(end, nxt)
path = os.path.join(B.OUT, 'full.srt')
with open(path, 'w', encoding='utf-8') as f:
    for i, (a, b, text) in enumerate(cues, 1):
        f.write(f'{i}\n{ts(a)} --> {ts(b)}\n{text}\n\n')
print(path, len(cues), 'cues')
