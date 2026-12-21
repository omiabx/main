"""Style test of the opening (55s, v4 voice). usage: style_test.py frames A B OUT | audio OUT | still T OUT"""
import sys,math,random,subprocess,functools
import numpy as np
from PIL import Image,ImageDraw,ImageFont,ImageFilter
S='/tmp/claude-0/s/680315555790/scratchpad/'
W,H,FPS=1920,1080,30; DUR=55.0
F={'a':'Anton-Regular','m':'PermanentMarker-Regular','t':'SpecialElite-Regular'}
@functools.lru_cache(None)
def font(k,s): return ImageFont.truetype(S+'fonts/'+F[k]+'.ttf',s)
CREAM=(245,240,226);INK=(24,24,28);RED=(222,38,46);GREEN=(38,140,84);NAVY=(14,20,38)
rng=np.random.default_rng(3)
def grad(c0,c1):
    y,x=np.mgrid[0:H,0:W]; d=np.clip(np.hypot((x-W/2)/(W*.62),(y-H/2)/(H*.72)),0,1)[...,None]
    a=np.array(c0)*(1-d)+np.array(c1)*d+rng.normal(0,1.6,(H,W,1)); return Image.fromarray(np.clip(a,0,255).astype('uint8')).convert('RGBA')
@functools.lru_cache(None)
def bg(k): return {'board':lambda:grad((27,36,64),(7,10,20)),'cream':lambda:grad((247,242,229),(214,205,184))}[k]()
def tsize(t,f): b=f.getbbox(t); return b[2]-b[0],b[3]-b[1],b[0],b[1]
def shadow(im,o=14,bl=16,al=130):
    p=48; c=Image.new('RGBA',(im.width+2*p,im.height+2*p)); a=im.getchannel('A').point(lambda v:v*al//255)
    c.paste((0,0,0,255),(p+o//2,p+o),a); c=c.filter(ImageFilter.GaussianBlur(bl)); c.alpha_composite(im,(p,p)); return c
def text(t,k,s,col):
    f=font(k,s); w,h,x,y=tsize(t,f); im=Image.new('RGBA',(w+12,h+12)); ImageDraw.Draw(im).text((6-x,6-y),t,font=f,fill=col); return im
@functools.lru_cache(None)
def label(t,s=96,strip=None,px=44,py=28):
    x=text(t,'a',s,INK); im=Image.new('RGBA',(x.width+2*px,x.height+2*py),CREAM+(255,)); 
    if strip: ImageDraw.Draw(im).rectangle((0,0,im.width,13),fill=strip)
    im.alpha_composite(x,(px,py)); return shadow(im)
@functools.lru_cache(None)
def tag(t):
    x=text(t,'t',30,CREAM); im=Image.new('RGBA',(x.width+44,56),(10,10,12,235)); im.alpha_composite(x,(22,28-x.height//2)); return im
@functools.lru_cache(None)
def stamp(t,s=92,col=RED):
    x=text(t,'a',s,col+(255,)); im=Image.new('RGBA',(x.width+70,x.height+56)); d=ImageDraw.Draw(im)
    d.rounded_rectangle((5,5,im.width-6,im.height-6),14,outline=col+(255,),width=10); im.alpha_composite(x,(35,28))
    r=np.random.default_rng(len(t)); n=Image.fromarray((r.random((im.height//3+1,im.width//3+1))*255).astype('uint8')).resize(im.size,Image.BILINEAR)
    a=np.array(im); a[...,3]=(a[...,3]*np.clip((np.array(n)-40)/70.,.12,.95)).astype('uint8'); return Image.fromarray(a)
@functools.lru_cache(None)
def folder(name,col):
    im=Image.new('RGBA',(620,760)); d=ImageDraw.Draw(im); dk=tuple(int(c*.78) for c in col)
    d.rounded_rectangle((30,0,300,90),18,fill=dk); d.rounded_rectangle((0,44,619,759),18,fill=col)
    d.rectangle((26,80,594,734),outline=dk,width=4); d.rectangle((80,150,540,300),fill=CREAM)
    x=text(name,'a',84,INK); im.alpha_composite(x,(310-x.width//2,225-x.height//2))
    x=text('CASE FILE','t',40,CREAM); im.alpha_composite(x,(310-x.width//2,350)); return shadow(im)
@functools.lru_cache(None)
def chart():  # polaroid of a police height chart with nobody visible in it
    im=Image.new('RGBA',(620,720),(250,248,240,255)); d=ImageDraw.Draw(im); d.rectangle((34,34,586,590),fill=(196,204,208))
    for i in range(8):
        y=74+i*64; d.rectangle((34,y,586,y+5),fill=(120,130,138)); d.text((46,y-44),str(8-i),font=font('a',34),fill=(90,98,106))
    d.rectangle((34,540,586,590),fill=(150,158,164)); x=text('INMATE NO. 1','m',46,INK); im.alpha_composite(x,(310-x.width//2,632))
    d.ellipse((300,8,324,32),fill=RED); return shadow(im)
@functools.lru_cache(None)
def arrow():
    im=Image.new('RGBA',(330,220)); d=ImageDraw.Draw(im); p=[(300-250*t,20+150*t**.6+18*math.sin(5*t)) for t in np.linspace(0,1,40)]
    d.line(p,fill=RED,width=12,joint='curve'); x,y=p[-1]; d.line((x+58,y-28,x,y,x+50,y+44),fill=RED,width=12,joint='curve'); return im
@functools.lru_cache(None)
def sheet(head,w=1000,h=620):
    im=Image.new('RGBA',(w,h),CREAM+(255,)); d=ImageDraw.Draw(im); x=text(head,'a',62,INK); im.alpha_composite(x,(60,48)); d.rectangle((60,140,w-60,146),fill=INK)
    for y in range(230,h-40,84): d.line((60,y,w-60,y),fill=(190,184,168),width=2)
    return shadow(im)
@functools.lru_cache(None)
def shovel():
    im=Image.new('RGBA',(130,520)); d=ImageDraw.Draw(im); d.rounded_rectangle((55,40,75,360),8,fill=(150,106,62)); d.rounded_rectangle((25,10,105,44),14,outline=(150,106,62),width=14)
    d.polygon([(20,350),(110,350),(112,450),(65,515),(18,450)],fill=(150,158,170)); d.line((65,360,65,480),fill=(110,118,130),width=6); return shadow(im,8,8)
@functools.lru_cache(None)
def exhibit():
    im=Image.new('RGBA',(620,760),(250,248,240,255)); d=ImageDraw.Draw(im); d.rectangle((34,34,586,630),fill=(206,200,186)); put(im,shovel(),310,335,1.0,-38,cw=620,ch=760)
    x=text('EXHIBIT A','m',56,INK); im.alpha_composite(x,(310-x.width//2,664)); d.ellipse((298,8,322,32),fill=RED); return shadow(im)
@functools.lru_cache(None)
def bars():
    im=Image.new('RGBA',(760,900)); d=ImageDraw.Draw(im)
    for x in range(20,760,102):
        d.rectangle((x,0,x+26,899),fill=(70,76,88)); d.rectangle((x+5,0,x+11,899),fill=(130,138,152))
    for y in (60,800): d.rectangle((0,y,759,y+34),fill=(58,64,76))
    return shadow(im)
@functools.lru_cache(None)
def score(n): 
    im=Image.new('RGBA',(300,210),(10,12,20,255)); ImageDraw.Draw(im).rectangle((0,0,299,209),outline=(80,88,110),width=6); x=text(n,'a',130,CREAM); im.alpha_composite(x,(150-x.width//2,105-x.height//2)); return shadow(im)
def cl(v): return max(0.,min(1.,v))
def eo(v): v=cl(v); return 1-(1-v)**3
def back(v): v=cl(v); return 1+2.4*(v-1)**3+1.4*(v-1)**2
def put(c,im,x,y,s=1.,r=0.,a=1.,cw=W,ch=H):
    if a<=0 or s<=.01: return
    if abs(s-1)>1e-3: im=im.resize((max(1,round(im.width*s)),max(1,round(im.height*s))),Image.BICUBIC if s<1.6 else Image.BILINEAR)
    if abs(r)>.02: im=im.rotate(r,Image.BICUBIC,expand=True)
    if a<1: im=im.copy(); im.putalpha(im.getchannel('A').point(lambda v:int(v*a)))
    x=round(x-im.width/2); y=round(y-im.height/2); sx=max(0,-x); sy=max(0,-y)
    if sx<im.width and sy<im.height and x<cw and y<ch: c.alpha_composite(im,(max(0,x),max(0,y)),(sx,sy))
def pop(c,im,x,y,t,t0,r=0,s=1): 
    if t>=t0: put(c,im,x,y,s*back((t-t0)/.26),r)
def slam(c,im,x,y,t,t0,r=0,s=1):
    if t>=t0: k=eo((t-t0)/.14); put(c,im,x,y,s*(2.4-1.4*k),r,.3+.7*k)
def typed(c,s,x,y,t,t0,cps=24,k='t',sz=52,col=CREAM):
    n=int((t-t0)*cps)
    if n>0:
        d=ImageDraw.Draw(c); f=font(k,sz); q=s[:n]; d.text((x,y),q,font=f,fill=col)
        if n<len(s)+8 and int(t*4)%2==0: X=x+f.getlength(q)+6; d.rectangle((X,y+4,X+sz*.45,y+sz*.8),fill=col)
def scrib(c,x0,y,x1,t,t0,w=12):
    k=eo((t-t0)/.35)
    if t>=t0: ImageDraw.Draw(c).line([(x0+(x1-x0)*k*i/30,y+5*math.sin(i*.7)) for i in range(31)],fill=RED,width=w,joint='curve')
# footage from the user's own earlier video: (T0,T1,src0)
FOOT=[(7.2,9.15,659.55),(9.15,11.1,664.2),(11.1,13.7,667.65),(13.7,15.6,670.3),(18.6,24.35,671.65)]
# clips the user supplied for this video: (T0,T1,src0,frames dir,first second)
FOOT2=[(26.85,29.2,14.7,'np',10),(29.2,30.4,40.2,'np',10),(30.4,31.65,43.45,'np',10),(31.65,34.7,72.7,'ps',70)]
def foot(t):
    for a,b,s,d,o in FOOT2:
        if a<=t<b:
            im=Image.open(S+'work/%s/%04d.jpg'%(d,1+int((s-o+t-a)*30+.01))).convert('RGBA'); put(im,tag('NASTY PATTY · 2002'),52+tag('NASTY PATTY · 2002').width/2,996); return im
    for a,b,s in FOOT:
        if a<=t<b:
            im=Image.open(S+'work/fr/%04d.jpg'%(1+int((s-655+t-a)*30+.01))).convert('RGBA'); return im
CUTS=[0,3.85,7.2,15.6,18.6,24.35,26.85,31.65,34.7,37.4,44.1,50.4]
def frame(t):
    f=foot(t)
    if f:
        c=f
        if 26.85<=t<29.2: pop(c,label('MR. KRABS',120,RED),690,890,t,27.75,-2)
        if 31.65<=t<34.7: pop(c,label('SAME NIGHT',110),1390,880,t,33.4,-2)
    elif t<3.85:
        c=bg('board').copy(); pop(c,chart(),560,540,t,.1,3); pop(c,label('PLANKTON',150,GREEN),1330,390,t,.45,-2); slam(c,stamp('MOST DANGEROUS',116),1330,650,t,1.1,5)
        if t>2.1: put(c,arrow(),690,680,1,0,cl((t-2.1)/.2)); 
        if t>2.3: put(c,text("he's down there",'m',46,RED),650,545,1,4,cl((t-2.3)/.2))
    elif t<7.2:
        c=bg('board').copy(); put(c,stamp('MOST DANGEROUS',150),960,430,1+.02*(t-3.85),3); typed(c,'SOURCE: THE POLICE',610,680,t,4.3,20,sz=72); scrib(c,1010,775,1385,t,5.6)
    elif t<18.6:
        c=bg('cream').copy(); put(c,sheet('CHARGE SHEET'),960,560,1+.012*(t-15.6),-1.5); typed(c,'NAME: PLANKTON',560,430,t,15.75,30,sz=54,col=INK); typed(c,'CRIME:',560,515,t,16.45,30,sz=54,col=INK)
        for i in range(3):pop(c,text('?','a',190,RED),930+i*130,620,t,17.0+i*.18,(-8,4,10)[i])
    elif t<26.85:
        c=bg('cream').copy(); put(c,sheet('CHARGE SHEET'),960,560,1.03,-1.5); d=ImageDraw.Draw(c); d.text((560,430),'NAME: PLANKTON',font=font('t',54),fill=INK); typed(c,'CRIME: TRIED TO STEAL A RECIPE',560,515,t,24.45,34,sz=54,col=INK); slam(c,stamp("THAT'S IT",150),1130,730,t,25.4,7)
    elif t<37.4:
        c=bg('board').copy(); put(c,folder('PLANKTON',GREEN),540,560,.95,2); put(c,folder('MR. KRABS',(170,34,40)),1380,560+10*math.sin(3*t),.95,-2)
        k=eo((t-35.65)/.2); put(c,bars(),540,540-1000*(1-k),1); slam(c,stamp('FREE TO GO',100,CREAM),1380,700,t,36.7,8)
    elif t<44.1:
        c=bg('board').copy(); k=eo((t-37.45)/.4); put(c,folder('PLANKTON',GREEN),480-900*(1-k),500,.9,2); put(c,folder('MR. KRABS',(170,34,40)),1440+900*(1-k),500,.9,-2); pop(c,text('VS','a',210,CREAM),960,480,t,38.05,0)
        if t>38.9:
            n=lambda q:('%02d'%random.Random(int(t*15)+q).randrange(99)) if t<41.1 else '??'
            pop(c,score(n(1)),480,760,t,38.9); pop(c,score(n(7)),1440,760,t,39.05)
        if t>41.8: typed(c,'WHO IS WORSE?',742,930,t,41.8,18,'a',86)
    elif t<50.4:
        c=bg('board').copy(); pop(c,label('NUMBER ONE INMATE',170),960,430,t,44.55,-2); k=eo((t-46.0)/.5)
        if t>46: ImageDraw.Draw(c).arc((250,215,1670,650),-100,-100+385*k,fill=RED,width=15)
        if t>47.6: put(c,text('remember this','m',100,RED),1240,790,1,5,cl((t-47.6)/.2))
    else:
        c=bg('cream').copy(); x=text('PART 1','t',62,(110,104,92)); put(c,x,960,370,1,0,cl((t-50.55)/.25)); pop(c,text('HOW DO YOU MEASURE A CRIME?','a',142,INK),960,540,t,50.8); scrib(c,330,665,1590,t,51.5)
    z=0
    for q in CUTS:
        if q>0 and 0<=t-q<.12 and not f: z=.05*(1-(t-q)/.12)
    if z: w,h=W*(1-z),H*(1-z); c=c.crop((int((W-w)/2),int((H-h)/2),int((W+w)/2),int((H+h)/2))).resize((W,H),Image.BILINEAR)
    if t>54.6: c=Image.blend(c.convert('RGB'),Image.new('RGB',(W,H)),cl((t-54.6)/.35))
    return c.convert('RGB')
# ---------- audio
R=48000
def env(n,a,d): x=np.arange(n)/R; return np.minimum(1,x/a)*np.exp(-x/d)
def bp(x,lo,hi): f=np.fft.rfft(x); q=np.fft.rfftfreq(len(x),1/R); f[(q<lo)|(q>hi)]=0; return np.fft.irfft(f,len(x))
def sfx(k,seed=0):
    r=np.random.default_rng(seed); N=lambda s:r.normal(0,1,int(R*s)); T=lambda s:np.arange(int(R*s))/R
    if k=='whoosh': x=T(.38); y=bp(N(.38),300,5200)*np.sin(np.pi*x/.38)**2
    elif k=='pop': x=T(.11); y=np.sin(2*np.pi*(320*x+2200*x*x))*env(len(x),.002,.028)
    elif k=='stamp': x=T(.4); y=1.3*np.sin(2*np.pi*(62*x+9*(1-np.exp(-x/.02))))*env(len(x),.001,.09)+.7*bp(N(.4),500,4500)*env(len(x),.001,.022)
    elif k=='key': y=bp(N(.05),1400,7500)*env(int(R*.05),.0005,.007)
    elif k=='thud': x=T(.45); y=1.2*np.sin(2*np.pi*(48*x+8*(1-np.exp(-x/.03))))*env(len(x),.002,.12)+.5*bp(N(.45),90,900)*env(len(x),.002,.05)
    elif k=='clank': x=T(.7); y=sum(np.sin(2*np.pi*f*x)*np.exp(-x/d) for f,d in((523,.2),(1187,.16),(1931,.1),(2870,.07)))*.4+bp(N(.7),800,6000)*env(len(x),.001,.015)
    elif k=='scrib': x=T(.36); y=bp(N(.36),1800,6500)*(.4+.6*np.abs(np.sin(2*np.pi*11*x)))*np.sin(np.pi*x/.36)
    elif k=='ding': x=T(.9); y=(np.sin(2*np.pi*1318*x)+.4*np.sin(2*np.pi*2637*x))*env(len(x),.002,.22)
    elif k=='scratch': x=T(.42); y=bp(N(.42),500,5000)*np.abs(np.sin(2*np.pi*(5*x+9*x*x)))*np.sin(np.pi*x/.42)**.5
    return y/np.abs(y).max()
def load(f,ss=None,d=None):
    a=['ffmpeg','-v','error']+(['-ss',str(ss)] if ss is not None else [])+(['-t',str(d)] if d else [])+['-i',f,'-vn','-ac','1','-ar',str(R),'-f','f32le','-']
    return np.frombuffer(subprocess.run(a,capture_output=True,check=True).stdout,np.float32).astype(float)
# (start,end,shift) in the voice take; "Well, he tried to steal the formula" is skipped because the guard's clip already says it
VO=[(0,18.42,.2),(21.85,23.35,3.0),(23.55,31.35,3.3),(31.5,34.2,3.2),(34.45,41.0,3.0),(41.2,46.98,2.93)]
def audio(out):
    m=np.zeros(int(R*DUR)+R)
    def add(y,t,g): i=int(t*R); y=y[:len(m)-i]; m[i:i+len(y)]+=y*g
    def fade(y,n=480): y=y.copy(); y[:n]*=np.linspace(0,1,n); y[-n:]*=np.linspace(1,0,n); return y
    v=load(S+'work/vo4.mp3'); rv=np.sqrt(np.mean(v[np.abs(v)>.02]**2))
    for a,b,o in VO: add(fade(v[int(a*R):int(b*R)]),a+o,1)
    q=load(S+'ref/crim.mp4',671.65,5.75); add(fade(q),18.6,rv/np.sqrt(np.mean(q[np.abs(q)>.02]**2)))
    E=[('pop',.1,.3),('pop',.45,.3),('stamp',1.1,.5),('scrib',2.1,.16),('whoosh',3.72,.22),('scrib',5.6,.16),('whoosh',7.08,.25),('whoosh',15.5,.22),('whoosh',24.25,.22),('stamp',25.4,.55),('whoosh',26.72,.25),('pop',27.75,.3),('whoosh',31.55,.25),('ding',33.2,.16),('pop',33.4,.3),('whoosh',34.58,.22),('clank',35.77,.3),('stamp',36.7,.5),('whoosh',37.35,.25),('pop',38.05,.3),('pop',38.9,.25),('pop',39.05,.25),('ding',41.1,.2),('whoosh',44.0,.22),('pop',44.55,.3),('scrib',46.05,.18),('whoosh',50.3,.28),('pop',50.8,.32),('scrib',51.5,.2)]+[('pop',17.0+i*.18,.25) for i in range(3)]
    for s,n,c in[(4.3,18,20),(15.75,14,30),(16.45,6,30),(24.45,30,34),(41.8,13,18)]: E+=[('key',s+i/c,.13) for i in range(1,n+1,1 if c<25 else 2)]
    for i,(k,t,g) in enumerate(E): add(sfx(k,i),t,g)
    m=m[:int(R*DUR)]; m*=.8/np.abs(m).max(); raw=S+'work/mix.f32'; m.astype(np.float32).tofile(raw)
    I=['-f','f32le','-ar',str(R),'-ac','1','-i',raw]
    import json,re
    e=subprocess.run(['ffmpeg','-hide_banner']+I+['-af','acompressor=threshold=-18dB:ratio=2.5:attack=8:release=120,loudnorm=I=-14:TP=-1.5:LRA=7:print_format=json','-f','null','-'],capture_output=True,text=True).stderr
    j=json.loads(e[e.rindex('{'):e.rindex('}')+1])
    g=-14-float(j['input_i'])
    for _ in range(3):
        subprocess.run(['ffmpeg','-v','error','-y']+I+['-af',f'acompressor=threshold=-18dB:ratio=2.5:attack=8:release=120,volume={g:.2f}dB,aresample=192000,alimiter=limit=0.80:level=0:attack=2:release=60,aresample=48000','-ac','2',out],check=True)
        e=subprocess.run(['ffmpeg','-hide_banner','-i',out,'-af','ebur128','-f','null','-'],capture_output=True,text=True).stderr
        g+=-14-float(re.findall(r'I:\s+(-[\d.]+) LUFS',e)[-1])
if __name__=='__main__':
    k=sys.argv[1]
    if k=='audio': audio(sys.argv[2])
    elif k=='still': frame(float(sys.argv[2])).save(sys.argv[3])
    else:
        a,b=int(sys.argv[2]),int(sys.argv[3])
        p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r','30','-i','-','-c:v','libx264','-preset','veryfast','-crf','17','-pix_fmt','yuv420p','-threads','1',sys.argv[4]],stdin=subprocess.PIPE)
        for i in range(a,b): p.stdin.write(frame(i/FPS).tobytes())
        p.stdin.close(); p.wait()
