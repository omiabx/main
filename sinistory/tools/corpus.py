import json,re,os,unicodedata
def norm(s): s=unicodedata.normalize("NFKD",s).lower(); return re.sub(r"[^a-z0-9]","",s.replace("&","and"))
eps=json.load(open("episodes.json"))
files={norm(f[:-4]):f for f in os.listdir("transcripts")}
matched=[];missing=[]
for e in eps:
    k=norm(e["title"])
    if k in files: e["file"]=files[k]; matched.append(e)
    else: missing.append(e["title"])
json.dump(matched,open("main_corpus.json","w"),indent=0)
print("matched",len(matched),"missing",len(missing)); print(missing)
