# trims.py : precise in/out points for partial clips (medium.en word timestamps on a window) -> verify/clip_trims.json
import json,re,subprocess,numpy as np,os
from faster_whisper import WhisperModel
CR="/home/user/main/sinistory/criminals/"; R=json.load(open(CR+"verify/results.json"))
PART={"BB01":"you ma'am are a parole violator","DR01":"litterbugs this is why i joined the force","KP03":"i am a huge spongebob fan",
"LC01":"there ain't nothing worse than a thief thieves need to be locked up forever","HM03":"i'm the one who gave him the uniform in the first place he's my responsibility",
"SP02":"i'm the last person i would have suspected but i was looking for me all the time it's the perfect crime",
"WN02":"only three hundred sixty four days and nine years left","OR03":"i'm afraid we're gonna have to take you in"}
m=WhisperModel("medium.en",device="cpu",compute_type="int8",cpu_threads=4)
def toks(t):
    t=t.lower().replace("-"," "); t=t.replace("364","three hundred sixty four").replace("9 years","nine years"); return re.findall(r"[a-z']+",t)
out={}
for q,ph in PART.items():
    r=R[q]; src=CR+"footage/episodes/"+re.sub(r"[^A-Za-z0-9]+","_",r["ep"]).strip("_")+".mp4"
    a0=r["ep_start"]-0.8; a=np.frombuffer(subprocess.run(["ffmpeg","-v","error","-ss",str(a0),"-to",str(r["ep_end"]+0.8),"-i",src,"-ac","1","-ar","16000","-f","s16le","-"],capture_output=True).stdout,np.int16).astype(np.float32)/32768
    W=[(t,a0+w.start,a0+w.end) for s in m.transcribe(a,word_timestamps=True,beam_size=5)[0] for w in s.words for t in toks(w.word)]
    p=ph.split(); best=None
    from difflib import SequenceMatcher
    for i in range(len(W)):
        for j in range(i+1,min(len(W),i+len(p)+4)+1):
            sc=SequenceMatcher(None,p,[x[0] for x in W[i:j]]).ratio()
            if not best or sc>best[0]: best=(sc,i,j)
    sc,i,j=best; out[q]={"start":round(W[i][1],2),"end":round(W[j-1][2],2),"score":round(sc,2),"heard":" ".join(x[0] for x in W[i:j])}
    print(q,out[q])
json.dump(out,open(CR+"verify/clip_trims.json","w"),indent=1)
