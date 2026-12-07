import json, sys, subprocess, urllib.parse, re, math, collections, numpy as np
from faster_whisper import WhisperModel
# args: step name...   samples 40s windows every <step> seconds of a chapterless disc file
T=json.load(open("corpus/transcripts.json"))
def words(t): return re.findall(r"[a-z']+", t.lower())
docs={k.replace("/transcript",""):collections.Counter(words(re.sub(r"\{\{L\|[^|]*\|","",v))) for k,v in T.items()}
N=len(docs); df=collections.Counter(w for c in docs.values() for w in c); idf={w:math.log(N/(1+n)) for w,n in df.items()}
m=WhisperModel("base.en",device="cpu",compute_type="int8",cpu_threads=4)
B="https://archive.org/download/spongebob-first-100-disc-01-1-8_202605/"
step=float(sys.argv[1])
for name in sys.argv[2:]:
    u=B+urllib.parse.quote(name)
    L=float(subprocess.run(["ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0",u],capture_output=True,text=True).stdout)
    t=20.0
    while t<L-30:
        raw=subprocess.run(["ffmpeg","-nostdin","-v","error","-ss",str(t),"-t","40","-i",u,"-vn","-ac","1","-ar","16000","-f","s16le","-"],capture_output=True).stdout
        segs,_=m.transcribe(np.frombuffer(raw,np.int16).astype(np.float32)/32768,language="en",beam_size=1)
        txt=" ".join(x.text for x in segs); q=collections.Counter(words(txt))
        sc=sorted(((sum(q[w]*min(cn[w],3)*idf.get(w,0)**2 for w in q)/(1+math.sqrt(sum(cn.values()))),k) for k,cn in docs.items()),reverse=True)[:2]
        print(json.dumps([name[22:28],round(t),[(round(a,1),b) for a,b in sc],txt[:80]]),flush=True)
        t+=step
