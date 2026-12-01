import sys, json
from faster_whisper import WhisperModel
src, out, size = sys.argv[1], sys.argv[2], (sys.argv[3] if len(sys.argv)>3 else "small.en")
import numpy as np, subprocess
audio=np.frombuffer(subprocess.run(["ffmpeg","-v","error","-i",src,"-ac","1","-ar","16000","-f","s16le","-"],capture_output=True).stdout,np.int16).astype(np.float32)/32768
m = WhisperModel(size, device="cpu", compute_type="int8")
segs, info = m.transcribe(audio, word_timestamps=True, vad_filter=False, beam_size=5)
res=[]
for s in segs:
    res.append({"start":s.start,"end":s.end,"text":s.text,"words":[{"w":w.word,"s":w.start,"e":w.end,"p":w.probability} for w in s.words]})
json.dump(res, open(out,"w"), indent=1)
for r in res: print(f"[{r['start']:7.2f}-{r['end']:7.2f}]{r['text']}")
