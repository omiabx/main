import json,re,sys
eps=json.load(open("main_corpus.json"))
pat=re.compile(sys.argv[1],re.I); ctx=int(sys.argv[2]) if len(sys.argv)>2 else 0
hits=0;eph=0
for e in eps:
    lines=open("transcripts/"+e["file"]).read().splitlines()
    m=[i for i,l in enumerate(lines) if pat.search(l)]
    if not m: continue
    eph+=1; hits+=len(m)
    if ctx>=0:
        print(f"== S{e['season']} {e['title']} ({e['airdate']}) [{len(m)}]")
        for i in m[:6]: print("   ", re.sub(r"\s+"," ",lines[i])[:220])
print(f"## episodes {eph}/{len(eps)} lines {hits}")
