import sys,re,os
T="/home/user/main/sinistory/criminals/research/transcripts/"
title,pat=sys.argv[1],re.compile(sys.argv[2],re.I); n=int(sys.argv[3]) if len(sys.argv)>3 else 3
lines=[re.sub(r"\{\{[Ll]\|([^|]*)\|","\\1: ",l).replace("}}","").replace("''","") for l in open(T+title+".txt").read().splitlines()]
lines=[l for l in lines if l.strip()]
shown=set()
for i,l in enumerate(lines):
    if pat.search(l):
        for j in range(max(0,i-n),min(len(lines),i+n+1)):
            if j not in shown: print(f"{j:4d} {lines[j][:400]}"); shown.add(j)
        print("   ---")
