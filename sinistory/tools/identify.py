# identify.py <item> <prefix> <outdir> <seasons> <need titles...|-> <titlenum...>
# download per-title mp4s, identify each by audio, keep needed ones as <outdir>/<slug>.mp4
import sys,json,re,os,subprocess,urllib.parse,numpy as np,concurrent.futures as cf
from faster_whisper import WhisperModel
item,prefix,out,seasons=sys.argv[1:5]; need=set(sys.argv[5].split("|")); nums=sys.argv[6:]
R="/home/user/main/sinistory/criminals/research/"; os.makedirs(out,exist_ok=True)
eps=[e for e in json.load(open(R+"main_corpus.json")) if e["season"] in set(map(int,seasons.split(",")))]
def toks(t): return re.findall(r"[a-z']+",t.lower())
def grams(w): return set(zip(w,w[1:],w[2:]))
G={e["title"]:grams(toks(re.sub(r"\[[^\]]*\]|''|\{\{[Ll]\|[^|]*\|","",open(R+"transcripts/"+e["file"]).read()))) for e in eps}
def dl(n):
    f=f"{out}/t{n}.mp4"
    if not os.path.exists(f): subprocess.run(["curl","-sL","-o",f,"https://archive.org/download/"+item+"/"+urllib.parse.quote(prefix+n+".mp4")])
    return n,f
with cf.ThreadPoolExecutor(6) as ex: files=list(ex.map(dl,nums))
m=WhisperModel("tiny.en",device="cpu",compute_type="int8",cpu_threads=4)
for n,f in files:
    hits={}
    for t0 in (90,240,420):
        a=np.frombuffer(subprocess.run(["ffmpeg","-v","error","-ss",str(t0),"-t","30","-i",f,"-ac","1","-ar","16000","-f","s16le","-"],capture_output=True).stdout,np.int16).astype(np.float32)/32768
        g=grams(toks(" ".join(s.text for s in m.transcribe(a,beam_size=1)[0])))
        if g:
            sc=max(((len(g&v),k) for k,v in G.items())); hits[sc[1]]=hits.get(sc[1],0)+sc[0]
    best=max(hits,key=hits.get) if hits else None
    if best in need:
        dst=f"{out}/"+re.sub(r"[^A-Za-z0-9]+","_",best).strip("_")+".mp4"; os.replace(f,dst); print("KEEP",n,best,hits[best],flush=True)
    else:
        os.remove(f); print("drop",n,best,hits.get(best),flush=True)
