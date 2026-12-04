import json, sys, os
sys.path.insert(0, os.path.dirname(__file__))
import demusic as D
SP = "/tmp/claude-0/-home-user-main/9d9d4dfc-7ed3-5ae1-ac8f-d46b619b47da/scratchpad/"
C = json.load(open(SP + "clips.json"))
rep = {}
for k, c in C.items():
    x = D.load(SP + c["src"], c["tin"], c["tout"] - c["tin"] + 0.3)
    st = D.separate(x); v = st["vocals"]
    st2 = D.separate(v); v2 = st2["vocals"]; r2 = sum(st2[n] for n in st2 if n != "vocals")
    rest = sum(st[n] for n in st if n != "vocals")
    rep[k] = dict(orig=round(D.db(x), 1), removed=round(D.db(rest), 1), speech=round(D.db(v2), 1), residual=round(D.db(r2), 1))
    D.save(SP + f"clipaudio/{k}.wav", v2)
    print(k, rep[k], flush=True)
json.dump(rep, open(SP + "clipaudio/report.json", "w"), indent=1)
