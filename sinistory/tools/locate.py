# locate.py <disc.mp4> <out.json> [season,season,...]  -> episode time ranges on a disc
import sys,json,re,subprocess,numpy as np,collections
from faster_whisper import WhisperModel
disc,out=sys.argv[1],sys.argv[2]; seasons=set(map(int,sys.argv[3].split(","))) if len(sys.argv)>3 else None
R="/home/user/main/sinistory/criminals/research/"
eps=[e for e in json.load(open(R+"main_corpus.json")) if not seasons or e["season"] in seasons]
def toks(t): return re.findall(r"[a-z']+",t.lower())
def grams(w): return set(zip(w,w[1:],w[2:]))
ep_g={}
for e in eps:
    t=open(R+"transcripts/"+e["file"]).read()
    t=re.sub(r"\[[^\]]*\]|''|\{\{[Ll]\|[^|]*\|","",t)
    ep_g[e["title"]]=grams(toks(t))
audio=np.frombuffer(subprocess.run(["ffmpeg","-v","error","-i",disc,"-ac","1","-ar","16000","-f","s16le","-"],capture_output=True).stdout,np.int16).astype(np.float32)/32768
dur=len(audio)/16000
m=WhisperModel("tiny.en",device="cpu",compute_type="int8",cpu_threads=2)
STEP,WIN=150,20; res=[]
for t0 in np.arange(0,dur-5,STEP):
    seg=audio[int(t0*16000):int(min(dur,t0+WIN)*16000)]
    txt=" ".join(s.text for s in m.transcribe(seg,beam_size=1,vad_filter=True)[0])
    g=grams(toks(txt)); best=None;bs=0
    if len(g)>=3:
        sc=sorted(((len(g&eg),ti) for ti,eg in ep_g.items()),reverse=True)
        bs,best=sc[0]; second=sc[1][0] if len(sc)>1 else 0
        if bs<2 or bs<=second: best=None
    res.append({"t":float(t0),"ep":best,"score":bs,"text":txt[:120]})
# collapse into ranges
rng=collections.OrderedDict()
for r in res:
    if r["ep"]:
        a=rng.setdefault(r["ep"],[r["t"],r["t"]+WIN,0]); a[0]=min(a[0],r["t"]); a[1]=max(a[1],r["t"]+WIN); a[2]+=1
json.dump({"disc":disc,"duration":dur,"samples":res,"ranges":rng},open(out,"w"),indent=1)
for k,(a,b,n) in sorted(rng.items(),key=lambda x:x[1][0]): print(f"{a/60:6.1f}-{b/60:6.1f} min  n={n:2d}  {k}")
