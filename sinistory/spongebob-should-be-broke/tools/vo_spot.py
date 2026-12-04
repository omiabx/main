import sys, subprocess, numpy as np
from faster_whisper import WhisperModel
m = WhisperModel('medium.en', device='cpu', compute_type='int8', cpu_threads=4)
for spec in sys.argv[1:]:
    f, a, b = spec.split('@')
    raw = subprocess.run(['ffmpeg','-nostdin','-v','error','-ss',a,'-to',b,'-i',f,'-ac','1','-ar','16000','-f','s16le','-'],capture_output=True).stdout
    au = np.frombuffer(raw, np.int16).astype(np.float32)/32768
    for bs in (5,):
        segs,_ = m.transcribe(au, beam_size=bs, word_timestamps=True, condition_on_previous_text=False)
        ws=[f"{w.word.strip()}@{float(a)+w.start:.2f}({w.probability:.2f})" for s in segs for w in s.words]
        print(f.split('/')[-1][:8], a, b, ' '.join(ws))
