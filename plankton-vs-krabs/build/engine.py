"""Edit engine: compiles edit.py into a frame-exact timeline, renders each shot in parallel, mixes the audio.
usage: engine.py plan | still N T OUT | render [workers] | audio | mux OUT"""
import sys,os,re,json,math,subprocess as sp,hashlib,random,functools
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from PIL import Image,ImageDraw,ImageFilter,ImageEnhance
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from style_test import *
import style_test as st
O=S+'out/'; os.makedirs(O+'v',exist_ok=True)
PATH=lambda k:S+('ref/' if k in('crim','runs','pvk','broke','formula') else 'clips/')+k+'.mp4'
I43=lambda x0,y:(x0,y,960,540)
GEO={'enemy':('0a5cfa9c',(162,60,956,538)),'fiasco':('0cdd438d',(162,0,956,538)),'jelly':('826ac08c',(162,60,956,538)),'nend':('b67157a5',(2,90,956,538)),'ocm':('981cadd0',(3,90,956,538)),
'ice':('c6ebefca',(4,92,952,535)),'esc':('bd8ca48c',None),'plan':('4fcd4f16',None),'hill':('d0a4b20b',None),'insp':('3a960b80',None),'movie':('big',None),'goo':('8b70bbbf',None),
'loa':('07a4dd4b',(262,170,712,400)),'whale':('big2',(144,87,290,217)),'mime':('985e6f42',(232,60,760,560)),'crim':('crim',None),'runs':('runs',(40,100,1742,980)),'pvk':('pvk',(40,22,1840,1035)),'broke':('broke',None),'form':('formula',None)}
FRAMED={'whale','mime'}
FILT={'loa':',colorbalance=bs=-.18:bm=-.22:bh=-.25:rs=.05:rm=.12:rh=.12,eq=saturation=1.0:contrast=1.06:gamma=1.05','whale':',unsharp=5:5:0.9,eq=saturation=1.12','mime':',eq=saturation=.9:gamma=1.05,colorbalance=bm=-.06'}
_c={}
def cuts(k):
    n=GEO[k][0]
    if n not in _c: _c[n]=[float(x) for x in open(S+f'cuts/{n}.txt')] if os.path.exists(S+f'cuts/{n}.txt') else []
    return _c[n]
# ---------------- compile
norm=lambda s:re.sub(r"[^a-z0-9 ]","",s.lower().replace('-',' ')).split()
class Take:
    def __init__(s,n):
        s.n=n; s.w=[]
        for a,b,x in json.load(open(S+f'vo/{n}.mp3.json')):
            for t in norm(x): s.w.append((a,b,t))
        s.i=0
    def find(s,p,frm=None,strict=True):
        q=norm(p); i=s.i if frm is None else frm
        for j in range(i,len(s.w)-len(q)+1):
            if all(s.w[j+k][2]==q[k] for k in range(len(q))): return j
        raise SystemExit(f'phrase not found in take {s.n} after "{" ".join(x[2] for x in s.w[i:i+4])}": {p}')
def compile_(parts):
    T=0.; shots=[]; aud=[]; marks=[]; q=lambda t:round(t*FPS)
    for P in parts:
        if P['take'] is None:
            b=P['beats'][0]; shots.append(dict(b,s=T,e=T+b['dur'],ev={k:v for k,v in b.get('ev',{}).items()})); marks.append((T,P['name'])); T+=b['dur']; continue
        tk=Take(P['take']); off=T-tk.w[0][0]+P.get('lead',.15); seg=max(0,tk.w[0][0]-.05); marks.append((T,P['name'])); first=True; L=[]
        for b in P['beats']:
            if b['k']=='ins':
                # cut the narration after the word before the next beat, play the clip, then carry on
                j=b['_n']; a=tk.w[j-1][1] if j else tk.w[0][0]; nx=tk.w[j][0] if j<len(tk.w) else a+.4
                gap=max(0,nx-a); ce=a+min(gap/2,.2); aud.append(('vo',tk.n,seg,ce,seg+off)); t0=ce+off+b.get('pre',.05)
                L.append(dict(b,s=t0)); aud.append(('ins',b['src'],b['a'],b['b'],t0,b.get('g',1.)))
                seg=max(ce,nx-.12); off=t0+(b['b']-b['a'])+b.get('post',.12)-seg
            else:
                j=tk.find(b['at']) if b.get('at') else 0; tk.i=j; s0=tk.w[j][0]-.07+off if not first else T
                ev={}
                for k,v in b.get('ev',{}).items(): ev[k]=(tk.w[tk.find(v)][0]+off-s0) if isinstance(v,str) else v
                ov=[]
                for o in b.get('ov',[]): w=o[1]; ov.append((o[0],(tk.w[tk.find(w)][0]+off-s0-.05) if isinstance(w,str) else w)+tuple(o[2:]))
                L.append(dict(b,s=s0,ev=ev,ov=ov))
            first=False
        end=tk.w[-1][1]; aud.append(('vo',tk.n,seg,end+.25,seg+off)); T=end+off+P.get('tail',.45)
        for x,y in zip(L,L[1:]+[None]): x['e']=y['s'] if y else T
        shots+=L
    for x in shots: x['f0'],x['f1']=q(x['s']),q(x['e'])
    return shots,aud,marks,T
def link(parts):
    """work out which word each insert sits in front of"""
    for P in parts:
        if P['take'] is None: continue
        tk=Take(P['take']); B=P['beats']; pos=0
        for i,b in enumerate(B):
            if b['k']!='ins': pos=tk.find(b['at'],pos) if b.get('at') else 0; continue
            if b.get('before'): b['_n']=tk.find(b['before'],pos)
            else:
                nx=next((c for c in B[i+1:] if c['k']!='ins'),None); b['_n']=tk.find(nx['at'],pos+1) if nx else len(tk.w)
    return parts
# ---------------- footage
def clean(k,a,b,need):
    """keep stray frames of a neighbouring shot out of the first and last third of a second"""
    for c in cuts(k):
        if a<c<a+.3: a=c+.034
    lim=b if b else 1e9
    for c in cuts(k):
        if a+need-.3<c<a+need and c-a>.5: lim=min(lim,c-.03)
    return a,lim
def reader(k,a,b,n,crop=None):
    need=n/FPS; a,lim=clean(k,a,b,need); f,g=GEO[k]; g=crop or g; fr=k in FRAMED
    slow=min(1.9,max(1.,need/max(.2,lim-a))); w,h=(1160,870) if fr else (W,H); src=PATH(f)
    vf=(f'crop={g[2]}:{g[3]}:{g[0]}:{g[1]},' if g else '')+f'setpts=(PTS-STARTPTS)*{slow:.4f},fps={FPS},scale={w}:{h}:flags=lanczos'+FILT.get(k,'')
    dur=min(need/slow,lim-a)+.02
    p=sp.Popen(['ffmpeg','-v','error','-threads','1','-ss',f'{a:.3f}','-t',f'{dur:.3f}','-i',src,'-an','-vf',vf,'-frames:v',str(n),'-f','rawvideo','-pix_fmt','rgb24','-'],stdout=sp.PIPE)
    last=None
    for i in range(n):
        d=p.stdout.read(w*h*3)
        if len(d)==w*h*3: last=Image.frombuffer('RGB',(w,h),d,'raw','RGB',0,1)
        if last is None: raise RuntimeError(f'no frames {k} {a}')
        yield last.copy()
    p.stdout.close(); p.kill(); p.wait()
@functools.lru_cache(None)
def frameplate(cap):
    c=bg('board').copy(); im=Image.new('RGBA',(1220,1000),(250,248,240,255)); x=text(cap,'m',50,INK); im.alpha_composite(x,(610-x.width//2,908)); put(c,shadow(im),W/2,H/2+6); return c.convert('RGB')
@functools.lru_cache(None)
def grab(k,t,w=None,crop=None):
    f,g=GEO[k]; g=crop or g; vf=(f'crop={g[2]}:{g[3]}:{g[0]}:{g[1]},' if g else '')+f'scale={w or W}:-2:flags=lanczos'+FILT.get(k,'')
    d=sp.run(['ffmpeg','-v','error','-ss',str(t),'-i',PATH(f),'-frames:v','1','-vf',vf,'-f','image2pipe','-c:v','png','-'],capture_output=True,check=True).stdout
    import io; return Image.open(io.BytesIO(d)).convert('RGBA')
def overlays(c,ov,t):
    for o in ov:
        k,t0=o[0],o[1]
        if t<t0: continue
        if k=='lab': _,_,s,x,y,sz=o[:6]; pop(c,label(s,sz,o[6] if len(o)>6 else None),x,y,t,t0,-2)
        elif k=='stamp': _,_,s,x,y,sz=o[:6]; slam(c,backed(s,sz,o[6] if len(o)>6 else RED),x,y,t,t0,5)
        elif k=='mark': _,_,s,x,y,sz=o[:6]; put(c,marker(s,sz),x,y,1,3,cl((t-t0)/.2))
        elif k=='circ':
            _,_,x,y,rx,ry=o[:6]; q=eo((t-t0)/.45); ImageDraw.Draw(c).arc((x-rx,y-ry,x+rx,y+ry),-100,-100+385*q,fill=RED,width=15)
@functools.lru_cache(None)
def backed(s,sz,col=RED):
    a=stamp(s,sz,col); im=Image.new('RGBA',a.size); ImageDraw.Draw(im).rounded_rectangle((3,3,a.width-4,a.height-4),14,fill=CREAM+(238,)); im.alpha_composite(a); return shadow(im)
@functools.lru_cache(None)
def marker(s,sz):
    f=font('m',sz); w,h,x,y=tsize(s,f); im=Image.new('RGBA',(w+50,h+50)); ImageDraw.Draw(im).text((25-x,25-y),s,font=f,fill=CREAM+(255,),stroke_width=9,stroke_fill=(15,15,18,255)); return im
# ---------------- render
def frames(x):
    n=x['f1']-x['f0']; ov=x.get('ov') or []; tg=x.get('tag'); k=x['k']
    def deco(im,t):
        if not ov and not tg: return im
        c=im.convert('RGBA')
        if tg: q=tag(tg); put(c,q,52+q.width/2,996)
        overlays(c,ov,t); return c.convert('RGB')
    if k in('c','m','ins'):
        L=x['clips'] if k=='m' else [(x['src'],x['a'],None)]
        if k=='c': L=[(x['src'],x['a'],n/FPS)]
        if k=='ins': L=[(x['src'],x['a'],n/FPS)]
        i=0
        for j,s in enumerate(L):
            m=n-i if j==len(L)-1 else min(n-i,round(s[2]*FPS))
            if m<=0: break
            b=x.get('b') if k!='m' else (s[3] if len(s)>3 else None)
            for im in reader(s[0],s[1],b,m,x.get('crop')):
                if s[0] in FRAMED: p=frameplate(x.get('cap','ONE COARSE MEAL · 2010')).copy(); p.paste(im.resize((1160,870)),(W//2-580,H//2+6-470)); im=p
                yield deco(im,i/FPS); i+=1
    elif k=='s':
        im=grab(x['src'],x['a'],None,x.get('crop')).convert('RGB').resize((W,H))
        if x.get('bw'): im=ImageEnhance.Color(im).enhance(0); im=ImageEnhance.Brightness(im).enhance(.75)
        zx,zy=x.get('zc',(.5,.5)); z1=x.get('z',.06)
        for i in range(n):
            z=1+z1*i/max(1,n-1); w,h=W/z,H/z; l,u=(W-w)*zx,(H-h)*zy; yield deco(im.transform((W,H),Image.EXTENT,(l,u,l+w,u+h),Image.BILINEAR),i/FPS)
    else:
        import gfx; fn=getattr(gfx,x['fn']); ev=x['ev']
        for i in range(n):
            t=i/FPS; c=fn(t,ev,n/FPS,**x.get('kw',{})); overlays(c,ov,t)
            z=1+.03*i/n+(.05*(1-t/.12) if t<.12 else 0); w,h=W/z,H/z; c=c.convert('RGB').transform((W,H),Image.EXTENT,((W-w)/2,(H-h)/2,(W+w)/2,(H+h)/2),Image.BICUBIC)
            yield c.convert('RGB')
def key(x):
    src=''.join(open(os.path.dirname(os.path.abspath(__file__))+'/'+f).read() for f in(['gfx.py'] if x['k']=='g' else []))
    return hashlib.md5((json.dumps({k:v for k,v in x.items() if k not in('s','e','f0','f1','_n')},default=str,sort_keys=True)+str(x['f1']-x['f0'])+src+VER+(repr([(GEO[k],FILT.get(k)) for k in ('runs','whale') if repr(k) in repr((x.get('src'),x.get('clips')))]) if x['k']!='g' and any(repr(k) in repr((x.get('src'),x.get('clips'))) for k in ('runs','whale')) else '')+('push' if x['k']=='g' else '')).encode()).hexdigest()[:14]
VER='4'
def render1(a):
    i,x=a; out=O+'v/'+key(x)+'.mp4'
    if os.path.exists(out): return i,out,0
    p=sp.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-vf','scale=out_color_matrix=bt709:out_range=tv','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-c:v','libx264','-preset','veryfast','-crf','18','-pix_fmt','yuv420p','-threads','1','-x264-params','keyint=60','-video_track_timescale','15360',out+'.t.mp4'],stdin=sp.PIPE)
    n=0
    for im in frames(x): p.stdin.write(im.tobytes()); n+=1
    p.stdin.close(); p.wait()
    if n!=x['f1']-x['f0']: raise RuntimeError(f'shot {i} wrote {n} of {x["f1"]-x["f0"]}')
    os.rename(out+'.t.mp4',out); return i,out,n
# ---------------- audio
def mix(shots,aud,T,out):
    m=np.zeros(int(R*(T+1)))
    def add(y,t,g):
        i=int(round(t*R)); y=y[:len(m)-i]; m[i:i+len(y)]+=y*g
    def fade(y,n=360): y=y.copy(); n=min(n,len(y)//2); y[:n]*=np.linspace(0,1,n); y[-n:]*=np.linspace(1,0,n); return y
    vo={}; rms=lambda y:np.sqrt(np.mean(y[np.abs(y)>.02]**2)) if (np.abs(y)>.02).any() else 1
    for a in aud:
        if a[0]=='vo' and a[1] not in vo: v=load(S+f'vo/{a[1]}.mp3'); vo[a[1]]=v*(.12/rms(v))
    for a in aud:
        if a[0]=='vo': _,n,s,e,t=a; add(fade(vo[n][int(s*R):int(e*R)]),t,1)
        else:
            _,k,s,e,t,g=a; y=load(PATH(GEO[k][0]),s,e-s); add(fade(y,900),t,.115/rms(y)*g)
    E=[]
    for x in shots:
        s=x['f0']/FPS
        for o in x.get('ov') or []: E.append(({'lab':'pop','stamp':'stamp','circ':'scrib','mark':'scrib'}[o[0]],s+o[1],{'lab':.26,'stamp':.45,'circ':.16,'mark':.1}[o[0]]))
        if x['k']=='g':
            import gfx; E.append(('whoosh',max(0,s-.1),.16)); E+=[(k,s+t,g) for k,t,g in gfx.sounds(x['fn'],x['ev'],(x['f1']-x['f0'])/FPS,x.get('kw',{})) if 0<=t<x['f1']/FPS-s]
    pk=.12*4.2
    for i,(k,t,g) in enumerate(E): add(sfx(k,i),t,g*pk*1.35)
    m=m[:int(R*T)]; m*=.8/np.abs(m).max(); raw=O+'mix.f32'; m.astype(np.float32).tofile(raw)
    I=['-f','f32le','-ar',str(R),'-ac','1','-i',raw]; ch='acompressor=threshold=-20dB:ratio=2.5:attack=8:release=120'; g=6.
    for r in range(4):
        sp.run(['ffmpeg','-v','error','-y']+I+['-af',f'{ch},volume={g:.2f}dB,aresample=192000,alimiter=limit=0.82:level=0:attack=2:release=60,aresample=48000','-ac','2',out],check=True)
        e=sp.run(['ffmpeg','-hide_banner','-i',out,'-af','ebur128=peak=true','-f','null','-'],capture_output=True,text=True).stderr; i=float(re.findall(r'I:\s+(-[\d.]+) LUFS',e)[-1]); print('loudness',i,re.findall(r'Peak:\s+(-?[\d.]+)',e)[-1])
        if abs(i+14)<.15: break
        g+=-14-i
def build():
    import edit; return compile_(link(edit.PARTS))
if __name__=='__main__':
    shots,aud,marks,T=build(); cmd=sys.argv[1]
    if cmd=='plan':
        for i,x in enumerate(shots): print(i,f"{x['s']:.2f}",f"{x['e']-x['s']:.2f}",x['k'],x.get('fn') or x.get('src') or [c[0]+f'@{c[1]}' for c in x['clips']],x.get('a',''),{k:round(v,2) for k,v in x.get('ev',{}).items()} or '',[(o[0],round(o[1],2),o[2]) for o in x.get('ov') or []] or '')
        print('total',T,[(round(a,1),n) for a,n in marks])
        for i,x in enumerate(shots):
            d=x['e']-x['s']
            if d<.5: print('SHORT',i,d)
            for k,v in x.get('ev',{}).items():
                if not -.1<=v<=d: print('EVENT OUT',i,k,v,d)
            for o in x.get('ov') or []:
                if not 0<=o[1]<=d-.3: print('OVERLAY LATE',i,o,d)
    elif cmd=='render':
        with ProcessPoolExecutor(int(sys.argv[2]) if len(sys.argv)>2 else 4) as ex: r=list(ex.map(render1,sorted(enumerate(shots),key=lambda a:a[1]['f0']-a[1]['f1'])))
        r.sort(); open(O+'list.txt','w').write(''.join(f"file '{o}'\n" for _,o,_ in r)); print('shots',len(r),'new',sum(1 for x in r if x[2]),'frames',shots[-1]['f1'])
    elif cmd=='audio': mix(shots,aud,shots[-1]['f1']/FPS,O+'mix.wav')
    elif cmd=='mux': sp.run(['ffmpeg','-v','error','-y','-f','concat','-safe','0','-i',O+'list.txt','-i',O+'mix.wav','-map','0:v','-map','1:a','-c:v','copy','-c:a','aac','-b:a','256k','-movflags','+faststart',sys.argv[2]],check=True)
    elif cmd=='marks':
        for a,n in marks: print(f'{int(a//60)}:{int(a%60):02d} {n}')
