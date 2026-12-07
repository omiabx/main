import sys,subprocess,numpy as np
from faster_whisper import WhisperModel
# args: model video start dur
m=WhisperModel(sys.argv[1],device="cpu",compute_type="int8",cpu_threads=4)
raw=subprocess.run(["ffmpeg","-nostdin","-v","error","-ss",sys.argv[3],"-t",sys.argv[4],"-i",sys.argv[2],"-vn","-ac","1","-ar","16000","-f","s16le","-"],capture_output=True).stdout
a=np.frombuffer(raw,np.int16).astype(np.float32)/32768
for beam in (5,):
    segs,_=m.transcribe(a,language="en",beam_size=beam,word_timestamps=True,condition_on_previous_text=False)
    for s in segs:
        print(f"[{float(sys.argv[3])+s.start:.1f}-{float(sys.argv[3])+s.end:.1f}]", " ".join(f"{w.word.strip()}({w.probability:.2f})" for w in s.words))
