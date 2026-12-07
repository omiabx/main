import sys,re
# usage: srtg.py file regex [ctx]
f,rx=sys.argv[1],sys.argv[2]; c=int(sys.argv[3]) if len(sys.argv)>3 else 3
B=[b.split("\n") for b in open(f,encoding="utf-8-sig",errors="replace").read().replace("\r","").strip().split("\n\n")]
B=[(b[1][:8]," ".join(b[2:])) for b in B if len(b)>=3]
hit=set()
for i,(t,x) in enumerate(B):
    if re.search(rx,x,re.I): hit.update(range(max(0,i-c),min(len(B),i+c+1)))
last=-2
for i in sorted(hit):
    if i!=last+1: print("--")
    h,m,s=B[i][0].split(":"); print(f"{int(h)*3600+int(m)*60+int(s):5d}s {B[i][1]}"); last=i
