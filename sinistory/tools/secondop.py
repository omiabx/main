# secondop.py [IDs...] : large-v3 re-transcription of non-EXACT clips -> results[id]["heard_large"]
import json,sys,re,subprocess,numpy as np,os
from faster_whisper import WhisperModel
V="/home/user/main/sinistory/criminals/verify/"; E="/home/user/main/sinistory/criminals/footage/episodes/"
r=json.load(open(V+"results.json")); ids=sys.argv[1:] or [k for k,v in r.items() if v.get("status") in ("CLOSE","CHECK")]
m=WhisperModel("large-v3",device="cpu",compute_type="int8",cpu_threads=4)
for k in ids:
    v=r[k]; s=re.sub(r"[^A-Za-z0-9]+","_",v["ep"]).strip("_")
    a=np.frombuffer(subprocess.run(["ffmpeg","-v","error","-ss",str(max(0,v["ep_start"]-0.6)),"-to",str(v["ep_end"]+0.8),"-i",E+s+".mp4","-ac","1","-ar","16000","-f","s16le","-"],capture_output=True).stdout,np.int16).astype(np.float32)/32768
    segs,_=m.transcribe(a,beam_size=5,language="en",condition_on_previous_text=False)
    v["heard_large"]=" ".join(x.text.strip() for x in segs); print(k,"|",v["heard"],"|| LARGE:",v["heard_large"],flush=True)
    json.dump(r,open(V+"results.json","w"),indent=1)
