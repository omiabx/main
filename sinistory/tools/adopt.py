# adopt.py <file.mp4> <episode title> : use a standalone clean episode file as the episode source (re-transcribe base.en)
import sys,json,re,subprocess,os,numpy as np
from faster_whisper import WhisperModel
src,title=sys.argv[1],sys.argv[2]; E="/home/user/main/sinistory/criminals/footage/episodes/"
slug=re.sub(r"[^A-Za-z0-9]+","_",title).strip("_")
for ext in (".mp4",".words.json",".src.json"):
    if os.path.exists(E+slug+ext): os.replace(E+slug+ext,E+slug+".subbed"+ext)
os.symlink(os.path.abspath(src),E+slug+".mp4")
json.dump({"disc":os.path.abspath(src),"offset":0,"end":None},open(E+slug+".src.json","w"))
a=np.frombuffer(subprocess.run(["ffmpeg","-v","error","-i",src,"-ac","1","-ar","16000","-f","s16le","-"],capture_output=True).stdout,np.int16).astype(np.float32)/32768
m=WhisperModel("base.en",device="cpu",compute_type="int8",cpu_threads=4)
segs,_=m.transcribe(a,word_timestamps=True,beam_size=5)
W=[{"w":w.word.strip(),"s":round(w.start,2),"e":round(w.end,2)} for s in segs for w in s.words]
json.dump(W,open(E+slug+".words.json","w")); print(title,len(W),"words")
