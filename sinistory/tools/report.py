# report.py -> verify/report.md
import json,os,re
V="/home/user/main/sinistory/criminals/verify/"; R="/home/user/main/sinistory/criminals/research/"
res=json.load(open(V+"results.json")); vis=json.load(open(V+"visuals.json")) if os.path.exists(V+"visuals.json") else {}
chk=json.load(open(V+"manual_checks.json")) if os.path.exists(V+"manual_checks.json") else {}
eps={e["title"]:e for e in json.load(open(R+"main_corpus.json"))}
script=open("/home/user/main/sinistory/criminals/02_script.md").read()
used=set(re.findall(r"\[CLIP (\w+)\]",script))
def hms(t): t=float(t); return f"{int(t//3600)}:{int(t%3600//60):02d}:{t%60:05.2f}"
L=["# Verification report","","Legend: **EXACT** = audio matches the script line word for word. **CLOSE** = only differences listed. **CHECK** = needs a human listen. Speaker/context column = my frame check.",""]
order=[l.split("\t")[0] for l in open(V+"quotes.tsv")]
L+=["## Quotes used in the script",""]
for part,ids in (("used",[i for i in order if i in used]),("spare",[i for i in order if i not in used])):
    if part=="spare": L+=["","## Spare / supporting quotes (not in script)",""]
    L+=["| ID | Episode (air date) | Speaker | Status | Heard in audio | Diff vs script | Source @ time | Speaker/context check |","|---|---|---|---|---|---|---|---|"]
    for i in ids:
        r=res.get(i,{}); e=eps.get(r.get("ep",""),{})
        if r.get("status") in (None,"NO_EPISODE"):
            L.append(f"| {i} | {r.get('ep','?')} | | ⏳ not yet located | | | | |"); continue
        c=chk.get(i,"⏳ pending")
        L.append(f"| {i} | {r['ep']} ({e.get('airdate','')}) | {r['speaker']} | {r['status']} | {r['heard']} | {'; '.join(r['diff']) or '—'} | {os.path.basename(r['disc'])} @ {hms(r['disc_start'])}–{hms(r['disc_end'])} | {c} |")
L+=["","## Visual / plot claims in narration","","| ID | Episode | Claim | Frames | Check |","|---|---|---|---|---|"]
for l in open(V+"visuals.tsv"):
    vid,ep,anc,a,b,desc=l.rstrip("\n").split("\t"); v=vis.get(vid,{})
    L.append(f"| {vid} | {ep} | {desc} | {'frames/'+vid+'.jpg' if v.get('found') else '⏳'} | {chk.get(vid,'⏳ pending')} |")
open(V+"report.md","w").write("\n".join(L)+"\n"); print("report rows:",len(L))
