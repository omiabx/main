# verify.py : locate + word-for-word check every quote whose episode has been cut. Results -> verify/results.json, frames -> verify/frames/
import json,re,os,subprocess,numpy as np,difflib
from rapidfuzz import fuzz
V="/home/user/main/sinistory/criminals/verify/"; E="/home/user/main/sinistory/criminals/footage/episodes/"
os.makedirs(V+"frames",exist_ok=True)
NUM={"0":"zero","1":"one","2":"two","3":"three","4":"four","5":"five","6":"six","7":"seven","8":"eight","9":"nine","90":"ninety","26":"twenty six","300":"three hundred","364":"three hundred sixty four","99":"ninety nine"}
def norm(t):
    t=t.lower().replace("—"," ").replace("-"," ").replace("’","'")
    t=re.sub(r"\$?(\d+)",lambda m:" "+NUM.get(m.group(1),m.group(1))+" ",t)
    return re.findall(r"[a-z']+",t)
def slug(t): return re.sub(r"[^A-Za-z0-9]+","_",t).strip("_")
res=json.load(open(V+"results.json")) if os.path.exists(V+"results.json") else {}
model=None
for line in open(V+"quotes.tsv"):
    qid,ep,spk,q=line.rstrip("\n").split("\t")
    if qid in res and res[qid].get("status")!="NO_EPISODE": continue
    s=slug(ep)
    if not os.path.exists(E+s+".words.json"): res[qid]={"status":"NO_EPISODE","ep":ep}; continue
    W=json.load(open(E+s+".words.json")); src=json.load(open(E+s+".src.json"))
    wt=[" ".join(norm(w["w"])) for w in W]; qt=norm(q); L=len(qt); qs=" ".join(qt)
    best=(0,0,0)
    for i in range(len(W)):
        for n in range(max(1,L-3),L+4):
            if i+n>len(W): break
            sc=fuzz.ratio(qs," ".join(x for x in wt[i:i+n] if x))
            if sc>best[0]: best=(sc,i,i+n)
    sc,i,j=best; t0=max(0,W[i]["s"]-1.5); t1=W[j-1]["e"]+1.5
    if model is None:
        from faster_whisper import WhisperModel
        model=WhisperModel("medium.en",device="cpu",compute_type="int8",cpu_threads=int(os.environ.get("THREADS","3")))
    au=np.frombuffer(subprocess.run(["ffmpeg","-v","error","-ss",str(t0),"-to",str(t1),"-i",E+s+".mp4","-ac","1","-ar","16000","-f","s16le","-"],capture_output=True).stdout,np.int16).astype(np.float32)/32768
    segs,_=model.transcribe(au,word_timestamps=True,beam_size=5,initial_prompt=None)
    ww=[{"w":w.word.strip(),"s":t0+w.start,"e":t0+w.end} for sg in segs for w in sg.words]
    # tighten to the quote inside the window
    wn=[" ".join(norm(w["w"])) for w in ww]; b2=(0,0,len(ww))
    for a in range(len(ww)):
        for n in range(max(1,L-3),L+4):
            if a+n>len(ww): break
            sc2=fuzz.ratio(qs," ".join(x for x in wn[a:a+n] if x))
            if sc2>b2[0]: b2=(sc2,a,a+n)
    sc2,a,b=b2; heard=" ".join(w["w"] for w in ww[a:b]) if ww else ""
    ht=norm(heard); diff=[]
    for op,x1,x2,y1,y2 in difflib.SequenceMatcher(None,qt,ht).get_opcodes():
        if op!="equal": diff.append(f"{op}: script '{' '.join(qt[x1:x2])}' / audio '{' '.join(ht[y1:y2])}'")
    qs_t=ww[a]["s"] if ww else t0; qe_t=ww[b-1]["e"] if ww else t1
    status="EXACT" if not diff and sc2>=90 else ("CLOSE" if sc2>=75 else "CHECK")
    # frames: 4 across the line
    fr=[]
    for k,tt in enumerate(np.linspace(qs_t+0.1,max(qs_t+0.2,qe_t-0.1),4)):
        f=f"{V}frames/{qid}_{k}.jpg"
        subprocess.run(["ffmpeg","-v","error","-y","-ss",f"{tt:.2f}","-i",E+s+".mp4","-frames:v","1","-vf","scale=480:-2",f]); fr.append(f)
    subprocess.run(["ffmpeg","-v","error","-y"]+sum([["-i",f] for f in fr],[])+["-filter_complex","hstack=inputs=4",f"{V}frames/{qid}.jpg"])
    for f in fr: os.remove(f)
    res[qid]={"ep":ep,"speaker":spk,"script":q,"heard":heard,"score":sc2,"diff":diff,"status":status,
              "ep_start":round(qs_t,2),"ep_end":round(qe_t,2),"disc":src["disc"],"disc_start":round(src["offset"]+qs_t,2),"disc_end":round(src["offset"]+qe_t,2),"strip":f"frames/{qid}.jpg"}
    print(f"{qid} {status} {sc2:.0f}  heard: {heard}",flush=True)
    json.dump(res,open(V+"results.json","w"),indent=1)
json.dump(res,open(V+"results.json","w"),indent=1)
