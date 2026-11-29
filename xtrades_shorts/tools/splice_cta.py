"""Replace the CTA sentence of a VO with a separately generated CTA clip.
Usage: python3 splice_cta.py vo.mp3 words.json cta.mp3 cta.asr.json out_vo.wav out_words.json
- cut point = midpoint of the pause before "More"
- the CTA clip's leading silence is trimmed to its first word, then placed after the same pause
- CTA word timings come from the CTA clip's own transcript, shifted into place"""
import json, subprocess, sys, os
import numpy as np, soundfile as sf
sys.path.insert(0, os.path.dirname(__file__))
from align import align
SR = 48000

def load(p):
    pcm = subprocess.run(['ffmpeg', '-v', 'error', '-i', p, '-f', 'f32le', '-ac', '1', '-ar', str(SR), '-'], capture_output=True, check=True).stdout
    return np.frombuffer(pcm, np.float32)

vo_p, words_p, cta_p, cta_asr_p, out_wav, out_words = sys.argv[1:7]
words = json.load(open(words_p)); vo = load(vo_p); cta = load(cta_p)
k = max(i for i, w in enumerate(words) if w['w'] == 'More')
prev_end, more_start = words[k - 1]['end'], words[k]['start']
gap = more_start - prev_end
cut = prev_end + gap / 2
cta_words, miss = align("More breakdowns like this live in the free Xtrades server. Link's in the caption.", json.load(open(cta_asr_p)))
lead = max(0.0, cta_words[0]['start'] - 0.04)                    # keep 40 ms before the first word
head = vo[:int(cut * SR)]
pad = np.zeros(int(max(0.0, more_start - cut - 0.04) * SR), np.float32)
tail = cta[int(lead * SR):]
fade = int(0.01 * SR); head = head.copy(); head[-fade:] *= np.linspace(1, 0, fade)
out = np.concatenate([head, pad, tail])
sf.write(out_wav, out, SR)
shift = (len(head) + len(pad)) / SR - lead
new = words[:k] + [{'w': w['w'], 'start': round(w['start'] + shift, 3), 'end': round(w['end'] + shift, 3)} for w in cta_words]
json.dump(new, open(out_words, 'w'), indent=0)
print(f"cut at {cut:.2f}s, CTA starts {new[k]['start']:.2f}s, new VO length {len(out)/SR:.2f}s, CTA tokens interpolated: {miss}")
