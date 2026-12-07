import sys,json,subprocess,numpy as np
U='/root/.claude/uploads/a0dd6a42-bedd-5892-99a8-469b031b8297/'
import glob
def load(p):
    return np.frombuffer(subprocess.run(["ffmpeg","-v","error","-i",p,"-ac","1","-ar","32000","-f","f32le","-"],capture_output=True).stdout,np.float32)
def sib_runs(a,sr,t0,t1,hop=0.005):
    seg=a[int(t0*sr):int(t1*sr)]; n=int(0.02*sr); h=int(hop*sr)
    out=[]
    for i in range(0,len(seg)-n,h):
        f=np.abs(np.fft.rfft(seg[i:i+n]*np.hanning(n)))**2
        fr=np.fft.rfftfreq(n,1/sr)
        hi=f[fr>4000].sum(); lo=f[(fr>100)&(fr<3000)].sum(); tot=f.sum()+1e-12
        out.append((t0+i/sr, 10*np.log10(tot+1e-12), hi/(lo+1e-12)))
    return out
def runs(o,thr=1.5,minE=None):
    E=max(x[1] for x in o)
    r=[];cur=None
    for t,e,ratio in o:
        s = ratio>thr and e>E-35
        if s and cur is None: cur=t
        if not s and cur is not None: r.append((round(cur,3),round(t-cur,3))); cur=None
    return r
for f in sorted(glob.glob(U+'*.mp3')):
    k=f.split('/')[-1][:8]; w=json.load(open(f'vo/{k}.json')); a=load(f)
    i=[j for j,x in enumerate(w) if 'Trade' in x['w']][-1]
    t0=w[i-1]['s']; t1=w[i+1]['e']
    print(k,'CTA X..server window',t0,t1,'sibilant runs (start,dur):',runs(sib_runs(a,32000,t0,t1)))
    # reference: word-initial s in 'sell'/'stock'/'short'/'SpaceX'
    for j,x in enumerate(w):
        if x['w'].lower().strip('.,') in ('sell','short','sold','stock','split','same','sells','slices','stop'):
            print('   ref',x['w'],runs(sib_runs(a,32000,x['s']-0.05,x['s']+0.25)));break
