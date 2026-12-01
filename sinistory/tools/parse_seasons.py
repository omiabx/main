import json,re,glob,os,sys
out=[]
for s in range(1,18):
    t=json.load(open(f"wikipedia/s{s}.json"))["parse"]["wikitext"]["*"]
    for blk in re.split(r"\{\{#invoke:Episode list|\{\{Episode list", t)[1:]:
        f={}
        for m in re.finditer(r"\n\|\s*(\w+)\s*=\s*(.*)", blk):
            f.setdefault(m.group(1), m.group(2).strip())
        def gd(key):
            d=re.search(r"(?i)Start date\|(\d+)\|(\d+)\|(\d+)", f.get(key,""))
            return f"{d.group(1)}-{int(d.group(2)):02d}-{int(d.group(3)):02d}" if d else ""
        titles=[(k,v) for k,v in sorted(f.items()) if re.fullmatch(r"Title(_\d+)?",k)]
        for k,ti in titles:
            suf=k[5:]; date=gd("OriginalAirDate"+suf) or gd("OriginalAirDate")
            ti=re.sub(r"\[\[(?:[^|\]]*\|)?([^\]]*)\]\]",r"\1",ti); ti=re.sub(r"<[^>]+>|\{\{[^}]*\}\}|'''|''","",ti).strip().strip('"')
            if ti: out.append({"season":s,"ep":f.get("EpisodeNumber2"),"overall":f.get("EpisodeNumber"),"title":ti,"airdate":date})
json.dump(out,open("episodes.json","w"),indent=0)
print(len(out)); print(out[:3]); print(out[-3:])
