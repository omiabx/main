"""Clip table + precise in/out from word timestamps.
usage: python3 clips.py [letters...]  -> writes clips.json (merges)."""
import sys, json, os, re, subprocess
import numpy as np
from rapidfuzz import fuzz
from faster_whisper import WhisperModel

SP = "/tmp/claude-0/-home-user-main/9d9d4dfc-7ed3-5ae1-ac8f-d46b619b47da/scratchpad/"
F01, F03, N14 = -500.3, -5385.2, -3966.42
# letter: (src, approx_start, approx_end, first words, last words, captioned?)
C = {
 "A":  ("clean/s2d1.mp4", 2949.4, 2959.6, "boy it was sure nice", "a hundred dollars an hour", 0),
 "B":  ("src/f02.mp4", 5008, 5022, "maybe so but i did", "months in a row", 1),
 "C":  ("clean/moviec.mp4", 293, 306, "whos it gonna be gary", "employee of the month awards", 0),
 "D":  ("clean/s1d1.mp4", 10093 + F01 - 3, 10093 + F01 + 6, "oh uh mr krabs", "get my paycheck", 0),
 "F":  ("src/f06.mp4", 754, 765, "ah the sweet smell", "me dry cleaning", 1),
 "G":  ("src/f06.mp4", 762, 774, "heres your check", "grilling is my passion", 1),
 "H":  ("src/f06.mp4", 782, 799, "every time i catch you", "tying my shoe", 1),
 "I":  ("src/f07.mp4", 3871, 3881, "interfacing with your boss", "good job mr squarepants", 1),
 "J":  ("src/f13.mp4", 1470, 1478, "hey spongebob how about a raise", "gee thanks mr krabs", 1),
 "K":  ("src/f13.mp4", 1476, 1485, "doesnt that hurt", "every time", 1),
 "M":  ("src/n07.mp4", 8339, 8375, "ahoy there spongebob", "filthy disgusting word", 1),
 "N":  ("src/t08.mp4", 7715, 7740, "i love working free overtime", "sweet embrace of death", 1),
 "O":  ("src/t11.mp4", 4029, 4042, "come on boyo", "yay", 1),
 "P":  ("clean/fired.mp4", 4149 + N14 - 2, 4174 + N14 + 2, "well actually spongebob", "cut your salary completely", 0),
 "Q":  ("clean/fired.mp4", 4174 + N14 - 1, 4185 + N14 + 2, "but how about if i work for free", "blah blah blah blah blah", 0),
 "S":  ("src/f13.mp4", 4048, 4058, "hes already ten seconds late", "a months pay for this", 1),
 "T":  ("src/n08.mp4", 4309, 4331, "where am i", "you were unconscious", 1),
 "U":  ("src/n11.mp4", 6286, 6300, "so what do you say mr krabs", "you got it kiddo", 1),
 "V":  ("src/t07.mp4", 10094, 10106, "not even close", "damage you caused", 1),
 "W":  ("src/f08.mp4", 615, 643, "if you had to choose", "ill take the money", 1),
 "X":  ("src/f08.mp4", 644, 657, "mr krabs i cant believe", "could have gotten more", 1),
 "Y":  ("clean/s1d1.mp4", 10159 + F01 - 1, 10166 + F01 + 2, "i know what if i give you", "you got a deal", 0),
 "Z":  ("clean/s2d1.mp4", 8159 + F03, 8164 + F03, "but how am i going to get", "for all this stuff", 0),
 "AA": ("clean/s2d1.mp4", 8170 + F03, 8178 + F03, "isnt this great gary", "one years salary", 0),
 "AB": ("src/f11.mp4", 6921, 6936, "thats right im going to live", "rent okay", 1),
 "AC": ("src/f06.mp4", 8916, 8930, "how can i ever repay you", "i guess its no deal", 1),
 "AD": ("src/f06.mp4", 8936, 8947, "mr krabs i found", "out of my paycheck", 1),
 "AE": ("src/n04.mp4", 6464, 6473, "and i demand immediate payment", "its all my savings", 1),
 "AF": ("src/n04.mp4", 6569, 6578, "now how much you got", "im broke", 1),
 "AG": ("src/n04.mp4", 6576, 6588, "if you help me get gary", "deal", 1),
 "AH": ("clean/s1d1.mp4", 6162 + F01 - 1, 6162 + F01 + 6, "the only thing left", "little pebble", 0),
 "AI": ("clean/s1d1.mp4", 6206 + F01 - 1, 6206 + F01 + 6, "i guess ill have to move", "mom and dad", 0),
 "AJ": ("src/t12.mp4", 2112, 2124, "tada its a playhouse", "mortgage payments", 1),
 "AL": ("clean/s1d1.mp4", 1494 + F01 - 1, 1511 + F01 + 3, "would you care to blow", "one quarter", 0),
 "AM": ("clean/fired.mp4", 5303 + N14 - 1, 5318 + N14 + 2, "well spongebob it looks like", "where is that nickel", 0),
 "AN": ("clean/s2d1.mp4", 2959.7, 2965.5, "hey squidward guess who", "guess who just quit", 0),
}

model = None


def words(src, a, b):
    global model
    if model is None:
        model = WhisperModel('small.en', device='cpu', compute_type='int8', cpu_threads=4)
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-ss', str(a), '-i', SP + src, '-t', str(b - a), '-vn', '-ac', '1',
                          '-ar', '16000', '-f', 's16le', '-'], capture_output=True).stdout
    au = np.frombuffer(raw, np.int16).astype(np.float32) / 32768
    segs, _ = model.transcribe(au, beam_size=5, word_timestamps=True, condition_on_previous_text=False)
    return [(a + w.start, a + w.end, w.word.strip()) for s in segs for w in s.words]


def norm(t):
    return re.sub(r"[^a-z0-9 ]+", "", t.lower().replace("-", " "))


def find(ws, phrase, last=False):
    n = len(phrase.split())
    toks = [norm(w[2]) for w in ws]
    best = (-1, 0)
    for i in range(0, max(1, len(ws) - n + 1)):
        sc = fuzz.ratio(norm(phrase), " ".join(toks[i:i + n]))
        if sc > best[0] or (last and sc >= best[0]):
            best = (sc, i)
    sc, i = best
    return (ws[i][0] if not last else ws[min(len(ws) - 1, i + n - 1)][1]), sc


out_f = SP + "clips.json"
R = json.load(open(out_f)) if os.path.exists(out_f) else {}
for k in (sys.argv[1:] or C.keys()):
    src, a, b, fw, lw, cap = C[k]
    ws = words(src, a - 8, b + 8)
    t0, s0 = find(ws, fw)
    t1, s1 = find(ws, lw, last=True)
    R[k] = dict(src=src, tin=round(t0 - 0.25, 2), tout=round(t1 + 0.4, 2), cap=cap, score=(s0, s1),
                heard=" ".join(w[2] for w in ws if t0 - 0.01 <= w[0] <= t1))
    print(k, R[k]["tin"], R[k]["tout"], round(R[k]["tout"] - R[k]["tin"], 2), (round(s0), round(s1)), "|", R[k]["heard"][:160], flush=True)
    json.dump(R, open(out_f, "w"), indent=1)
