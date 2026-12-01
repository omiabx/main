# visual.py : frame strips for visual claims anchored on nearby dialogue (verify/visuals.tsv -> verify/frames/Vxx.jpg)
import json,re,os,subprocess,numpy as np
from rapidfuzz import fuzz
V="/home/user/main/sinistory/criminals/verify/"; E="/home/user/main/sinistory/criminals/footage/episodes/"
def norm(t): return " ".join(re.findall(r"[a-z']+",t.lower().replace("-"," ")))
res=json.load(open(V+"visuals.json")) if os.path.exists(V+"visuals.json") else {}
for line in open(V+"visuals.tsv"):
    vid,ep,anchor,a,b,desc=line.rstrip("\n").split("\t")
    if vid in res and res[vid].get("found"): continue
    s=re.sub(r"[^A-Za-z0-9]+","_",ep).strip("_")
    if not os.path.exists(E+s+".words.json"): res[vid]={"found":False,"ep":ep,"desc":desc}; continue
    W=json.load(open(E+s+".words.json")); wn=[norm(w["w"]) for w in W]; q=norm(anchor); L=len(q.split())
    best=(0,0)
    for i in range(len(W)):
        sc=fuzz.ratio(q," ".join(x for x in wn[i:i+L] if x))
        if sc>best[0]: best=(sc,i)
    sc,i=best; t=W[i]["s"]
    fr=[]
    for k,tt in enumerate(np.linspace(max(0,t+float(a)),t+float(b),4)):
        f=f"{V}frames/{vid}_{k}.jpg"; subprocess.run(["ffmpeg","-v","error","-y","-ss",f"{tt:.2f}","-i",E+s+".mp4","-frames:v","1","-vf","scale=480:-2",f]); fr.append(f)
    subprocess.run(["ffmpeg","-v","error","-y"]+sum([["-i",f] for f in fr],[])+["-filter_complex","hstack=inputs=4",f"{V}frames/{vid}.jpg"])
    for f in fr: os.remove(f)
    res[vid]={"found":True,"ep":ep,"desc":desc,"anchor_score":sc,"t":round(t,2),"range":[round(t+float(a),2),round(t+float(b),2)]}
    print(vid,ep,round(sc),round(t,1),desc,flush=True)
json.dump(res,open(V+"visuals.json","w"),indent=1)
