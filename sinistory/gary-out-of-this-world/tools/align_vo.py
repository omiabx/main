"""Word-time each section MP3 with faster-whisper, then map the times onto the
script's own words (difflib alignment, interpolating where whisper wrote numbers
as digits). Writes <section>.words.json as [[word, start, end], ...] and prints
any stretch where whisper heard something different from the script."""
import json, re, subprocess, sys, difflib, os
import numpy as np
from faster_whisper import WhisperModel
D = os.path.dirname(os.path.abspath(sys.argv[1]))
S = json.load(open(sys.argv[1]))
files = sys.argv[2:]
m = WhisperModel('medium.en', compute_type='int8')
norm = lambda w: re.sub(r"[^a-z0-9']", '', w.lower())
for f, sec in zip(files, S):
    y = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', f, '-ac', '1', '-ar', '16000', '-f', 'f32le', '-'],
                                     capture_output=True).stdout, np.float32)
    segs, _ = m.transcribe(y, word_timestamps=True, language='en', initial_prompt='SpongeBob, Gary, Plankton, Poseidon, Galcatacus, Vardazaryan, Hillenburg, poriferan.')
    hw = [(w.word.strip(), w.start, w.end) for s in segs for w in s.words]
    sw = sec['text'].split()
    a, b = [norm(w) for w in sw], [norm(w[0]) for w in hw]
    sm = difflib.SequenceMatcher(None, a, b, autojunk=False)
    times = [None] * len(sw)
    for tag, i1, i2, j1, j2 in sm.get_opcodes():
        if tag == 'equal':
            for k in range(i2 - i1): times[i1 + k] = (hw[j1 + k][1], hw[j1 + k][2])
        else:
            if j2 > j1:   # spread the heard span over the script words
                t0, t1 = hw[j1][1], hw[j2 - 1][2]
                n = i2 - i1
                for k in range(n): times[i1 + k] = (t0 + (t1 - t0) * k / max(n, 1), t0 + (t1 - t0) * (k + 1) / max(n, 1))
            if tag != 'equal' and not (tag == 'replace' and re.fullmatch(r'[\d,.$%-]+', ' '.join(b[j1:j2]).replace(' ', '') or 'x')):
                print(f"  {os.path.basename(f)} @{hw[j1][1] if j1 < len(hw) else '?'}: script [{' '.join(sw[i1:i2])}] heard [{' '.join(w[0] for w in hw[j1:j2])}]")
    # fill words whisper missed entirely
    for i in range(len(times)):
        if times[i] is None:
            p = next((times[k][1] for k in range(i - 1, -1, -1) if times[k]), 0.0)
            q = next((times[k][0] for k in range(i + 1, len(times)) if times[k]), p + 0.3)
            times[i] = (p, q)
    out = [[w, round(t[0], 3), round(t[1], 3)] for w, t in zip(sw, times)]
    json.dump(out, open(f.replace('.mp3', '.words.json'), 'w'))
    print(f"{os.path.basename(f)}: {len(sw)} script words, {len(hw)} heard, ratio {sm.ratio():.3f}")
