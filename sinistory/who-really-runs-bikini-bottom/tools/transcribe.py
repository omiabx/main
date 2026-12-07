import sys, json, subprocess, numpy as np
def load(f):
    raw=subprocess.run(["ffmpeg","-nostdin","-v","error","-i",f,"-ac","1","-ar","16000","-f","s16le","-"],capture_output=True).stdout
    return np.frombuffer(raw,np.int16).astype(np.float32)/32768.0
from faster_whisper import WhisperModel
model_name = sys.argv[1]; out = sys.argv[2]; files = sys.argv[3:]
m = WhisperModel(model_name, device="cpu", compute_type="int8", cpu_threads=4)
for f in files:
    segs, info = m.transcribe(load(f), language="en", word_timestamps=True, vad_filter=False, beam_size=5)
    res = []
    for s in segs:
        res.append({"start": s.start, "end": s.end, "text": s.text, "words": [(w.start, w.end, w.word, w.probability) for w in (s.words or [])]})
    name = f.rsplit('/',1)[-1].rsplit('.',1)[0]
    json.dump(res, open(f"{out}/{name}.json","w"))
    with open(f"{out}/{name}.txt","w") as fh:
        for s in res: fh.write(f"[{s['start']:7.2f}-{s['end']:7.2f}] {s['text'].strip()}\n")
    print("done", name, flush=True)
