import os
CACHE=os.environ.get("SINISTORY_CACHE","cache")
import json, re, sys
T=json.load(open(CACHE+"/corpus/transcripts.json"))
E=json.load(open(CACHE+"/corpus/episodes_wp.json"))
main={e["title"].lower():e for e in E}
def conv(line):
    if line.startswith("{{L|") and line.rstrip().endswith("}}"):
        body=line[4:line.rstrip().rfind("}}")]
        if body.startswith("''["): return body
        sp,_,tx=body.partition("|"); return sp+": "+tx
    return line
def clean(t):
    t="\n".join(conv(l) for l in t.split("\n"))
    t=re.sub(r"\{\{[^{}]*\}\}","",t); t=re.sub(r"\[\[(?:[^\]|]*\|)?([^\]]*)\]\]",r"\1",t); t=re.sub(r"'''?","",t); return t
pat=re.compile(sys.argv[1], re.I); ctx=int(sys.argv[2]) if len(sys.argv)>2 else 0; mainonly="--all" not in sys.argv
hits=0; eps=set()
for title,txt in sorted(T.items()):
    ep=title.replace("/transcript","")
    e=main.get(ep.lower())
    if mainonly and not e: continue
    lines=clean(txt).split("\n")
    for i,l in enumerate(lines):
        if pat.search(l):
            hits+=1; eps.add(ep)
            tag=f"S{e['season']} {e['date']}" if e else "non-main"
            print(f"## {ep} [{tag}]: " + " / ".join(x.strip() for x in lines[max(0,i-ctx):i+ctx+1])[:400])
print(f"--- {hits} hits in {len(eps)} episodes", file=sys.stderr)
