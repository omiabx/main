# cut_ep.py <map.json> <episode title> [pad_s]  -> episodes/<slug>.mp4 and episodes/<slug>.words.json (base.en)
import sys,json,re,subprocess,os,numpy as np
from faster_whisper import WhisperModel
mp,title=sys.argv[1],sys.argv[2]; pad=float(sys.argv[3]) if len(sys.argv)>3 else 70
M=json.load(open(mp))
ts=[x["t"] for x in M["samples"] if x["ep"]==title]
cl=[[ts[0]]]
for t in ts[1:]:
    (cl[-1].append(t) if t-cl[-1][-1]<=400 else cl.append([t]))
c=max(cl,key=len); a,b=c[0],c[-1]+20
a=max(0,a-pad); b=min(M["duration"],b+pad)
slug=re.sub(r"[^A-Za-z0-9]+","_",title).strip("_")
E="/home/user/main/sinistory/criminals/footage/episodes/"
out=E+slug+".mp4"
subprocess.run(["ffmpeg","-v","error","-y","-ss",str(a),"-to",str(b),"-i",M["disc"],"-c","copy","-avoid_negative_ts","make_zero",out],check=True)
json.dump({"disc":M["disc"],"offset":a,"end":b},open(E+slug+".src.json","w"))
audio=np.frombuffer(subprocess.run(["ffmpeg","-v","error","-i",out,"-ac","1","-ar","16000","-f","s16le","-"],capture_output=True).stdout,np.int16).astype(np.float32)/32768
m=WhisperModel("base.en",device="cpu",compute_type="int8",cpu_threads=int(os.environ.get("THREADS","2")))
segs,_=m.transcribe(audio,word_timestamps=True,beam_size=5,vad_filter=False)
words=[{"w":w.word.strip(),"s":round(w.start,2),"e":round(w.end,2)} for s in segs for w in s.words]
json.dump(words,open(E+slug+".words.json","w"))
print(title,"->",out,f"{(b-a)/60:.1f} min,",len(words),"words")
