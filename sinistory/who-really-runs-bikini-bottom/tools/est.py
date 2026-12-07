import re,sys
src=open("script_src.txt").read()
secs=[]
for blk in src.strip().split("\n## "):
    head,*lines=blk.lstrip("# ").split("\n"); secs.append((head,[l for l in lines if l.strip()]))
def t(s):
    p=[float(x) for x in s.split(":")]; v=0
    for x in p: v=v*60+x
    return v
def clipdur(l):
    m=re.findall(r'((?:\d+:)?\d+:\d+(?:\.\d+)?)[–-]((?:\d+:)?\d+:\d+(?:\.\d+)?)',l.split("|")[0])
    if not m: return 8.0 if "NARA" in l else 0
    return t(m[-1][1])-t(m[-1][0])
WPM=float(sys.argv[1]) if len(sys.argv)>1 else 150
tot=0;out=[]
for h,ls in secs:
    w=sum(len(l[3:].split()) for l in ls if l.startswith("VO:")); c=sum(clipdur(l) for l in ls if l.startswith("CLIP:"))
    if "NARA" in "".join(ls): c=0  # silent footage sits under VO
    d=w/WPM*60+c; out.append((h.split("|")[0].strip(),w,c,tot,d)); tot+=d
for o in out: print(f"{o[0]:28s} words={o[1]:4d} clips={o[2]:5.1f}s start={int(o[3]//60)}:{int(o[3]%60):02d} len={o[4]:.0f}s")
print("TOTAL words",sum(o[1] for o in out),"runtime",f"{int(tot//60)}:{int(tot%60):02d}")
