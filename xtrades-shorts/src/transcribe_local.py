import sys, json, subprocess, numpy as np
from faster_whisper import WhisperModel
m = WhisperModel('small.en', compute_type='int8')
for name in sys.argv[1:]:
    a = np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f"audio/{name}.final.wav",'-ac','1','-ar','16000','-f','f32le','-'],capture_output=True).stdout, dtype=np.float32)
    segs, _ = m.transcribe(a, word_timestamps=True, beam_size=5)
    words = []
    for s in segs:
        for w in s.words:
            words.append({'w': w.word.strip(), 's': round(w.start,3), 'e': round(w.end,3)})
    json.dump(words, open(f'audio/{name}.words.json','w'), indent=0)
    print(name, len(words), ' '.join(x['w'] for x in words))
