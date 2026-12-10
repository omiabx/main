# Synthesize original short SFX (48 kHz stereo WAV). No samples used.
import numpy as np, wave, os
SR=48000; out="/tmp/claude-0/s/673349582849/scratchpad/sfx"; rng=np.random.default_rng(7)
def save(name, x, pan=0.0):
    x = x/ (np.max(np.abs(x))+1e-9) * 0.89
    st = np.stack([x*(1-max(pan,0)), x*(1+min(pan,0))],1)
    with wave.open(f"{out}/{name}.wav","w") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((st*32767).astype(np.int16).tobytes())
def t(d): return np.arange(int(SR*d))/SR
def env(n, a, r, shape=2.0):
    e=np.ones(n); A=int(SR*a); R=int(SR*r)
    if A: e[:A]=np.linspace(0,1,A)
    if R: e[-R:]=np.linspace(1,0,R)**shape
    return e
def onepole_lp(x, fc):  # time-varying cutoff allowed
    fc=np.broadcast_to(fc,x.shape); y=np.zeros_like(x); s=0.0
    a=1-np.exp(-2*np.pi*fc/SR)
    for i in range(len(x)): s+=a[i]*(x[i]-s); y[i]=s
    return y
def bp(x, fc, q=1.0):
    lo=onepole_lp(x, fc*1.4); return lo-onepole_lp(lo, fc/1.4)
# whoosh: noise through a sweeping band, rise then fall
d=0.55; n=int(SR*d); tt=t(d); noise=rng.standard_normal(n)
sweep=300+3500*np.sin(np.pi*tt/d)**2
w=bp(noise, sweep)*np.sin(np.pi*tt/d)**1.5
save("whoosh", w)
# stamp: low body thump + papery slap
d=0.35; tt=t(d); n=len(tt)
body=np.sin(2*np.pi*(95*tt - 60*tt**2))*np.exp(-tt*18)
slap=onepole_lp(rng.standard_normal(n),2500)*np.exp(-tt*60)
click=rng.standard_normal(n)*np.exp(-tt*400)*0.3
save("stamp", body*1.0+slap*0.8+click)
# record scratch: noise-modulated tone with a fast pitch wobble back and forth
d=0.6; tt=t(d); n=len(tt)
ph=np.cumsum(220+900*np.sin(2*np.pi*3.2*tt)**3)/SR
tone=np.sign(np.sin(2*np.pi*ph))*0.4
grit=bp(rng.standard_normal(n), 1800+1200*np.abs(np.sin(2*np.pi*3.2*tt)))
sc=(tone*0.5+grit)*np.abs(np.sin(2*np.pi*3.2*tt))**0.7*env(n,0.005,0.15)
save("record_scratch", sc)
# typewriter key: short metallic click + tiny thunk
def key(seed):
    r=np.random.default_rng(seed); d=0.09; tt=t(d); n=len(tt)
    c=bp(r.standard_normal(n), 3000+r.uniform(-400,400))*np.exp(-tt*120)
    th=np.sin(2*np.pi*180*tt)*np.exp(-tt*70)*0.5
    return c+th
for k in range(4): save(f"type_{k}", key(k))
# pop: quick pitch-dropping sine
d=0.12; tt=t(d); save("pop", np.sin(2*np.pi*(900*tt-2800*tt**2))*np.exp(-tt*40))
# shutter: two clicks with a short noise burst
d=0.22; tt=t(d); n=len(tt); s=np.zeros(n)
for o in (0.0,0.09):
    k=int(o*SR); m=n-k; s[k:]+=bp(rng.standard_normal(m),4000)*np.exp(-np.arange(m)/SR*150)
save("shutter", s)
# hit: punchy low impact
d=0.4; tt=t(d); n=len(tt)
save("hit", np.sin(2*np.pi*(70*tt))*np.exp(-tt*9)+onepole_lp(rng.standard_normal(n),900)*np.exp(-tt*35)*0.7)
# ding: bell partials
d=1.2; tt=t(d)
save("ding", sum(a*np.sin(2*np.pi*f*tt)*np.exp(-tt*k) for f,a,k in ((1320,1,3),(2640,.4,5),(3960,.2,7),(1990,.25,4))))
print(sorted(os.listdir(out)))
