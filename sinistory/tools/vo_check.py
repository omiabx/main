# vo_check.py <audio> [chunk title|auto] -> identifies which script chunk a VO file is, aligns words, flags misreads
import sys,re,json,difflib,subprocess,numpy as np,os
from faster_whisper import WhisperModel
CR="/home/user/main/sinistory/criminals/"
md=open(CR+"03_voiceover_chunks.md").read()
chunks={m.group(1).strip():[p.strip() for p in m.group(2).strip().split("\n\n") if p.strip()] for m in re.finditer(r"## (.+?)\s+\(\d+ words.*?```text\n(.*?)```",md,re.S)}
NUM={"twenty nineteen":"2019","six hundred and sixty":"660"}
ONES="zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen".split()
TENS="_ _ twenty thirty forty fifty sixty seventy eighty ninety".split()
def card(n):
    if n<20: return ONES[n]
    if n<100: return TENS[n//10]+("" if n%10==0 else " "+ONES[n%10])
    if n<1000: return ONES[n//100]+" hundred"+("" if n%100==0 else " "+card(n%100))
    return card(n//1000)+" thousand"+("" if n%1000==0 else " "+card(n%1000))
def num2words(n,to=None):
    if to=="year" and 1900<=n<=2099 and n%100!=0 and not (2000<=n<=2009): return card(n//100)+" "+card(n%100)
    return card(n)
def _num(m):
    n=int(m.group(0))
    w=num2words(n,to="year") if 1900<=n<=2099 else num2words(n)
    return " "+w.replace("-"," ").replace(",","")+" "
def norm(t):
    t=t.lower().replace("’","'").replace("-"," ")
    t=re.sub(r"\d+",_num,t)
    return [x for x in re.findall(r"[a-z']+",t) if x!="and"]
src=sys.argv[1]; want=sys.argv[2] if len(sys.argv)>2 else "auto"
a=np.frombuffer(subprocess.run(["ffmpeg","-v","error","-i",src,"-ac","1","-ar","16000","-f","s16le","-"],capture_output=True).stdout,np.int16).astype(np.float32)/32768
m=WhisperModel(os.environ.get("VOMODEL","medium.en"),device="cpu",compute_type="int8",cpu_threads=4)
segs,_=m.transcribe(a,word_timestamps=True,beam_size=5,initial_prompt="SpongeBob, Plankton, Mr. Krabs, Squidward, Mrs. Puff, Bikini Bottom, Krusty Krab, Sandy Cheeks.")
W=[(w.word.strip(),w.start,w.end) for s in segs for w in s.words]
heard=[]; 
for w,s,e in W:
    for tok in norm(w): heard.append((tok,s,e))
ht=[h[0] for h in heard]
def score(name):
    st=[w for p in chunks[name] for w in norm(" ".join(p.split()))]
    return difflib.SequenceMatcher(None,st,ht,autojunk=False).ratio()
if want=="auto":
    sc=sorted(((score(k),k) for k in chunks),reverse=True); want=sc[0][1]; print("IDENTIFIED:",want,f"(match {sc[0][0]:.0%}; next {sc[1][1]} {sc[1][0]:.0%})")
paras=chunks[want]
script=[]; 
for pi,p in enumerate(paras):
    for tok in norm(p): script.append((tok,pi))
sm=difflib.SequenceMatcher(None,[s[0] for s in script],ht,autojunk=False)
issues=[]; wt=[None]*len(script)
for op,i1,i2,j1,j2 in sm.get_opcodes():
    if op=="equal":
        for k in range(i2-i1): wt[i1+k]=(heard[j1+k][1],heard[j1+k][2])
    else:
        t0=heard[j1][1] if j1<len(heard) else (heard[-1][2] if heard else 0)
        issues.append({"type":op,"script":" ".join(s[0] for s in script[i1:i2]),"heard":" ".join(h[0] for h in heard[j1:j2]),"at":round(t0,2)})
        for k in range(i2-i1):
            if j1+k<j2: wt[i1+k]=(heard[j1+k][1],heard[j1+k][2])
pt=[]
for pi in range(len(paras)):
    ts=[wt[k] for k,s in enumerate(script) if s[1]==pi and wt[k]]
    pt.append({"para":pi,"start":round(ts[0][0],2),"end":round(ts[-1][1],2),"text":paras[pi][:60]})
res={"file":src,"chunk":want,"paragraphs":pt,"issues":issues,"words":[{"w":s[0],"p":s[1],"t":wt[k]} for k,s in enumerate(script)]}
out=os.path.splitext(src)[0]+".align.json"; json.dump(res,open(out,"w"),indent=1)
print("paragraphs:"); [print(f"  {p['para']}: {p['start']:6.2f}-{p['end']:6.2f}  {p['text']}") for p in pt]
print("issues:" if issues else "issues: none (word-for-word match)")
for i in issues: print(f"  @{int(i['at']//60)}:{i['at']%60:05.2f} {i['type']}: script '{i['script']}' / heard '{i['heard']}'")
