# Parallel ranged downloader for archive.org files: pdl.py <listfile> <outdir>
# listfile lines: <url>\t<outname>
import sys,os,urllib.request,threading,queue,time
N=12; CH=16*1024*1024
def size(url):
    for i in range(5):
        try:
            r=urllib.request.urlopen(urllib.request.Request(url,method="HEAD"),timeout=60); return int(r.headers["Content-Length"]), r.geturl()
        except Exception as e: time.sleep(3*(i+1)); err=e
    raise err
def fetch(url,out):
    total,final=size(url)
    if os.path.exists(out) and os.path.getsize(out)==total: print("have",out,flush=True); return
    tmp=out+".part"; open(tmp,"ab").close(); os.truncate(tmp,total)
    q=queue.Queue()
    for s in range(0,total,CH): q.put((s,min(total,s+CH)-1))
    done=[0]; lock=threading.Lock(); t0=time.time()
    def work():
        while True:
            try: s,e=q.get_nowait()
            except queue.Empty: return
            for i in range(8):
                try:
                    req=urllib.request.Request(final,headers={"Range":f"bytes={s}-{e}"})
                    data=urllib.request.urlopen(req,timeout=120).read()
                    if len(data)!=e-s+1: raise IOError("short")
                    with open(tmp,"r+b") as f: f.seek(s); f.write(data)
                    with lock: done[0]+=len(data)
                    break
                except Exception as ex:
                    time.sleep(2*(i+1))
            else: print("FAILED chunk",s,flush=True)
    ts=[threading.Thread(target=work) for _ in range(N)]
    [t.start() for t in ts]; [t.join() for t in ts]
    os.rename(tmp,out); print(f"done {out} {total/1e6:.0f}MB {total/1e6/(time.time()-t0):.1f}MB/s",flush=True)
os.makedirs(sys.argv[2],exist_ok=True)
for line in open(sys.argv[1]):
    if not line.strip(): continue
    u,n=line.rstrip("\n").split("\t"); fetch(u,os.path.join(sys.argv[2],n))
print("ALL DONE",flush=True)
