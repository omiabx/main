"""Transcribe VO files and align each against the script's VO chunks.
usage: python3 vo_check.py SCRIPT.md out_dir file1.mp3 ...
"""
import sys, re, json, subprocess, difflib
import numpy as np
from faster_whisper import WhisperModel
script, outdir, files = sys.argv[1], sys.argv[2], sys.argv[3:]
s = open(script).read()
chunks = re.findall(r"\*\*VO chunk (\d)\*\*\n\n```\n(.*?)```", s, re.S)
def norm(t):
    t = re.sub(r"\(CLIP [A-Z]+\)", " ", t)
    t = t.lower().replace("’", "'")
    t = re.sub(r"[^a-z0-9' ]+", " ", t)
    return t.split()
C = {n: norm(t) for n, t in chunks}
m = WhisperModel('medium.en', device='cpu', compute_type='int8', cpu_threads=4)
res = {}
for f in files:
    raw = subprocess.run(['ffmpeg','-nostdin','-v','error','-i',f,'-ac','1','-ar','16000','-f','s16le','-'],capture_output=True).stdout
    au = np.frombuffer(raw, np.int16).astype(np.float32)/32768
    segs,_ = m.transcribe(au, beam_size=5, word_timestamps=True, condition_on_previous_text=False, initial_prompt="SpongeBob, Mr. Krabs, Squidward, Krusty Krab, Bikini Bottom, Hillenburg")
    words=[]
    for sg in segs:
        for w in sg.words:
            for tok in norm(w.word):
                words.append((tok, w.start, w.probability))
    toks=[w[0] for w in words]
    best=max(C, key=lambda n: difflib.SequenceMatcher(None, toks, C[n], autojunk=False).ratio())
    sm=difflib.SequenceMatcher(None, C[best], toks, autojunk=False)
    diffs=[]
    for op,a1,a2,b1,b2 in sm.get_opcodes():
        if op=='equal': continue
        t = words[b1][1] if b1 < len(words) else (words[-1][1] if words else 0)
        diffs.append(dict(op=op, script=' '.join(C[best][a1:a2]), heard=' '.join(toks[b1:b2]), t=round(t,2),
                          ctx=' '.join(C[best][max(0,a1-5):a2+5])))
    res[f]=dict(chunk=best, ratio=round(sm.ratio(),4), n_script=len(C[best]), n_heard=len(toks), dur=round(len(au)/16000,2), diffs=diffs,
                text=' '.join(toks))
    print(f.split('/')[-1][:8], 'chunk', best, 'ratio', round(sm.ratio(),4), 'diffs', len(diffs), flush=True)
json.dump(res, open(f'{outdir}/vo_check.json','w'), indent=1)
