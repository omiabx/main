"""Map ASR word timings onto the written script tokens.
Usage: python3 align.py script.txt vo.asr.json out.words.json
Unmatched script tokens are interpolated between matched neighbours; the report lists them."""
import json, re, sys, difflib

def norm(s):
    s = s.lower().replace('’', "'")
    s = re.sub(r"(\d)(st|nd|rd|th)\b", r"\1", s)
    s = re.sub(r"\.00\b", "", s)
    s = re.sub(r"[$,%\-]", "", s)
    s = s.strip(".!?;:'\" ")
    return s.replace("'", "")

def merge_asr(words):
    out = []
    for w in words:
        t = w['w']
        if out and (t[:1] in ',.%-' or t in ('%',)) and not t.startswith('...'):
            out[-1] = {**out[-1], 'w': out[-1]['w'] + t, 'end': w['end']}
        else:
            out.append(dict(w))
    return out

def align(script_text, asr):
    toks = script_text.split()
    asr = merge_asr(asr)
    a, b = [norm(t) for t in toks], [norm(w['w']) for w in asr]
    sm = difflib.SequenceMatcher(None, a, b, autojunk=False)
    times = [None] * len(toks)
    for blk in sm.get_matching_blocks():
        for k in range(blk.size):
            w = asr[blk.b + k]; times[blk.a + k] = (w['start'], w['end'])
    missing = [i for i, t in enumerate(times) if t is None]
    # interpolate gaps
    i = 0
    while i < len(toks):
        if times[i] is not None: i += 1; continue
        j = i
        while j < len(toks) and times[j] is None: j += 1
        t0 = times[i - 1][1] if i > 0 else 0.0
        t1 = times[j][0] if j < len(toks) else (times[i - 1][1] + 0.4 * (j - i))
        n = j - i
        for k in range(n):
            s = t0 + (t1 - t0) * k / n; e = t0 + (t1 - t0) * (k + 1) / n
            times[i + k] = (round(s, 3), round(e, 3))
        i = j
    out = [{'w': t, 'start': round(s, 3), 'end': round(e, 3)} for t, (s, e) in zip(toks, times)]
    return out, [toks[i] for i in missing]

if __name__ == '__main__':
    words, miss = align(open(sys.argv[1]).read(), json.load(open(sys.argv[2])))
    json.dump(words, open(sys.argv[3], 'w'), indent=0)
    print(f"{sys.argv[1]}: {len(words)} tokens, {len(miss)} interpolated: {miss}")
