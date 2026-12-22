# Align whisper word times to the exact script; report every wording difference.
import json,re,glob,difflib
import sys
for f in sorted(glob.glob('../scripts/*.txt')):
    n=int(f.split('/')[-1][:2])
    if len(sys.argv)>1 and str(n) not in sys.argv[1:]: continue
    script=open(f).read().split(); wh=json.load(open(f'vo/t{n}.wav.json'))
    ch,ct=[],[]
    for w,s,e,p in wh:
        c=re.sub(r'[^a-z0-9$.]','',w.lower().replace('$0.50','50cents')).strip('.')
        for i,x in enumerate(c): ch.append(x); ct.append((s+(e-s)*i/len(c), s+(e-s)*(i+1)/len(c)))
    sc,own=[],[]
    for i,w in enumerate(script):
        for x in re.sub(r'[^a-z0-9$.]','',w.lower()).strip('.'): sc.append(x); own.append(i)
    sm=difflib.SequenceMatcher(None,''.join(sc),''.join(ch),autojunk=False); T={}
    for a,b,k in sm.get_matching_blocks():
        for j in range(k): i=own[a+j]; s,e=ct[b+j]; T.setdefault(i,[s,e]); T[i][1]=e
    out=[]; miss=[]
    for i,w in enumerate(script):
        if i not in T: miss.append(w); T[i]=[out[-1]['end']]*2 if out else [0,0]
        out.append(dict(text=w,start=round(T[i][0],3),end=round(T[i][1],3)))
    json.dump(out,open(f'vo/v{n}.json','w'))
    diffs=[(''.join(sc[a:b]),''.join(ch[c:d])) for t,a,b,c,d in sm.get_opcodes() if t!='equal']
    print(f'v{n} ratio {sm.ratio():.4f} diffs {diffs} missing {miss} end {out[-1]["end"]}')
