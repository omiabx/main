import json, urllib.request, urllib.parse, os, sys, time
API="https://spongebob.fandom.com/api.php"
OUT=sys.argv[1]
def get(params):
    params["format"]="json"
    req=urllib.request.Request(API+"?"+urllib.parse.urlencode(params),headers={"User-Agent":"Mozilla/5.0 research-script"})
    for i in range(4):
        try: return json.load(urllib.request.urlopen(req,timeout=60))
        except Exception as e: time.sleep(2*(i+1)); err=e
    raise err
titles=[]; cont={}
while True:
    r=get({"action":"query","list":"categorymembers","cmtitle":"Category:Transcripts","cmlimit":"500",**cont})
    titles+= [m["title"] for m in r["query"]["categorymembers"] if m["title"].endswith("/transcript")]
    if "continue" in r: cont={"cmcontinue":r["continue"]["cmcontinue"]}
    else: break
print(len(titles),"transcripts")
for i in range(0,len(titles),50):
    batch=titles[i:i+50]
    r=get({"action":"query","prop":"revisions","rvprop":"content|ids","rvslots":"main","titles":"|".join(batch)})
    for p in r["query"]["pages"].values():
        if "revisions" not in p: continue
        txt=p["revisions"][0]["slots"]["main"]["*"]
        fn=p["title"].replace("/transcript","").replace("/","_")
        open(os.path.join(OUT,fn+".txt"),"w").write(txt)
print(len(os.listdir(OUT)),"saved")
