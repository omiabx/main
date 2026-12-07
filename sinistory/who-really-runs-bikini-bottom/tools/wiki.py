import os
CACHE=os.environ.get("SINISTORY_CACHE","cache")
import sys, json, urllib.request, urllib.parse, os, re
API="https://spongebob.fandom.com/api.php"
OUT=CACHE+"/wiki"
def get(params):
    params.update(format="json", formatversion="2")
    req=urllib.request.Request(API+"?"+urllib.parse.urlencode(params), headers={"User-Agent":"Mozilla/5.0 (research script)"})
    return json.load(urllib.request.urlopen(req, timeout=60))
def page(title):
    fn=os.path.join(OUT, re.sub(r'[^A-Za-z0-9_.-]','_',title)+".wiki")
    if os.path.exists(fn): return open(fn).read()
    d=get(dict(action="query", prop="revisions", rvprop="content", rvslots="main", titles=title, redirects=1))
    p=d["query"]["pages"][0]
    if "missing" in p: return None
    t=p["revisions"][0]["slots"]["main"]["content"]
    open(fn,"w").write(t); return t
def search(q, n=50):
    d=get(dict(action="query", list="search", srsearch=q, srlimit=n, srwhat="text"))
    return [(r["title"]) for r in d["query"]["search"]], d["query"].get("searchinfo",{}).get("totalhits")
if __name__=="__main__":
    cmd=sys.argv[1]
    if cmd=="page":
        for t in sys.argv[2:]:
            x=page(t); print("=====",t, "MISSING" if x is None else len(x))
    elif cmd=="search":
        r,n=search(sys.argv[2], int(sys.argv[3]) if len(sys.argv)>3 else 50); print(n); print("\n".join(r))
