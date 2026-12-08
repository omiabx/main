"""Replace the CTA in every VO with vo/vo_cta.mp3 (same clip for all five).
Writes vo/vo_<s>.mp3 (original kept as vo/orig/vo_<s>.mp3) and shifts vo_<s>.words.json.
Run with the faster-whisper venv: python splice_cta.py tsla avgo wolf spy sitm"""
import json, subprocess, sys, os, shutil, numpy as np
from faster_whisper import WhisperModel
SR = 48000; R = os.path.dirname(os.path.abspath(__file__)) + '/..'
CTA_IDX = {'tsla': 153, 'avgo': 166, 'wolf': 170, 'spy': 164, 'sitm': 141}
dec = lambda p, sr=SR: np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', p, '-ac', '1', '-ar', str(sr), '-f', 'f32le', '-'], capture_output=True).stdout, np.float32)
cta = dec(f'{R}/vo/vo_cta.mp3'); nz = np.where(np.abs(cta) > 0.01)[0]; cta = cta[max(0, nz[0] - int(0.03 * SR)): nz[-1] + int(0.25 * SR)]
m = WhisperModel('medium.en', device='cpu', compute_type='int8')
segs, _ = m.transcribe(dec(f'{R}/vo/vo_cta.mp3', 16000)[max(0, nz[0] * 16000 // SR - 480):], word_timestamps=True, beam_size=5)
cw = [{'w': w.word.strip(), 's': round(w.start, 3), 'e': round(w.end, 3), 'p': round(w.probability, 3)} for s in segs for w in s.words]
print('CTA heard as:', ' '.join(w['w'] for w in cw))
os.makedirs(f'{R}/vo/orig', exist_ok=True)
for s in sys.argv[1:]:
    src = f'{R}/vo/orig/vo_{s}.mp3'
    if not os.path.exists(src): shutil.copy(f'{R}/vo/vo_{s}.mp3', src); shutil.copy(f'{R}/vo/vo_{s}.words.json', f'{R}/vo/orig/vo_{s}.words.json')
    words = json.load(open(f'{R}/vo/orig/vo_{s}.words.json')); i = CTA_IDX[s]
    cut = (words[i - 1]['e'] + words[i]['s']) / 2; pre_gap = words[i]['s'] - cut
    v = dec(src); out = np.concatenate([v[:int(cut * SR)], np.zeros(int(pre_gap * SR), np.float32), cta])
    subprocess.run(['ffmpeg', '-y', '-v', 'error', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', '-', '-c:a', 'libmp3lame', '-b:a', '192k', f'{R}/vo/vo_{s}.mp3'], input=out.tobytes(), check=True)
    t0 = words[i]['s']; json.dump(words[:i] + [dict(w, s=round(w['s'] + t0, 3), e=round(w['e'] + t0, 3)) for w in cw], open(f'{R}/vo/vo_{s}.words.json', 'w'), indent=0)
    print(s, 'new length', round(len(out) / SR, 2))
