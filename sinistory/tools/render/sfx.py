# Synthesized original SFX (48 kHz mono WAV). No samples or libraries of recorded sound.
import numpy as np, wave, os
SR=48000; OUT="/home/user/main/sinistory/assets/sfx/"; rng=np.random.default_rng(7)
def save(name,x,peak=0.9):
    x=x/ (np.max(np.abs(x))+1e-9)*peak
    with wave.open(OUT+name+".wav","wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((x*32767).astype(np.int16).tobytes())
def t(d): return np.arange(int(SR*d))/SR
def env(n,a=0.002,d=0.1):
    tt=np.arange(n)/SR; return np.minimum(tt/a,1)*np.exp(-tt/d)
def lp(x,a):  # one-pole lowpass
    y=np.zeros_like(x); s=0
    for i,v in enumerate(x): s+=a*(v-s); y[i]=s
    return y
def bp(x,f,q=8):
    from scipy.signal import iirpeak,lfilter
    b,a=iirpeak(f/(SR/2),q); return lfilter(b,a,x)
# whoosh: noise through a sweeping band, swelling and fading
n=int(SR*0.55); noise=rng.standard_normal(n); out=np.zeros(n)
from scipy.signal import butter,sosfilt
for i,(f0) in enumerate(np.linspace(300,2400,12)):
    seg=slice(i*n//12,(i+1)*n//12)
sweep=np.zeros(n); blocks=40
for b in range(blocks):
    s=slice(b*n//blocks,(b+1)*n//blocks); f=300+2200*np.sin(np.pi*b/blocks)
    sos=butter(2,[max(80,f*0.6)/(SR/2),min(f*1.6,SR/2-100)/(SR/2)],btype="band",output="sos")
    sweep[s]=sosfilt(sos,noise[s])
shape=np.sin(np.pi*np.linspace(0,1,n))**1.6
save("whoosh",sweep*shape,0.7)
# pop: short pitched blip with fast drop
x=t(0.09); f=900*np.exp(-x*40)+250; save("pop",np.sin(2*np.pi*np.cumsum(f)/SR)*env(len(x),0.001,0.025),0.8)
# pin: small woody tick + body
x=t(0.12); save("pin",(bp(rng.standard_normal(len(x)),2500,6)*env(len(x),0.0005,0.01)+0.6*np.sin(2*np.pi*180*x)*env(len(x),0.001,0.04)),0.8)
# stamp: low thump + paper slap
x=t(0.35); thump=np.sin(2*np.pi*(70+60*np.exp(-x*30))*x)*env(len(x),0.001,0.09)
slap=lp(rng.standard_normal(len(x)),0.35)*env(len(x),0.0005,0.02)
save("stamp",thump+0.8*slap,0.95)
# typewriter key + carriage tick
x=t(0.07); key=bp(rng.standard_normal(len(x)),3200,4)*env(len(x),0.0003,0.008)+0.5*bp(rng.standard_normal(len(x)),900,3)*env(len(x),0.0005,0.02)
save("type_key",key,0.8)
x=t(0.6); bell=sum(np.sin(2*np.pi*f*x)*np.exp(-x*k) for f,k in ((2093,6),(4186,9),(3136,8)))
save("type_bell",bell*np.minimum(x/0.002,1),0.6)
# ding: soft bell
x=t(1.2); save("ding",sum(a*np.sin(2*np.pi*f*x)*np.exp(-x*k) for a,f,k in ((1,1318,3.5),(0.5,2637,5),(0.25,3951,7)))*np.minimum(x/0.003,1),0.6)
# hit: low boom
x=t(0.9); save("hit",(np.sin(2*np.pi*(45+80*np.exp(-x*12))*x)*np.exp(-x*4.5)+0.3*lp(rng.standard_normal(len(x)),0.05)*np.exp(-x*20)),0.95)
# cuff click: two metallic clicks
x=t(0.28); click=np.zeros(len(x))
for st in (0.0,0.11):
    i=int(st*SR); m=len(x)-i; xx=np.arange(m)/SR
    click[i:]+= (bp(rng.standard_normal(m),4200,10)+0.6*np.sin(2*np.pi*2600*xx))*env(m,0.0002,0.012)
save("cuff",click,0.8)
# record scratch: pitch-bent filtered noise wobble
x=t(0.5); f=600+500*np.sin(2*np.pi*7*x)*np.exp(-x*2); car=np.sin(2*np.pi*np.cumsum(f)/SR)
save("scratch",car*bp(rng.standard_normal(len(x)),1500,1.5)*np.exp(-x*3)+0.4*car*np.exp(-x*6),0.75)
# shutter: two fast clicks + tiny whir
x=t(0.18); sh=np.zeros(len(x))
for st in (0.0,0.07):
    i=int(st*SR); m=len(x)-i; sh[i:]+=bp(rng.standard_normal(m),5000,5)*env(m,0.0002,0.006)
save("shutter",sh,0.8)
print(sorted(os.listdir(OUT)))
