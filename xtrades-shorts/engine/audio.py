# Synthesised SFX (energy kept in 150 Hz - 5 kHz), mixed ~9 LU under the voice, master about -15 LUFS.
import sys,json,subprocess,re,numpy as np,soundfile as sf
from scipy.signal import butter,sosfilt,sosfiltfilt
SR=48000; R=np.random.default_rng(3)
t_=lambda d:np.arange(int(SR*d))/SR
bp=lambda x,a,b,o=2:sosfilt(butter(o,[a,b],'band',fs=SR,output='sos'),x)
nz=lambda d:R.standard_normal(int(SR*d))
env=lambda t,a,d:np.minimum(t/a,1)*np.exp(-np.maximum(t-a,0)/d)
def sweep(f0,f1,t,k): f=f1+(f0-f1)*np.exp(-t/k); return np.sin(2*np.pi*np.cumsum(f)/SR)
def tone(fs,t): return sum(a*np.sin(2*np.pi*f*t) for f,a in fs)
def make(k):
    if k=='thump': t=t_(.22); return .9*sweep(420,170,t,.03)*env(t,.002,.06)+.5*bp(nz(.22),300,1800)*env(t,.001,.03)
    if k=='thud': t=t_(.3); return sweep(330,160,t,.04)*env(t,.002,.09)+.35*bp(nz(.3),200,900)*env(t,.001,.05)
    if k=='impact': t=t_(.5); return 1.0*sweep(700,180,t,.035)*env(t,.001,.12)+.8*bp(nz(.5),500,4200)*env(t,.001,.05)+.25*tone([(392,1),(587,.6),(784,.4)],t)*env(t,.002,.16)
    if k=='tick': t=t_(.05); return .55*tone([(2300,1),(3400,.5)],t)*env(t,.0005,.008)+.3*bp(nz(.05),1500,5000)*env(t,.0005,.005)
    if k=='type': t=t_(.05); f=R.uniform(1500,2100); return .4*np.sin(2*np.pi*f*t)*env(t,.0005,.006)+.4*bp(nz(.05),900,4500)*env(t,.0005,.007)
    if k=='pop': t=t_(.12); return .8*np.sin(2*np.pi*np.cumsum(480+700*np.minimum(t/.05,1))/SR)*env(t,.002,.03)
    if k=='click': t=t_(.12); a=bp(nz(.12),1200,4800); return .8*a*env(t,.0005,.008)+.8*np.roll(a,int(.045*SR))*env(np.maximum(t-.045,0),.0005,.012)*(t>.045)+.4*np.sin(2*np.pi*620*t)*env(t,.001,.02)
    if k=='whoosh':
        n=nz(.38);t=t_(.38);o=np.zeros_like(t);w=np.sin(np.pi*np.minimum(t/.38,1))**2
        for i,(a,b) in enumerate([(300,900),(700,1900),(1500,3800)]): c=.1+i*.09; o+=bp(n,a,b)*np.exp(-((t-c)/.08)**2)
        return .9*o*(.3+w)
    if k=='coin': t=t_(.3); return .4*tone([(1568,1)],t)*env(t,.001,.04)+.5*tone([(2093,1),(4186,.25)],np.maximum(t-.06,0))*env(np.maximum(t-.06,0),.001,.09)*(t>.06)
    if k=='ding': t=t_(.6); return .5*tone([(1318,1),(2637,.4),(3950,.15)],t)*env(t,.001,.16)
    if k=='ring': t=t_(.5); return .45*tone([(1150,1),(1440,.8)],t)*(np.sin(2*np.pi*22*t)>-.2)*env(t,.004,.3)
    if k=='buzz': t=t_(.32); s=np.sign(np.sin(2*np.pi*190*t))+.7*np.sign(np.sin(2*np.pi*143*t)); return .35*bp(s,180,2200)*np.minimum(t/.005,1)*np.clip((.32-t)/.04,0,1)
    if k=='puff': t=t_(.2); return .6*bp(nz(.2),700,3200)*env(t,.02,.05)
    if k=='step': t=t_(.1); return .6*bp(nz(.1),250,1400)*env(t,.001,.022)+.4*np.sin(2*np.pi*240*t)*env(t,.001,.03)
    if k=='crumple': t=t_(.4); g=(R.random(len(t))>.995)*R.uniform(.4,1,len(t)); return 5*bp(np.convolve(g,np.exp(-np.arange(300)/60))[:len(t)]*nz(.4),900,4800)*.12*np.clip((.4-t)/.1,0,1)
    raise KeyError(k)
def lufs(x):
    sf.write('/tmp/_l.wav' if len(sys.argv)<4 else sys.argv[3]+'.tmp.wav',np.stack([x,x],1),SR); p='/tmp/_l.wav' if len(sys.argv)<4 else sys.argv[3]+'.tmp.wav'
    e=subprocess.run(['ffmpeg','-hide_banner','-nostats','-i',p,'-af','ebur128=peak=true:framelog=quiet','-f','null','-'],capture_output=True,text=True).stderr
    return float(re.findall(r'I:\s+(-?[\d.]+) LUFS',e)[-1]),float(re.findall(r'Peak:\s+(-?[\d.]+) dBFS',e)[-1])
n=int(sys.argv[1]); out=sys.argv[2]
info=json.loads(subprocess.run(['node','-e',f"const v=require('./timeline')({n});console.log(JSON.stringify({{sfx:v.sfx,frames:v.frames,main:v.main,lead:v.LEAD}}))"],capture_output=True,text=True).stdout)
N=int(info['frames']/30*SR); vo=np.zeros(N); v,_=sf.read(f'vo/t{n}.wav'); a=int(info['lead']*SR); v=v[:N-a]; vo[a:a+len(v)]=v
fx=np.zeros(N); cache={}
for e in info['sfx']:
    s=make(e['type']) if e['type'] in('type','whoosh') else cache.setdefault(e['type'],make(e['type'])); i=int(e['t']*SR); s=s[:max(0,N-i)]; fx[i:i+len(s)]+=s*e['g']
fx=sosfiltfilt(butter(2,[150,5500],'band',fs=SR,output='sos'),fx); fx=np.tanh(fx*1.1)/1.1
lv,_=lufs(vo); vo*=10**((-15.6-lv)/20); lf,_=lufs(fx); fx*=10**((-15.6-9-lf)/20)
mix=vo+fx; m=None
g=10**((-15.0-lufs(mix)[0])/20)
for _ in range(8):   # look-ahead limiter to -3.6 dBFS, then re-check loudness
    y=mix*g; th=10**(-3.7/20); pk=np.abs(y); w=int(.003*SR); from_=np.lib.stride_tricks.sliding_window_view(np.pad(pk,(w,w)),2*w+1).max(1); gr=np.minimum(1,th/np.maximum(from_,1e-9)); k=np.hanning(2*w+1);k/=k.sum(); gr=np.convolve(np.pad(gr,w,mode='edge'),k,'valid'); y=y*np.minimum(gr,1); I,P=lufs(y)
    if abs(I+15)<.12: break
    g*=10**((-15-I)/20)
sf.write(out,np.stack([y,y],1),SR,subtype='PCM_24')
S=np.abs(np.fft.rfft(fx))**2; f=np.fft.rfftfreq(len(fx),1/SR); band=S[(f>=150)&(f<=5000)].sum()/S.sum()
print(f'v{n} master {I} LUFS peak {P} | voice-sfx gap {lufs(vo)[0]-lufs(fx)[0]:.1f} LU | sfx energy 150-5k {band:.1%} | {len(info["sfx"])} hits')
